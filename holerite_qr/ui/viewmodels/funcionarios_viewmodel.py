import sqlite3
from contextlib import contextmanager
from pathlib import Path

from PySide6.QtCore import Property, QObject, Signal, Slot

from holerite_qr.domain import chave_pix
from holerite_qr.domain.dinheiro import de_br
from holerite_qr.infrastructure.database import funcionarios_repository as frepo
from holerite_qr.infrastructure.database.conexao import conectar
from holerite_qr.infrastructure.paths import DB
from holerite_qr.ui.formatters import TIPOS_CHAVE, formatar_brl, formatar_cpf, rotulo_tipo


class FuncionariosViewModel(QObject):
    alterado = Signal()
    erro = Signal(str)
    mensagem = Signal(str)
    cadastroAlterado = Signal()

    def __init__(self, banco: Path = DB, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._banco = banco
        self._filtro = ""
        self._lista: list[dict] = []
        self._cpf = ""
        self._nome = ""
        self._chaves: list[dict] = []
        self._bonus: list[dict] = []

    @contextmanager
    def _con(self):
        con = conectar(self._banco)
        try:
            with con:
                yield con
        finally:
            con.close()

    # ---------- Propriedades ----------
    @Property("QVariantList", notify=alterado)
    def funcionarios(self) -> list[dict]: return self._lista

    @Property(str, notify=alterado)
    def cpf(self) -> str: return self._cpf

    @Property(str, notify=alterado)
    def nome(self) -> str: return self._nome

    @Property(str, notify=alterado)
    def cpfFormatado(self) -> str: return formatar_cpf(self._cpf)

    @Property("QVariantList", notify=alterado)
    def chaves(self) -> list[dict]: return self._chaves

    @Property("QVariantList", notify=alterado)
    def bonus(self) -> list[dict]: return self._bonus

    @Property("QVariantList", constant=True)
    def tipos(self) -> list[dict]:
        return [{"id": k, "nome": v} for k, v in TIPOS_CHAVE.items()]

    # ---------- Carga ----------
    def _carregar(self) -> None:
        with self._con() as con:
            self._lista = [{"cpf": f.cpf, "cpfFmt": formatar_cpf(f.cpf), "nome": f.nome,
                            "funcao": f.funcao, "temChave": f.qtd_chaves > 0}
                           for f in frepo.listar_funcionarios(con, self._filtro)]
            func = frepo.obter_funcionario(con, self._cpf) if self._cpf else None
            if func is None:
                self._cpf, self._nome, self._chaves, self._bonus = "", "", [], []
            else:
                self._nome = func.nome
                self._chaves = [{"id": c.id, "tipo": rotulo_tipo(c.tipo), "chave": c.chave,
                                 "padrao": c.padrao} for c in frepo.listar_chaves(con, self._cpf)]
                self._bonus = [{"id": b.id, "descricao": b.descricao, "valor": formatar_brl(b.valor),
                                "ativo": b.ativo, "incluiPix": b.inclui_pix}
                               for b in frepo.listar_bonus(con, self._cpf)]
        self.alterado.emit()

    @Slot()
    def recarregar(self) -> None:
        self._carregar()

    @Slot(str)
    def buscar(self, filtro: str) -> None:
        self._filtro = filtro
        self._carregar()

    @Slot(str)
    def selecionar(self, cpf: str) -> None:
        self._cpf = cpf
        self._carregar()

    def _operar(self, acao, sucesso: str) -> bool:
        try:
            with self._con() as con:
                acao(con)
        except sqlite3.IntegrityError:
            self.erro.emit("Essa chave PIX já está cadastrada.")
            return False
        except ValueError as e:
            self.erro.emit(str(e))
            return False
        self._carregar()
        self.cadastroAlterado.emit()
        self.mensagem.emit(sucesso)
        return True

    # ---------- Chaves ----------
    @Slot(str, str, result=bool)
    def adicionarChave(self, tipo: str, chave: str) -> bool:
        if not self._cpf:
            return False
        try:
            normalizada = chave_pix.normalizar(tipo, chave)
        except chave_pix.ChaveInvalida as e:
            self.erro.emit(str(e))
            return False
        return self._operar(lambda con: frepo.adicionar_chave(con, self._cpf, tipo, normalizada),
                            "Chave PIX adicionada.")

    @Slot(int)
    def definirPadrao(self, chave_id: int) -> None:
        self._operar(lambda con: frepo.definir_padrao(con, chave_id), "Chave padrão atualizada.")

    @Slot(int)
    def removerChave(self, chave_id: int) -> None:
        self._operar(lambda con: frepo.remover_chave(con, chave_id), "Chave removida.")

    # ---------- Bônus ----------
    @Slot(str, str, bool, result=bool)
    def adicionarBonus(self, descricao: str, valor: str, inclui_pix: bool) -> bool:
        if not self._cpf:
            return False
        try:
            v = de_br(valor)
        except ValueError as e:
            self.erro.emit(str(e))
            return False
        desc = descricao.strip() or "Bônus"
        return self._operar(lambda con: frepo.adicionar_bonus(con, self._cpf, desc, v, inclui_pix),
                            "Bônus fixo cadastrado.")

    @Slot(int)
    def alternarBonus(self, bonus_id: int) -> None:
        self._operar(lambda con: frepo.alternar_bonus(con, bonus_id), "Bônus atualizado.")

    @Slot(int)
    def alternarPixBonus(self, bonus_id: int) -> None:
        self._operar(lambda con: frepo.alternar_pix_bonus(con, bonus_id), "Forma de pagamento atualizada.")

    @Slot(int)
    def removerBonus(self, bonus_id: int) -> None:
        self._operar(lambda con: frepo.remover_bonus(con, bonus_id), "Bônus removido.")

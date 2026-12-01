from decimal import Decimal
from pathlib import Path

from PySide6.QtCore import Property, QObject, QThread, QUrl, Signal, Slot
from PySide6.QtGui import QDesktopServices

from holerite_qr.application import gerar_documento, importar_pdf
from holerite_qr.domain.dinheiro import ZERO, de_br
from holerite_qr.domain.pagamento import Adicional, Pagamento
from holerite_qr.infrastructure import preferencias
from holerite_qr.infrastructure.database import funcionarios_repository as frepo
from holerite_qr.infrastructure.database.conexao import conectar
from holerite_qr.infrastructure.paths import DB
from holerite_qr.ui.formatters import formatar_brl
from holerite_qr.ui.models.pagamentos_model import PagamentosModel


def _caminho(url: str) -> Path:
    return Path(QUrl(url).toLocalFile() if url.startswith("file:") else url)


class _Tarefa(QObject):
    concluiu = Signal(object)
    falhou = Signal(str)

    def __init__(self, funcao) -> None:
        super().__init__()
        self._funcao = funcao

    def run(self) -> None:
        try:
            resultado = self._funcao()
        except Exception as erro:  # noqa: BLE001 - repassa qualquer falha à tela
            self.falhou.emit(str(erro))
        else:
            self.concluiu.emit(resultado)


class MainViewModel(QObject):
    alterado = Signal()
    mensagem = Signal(str)
    erro = Signal(str)
    concluido = Signal(str, str)   # destino, resumo
    importado = Signal()
    registrado = Signal()          # pagamentos gravados (atualiza o relatório)

    def __init__(self, banco: Path = DB, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._banco = banco
        self._model = PagamentosModel(self)
        self._pagamentos: list[Pagamento] = []
        self._origem: Path | None = None
        self._origem_pendente: Path | None = None
        self._selecionado = -1
        self._ocupado = False
        self._prefs = preferencias.carregar()
        self._tarefas: dict[QThread, _Tarefa] = {}

    # ---------- Propriedades ----------
    @Property(QObject, constant=True)
    def model(self) -> QObject: return self._model

    @Property(bool, notify=alterado)
    def ocupado(self) -> bool: return self._ocupado

    @Property(str, notify=alterado)
    def origem(self) -> str: return self._origem.name if self._origem else ""

    @Property(str, notify=alterado)
    def cidade(self) -> str: return self._prefs.cidade

    @Property(int, notify=alterado)
    def selecionado(self) -> int: return self._selecionado

    @Property(str, notify=alterado)
    def nomeSelecionado(self) -> str:
        p = self._atual()
        return p.holerite.nome if p else ""

    @Property(str, notify=alterado)
    def pixSelecionado(self) -> str:
        p = self._atual()
        return formatar_brl(p.total_pix) if p else ""

    @Property(str, notify=alterado)
    def dinheiroSelecionado(self) -> str:
        p = self._atual()
        return formatar_brl(p.total_dinheiro) if p else ""

    @Property(str, notify=alterado)
    def totalSelecionado(self) -> str:
        p = self._atual()
        return formatar_brl(p.total) if p else ""

    @Property("QVariantList", notify=alterado)
    def itensSelecionado(self) -> list[dict]:
        p = self._atual()
        if not p:
            return []
        return [{"descricao": a.descricao, "valor": formatar_brl(a.valor), "fixo": a.fixo,
                 "incluiPix": a.inclui_pix} for a in p.adicionais]

    @Property("QVariantMap", notify=alterado)
    def resumo(self) -> dict:
        ps = self._pagamentos
        liquido = sum((p.holerite.liquido for p in ps), ZERO)
        adicional = sum((p.adicional for p in ps), ZERO)
        pix = sum((p.total_pix for p in ps), ZERO)
        dinheiro = sum((p.total_dinheiro for p in ps), ZERO)
        return {"quantidade": len(ps), "liquido": formatar_brl(liquido),
                "adicional": formatar_brl(adicional), "pix": formatar_brl(pix),
                "dinheiro": formatar_brl(dinheiro), "total": formatar_brl(pix + dinheiro),
                "semChave": sum(1 for p in ps if p.chave is None)}

    # ---------- Infra ----------
    def _atual(self) -> Pagamento | None:
        return self._pagamentos[self._selecionado] if 0 <= self._selecionado < len(self._pagamentos) else None

    def _alterou(self, row: int | None = None) -> None:
        if row is not None:
            self._model.atualizar_linha(row)
        self.alterado.emit()

    def _executar(self, funcao, ao_concluir) -> None:
        self._ocupado = True
        self.alterado.emit()
        thread = QThread(self)
        tarefa = _Tarefa(funcao)
        tarefa.moveToThread(thread)
        thread.started.connect(tarefa.run)
        tarefa.concluiu.connect(ao_concluir)
        tarefa.falhou.connect(self.erro)
        tarefa.concluiu.connect(thread.quit)
        tarefa.falhou.connect(thread.quit)
        thread.finished.connect(self._finalizar)
        self._tarefas[thread] = tarefa
        thread.start()

    @Slot()
    def _finalizar(self) -> None:
        thread = self.sender()
        self._tarefas.pop(thread, None)
        if thread is not None:
            thread.deleteLater()
        self._ocupado = False
        self.alterado.emit()

    # ---------- Ações ----------
    @Slot(str)
    def definirCidade(self, cidade: str) -> None:
        cidade = cidade.strip().upper()
        if cidade and cidade != self._prefs.cidade:
            self._prefs.cidade = cidade
            preferencias.salvar(self._prefs)
            self.alterado.emit()

    @Slot(str)
    def importar(self, url: str) -> None:
        if self._ocupado:
            return
        caminho = _caminho(url)
        self._origem_pendente = caminho
        banco = self._banco
        self._executar(lambda: importar_pdf.importar(caminho, banco), self._ao_importar)

    @Slot(object)
    def _ao_importar(self, pagamentos: list[Pagamento]) -> None:
        self._origem = self._origem_pendente
        self._pagamentos = pagamentos
        self._selecionado = -1
        self._model.definir(pagamentos)
        self.mensagem.emit(f"{len(pagamentos)} holerite(s) importado(s).")
        self.importado.emit()
        self.alterado.emit()

    @Slot(int)
    def selecionar(self, row: int) -> None:
        self._selecionado = row if 0 <= row < len(self._pagamentos) else -1
        self.alterado.emit()

    @Slot(str, str, bool, bool, result=bool)
    def adicionarItem(self, descricao: str, valor: str, fixo: bool, inclui_pix: bool) -> bool:
        p = self._atual()
        if p is None:
            return False
        try:
            v = de_br(valor)
        except ValueError as e:
            self.erro.emit(str(e))
            return False
        if v == Decimal("0"):
            self.erro.emit("O valor precisa ser diferente de zero.")
            return False
        descricao = descricao.strip() or "Adicional"
        bonus_id = None
        if fixo:
            con = conectar(self._banco)
            try:
                with con:
                    bonus_id = frepo.adicionar_bonus(con, p.holerite.cpf, descricao, v, inclui_pix)
            finally:
                con.close()
        p.adicionais.append(Adicional(descricao, v, bonus_id, inclui_pix))
        self._alterou(self._selecionado)
        return True

    @Slot(int)
    def alternarPixItem(self, idx: int) -> None:
        """Troca PIX ⇄ dinheiro só neste mês (o cadastro do bônus não muda)."""
        p = self._atual()
        if p is not None and 0 <= idx < len(p.adicionais):
            p.adicionais[idx].inclui_pix = not p.adicionais[idx].inclui_pix
            self._alterou(self._selecionado)

    @Slot(int)
    def removerItem(self, idx: int) -> None:
        p = self._atual()
        if p is None or not 0 <= idx < len(p.adicionais):
            return
        item = p.adicionais.pop(idx)
        if item.bonus_id is not None:
            p.bonus_ignorados.add(item.bonus_id)   # só neste mês; o cadastro continua
        self._alterou(self._selecionado)

    @Slot(int, int)
    def definirChave(self, row: int, indice: int) -> None:
        if 0 <= row < len(self._pagamentos):
            p = self._pagamentos[row]
            if 0 <= indice < len(p.chaves):
                p.chave_id = p.chaves[indice].id
                self._alterou(row)

    @Slot()
    def recarregarCadastros(self) -> None:
        if not self._pagamentos:
            return
        con = conectar(self._banco)
        try:
            for p in self._pagamentos:
                importar_pdf.sincronizar(con, p)
        finally:
            con.close()
        self._model.atualizar_tudo()
        self.alterado.emit()

    @Slot(str)
    def gerar(self, url: str) -> None:
        if self._ocupado or not self._pagamentos or self._origem is None:
            return
        destino, origem, cidade, banco = _caminho(url), self._origem, self._prefs.cidade, self._banco
        pagamentos = list(self._pagamentos)
        self._executar(lambda: gerar_documento.gerar(origem, destino, pagamentos, cidade, banco),
                       self._ao_gerar)

    @Slot(object)
    def _ao_gerar(self, res: gerar_documento.Resultado) -> None:
        self.registrado.emit()
        self.concluido.emit(str(res.destino), res.resumo())

    @Slot(str)
    def abrirArquivo(self, caminho: str) -> None:
        QDesktopServices.openUrl(QUrl.fromLocalFile(caminho))

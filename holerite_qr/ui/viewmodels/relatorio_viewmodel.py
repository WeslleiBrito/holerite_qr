from pathlib import Path

from PySide6.QtCore import Property, QObject, QUrl, Signal, Slot
from PySide6.QtGui import QDesktopServices

from holerite_qr.domain.relatorio import LinhaRelatorio, totalizar
from holerite_qr.infrastructure.database import pagamentos_repository as prepo
from holerite_qr.infrastructure.database.conexao import conectar
from holerite_qr.infrastructure.paths import DB
from holerite_qr.infrastructure.pdf import relatorio_pdf
from holerite_qr.ui.formatters import formatar_brl, formatar_cpf


def _dict(l: LinhaRelatorio) -> dict:
    return {"cpf": formatar_cpf(l.cpf), "nome": l.nome, "meses": l.meses,
            "liquido": formatar_brl(l.liquido), "bonusPix": formatar_brl(l.bonus_pix),
            "bonusDinheiro": formatar_brl(l.bonus_dinheiro), "totalPix": formatar_brl(l.total_pix),
            "totalDinheiro": formatar_brl(l.total_dinheiro), "total": formatar_brl(l.total),
            "temDinheiro": l.bonus_dinheiro != 0}


class RelatorioViewModel(QObject):
    alterado = Signal()
    erro = Signal(str)
    exportado = Signal(str)

    def __init__(self, banco: Path = DB, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._banco = banco
        self._competencia: str | None = None   # None = mais recente; "" = todas
        self._competencias: list[str] = []
        self._linhas: list[LinhaRelatorio] = []

    def _carregar(self) -> None:
        con = conectar(self._banco)
        try:
            self._competencias = prepo.competencias(con)
            if self._competencia is None or (self._competencia and self._competencia not in self._competencias):
                self._competencia = self._competencias[0] if self._competencias else ""
            self._linhas = prepo.relatorio(con, self._competencia)
        finally:
            con.close()
        self.alterado.emit()

    # ---------- Propriedades ----------
    @Property("QVariantList", notify=alterado)
    def opcoes(self) -> list[dict]:
        return [{"id": "", "nome": "Todas as competências"}] + [
            {"id": c, "nome": c} for c in self._competencias]

    @Property(int, notify=alterado)
    def indice(self) -> int:
        return 0 if not self._competencia else self._competencias.index(self._competencia) + 1

    @Property(str, notify=alterado)
    def titulo(self) -> str:
        return f"Relatório de pagamentos · {self._competencia or 'Todas as competências'}"

    @Property("QVariantList", notify=alterado)
    def linhas(self) -> list[dict]:
        return [_dict(l) for l in self._linhas]

    @Property("QVariantMap", notify=alterado)
    def totais(self) -> dict:
        d = _dict(totalizar(self._linhas))
        d["quantidade"] = len(self._linhas)
        return d

    # ---------- Ações ----------
    @Slot()
    def recarregar(self) -> None:
        self._carregar()

    @Slot(str)
    def selecionar(self, competencia: str) -> None:
        self._competencia = competencia
        self._carregar()

    @Slot(str)
    def exportar(self, url: str) -> None:
        destino = Path(QUrl(url).toLocalFile() if url.startswith("file:") else url)
        try:
            relatorio_pdf.exportar(destino, self._linhas, self.titulo)
        except Exception as e:  # noqa: BLE001 - arquivo aberto, sem permissão etc.
            self.erro.emit(f"Não foi possível salvar o relatório: {e}")
            return
        self.exportado.emit(str(destino))

    @Slot(str)
    def abrirArquivo(self, caminho: str) -> None:
        QDesktopServices.openUrl(QUrl.fromLocalFile(caminho))

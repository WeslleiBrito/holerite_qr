from PySide6.QtCore import QAbstractListModel, QByteArray, QModelIndex, Qt

from holerite_qr.domain.pagamento import Pagamento
from holerite_qr.ui.formatters import formatar_brl, formatar_cpf, rotulo_tipo

_CAMPOS = ("nome", "cpf", "funcao", "liquido", "adicional", "dinheiro", "temDinheiro",
           "totalPix", "total", "chaves", "chaveIndex", "semChave", "qtdItens")
_ROLES = {Qt.ItemDataRole.UserRole + 1 + i: c for i, c in enumerate(_CAMPOS)}


class PagamentosModel(QAbstractListModel):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._dados: list[Pagamento] = []

    def definir(self, dados: list[Pagamento]) -> None:
        self.beginResetModel()
        self._dados = dados
        self.endResetModel()

    def atualizar_linha(self, row: int) -> None:
        if 0 <= row < len(self._dados):
            idx = self.index(row, 0)
            self.dataChanged.emit(idx, idx)

    def atualizar_tudo(self) -> None:
        if self._dados:
            self.dataChanged.emit(self.index(0, 0), self.index(len(self._dados) - 1, 0))

    def rowCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self._dados)

    def roleNames(self) -> dict:
        return {r: QByteArray(n.encode()) for r, n in _ROLES.items()}

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or role not in _ROLES:
            return None
        p = self._dados[index.row()]
        h = p.holerite
        match _ROLES[role]:
            case "nome": return h.nome
            case "cpf": return formatar_cpf(h.cpf)
            case "funcao": return h.funcao
            case "liquido": return formatar_brl(h.liquido)
            case "adicional": return formatar_brl(p.adicional_pix)
            case "dinheiro": return formatar_brl(p.total_dinheiro)
            case "temDinheiro": return p.total_dinheiro != 0
            case "totalPix": return formatar_brl(p.total_pix)
            case "total": return formatar_brl(p.total)
            case "chaves":
                return [{"id": c.id,
                         "texto": f"{rotulo_tipo(c.tipo)} · {c.chave}{'  ★' if c.padrao else ''}"}
                        for c in p.chaves]
            case "chaveIndex":
                return next((i for i, c in enumerate(p.chaves) if c.id == p.chave_id), -1)
            case "semChave": return p.chave is None
            case "qtdItens": return len(p.adicionais)
        return None

from dataclasses import dataclass, field
from decimal import Decimal

from holerite_qr.domain.dinheiro import ZERO
from holerite_qr.domain.holerite import Holerite


@dataclass(frozen=True)
class ChavePix:
    id: int
    tipo: str
    chave: str
    padrao: bool


@dataclass
class Adicional:
    descricao: str               # só para controle interno, nunca vai para o PDF
    valor: Decimal
    bonus_id: int | None = None  # preenchido quando vem da tabela de bônus fixos
    inclui_pix: bool = True      # False = pago em dinheiro (fora do QR, dentro do total)

    @property
    def fixo(self) -> bool:
        return self.bonus_id is not None


@dataclass
class Pagamento:
    holerite: Holerite
    chaves: list[ChavePix] = field(default_factory=list)
    chave_id: int | None = None
    adicionais: list[Adicional] = field(default_factory=list)
    bonus_ignorados: set[int] = field(default_factory=set)  # bônus fixos removidos neste mês

    @property
    def adicional(self) -> Decimal:
        return sum((a.valor for a in self.adicionais), ZERO)

    @property
    def adicional_pix(self) -> Decimal:
        return sum((a.valor for a in self.adicionais if a.inclui_pix), ZERO)

    @property
    def adicional_dinheiro(self) -> Decimal:
        return sum((a.valor for a in self.adicionais if not a.inclui_pix), ZERO)

    @property
    def total_pix(self) -> Decimal:
        """Valor que vai no QR Code."""
        return self.holerite.liquido + self.adicional_pix

    @property
    def total_dinheiro(self) -> Decimal:
        return self.adicional_dinheiro

    @property
    def total(self) -> Decimal:
        """Total geral devido ao funcionário (PIX + dinheiro)."""
        return self.holerite.liquido + self.adicional

    @property
    def chave(self) -> ChavePix | None:
        return next((c for c in self.chaves if c.id == self.chave_id), None)


def chave_padrao(chaves: list[ChavePix]) -> int | None:
    escolhida = next((c for c in chaves if c.padrao), chaves[0] if chaves else None)
    return escolhida.id if escolhida else None

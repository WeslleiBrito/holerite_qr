from dataclasses import dataclass
from decimal import Decimal

from holerite_qr.domain.dinheiro import ZERO


@dataclass
class LinhaRelatorio:
    cpf: str
    nome: str
    liquido: Decimal = ZERO
    bonus_pix: Decimal = ZERO
    bonus_dinheiro: Decimal = ZERO
    meses: int = 0

    @property
    def total_pix(self) -> Decimal:
        return self.liquido + self.bonus_pix

    @property
    def total_dinheiro(self) -> Decimal:
        return self.bonus_dinheiro

    @property
    def total(self) -> Decimal:
        return self.total_pix + self.total_dinheiro


def totalizar(linhas: list[LinhaRelatorio]) -> LinhaRelatorio:
    t = LinhaRelatorio("", "TOTAL")
    for linha in linhas:
        t.liquido += linha.liquido
        t.bonus_pix += linha.bonus_pix
        t.bonus_dinheiro += linha.bonus_dinheiro
        t.meses += linha.meses
    return t

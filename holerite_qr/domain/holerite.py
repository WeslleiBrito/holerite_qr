from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Holerite:
    pagina: int          # índice da página no PDF original
    cpf: str             # só dígitos
    nome: str
    funcao: str
    competencia: str     # MM/AAAA
    admissao: str
    vencimentos: Decimal
    descontos: Decimal
    liquido: Decimal

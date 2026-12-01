from decimal import Decimal

from holerite_qr.domain import cpf as cpf_util
from holerite_qr.domain.dinheiro import para_br

TIPOS_CHAVE = {"cpf": "CPF", "cnpj": "CNPJ", "celular": "Celular",
               "email": "E-mail", "aleatoria": "Aleatória"}


def formatar_brl(valor: Decimal) -> str:
    return f"R$ {para_br(valor)}"


def formatar_cpf(cpf: str) -> str:
    return cpf_util.formatar(cpf)


def rotulo_tipo(tipo: str) -> str:
    return TIPOS_CHAVE.get(tipo, tipo)

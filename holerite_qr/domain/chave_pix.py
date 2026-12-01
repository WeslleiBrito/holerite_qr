import re

from holerite_qr.domain import cpf as cpf_util

TIPOS = ("cpf", "cnpj", "celular", "email", "aleatoria")
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")


class ChaveInvalida(ValueError):
    pass


def normalizar(tipo: str, chave: str) -> str:
    """Valida e devolve a chave no formato aceito pelo BR Code."""
    c = (chave or "").strip()
    if not c:
        raise ChaveInvalida("Informe a chave PIX.")
    digitos = re.sub(r"\D", "", c)
    if tipo == "cpf":
        if not cpf_util.valido(digitos):
            raise ChaveInvalida("CPF inválido.")
        return digitos
    if tipo == "cnpj":
        if len(digitos) != 14:
            raise ChaveInvalida("CNPJ deve ter 14 dígitos.")
        return digitos
    if tipo == "celular":
        if digitos.startswith("55") and len(digitos) in (12, 13):
            digitos = digitos[2:]
        if len(digitos) not in (10, 11):
            raise ChaveInvalida("Celular deve ter DDD + número.")
        return f"+55{digitos}"
    if tipo == "email":
        c = c.lower()
        if not _EMAIL.match(c):
            raise ChaveInvalida("E-mail inválido.")
        return c
    if tipo == "aleatoria":
        c = c.lower()
        if not _UUID.match(c):
            raise ChaveInvalida("Chave aleatória deve ter o formato UUID (36 caracteres).")
        return c
    raise ChaveInvalida(f"Tipo de chave desconhecido: {tipo}.")

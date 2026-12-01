import re
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

CENTAVO = Decimal("0.01")
ZERO = Decimal("0.00")
_MILHAR_SEM_VIRGULA = re.compile(r"^-?\d{1,3}(\.\d{3})+$")


def de_br(texto: str) -> Decimal:
    """Aceita '1.546,16', '150', '150,5', '1.200' e 'R$ 10,00'."""
    t = (texto or "").strip().replace("R$", "").replace(" ", "")
    if not t:
        raise ValueError("Informe um valor.")
    if "," in t or _MILHAR_SEM_VIRGULA.match(t):
        t = t.replace(".", "").replace(",", ".")
    try:
        valor = Decimal(t)
    except InvalidOperation as e:
        raise ValueError(f"Valor inválido: {texto!r}. Use o formato 150,00.") from e
    return valor.quantize(CENTAVO, ROUND_HALF_UP)


def para_br(valor: Decimal) -> str:
    s = f"{valor.quantize(CENTAVO, ROUND_HALF_UP):,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")

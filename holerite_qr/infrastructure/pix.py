import unicodedata
from decimal import Decimal


def _emv(id_: str, valor: str) -> str:
    return f"{id_}{len(valor):02d}{valor}"


def crc16(payload: str) -> str:
    crc = 0xFFFF
    for b in payload.encode("utf-8"):
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) if crc & 0x8000 else (crc << 1)
            crc &= 0xFFFF
    return f"{crc:04X}"


def _limpar(texto: str, limite: int) -> str:
    sem = "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")
    return sem.upper().strip()[:limite]


def gerar_payload(chave: str, nome: str, cidade: str, valor: Decimal, txid: str = "***") -> str:
    """BR Code estático (padrão Banco Central) com valor fixo."""
    if valor <= 0:
        raise ValueError("O valor do PIX precisa ser maior que zero.")
    conta = _emv("00", "br.gov.bcb.pix") + _emv("01", chave)
    payload = (
        _emv("00", "01")
        + _emv("26", conta)
        + _emv("52", "0000")
        + _emv("53", "986")
        + _emv("54", f"{valor:.2f}")
        + _emv("58", "BR")
        + _emv("59", _limpar(nome, 25) or "RECEBEDOR")
        + _emv("60", _limpar(cidade, 15) or "BRASIL")
        + _emv("62", _emv("05", txid))
        + "6304"
    )
    return payload + crc16(payload)

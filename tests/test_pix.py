from decimal import Decimal

import pytest

from holerite_qr.infrastructure.pix import crc16, gerar_payload


def test_crc16_vetor_conhecido():
    assert crc16("123456789") == "29B1"


def test_payload_valido():
    p = gerar_payload("+5575999998888", "José da Silva", "Feira de Santana", Decimal("150"))
    assert "5406150.00" in p
    assert "5913JOSE DA SILVA" in p
    assert p[-8:-4] == "6304"
    assert crc16(p[:-4]) == p[-4:]


def test_payload_valor_zero():
    with pytest.raises(ValueError):
        gerar_payload("x@y.com", "A", "B", Decimal("0"))

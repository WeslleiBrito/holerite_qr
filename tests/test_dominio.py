from decimal import Decimal

import pytest

from holerite_qr.domain import chave_pix, cpf
from holerite_qr.domain.dinheiro import de_br, para_br
from holerite_qr.domain.holerite import Holerite
from holerite_qr.domain.pagamento import Adicional, ChavePix, Pagamento, chave_padrao


@pytest.mark.parametrize("texto, esperado", [
    ("1.546,16", "1546.16"), ("150", "150.00"), ("150,5", "150.50"),
    ("1.200", "1200.00"), ("R$ 10,00", "10.00"), ("-50,00", "-50.00"),
])
def test_de_br(texto, esperado):
    assert de_br(texto) == Decimal(esperado)


def test_de_br_invalido():
    with pytest.raises(ValueError):
        de_br("abc")


def test_para_br():
    assert para_br(Decimal("2710.39")) == "2.710,39"


def test_cpf():
    assert cpf.valido("529.982.247-25")
    assert not cpf.valido("111.111.111-11")
    assert cpf.formatar("52998224725") == "529.982.247-25"


def test_chave_pix_normaliza():
    assert chave_pix.normalizar("celular", "(75) 99999-8888") == "+5575999998888"
    assert chave_pix.normalizar("email", " Fulano@Email.com ") == "fulano@email.com"
    with pytest.raises(chave_pix.ChaveInvalida):
        chave_pix.normalizar("cpf", "123")


def _holerite():
    return Holerite(0, "1", "X", "", "10/2026", "", Decimal("100"), Decimal("0"), Decimal("100"))


def test_total_pagamento():
    p = Pagamento(_holerite(), adicionais=[Adicional("a", Decimal("50.10")), Adicional("b", Decimal("-10"))])
    assert p.total == Decimal("140.10")
    assert p.total_pix == Decimal("140.10")


def test_bonus_em_dinheiro_fica_fora_do_pix():
    p = Pagamento(_holerite(), adicionais=[
        Adicional("Comissão", Decimal("50")),
        Adicional("Vale", Decimal("30"), inclui_pix=False),
    ])
    assert p.total_pix == Decimal("150")
    assert p.total_dinheiro == Decimal("30")
    assert p.total == Decimal("180")


def test_chave_padrao():
    chaves = [ChavePix(1, "cpf", "a", False), ChavePix(2, "email", "b", True)]
    assert chave_padrao(chaves) == 2
    assert chave_padrao([]) is None

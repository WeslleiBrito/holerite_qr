from decimal import Decimal

import pytest

from holerite_qr.infrastructure.pdf.extrator import ErroExtracao, ler_texto

AMOSTRA = """1
DECLARO TER RECEBIDO A IMPORTÂNCIA LÍQUIDA DISCRIMINADA NESTE RECIBO
ASSINATURA DO FUNCIONÁRIO
477,84
1.546,16
Código Descrição Referência Vencimentos Descontos
NOVA BURITE COMERCIAL DE CONSTRUCAO LTDA
29.369.431/0001-01
ADENILTON SACRAMENTO DA CRUZ
2.024,00
Sal. Contr. INSS
2.024,00
____/____/_______\tDATA
Demonstrativo de Pagamento de Salário
COMPETÊNCIA: 01/10/2026 até 31/10/2026 02/06/2014
062.893.665-64\tCPF: VENDEDOR\tFUNÇÃO:
"""


def test_le_holerite():
    h = ler_texto(AMOSTRA, 0)
    assert h.cpf == "06289366564"
    assert h.nome == "ADENILTON SACRAMENTO DA CRUZ"
    assert h.funcao == "VENDEDOR"
    assert h.competencia == "10/2026"
    assert h.admissao == "02/06/2014"
    assert h.liquido == Decimal("1546.16")


def test_pagina_sem_cpf():
    assert ler_texto("página qualquer", 0) is None


def test_liquido_inconsistente():
    with pytest.raises(ErroExtracao):
        ler_texto(AMOSTRA.replace("1.546,16", "1.600,00"), 0)

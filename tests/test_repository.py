import sqlite3
from decimal import Decimal

import pytest

from holerite_qr.infrastructure.database import funcionarios_repository as repo
from holerite_qr.infrastructure.database.conexao import conectar


@pytest.fixture
def con():
    c = conectar(":memory:")
    repo.salvar_funcionario(c, "52998224725", "FULANO", "VENDEDOR", "01/01/2020")
    yield c
    c.close()


def test_primeira_chave_vira_padrao(con):
    a = repo.adicionar_chave(con, "52998224725", "cpf", "52998224725")
    b = repo.adicionar_chave(con, "52998224725", "email", "f@x.com")
    chaves = {c.id: c for c in repo.listar_chaves(con, "52998224725")}
    assert chaves[a].padrao and not chaves[b].padrao


def test_definir_e_remover_padrao(con):
    a = repo.adicionar_chave(con, "52998224725", "cpf", "52998224725")
    b = repo.adicionar_chave(con, "52998224725", "email", "f@x.com")
    repo.definir_padrao(con, b)
    assert [c.id for c in repo.listar_chaves(con, "52998224725") if c.padrao] == [b]
    repo.remover_chave(con, b)
    assert [c.id for c in repo.listar_chaves(con, "52998224725") if c.padrao] == [a]


def test_bonus(con):
    bid = repo.adicionar_bonus(con, "52998224725", "Comissão", Decimal("150.00"))
    assert repo.listar_bonus(con, "52998224725", True)[0].valor == Decimal("150.00")
    repo.alternar_bonus(con, bid)
    assert repo.listar_bonus(con, "52998224725", True) == []


def test_bonus_forma_pagamento(con):
    bid = repo.adicionar_bonus(con, "52998224725", "Vale", Decimal("80"), inclui_pix=False)
    assert repo.listar_bonus(con, "52998224725")[0].inclui_pix is False
    repo.alternar_pix_bonus(con, bid)
    assert repo.listar_bonus(con, "52998224725")[0].inclui_pix is True


def test_busca_por_cpf(con):
    assert repo.listar_funcionarios(con, "529.982")[0].nome == "FULANO"


def test_migra_banco_antigo(tmp_path):
    db = tmp_path / "antigo.db"
    c = sqlite3.connect(db)
    c.executescript("""
        CREATE TABLE bonus (id INTEGER PRIMARY KEY, cpf TEXT, descricao TEXT, valor TEXT,
                            ativo INTEGER DEFAULT 1);
        CREATE TABLE pagamentos (id INTEGER PRIMARY KEY AUTOINCREMENT, cpf TEXT, competencia TEXT,
                                 liquido TEXT, adicional TEXT, total TEXT, chave TEXT, arquivo TEXT,
                                 gerado_em TEXT, UNIQUE (cpf, competencia));
        CREATE TABLE pagamento_itens (id INTEGER PRIMARY KEY, pagamento_id INTEGER, descricao TEXT,
                                      valor TEXT, bonus_id INTEGER);
        INSERT INTO pagamentos (cpf, competencia, liquido, adicional, total, chave, arquivo)
        VALUES ('1', '10/2026', '100.00', '50.00', '150.00', 'k', 'a.pdf');
    """)
    c.commit()
    c.close()
    con = conectar(db)
    assert con.execute("SELECT total_pix, total_dinheiro FROM pagamentos").fetchone() == ("150.00", "0.00")
    colunas = {r[1] for r in con.execute("PRAGMA table_info(bonus)")}
    assert "inclui_pix" in colunas
    con.close()

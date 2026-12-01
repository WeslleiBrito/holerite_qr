import sqlite3
from pathlib import Path

from holerite_qr.infrastructure.paths import DB

__all__ = ["SCHEMA", "conectar"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS funcionarios (
    cpf           TEXT PRIMARY KEY,
    nome          TEXT NOT NULL,
    funcao        TEXT NOT NULL DEFAULT '',
    admissao      TEXT NOT NULL DEFAULT '',
    ativo         INTEGER NOT NULL DEFAULT 1,
    criado_em     TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    atualizado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS chaves_pix (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    cpf    TEXT NOT NULL REFERENCES funcionarios(cpf) ON DELETE CASCADE,
    tipo   TEXT NOT NULL,
    chave  TEXT NOT NULL UNIQUE,
    padrao INTEGER NOT NULL DEFAULT 0
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_chave_padrao ON chaves_pix(cpf) WHERE padrao = 1;

CREATE TABLE IF NOT EXISTS bonus (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    cpf        TEXT NOT NULL REFERENCES funcionarios(cpf) ON DELETE CASCADE,
    descricao  TEXT NOT NULL,
    valor      TEXT NOT NULL,
    ativo      INTEGER NOT NULL DEFAULT 1,
    inclui_pix INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS pagamentos (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    cpf            TEXT NOT NULL REFERENCES funcionarios(cpf),
    competencia    TEXT NOT NULL,
    liquido        TEXT NOT NULL,
    adicional      TEXT NOT NULL,
    total          TEXT NOT NULL,
    total_pix      TEXT NOT NULL DEFAULT '0.00',
    total_dinheiro TEXT NOT NULL DEFAULT '0.00',
    chave          TEXT NOT NULL,
    arquivo        TEXT NOT NULL,
    gerado_em      TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    UNIQUE (cpf, competencia)
);

CREATE TABLE IF NOT EXISTS pagamento_itens (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    pagamento_id INTEGER NOT NULL REFERENCES pagamentos(id) ON DELETE CASCADE,
    descricao    TEXT NOT NULL,
    valor        TEXT NOT NULL,
    bonus_id     INTEGER,
    inclui_pix   INTEGER NOT NULL DEFAULT 1
);
"""

# Colunas adicionadas depois da 1ª versão: (nome, definição, ajuste dos dados antigos)
_MIGRACOES = {
    "bonus": [("inclui_pix", "INTEGER NOT NULL DEFAULT 1", None)],
    "pagamento_itens": [("inclui_pix", "INTEGER NOT NULL DEFAULT 1", None)],
    "pagamentos": [
        ("total_pix", "TEXT NOT NULL DEFAULT '0.00'", "UPDATE pagamentos SET total_pix = total"),
        ("total_dinheiro", "TEXT NOT NULL DEFAULT '0.00'", None),
    ],
}


def _migrar(con: sqlite3.Connection) -> None:
    for tabela, colunas in _MIGRACOES.items():
        existentes = {r[1] for r in con.execute(f"PRAGMA table_info({tabela})")}
        for nome, definicao, ajuste in colunas:
            if nome not in existentes:
                con.execute(f"ALTER TABLE {tabela} ADD COLUMN {nome} {definicao}")
                if ajuste:
                    con.execute(ajuste)
    con.commit()


def conectar(caminho: Path | str = DB) -> sqlite3.Connection:
    con = sqlite3.connect(str(caminho))
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript(SCHEMA)
    _migrar(con)
    return con

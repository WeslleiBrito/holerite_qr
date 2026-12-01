import re
import sqlite3
from dataclasses import dataclass
from decimal import Decimal

from holerite_qr.domain.pagamento import ChavePix


@dataclass(frozen=True)
class Funcionario:
    cpf: str
    nome: str
    funcao: str
    admissao: str
    qtd_chaves: int = 0


@dataclass(frozen=True)
class Bonus:
    id: int
    cpf: str
    descricao: str
    valor: Decimal
    ativo: bool
    inclui_pix: bool = True


# ---------------------------------------------------------------- funcionários
def salvar_funcionario(con: sqlite3.Connection, cpf: str, nome: str, funcao: str, admissao: str) -> None:
    con.execute(
        """INSERT INTO funcionarios (cpf, nome, funcao, admissao) VALUES (?, ?, ?, ?)
           ON CONFLICT(cpf) DO UPDATE SET
               nome = excluded.nome, funcao = excluded.funcao, admissao = excluded.admissao,
               atualizado_em = datetime('now', 'localtime')""",
        (cpf, nome, funcao, admissao),
    )


def obter_funcionario(con: sqlite3.Connection, cpf: str) -> Funcionario | None:
    row = con.execute(
        """SELECT f.cpf, f.nome, f.funcao, f.admissao,
                  (SELECT COUNT(*) FROM chaves_pix c WHERE c.cpf = f.cpf)
           FROM funcionarios f WHERE f.cpf = ?""", (cpf,)).fetchone()
    return Funcionario(*row) if row else None


def listar_funcionarios(con: sqlite3.Connection, filtro: str = "") -> list[Funcionario]:
    condicoes, params = [], []
    texto = filtro.strip()
    if texto:
        condicoes.append("f.nome LIKE ?")
        params.append(f"%{texto}%")
        digitos = re.sub(r"\D", "", texto)
        if digitos:
            condicoes.append("f.cpf LIKE ?")
            params.append(f"%{digitos}%")
    where = f"WHERE {' OR '.join(condicoes)}" if condicoes else ""
    rows = con.execute(
        f"""SELECT f.cpf, f.nome, f.funcao, f.admissao,
                   (SELECT COUNT(*) FROM chaves_pix c WHERE c.cpf = f.cpf)
            FROM funcionarios f {where} ORDER BY f.nome""", params).fetchall()
    return [Funcionario(*r) for r in rows]


# ---------------------------------------------------------------- chaves PIX
def listar_chaves(con: sqlite3.Connection, cpf: str) -> list[ChavePix]:
    rows = con.execute(
        "SELECT id, tipo, chave, padrao FROM chaves_pix WHERE cpf = ? ORDER BY padrao DESC, id",
        (cpf,)).fetchall()
    return [ChavePix(r[0], r[1], r[2], bool(r[3])) for r in rows]


def adicionar_chave(con: sqlite3.Connection, cpf: str, tipo: str, chave: str, padrao: bool = False) -> int:
    primeira = con.execute("SELECT 1 FROM chaves_pix WHERE cpf = ? LIMIT 1", (cpf,)).fetchone() is None
    padrao = padrao or primeira
    if padrao:
        con.execute("UPDATE chaves_pix SET padrao = 0 WHERE cpf = ?", (cpf,))
    cur = con.execute("INSERT INTO chaves_pix (cpf, tipo, chave, padrao) VALUES (?, ?, ?, ?)",
                      (cpf, tipo, chave, int(padrao)))
    return int(cur.lastrowid)


def definir_padrao(con: sqlite3.Connection, chave_id: int) -> None:
    row = con.execute("SELECT cpf FROM chaves_pix WHERE id = ?", (chave_id,)).fetchone()
    if row is None:
        raise ValueError("Chave não encontrada.")
    con.execute("UPDATE chaves_pix SET padrao = 0 WHERE cpf = ?", (row[0],))
    con.execute("UPDATE chaves_pix SET padrao = 1 WHERE id = ?", (chave_id,))


def remover_chave(con: sqlite3.Connection, chave_id: int) -> None:
    row = con.execute("SELECT cpf, padrao FROM chaves_pix WHERE id = ?", (chave_id,)).fetchone()
    if row is None:
        return
    con.execute("DELETE FROM chaves_pix WHERE id = ?", (chave_id,))
    if row[1]:  # removeu a padrão: promove a mais antiga
        con.execute(
            """UPDATE chaves_pix SET padrao = 1
               WHERE id = (SELECT MIN(id) FROM chaves_pix WHERE cpf = ?)""", (row[0],))


# ---------------------------------------------------------------- bônus fixos
def listar_bonus(con: sqlite3.Connection, cpf: str, somente_ativos: bool = False) -> list[Bonus]:
    sql = "SELECT id, cpf, descricao, valor, ativo, inclui_pix FROM bonus WHERE cpf = ?"
    if somente_ativos:
        sql += " AND ativo = 1"
    rows = con.execute(sql + " ORDER BY id", (cpf,)).fetchall()
    return [Bonus(r[0], r[1], r[2], Decimal(r[3]), bool(r[4]), bool(r[5])) for r in rows]


def adicionar_bonus(con: sqlite3.Connection, cpf: str, descricao: str, valor: Decimal,
                    inclui_pix: bool = True) -> int:
    cur = con.execute("INSERT INTO bonus (cpf, descricao, valor, inclui_pix) VALUES (?, ?, ?, ?)",
                      (cpf, descricao, str(valor), int(inclui_pix)))
    return int(cur.lastrowid)


def alternar_bonus(con: sqlite3.Connection, bonus_id: int) -> None:
    con.execute("UPDATE bonus SET ativo = 1 - ativo WHERE id = ?", (bonus_id,))


def alternar_pix_bonus(con: sqlite3.Connection, bonus_id: int) -> None:
    con.execute("UPDATE bonus SET inclui_pix = 1 - inclui_pix WHERE id = ?", (bonus_id,))


def remover_bonus(con: sqlite3.Connection, bonus_id: int) -> None:
    con.execute("DELETE FROM bonus WHERE id = ?", (bonus_id,))

import sqlite3
from decimal import Decimal

from holerite_qr.domain.pagamento import Adicional, Pagamento
from holerite_qr.domain.relatorio import LinhaRelatorio


def registrar(con: sqlite3.Connection, p: Pagamento, arquivo: str) -> int:
    h = p.holerite
    con.execute(
        """INSERT INTO pagamentos (cpf, competencia, liquido, adicional, total, total_pix,
                                   total_dinheiro, chave, arquivo)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT(cpf, competencia) DO UPDATE SET
               liquido = excluded.liquido, adicional = excluded.adicional, total = excluded.total,
               total_pix = excluded.total_pix, total_dinheiro = excluded.total_dinheiro,
               chave = excluded.chave, arquivo = excluded.arquivo,
               gerado_em = datetime('now', 'localtime')""",
        (h.cpf, h.competencia, str(h.liquido), str(p.adicional), str(p.total), str(p.total_pix),
         str(p.total_dinheiro), p.chave.chave if p.chave else "", arquivo),
    )
    pid = con.execute("SELECT id FROM pagamentos WHERE cpf = ? AND competencia = ?",
                      (h.cpf, h.competencia)).fetchone()[0]
    con.execute("DELETE FROM pagamento_itens WHERE pagamento_id = ?", (pid,))
    con.executemany(
        """INSERT INTO pagamento_itens (pagamento_id, descricao, valor, bonus_id, inclui_pix)
           VALUES (?, ?, ?, ?, ?)""",
        [(pid, a.descricao, str(a.valor), a.bonus_id, int(a.inclui_pix)) for a in p.adicionais],
    )
    return int(pid)


def itens_salvos(con: sqlite3.Connection, cpf: str, competencia: str) -> list[Adicional] | None:
    """Itens de uma competência já gerada. None = nunca gerada."""
    row = con.execute("SELECT id FROM pagamentos WHERE cpf = ? AND competencia = ?",
                      (cpf, competencia)).fetchone()
    if row is None:
        return None
    rows = con.execute(
        """SELECT descricao, valor, bonus_id, inclui_pix FROM pagamento_itens
           WHERE pagamento_id = ? ORDER BY id""", (row[0],)).fetchall()
    return [Adicional(r[0], Decimal(r[1]), r[2], bool(r[3])) for r in rows]


def competencias(con: sqlite3.Connection) -> list[str]:
    """Competências registradas, da mais recente para a mais antiga (MM/AAAA)."""
    rows = con.execute("SELECT DISTINCT competencia FROM pagamentos").fetchall()
    return sorted((r[0] for r in rows), key=lambda c: (c[3:], c[:2]), reverse=True)


def relatorio(con: sqlite3.Connection, competencia: str = "") -> list[LinhaRelatorio]:
    """Totais por funcionário. competencia vazia = soma de todas."""
    sql = """SELECT p.cpf, COALESCE(f.nome, p.cpf), p.liquido, p.total_pix, p.total_dinheiro
             FROM pagamentos p LEFT JOIN funcionarios f ON f.cpf = p.cpf"""
    params: tuple = ()
    if competencia:
        sql += " WHERE p.competencia = ?"
        params = (competencia,)
    linhas: dict[str, LinhaRelatorio] = {}
    for cpf, nome, liq, tpix, tdin in con.execute(sql, params):
        linha = linhas.setdefault(cpf, LinhaRelatorio(cpf, nome))
        liquido = Decimal(liq)
        linha.liquido += liquido
        linha.bonus_pix += Decimal(tpix) - liquido
        linha.bonus_dinheiro += Decimal(tdin)
        linha.meses += 1
    return sorted(linhas.values(), key=lambda x: x.nome)

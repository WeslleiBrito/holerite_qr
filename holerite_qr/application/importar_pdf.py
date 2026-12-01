import sqlite3
from pathlib import Path

from holerite_qr.domain.holerite import Holerite
from holerite_qr.domain.pagamento import Adicional, Pagamento, chave_padrao
from holerite_qr.infrastructure.database import funcionarios_repository as frepo
from holerite_qr.infrastructure.database import pagamentos_repository as prepo
from holerite_qr.infrastructure.database.conexao import conectar
from holerite_qr.infrastructure.pdf import extrator


def importar(caminho: Path, banco: Path) -> list[Pagamento]:
    holerites = extrator.extrair(caminho)
    if not holerites:
        raise extrator.ErroExtracao("Nenhum holerite encontrado neste PDF.")
    con = conectar(banco)
    try:
        with con:
            for h in holerites:
                frepo.salvar_funcionario(con, h.cpf, h.nome, h.funcao, h.admissao)
        return [montar(con, h) for h in holerites]
    finally:
        con.close()


def _de_bonus(b: frepo.Bonus) -> Adicional:
    return Adicional(b.descricao, b.valor, b.id, b.inclui_pix)


def montar(con: sqlite3.Connection, h: Holerite) -> Pagamento:
    chaves = frepo.listar_chaves(con, h.cpf)
    salvos = prepo.itens_salvos(con, h.cpf, h.competencia)
    if salvos is not None:  # competência já gerada: retoma os mesmos adicionais
        return Pagamento(h, chaves, chave_padrao(chaves), salvos)
    adicionais = [_de_bonus(b) for b in frepo.listar_bonus(con, h.cpf, somente_ativos=True)]
    return Pagamento(h, chaves, chave_padrao(chaves), adicionais)


def sincronizar(con: sqlite3.Connection, p: Pagamento) -> None:
    """Atualiza chaves e bônus fixos após mudanças no cadastro, mantendo itens manuais."""
    cpf = p.holerite.cpf
    p.chaves = frepo.listar_chaves(con, cpf)
    if not any(c.id == p.chave_id for c in p.chaves):
        p.chave_id = chave_padrao(p.chaves)
    ativos = {b.id: b for b in frepo.listar_bonus(con, cpf, somente_ativos=True)}
    p.adicionais = [a for a in p.adicionais if a.bonus_id is None or a.bonus_id in ativos]
    presentes = {a.bonus_id for a in p.adicionais}
    for bid, b in ativos.items():
        if bid not in presentes and bid not in p.bonus_ignorados:
            p.adicionais.append(_de_bonus(b))

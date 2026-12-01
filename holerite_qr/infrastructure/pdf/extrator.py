import re
from decimal import Decimal
from pathlib import Path

import fitz

from holerite_qr.domain import cpf as cpf_util
from holerite_qr.domain.dinheiro import de_br, para_br
from holerite_qr.domain.holerite import Holerite

_VAL = r"(\d{1,3}(?:\.\d{3})*,\d{2})"
_CPF = re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}")
_NOME = re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\s*\n\s*([^\n\d]+?)\s*\n")
_COMP = re.compile(r"COMPET[ÊE]NCIA:\s*\d{2}/(\d{2}/\d{4})\s*at[ée]\s*\d{2}/\d{2}/\d{4}\s*(\d{2}/\d{2}/\d{4})?")
_FUNCAO = re.compile(r"CPF:\s*(.+?)\s*FUN[ÇC][ÃA]O:")
_LIQ = re.compile(r"ASSINATURA DO FUNCION[ÁA]RIO\s*\n\s*" + _VAL + r"\s*\n\s*" + _VAL)
_VENC = re.compile(_VAL + r"\s*\n\s*_{2,}/")
_DINHEIRO = re.compile(r"^\d{1,3}(?:\.\d{3})*,\d{2}$")


class ErroExtracao(ValueError):
    pass


def _identificacao(texto: str, pagina: int) -> dict | None:
    m_cpf = _CPF.search(texto)
    if not m_cpf:
        return None
    m_nome, m_comp, m_func = _NOME.search(texto), _COMP.search(texto), _FUNCAO.search(texto)
    return {
        "pagina": pagina,
        "cpf": cpf_util.normalizar(m_cpf.group()),
        "nome": m_nome.group(1).strip() if m_nome else "",
        "funcao": m_func.group(1).strip() if m_func else "",
        "competencia": m_comp.group(1) if m_comp else "",
        "admissao": (m_comp.group(2) or "") if m_comp else "",
    }


def _montar(ident: dict, venc: Decimal, desc: Decimal, liq: Decimal) -> Holerite:
    pag = ident["pagina"] + 1
    if venc - desc != liq:
        raise ErroExtracao(f"Página {pag}: líquido {para_br(liq)} não confere com "
                           f"vencimentos − descontos ({para_br(venc - desc)}).")
    if liq <= 0:
        raise ErroExtracao(f"Página {pag}: líquido zerado ou negativo.")
    return Holerite(**ident, vencimentos=venc, descontos=desc, liquido=liq)


def ler_texto(texto: str, pagina: int = 0) -> Holerite | None:
    """Lê o layout pelo fluxo de texto. None = página sem holerite."""
    ident = _identificacao(texto, pagina)
    if ident is None:
        return None
    m_liq, m_venc = _LIQ.search(texto), _VENC.search(texto)
    if not (m_liq and m_venc):
        raise ErroExtracao(f"Página {pagina + 1}: totais não encontrados no texto.")
    return _montar(ident, de_br(m_venc.group(1)), de_br(m_liq.group(1)), de_br(m_liq.group(2)))


def _valor_perto(page: fitz.Page, rotulo: str) -> Decimal | None:
    """Valor monetário logo abaixo ou à direita do rótulo (primeira via)."""
    alvos = sorted(page.search_for(rotulo), key=lambda r: (r.y0, r.x0))
    if not alvos:
        return None
    a, melhor, menor = alvos[0], None, float("inf")
    for x0, y0, x1, y1, palavra, *_ in page.get_text("words"):
        if not _DINHEIRO.match(palavra):
            continue
        cx = (x0 + x1) / 2
        if abs((y0 + y1) / 2 - (a.y0 + a.y1) / 2) < 4 and x0 >= a.x1:
            d = x0 - a.x1
        elif y0 >= a.y1 - 1 and a.x0 - 30 <= cx <= a.x1 + 30:
            d = y0 - a.y1
        else:
            continue
        if d < menor:
            melhor, menor = palavra, d
    return de_br(melhor) if melhor else None


def _ler_por_posicao(page: fitz.Page, texto: str, pagina: int) -> Holerite | None:
    ident = _identificacao(texto, pagina)
    if ident is None:
        return None
    liq = _valor_perto(page, "TOTAL LÍQUIDO")
    venc = _valor_perto(page, "Total de Vencimentos")
    desc = _valor_perto(page, "Total de Descontos")
    if None in (liq, venc, desc):
        raise ErroExtracao(f"Página {pagina + 1}: não foi possível localizar os totais.")
    return _montar(ident, venc, desc, liq)


def extrair(caminho: Path | str) -> list[Holerite]:
    holerites: list[Holerite] = []
    with fitz.open(caminho) as doc:
        for pno, page in enumerate(doc):
            texto = page.get_text()
            try:
                h = ler_texto(texto, pno)
            except ErroExtracao:
                h = _ler_por_posicao(page, texto, pno)
            if h:
                holerites.append(h)
    return holerites

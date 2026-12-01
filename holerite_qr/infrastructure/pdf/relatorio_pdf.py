from datetime import datetime
from pathlib import Path

import fitz

from holerite_qr.domain import cpf as cpf_util
from holerite_qr.domain.dinheiro import para_br
from holerite_qr.domain.relatorio import LinhaRelatorio, totalizar

LARGURA, ALTURA = fitz.paper_size("a4-l")
MARGEM = 36
ALTURA_LINHA = 16
# (título, largura, alinhado à direita) — soma = LARGURA - 2 * MARGEM
COLUNAS = (
    ("Funcionário", 220, False), ("CPF", 90, False), ("Líquido", 70, True),
    ("Bônus PIX", 70, True), ("Bônus dinheiro", 80, True), ("Total PIX", 75, True),
    ("Total dinheiro", 80, True), ("Total geral", 85, True),
)


def _cortar(texto: str, limite: float, fonte: str, tamanho: float) -> str:
    while texto and fitz.get_text_length(texto, fontname=fonte, fontsize=tamanho) > limite:
        texto = texto[:-1]
    return texto


def _valores(l: LinhaRelatorio) -> list[str]:
    return [l.nome, cpf_util.formatar(l.cpf) if l.cpf else "",
            *(para_br(v) for v in (l.liquido, l.bonus_pix, l.bonus_dinheiro,
                                   l.total_pix, l.total_dinheiro, l.total))]


def _linha(page: fitz.Page, y: float, valores: list[str], fonte: str = "helv", tamanho: float = 9) -> None:
    x = MARGEM
    for (_, largura, direita), texto in zip(COLUNAS, valores):
        texto = _cortar(texto, largura - 6, fonte, tamanho)
        dx = largura - 4 - fitz.get_text_length(texto, fontname=fonte, fontsize=tamanho) if direita else 2
        page.insert_text((x + dx, y), texto, fontname=fonte, fontsize=tamanho)
        x += largura


def _nova_pagina(doc: fitz.Document, titulo: str) -> tuple[fitz.Page, float]:
    page = doc.new_page(width=LARGURA, height=ALTURA)
    page.insert_text((MARGEM, MARGEM + 10), titulo, fontname="hebo", fontsize=14)
    page.insert_text((MARGEM, MARGEM + 26), f"Emitido em {datetime.now():%d/%m/%Y %H:%M}",
                     fontname="helv", fontsize=8, color=(0.4, 0.4, 0.4))
    _linha(page, MARGEM + 50, [c[0] for c in COLUNAS], "hebo")
    page.draw_line((MARGEM, MARGEM + 55), (LARGURA - MARGEM, MARGEM + 55))
    return page, MARGEM + 70


def exportar(destino: Path | str, linhas: list[LinhaRelatorio], titulo: str) -> None:
    doc = fitz.open()
    try:
        page, y = _nova_pagina(doc, titulo)
        for linha in linhas:
            if y > ALTURA - MARGEM - 30:
                page, y = _nova_pagina(doc, titulo)
            _linha(page, y, _valores(linha))
            y += ALTURA_LINHA
        page.draw_line((MARGEM, y - 10), (LARGURA - MARGEM, y - 10))
        _linha(page, y + 2, _valores(totalizar(linhas)), "hebo")
        doc.save(str(destino), garbage=3, deflate=True)
    finally:
        doc.close()

import fitz

from holerite_qr.infrastructure.pdf.posicionador import encontrar, regiao_primeira_via


def _pagina():
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)
    for topo in (20, 441):
        page.draw_rect(fitz.Rect(20, topo, 575, topo + 380), color=(0, 0, 0))
        page.insert_text((30, topo + 20), "Demonstrativo de Pagamento de Salario", fontsize=10)
        for i in range(8):
            page.insert_text((30, topo + 50 + i * 20), "LINHA DE CONTEUDO " * 5, fontsize=8)
    return doc, page


def test_qr_na_primeira_via_inferior_direita():
    doc, page = _pagina()
    regiao = regiao_primeira_via(page)
    assert regiao.y1 <= 441
    r = encontrar(page, regiao)
    assert r is not None
    assert r.x0 > 297 and r.y0 > 200
    assert r.x1 < 575 and r.y1 < 400
    doc.close()


def test_reaproveita_posicao_preferida():
    doc, page = _pagina()
    regiao = regiao_primeira_via(page)
    r = encontrar(page, regiao)
    pref = (r.x0 - regiao.x0, r.y0 - regiao.y0, r.width)
    assert encontrar(page, regiao, pref) == r
    doc.close()

import io
from pathlib import Path

import fitz
import qrcode

from holerite_qr.infrastructure.pdf.posicionador import encontrar, regiao_primeira_via


def qr_png(conteudo: str) -> bytes:
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=2)
    qr.add_data(conteudo)
    qr.make(fit=True)
    buf = io.BytesIO()
    qr.make_image(fill_color="black", back_color="white").save(buf, format="PNG")
    return buf.getvalue()


def inserir_qrcodes(origem: Path, destino: Path, itens: dict[int, str]) -> list[int]:
    """itens = {página: payload}. Devolve as páginas sem espaço livre."""
    falhas: list[int] = []
    preferida = None
    with fitz.open(origem) as doc:
        for pno in sorted(itens):
            page = doc[pno]
            regiao = regiao_primeira_via(page)
            rect = encontrar(page, regiao, preferida)
            if rect is None:
                falhas.append(pno)
                continue
            page.insert_image(rect, stream=qr_png(itens[pno]))
            preferida = (rect.x0 - regiao.x0, rect.y0 - regiao.y0, rect.width)
        doc.save(destino, garbage=3, deflate=True)
    return falhas

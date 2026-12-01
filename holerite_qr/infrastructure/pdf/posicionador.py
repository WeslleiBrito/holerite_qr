import fitz
import numpy as np

ESCALA = 2.0            # pixels por ponto PDF
LIMIAR = 235            # cinza abaixo disso = tinta
MARGEM = 4.0            # folga ao redor do QR (pt)
TAMANHOS = (90.0, 80.0, 70.0, 60.0, 50.0)
_RESERVAS = ("ASSINATURA DO FUNCION", "____/")  # área de assinatura/data nunca recebe QR


def regiao_primeira_via(page: fitz.Page) -> fitz.Rect:
    """Recorte da 1ª via (vias empilhadas ou lado a lado)."""
    r = page.rect
    cab = sorted(page.search_for("Demonstrativo de Pagamento"), key=lambda q: (round(q.y0), q.x0))
    if len(cab) >= 2:
        a, b = cab[0], cab[1]
        if abs(b.y0 - a.y0) >= abs(b.x0 - a.x0):
            return fitz.Rect(r.x0, r.y0, r.x1, b.y0 - (a.y0 - r.y0))
        return fitz.Rect(r.x0, r.y0, b.x0 - (a.x0 - r.x0), r.y1)
    if r.width > r.height:
        return fitz.Rect(r.x0, r.y0, r.x0 + r.width / 2, r.y1)
    return fitz.Rect(r.x0, r.y0, r.x1, r.y0 + r.height / 2)


def _marcar(ocup: np.ndarray, regiao: fitz.Rect, area: fitz.Rect) -> None:
    h, w = ocup.shape
    x0 = max(0, int((area.x0 - regiao.x0) * ESCALA))
    y0 = max(0, int((area.y0 - regiao.y0) * ESCALA))
    x1 = min(w, int((area.x1 - regiao.x0) * ESCALA) + 1)
    y1 = min(h, int((area.y1 - regiao.y0) * ESCALA) + 1)
    if x1 > x0 and y1 > y0:
        ocup[y0:y1, x0:x1] = True


def _ocupacao(page: fitz.Page, regiao: fitz.Rect) -> np.ndarray:
    pix = page.get_pixmap(matrix=fitz.Matrix(ESCALA, ESCALA), clip=regiao,
                          colorspace=fitz.csGRAY, alpha=False)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.stride)[:, :pix.width]
    ocup = img < LIMIAR
    for termo in _RESERVAS:
        for q in page.search_for(termo, clip=regiao):
            _marcar(ocup, regiao, fitz.Rect(q.x0 - 10, q.y0 - 35, q.x1 + 10, q.y1 + 2))
    return ocup


def _integral(ocup: np.ndarray) -> np.ndarray:
    ii = np.zeros((ocup.shape[0] + 1, ocup.shape[1] + 1), dtype=np.int64)
    ii[1:, 1:] = ocup.astype(np.int64).cumsum(0).cumsum(1)
    return ii


def _livre(ii, regiao, rect, caixa) -> bool:
    m = MARGEM
    x0 = int((rect.x0 - m - regiao.x0) * ESCALA)
    y0 = int((rect.y0 - m - regiao.y0) * ESCALA)
    x1 = int(np.ceil((rect.x1 + m - regiao.x0) * ESCALA))
    y1 = int(np.ceil((rect.y1 + m - regiao.y0) * ESCALA))
    cx0, cy0, cx1, cy1 = caixa
    if x0 < cx0 or y0 < cy0 or x1 > cx1 or y1 > cy1:
        return False
    return int(ii[y1, x1] - ii[y0, x1] - ii[y1, x0] + ii[y0, x0]) == 0


def _melhor(ii, regiao, lado, caixa) -> fitz.Rect | None:
    """Janela livre mais à direita e mais abaixo dentro da área impressa."""
    s = int(np.ceil((lado + 2 * MARGEM) * ESCALA))
    cx0, cy0, cx1, cy1 = caixa
    if cx1 - cx0 < s or cy1 - cy0 < s:
        return None
    soma = (ii[cy0 + s:cy1 + 1, cx0 + s:cx1 + 1] - ii[cy0:cy1 - s + 1, cx0 + s:cx1 + 1]
            - ii[cy0 + s:cy1 + 1, cx0:cx1 - s + 1] + ii[cy0:cy1 - s + 1, cx0:cx1 - s + 1])
    livres = np.argwhere(soma == 0)
    if len(livres) == 0:
        return None
    py, px = livres[:, 0] + cy0, livres[:, 1] + cx0
    pontuacao = (px - cx0) / max(cx1 - cx0 - s, 1) + (py - cy0) / max(cy1 - cy0 - s, 1)
    i = int(np.argmax(pontuacao))
    m = MARGEM * ESCALA
    x0 = regiao.x0 + (px[i] + m) / ESCALA
    y0 = regiao.y0 + (py[i] + m) / ESCALA
    return fitz.Rect(x0, y0, x0 + lado, y0 + lado)


def encontrar(page: fitz.Page, regiao: fitz.Rect,
              preferida: tuple[float, float, float] | None = None) -> fitz.Rect | None:
    """preferida = (dx, dy, lado) relativo à região: mantém todos na mesma posição quando cabe."""
    ocup = _ocupacao(page, regiao)
    if not ocup.any():
        return None
    ys, xs = np.nonzero(ocup)
    caixa = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    ii = _integral(ocup)
    if preferida:
        dx, dy, lado = preferida
        r = fitz.Rect(regiao.x0 + dx, regiao.y0 + dy, regiao.x0 + dx + lado, regiao.y0 + dy + lado)
        if _livre(ii, regiao, r, caixa):
            return r
    for lado in TAMANHOS:
        r = _melhor(ii, regiao, lado, caixa)
        if r is not None:
            return r
    return None

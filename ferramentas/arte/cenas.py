"""Os doze padrões do livro de amostras. Cada um parte do anterior: gota, vaivém, pente fino, curva, caracol e, no fim, o pavão com ocelos.
meio = o mesmo tanque antes da última passada, ainda molhado; pronto = a folha impressa."""
from colagem import *
from PIL import Image
W, H = 620, 446; CX = (-90, -90, W + 90, H + 90)
def tanque(n):
    """(Banho, quantas operações já foram feitas quando o mundo está aberto)"""
    A = ["azul", "turquesa", "anil"]; b = Banho(100 + n, {1: "marfim", 2: "anil", 3: "creme", 4: "marfim", 5: "azul", 6: "marfim", 7: "verde", 8: "marfim", 9: "vinho", 10: "anil", 11: "marfim", 12: "verde"}[n]); k = None
    if n == 1: [b.gota(*q) for q in ((150, 150, 96, "azul"), (420, 130, 78, "mel"), (300, 330, 88, "vinho"), (476, 322, 66, "turquesa"), (110, 370, 52, "verde"))]; b.chuva(9, CX, 24, ["marfim", "anil", "mel"], .4); k = 5
    if n == 2: b.chuva(70, CX, 34, ["turquesa", "mel", "azul", "vinho", "marfim"], .4).chuva(130, CX, 9, ["noite", "marfim", "ouro"], .5); k = 40
    if n == 3:
        for j in range(5):
            for i in range(7):
                for c, q in ((["azul", "vinho", "verde", "ouro"][(i + j * 2) % 4], 34), ("marfim", 17), (["mel", "turquesa", "vinho"][(i + j) % 3], 14)): b.gota(-10 + i * 106 + (j % 2) * 53, 10 + j * 106, q, c)
        k = 60
    if n == 4: b.chuva(210, CX, 29, ["azul", "marfim", "vinho", "mel", "turquesa", "anil"], .3); k = len(b.ops); b.vaivem(90, 74, 130, 15)
    if n == 5: b.chuva(230, CX, 21, ["marfim", "turquesa", "mel", "anil", "vinho"], .3).vaivem(90, 78, 120, 16); k = len(b.ops); b.pente(0, 15, 62, 3)
    if n == 6: b.chuva(230, CX, 28, ["verde", "marfim", "mel", "azul", "marfim", "vinho"], .3).vaivem(90, 78, 120, 16).pente(0, 14, 56, 3); k = len(b.ops); b.pente(180, 84, 84, 13)
    if n == 7: b.chuva(120, (-90, -90, W / 2, H + 90), 24, ["azul", "marfim", "turquesa", "anil"], .3).chuva(120, (W / 2, -90, W + 90, H + 90), 24, ["mel", "vinho", "marfim", "ouro"], .3); k = len(b.ops); b.vaivem(0, 62, 170, 12).pente(90, 16, 40, 3)
    if n == 8: b.chuva(230, CX, 21, ["turquesa", "marfim", "azul", "mel", "verde", "anil"], .3).vaivem(0, 60, 90, 13).pente(90, 13, 44, 2.6); k = len(b.ops); [b.risco(0, 40 + i * 92, 150 if i % 2 else -150, 15) for i in range(5)]
    if n == 9: b.chuva(230, CX, 21, ["mel", "marfim", "rosa", "azul", "vinho", "marfim"], .3).vaivem(90, 70, 110, 15).pente(0, 13, 48, 3); k = len(b.ops); b.onda(58, 15, 92).onda(-32, 10, 124, 1.2)
    if n == 10:
        b.chuva(230, CX, 21, ["marfim", "turquesa", "mel", "azul", "vinho"], .3).vaivem(90, 70, 110, 15).pente(0, 12, 46, 3); k = len(b.ops)
        for j in range(3):
            for i in range(4): b.caracol(78 + i * 155, 74 + j * 149, 80, 6.6)
    if n == 11: b.chuva(240, CX, 28, ["vinho", "marfim", "mel", "anil", "marfim", "verde"], .3).vaivem(90, 74, 120, 15).pente(0, 14, 56, 3); k = len(b.ops); b.onda(90, 20, 124).pente(90, 62, 58, 9).onda(90, -20, 124).pente(270, 62, 58, 9, 31)
    if n == 12:
        b.chuva(260, CX, 20, ["verde", "ouro", "turquesa", "marfim", "bronze", "azul"], .3).vaivem(90, 62, 110, 14).pente(0, 12, 46, 2.6).onda(90, 24, 155).pente(90, 77.5, 70, 10).onda(90, -24, 155).pente(270, 77.5, 70, 10, 38.75); k = len(b.ops)
        for j in range(3):
            for i in range(4 + j % 2): 
                x, y = 78 + i * 155 - (j % 2) * 77.5, 76 + j * 147
                for c, q in (("ouro", 17), ("verde", 17), ("bronze", 15), ("turquesa", 20), ("noite", 17)): b.gota(x, y, q, c)
        b.pente(270, 77.5, 24, 5, 0.5)
    return b, k

def beira_rasgada(w, h, m, sem, am=2.2):
    """Contorno de folha feita à mão: a beira não é reta."""
    r = np.random.default_rng(sem); p = []
    for (x0, y0), (x1, y1) in (((m, m), (w - m, m)), ((w - m, m), (w - m, h - m)), ((w - m, h - m), (m, h - m)), ((m, h - m), (m, m))):
        k = max(4, int(math.hypot(x1 - x0, y1 - y0) / 11)); 
        for i in range(k): p.append((x0 + (x1 - x0) * i / k + r.normal(0, am * .5), y0 + (y1 - y0) * i / k + r.normal(0, am * .5)))
    return suave(p, True, 4)
def cena(n, estado, S=1.6):
    C = Colagem(W, H, S, 300 + n); b, k = tanque(n)
    if estado == "sem":  # folha em branco, com o desenho só marcado a lápis
        C.peca(beira_rasgada(W, H, 9, n), "marfim", volume=.05, beira=0, sombra=0, raio=6)
        for i in range(3): e = elipse(W / 2, H / 2, 56 + i * 44, 40 + i * 32, 0, 90); e = e + np.random.default_rng(n * 7 + i).normal(0, .4, e.shape); [C.peca(tira(e[a:a + 6], [.7, .7]), "cinza", volume=0, beira=0, sombra=0, alfa=.55) for a in range(0, 84, 9)]
        return C
    if estado == "meio":  # a tinta ainda está na água, dentro da bandeja
        b.ops = b.ops[:k]; b.cores = b.cores[:max([int(o[4]) for o in b.ops if o[0] == GOTA]) + 1]
        C.peca(np.array([(4, 4), (W - 4, 4), (W - 4, H - 4), (4, H - 4)]), P_madeira(), volume=.3, beira=0, sombra=0, raio=7)
        C.peca(np.array([(30, 30), (W - 30, 30), (W - 30, H - 30), (30, H - 30)]), b, volume=0, beira=0, sombra=0, veio=.3)
        h, w = C.im.shape[:2]; yy, xx = np.mgrid[0:h, 0:w] / S; dn = np.minimum.reduce([xx - 30, yy - 30, W - 30 - xx, H - 30 - yy]); den = dn > 0
        C.im[..., :3] *= np.where(den, 1 - .5 * np.exp(-np.minimum(xx - 30, yy - 30).clip(0) / 7), 1)[..., None]  # sombra da borda na água
        o = (np.sin((xx * .8 + yy) / 46 + 1.6 * np.sin(yy / 63 + n) + .9 * np.sin(xx / 88)) * .5 + .5) ** 14 * den * .34; C.im[..., :3] = C.im[..., :3] * (1 - o[..., None]) + o[..., None]; return C
    C.peca(beira_rasgada(W, H, 9, n), "marfim", volume=.05, beira=0, sombra=0, raio=6); C.peca(beira_rasgada(W, H, 17, n + 50, 3), b, volume=0, beira=0, sombra=0, veio=.55)
    a = ruido(C.im.shape[0], C.im.shape[1], 3, n) ; f = (a > .62)[..., None] * .35; C.im[..., :3] = C.im[..., :3] * (1 - f) + COR["marfim"] * f * C.im[..., 3:]; return C
from functools import lru_cache
@lru_cache(None)
def P_madeira(cor=("castanho", "cafe", "folha", "castanho")): return Banho(33, "castanho").chuva(260, (-20, -20, 760, 560), 9, list(cor), .3).pente(0, 9, 120, 3)
if __name__ == "__main__":
    import sys; from concurrent.futures import ProcessPoolExecutor
    def f(a): return cena(*a, 1).solta()
    L = [(n, e) for e in ("sem", "meio", "pronto") for n in range(1, 13) if e != "sem" or n < 3]
    with ProcessPoolExecutor(4) as ex: R_ = list(ex.map(f, L))
    o = Image.new("RGB", (6 * 330, 5 * 240), "#f6eeda")
    for i, im in enumerate(R_): j = i if i < 2 else i + 4; im = im.resize((320, 230), Image.LANCZOS); o.paste(im, ((j % 6) * 330, (j // 6) * 240), im)
    o.save("/root/arte/cenas.png")

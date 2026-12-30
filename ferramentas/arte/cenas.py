"""Os doze padrões do livro de amostras. Cada um parte do anterior: gota, vaivém, pente fino, curva, caracol e, no fim, o pavão com ocelos.
meio = o mesmo tanque antes da última passada, ainda molhado; pronto = a folha impressa."""
from colagem import *
from PIL import Image
W, H = 620, 446; CX = (-90, -90, W + 90, H + 90)
def tanque(n):
    """(Banho, quantas operações já foram feitas quando o mundo está aberto)"""
    A = ["azul", "turquesa", "anil"]; b = Banho(100 + n, {1: "marfim", 2: "anil", 3: "creme", 4: "marfim", 5: "azul", 6: "marfim", 7: "verde", 8: "marfim", 9: "vinho", 10: "anil", 11: "marfim", 12: "verde"}[n]); k = None
    if n == 1:  # suminagashi: tinta e água alternadas no mesmo ponto viram anéis, e a água entorta todos juntos
        r = np.random.default_rng(8)
        for x, y, m, q, cs in ((214, 236, 13, 38, ("azul", "marfim", "anil", "marfim")), (470, 330, 12, 36, ("anil", "marfim", "turquesa", "marfim")), (424, 92, 10, 32, ("vinho", "marfim", "rosa", "marfim")), (54, 420, 8, 30, ("mel", "marfim", "ouro", "marfim")), (664, 130, 9, 32, ("azul", "marfim", "anil", "marfim")), (96, 18, 8, 28, ("verde", "marfim", "turquesa", "marfim"))):
            for i in range(m): b.gota(x + r.normal(0, 4), y + r.normal(0, 4), q * r.uniform(.6, 1.25), cs[i % len(cs)])
        b.risco(24, 160, 46, 70).risco(-38, 330, -54, 60).onda(68, 12, 190, .6); k = len(b.ops); b.onda(-20, 9, 104, 2).onda(80, 5, 62, 1)
        for _ in range(30): b.gota(r.uniform(0, W), r.uniform(0, H), r.uniform(1.4, 4.2), ["azul", "anil", "vinho", "mel"][int(r.integers(4))])
    if n == 2:  # pedra: cada gota tem um fio claro em volta, elas se espremem, e o fio que sobra é o veio
        r = np.random.default_rng(22); pts = []
        while len(pts) < 150: pts.append(max(((r.uniform(-80, W + 80), r.uniform(-80, H + 80)) for _ in range(7)), key=lambda p: min([math.hypot(p[0] - a, p[1] - c) for a, c in pts[-90:]] or [0])))
        for i, (x, y) in enumerate(pts):
            q = 33 * math.exp(r.normal(0, .34)); b.gota(x, y, q * .42, "marfim" if i % 3 else "mel"); b.gota(x + r.normal(0, 2), y + r.normal(0, 2), q, ["azul", "anil", "azul", "azul", "turquesa", "anil", "azul", "vinho"][i % 8])
            if i % 2: b.gota(x + r.normal(0, q * .3), y + r.normal(0, q * .3), q * .30, ["anil", "azul", "ceu"][i % 3])
            if i == 74: b.onda(20, 9, 120, 1); k = len(b.ops)
        b.onda(75, 8, 128, 2).onda(10, 6, 84); b.chuva(170, CX, 2.2, ["marfim", "noite", "mel"], .5)
    if n == 3:
        r = np.random.default_rng(31); pts = []  # gota dentro de gota, de tamanhos bem diferentes, encostadas até perder o redondo
        while len(pts) < 74:
            p = max(((r.uniform(-60, W + 60), r.uniform(-60, H + 60)) for _ in range(9)), key=lambda p: min([math.hypot(p[0] - a, p[1] - c) for a, c in pts] or [0])); pts.append(p)
        for i, (x, y) in enumerate(pts):
            q = 30 * math.exp(r.normal(0, .42)); c = ["verde", "azul", "verde", "vinho", "anil", "verde", "ouro"][i % 7]
            for d, f in ((c, 1), ("marfim", .55), (["mel", "turquesa", "noite"][i % 3], .5), ("noite" if i % 3 else "vinho", .3)): b.gota(x + r.normal(0, q * .10), y + r.normal(0, q * .10), q * f, d)
        k = len(b.ops) // 2; b.onda(35, 7, 150).chuva(70, CX, 2.4, ["marfim", "noite"], .4)
    if n == 4: b.chuva(210, CX, 29, ["azul", "marfim", "vinho", "mel", "turquesa", "anil"], .3); k = len(b.ops) + 1; b.vaivem(90, 74, 130, 15)
    if n == 5: b.chuva(230, CX, 21, ["marfim", "turquesa", "mel", "anil", "vinho"], .3).vaivem(90, 78, 120, 16); k = len(b.ops); b.pente(0, 15, 62, 3)
    if n == 6: b.chuva(230, CX, 28, ["verde", "marfim", "mel", "azul", "marfim", "vinho"], .3).vaivem(90, 78, 120, 16).pente(0, 14, 56, 3); k = len(b.ops); b.pente(180, 84, 84, 13)
    if n == 7: b.chuva(120, (-90, -90, W / 2, H + 90), 24, ["azul", "marfim", "turquesa", "anil"], .3).chuva(120, (W / 2, -90, W + 90, H + 90), 24, ["mel", "vinho", "marfim", "ouro"], .3); k = len(b.ops) + 1; b.vaivem(0, 62, 170, 12).pente(90, 16, 40, 3)
    if n == 8: b.chuva(230, CX, 21, ["turquesa", "marfim", "azul", "mel", "verde", "anil"], .3).vaivem(0, 60, 90, 13).pente(90, 13, 44, 2.6); k = len(b.ops); [b.risco(0, 40 + i * 92, 150 if i % 2 else -150, 15) for i in range(5)]
    if n == 9: b.chuva(230, CX, 21, ["mel", "marfim", "rosa", "azul", "vinho", "marfim"], .3).vaivem(90, 70, 110, 15).pente(0, 13, 48, 3); k = len(b.ops); b.onda(58, 15, 92).onda(-32, 10, 124, 1.2)
    if n == 10:
        b.chuva(230, CX, 21, ["marfim", "turquesa", "mel", "azul", "vinho"], .3).vaivem(90, 70, 110, 15).pente(0, 12, 46, 3); k = len(b.ops)
        for j in range(3):
            for i in range(4): b.caracol(78 + i * 155, 74 + j * 149, 80, 6.6)
    if n == 11: b.chuva(240, CX, 28, ["vinho", "marfim", "mel", "anil", "marfim", "verde"], .3).vaivem(90, 74, 120, 15).pente(0, 14, 56, 3); k = len(b.ops); b.onda(90, 20, 124).pente(90, 62, 58, 9).onda(90, -20, 124).pente(270, 62, 58, 9, 31)
    if n == 12:
        b.chuva(260, CX, 20, ["verde", "ouro", "turquesa", "marfim", "bronze", "azul"], .3).vaivem(90, 62, 110, 14).pente(0, 12, 46, 2.6).onda(90, 24, 155).pente(90, 77.5, 70, 10).onda(90, -24, 155).pente(270, 77.5, 70, 10, 38.75); k = len(b.ops)
        r12 = np.random.default_rng(12)
        for j in range(3):
            for i in range(4 + j % 2): 
                f = r12.uniform(.68, 1.22); x, y = 78 + i * 155 - (j % 2) * 77.5 + r12.normal(0, 7), 76 + j * 147 + r12.normal(0, 7)
                for c, q in (("ouro", 17), ("verde", 17), ("bronze", 15), ("turquesa", 20), ("noite", 17)): b.gota(x, y + (3 if c == "noite" else 0), q * f, c); b.risco(270 + r12.normal(0, 5), 0, 0, 1)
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
        # o padrão que vai nascer ali, em relevo seco: a mesma cor do papel, só luz de um lado e sombra do outro, e um lápis leve por cima
        h, w = C.im.shape[:2]; yy, xx = np.mgrid[0:h, 0:w] / S; g = cv2.GaussianBlur(b.olha(xx, yy, 0).mean(2).astype(np.float32), (0, 0), 1.7 * S); g = np.tanh((g - cv2.GaussianBlur(g, (0, 0), 26 * S)) * 11)
        gy, gx = np.gradient(g); dn = np.minimum.reduce([xx - 30, yy - 30, W - 30 - xx, H - 30 - yy]); den = np.clip(dn / 5, 0, 1); luz = np.clip((gx * .5 + gy * .85) * S * 2.6, -1, 1) * den
        lap = np.exp(-(g / (np.hypot(gx, gy) + 1e-4) / (.55 * S)) ** 2) * np.clip(np.hypot(gx, gy) * S * 9, 0, 1) * den * np.clip(.62 + .5 * ruido(h, w, 40, n), .2, 1)
        c = C.im[..., :3] / np.maximum(C.im[..., 3:], 1e-4); c = c * (1 - .30 * np.clip(luz, 0, 1) + .10 * np.clip(-luz, 0, 1))[..., None]; a = (lap * .42)[..., None]; c = c * (1 - a) + np.float32([.36, .33, .33]) * a; C.im[..., :3] = np.clip(c, 0, 1) * C.im[..., 3:]; return C
    if estado == "meio":  # a tinta ainda está na água, dentro da bandeja
        b.ops = b.ops[:k]; b.cores = b.cores[:max([int(o[4]) for o in b.ops if o[0] == GOTA]) + 1]
        C.peca(np.array([(4, 4), (W - 4, 4), (W - 4, H - 4), (4, H - 4)]), P_madeira(), volume=.3, beira=0, sombra=0, raio=7)
        C.peca(np.array([(30, 30), (W - 30, 30), (W - 30, H - 30), (30, H - 30)]), b, volume=0, beira=0, sombra=0, veio=.3)
        h, w = C.im.shape[:2]; yy, xx = np.mgrid[0:h, 0:w] / S; dn = np.minimum.reduce([xx - 30, yy - 30, W - 30 - xx, H - 30 - yy]); den = dn > 0
        C.im[..., :3] *= np.where(den, 1 - .5 * np.exp(-np.minimum(xx - 30, yy - 30).clip(0) / 7), 1)[..., None]  # sombra da borda na água
        return C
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

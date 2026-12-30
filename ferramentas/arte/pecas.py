"""Todas as peças de tela do Peacock.r: aves, retratos, livro de amostras, painéis de encadernação, botões, selos, ícones, ateliê, logo e imagem de compartilhar.
Uso: python3 pecas.py PASTA [grupo...]   (FONTES = pasta com as fontes do jogo em TTF, para o logo)"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import ImageFont, ImageDraw
from cenas import *
import aves
from aves import P, ocelo, pena, pena_cauda, girado
OUT = sys.argv[1] if len(sys.argv) > 1 else "."; FT = os.environ.get("FONTES", "/tmp/ft")
def grava(im, nome, q=86, tam=None):
    a = f"{OUT}/{nome}"; os.makedirs(os.path.dirname(a), exist_ok=True)
    if isinstance(im, Colagem): im = im.solta()
    if tam: im = im.resize(tam, Image.LANCZOS)
    im.save(a, **({"quality": q, "method": 5} if a.endswith("webp") else {"quality": 88} if a.endswith("jpg") else {"optimize": True}))
ret = lambda x, y, w, h, r=0: np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], float) if r <= 0 else np.vstack([np.array([(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(a0, a0 + math.pi / 2, 9)]) for cx, cy, a0 in ((x + w - r, y + r, -math.pi / 2), (x + w - r, y + h - r, 0), (x + r, y + h - r, math.pi / 2), (x + r, y + r, math.pi))])

# ---------- aves e retratos ----------
CORTE = {"peacock": (180, 10, 1310, 860), "leque": (0, 0, 1000, 830), "pavoa": (140, 20, 700, 720), "galinhola": (70, 110, 730, 510), "faisao": (180, 90, 990, 650)}
def ave(n, hu="normal", S=2): return aves.TODAS[n](hu, S).solta() if n != "leque" else aves.peacock_leque("aberta", S).solta()
def corpo(a):
    n, hu, larg = a; im = ave(n, hu, 1.7); 
    if n != "leque" and n != "peacock": im = im.crop(im.getbbox())
    else: x, y, w, h = CORTE[n]; im = im.crop(tuple(int(v * 1.7) for v in (x, y, min(x + w, 1500 if n == "peacock" else 1000), min(y + h, 860))))
    if n == "leque": im = im.crop(im.getbbox())
    print(n, hu, im.size, flush=True); nome = n + ("" if hu == "normal" else "-" + hu); im.thumbnail((larg, larg), Image.LANCZOS); print(nome, im.size, flush=True); grava(im, nome + ".webp", 88)
RET = {"peacock": (252, 66, 210, 5), "pavoa": (172, 48, 210, 6), "galinhola": (196, 110, 250, 9), "faisao": (180, 70, 210, 7)}
def retrato(a):
    n, hu = a; x, y, l, k = RET[n]; f = ave(n, hu) if n != "peacock" else aves.peacock(hu, 2, cauda=False).solta(); y += {"preocupa": 24, "feliz": -4}.get(hu, 0) if n == "peacock" else 0
    C = Colagem(200, 200, 2, 5); b, _ = tanque(k); C.peca(elipse(100, 100, 95, 95), b, girado(0, 0, 0, 1.3), volume=0, beira=2.4, sombra=0); C.peca(elipse(100, 100, 82, 82), "marfim", volume=0, beira=0, sombra=.3, dist=2)
    d = C.solta(); g = f.crop(tuple(int(v * 2) for v in (x, y, x + l, y + l))).resize((400, 400), Image.LANCZOS); yy, xx = np.mgrid[0:400, 0:400]; al = np.clip((95 - np.hypot(xx / 2 - 100, yy / 2 - 100)) * 2, 0, 1); g.putalpha(Image.fromarray((np.asarray(g)[..., 3] * al).astype(np.uint8))); d.alpha_composite(g)
    grava(d, f"retrato-{n}" + ("" if hu == "normal" else "-" + hu) + ".webp", 88, (300, 300))

# ---------- encadernação: painéis, livro e botões ----------
def faixa(T, cores, sem=1, fundo="azul", passo=10):
    """Uma tira de papel marmorizado que emenda em si mesma a cada T."""
    b = Banho(sem, fundo); r = np.random.default_rng(sem)
    for i in range(int(T * 1.0)):
        x, y, q, c = r.uniform(0, T), r.uniform(-30, 50), r.uniform(4, 7), cores[i % len(cores)]
        for k in (-1, 0, 1): b.gota(x + k * T, y, q, c)
    return b.vaivem(90, passo * 2, 26, 4).pente(0, passo / 2, 10, 1.4) if sem % 2 else b.pente(90, passo, 22, 2)
ATOS = {1: (("azul", "ceu", "marfim", "mel", "anil"), "azul", "noite"), 2: (("turquesa", "marfim", "verde", "ouro", "azul"), "verde", "noite"), 3: (("vinho", "marfim", "rosa", "mel", "anil"), "vinho", "noite"), 4: (("ouro", "marfim", "bronze", "turquesa", "verde"), "bronze", "noite")}
def painel(k):
    """A página de leitura: papel liso no meio, papel marmorizado na capa, filete de ouro e cantos de couro."""
    w, h, B = 380, 280, 13; C = Colagem(w, h, 3, k); cs, fd, couro = ATOS[k]
    C.peca(ret(1, 1, w - 2, h - 2, 5), "marfim", volume=0, beira=0, sombra=0)
    fx, fy = faixa(340, cs, 41 + 2 * k, fd), faixa(240, cs, 61 + 2 * k, fd)
    for (x, y, a, b), m, t in (((1, 1, w - 2, B), lambda X, Y: (X - 20, Y), fx), ((1, h - B - 1, w - 2, B), lambda X, Y: (X - 20, h - Y), fx), ((1, 1, B, h - 2), lambda X, Y: (Y - 20, X), fy), ((w - B - 1, 1, B, h - 2), lambda X, Y: (Y - 20, w - X), fy)): C.peca(ret(x, y, a, b), t, m, volume=0, beira=0, sombra=0)
    for x, y, a, b in ((B + 1, B + 1, w - 2 * B - 2, 1.3), (B + 1, h - B - 2.3, w - 2 * B - 2, 1.3), (B + 1, B + 1, 1.3, h - 2 * B - 2), (w - B - 2.3, B + 1, 1.3, h - 2 * B - 2)): C.peca(ret(x, y, a, b), "ouro", volume=0, beira=0, sombra=0)
    for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)): p = np.array([(1, 1), (19.4, 1), (1, 19.4)], float); p = np.stack([w - p[:, 0] if sx else p[:, 0], h - p[:, 1] if sy else p[:, 1]], 1); C.peca(p, couro, volume=.25, beira=0, sombra=.3, dist=1, raio=3); q = np.array([(18.2, 2.2), (2.2, 18.2)], float); q = np.stack([w - q[:, 0] if sx else q[:, 0], h - q[:, 1] if sy else q[:, 1]], 1); C.peca(tira(q, [.55, .55]), "mel", volume=0, beira=0, sombra=0)
    m = C.im[..., 3:]; grava(C, f"cx-painel{'' if k == 1 else f'-{k}'}.webp", 88)
def anel(x, y, w, h, l): return [ret(x, y, w, l), ret(x, y + h - l, w, l), ret(x, y + l, l, h - 2 * l), ret(x + w - l, y + l, l, h - 2 * l)]
def caixa(n):
    """Tiras de papel liso; o jeito da beira diz o estado, não só a cor."""
    w, h = 200, 120; C = Colagem(w, h, 2, 6); C.peca(beira_rasgada(w, h, 4, 3, 1.2) if n in ("linha", "errada") else ret(3, 3, w - 6, h - 6, 3), "branco" if n != "pontos" else "marfim", volume=.06, beira=0, sombra=0, raio=4)
    if n == "linha": [C.peca(q, "bronze", volume=0, beira=0, sombra=0, alfa=.85) for q in anel(8, 8, w - 16, h - 16, 1.1)]
    if n == "forte": [C.peca(q, (faixa(160, ATOS[1][0], 43, "anil", 10) if i < 2 else faixa(80, ATOS[1][0], 43, "anil", 10)), (lambda X, Y: (X - 20, (Y if i == 0 else h - Y) - 3)) if i < 2 else (lambda X, Y: (Y - 20, (X if i == 2 else w - X) - 3)), volume=0, beira=0, sombra=0) for i, q in enumerate(anel(3, 3, w - 6, h - 6, 7))]
    if n == "certa": [C.peca(q, "verde", volume=0, beira=0, sombra=0) for q in anel(3, 3, w - 6, h - 6, 5)]; [C.peca(q, "verde", volume=0, beira=0, sombra=0) for q in anel(11, 11, w - 22, h - 22, 1.6)]
    if n == "errada":
        for i in range(12): C.peca(ret(6 + i * 16, 5, 10, 4), "vinho", volume=0, beira=0, sombra=0); C.peca(ret(6 + i * 16, h - 9, 10, 4), "vinho", volume=0, beira=0, sombra=0)
        for i in range(7): C.peca(ret(5, 9 + i * 15.6, 4, 9), "vinho", volume=0, beira=0, sombra=0); C.peca(ret(w - 9, 9 + i * 15.6, 4, 9), "vinho", volume=0, beira=0, sombra=0)
    if n == "pontos": [C.peca(elipse(x, y, 1.9, 1.9, n=14), "bronze", volume=0, beira=0, sombra=0) for x in np.linspace(10, 190, 24) for y in (9, 111)]; [C.peca(elipse(x, y, 1.9, 1.9, n=14), "bronze", volume=0, beira=0, sombra=0) for x in (10, 190) for y in np.linspace(9, 111, 14)[1:-1]]
    if n == "botao": [C.peca(q, "anil", volume=0, beira=0, sombra=0) for q in anel(3, 3, w - 6, h - 6, 3)]; [C.peca(q, "ouro", volume=0, beira=0, sombra=0) for q in anel(8, 8, w - 16, h - 16, 1.3)]
    grava(C, ("btn-linha" if n == "botao" else f"cx-{n}") + ".webp", 90)
def botao(_):
    """O botão cheio: papel azul-noite no meio, para a letra branca, e a tinta penteada nas duas pontas."""
    w, h = 340, 60; C = Colagem(w, h, 3, 4); b = faixa(400, ("azul", "ceu", "marfim", "mel", "turquesa"), 45, "anil", 9)
    C.peca(ret(2, 2, w - 4, h - 4, 4), "noite", volume=.35, beira=.0, sombra=0, raio=5)
    for x in (2, w - 24): C.peca(ret(x, 2, 22, h - 4, 3), b, lambda X, Y, x=x: ((Y + x), X - x), volume=.3, beira=0, sombra=.4, dist=1, raio=5)
    for x in (25, w - 26.4): C.peca(ret(x, 2.4, 1.4, h - 4.8), "mel", volume=0, beira=0, sombra=0)
    im = C.solta(); H3 = h * 3
    for n, x0, x1 in (("ini", 0, 40), ("meio", 40, 300), ("fim", 300, 340)): grava(im.crop((x0 * 3, 0, x1 * 3, H3)), f"btn-{n}.webp", 92)
    C = Colagem(160, 40, 3, 8); C.peca(suave([(3, 5), (80, 3), (157, 5), (150, 20), (157, 35), (80, 37), (3, 35), (10, 20)], True, 3) if 0 else np.array([(2, 3), (158, 3), (149, 20), (158, 37), (2, 37), (11, 20)], float), "vinho", volume=.3, beira=0, sombra=0, raio=3); grava(C, "carimbo.webp", 90)
def livro(k):
    """O livro de amostras aberto: capa, bloco de folhas e a página. Nove fatias: o miolo estica com o conteúdo."""
    w, h, B = 420, 300, 20; C = Colagem(w, h, 3, 20 + k); cs, fd, couro = ATOS[k]
    C.peca(ret(1, 1, w - 2, h - 2, 4), faixa(380, cs, 81 + 2 * k, fd), lambda X, Y: (np.where((Y < B) | (Y > h - B), X - 20, Y - 20), np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y))), volume=.25, beira=0, sombra=0, raio=4)
    for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)): p = np.array([(1, 1), (30, 1), (1, 30)], float); p = np.stack([w - p[:, 0] if sx else p[:, 0], h - p[:, 1] if sy else p[:, 1]], 1); C.peca(p, couro, volume=.3, beira=0, sombra=.3, dist=1, raio=4)
    for i in range(4): m = 9 + i * 2.2; C.peca(ret(m, m, w - 2 * m, h - 2 * m, 2), "creme" if i % 2 else "marfim", volume=0, beira=0, sombra=.35, dist=.8)
    C.peca(ret(18, 18, w - 36, h - 36, 1), "marfim", volume=0, beira=0, sombra=.4, dist=1); grava(C, f"livro-{k}.webp", 88)

# ---------- fundo da página: suminagashi bem claro, só anéis de tinta diluída entrando pelos cantos ----------
def fundo(a):
    n, w, h, focos = a; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); im = np.ones((h, w, 3), np.float32) * COR["marfim"]
    for i, (x, y, r, c) in enumerate(focos):
        dx = ruido(h, w, 230, i * 3 + 1, 2) * 46; dy = ruido(h, w, 230, i * 3 + 2, 2) * 46; d = np.hypot(xx - x + dx, (yy - y + dy) * 1.15) + ruido(h, w, 90, i + 60, 2) * 12
        an = np.clip(1.4 - np.abs((d % 27) - 13.5 + ruido(h, w, 160, i + 90, 1) * 6), 0, 1) * (d < r) * np.clip((r - d) / r * 2.2, 0, 1) * (.35 + .65 * (ruido(h, w, 120, i + 30, 1) * .5 + .5)); al = (an * .34 + (d < r) * .045 * np.clip((r - d) / r * 2, 0, 1))[..., None]; im = im * (1 - al) + COR[c] * al
    grava(Image.fromarray(srgb(papel(im, 3, .55))), n + ".webp", 80)

# ---------- o ateliê (abertura): bandeja com tinta, varal com folhas e gráficos, e o Peacock na bancada ----------
def grafico(C, x, y, w, h, tipo, ang=0, k=4):
    """Uma folha pendurada: um padrão ou um gráfico recortado em papel marmorizado."""
    g = Colagem(200, 260, 2, 30 + k); g.peca(beira_rasgada(200, 260, 6, k, 1.6), "branco", volume=.05, beira=0, sombra=0, raio=5); b, _ = tanque(k)
    if tipo == "folha": g.peca(beira_rasgada(200, 260, 14, k + 9, 2.4), b, girado(0, 0, 0, 1.5), volume=0, beira=0, sombra=0)
    else:
        g.peca(ret(28, 34, 2, 192), "cafe", volume=0, beira=0, sombra=0); g.peca(ret(28, 224, 148, 2), "cafe", volume=0, beira=0, sombra=0)
        if tipo == "barras":
            for i, v in enumerate((168, 132, 96, 60)): g.peca(ret(42 + i * 33, 224 - v, 24, v), tanque((5, 9, 7, 12)[i])[0], girado(0, 0, 0, 1.2), volume=0, beira=.8, sombra=.35, dist=2)
        if tipo == "linha": q = suave([(36, 80), (70, 98), (100, 92), (134, 146), (170, 176)], False); g.peca(tira(q, [3, 3]), "azul", volume=.2, beira=0, sombra=.3, dist=1.5); [g.peca(elipse(px, py, 7.5), tanque(10)[0], girado(0, 0, 0, 1.2), volume=.2, beira=.8, sombra=.4, dist=1.5) for px, py in ((36, 80), (70, 98), (100, 92), (134, 146), (170, 176))]
        if tipo == "pontos":
            r = np.random.default_rng(4); [g.peca(elipse(44 + i * 7.4 + r.normal(0, 3), 200 - i * 7.2 + r.normal(0, 13), 5.6), tanque((12, 9)[i % 2])[0], volume=.2, beira=.7, sombra=.35, dist=1.2) for i in range(17)]
    C.cola(g, x, y, w / 200, ang, sombra=.28, dist=6)
def atelie(_):
    w, h = 1920, 730; C = Colagem(w, h, 1.4, 12)
    # varal
    C.peca(np.array([(1034, 470), (1036, 34), (1048, 34), (1050, 470)], float), P_madeira(), girado(90, 1030, 200, .5), volume=.35, beira=0, sombra=.4, dist=3, tom=.8); C.peca(elipse(1042, 32, 11, 11), "mel", volume=.5, beira=.3, sombra=.4, dist=2)
    vx = np.linspace(1042, 1990, 60); vy = 52 + 30 * np.sin((vx - 1042) / 948 * math.pi); varal = lambda: C.peca(tira(np.stack([vx, vy], 1), [1.6, 1.6]), "cafe", volume=0, beira=0, sombra=0)
    pr = [(1136, "barras", -1.5, 4, 134), (1300, "folha", 1.4, 9, 122), (1464, "folha", -1.6, 5, 122), (1660, "linha", -1.6, 6, 138), (1826, "folha", 2.2, 10, 124)]; yv = lambda x: 52 + 30 * math.sin((x - 1042) / 948 * math.pi)
    for x, t, a, k, l in pr: grafico(C, x, yv(x) + l * .65 + 2, l, 0, t, a, k)
    varal()
    for x, t, a, k, l in pr: [C.peca(ret(x + d - 4, yv(x + d) - 9, 8, 26, 2), "folha", volume=.4, beira=.4, sombra=.4, dist=2) for d in (-l * .32, l * .32)]
    # a bancada: tampo em perspectiva, beirada e pé
    md = P_madeira(); [C.peca(np.array([(x, 600), (x + 46, 600), (x + 38, 712), (x + 8, 712)], float), md, girado(90, 600, 700, .5), volume=.35, beira=0, sombra=.4, dist=4, tom=.6, raio=6) for x in (640, 1290)]
    # o rodapé do ateliê: uma tira de papel marmorizado, com o filete de ouro
    C.peca(ret(-10, 704, 1940, 40), faixa(480, ATOS[1][0], 87, "anil"), lambda X, Y: (X % 480, Y - 704), volume=.15, beira=0, sombra=.35, dist=2); C.peca(ret(-10, 704, 1940, 2.2), "ouro", volume=0, beira=0, sombra=0)
    C.peca(np.array([(612, 604), (1960, 604), (1960, 634), (612, 634)], float), md, girado(0, 600, 500, .5), volume=0, beira=0, sombra=0, tom=.66); C.peca(np.array([(676, 456), (1960, 456), (1960, 606), (596, 606)], float), md, lambda X, Y: ((X - 560) * .5, (Y - 440) * .9), volume=0, beira=0, sombra=.5, dist=4, tom=1.02)
    # bandeja
    A, B_, D, E = (742, 486), (1084, 486), (1132, 580), (690, 580); q = Banho(77, "anil").chuva(60, (-60, -60, 680, 460), 36, ["azul", "marfim", "turquesa", "mel", "vinho", "marfim"], .35).chuva(90, (-60, -60, 680, 460), 9, ["marfim", "ouro", "noite"], .5).vaivem(90, 74, 90, 16).assa(-10, -10, 630, 410, 2)
    C.peca(np.array([(722, 474), (1104, 474), (1160, 594), (664, 594)], float), P_madeira(("cafe", "castanho", "cafe")), girado(0, 600, 480, .5), volume=.25, beira=0, sombra=.6, dist=7, raio=5, tom=.6)
    f = lambda X, Y: ((X - (742 - 52 * (Y - 486) / 94)) / (342 + 100 * (Y - 486) / 94) * 620, np.clip((Y - 486) / 94, 0, 1) ** .86 * 400); C.peca(np.array([A, B_, D, E], float), q, f, volume=0, beira=0, sombra=0)
    C.peca(elipse(1224, 578, 36, 4), 'cafe', volume=0, beira=0, sombra=0, alfa=.6); C.peca(elipse(1254, 573, 32, 3.6), 'cafe', volume=0, beira=0, sombra=0, alfa=.5); C.peca(np.array([(1330, 566), (1492, 566), (1496, 578), (1332, 578)], float), "folha", volume=.4, beira=0, sombra=.5, dist=3); [C.peca(np.array([(1336 + i * 9.6, 578), (1339 + i * 9.6, 578), (1340 + i * 9.8, 598), (1338.6 + i * 9.8, 598)], float), "cafe", volume=0, beira=0, sombra=.4, dist=2) for i in range(16)]
    for x, c, k in ((694, "azul", 0), (684, "vinho", 1)):
        x = 700 - k * 24; y = 448 + k * 44; C.peca(np.vstack([ret(x - 15, y, 30, 34, 6)]), "creme", volume=.0, beira=0, sombra=.5, dist=4, tom=1); C.peca(ret(x + 5, y + 2, 9, 30, 4), "palha", volume=0, beira=0, sombra=0, alfa=.6); C.peca(elipse(x, y + 3, 15, 5), "branco", volume=0, beira=0, sombra=0); C.peca(elipse(x, y + 3.4, 12, 3.8), c, volume=0, beira=0, sombra=0)
    grava(C, "atelie.webp", 84, (1920, 730))
# ---------- selos e ícones ----------
def fig(C, n, q, cor="marfim", s=1.0):
    """Figuras recortadas em papel liso, para os selos."""
    T = lambda *p: [(q + a * s, q + b * s) for a, b in p]; L = lambda p, *a, **k: C.peca(p, a[0] if a else cor, **{**dict(volume=.06, beira=0, sombra=.5, dist=1.3), **k})
    if n == "vetor": [L(ret(q + x * s, q - 13 * s, 22 * s, 26 * s, 2), "mel" if i == 1 else cor) for i, x in enumerate((-37, -11, 15))]
    if n == "gota": L(suave(T((0, -36), (14, -12), (24, 10), (14, 30), (0, 34), (-14, 30), (-24, 10), (-14, -12)), True))
    if n == "caderno": L(ret(q - 30 * s, q - 34 * s, 60 * s, 68 * s, 4)); [L(ret(q - 18 * s, q + y * s, w * s, 4 * s), "cafe", sombra=0, volume=0) for y, w in ((-20, 40), (-6, 34), (8, 40), (20, 22))]
    if n == "barras": [L(ret(q + x * s, q + (30 - v) * s, 14 * s, v * s)) for x, v in ((-34, 58), (-14, 44), (6, 30), (26, 18))]
    if n == "laco": L(ret(q - 34 * s, q - 26 * s, 68 * s, 56 * s, 4)); L(ret(q - 5 * s, q - 26 * s, 10 * s, 56 * s), "vinho", sombra=0); [L(suave(T((0, -26), (k * 24, -46), (k * 30, -30), (k * 14, -22))), "vinho") for k in (-1, 1)]
    if n == "seta": L(np.array(T((-36, -8), (6, -8), (6, -26), (38, 0), (6, 26), (6, 8), (-36, 8))))
    if n == "certo": L(np.array(T((-34, 2), (-22, -10), (-8, 6), (22, -30), (36, -18), (-6, 32))))
    if n == "alvo": L(elipse(q, q, 36 * s)); L(elipse(q, q, 25 * s), "vinho", sombra=0); L(elipse(q, q, 14 * s), sombra=0); L(elipse(q, q, 5 * s), "vinho", sombra=0)
    if n == "volta": a = np.linspace(-1.1, 3.9, 40); L(tira(np.stack([q + 27 * s * np.cos(a), q + 27 * s * np.sin(a)], 1), [6 * s, 6 * s])); L(np.array(T((2, -42), (34, -26), (6, -8))))
    if n == "tres": [L(suave(T((x, -22), (x + 9, -4), (x + 11, 10), (x, 20), (x - 11, 10), (x - 9, -4)))) for x in (-28, 0, 28)]
    if n == "pente": L(ret(q - 36 * s, q - 26 * s, 72 * s, 14 * s, 3)); [L(ret(q + (-33 + i * 10) * s, q - 13 * s, 5 * s, 42 * s)) for i in range(7)]
    if n == "rlogo": L(ret(q - 34 * s, q - 30 * s, 68 * s, 60 * s, 4)); [L(np.array(T((-22, y - 5), (-14, y), (-22, y + 5), (-22, y + 1.6), (-19, y), (-22, y - 1.6))), "azul", sombra=0, volume=0) for y in (-14, 4)]; [L(ret(q - 6 * s, q + (y - 2) * s, w * s, 4 * s), "cafe", sombra=0, volume=0) for y, w in ((-14, 30), (4, 22), (19, 12))]
SELO = {"primeira": ("gota", 1), "ato-1": ("vetor", 2), "ato-2": ("pente", 5), "ato-3": ("barras", 9), "ato-4": ("laco", 11), "cacador": ("seta", 7), "provas": ("rlogo", 10), "transferir": ("certo", 8), "calibrado": ("alvo", 6), "revisao": ("volta", 4), "sequencia": ("tres", 3), "projeto": (None, 9), "oficina": ("pente", 12)}
def selo(n):
    f, k = SELO[n]; C = Colagem(160, 160, 2, 60 + k); r = np.linspace(0, 2 * math.pi, 144, endpoint=False); C.peca(np.stack([80 + (75 + 2.2 * np.cos(r * 24)) * np.cos(r), 80 + (75 + 2.2 * np.cos(r * 24)) * np.sin(r)], 1), tanque(k)[0], girado(0, -40, -40, 1.25), volume=.2, beira=0, sombra=0, raio=8); C.peca(tira(np.stack([80 + (74 + 2.2 * np.cos(r * 24)) * np.cos(r), 80 + (74 + 2.2 * np.cos(r * 24)) * np.sin(r)], 1)[[*range(144), 0]], [1.5, 1.5]), 'noite', volume=0, beira=0, sombra=0)
    if f: C.peca(elipse(80, 80, 54), "noite", volume=.2, beira=0, sombra=.4, dist=2, raio=6); C.peca([elipse(80, 80, 52.4)], "noite", volume=0, beira=0, sombra=0); [C.peca(tira(elipse(80, 80, 50, n=80)[[*range(80), 0]], [.7, .7]), "mel", volume=0, beira=0, sombra=0)]; fig(C, f, 80, s=.94)
    else: im = aves.peacock_leque("aberta", .6); C.cola(im, 80, 86, .148, sombra=.4, dist=2)
    grava(C, f"selos/{n}.webp", 90, (260, 260))
def mesa(n):
    C = Colagem(160, 160, 2, 90)
    if n == "oficina": C.peca(ret(10, 44, 124, 92, 4), P_madeira(), volume=.35, beira=0, sombra=0, raio=5); C.peca(ret(20, 54, 104, 72), tanque(5)[0], volume=0, beira=0, sombra=0); C.peca(ret(78, 20, 72, 13, 3), "folha", volume=.4, beira=0, sombra=.5, dist=4); [C.peca(ret(82 + i * 8.6, 32, 3.4, 40), "cafe", volume=.2, beira=0, sombra=.45, dist=3) for i in range(8)]
    if n == "revisao": [C.peca(np.array([(80 + (x * math.cos(a) - y * math.sin(a)), 96 + (x * math.sin(a) + y * math.cos(a))) for x, y in ((-32, -76), (32, -76), (32, 26), (-32, 26))]), tanque(k)[0], girado(math.degrees(a)), volume=.05, beira=2.4, sombra=.45, dist=4) for a, k in ((-.34, 9), (-.04, 6), (.26, 10))]
    if n == "diario": C.peca(ret(24, 18, 112, 126, 4), tanque(11)[0], volume=.25, beira=0, sombra=0, raio=5); C.peca(ret(24, 18, 26, 126, 3), "noite", volume=.3, beira=0, sombra=.3, dist=2, raio=5); C.peca(ret(64, 42, 58, 34, 2), "marfim", volume=0, beira=0, sombra=.35, dist=2); [C.peca(ret(72, y, l, 3.4), "cafe", volume=0, beira=0, sombra=0) for y, l in ((52, 42), (62, 28))]
    if n == "conquistas": q = bez([(28, 150), (60, 100), (92, 52)], 60); C.peca(tira(q, lambda t: 30 * np.clip(t, 0, 1) ** .7 + 3), pena(1), ao_longo(q), volume=.25, beira=.8, sombra=0); C.peca(tira(q, [1.6, 1]), "palha", volume=0, beira=0, sombra=0); C.peca(elipse(98, 46, 42, 34, -52), ocelo(0), girado(-52, 98, 46, 1.02), volume=.15, beira=1, sombra=.35, dist=2)
    if n == "ja-sei": im = aves.peacock("feliz", 2, cauda=False).solta().crop((460, 70, 960, 570)).resize((320, 320), Image.LANCZOS); yy, xx = np.mgrid[0:320, 0:320]; al = np.clip((76 - np.hypot(xx / 2 - 80, yy / 2 - 80)) * 2, 0, 1); C.peca(elipse(80, 80, 77), "creme", volume=.1, beira=2, sombra=0, raio=8); a = np.asarray(im).astype(np.float32) / 255; a = a * al[..., None]; C.im = np.dstack([a[..., :3] * a[..., 3:] / np.maximum(al, 1e-3)[..., None], a[..., 3]]) + C.im * (1 - a[..., 3:])
    if n == "certificado": C.peca(ret(18, 14, 124, 112, 2), tanque(12)[0], volume=.05, beira=0, sombra=0); C.peca(ret(28, 24, 104, 92), "branco", volume=0, beira=0, sombra=.35, dist=2); [C.peca(ret(42, y, l, 4), "cafe", volume=0, beira=0, sombra=0) for y, l in ((42, 76), (56, 76), (70, 48))]; [C.peca(np.array([(104 + k, 104), (118 + k, 104), (118 + k * 1.6, 150), (111 + k * 1.3, 141), (104 + k * 1.6, 150)]), "vinho", volume=.2, beira=0, sombra=.3, dist=2) for k in (-5, 5)]; C.peca(elipse(111, 100, 19), "mel", volume=.35, beira=0, sombra=.4, dist=2, raio=5)
    grava(C, f"mesa/{n}.webp", 90, (260, 260))
def logo(_):
    f = skia.Font(skia.Typeface.MakeFromFile(f"{FT}/young-serif-latin-400-normal.ttf"), 210); C = Colagem(1130, 270, 1.5, 5); x = 12
    b = Banho(200, "azul").chuva(700, (-60, -60, 1200, 340), 15, ["anil", "turquesa", "azul", "ceu", "azul", "mel", "verde", "anil"], .3).vaivem(90, 60, 80, 12).pente(0, 13, 46, 2.6)
    for l in "Peacock.r":
        g = f.textToGlyphs(l)[0]; p = f.getPath(g); q = []
        for k in p.__iter__() and [0]: pass
        med = skia.PathMeasure(p, False); 
        while True:
            L_ = med.getLength()
            if L_ > 0: q.append(np.array([(lambda r: (r[0].x() + x, r[0].y() + 196))(med.getPosTan(L_ * i / 160)) for i in range(160)]))
            if not med.nextContour(): break
        # contornos internos (furos) por paridade: monta uma máscara única
        path = skia.Path(); [path.addPoly([skia.Point(float(u), float(v)) for u, v in c], True) for c in q]; path.setFillType(skia.PathFillType.kEvenOdd); C.mascara_ = path
        orig = Colagem.mascara
        def masc(self, _p, cx, ss=1):
            x0, y0, x1, y1 = cx; sf = skia.Surface(x1 - x0, y1 - y0); c = sf.getCanvas(); c.clear(0); c.translate(-x0, -y0); c.scale(self.S, self.S); c.drawPath(path, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)); return np.array(sf.makeImageSnapshot().toarray())[:, :, 3].astype(np.float32) / 255
        Colagem.mascara = masc; C.peca(q, b if l != "." else "vinho", volume=.28, beira=0, sombra=.0, raio=7); Colagem.mascara = orig; x += f.getWidths([g])[0] + 1
    print("logo", x); im = C.solta(); im = im.crop((0, 0, int((x + 8) * 1.5), int(262 * 1.5))); print(im.size); grava(im, "logo.webp", 92)
def icones(_):
    C = Colagem(256, 256, 2, 3); C.peca(ret(0, 0, 256, 256), tanque(12)[0], girado(0, 0, 0, .9), volume=0, beira=0, sombra=0); C.peca(elipse(128, 128, 104), "marfim", volume=0, beira=0, sombra=.4, dist=4); d = C.solta(); g = aves.peacock("normal", 2, cauda=False).solta().crop((476, 116, 896, 536)).resize((512, 512), Image.LANCZOS); yy, xx = np.mgrid[0:512, 0:512]; al = np.clip((206 - np.hypot(xx - 256, yy - 256)), 0, 1); g.putalpha(Image.fromarray((np.asarray(g)[..., 3] * al).astype(np.uint8))); d.alpha_composite(g)
    for n, t in (("icone-512", 512), ("icone-192", 192), ("apple-touch-icon", 180), ("favicon-32", 32)): grava(d, f"{n}.png", tam=(t, t))
def og(_):
    a = lambda n: Image.open(f"{OUT}/{n}.webp").convert("RGBA"); im = a("fundo").resize((1200, 750)).crop((0, 60, 1200, 690)); at = a("atelie"); at = at.crop((590, 0, 1920, 700)).resize((1257, 661)); im.alpha_composite(at.crop((0, 0, 1040, 605)), (160, 25))
    p = a("leque"); p.thumbnail((640, 640)); im.alpha_composite(p, (1200 - p.width - 14, 630 - p.height - 12)); l = a("logo"); l.thumbnail((500, 200)); im.alpha_composite(l, (52, 96))
    f = ImageFont.truetype(f"{FT}/alegreya-sans-latin-700-normal.ttf", 42); d = ImageDraw.Draw(im); [d.text((60, 250 + i * 50), t, font=f, fill="#12203c") for i, t in enumerate(("Aprenda R e conte", "histórias com dados"))]; grava(im.convert("RGB"), "og.jpg")
def tirinha(_):
    """A prateleira de papel onde o Peacock pisa nas telas de missão."""
    C = Colagem(260, 26, 2.4, 71); C.peca(beira_rasgada(260, 24, 2, 9, 1), faixa(260, ATOS[1][0], 87, "anil"), lambda X, Y: (X, Y), volume=.2, beira=.9, sombra=.4, dist=1.6); C.peca(ret(5, 5.4, 250, 1), "ouro", volume=0, beira=0, sombra=0); grava(C, "tira.webp", 88)
def cenas(a): grava(cena(*a), f"cena-{a[0]:02d}-{a[1]}.webp", 80, (620, 446))
G = {"corpo": (corpo, [("peacock", h, 1100) for h in ("normal", "pisca", "feliz", "preocupa", "explica")] + [("leque", "normal", 900), ("pavoa", "normal", 700), ("galinhola", "normal", 700), ("faisao", "normal", 860)]),
     "retrato": (retrato, [("peacock", "normal"), ("peacock", "feliz"), ("peacock", "preocupa"), ("pavoa", "normal"), ("galinhola", "normal"), ("faisao", "normal")]),
     "painel": (painel, [1, 2, 3, 4]), "caixa": (caixa, ["linha", "forte", "certa", "errada", "pontos", "botao"]), "botao": (botao, [0]), "livro": (livro, [1, 2, 3, 4]),
     "fundo": (fundo, [("fundo", 1600, 1000, ((60, 190, 330, "azul"), (1560, 760, 380, "turquesa"), (1420, 60, 190, "vinho"), (170, 940, 210, "ouro"))), ("fundo-cel", 780, 1560, ((30, 260, 270, "azul"), (770, 1130, 310, "turquesa"), (700, 90, 170, "vinho"), (60, 1470, 210, "ouro")))]),
     "tira": (tirinha, [0]), "atelie": (atelie, [0]), "cena": (cenas, [(n, e) for n in map(int, os.environ.get("MUNDOS", "1 2 3 4 5 6 7 8 9 10 11 12").split()) for e in os.environ.get("ESTADOS", "sem meio pronto").split()]), "selo": (selo, list(SELO)), "mesa": (mesa, ["oficina", "revisao", "diario", "conquistas", "ja-sei", "certificado"]), "logo": (logo, [0]), "icones": (icones, [0])}
if __name__ == "__main__":
    qs = [k for k in (sys.argv[2:] or G) if k != "og"]
    with ProcessPoolExecutor(4) as ex: [x.result() for x in [ex.submit(G[k][0], a) for k in qs for a in G[k][1]]]
    if not sys.argv[2:] or "og" in sys.argv[2:]: og(0)

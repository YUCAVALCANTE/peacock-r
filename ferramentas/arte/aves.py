"""As quatro aves do Ateliê Ocelo, em colagem de papel marmorizado.
Pavão-azul (Pavo cristatus, macho e fêmea), galinhola (Scolopax rusticola) e faisão-comum (Phasianus colchicus)."""
from colagem import *
from functools import lru_cache
R = np.random.default_rng

# ---------- os papéis ----------
def escamas(cores, passo, puxa=0, sem=1, area=(900, 700), fundo="noite", jogo=.0):
    """Gotas dentro de gotas, em fileiras desencontradas; o pente puxa todas para o mesmo lado e elas viram penas miúdas."""
    b = Banho(sem, fundo); r = R(sem); W, H = area
    for j, y in enumerate(np.arange(-passo, H + passo, passo * .8)):
        for x in np.arange(-passo, W + passo, passo) + (j % 2) * passo / 2:
            for c, k in cores: b.gota(x + r.normal(0, jogo), y + r.normal(0, jogo), passo * k, c)
    if puxa: b.pente(0, passo * .8, puxa, passo * .16)
    return b
@lru_cache(None)
def P(nome): return _P(nome).assa(-60, -160 if nome not in ("asa",) else -60, 520, 420, 2)
def _P(nome):
    if nome == "azul": return Banho(3, "azul").chuva(520, (-20, -110, 640, 110), 7, ["anil", "azul", "ceu", "azul", "noite", "turquesa"], .3).vaivem(0, 17, 22, 3).pente(0, 8, 16, 1.6)
    if nome == "azulf": return Banho(4, "azul").chuva(420, (-20, -110, 420, 110), 5, ["azul", "ceu", "anil", "azul", "turquesa"], .3).pente(0, 6, 12, 1.4)
    if nome == "dorso": return escamas([("noite", .42), ("verde", .36), ("ouro", .24), ("mel", .12)], 15, 9, 5, (460, 380), "noite")
    if nome == "asa": return Banho(6, "creme").chuva(620, (-20, -20, 420, 260), 7, ["cafe", "creme", "castanho", "marfim", "cafe"], .25).vaivem(90, 11, 34, 2.4).pente(0, 26, 12, 4)
    if nome == "remige": return Banho(7, "cobre").chuva(200, (-20, -60, 420, 60), 9, ["castanho", "cobre", "folha", "castanho"], .3).pente(0, 9, 40, 1.8)
    if nome == "coxa": return Banho(8, "creme").chuva(160, (-20, -20, 200, 200), 7, ["palha", "creme", "folha", "marfim"], .3).pente(90, 8, 18, 1.6)
    if nome == "perna": return Banho(9, "cinza").chuva(200, (-20, -20, 420, 40), 5, ["cinza", "palha", "cafe", "cinza"], .3).pente(0, 5, 14, 1)
    if nome == "bico": return Banho(10, "cinza").chuva(60, (-10, -30, 120, 30), 6, ["cinza", "palha", "cinza"], .3).pente(0, 6, 16, 1.4)
    if nome == "subcauda": return Banho(12, "cafe").chuva(260, (-20, -140, 900, 140), 9, ["cafe", "castanho", "bronze", "cafe"], .3).pente(0, 10, 40, 2)

    if nome == "parda": return Banho(13, "folha").chuva(420, (-20, -80, 460, 260), 7, ["castanho", "folha", "palha", "cafe", "folha"], .3).pente(0, 8, 22, 1.8)
    if nome == "parda2": return Banho(14, "castanho").chuva(300, (-20, -20, 200, 200), 5, ["castanho", "folha", "cafe", "castanho"], .3).pente(0, 6, 10, 1.4)
    if nome == "cafezal": return Banho(15, "cafe").chuva(200, (-20, -60, 420, 160), 7, ["cafe", "castanho", "folha", "cafe"], .3).pente(0, 8, 26, 1.8)
    if nome == "ventre": return Banho(16, "marfim").chuva(260, (-20, -20, 460, 300), 9, ["creme", "marfim", "palha", "branco"], .3).pente(0, 12, 22, 2.4)
    if nome == "penapa": return escamas([("cafe", .44), ("folha", .38), ("castanho", .22), ("palha", .12)], 19, 10, 17, (420, 260), "cafe")
    if nome == "verdep": return Banho(18, "verde").chuva(420, (-20, -110, 460, 110), 7, ["musgo", "verde", "turquesa", "ouro", "verde", "noite"], .3).vaivem(0, 17, 20, 3).pente(0, 8, 14, 1.6)
    if nome == "folhas": return Banho(19, "folha").chuva(700, (-20, -90, 420, 260), 8, ["castanho", "cafe", "folha", "palha", "cobre", "cafe"], .35).vaivem(90, 24, 26, 4).pente(0, 14, 24, 2.6)
    if nome == "folhas2": return Banho(20, "folha").chuva(300, (-20, -20, 260, 200), 6, ["folha", "palha", "castanho", "folha"], .3).pente(0, 7, 14, 1.4)
    if nome == "barrada": return Banho(21, "palha").chuva(900, (-20, -200, 460, 380), 7, ["folha", "castanho", "creme", "palha", "castanho"], .25).vaivem(90, 12, 40, 2.6).pente(0, 40, 10, 6)
    if nome == "rosada": return Banho(22, "folha").chuva(160, (-20, -40, 260, 40), 5, ["palha", "folha", "castanho", "palha"], .3).pente(0, 5, 14, 1)
    if nome == "creme": return Banho(23, "creme").chuva(60, (-20, -20, 260, 20), 5, ["palha", "marfim"], .3).pente(0, 5, 14, 1)
    if nome == "cobre": return escamas([("cafe", .45), ("cobre", .42), ("ouro", .20), ("cobre", .10)], 19, 9, 24, (460, 320), "cafe")
    if nome == "ourado": return escamas([("cafe", .44), ("ouro", .36), ("creme", .22), ("castanho", .16)], 18, 11, 25, (460, 300), "castanho")
    if nome == "ourado2": return escamas([("castanho", .45), ("folha", .40), ("creme", .24), ("cobre", .16)], 25, 13, 29, (460, 300), "castanho")
    if nome == "verdeesc": return Banho(26, "noite").chuva(260, (-20, -60, 260, 100), 5, ["verde", "noite", "turquesa", "noite", "anil"], .3).pente(0, 6, 14, 1.4)
    if nome == "carne": return Banho(27, "carmim").chuva(90, (-20, -20, 120, 120), 5, ["carmim", "rosa", "vinho", "carmim"], .3).pente(90, 6, 6, 1.4)
    if nome == "barras":
        b = Banho(28, "folha"); r = R(28)
        for x in np.arange(-10, 700, 21): [b.gota(x + r.normal(0, 1), y, 5.6, "cafe") for y in (-18, -9, 0, 9, 18)]
        return b.pente(90, 5, 5, 1.4).risco(0, 0, 10, 6)

@lru_cache(None)
def pena(k):
    """Uma pena da cauda, no sentido do comprimento: riscas atravessadas que o estilete puxa pela haste, e o ocelo pingado gota sobre gota na ponta."""
    r = R(40 + k); b = Banho(40 + k, ["bronze", "musgo", "verde"][k % 3]); cs = [["ouro", "verde", "bronze", "musgo"], ["verde", "ouro", "turquesa", "bronze"], ["musgo", "bronze", "ouro", "verde"]][k % 3]
    for i, x in enumerate(np.arange(-40, 900, 9)):
        for y in (-22, -8, 8, 22): b.gota(x + r.normal(0, 1.5), y + r.normal(0, 2), 6.2, cs[(i + (abs(y) > 10)) % 4])
    b.pente(90, 6, 16, 1.4).pente(90, 6, -16, 1.4, 3)
    return b.risco(0, 0, 46, 9).assa(-30, -40, 760, 40, 2)
@lru_cache(None)
def ocelo(k=0):
    """O olho da pena: seis gotas no mesmo ponto. O estilete entra pela base e faz a reentrância do azul-escuro."""
    b = Banho(70 + k, "musgo"); r = R(70 + k)
    for i in range(70): b.gota(*r.uniform(-60, 60, 2), 7, ["musgo", "ouro", "verde"][i % 3])
    for c, q in (("verde", 15), ("mel", 14), ("bronze", 20), ("cobre", 12), ("turquesa", 17), ("ceu", 9), ("noite", 15)): b.gota(0, 0, q, c)
    return b.risco(0, 0, 11, 4.5).assa(-60, -60, 60, 60, 5, .8)

def pena_cauda(C, esp, larg, k, olho=1.0, tom=1.0, ponta=1.0):
    esp = np.array(esp); L = np.linalg.norm(np.diff(esp, axis=0), axis=1).sum()
    w = lambda t: larg * (np.clip(t * 1.6, 0, 1) ** .5 * .62 + .38 * np.exp(-((t - .93) / .10) ** 2)) * np.sqrt(np.clip((1.0 - t) / .06, 0.05, 1))
    C.peca(tira(esp, w), pena(k), ao_longo(esp), volume=.22, beira=.7, sombra=.5, dist=2.6, tom=tom)
    i = int(len(esp) * .28); C.peca(tira(esp[i:], [1.0, .7]), "palha", volume=0, beira=0, sombra=0, alfa=.8)
    if olho:
        j = int(len(esp) * (1 - 25 * olho / L * larg / 20)); p, q = esp[j], esp[min(j + 2, len(esp) - 1)]; a = math.degrees(math.atan2(*(q - p)[::-1])); f = larg * .92 * olho
        C.peca(elipse(*p, f * 1.18, f * .95, a), ocelo(k % 3), girado(a, *p, 44 / (f * 1.18)), volume=.12, beira=0, sombra=.2, dist=1, veio=.8)

def cauda_fechada(C, base, larg=100, n=54, sem=5):
    """A cauda fechada: penas de comprimentos diferentes, as mais longas embaixo, encostadas como telhas."""
    r = R(sem); B = bez(base, 120); N = normais(B); perfil = lambda t: larg * (.34 + .66 * np.sin(np.clip(t, 0, 1) * math.pi * .62) ** 1.1)
    lista = []
    fil = [(1.0, 5), (.90, 6), (.79, 7), (.68, 7), (.57, 7), (.46, 6), (.36, 5)]
    for f, (e, m) in enumerate(fil):
        for i in range(m):
            u = (i - (m - 1) / 2) / ((m - 1) / 2 + .35) + r.normal(0, .035); lista.append((f, abs(u), e - .055 * abs(u) ** 2 + r.normal(0, .008) - (.02 if i % 2 else 0), u))
    lista.sort(key=lambda z: (z[0], -z[1]))
    C.peca(tira(B[:100], perfil(np.linspace(0, .84, 100)) * .9), P("subcauda"), ao_longo(B), beira=0, volume=.2, sombra=0)
    for k, (f, _, e, u) in enumerate(lista):
        t = np.linspace(.0, max(.12, e), 70); i = np.clip(t * 119, 0, 119); c = np.stack([np.interp(i, range(120), B[:, a]) for a in (0, 1)], 1); nn = np.stack([np.interp(i, range(120), N[:, a]) for a in (0, 1)], 1)
        esp = c + nn * (u * perfil(t) * (.25 + .75 * np.linspace(0, 1, 70) ** .8))[:, None]
        pena_cauda(C, esp, 21 - f * 1.1, k % 9, tom=1.0 - .03 * (f == 0))

def crista(C, x, y, ang=-78, n=11, comp=62, abre=62, e=1.0, cor=None):
    for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)):
        a = math.radians(ang + (i / (n - 1) - .5) * abre); l = comp * (1 - .10 * abs(i / (n - 1) - .5)) * e; x1, y1 = x + math.cos(a) * l, y + math.sin(a) * l
        h = bez([(x, y), (x + math.cos(a) * l * .5 + 3, y + math.sin(a) * l * .5), (x1, y1)], 14); C.peca(tira(h, [1.5 * e, .9 * e]), "cafe", volume=0, beira=0, sombra=.2, dist=1)
        C.peca(suave([(x1 + math.cos(a + d) * k * e, y1 + math.sin(a + d) * k * e) for d, k in ((math.pi, 5), (1.9, 6.5), (.75, 9.5), (0, 11), (-.75, 9.5), (-1.9, 6.5))]), P("verdep" if cor else "azulf"), girado(math.degrees(a), x1, y1, 1.4), volume=.3, beira=.6, sombra=.4, dist=1.2)

def pe(C, x, y, e=1.0, tinta="perna", esp=True, atras=1.0, lado=-1):
    """Pé de galináceo: três dedos para a frente, um curto atrás, um pouco acima."""
    for a, l in ((14, 40), (-3, 46), (30, 32)): r = math.radians(a); q = bez([(x, y - 3), (x + lado * l * .5 * math.cos(r) * e, y - 5 + l * .4 * math.sin(r) * e), (x + lado * l * math.cos(r) * e, y + 2 + l * .55 * math.sin(r) * e)], 16); C.peca(tira(q, [4 * e, 3.6 * e, 2.6 * e, .8]), P(tinta), ao_longo(q), volume=.3, beira=.4, sombra=.4, dist=1.5, tom=atras)
    q = bez([(x, y - 9 * e), (x - lado * 14 * e, y - 6 * e), (x - lado * 20 * e, y + 1)], 10); C.peca(tira(q, [3 * e, 2.4 * e, .8]), P(tinta), ao_longo(q), volume=.3, beira=.4, sombra=.3, dist=1.2, tom=atras)
def perna(C, pts, w, e=1.0, tinta="perna", tom=1.0, espora=True, lado=-1):
    if lado == 1 or len(pts) != 3 or pts[1][0] <= min(pts[0][0], pts[2][0]): q = bez(pts, 24); junta = None
    else: # a junta à vista é o tornozelo: dobra para trás, com ângulo marcado
        u, v, z = np.array(pts, float); m = lambda c, d: bez([c, (c + d) / 2, d], 12); q = np.vstack([m(u, v + (u - v) * .07), m(v + (z - v) * .07, z)]); junta = v
    C.peca(tira(q, [w * 1.15, w * .95, w * .9, w * .86, w * 1.05]), P(tinta), ao_longo(q), volume=.45, beira=.5, sombra=.3, dist=2, tom=tom)
    if junta is not None: C.peca(elipse(junta[0] - 1, junta[1], w * 1.08, w * 1.5), P(tinta), volume=.3, beira=.4, sombra=0, tom=tom)
    if espora: a = q[int(len(q) * .72)]; C.peca(np.array([a + [w * .5 * -lado, -4], a + [(w + 11) * -lado, -8], a + [w * .5 * -lado, 4]]), P(tinta), volume=.2, beira=.4, sombra=0, tom=tom)
    pe(C, *q[-1], e, tinta, atras=tom, lado=lado)

def olho(C, x, y, r, iris="castanho", fecha=False, olhar=(-.15, -.05), palpebra="branco"):
    if fecha: C.peca(elipse(x, y, r * 1.02, r * .92), palpebra, volume=.2, beira=0, sombra=.2, dist=.8, tom=.9); q = bez([(x - r, y), (x, y + r * .75), (x + r, y - r * .1)], 12); C.peca(tira(q, [.6, 1.5, .6]), "cafe", volume=0, beira=0, sombra=0); return
    C.peca(elipse(x, y, r, r * .95), iris, volume=.1, beira=0, sombra=.2, dist=.8); C.peca(elipse(x + r * olhar[0], y + r * olhar[1], r * .66), (.05, .03, .05), volume=0, beira=0, sombra=0); C.peca(elipse(x - r * .30, y - r * .34, r * .24), "branco", volume=0, beira=0, sombra=0)

def cabeca_pavao(C, x, y, humor="normal", tinta="azulf", e=1.0, crist=True, cor=None):
    """Cabeça pequena; duas faixas de pele branca, uma acima e outra abaixo do olho, separadas por uma linha escura que passa por ele."""
    T = lambda pts: [(x + a * e, y + b * e) for a, b in pts]
    if crist: crista(C, x + 14 * e, y - 24 * e, -72, 13, 58, 78 if humor in ("feliz", "aberta") else 58, e, cor)
    ab = {"feliz": 7, "explica": 5, "aberta": 8}.get(humor, 0)
    C.peca(suave(T([(-26, 3), (-46, 6 + ab), (-62, 13 + ab), (-46, 13 + ab), (-24, 13)])), P("bico"), girado(0, x - 70, y), volume=.35, beira=.5, sombra=0, tom=.82)
    if ab: C.peca(suave(T([(-28, 2), (-46, 5), (-30, 9 + ab * .5)])), "vinho", volume=0, beira=0, sombra=0)
    C.peca(suave(T([(-22, -11), (-40, -9), (-58, 0), (-66, 11), (-52, 6), (-24, 7)])), P("bico"), girado(8, x - 70, y - 20), volume=.45, beira=.6, sombra=.4, dist=1.5)
    C.peca(suave(T([(-30, -4), (-22, -20), (0, -29), (24, -23), (36, -4), (34, 18), (14, 27), (-10, 24), (-27, 11)])), P(tinta), girado(24, x - 60, y - 60), volume=.45, beira=.7, sombra=.35, dist=2.2)
    C.peca(suave(T([(-29, -3), (-14, -14), (4, -17), (20, -12), (8, -9), (-10, -6)])), "branco", volume=.2, beira=0, sombra=.3, dist=1)
    C.peca(suave(T([(-24, 7), (-8, 9), (10, 5), (22, 5), (14, 17), (-4, 19), (-19, 14)])), "branco", volume=.2, beira=0, sombra=.3, dist=1)
    C.peca(tira(np.array(T([(-32, 3), (-16, 1), (-2, -1), (16, -3), (30, -6)])), [1.2 * e, 2.6 * e, 3.6 * e, 2.6 * e, 1 * e]), "noite", volume=0, beira=0, sombra=0)
    ol = {"preocupa": (.1, .3), "explica": (-.35, 0)}.get(humor, (-.2, -.05))
    if humor in ("feliz",): q = np.array(T([(-11, 2), (-6, -5), (0, -7), (6, -5), (10, 1)])); C.peca(elipse(x, y - 1 * e, 10 * e, 8 * e), P(tinta), girado(0), volume=0, beira=0, sombra=0); C.peca(tira(q, [.8 * e, 2.4 * e, .8 * e]), "noite", volume=0, beira=0, sombra=0)
    else: olho(C, x - 1 * e, y - 2 * e, 9.5 * e, "castanho", humor == "pisca", ol)
    if humor == "preocupa": C.peca(tira(np.array(T([(-16, -16), (-4, -13), (10, -17)])), [1, 2.4 * e, 1]), "noite", volume=0, beira=0, sombra=0)
    C.peca(elipse(x - 42 * e, y - 1 * e, 3.2 * e, 1.3 * e, 20), "cafe", volume=0, beira=0, sombra=0)

@lru_cache(None)
def _cauda(S, W, H, base=((640, 432), (790, 470), (960, 690), (1130, 752), (1440, 748)), larg=90):
    C = Colagem(W, H, S, 2); cauda_fechada(C, base, larg); return C.im

def leque(C, x, y, raio=440, sem=8):
    """A cauda aberta: penas em leque, cinco arcos de ocelos, as de trás mais longas."""
    r = R(sem)
    for f, (k, m) in enumerate(((1.0, 31), (.85, 28), (.70, 24), (.55, 19), (.41, 14))):
        idx = sorted(range(m), key=lambda i: abs(i - (m - 1) / 2))[::-1]
        for i in idx:
            a = math.radians(-90 + (i / (m - 1) - .5) * (206 - f * 5) + r.normal(0, .5)); l = raio * k * (1 - .05 * abs(i / (m - 1) - .5)); d = np.array([math.cos(a), math.sin(a)]); n = np.array([-d[1], d[0]]); c = (i / (m - 1) - .5) * 30
            pena_cauda(C, bez([(x, y), np.array([x, y]) + d * l * .55 + n * c * .4, np.array([x, y]) + d * l + n * c], 60), 27 - f * 1.6, (i + f) % 9, tom=1 - .04 * (f == 0))

def penas_corpo(C, contorno, esp, sem=1, de=26, ate=1e9, comp=(17, 46), larg=(3.4, 11.5)):
    """Plumagem recortada: tiras estreitas junto à cabeça, que crescem até o peito, cada uma de um papel da mesma família.
    A de cima cobre a base da de baixo, como telha."""
    r = R(sem); S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(esp, axis=0), axis=1))]; N = normais(esp); T = np.gradient(esp, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; cont = np.float32(contorno)[:, None]
    dentro = lambda p: cv2.pointPolygonTest(cont, (float(p[0]), float(p[1])), True); ate = min(ate, S[-1]); s = ate; fil = []
    while s > de:
        f = np.clip((s - de) / 210, 0, 1); L, w = comp[0] + (comp[1] - comp[0]) * f, larg[0] + (larg[1] - larg[0]) * f; fil.append((s, L, w)); s -= L * .50
    for j, (s, L, w) in enumerate(fil):
        i = int(np.searchsorted(S, s).clip(0, len(S) - 1)); passo = w * 1.62
        for u in np.arange(-170, 170, passo) + (j % 2) * passo / 2:
            o = esp[i] + N[i] * u + T[i] * r.normal(0, L * .10); a = math.atan2(T[i][1], T[i][0]) + r.normal(0, .07); fim = o + L * np.array([math.cos(a), math.sin(a)])
            if dentro(o) < w * .35 or dentro(fim) < w * .15: continue
            q = bez([o, o + (fim - o) * .5 + N[i] * r.normal(0, w * .12), fim], 14); fam = r.choice(["azul", "azul", "azulf", "azulf", "verdep"] if s > ate * .72 else ["azul", "azulf"]); du, dv = r.uniform(0, 260), r.uniform(-70, 70); m = ao_longo(q)
            C.peca(tira(q, [w * .55, w * .95, w, w * .92, w * .55]), P(fam), (lambda X, Y, m=m, du=du, dv=dv: (lambda k: (k[0] + du, k[1] + dv))(m(X, Y))), volume=.22, beira=.45, sombra=.42, dist=1.7, tom=float(r.choice([.74, .9, 1.02, 1.16])) + r.normal(0, .03))
def peacock(humor="normal", S=2, cauda=True, W=1500, H=860):
    """O macho, de perfil, virado para a esquerda, com a cauda quase sempre fechada."""
    C = Colagem(W, H, S, 1); dx = {"explica": -8, "preocupa": 10}.get(humor, 0); dy = {"preocupa": 26, "feliz": -8}.get(humor, 0); cx, cy = 330 + dx, 168 + dy
    if cauda: C.im = _cauda(S, W, H).copy()
    C.sem = 1; C.n = 200
    perna(C, [(580, 572), (610, 668), (584, 802)], 7.4, 1.05, tom=.74)
    C.peca(suave([(540, 540), (600, 540), (624, 590), (606, 650), (590, 672), (566, 640)]), P("coxa"), girado(0, 440, 500), volume=.4, beira=.7, sombra=.4, dist=3, tom=.72)
    esp = suave([(cx + 12, cy + 6), (cx + 30, cy + 62), (cx + 28, cy + 150), (420, 440 + dy * .2), (500, 520), (600, 500), (690, 455)], False, 20)
    corpo = suave([(400, 420), (380, 480), (398, 548), (452, 596), (530, 608), (606, 580), (664, 526), (716, 470), (690, 426), (620, 392), (540, 378), (460, 380)])
    C.peca(corpo, P("azul"), ao_longo(esp), volume=.5, beira=.8, sombra=.4, dist=4)
    perna(C, [(510, 592), (542, 686), (514, 820)], 7.8, 1.1)
    C.peca(suave([(462, 548), (510, 520), (566, 540), (576, 592), (552, 640), (528, 672), (506, 640), (476, 602)]), P("coxa"), girado(0, 440, 500), volume=.5, beira=.8, sombra=.45, dist=3)
    dorso = suave([(470, 372), (540, 360), (630, 378), (712, 428), (770, 492), (764, 520), (690, 506), (600, 470), (510, 430)])
    C.peca(dorso, P("dorso"), girado(24, 430, 300), volume=.4, beira=.8, sombra=.45, dist=3)
    for i, (a, b) in enumerate((((556, 520), (752, 560)), ((552, 510), (742, 540)), ((548, 498), (730, 520)))): q = bez([a, ((a[0] + b[0]) / 2, a[1] + 36 - i * 4), b], 24); C.peca(tira(q, [10, 13, 13, 10, .8]), P("remige"), ao_longo(q), volume=.3, beira=.7, sombra=.45, dist=2.2)
    asa = suave([(446, 424), (500, 402), (580, 414), (650, 454), (712, 512), (650, 538), (570, 540), (490, 512), (450, 470)])
    C.peca(asa, P("asa"), girado(22, 430, 350), volume=.42, beira=.9, sombra=.5, dist=3.4)
    pes = suave([(cx + 30, cy - 4), (cx + 42, cy + 40), (cx + 50, cy + 100), (456, 350 + dy * .4), (498, 420), (484, 500), (424, 536), (380, 492), (366, 420), (cx + 4, cy + 150), (cx - 1, cy + 84), (cx - 8, cy + 22)])
    C.peca(pes, P("azul"), ao_longo(esp), volume=.55, beira=.8, sombra=.45, dist=3.4)
    penas_corpo(C, pes, esp, 11)
    cabeca_pavao(C, cx, cy, humor)
    return C

def peacock_leque(humor="aberta", S=2, W=1000, H=860):
    """De frente, com a cauda aberta. Só aparece quando o gráfico está pronto e tem fonte."""
    C = Colagem(W, H, S, 3); x, y = 500, 560; leque(C, x, y, 470)
    for l in (-1, 1): perna(C, [(x + l * 34, y + 90), (x + l * 38, y + 140), (x + l * 34, y + 236)], 7.6, .95, espora=False, lado=l)
    for l in (-1, 1): C.peca(suave([(x + l * 62, y - 40), (x + l * 104, y - 6), (x + l * 104, y + 60), (x + l * 70, y + 104), (x + l * 40, y + 60)]), P("asa"), girado(90, x - 100, y - 100), volume=.4, beira=.8, sombra=.5, dist=3)
    esp = suave([(x - 4, 290), (x + 14, 340), (x + 8, 420), (x, 520), (x, 680)], False, 20)
    frente = suave([(x - 22, 300), (x + 24, 296), (x + 38, 350), (x + 40, 430), (x + 76, 520), (x + 84, 600), (x + 50, 668), (x, 684), (x - 50, 668), (x - 84, 600), (x - 74, 520), (x - 30, 430), (x - 16, 350)]); C.peca(frente, P("azul"), ao_longo(esp), volume=.55, beira=.9, sombra=.5, dist=5); penas_corpo(C, frente, esp, 12)
    cabeca_pavao(C, x - 2, 290, "aberta", e=1.08); return C

def pavoa(humor="normal", S=2, W=900, H=760):
    """A fêmea: parda, pescoço verde, barriga clara, crista e rosto branco, sem a cauda longa."""
    C = Colagem(W, H, S, 5); cx, cy = 250, 150
    for i, (e, d) in enumerate(((0, 0), (14, 12), (26, 26))): q = bez([(560, 380 + d), (680, 400 + d * 1.2), (800 - i * 16, 452 + d * 2)], 24); C.peca(tira(q, [30, 26, 22, 14, 3]), P("parda"), ao_longo(q), volume=.3, beira=.8, sombra=.45, dist=3, tom=.86 + i * .07)
    perna(C, [(464, 492), (494, 588), (470, 700)], 6.8, .98, tom=.74, espora=False)
    C.peca(suave([(300, 370), (290, 430), (326, 500), (400, 540), (490, 530), (570, 470), (610, 410), (540, 350), (420, 330)]), P("ventre"), girado(10, 250, 300), volume=.5, beira=.8, sombra=.4, dist=4)
    perna(C, [(406, 516), (438, 604), (410, 716)], 7.2, 1.02, espora=False)
    C.peca(suave([(366, 480), (410, 462), (460, 480), (466, 530), (436, 580), (408, 572), (380, 532)]), P("ventre"), girado(0, 340, 440), volume=.45, beira=.8, sombra=.4, dist=3)
    C.peca(suave([(340, 340), (420, 318), (520, 332), (610, 384), (650, 424), (560, 440), (470, 440), (380, 410)]), P("parda"), girado(14, 300, 260), volume=.4, beira=.8, sombra=.4, dist=3)
    for i, (a, b) in enumerate((((460, 456), (650, 476)), ((456, 446), (640, 456)))): q = bez([a, (560, a[1] + 34), b], 24); C.peca(tira(q, [10, 13, 13, 9, .8]), P("cafezal"), ao_longo(q), volume=.3, beira=.7, sombra=.45, dist=2)
    C.peca(suave([(346, 370), (400, 348), (490, 362), (570, 408), (620, 452), (540, 474), (450, 470), (370, 432)]), P("penapa"), girado(18, 330, 300), volume=.42, beira=.9, sombra=.5, dist=3.4)
    esp = suave([(cx + 12, cy + 6), (cx + 30, cy + 56), (cx + 26, cy + 130), (330, 370), (400, 430)], False, 20)
    C.peca(suave([(cx + 28, cy - 4), (cx + 40, cy + 40), (cx + 48, cy + 96), (356, 304), (404, 356), (398, 420), (348, 446), (306, 416), (288, 356), (cx + 6, cy + 136), (cx, cy + 80), (cx - 8, cy + 22)]), P("verdep"), ao_longo(esp), volume=.55, beira=.8, sombra=.45, dist=3.4)
    cabeca_pavao(C, cx, cy, humor, "parda2", .97, cor=("castanho",)); return C

def galinhola(humor="normal", S=2, W=900, H=640):
    """Scolopax rusticola: bico reto e comprido, olho grande e recuado, faixas escuras atravessadas no alto da cabeça, plumagem de folha seca."""
    C = Colagem(W, H, S, 7)
    q = bez([(640, 330), (710, 350), (770, 392)], 20); C.peca(tira(q, [40, 34, 24, 8]), P("folhas"), ao_longo(q), volume=.3, beira=.8, sombra=0, tom=.8)
    perna(C, [(518, 460), (534, 522), (516, 580)], 6.4, .8, "rosada", tom=.76, espora=False)
    perna(C, [(452, 470), (468, 534), (448, 598)], 6.8, .85, "rosada", espora=False)
    C.peca(suave([(330, 270), (322, 350), (356, 440), (440, 496), (540, 490), (630, 430), (690, 350), (640, 290), (520, 240), (410, 226)]), P("barrada"), girado(8, 300, 200), volume=.55, beira=.8, sombra=.4, dist=4)
    for i, (a, m, b) in enumerate((((470, 300), (600, 400), (742, 402)), ((456, 300), (580, 396), (712, 386)), ((440, 300), (560, 386), (676, 366)))): h = bez([a, m, b], 26); C.peca(tira(h, [16, 22, 20, 14, 1]), P("folhas"), ao_longo(h), volume=.3, beira=.8, sombra=.5, dist=2.5, tom=.82 + .08 * i)
    C.peca(suave([(396, 252), (470, 224), (570, 250), (640, 306), (668, 352), (590, 366), (490, 350), (420, 312)]), P("folhas"), girado(20, 380, 180), volume=.42, beira=.9, sombra=.5, dist=3.4)
    h = suave([(430, 262), (510, 272), (590, 306), (650, 350)], False); C.peca(tira(h, [2, 6, 5, 1]), P("creme"), ao_longo(h), volume=.2, beira=.4, sombra=.3, dist=1.5)
    k = {"preocupa": 14}.get(humor, 0); cx, cy = 318, 196 + k
    C.peca(suave([(cx + 60, cy - 46), (cx + 110, cy + 6), (cx + 132, cy + 76), (cx + 100, cy + 130), (cx + 40, cy + 136), (cx - 6, cy + 96), (cx - 22, cy + 44)]), P("barrada"), girado(60, 260, 120), volume=.5, beira=.8, sombra=.4, dist=3)
    q = bez([(cx - 44, cy + 14), (cx - 130, cy + 40), (cx - 214, cy + 74)], 20); C.peca(tira(q, [6.5, 4.4, 3.2, 1.6]), P("rosada"), ao_longo(q), volume=.4, beira=.5, sombra=0, tom=.82)
    q = bez([(cx - 40, cy + 2), (cx - 130, cy + 30), (cx - 218, cy + 72)], 20); C.peca(tira(q, [9, 6, 4.4, 3.2]), P("rosada"), ao_longo(q), volume=.45, beira=.6, sombra=.4, dist=1.5)
    C.peca(suave([(cx - 48, cy + 6), (cx - 34, cy - 24), (cx + 4, cy - 54), (cx + 50, cy - 56), (cx + 84, cy - 26), (cx + 82, cy + 20), (cx + 46, cy + 46), (cx + 2, cy + 40), (cx - 32, cy + 28)]), P("folhas2"), girado(-14, 220, 100), volume=.5, beira=.8, sombra=.45, dist=2.6)
    for i, (x0, y0, x1, y1, w) in enumerate(((cx + 14, cy - 56, cx + 22, cy - 30, 7), (cx + 40, cy - 60, cx + 46, cy - 30, 8), (cx + 64, cy - 48, cx + 68, cy - 20, 8), (cx + 83, cy - 24, cx + 82, cy, 6))): C.peca(tira(bez([(x0, y0 + 3), (x1, y1)], 8), [w, w * .9, w * .3]), "cafe", volume=.3, beira=0, sombra=.2, dist=1)
    q = np.array([(cx - 42, cy + 5), (cx - 14, cy - 2), (cx + 10, cy - 8)]); C.peca(tira(q, [3, 3, 2]), "cafe", volume=0, beira=0, sombra=0)
    if humor == "feliz": pass
    C.peca(elipse(cx + 28, cy - 10, 17, 16), "creme", volume=.2, beira=0, sombra=.2, dist=1); olho(C, cx + 28, cy - 10, 13, "cafe", humor == "pisca", (-.1, 0)); return C

def faisao(humor="normal", S=2, W=1200, H=760):
    """Phasianus colchicus, macho: rosto vermelho, cabeça verde-escura, colar branco, peito cor de cobre com escamas, cauda longa barrada."""
    C = Colagem(W, H, S, 9); cx, cy = 260, 160
    for i, (m, b, w) in enumerate((((800, 470), (1140, 560), 15), ((790, 450), (1090, 512), 14), ((770, 430), (1000, 476), 13), ((750, 416), (900, 446), 12))): q = bez([(590, 396), m, b], 60); C.peca(tira(q, [16, w + 3, w, w * .7, 1]), P("barras"), ao_longo(q), volume=.3, beira=.8, sombra=.45, dist=3, tom=.86 + .045 * i)
    perna(C, [(470, 498), (502, 594), (478, 706)], 6.8, .98, tom=.74)
    C.peca(suave([(310, 370), (300, 430), (336, 500), (410, 540), (500, 530), (580, 470), (630, 410), (560, 352), (430, 334)]), P("cobre"), girado(16, 260, 300), volume=.5, beira=.8, sombra=.4, dist=4)
    perna(C, [(414, 522), (446, 610), (420, 722)], 7.2, 1.02)
    C.peca(suave([(378, 484), (424, 466), (472, 486), (476, 536), (446, 588), (418, 580), (392, 540)]), P("cafezal"), girado(0, 340, 470), volume=.45, beira=.8, sombra=.4, dist=3)
    C.peca(suave([(350, 344), (430, 322), (530, 336), (620, 384), (676, 432), (580, 440), (480, 440), (390, 412)]), P("ourado"), girado(16, 310, 260), volume=.4, beira=.8, sombra=.4, dist=3)
    for i, (a, b) in enumerate((((470, 456), (662, 478)), ((466, 446), (650, 458)))): q = bez([a, (570, a[1] + 34), b], 24); C.peca(tira(q, [10, 13, 13, 9, .8]), P("folhas"), ao_longo(q), volume=.3, beira=.7, sombra=.45, dist=2)
    C.peca(suave([(360, 374), (414, 352), (500, 364), (580, 410), (634, 454), (550, 476), (460, 472), (384, 436)]), P("ourado2"), girado(20, 330, 300), volume=.42, beira=.9, sombra=.5, dist=3.4)
    esp = suave([(cx + 12, cy + 6), (cx + 30, cy + 56), (cx + 30, cy + 120), (330, 360), (410, 420)], False, 20)
    C.peca(suave([(cx + 60, cy + 96), (356, 294), (410, 350), (406, 420), (350, 446), (310, 416), (290, 356), (cx + 4, cy + 130), (cx + 8, cy + 104)]), P("cobre"), ao_longo(esp), volume=.5, beira=.8, sombra=.45, dist=3.4)
    C.peca(suave([(cx + 30, cy - 6), (cx + 44, cy + 36), (cx + 58, cy + 84), (cx + 34, cy + 108), (cx + 2, cy + 104), (cx - 4, cy + 60), (cx - 8, cy + 20)]), P("verdeesc"), ao_longo(esp), volume=.5, beira=.8, sombra=.4, dist=3)
    q = bez([(cx - 4, cy + 96), (cx + 30, cy + 118), (cx + 68, cy + 88)], 16); C.peca(tira(q, [5, 9, 7]), "branco", ao_longo(q), volume=.35, beira=0, sombra=.4, dist=2)
    T = lambda pts: [(cx + a, cy + b) for a, b in pts]
    C.peca(suave(T([(24, -24), (40, -40), (52, -40), (44, -22), (34, -10)])), P("verdeesc"), girado(-40, cx, cy), volume=.3, beira=.6, sombra=.3, dist=1.5)
    C.peca(suave(T([(-24, 4), (-44, 7), (-54, 14), (-42, 14), (-24, 13)])), "palha", volume=.35, beira=.4, sombra=0, tom=.8)
    C.peca(suave(T([(-22, -10), (-38, -9), (-52, 0), (-58, 12), (-46, 6), (-24, 7)])), "palha", volume=.45, beira=.5, sombra=.4, dist=1.5)
    C.peca(suave(T([(-28, -4), (-20, -20), (2, -28), (26, -22), (36, -4), (33, 18), (14, 27), (-10, 24), (-25, 11)])), P("verdeesc"), girado(24, cx - 60, cy - 60), volume=.45, beira=.7, sombra=.35, dist=2.2)
    C.peca(suave(T([(-26, -3), (-14, -17), (6, -19), (20, -8), (20, 8), (10, 24), (-4, 30), (-14, 20), (-24, 9)])), P("carne"), girado(0, cx - 40, cy - 40), volume=.45, beira=0, sombra=.4, dist=1.4)
    olho(C, cx + 1, cy - 4, 8.6, "mel", humor == "pisca", (-.15, 0), "rosa"); C.peca(tira(bez([(cx - 10, cy - 15), (cx + 2, cy - 18 + (4 if humor == "preocupa" else 0)), (cx + 14, cy - 12)], 10), [.8, 2, .8]), "cafe", volume=0, beira=0, sombra=0); return C
TODAS = {"peacock": peacock, "leque": peacock_leque, "pavoa": pavoa, "galinhola": galinhola, "faisao": faisao}
if __name__ == "__main__":
    import sys, time; from PIL import Image
    t = time.time(); im = TODAS[sys.argv[1]](*(sys.argv[2:3] or ["normal"]), 2).solta(); f = Image.new("RGBA", im.size, "#f6eeda"); f.alpha_composite(im); f.convert("RGB").resize((im.width // 2, im.height // 2), Image.LANCZOS).save(f"/root/arte/{sys.argv[1]}.png"); print(time.time() - t)

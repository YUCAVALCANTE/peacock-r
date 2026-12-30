"""Colagem: cada parte do bicho é um recorte de papel marmorizado, com a beira do papel à mostra e sombra na folha de baixo.
O veio acompanha a anatomia porque a cor é lida no tanque em coordenadas da própria peça (ao longo e através dela)."""
import numpy as np, math, skia, cv2
from numba import njit, prange
from marmore import *

def bez(p, n=60):
    """Bézier de qualquer grau."""
    p = np.array(p, float); t = np.linspace(0, 1, n)[:, None]; k = len(p) - 1
    return sum(math.comb(k, i) * (1 - t) ** (k - i) * t ** i * p[i] for i in range(k + 1))
def suave(pts, fecha=True, n=14):
    """Catmull-Rom pelos pontos dados."""
    p = np.array(pts, float); m = len(p); s = []
    for i in range(m if fecha else m - 1):
        a, b, c, d = (p[(i - 1) % m], p[i], p[(i + 1) % m], p[(i + 2) % m]) if fecha else (p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, m - 1)])
        for t in np.linspace(0, 1, n, endpoint=False): s.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not fecha: s.append(p[-1])
    return np.array(s)
def normais(p):
    d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; return np.stack([-d[:, 1], d[:, 0]], 1)
def tira(esp, larg):
    """Contorno de uma tira ao longo da espinha; larg = meia largura (número, lista ou função de 0 a 1)."""
    esp = np.array(esp, float); t = np.linspace(0, 1, len(esp)); w = larg(t) if callable(larg) else np.interp(t, np.linspace(0, 1, len(np.atleast_1d(larg))), np.atleast_1d(larg))
    n = normais(esp) * w[:, None]; return np.vstack([esp + n, (esp - n)[::-1]])
def elipse(x, y, a, b=None, ang=0, n=48):
    b = b or a; t = np.linspace(0, 2 * math.pi, n, endpoint=False); c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); u, v = a * np.cos(t), b * np.sin(t); return np.stack([x + u * c - v * s, y + u * s + v * c], 1)

@njit(parallel=True, cache=True)
def _perto(X, Y, P, S):
    n = X.size; s = np.empty(n); t = np.empty(n)
    for i in prange(n):
        m = 1e18; a = 0.0; b = 0.0
        for k in range(len(P) - 1):
            ux, uy = P[k + 1, 0] - P[k, 0], P[k + 1, 1] - P[k, 1]; L2 = ux * ux + uy * uy + 1e-12; q = ((X[i] - P[k, 0]) * ux + (Y[i] - P[k, 1]) * uy) / L2
            lo = -9.0 if k == 0 else 0.0; hi = 9.0 if k == len(P) - 2 else 1.0; q = min(max(q, lo), hi)
            dx, dy = X[i] - P[k, 0] - q * ux, Y[i] - P[k, 1] - q * uy; d = dx * dx + dy * dy
            if d < m: m = d; L = math.sqrt(L2); a = S[k] + q * L; b = (ux * dy - uy * dx) / L
        s[i] = a; t[i] = b
    return s, t
def ao_longo(esp):
    """Mapa (x, y) -> (distância ao longo da espinha, distância para o lado)."""
    P = np.array(esp, float); S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    def f(X, Y): s, t = _perto(X.ravel(), Y.ravel(), P, S); return s.reshape(X.shape), t.reshape(X.shape)
    return f
def girado(ang, ox=0, oy=0, e=1.0):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); return lambda X, Y: (((X - ox) * c + (Y - oy) * s) * e, (-(X - ox) * s + (Y - oy) * c) * e)

class Colagem:
    def __init__(self, w, h, S=2, semente=1): self.w, self.h, self.S = w, h, S; self.im = np.zeros((int(h * S), int(w * S), 4), np.float32); self.sem = semente; self.n = 0  # RGB já multiplicado pelo alfa
    def mascara(self, p, caixa, ss=1):
        x0, y0, x1, y1 = caixa; q = self.S; sf = skia.Surface(x1 - x0, y1 - y0); c = sf.getCanvas(); c.clear(0); c.translate(-x0, -y0); c.scale(q, q)
        for r in (p if isinstance(p, list) else [p]):
            k = skia.Path(); k.addPoly([skia.Point(float(a), float(b)) for a, b in r], True); c.drawPath(k, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
        return np.array(sf.makeImageSnapshot().toarray())[:, :, 3].astype(np.float32) / 255
    def _caixa(self, p, folga):
        a = np.vstack(p if isinstance(p, list) else [p]); q = self.S; H, W = self.im.shape[:2]
        return max(0, int((a[:, 0].min() - folga) * q)), max(0, int((a[:, 1].min() - folga) * q)), min(W, int((a[:, 0].max() + folga) * q) + 1), min(H, int((a[:, 1].max() + folga) * q) + 1)
    def _poe(self, cx, cor, a):
        x0, y0, x1, y1 = cx; d = self.im[y0:y1, x0:x1]; d[..., :3] = cor * a[..., None] + d[..., :3] * (1 - a[..., None]); d[..., 3] = a + d[..., 3] * (1 - a)
    def peca(self, p, tinta, mapa=None, volume=.35, beira=1.0, sombra=.42, dist=3.0, veio=.6, raio=None, alfa=1.0, tom=1.0):
        """Recorta p em `tinta` (Banho ou nome de cor). beira = largura do filete de papel; volume = curva da peça; dist = altura sobre a folha de baixo."""
        self.n += 1; q = self.S; cx = self._caixa(p, dist * 3 + 4); x0, y0, x1, y1 = cx
        if x1 <= x0 or y1 <= y0: return self
        m = self.mascara(p, cx); h, w = m.shape
        if sombra:
            s = cv2.GaussianBlur(m, (0, 0), max(.6, dist * q * .62)); M = np.float32([[1, 0, dist * q * .30], [0, 1, dist * q * .62]]); s = cv2.warpAffine(s, M, (w, h)); base = self.im[y0:y1, x0:x1, 3]
            self._poe(cx, np.float32([.10, .07, .09]), s * sombra * np.clip(base * 1.0, 0, 1))
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float64); X, Y = (xx + .5) / q, (yy + .5) / q
        if isinstance(tinta, Banho):
            u, v = (mapa(X, Y) if mapa else (X, Y))
            if tinta.seco: cor = tinta.olha(u, v, veio)
            else:  # tanque lido direto: nove leituras por ponto, para o veio fino não sair serrilhado
                cor = 0
                for a in (-1, 0, 1):
                    for b in (-1, 0, 1): U, V = X + a / (3 * q), Y + b / (3 * q); U, V = mapa(U, V) if mapa else (U, V); cor = cor + tinta.olha(U, V, veio) / 9
        else: cor = np.broadcast_to(COR[tinta] if isinstance(tinta, str) else np.float32(tinta), (h, w, 3)).copy()
        cor = papel(cor, self.sem * 97 + self.n, .8) * tom
        dt = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5) / q
        if volume:
            r = raio or max(2.0, float(dt.max())); z = np.sqrt(np.clip(1 - (1 - np.clip(dt / r, 0, 1)) ** 2, 0, 1)) * r; z = cv2.GaussianBlur(z, (0, 0), max(1.0, r * q * .10)); gy, gx = np.gradient(z); luz = (-gx * .45 - gy * .80) * q
            cor = cor * (1 + volume * np.clip(luz, -1.1, .7) * .55)[..., None]
        if beira: b = np.clip((beira - dt) * q, 0, 1) * (m > .5); cor = cor * (1 - b[..., None] * .82) + np.float32([.985, .955, .885]) * b[..., None] * .82
        self._poe(cx, np.clip(cor, 0, 1).astype(np.float32), m * alfa); return self
    def cola(self, o, x, y, e=1.0, ang=0, espelha=False, sombra=.3, dist=5):
        """Cola outra colagem (imagem RGBA já solta) com sombra."""
        q = self.S; a = o.im if isinstance(o, Colagem) else o; qs = (o.S if isinstance(o, Colagem) else self.S); H, W = self.im.shape[:2]; h, w = a.shape[:2]
        if espelha: a = a[:, ::-1]
        f = e * q / qs; c, s = math.cos(math.radians(ang)) * f, math.sin(math.radians(ang)) * f; M = np.float32([[c, -s, x * q - c * w / 2 + s * h / 2], [s, c, y * q - s * w / 2 - c * h / 2]])
        r = cv2.warpAffine(a if f > .6 else cv2.GaussianBlur(a, (0, 0), .35 / f), M, (W, H), flags=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC); r = np.clip(r, 0, 1); cx = (0, 0, W, H)
        if sombra: k = cv2.GaussianBlur(r[..., 3], (0, 0), dist * q * .6); k = cv2.warpAffine(k, np.float32([[1, 0, dist * q * .3], [0, 1, dist * q * .7]]), (W, H)); self._poe(cx, np.float32([.10, .07, .09]), k * sombra * self.im[..., 3])
        self.im = r + self.im * (1 - r[..., 3:]); return self
    def solta(self):
        from PIL import Image
        a = self.im[..., 3:]; c = np.where(a > 1e-4, self.im[..., :3] / np.maximum(a, 1e-4), 0); return Image.fromarray(srgb(np.dstack([c, a])), "RGBA")

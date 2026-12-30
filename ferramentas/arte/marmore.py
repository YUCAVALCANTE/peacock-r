"""Papel marmorizado de verdade, em conta: cada gota empurra a tinta que já estava na água e cada pente a arrasta.
As duas operações têm inversa exata (Lu, Jaffer e outros, "Mathematical Marbling", 2012), então a cor de um ponto da folha sai
desfazendo as passadas de trás para a frente até achar a gota onde ele nasceu. Nada aqui é foto nem textura pronta."""
import numpy as np, math
from numba import njit, prange

# paleta do GDD: azul-pavão, verde, ouro velho, vinho e marfim (e o quase preto da tinta)
COR = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    marfim="f6eeda", creme="ead9b0", azul="14507f", anil="17305f", noite="12203c", ceu="3f8fb0", turquesa="1f9a9c", verde="1f6f5a", musgo="4c7a3f",
    ouro="c08a2c", bronze="8a5a22", mel="e0b354", vinho="7a1f3d", rosa="b4525f", castanho="6a3b22", cafe="3a2318", cinza="8c8577", folha="a9793f", palha="d8bd84", branco="fffaf0", cobre="a8481f", carmim="b3202c").items()}

GOTA, PENTE, ONDA, CARACOL = 0, 1, 2, 3

@njit(parallel=True, fastmath=True, cache=True)
def _olha(X, Y, ops, cores, fundo):
    n = X.size; sai = np.empty((n, 3), np.float32); borda = np.empty(n, np.float32); qual = np.empty(n, np.int32)
    for i in prange(n):
        x, y = X[i], Y[i]; achou = -1; rho = 0.0
        for k in range(ops.shape[0] - 1, -1, -1):
            o = ops[k]; t = int(o[0])
            if t == 0:
                dx, dy = x - o[1], y - o[2]; d2 = dx * dx + dy * dy; r2 = o[3] * o[3]
                if d2 > 500 * r2: continue
                if d2 < r2: achou = int(o[4]); rho = math.sqrt(d2 / r2); break
                f = math.sqrt(1 - r2 / d2); x = o[1] + dx * f; y = o[2] + dy * f
            elif t == 1:  # ang, desloc, espaco, forca, fino
                c, s = math.cos(o[1]), math.sin(o[1]); d = -x * s + y * c - o[2]
                if o[3] > 0: d = d - o[3] * round(d / o[3])
                z = o[4] * o[5] / (abs(d) + o[5]); x -= z * c; y -= z * s
            elif t == 2:  # ang, ampl, onda, fase
                c, s = math.cos(o[1]), math.sin(o[1]); d = x * c + y * s; z = o[2] * math.sin(6.2831853 * d / o[3] + o[4]); x += z * s; y -= z * c
            elif t == 3:  # cx, cy, raio, giro
                dx, dy = x - o[1], y - o[2]; d = math.sqrt(dx * dx + dy * dy)
                if d < o[3]:
                    q = 1 - d / o[3]; a = -o[4] * q * q * (3 - 2 * q); c, s = math.cos(a), math.sin(a); x = o[1] + dx * c - dy * s; y = o[2] + dx * s + dy * c
        qual[i] = achou; borda[i] = rho
        for j in range(3): sai[i, j] = cores[achou, j] if achou >= 0 else fundo[j]
    return sai, borda, qual

class Banho:
    """Um tanque. gota, chuva, pente, vaivem, onda e caracol acumulam; olha() devolve a cor em qualquer ponto."""
    def __init__(self, semente=1, fundo="marfim"):
        self.r = np.random.default_rng(semente); self.ops = []; self.cores = []; self.fundo = COR[fundo]
    def _cor(self, c):
        v = COR[c] if isinstance(c, str) else np.asarray(c, np.float32); self.cores.append(np.clip(v + self.r.normal(0, .012, 3), 0, 1)); return len(self.cores) - 1
    def gota(self, x, y, r, cor): self.ops.append([GOTA, x, y, r, self._cor(cor), 0]); return self
    def chuva(self, n, caixa, raio, cores, varia=.45):
        """n gotas espalhadas por igual (sorteio com distância), cada cor de uma vez, como quem salpica o pincel."""
        x0, y0, x1, y1 = caixa; lista = cores if isinstance(cores, (list, tuple)) and not isinstance(cores[0], float) else [cores]
        for i in range(n):
            melhor = None
            for _ in range(6):
                p = (self.r.uniform(x0, x1), self.r.uniform(y0, y1)); d = min([math.hypot(p[0] - o[1], p[1] - o[2]) for o in self.ops[-14:] if o[0] == GOTA] or [1e9])
                if melhor is None or d > melhor[0]: melhor = (d, p)
            self.gota(*melhor[1], raio * math.exp(self.r.normal(0, varia)), lista[i % len(lista)])
        return self
    def pente(self, ang, espaco, forca, fino=None, desloc=0.0): self.ops.append([PENTE, math.radians(ang), desloc, espaco, forca, fino or max(espaco * .16, 2), ]); return self
    def risco(self, ang, desloc, forca, fino): self.ops.append([PENTE, math.radians(ang), desloc, 0, forca, fino]); return self
    def vaivem(self, ang, espaco, forca, fino=None, desloc=0.0): return self.pente(ang, espaco, forca, fino, desloc).pente(ang, espaco, -forca, fino, desloc + espaco / 2)
    def onda(self, ang, ampl, comp, fase=0.0): self.ops.append([ONDA, math.radians(ang), ampl, comp, fase, 0]); return self
    def caracol(self, x, y, raio, giro): self.ops.append([CARACOL, x, y, raio, giro, 0]); return self
    def assa(self, x0, y0, x1, y1, q=3, veio=.6):
        """Imprime um pedaço do tanque uma vez só; as peças que usam o mesmo papel leem a folha impressa."""
        self.seco = None; import hashlib, os; ch = os.path.expanduser('~/.cache/marmore'); os.makedirs(ch, exist_ok=True); a = f"{ch}/{hashlib.md5(repr((self.ops, [c.tolist() for c in self.cores], self.fundo.tolist(), x0, y0, x1, y1, q, veio)).encode()).hexdigest()}.npy"
        if os.path.exists(a): self.seco = (np.load(a), x0, y0, q); return self
        f = self.folha(int((x1 - x0) * q), int((y1 - y0) * q), 2, 1 / q, veio, x0, y0).astype(np.float32); self.seco = (f, x0, y0, q); np.save(a[:-4] + str(os.getpid()) + '.npy', f); os.replace(a[:-4] + str(os.getpid()) + '.npy', a); return self
    seco = None
    def olha(self, X, Y, veio=.5):
        """Cor (h, w, 3) nos pontos dados. veio = quanto a tinta se junta na beira de cada gota."""
        if self.seco:
            import cv2
            f, x0, y0, q = self.seco; return cv2.remap(f, ((X - x0) * q - .5).astype(np.float32), ((Y - y0) * q - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        s = X.shape; ops = np.array([o[:6] for o in self.ops], np.float64).reshape(-1, 6)
        c, b, q = _olha(X.ravel().astype(np.float64), Y.ravel().astype(np.float64), ops, np.array(self.cores or [[0, 0, 0]], np.float32), self.fundo)
        k = np.where(q >= 0, 1 - veio * .22 * np.clip((b - .55) / .45, 0, 1) ** 3 + veio * .10 * (1 - b), 1)[:, None]
        return np.clip(c * k, 0, 1).reshape(*s, 3)
    def folha(self, w, h, ss=2, escala=1.0, veio=.5, x0=0, y0=0):
        """Folha w × h; escala = unidades do tanque por pixel."""
        yy, xx = np.mgrid[0:h * ss, 0:w * ss].astype(np.float64); im = self.olha(x0 + (xx + .5) / ss * escala, y0 + (yy + .5) / ss * escala, veio)
        return im.reshape(h, ss, w, ss, 3).mean((1, 3)) if ss > 1 else im

def ruido(h, w, esc, semente=0, oit=3):
    """Ruído suave em [-1, 1], para a fibra do papel e a aguada da tinta."""
    import cv2
    r = np.random.default_rng(semente); t = np.zeros((h, w), np.float32); a = 1.0; tot = 0
    for _ in range(oit):
        g = r.normal(0, 1, (max(2, int(h / esc) + 3), max(2, int(w / esc) + 3))).astype(np.float32); t += a * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); tot += a; a *= .55; esc = max(1.2, esc / 2.3)
    return np.clip(t / tot / 1.6, -1, 1)

def papel(im, semente=0, forca=1.0):
    """Assenta a tinta no papel: grão fino, fibra e uma aguada desigual, que é o que separa folha impressa de degradê de computador."""
    h, w = im.shape[:2]; r = np.random.default_rng(semente)
    g = r.normal(0, .016, (h, w)).astype(np.float32); a = ruido(h, w, 60, semente + 1) * .028 + ruido(h, w, 5, semente + 2) * .018
    return np.clip(im * (1 + (g + a)[..., None] * forca), 0, 1)

def srgb(im): return (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)

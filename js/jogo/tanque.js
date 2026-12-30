// Peacock.r: a tinta na água, em conta. Cada gota é uma mancha guardada como contorno (lista de pontos). Pingar empurra as outras para
// fora sem mudar a área delas; o pente arrasta a água e a força cai com a distância do dente. As fórmulas são as da marmorização
// matemática (Lu, Jaffer e outros, 2012). A mesma conta sai em R no arquivo que a pessoa baixa.
export const LARG = 900, ALT = 600;
const PONTOS = 160, MAX_PONTOS = 1400;
export function criarTanque() {
  let gotas = [], passos = [], marcos = [];
  // onde o contorno esticou demais, entra um ponto no meio: a curva continua lisa
  const refina = pts => { if (pts.length > MAX_PONTOS) return pts; const r = []; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; r.push(a); if ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 > 90) r.push([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]); } return r; };
  const move = f => { for (const g of gotas) g.p = refina(g.p.map(f)); };
  const faz = {
    gota([x, y, r, cor]) { move(([a, b]) => { const dx = a - x, dy = b - y, d2 = dx * dx + dy * dy || 1e-6, k = Math.sqrt(1 + r * r / d2); return [x + dx * k, y + dy * k]; }); gotas.push({ cor, p: Array.from({ length: PONTOS }, (_, i) => [x + r * Math.cos(2 * Math.PI * i / PONTOS), y + r * Math.sin(2 * Math.PI * i / PONTOS)]) }); },
    pente([eixo, de, dist, forca, largura]) { const o = eixo ? 0 : 1; move(p => { const c = p[o], m = ((c - de) % dist + dist) % dist, d = Math.min(m, dist - m), z = forca * largura / (d + largura); return eixo ? [p[0], p[1] + z] : [p[0] + z, p[1]]; }); },
    volta([x, y, r, forca]) { move(([a, b]) => { const dx = a - x, dy = b - y, d = Math.hypot(dx, dy); if (d < 1e-6) return [a, b]; const z = forca * 26 / (Math.abs(d - r) + 26), an = z / d, c = Math.cos(an), s = Math.sin(an); return [x + dx * c - dy * s, y + dx * s + dy * c]; }); },
  };
  const aplica = (nome, args) => { passos.push([nome, args]); faz[nome](args); };
  return {
    gota: (x, y, r, cor) => aplica('gota', [Math.round(x), Math.round(y), r, cor]), pente: (...a) => aplica('pente', a), volta: (...a) => aplica('volta', a.map(Math.round)),
    // marca() abre um grupo: o que vier depois, de um clique só, se desfaz junto. Limpar também se desfaz.
    marca() { marcos.push(passos); passos = [...passos]; if (marcos.length > 60) marcos.shift(); },
    limpar() { gotas = []; passos = []; }, desfazer() { const v = marcos.pop(); if (!v) return false; gotas = []; passos = []; v.forEach(([n, a]) => aplica(n, a)); return true; },
    get gotas() { return gotas.length; }, get passos() { return passos; },
    pintar(ctx, w, h, fundo = '#efe4cb') { const e = w / LARG; ctx.fillStyle = fundo; ctx.fillRect(0, 0, w, h); for (const g of gotas) { ctx.beginPath(); g.p.forEach(([x, y], i) => (i ? ctx.lineTo(x * e, y * e) : ctx.moveTo(x * e, y * e))); ctx.closePath(); ctx.fillStyle = g.cor; ctx.fill(); } },
  };
}
// o desenho da pessoa, escrito em R sem pacote nenhum
export function emR(passos, pt) {
  const linhas = passos.map(([n, a]) => ({ gota: () => `gota(${a[0]}, ${a[1]}, ${a[2]}, "${a[3]}")`, pente: () => `pente(${a[0] ? 'TRUE' : 'FALSE'}, ${a.slice(1).join(', ')})`, volta: () => `volta(${a.join(', ')})` })[n]());
  return `# ${pt ? 'Papel marmorizado feito no Peacock.r. Rode no RStudio: ele desenha a sua folha.' : 'Marbled paper made in Peacock.r. Run it in RStudio: it draws your sheet.'}
tinta <- list(); cores <- character()

refina <- function(p) {
  if (nrow(p) > 1400) return(p)
  q <- p[c(2:nrow(p), 1), ]
  longe <- rowSums((p - q)^2) > 90
  meio <- (p + q) / 2
  ordem <- order(c(seq_len(nrow(p)), which(longe) + 0.5))
  rbind(p, meio[longe, , drop = FALSE])[ordem, ]
}
mexe <- function(f) tinta <<- lapply(tinta, function(p) refina(f(p)))

gota <- function(x, y, r, cor) {
  mexe(function(p) {
    d <- cbind(p[, 1] - x, p[, 2] - y)
    k <- sqrt(1 + r^2 / pmax(rowSums(d^2), 1e-6))
    cbind(x + d[, 1] * k, y + d[, 2] * k)
  })
  a <- 2 * pi * (0:159) / 160
  tinta[[length(tinta) + 1]] <<- cbind(x + r * cos(a), y + r * sin(a))
  cores <<- c(cores, cor)
}
pente <- function(vertical, de, dist, forca, largura) mexe(function(p) {
  m <- (p[, if (vertical) 1 else 2] - de) %% dist
  z <- forca * largura / (pmin(m, dist - m) + largura)
  if (vertical) cbind(p[, 1], p[, 2] + z) else cbind(p[, 1] + z, p[, 2])
})
volta <- function(x, y, r, forca) mexe(function(p) {
  dx <- p[, 1] - x; dy <- p[, 2] - y; d <- pmax(sqrt(dx^2 + dy^2), 1e-6)
  a <- forca * 26 / (abs(d - r) + 26) / d
  cbind(x + dx * cos(a) - dy * sin(a), y + dx * sin(a) + dy * cos(a))
})

${linhas.join('\n')}

par(mar = c(0, 0, 0, 0), bg = "#efe4cb")
plot(NULL, xlim = c(0, ${LARG}), ylim = c(${ALT}, 0), asp = 1, axes = FALSE, xlab = "", ylab = "", xaxs = "i", yaxs = "i")
for (i in seq_along(tinta)) polygon(tinta[[i]], col = cores[i], border = NA)
`;
}

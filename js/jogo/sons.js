// Peacock.r: os sons do jogo, calculados na hora com Web Audio, sem nenhum arquivo. Cítara, com a corda que entorta.
// Dois controles nos ajustes: os sons do jogo e a voz do bicho. Nada toca antes do primeiro toque da pessoa.
let ligado = true, voz = true, a = null, ultimo = 0;
export const somLigado = () => ligado;
export const vozLigada = () => voz;
export function ligarSons(sons, bicho) { ligado = !!sons; voz = !!bicho; }

const vezes = (n, f) => { for (let i = 0; i < n; i++) f(i); };
const mesa = (a, saida) => {
  const tom = (f, t, d, v, tipo = 'sine', { ate = f, ataque = 0.006, meio = 0 } = {}) => {
    const o = a.createOscillator(), g = a.createGain(); o.type = tipo; o.frequency.setValueAtTime(f, t);
    if (meio) o.frequency.exponentialRampToValueAtTime(meio, t + d * 0.4);
    o.frequency.exponentialRampToValueAtTime(ate, t + d);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + ataque); g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    o.connect(g).connect(saida); o.start(t); o.stop(t + d + 0.03);
  };
  const sopro = (t, d, v, f, { ate = f, q = 1, ataque = 0.01, tipo = 'bandpass' } = {}) => {
    const n = Math.ceil(a.sampleRate * d), b = a.createBuffer(1, n, a.sampleRate), x = b.getChannelData(0); for (let i = 0; i < n; i++) x[i] = Math.random() * 2 - 1;
    const s = a.createBufferSource(), k = a.createBiquadFilter(), g = a.createGain(); s.buffer = b; k.type = tipo; k.Q.value = q; k.frequency.setValueAtTime(f, t); k.frequency.exponentialRampToValueAtTime(ate, t + d);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + ataque); g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    s.connect(k).connect(g).connect(saida); s.start(t);
  };
  const corda = (f, t, d, v, brilho = 0.5, perda = 0.996) => {
    const sr = a.sampleRate, n = Math.ceil(sr * d), p = Math.round(sr / f), b = a.createBuffer(1, n, sr), x = b.getChannelData(0);
    for (let i = 0; i < p; i++) x[i] = Math.random() * 2 - 1;
    for (let i = p; i < n; i++) x[i] = perda * (brilho * x[i - p] + (1 - brilho) * x[i - p + (i - p > 0 ? -1 : 0)]);
    for (let i = 0; i < n; i++) x[i] *= 1 - i / n;
    const s = a.createBufferSource(), g = a.createGain(); s.buffer = b; g.gain.value = v; s.connect(g).connect(saida); s.start(t); return s;
  };
  const voz = (t, d, v, alt, formas, { tremor = 0, q = 5, ataque = 0.04, solta = 0.35, tipo = 'sawtooth', ar = 0 } = {}) => {
    const o = a.createOscillator(), g = a.createGain(), linha = (p, L) => L.forEach((x, i) => i ? p.linearRampToValueAtTime(x, t + d * i / (L.length - 1)) : p.setValueAtTime(x, t));
    o.type = tipo; linha(o.frequency, alt.length > 1 ? alt : [alt[0], alt[0]]);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + ataque); g.gain.setValueAtTime(v, t + Math.max(ataque, d * (1 - solta))); g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    let fim = g; if (tremor) { const m = a.createGain(), l = a.createOscillator(), p = a.createGain(); m.gain.value = 0.55; p.gain.value = 0.45; l.frequency.value = tremor; l.connect(p).connect(m.gain); g.connect(m); fim = m; l.start(t); l.stop(t + d); }
    formas.forEach(([L, w]) => { const k = a.createBiquadFilter(), z = a.createGain(); k.type = 'bandpass'; k.Q.value = q; linha(k.frequency, L.length > 1 ? L : [L[0], L[0]]); z.gain.value = w; o.connect(k).connect(z).connect(g); if (ar) sopro(t, d, v * w * ar, L[0], { ate: L.at(-1), q, ataque }); });
    fim.connect(saida); o.start(t); o.stop(t + d + 0.05);
  };
  return { tom, sopro, corda, voz, a, saida };
};
const VOLUME = {certo: 0.29, erro: 0.22, pagina: 0.5, fim: 0.34, bicho: 0.25};
const SONS = {
  pagina: ({ sopro }, t) => { vezes(9, i => sopro(t + i * .024, .035, .2 + i * .04, 2400 + i * 260, { q: 1.4 })); return .28; },
  certo: ({ corda, tom }, t) => { const s = corda(440, t, 1.1, .5, .95); s.playbackRate.setValueAtTime(.89, t); s.playbackRate.linearRampToValueAtTime(1.0, t + .14); corda(660, t + .2, 1, .4, .95); tom(220, t, 1, .12, 'triangle', { ataque: .05 }); return 1.3; },
  erro: ({ corda }, t) => { const s = corda(370, t, .8, .6, .95, .994); s.playbackRate.setValueAtTime(1, t + .05); s.playbackRate.linearRampToValueAtTime(.8, t + .5); return .8; },
  fim: ({ corda, tom }, t) => { tom(220, t, 2.4, .14, 'triangle', { ataque: .2 }); tom(330, t, 2.4, .08, 'triangle', { ataque: .2 }); [440, 466, 554, 587, 660, 698, 831, 880].forEach((f, i) => corda(f, t + i * .13, i > 6 ? 1.5 : .5, .38, .95)); return 2.6; },
  bicho: ({ voz }, t) => { [0, .85].forEach(d => voz(t + d, .65, .7, [620, 1050, 980, 560], [[[900, 1700, 1300, 700], 1], [[2600, 3000, 2100], .6]], { q: 2.2, ataque: .05 })); return 1.6; } 
};
function tocar(nome) {
  if (document.hidden || (navigator.userActivation && !navigator.userActivation.hasBeenActive)) return;
  try {
    a ||= new (window.AudioContext || window.webkitAudioContext)();
    if (a.state === 'suspended') a.resume();
    const g = a.createGain(); g.gain.value = VOLUME[nome]; g.connect(a.destination);
    SONS[nome](mesa(a, g), a.currentTime + 0.02);
  } catch { /* sem áudio, sem problema */ }
}
// dois sons no mesmo instante viram um só
function efeito(nome) {
  if (!ligado || performance.now() - ultimo < 250) return;
  ultimo = performance.now(); tocar(nome);
}
export const som = { certo: () => efeito('certo'), erro: () => efeito('erro'), pagina: () => efeito('pagina'), fim: () => efeito('fim') };
let falou = 0;
export function vozDoBicho() {
  if (!voz || performance.now() - falou < 900) return;
  falou = performance.now(); tocar('bicho');
}

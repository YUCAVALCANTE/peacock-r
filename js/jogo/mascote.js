// Peacock.r: o Peacock vivo. O mesmo desenho em cinco poses (normal, piscando, explicando, feliz, preocupado), empilhadas; o CSS troca uma
// pela outra e faz a respiração. Com "reduzir movimento" só troca a expressão. Ao lado (ou embaixo, no celular), o balão com a fala.
import { h, bicho, nomeQuem, BICHOS } from './ui.js';
import { gestoDeEspera } from './espera.js';

const [W, H] = BICHOS.peacock;
export function peacockVivo(classe = '') {
  const cara = n => h('img', { class: `gv-${n}`, src: `img/peacock${n === 'normal' ? '' : `-${n}`}.webp`, alt: '', width: W, height: H, decoding: 'async' });
  const el = h('div', { class: `peacock-vivo ${classe}`, 'aria-hidden': 'true' }, ['normal', 'pisca', 'explica', 'feliz', 'preocupa'].map(cara));
  let tempo = null;
  return { el, reagir(tipo) {
    clearTimeout(tempo); el.classList.remove('feliz', 'preocupa', 'explica');
    if (!tipo) return;
    el.classList.add(tipo);
    if (tipo === 'preocupa') tempo = setTimeout(() => el.classList.remove(tipo), 2600);
  } };
}
// O guia das telas focadas: retrato (celular) ou corpo inteiro (computador) com o balão. dizer(texto) troca a fala.
export function guia(limpar, rico) {
  const vivo = peacockVivo('no-palco'), balao = h('div', { class: 'balao', role: 'status' });
  const ret = h('span', { class: 'guia-ret', 'aria-hidden': 'true' }, ['', '-feliz', '-preocupa'].map(s => h('img', { class: `gr${s || '-normal'}`, src: `img/retrato-peacock${s}.webp`, alt: '', width: 200, height: 200 })));
  const el = h('div', { class: 'guia' }, h('div', { class: 'guia-fala' }, ret, balao), vivo.el);
  gestoDeEspera(el);
  return { el, balao, dizer(txt) { limpar(balao).append(rico(txt)); }, reagir(x) { vivo.reagir(x); el.dataset.humor = x || ''; } };
}
export { bicho, nomeQuem };

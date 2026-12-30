// Peacock.r: a oficina livre. Um tanque de marmorizar, em que a tinta segue a mesma conta do papel de verdade, e uma mesa de R com
// tabelas prontas e sem nota. Tudo acontece no aparelho: nada do que se escreve é enviado.
import { t, tx, L, getLang } from './i18n.js';
import { h, s, limpar, rodape, anunciar, bicho } from './ui.js';
import { criarTanque, emR, LARG, ALT } from './tanque.js';
import { corredor } from './quadros.js';
import * as E from './estado.js';

const botao = (rot, cls, fn) => h('button', { type: 'button', class: `btn ${cls}`, onclick: fn }, rot);
function baixar(nome, coisa, tipo = 'text/plain;charset=utf-8') { const a = h('a', { href: URL.createObjectURL(coisa instanceof Blob ? coisa : new Blob([coisa], { type: tipo })), download: nome }); document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); E.ajustar('oficina', 1); anunciar(L('Arquivo baixado.', 'File downloaded.')); }

const TINTAS = [['#1b2140', 'nanquim', 'ink blue'], ['#0f5a8a', 'azul', 'blue'], ['#1f7a63', 'verde', 'green'], ['#d39a2b', 'ocre', 'ochre'], ['#a3275a', 'vinho', 'wine'], ['#f7efdc', 'cru', 'cream']];
function mesaTanque() {
  const T = criarTanque(), tela = h('canvas', { width: LARG, height: ALT, id: 'of-tela', role: 'img', 'aria-label': L('Tanque com tinta boiando. Use os botões ao lado para pingar e pentear pelo teclado.', 'Tank with floating ink. Use the buttons beside it to drop and comb from the keyboard.') }), ctx = tela.getContext('2d');
  let cor = TINTAS[1][0], raio = 46, vez = 0; const estado = h('p', { class: 'small', role: 'status' });
  const pinta = () => T.pintar(ctx, LARG, ALT), conta = () => { estado.textContent = L(`${T.gotas} ${T.gotas === 1 ? 'gota' : 'gotas'} na água.`, `${T.gotas} ${T.gotas === 1 ? 'drop' : 'drops'} on the water.`); };
  const cheio = () => { if (T.gotas < 140) return false; estado.textContent = L('A água está cheia de tinta. Penteie, ou limpe para começar outra folha.', 'The water is full of ink. Comb it, or clear it to start another sheet.'); return true; };
  const pinga = (x, y, r = raio, c = cor) => { if (cheio()) return; T.marca(); T.gota(x, y, r, c); pinta(); conta(); };
  const penteia = (...a) => { if (!T.gotas) { estado.textContent = L('Pingue alguma tinta antes de pentear.', 'Drop some ink before combing.'); return; } T.marca(); T.pente(...a); pinta(); anunciar(L('Penteado.', 'Combed.')); };
  tela.addEventListener('pointerdown', e => { const b = tela.getBoundingClientRect(); pinga((e.clientX - b.left) / b.width * LARG, (e.clientY - b.top) / b.height * ALT); });
  function chuva() { // salpico: muitas gotas, em posições sorteadas
    T.marca(); for (let i = 0; i < 34 && T.gotas < 140; i++) T.gota(40 + Math.random() * (LARG - 80), 40 + Math.random() * (ALT - 80), 26 + Math.random() * 34, TINTAS[(vez++) % TINTAS.length][0]); pinta(); conta();
  }
  const potes = h('fieldset', { class: 'of-tintas' }, h('legend', {}, L('Tinta', 'Ink')), h('div', { class: 'of-potes' }, TINTAS.map(([c, pt, en], i) => h('label', { class: 'of-pote' }, h('input', { type: 'radio', name: 'tinta', value: c, checked: i === 1, onchange: () => { cor = c; } }), s('svg', { viewBox: '0 0 26 26', 'aria-hidden': 'true' }, s('path', { d: 'M13 1c5 7 9 10 9 15a9 9 0 0 1-18 0C4 11 8 8 13 1z', fill: c, stroke: '#1b2140', 'stroke-width': 1.5 })), L(pt, en)))));
  const tam = h('select', { id: 'of-tam', onchange: e => { raio = +e.target.value; } }, [[26, L('Pequena', 'Small')], [46, L('Média', 'Medium')], [80, L('Grande', 'Large')]].map(([v, x]) => h('option', { value: v }, x))); tam.value = '46';
  chuva(); chuva(); chuva(); [[0, 0, 90, 150, 22], [0, 45, 90, -150, 22]].forEach(a => T.pente(...a)); pinta(); conta();
  return h('section', { class: 'papel of-mesa', 'data-parte': '3', 'aria-labelledby': 'of-1' }, h('h2', { id: 'of-1' }, L('O tanque', 'The tank')),
    h('p', {}, L('Toque na água para pingar. Cada gota empurra as outras sem mudar a área delas: é geometria, e a mesma conta sai em R no arquivo que você baixa.', 'Tap the water to drop ink. Each drop pushes the others without changing their area: it\'s geometry, and the same maths comes out in R in the file you download.')),
    h('div', { class: 'of-tanque' }, h('div', { class: 'of-agua' }, tela), h('div', {}, potes, h('p', {}, h('label', { for: 'of-tam', class: 'of-rot' }, L('Tamanho da gota', 'Drop size')), tam),
      h('p', { class: 'of-rot' }, L('Pingar', 'Drop')), h('div', { class: 'of-ferr' }, botao(L('No meio', 'In the middle'), 'vazado mini', () => pinga(LARG / 2, ALT / 2)), botao(L('Salpicar', 'Sprinkle'), 'vazado mini', () => { if (!cheio()) chuva(); })),
      h('p', { class: 'of-rot' }, L('Pentear', 'Comb')), h('div', { class: 'of-ferr' }, botao(L('Na horizontal', 'Sideways'), 'vazado mini', () => penteia(0, 0, 100, (vez++ % 2 ? -1 : 1) * 150, 20)), botao(L('Na vertical', 'Up and down'), 'vazado mini', () => penteia(1, 0, 90, (vez++ % 2 ? -1 : 1) * 130, 18)), botao(L('Pente fino', 'Fine comb'), 'vazado mini', () => penteia(1, 11, 22, (vez++ % 2 ? -1 : 1) * 46, 5)), botao(L('Caracol', 'Snail'), 'vazado mini', () => { if (!T.gotas) { penteia(); return; } T.marca(); for (let y = 100; y < ALT; y += 200) for (let x = 90; x < LARG; x += 180) T.volta(x, y, 40, 190); pinta(); anunciar(L('Caracóis feitos.', 'Snails made.')); })),
      estado)),
    h('p', { class: 'acoes' }, botao(L('Deitar o papel e baixar (PNG)', 'Lay the paper and download (PNG)'), 'tinta', () => { const g = h('canvas', { width: LARG * 2, height: ALT * 2 }); T.pintar(g.getContext('2d'), LARG * 2, ALT * 2); g.toBlob(b => baixar('peacock-r.png', b)); }), botao(L('Baixar a folha em R', 'Download the sheet as R'), 'vazado', () => baixar(L('minha-folha.R', 'my-sheet.R'), emR(T.passos, getLang() === 'pt'))),
      botao(L('Desfazer', 'Undo'), 'vazado', () => { if (T.desfazer()) { pinta(); conta(); } else estado.textContent = L('Não há mais o que desfazer.', 'Nothing left to undo.'); }), botao(L('Limpar a água', 'Clear the water'), 'vazado', () => { T.marca(); T.limpar(); pinta(); conta(); })));
}

const LIVRO = 'library(dplyr)\nlibrary(ggplot2)\n\n';
const RECEITAS = [
  [L => L('Pinguins: resumo por espécie', 'Penguins: summary by species'), (L) => `${LIVRO}penguins |>\n  filter(!is.na(body_mass)) |>\n  group_by(species) |>\n  summarise(n = n(), ${L('media', 'average')} = mean(body_mass), ${L('desvio', 'spread')} = sd(body_mass))`],
  [L => L('Pinguins: bico, por espécie', 'Penguins: bill, by species'), L => `${LIVRO}penguins |>\n  filter(!is.na(bill_len)) |>\n  ggplot(aes(x = bill_len, y = bill_dep, colour = species, shape = species)) +\n  geom_point() +\n  geom_smooth(method = "lm", se = FALSE) +\n  labs(title = "${L('Dentro de cada espécie, bico mais longo é mais alto', 'Within each species, longer bills are deeper')}",\n       x = "${L('Comprimento do bico (mm)', 'Bill length (mm)')}", y = "${L('Altura do bico (mm)', 'Bill depth (mm)')}")`],
  [L => L('Carros de 1974: consumo e peso', 'Cars from 1974: fuel use and weight'), L => `${LIVRO}mtcars |>\n  mutate(${L('km_por_litro', 'km_per_litre')} = mpg * 0.425) |>\n  ggplot(aes(x = wt, y = ${L('km_por_litro', 'km_per_litre')})) +\n  geom_point() +\n  labs(x = "${L('Peso (mil libras)', 'Weight (thousand lb)')}", y = "${L('Quilômetros por litro', 'Kilometres per litre')}")`],
  [L => L('Página em branco', 'Blank page'), L => `${LIVRO}# ${L('escreva aqui', 'write here')}\n`]];
function mesaR() {
  const esc = h('select', { id: 'of-rec' }, RECEITAS.map((r, i) => h('option', { value: i }, r[0](L)))), K = corredor({ codigo: RECEITAS[0][1](L), arquivo: 'oficina.R', antes: '', guardar: 'oficina' });
  const prontas = new Set(RECEITAS.flatMap(r => [r[1]((a) => a), r[1]((a, b) => b)])), troca = h('p', { class: 'of-troca', role: 'status', hidden: true });
  const por = i => { K.ed.valor = RECEITAS[i][1](L); K.limpar(); troca.hidden = true; };
  // código escrito pela pessoa só sai com um segundo clique
  esc.addEventListener('change', () => { const i = +esc.value; if (prontas.has(K.ed.valor) || !K.ed.valor.trim()) { por(i); return; }
    troca.hidden = false; limpar(troca).append(L('Isto substitui o código que você escreveu. ', 'This replaces the code you wrote. '), botao(L('Substituir', 'Replace'), 'vazado mini', () => { por(i); K.ed.area.focus(); }), ' ', botao(L('Manter o meu', 'Keep mine'), 'vazado mini', () => { troca.hidden = true; esc.focus(); })); });
  return h('section', { class: 'papel of-mesa', 'data-parte': '1', 'aria-labelledby': 'of-2' }, h('h2', { id: 'of-2' }, L('A mesa de R', 'The R table')),
    h('p', {}, L('Escreva o que quiser. Além do R básico, esta mesa tem as partes do dplyr, tidyr, ggplot2, readr, stringr, purrr e outros que o curso usa, e os dados que vêm com o R: ', 'Write whatever you like. Besides base R, this table has the parts of dplyr, tidyr, ggplot2, readr, stringr, purrr and others that the course uses, plus the data that ships with R: '), h('code', {}, 'penguins'), ', ', h('code', {}, 'mtcars'), ', ', h('code', {}, 'airquality'), ', ', h('code', {}, 'iris'), '. ', L('Função que faltar aqui funciona no RStudio.', 'Any function missing here will work in RStudio.')),
    h('p', {}, h('label', { for: 'of-rec' }, L('Começar de', 'Start from')), ' ', esc), troca,
    h('div', { class: 'quadro q-editor' }, h('p', { class: 'q-tit' }, h('code', {}, 'oficina.R')), K.ed.el, h('div', { class: 'cd-pe' }, K.bRodar, K.estado, botao(L('Baixar o código', 'Download the code'), 'vazado mini', () => baixar('oficina.R', K.ed.valor)))), K.painel);
}

export function telaOficina(raiz) {
  limpar(raiz).append(h('div', { class: 'pagina larga' }, h('a', { class: 'voltar', href: '#/' }, '‹ ', t('voltarEstante')), h('article', { class: 'oficina' }, h('header', { class: 'of-capa' }, bicho('peacock-explica'), h('div', {}, h('h1', { tabindex: '-1' }, t('oficina')),
    h('p', { class: 'lead' }, L('Um tanque e uma mesa de R, sem missão e sem nota. Mexa, erre e leve o resultado com você.', 'A tank and an R table, with no mission and no score. Play, get it wrong and take the results with you.')))), mesaTanque(), mesaR()), rodape()));
  raiz.querySelector('h1').focus();
}

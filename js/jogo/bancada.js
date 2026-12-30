// Peacock.r: a bancada. A pessoa prevê, escolhe os argumentos, roda e compara. Todos os resultados foram calculados em R
// (ferramentas/gerar_conteudo.py) e viajam com o conteúdo: abre na hora e funciona sem esperar o R baixar.
import { tx, L } from './i18n.js';
import { h, rico, limpar, anunciar } from './ui.js';
import { quadroTabela, quadroSaida, lg } from './quadros.js';
import { trecho } from './editor.js';
import { grafico } from './grafico.js';

let serie = 0;
const cumpre = (r, m) => r[m.m] != null && (m.op === '>=' ? r[m.m] >= m.x - 1e-9 : m.op === '==' ? Math.abs(r[m.m] - m.x) < 1e-9 : r[m.m] <= m.x + 1e-9);
export function bancada(ex) {
  const n = ++serie, v = Object.fromEntries(ex.campos.map(c => [c.id, c.ini ?? null])), rodadas = []; let previu = null, travado = false, sujo = true;
  const fmt = (m, x) => (x == null ? 'NA' : `${(+x).toLocaleString(L('pt-BR', 'en-GB'), { minimumFractionDigits: m.casas ?? 0, maximumFractionDigits: m.casas ?? 0 })}${m.suf || ''}`);
  const volta = h('div', { class: 'ms-volta' }), entradas = [], estado = h('p', { class: 'cd-estado', role: 'status' }), cod = h('div', { class: 'bc-cod' });
  const aviso = h('p', { class: 'ms-aviso', hidden: true }, L('Você mudou o código. Rode de novo.', 'You changed the code. Run it again.'));
  const opcoes = (nome, ops, marcado, aoMudar) => ops.map((o, i) => { const id = `${nome}-${i}`, inp = h('input', { type: 'radio', name: nome, id, value: String(i), onchange: () => aoMudar(i) }); if (marcado === i) inp.checked = true; return h('div', { class: 'ms-op' }, inp, h('label', { for: id }, rico(o, 'span'))); });
  const pintaCod = () => { let c = tx(ex.codigo); for (const k of ex.campos) { const o = k.ops.find(z => z.v === v[k.id]); c = c.replaceAll(`{${k.id}}`, o ? tx(o.c ?? o.t).replace(/`/g, '') : '___'); } limpar(cod).append(trecho(c.replace(/^\n+/, ''), L('O código que vai rodar', 'The code that will run'))); };
  const prever = ex.prever ? h('fieldset', { class: 'ms-campo um prever' }, h('legend', {}, L('Antes de rodar: ', 'Before running: '), rico(ex.prever.q, 'span')), opcoes(`pv${n}`, ex.prever.ops, null, i => { if (rodadas.length) return; previu = i; })) : null;
  const campos = ex.campos.map((c, ci) => { const f = h('fieldset', { class: 'ms-campo um' }, h('legend', {}, rico(c.rot, 'span')), c.nota ? rico(c.nota, 'p', { class: 'small' }) : null, h('div', { class: 'ms-ops' }, opcoes(`bc${n}-${ci}`, c.ops.map(o => o.t), c.ops.findIndex(o => o.v === v[c.id]), i => { v[c.id] = c.ops[i].v; pintaCod(); if (rodadas.length) { sujo = true; aviso.hidden = false; volta.classList.add('velha'); } }))); entradas.push([c, f]); return f; });
  const rot = (id, x) => tx(ex.campos.find(c => c.id === id).ops.find(o => o.v === x).t).replace(/[*`]/g, ''), metas = h('ul', { class: 'bc-metas' });
  const cobre = () => Object.entries(ex.cobrir || {}).map(([id, vs]) => [id, vs.filter(x => !rodadas.some(r => r.v[id] === x))]).filter(x => x[1].length);
  function pintarMetas() {
    const u = sujo ? null : rodadas.at(-1), li = (ok, x) => h('li', { class: ok ? 'passou' : '' }, h('span', { 'aria-hidden': 'true' }, ok ? '✓ ' : '○ '), h('span', { class: 'visualmente-oculto' }, ok ? L('Cumprido: ', 'Met: ') : L('Falta: ', 'To do: ')), rico(x, 'span'));
    limpar(metas).append((ex.metas || []).map(m => li(u && cumpre(u.r.m, m), m.t)), ex.cobrir ? li(!cobre().length, ex.cobrirTx) : null);
  }
  function mostrar() {
    const u = rodadas.at(-1).r, M = ex.medidas;
    limpar(volta).append(u.graf ? h('div', { class: 'quadro q-graf' }, grafico(lg(u.graf))) : null, u.tab ? quadroTabela(u.tab) : null, u.saida ? quadroSaida(u.saida) : null,
      M.length ? h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': L('O que você já rodou', 'What you\'ve run so far') }, h('table', { class: 'tab-papel bc-tab' }, h('caption', {}, L('O que você já rodou', 'What you\'ve run so far')), h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, '#'), ex.campos.map(c => h('th', { scope: 'col' }, rico(c.curto || c.rot, 'span'))), M.map(k => h('th', { scope: 'col', class: 'num' }, tx(k.rot))))),
        h('tbody', {}, rodadas.map((r, i) => h('tr', { class: i === rodadas.length - 1 ? 'ultima' : null }, h('th', { scope: 'row' }, String(i + 1)), ex.campos.map(c => h('td', { 'data-rot': tx(c.curto || c.rot).replace(/`/g, '') }, rot(c.id, r.v[c.id]))), M.map(k => h('td', { class: 'num', 'data-rot': tx(k.rot) }, fmt(k, r.r.m[k.id])))))))) : null,
      ex.prever && previu != null ? h('p', { class: 'bc-previu' }, h('b', {}, previu === ex.prever.certa ? L('Sua previsão bateu. ', 'Your prediction held. ') : L('Não foi o que você previu. ', 'Not what you predicted. ')), rico(ex.prever.fim, 'span')) : null);
  }
  function executa() {
    if (travado) return; const f = ex.campos.filter(c => v[c.id] == null);
    if (f.length) { estado.textContent = L(`Falta escolher: ${f.map(c => tx(c.rot).replace(/`/g, '')).join(', ')}.`, `Still to choose: ${f.map(c => tx(c.rot).replace(/`/g, '')).join(', ')}.`); return; }
    if (ex.prever && previu == null) { estado.textContent = L('Primeiro marque a sua previsão. Errar aqui não conta contra você.', 'Mark your prediction first. Getting it wrong costs nothing.'); return; }
    const r = ex.res[ex.campos.map(c => c.ops.findIndex(o => o.v === v[c.id])).join('-')], igual = rodadas.findIndex(x => JSON.stringify(x.v) === JSON.stringify(v)); if (igual >= 0) rodadas.splice(igual, 1); rodadas.push({ v: { ...v }, r }); if (rodadas.length > 9) rodadas.shift();
    sujo = false; aviso.hidden = true; volta.classList.remove('velha'); estado.textContent = ''; prever?.querySelectorAll('input').forEach(i => { i.disabled = true; });
    mostrar(); pintarMetas(); anunciar(ex.medidas.map(k => `${tx(k.rot)}: ${fmt(k, r.m[k.id])}`).join('; ') || L('Rodou.', 'Done.'));
  }
  const bt = h('button', { type: 'button', class: 'btn azul ms-soltar', onclick: executa }, L('Rodar', 'Run'));
  const vazia = () => limpar(volta).append(h('div', { class: 'ms-vazia' }, h('img', { src: 'img/mesa/oficina.webp', alt: '', width: 240, height: 240 }), h('p', {}, L('O banho está parado. Escolha e rode.', 'The bath is still. Choose and run.'))));
  vazia(); pintarMetas(); pintaCod();
  const por = nv => { for (const [c, f] of entradas) { v[c.id] = nv[c.id] ?? null; f.querySelectorAll('input').forEach((i, k) => { i.checked = c.ops[k].v === v[c.id]; }); } pintaCod(); };
  return {
    el: h('div', { class: 'mesa' }, h('div', { class: 'ms-bilhete' }, h('div', { class: 'ms-pedido' }, h('p', { class: 'q-tit' }, L('O que se pede', 'The goal')), metas), prever, campos, cod, bt, estado), h('div', { class: 'ms-lado' }, aviso, volta)), focar: () => bt, valores: () => ({ ...v }),
    recomecar: h('button', { type: 'button', class: 'btn vazado', onclick: () => { if (travado) return; por(Object.fromEntries(ex.campos.map(c => [c.id, c.ini ?? null]))); rodadas.length = 0; sujo = true; aviso.hidden = true; vazia(); pintarMetas(); } }, L('Recomeçar', 'Start over')),
    conferir() {
      if (!rodadas.length || sujo) return { vazio: L('Rode o que você escolheu antes de verificar.', 'Run your choice before checking.') };
      const u = rodadas.at(-1), fm = (ex.metas || []).filter(m => !cumpre(u.r.m, m)), fc = cobre(); if (!fm.length && !fc.length) return { ok: true, detalhe: `rodadas ${rodadas.length}` };
      return { ok: false, quase: fm.length + fc.length === 1 && rodadas.length > 1, detalhe: `metas ${fm.length}`, porque: fm[0]?.porque, msg: fm.length ? L('A última rodada ainda não cumpre tudo o que se pede. Veja a lista com ○.', 'The last run doesn\'t meet everything yet. See the list with ○.') : L(`Falta rodar também: ${fc.flatMap(([id, vs]) => vs.map(x => rot(id, x))).join(', ')}.`, `Still to run: ${fc.flatMap(([id, vs]) => vs.map(x => rot(id, x))).join(', ')}.`) };
    },
    travar() { travado = true; bt.disabled = true; entradas.forEach(([, f]) => f.querySelectorAll('input').forEach(i => { i.disabled = true; })); },
  };
}

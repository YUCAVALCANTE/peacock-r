// Peacock.r: os quadros da mesa. Código, saída, tabela e gráfico, para ler; e os exercícios próprios do jogo:
//   codigo   escrever R que roda no navegador (js/jogo/r.js), conferido também com outros dados
//   passos   prever o tamanho da tabela depois de cada linha da corrente (|>) e ver a tabela de verdade
//   marcar   marcar linhas, colunas ou células de uma tabela
//   cacar    marcar no código as linhas que respondem à pergunta
// Nada depende só de cor: prova tem ✓ ou ✕ e a palavra.
import { t, tx, L, getLang } from './i18n.js';
import { h, rico, limpar, anunciar } from './ui.js';
import { trecho, colorir, criarEditor } from './editor.js';
import { preparar, rodar, parar } from './r.js';
import { grafico } from './grafico.js';

let serie = 0;
const oculto = s => h('span', { class: 'visualmente-oculto' }, s);
export const lg = o => (o && typeof o === 'object' && ('pt' in o) ? o[getLang()] ?? o.pt : o); // tabelas e gráficos feitos nos dois idiomas
const lista = v => (v == null ? [] : Array.isArray(v) ? v : [v]);
export const quadroSaida = (txt, titulo) => h('div', { class: 'quadro q-saida' }, h('p', { class: 'q-tit' }, titulo ? tx(titulo) : L('Saída', 'Output')), h('pre', { class: 'saida', tabindex: '0', role: 'region', 'aria-label': L('Saída do programa', 'Program output') }, tx(txt)));
export const quadroCodigo = c => h('figure', { class: 'quadro q-codigo' }, h('figcaption', {}, h('code', {}, tx(c.arquivo))), trecho(tx(c.codigo), L(`Código: ${tx(c.arquivo)}`, `Code: ${tx(c.arquivo)}`)));
const TIPO = { chr: ['texto', 'text'], dbl: ['número', 'number'], int: ['número inteiro', 'whole number'], fct: ['fator', 'factor'], ord: ['fator em ordem', 'ordered factor'], date: ['data', 'date'], lgl: ['lógico', 'logical'], list: ['lista', 'list'] };
const num = x => x === 'int' || x === 'dbl';
// tabela mais larga que a tela avisa que tem mais coluna ao lado, para ninguém ler um número cortado
const olho = 'ResizeObserver' in window ? new ResizeObserver(l => l.forEach(({ target: t }) => t.classList.toggle('tem-mais', t.scrollWidth > t.clientWidth + 2))) : null;
const vigiar = el => { olho?.observe(el); return el; };
export function quadroTabela(tab0, { nome, legenda, compara, marcar, rotulo } = {}) {
  const T = lg(tab0), nomes = lista(T.nomes), tipos = lista(T.tipos), dados = T.dados.map ? T.dados : [], C = compara && lg(compara), velhas = C ? new Set(lista(C.nomes)) : null, extra = T.linhas - dados.length;
  const tam = L(`${T.linhas} ${T.linhas === 1 ? 'linha' : 'linhas'} × ${nomes.length} ${nomes.length === 1 ? 'coluna' : 'colunas'}`, `${T.linhas} ${T.linhas === 1 ? 'row' : 'rows'} × ${nomes.length} ${nomes.length === 1 ? 'column' : 'columns'}`);
  return vigiar(h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': `${rotulo ? `${rotulo}, ` : ''}${nome ? `${tx(nome)}: ` : ''}${tam}` }, h('table', { class: 'tab-papel tab-r' },
    h('caption', {}, nome ? h('code', {}, tx(nome)) : null, nome ? ' ' : null, h('span', { class: 'tab-tam' }, tam, T.grupos ? L(`, em grupos por ${lista(T.grupos).join(', ')}`, `, grouped by ${lista(T.grupos).join(', ')}`) : ''), legenda ? h('span', { class: 'tab-leg' }, tx(legenda)) : null, h('span', { class: 'tab-mais', 'aria-hidden': 'true' }, L('Há mais colunas: role para o lado ›', 'More columns: scroll sideways ›'))),
    h('thead', {}, h('tr', {}, nomes.map((n, j) => h('th', { scope: 'col', class: [num(tipos[j]) ? 'num' : '', velhas && !velhas.has(n) ? 'nova' : ''].join(' ').trim() || null }, marcar?.modo === 'coluna' ? marcar.botao(n, j, n) : n, h('small', {}, h('span', { 'aria-hidden': 'true' }, `<${tipos[j]}>`), oculto(` ${L(...(TIPO[tipos[j]] || [tipos[j], tipos[j]]))}`), velhas && !velhas.has(n) ? L(' nova', ' new') : ''))))),
    h('tbody', {}, dados.map((l, i) => h('tr', {}, lista(l).map((v, j) => { const x = v == null ? h('span', { class: 'na' }, 'NA') : v === '' ? h('span', { class: 'na' }, '""') : v; return h('td', { class: num(tipos[j]) ? 'num' : null }, marcar && (marcar.modo === 'celula' || (marcar.modo === 'linha' && j === 0)) ? marcar.botao(x, marcar.modo === 'linha' ? i : `${i}-${j}`, marcar.modo === 'linha' ? L(`linha ${i + 1}: ${lista(l).join(', ')}`, `row ${i + 1}: ${lista(l).join(', ')}`) : L(`linha ${i + 1}, ${nomes[j]}: ${v ?? 'NA'}`, `row ${i + 1}, ${nomes[j]}: ${v ?? 'NA'}`)) : x); }))),
      extra > 0 ? h('tr', { class: 'mais' }, h('td', { colspan: nomes.length }, L(`e mais ${extra} ${extra === 1 ? 'linha' : 'linhas'}`, `and ${extra} more ${extra === 1 ? 'row' : 'rows'}`))) : null))));
}
export const quadroGrafico = c => { const g = lg(c.spec); return h('div', { class: 'quadro q-graf' }, grafico(g, { alt: c.alt ? tx(c.alt) : null, legenda: c.legenda ? tx(c.legenda) : null })); };
const varal = itens => h('div', { class: 'quadro q-varal' }, h('p', { class: 'q-tit' }, L('A conferência', 'The checks')), h('ul', { class: 'varal' }, itens.map(([x, ok, extra]) => h('li', { class: ok ? 'passou' : 'nao' }, h('span', { class: 'vr-m', 'aria-hidden': 'true' }, ok ? '✓' : '✕'), h('span', {}, oculto(ok ? L('Certo: ', 'OK: ') : L('Problema: ', 'Problem: ')), rico(x, 'span'), extra ? h('small', {}, extra) : null)))));

// ---------- caçar no código ----------
export function cacar(ex) {
  const n = ++serie, caixas = {}, arq = tx(ex.arquivo), certo = new Set(ex.alvos);
  const caixa = h('div', { class: 'df df-cacar', role: 'group', 'aria-label': L(`Linhas de ${arq}: marque`, `Lines of ${arq}: mark`) }, ex.linhas.map((o, i) => {
    const l = tx(o), corpo = h('code', {}, colorir(l || ' '));
    if (!l.trim()) return h('div', { class: 'df-l' }, h('span', { class: 'df-c' }), corpo);
    const id = `dl${n}-${i}`, c = h('input', { type: 'checkbox', id, onchange: () => caixa.querySelectorAll('.certa,.errada').forEach(x => x.classList.remove('certa', 'errada')) }); caixas[i] = c;
    corpo.style.setProperty('--recuo', `${l.search(/\S/) + 4}ch`); // a linha que quebra no celular continua para dentro, não parece comando novo
    return h('div', { class: 'df-l df-m' }, h('span', { class: 'df-c' }, c), h('label', { for: id }, corpo));
  }));
  return {
    el: h('div', { class: 'cacar' }, h('p', { class: 'instrucao' }, ex.alvos.length === 1 ? L('Marque uma linha.', 'Mark one line.') : L(`Marque ${ex.alvos.length} linhas.`, `Mark ${ex.alvos.length} lines.`)), h('figure', { class: 'quadro q-codigo' }, h('figcaption', {}, h('code', {}, arq)), caixa)),
    focar: () => Object.values(caixas)[0],
    conferir() {
      const m = Object.keys(caixas).map(Number).filter(i => caixas[i].checked); if (!m.length) return { vazio: L('Marque pelo menos uma linha.', 'Mark at least one line.') };
      const sobra = m.filter(i => !certo.has(i)), falta = ex.alvos.filter(i => !caixas[i].checked);
      m.forEach(i => caixas[i].closest('.df-l').classList.add(certo.has(i) ? 'certa' : 'errada'));
      if (!sobra.length && !falta.length) return { ok: true, detalhe: 'linhas' };
      return { ok: false, quase: sobra.length + falta.length === 1, porque: sobra.length ? ex.porques?.[sobra[0]] : null, detalhe: `sobra ${sobra.length} falta ${falta.length}`, msg: contaErro(sobra.length, falta.length) };
    },
    travar() { Object.values(caixas).forEach(c => { c.disabled = true; }); },
  };
}
const contaErro = (s, f) => [s ? L(`${s === 1 ? 'Uma marcada não é' : `${s} marcadas não são`} o que se procura (com ✕).`, `${s === 1 ? 'One marked isn\'t' : `${s} marked aren't`} what you're after (with ✕).`) : '', f ? L(`Falta marcar ${f}.`, `${f} still to mark.`) : ''].join(' ').trim();

// ---------- marcar na tabela ----------
export function marcar(ex) {
  const sel = new Map(), certo = new Set(ex.alvos.map(String)); let travado = false;
  const botao = (x, chave, rotulo) => { const k = String(chave), b = h('button', { type: 'button', class: 'mk', 'data-k': k, 'aria-pressed': 'false', 'aria-label': rotulo, onclick: () => { if (travado) return; el.querySelectorAll('.certa,.errada').forEach(z => z.classList.remove('certa', 'errada')); if (sel.has(k)) sel.delete(k); else sel.set(k, b); b.setAttribute('aria-pressed', String(sel.has(k))); b.closest('tr')?.classList.toggle('mk-linha', ex.modo === 'linha' && sel.has(k)); } }, h('span', { class: 'mk-c', 'aria-hidden': 'true' }), x); return b; };
  const n = ex.alvos.length, q = { linha: [L('uma linha', 'one row'), L(`${n} linhas`, `${n} rows`)], coluna: [L('uma coluna', 'one column'), L(`${n} colunas`, `${n} columns`)], celula: [L('uma célula', 'one cell'), L(`${n} células`, `${n} cells`)] }[ex.modo][n === 1 ? 0 : 1];
  const el = h('div', { class: 'marcar' }, h('p', { class: 'instrucao' }, L(`Marque ${q}.`, `Mark ${q}.`)), quadroTabela(ex.tab, { nome: ex.nome, marcar: { modo: ex.modo, botao } }));
  return { el, focar: () => el.querySelector('.mk'),
    conferir() {
      if (!sel.size) return { vazio: L('Marque alguma coisa na tabela antes de verificar.', 'Mark something in the table before checking.') };
      const sobra = [...sel.keys()].filter(k => !certo.has(k)), falta = [...certo].filter(k => !sel.has(k)); sel.forEach((b, k) => b.classList.add(certo.has(k) ? 'certa' : 'errada'));
      if (!sobra.length && !falta.length) return { ok: true, detalhe: 'tabela' };
      return { ok: false, quase: sobra.length + falta.length === 1, porque: sobra.length ? ex.porques?.[sobra[0]] : null, detalhe: `sobra ${sobra.length} falta ${falta.length}`, msg: contaErro(sobra.length, falta.length) };
    }, travar() { travado = true; el.querySelectorAll('.mk').forEach(b => { b.disabled = true; }); } };
}

// ---------- prever a corrente ----------
export function passos(ex) {
  const P = lg(ex.passos), campos = [];
  const el = h('ol', { class: 'passos' }, P.map((p, i) => {
    const onde = h('div', { class: 'ps-tab' }), pede = ex.pede[i], id = `ps${++serie}`;
    const inp = pede ? h('input', { id, type: 'text', inputmode: 'numeric', autocomplete: 'off', class: 'ps-num' }) : null, marca = h('span', { class: 'ps-marca', 'aria-hidden': 'true' });
    if (pede) campos.push({ i, inp, onde, marca, pede, certo: pede === 'colunas' ? lista(p.tab.nomes).length : p.tab.linhas, p }); else onde.append(quadroTabela(p.tab, { compara: i ? P[i - 1].tab : null, rotulo: L(`passo ${i + 1}`, `step ${i + 1}`) }));
    return h('li', { class: 'ps' }, h('div', { class: 'ps-cod' }, h('pre', {}, h('code', {}, i ? '|> ' : '', colorir(p.rot))), pede ? h('p', { class: 'ps-q' }, h('label', { for: id }, pede === 'colunas' ? L('Quantas colunas saem daqui?', 'How many columns come out?') : L('Quantas linhas saem daqui?', 'How many rows come out?')), inp, marca) : null), onde);
  }));
  const abre = c => { if (!c.onde.firstChild) c.onde.append(quadroTabela(c.p.tab, { compara: P[c.i - 1]?.tab, rotulo: L(`passo ${c.i + 1}`, `step ${c.i + 1}`) })); };
  return { el: h('div', {}, h('p', { class: 'instrucao' }, L('Preveja o tamanho em cada passo. A tabela aparece quando o número bate.', 'Predict the size at each step. The table shows up when the number matches.')), el), focar: () => campos[0].inp,
    conferir() {
      const v = campos.map(c => parseInt(c.inp.value.trim(), 10)); if (v.some(x => !Number.isFinite(x))) return { vazio: L('Escreva um número em cada passo.', 'Type a number for each step.') };
      const er = campos.filter((c, k) => { const ok = v[k] === c.certo; c.marca.textContent = ok ? '✓' : '✕'; c.inp.setAttribute('aria-invalid', String(!ok)); if (ok) abre(c); return !ok; });
      if (!er.length) return { ok: true, detalhe: 'passos' };
      return { ok: false, quase: er.length === 1, porque: ex.porques?.[er[0].i], msg: L(`${er.length === 1 ? 'Um passo não bate' : `${er.length} passos não batem`} (com ✕). O primeiro é o ${er[0].i + 1}.`, `${er.length === 1 ? 'One step is off' : `${er.length} steps are off`} (with ✕). The first is step ${er[0].i + 1}.`), detalhe: `passos ${er.length}` };
    }, travar() { campos.forEach(c => { c.inp.disabled = true; abre(c); }); } };
}

// ---------- R ao vivo ----------
const AJUDA = [
  [/object '(.+?)' not found/, m => L(`O R não conhece \`${m[1]}\`. Pode ser erro de digitação, um texto sem aspas ou uma linha que ainda não rodou.`, `R doesn't know \`${m[1]}\`. It may be a typo, text without quotes, or a line that hasn't run yet.`)],
  [/could not find function "(.+?)"/, m => L(`A função \`${m[1]}\` não foi carregada. Confira o nome e o \`library()\` do pacote dela. Se estiver tudo certo, ela não vem no jogo: teste no RStudio.`, `The function \`${m[1]}\` isn't loaded. Check its name and its package's \`library()\`. If both are right, it isn't in the game: try it in RStudio.`)],
  [/unexpected end of input|INCOMPLETE/, () => L('O código terminou no meio. Falta fechar um parêntese, uma aspa, ou há um `|>` ou `+` sobrando no fim.', 'The code ends midway. A bracket or quote is missing, or there\'s a leftover `|>` or `+` at the end.')],
  [/unexpected/, () => L('O R não conseguiu ler esta linha. Procure vírgula, parêntese ou aspas fora do lugar.', 'R couldn\'t read this line. Look for a comma, bracket or quote out of place.')],
  [/doesn't exist|is not found/, () => L('Esta coluna não existe na tabela que chegou aqui. Confira o nome na tabela de entrada.', 'This column isn\'t in the table that got here. Check the name in the input table.')],
  [/named input/, () => L('Para comparar, use `==`. Um `=` só dá nome a um argumento.', 'To compare, use `==`. A single `=` names an argument.')],
  [/non-numeric argument|must be numeric|invalid 'type' \(character\)/, () => L('Uma conta recebeu texto no lugar de número. Veja o tipo da coluna.', 'A calculation got text where a number was needed. Check the column\'s type.')],
  [/must be size|must be of size/, () => L('O resultado tem um tamanho que não cabe na tabela.', 'The result has a size that doesn\'t fit the table.')],
  [/incompatible types|Can't combine/, () => L('Os dois lados têm tipos diferentes, como texto e número. Deixe os dois iguais antes.', 'The two sides have different types, such as text and number. Make them match first.')],
  [/there is no package/, () => L('Este pacote não vem no jogo. Os que vêm são os do tidyverse, broom e testthat.', 'This package isn\'t in the game. The ones included are tidyverse, broom and testthat.')],
  [/unused argument/, () => L('A função não conhece um dos argumentos. Confira o nome dele.', 'The function doesn\'t know one of the arguments. Check its name.')],
  [/quit\(\) is not/, () => L('Aqui o R fica aberto o tempo todo: não há como sair dele, nem precisa.', 'R stays open here: there is no way to quit it, and no need.')],
  [/help pages/, () => L('As páginas de ajuda não vêm no jogo, para o R abrir mais rápido. No RStudio, `?mean` abre a ajuda ao lado.', 'The help pages aren\'t in the game, so R opens faster. In RStudio, `?mean` opens the help on the side.')],
  [/base graphics/, () => L('Os gráficos daqui são os do ggplot2: `library(ggplot2)` e `ggplot()`. O `plot()` funciona no R do seu computador.', 'Charts here are the ggplot2 ones: `library(ggplot2)` and `ggplot()`. `plot()` works in R on your computer.')],
  [/on a new line/, () => L('O `+` precisa ficar no fim da linha, nunca no começo da próxima.', 'The `+` must sit at the end of the line, never at the start of the next.')],
];
const explicaErro = (e, cod = '') => { if (/unexpected|invalid multibyte|\\u20/.test(e.msg) && /[“”‘’]/.test(cod)) return L('Há aspas curvas (“ ”) no código. O R só entende as retas: `"`. O teclado do celular às vezes troca sozinho.', 'There are curly quotes (“ ”) in the code. R only understands straight ones: `"`. Phone keyboards sometimes swap them.'); for (const [re, f] of AJUDA) { const m = e.msg.match(re); if (m) return f(m); } return null; };
function quadroErro(e, cod) { const aj = explicaErro(e, cod); return h('div', { class: 'quadro q-erro' }, h('p', { class: 'q-tit' }, h('span', { 'aria-hidden': 'true' }, '✕ '), e.linha ? L(`O R parou na linha ${e.linha}`, `R stopped at line ${e.linha}`) : L('O R parou', 'R stopped')), aj ? rico(aj) : null, h('pre', { class: 'saida', tabindex: '0', role: 'region', 'aria-label': L('Mensagem do R', 'R message') }, e.msg)); }
// o que o código mostrou, na ordem: tabelas, textos, gráficos, avisos e o erro
export function mostraSaida(r, cod) {
  return r.sai.map(x => (x.t === 'tabela' ? quadroTabela(x) : x.t === 'grafico' ? h('div', { class: 'quadro q-graf' }, grafico(x.spec)) : x.t === 'texto' ? quadroSaida(x.txt) : x.t === 'erro' ? quadroErro(x, cod) : h('div', { class: `quadro q-aviso q-${x.t}` }, h('p', { class: 'q-tit' }, x.t === 'aviso' ? L('Aviso do R', 'R warning') : L('Mensagem do R', 'R message')), h('pre', { class: 'saida' }, /packages are already installed here/.test(x.msg) ? L('Os pacotes já vêm instalados aqui. Basta o `library()`.', 'The packages are already installed here. Just use `library()`.').replace(/`/g, '') : x.msg))));
}
export const mostraPassos = r => (r.passos?.length ? h('details', { class: 'filme' }, h('summary', {}, L(`Ver a tabela passo a passo (${r.passos.length} passos)`, `See the table step by step (${r.passos.length} steps)`)), h('ol', { class: 'passos' }, r.passos.map((p, i) => h('li', { class: 'ps' }, h('div', { class: 'ps-cod' }, h('pre', {}, h('code', {}, i ? '|> ' : '', colorir(p.rot)))), quadroTabela(p.tab, { compara: i ? r.passos[i - 1].tab : null, rotulo: L(`filme, passo ${i + 1}`, `replay, step ${i + 1}`) }))))) : null);
// o corredor comum: editor + Rodar + resultado. O exercício acrescenta a conferência; a oficina, os arquivos para baixar
const rascunhos = new Map(); // o que foi escrito e ainda não valeu continua lá se a pessoa sair e voltar, ou trocar o idioma
export function corredor({ codigo, arquivo, antes, casos = [], comLacuna, aoRodar, guardar }) {
  let ult = null, rodando = false; const painel = h('div', { class: 'cd-painel' }), estado = h('p', { class: 'cd-estado', role: 'status' });
  const ed = criarEditor({ codigo: rascunhos.get(guardar) ?? codigo, comLacuna, rotulo: L(`Editor de R: ${arquivo}`, `R editor: ${arquivo}`), aoMudar: v => { if (guardar) { if (v === codigo) rascunhos.delete(guardar); else rascunhos.set(guardar, v); } if (ult) { painel.classList.add('velha'); ult = null; } }, aoRodar: () => { if (!rodando) executa(); } });
  const bRodar = h('button', { type: 'button', class: 'btn azul cd-rodar', onclick: () => (rodando ? parar() : executa()) }, L('Rodar', 'Run')), espera = (a, b) => { limpar(estado).append(a, b || ''); };
  async function executa() {
    if (rodando) return null;
    const falta = !ed.valor.replace(/#.*/g, '').trim() ? L('Ainda não há código para rodar. Escreva uma linha no editor.', 'There is no code to run yet. Write a line in the editor.') : /(^|[^\w.])___/.test(ed.valor.replace(/#.*/g, '')) ? L('Ainda há uma lacuna. Troque cada `___` pelo que falta.', 'There is still a blank. Replace each `___` with what is missing.') : '';
    if (falta) { ult = { falta: falta.replace(/`/g, '') }; limpar(painel); espera(rico(falta, 'span')); anunciar(ult.falta); return ult; }
    rodando = true; bRodar.textContent = L('Parar', 'Stop');
    const lento = setTimeout(() => espera(L('Abrindo o R (uns 10 MB, só na primeira vez)…', 'Opening R (about 10 MB, first time only)…')), 700), texto = ed.valor;
    const r = await rodar({ codigo: texto, antes, casos }, () => { clearTimeout(lento); espera(L('Rodando…', 'Running…')); }); clearTimeout(lento); rodando = false; bRodar.textContent = L('Rodar', 'Run'); painel.classList.remove('velha');
    if (r.semR) { ult = { semR: true }; limpar(painel); limpar(estado).append(h('b', {}, L('O R não abriu. ', 'R didn\'t open. ')), L('Ele vem da internet, e a conexão pode ter caído. O seu código continua aqui.', 'It comes from the internet, and the connection may have dropped. Your code is still here.'), ' ', h('button', { type: 'button', class: 'btn vazado mini', onclick: executa }, t('tentarDeNovo'))); anunciar(estado.textContent); return ult; }
    if (r.parou) { ult = { parou: r.parou }; limpar(painel); espera(r.parou === 'Parado' ? L('Parado.', 'Stopped.') : L('Passou de 12 segundos sem terminar. Procure um laço que não acaba.', 'It ran for over 12 seconds without finishing. Look for a loop that never ends.')); anunciar(estado.textContent); return ult; }
    espera(''); ult = r; const vazio = !r.sai.length ? h('p', { class: 'small' }, L('Rodou sem mostrar nada. Escreva o nome de um objeto sozinho numa linha para ver o que há nele.', 'It ran without showing anything. Write an object\'s name alone on a line to see what\'s in it.')) : null;
    limpar(painel).append(aoRodar?.(r), vazio, mostraSaida(r, texto), mostraPassos(r)); if (ed.valor !== texto) { ult = null; painel.classList.add('velha'); } return r;
  }
  preparar(); return { esquecer: () => rascunhos.delete(guardar), ed, painel, estado, bRodar, executa, ult: () => ult, limpar: () => { limpar(painel); espera(''); } };
}
export function codigo(ex) {
  const falha = (c, i) => (c.ok ? '' : /object '(\w+)' not found/.test(c.erro?.msg || c.falta || '') ? L(`Ainda não existe um objeto chamado ${RegExp.$1}.`, `There is no object called ${RegExp.$1} yet.`) : c.erro ? L(`Com ${i ? 'outros dados' : 'estes dados'}, o R parou: ${c.erro.msg.split('\n')[0]}`, `With ${i ? 'other data' : 'this data'}, R stopped: ${c.erro.msg.split('\n')[0]}`) : c.falta || '');
  const K = corredor({ codigo: tx(ex.inicial), arquivo: tx(ex.arquivo), guardar: `${ex.arquivo?.pt ?? ex.arquivo}|${ex.enunciado?.pt ?? ''}`, antes: tx(ex.antes), comLacuna: tx(ex.inicial).includes('___'), casos: ex.casos.map(c => ({ antes: c.antes ? tx(c.antes) : null, teste: tx(c.teste) })),
    aoRodar: r => { if (r.erro && r.sai.at(-1)?.t === 'erro') return null; anunciar(L(`${r.casos.filter(c => c.ok).length} de ${r.casos.length} certos`, `${r.casos.filter(c => c.ok).length} of ${r.casos.length} right`)); return varal(r.casos.map((c, i) => [ex.casos[i].nome, c.ok, falha(c, ex.casos[i].antes)])); } });
  return {
    el: h('div', { class: 'cd' }, (ex.dados || []).map(d => quadroTabela(d.tab, { nome: d.nome })), ex.fixo ? quadroCodigo(ex.fixo) : null, h('div', { class: 'quadro q-editor' }, h('p', { class: 'q-tit' }, h('code', {}, tx(ex.arquivo)), h('small', {}, L('você escreve aqui', 'you write here'))), K.ed.el, h('div', { class: 'cd-pe' }, K.bRodar, K.estado)), K.painel),
    focar: () => K.ed.area, valores: () => K.ed.valor,
    recomecar: h('button', { type: 'button', class: 'btn vazado', onclick: () => { if (!K.ed.area.readOnly) { K.ed.valor = tx(ex.inicial); K.limpar(); } } }, L('Recomeçar', 'Start over')),
    async conferir() {
      let r = K.ult()?.casos ? K.ult() : await K.executa(); while (r?.casos && !K.ult()) r = await K.executa(); // mexeram no código durante a execução: vale o que está escrito agora
      if (!r) return { vazio: L('Espere o R terminar.', 'Wait for R to finish.') };
      if (r.falta) return { vazio: r.falta };
      if (r.semR) return { vazio: L('O R não abriu, então não dá para conferir agora. Tente de novo ou siga sem rodar.', 'R didn\'t open, so it can\'t be checked now. Try again or go on without running it.'), semMotor: true };
      if (r.parou) return { ok: false, msg: L('O código não terminou de rodar.', 'The code didn\'t finish running.'), detalhe: 'tempo' };
      if (r.ok) return { ok: true, detalhe: 'r' };
      const i = r.casos.findIndex(c => !c.ok), er = r.casos.filter(c => !c.ok).length;
      return { ok: false, quase: er === 1 && r.casos.length > 2, porque: r.casos[i].erro ? null : ex.casos[i].porque, msg: r.erro ? L('O código parou com erro. A explicação está logo acima.', 'The code stopped with an error. The explanation is just above.') : L(`${er} de ${r.casos.length} conferências com ✕. Veja a lista logo acima.`, `${er} of ${r.casos.length} checks with ✕. See the list just above.`), detalhe: `casos ${er}` };
    },
    travar() { K.esquecer(); K.ed.travar(); K.bRodar.disabled = true; },
  };
}

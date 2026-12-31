// Peacock.r: progresso e ajustes no localStorage, com versão. Junta o progresso local com o da conta.
const CHAVE = 'peacock-r:v1';
const VERSAO = 1;

const novo = () => ({
  v: VERSAO,
  ajustes: { textoMaior: false, contraste: false, animacoes: null, sons: true, metricas: true },
  missoes: {}, licoes: {}, dias: [], meta: { porSemana: 0 }, revisao: {}, revisoes: [], antesVisto: false, diagnostico: false, xp: 0, rascunho: null, zero: 0,
});

let E = novo(), disponivel = true, aoSalvar = () => {};
export function quandoSalvar(fn) { aoSalvar = fn; }

// O que vem do aparelho ou da nuvem pode estar estragado por dentro: cada campo volta ao tipo certo em vez de travar o jogo.
const objeto = x => (x && typeof x === 'object' && !Array.isArray(x) ? x : {});
const lista = x => (Array.isArray(x) ? x : []);
function arrumar(j) {
  const n = novo(), missoes = {};
  for (const [id, m] of Object.entries(objeto(j.missoes))) if (m && typeof m === 'object') missoes[id] = { ...m, etapas: objeto(m.etapas), previsoes: objeto(m.previsoes), erros: lista(m.erros) };
  const revisao = Object.fromEntries(Object.entries(objeto(j.revisao)).filter(([, r]) => r && typeof r === 'object'));
  return { ...n, ...j, ajustes: { ...n.ajustes, ...objeto(j.ajustes) }, missoes, licoes: objeto(j.licoes), dias: lista(j.dias).filter(Number.isFinite), meta: { ...n.meta, ...objeto(j.meta) }, revisao, revisoes: lista(j.revisoes), xp: Number(j.xp) || 0 };
}
// Duas abas abertas gravam no mesmo lugar. Antes de gravar, o que a outra aba escreveu é lido e juntado.
let gravado = null, aoVirDeFora = () => {};
export function quandoVierDeFora(fn) { aoVirDeFora = fn; }
function doAparelho() {
  const bruto = localStorage.getItem(CHAVE);
  if (!bruto || bruto === gravado) return null;
  gravado = bruto;
  try { const j = JSON.parse(bruto); return j && j.v === VERSAO ? arrumar(j) : null; } catch { return null; }
}
function juntarAparelho(ajustes) {
  const d = doAparelho(); if (!d) return false;
  if ((d.limpo || 0) > (E.limpo || 0)) { const aj = E.ajustes; E = d; if (!ajustes) E.ajustes = aj; return true; } // a outra aba apagou tudo
  if ((d.limpo || 0) < (E.limpo || 0)) return false; // quem apagou fui eu
  juntar(d); E.zero = Math.max(E.zero || 0, d.zero || 0); E.dono = E.dono || d.dono; if (ajustes) E.ajustes = d.ajustes;
  return true;
}

export function carregar() {
  try {
    const d = doAparelho(); if (d) E = d;
    localStorage.setItem(`${CHAVE}:teste`, '1'); localStorage.removeItem(`${CHAVE}:teste`);
  } catch { disponivel = false; }
  addEventListener('storage', ev => { if (ev.key !== CHAVE || !ev.newValue) return; try { if (juntarAparelho(true)) aoVirDeFora(); } catch { /* sem armazenamento */ } });
  return E;
}

function gravar() {
  try { juntarAparelho(); const x = JSON.stringify(E); localStorage.setItem(CHAVE, x); gravado = x; if (!disponivel) { disponivel = true; aoArmazenar(); } }
  catch { if (disponivel) { disponivel = false; aoArmazenar(); } }
}
let aoArmazenar = () => {};
export function quandoArmazenar(fn) { aoArmazenar = fn; }
export function salvar() { gravar(); aoSalvar(); }
export const armazenamentoOk = () => disponivel;
export const estado = () => E;

// Dia local (número de dias desde 1970 no fuso da pessoa)
export const hoje = () => Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 86400000);

// Só o que vai para a nuvem (ajustes ficam no aparelho). zero: quando a pessoa apagou o progresso da conta.
export function progresso() {
  const { missoes, licoes, dias, meta, revisao, revisoes, antesVisto, diagnostico, xp, rascunho, zero } = E;
  return { v: VERSAO, missoes, licoes, dias, meta, revisao, revisoes, antesVisto, diagnostico, xp, rascunho: rascunho || null, zero: zero || 0 };
}

// Junta o progresso da conta com o deste aparelho sem perder nada dos dois lados. Só um "apagar" pedido na própria conta,
// mais novo que o outro lado, vale por cima. Grava no aparelho sem pedir outro envio.
export function juntarProgresso(nuvem, dono) {
  if (dono && E.dono && E.dono !== dono) trocarDeDono();
  if (nuvem && nuvem.v === VERSAO) {
    const n = arrumar(nuvem), mesma = !!dono && E.dono === dono, zn = n.zero || 0, zl = E.zero || 0;
    if (mesma && zn > zl) { const { ajustes, limpo } = E, depois = feitasDepois(zn); E = { ...n, ajustes, limpo }; juntar({ ...novo(), missoes: depois }); }
    else if (mesma && zl > zn) juntar({ ...novo(), missoes: feitasDepois(zl, n) }); // apagado aqui: da conta, só vale o que veio depois
    else juntar(n);
    E.zero = mesma ? Math.max(zn, zl) : zn;
  }
  if (dono) { E.dono = dono; retomarGuardado(dono); }
  gravar();
}
// Aparelho dividido: quem saiu sem conseguir subir deixou o progresso aqui. Se entra outra pessoa, ele não se mistura com o dela:
// fica guardado à parte e volta quando o dono entrar de novo.
const lugarDe = dono => `${CHAVE}:guardado:${dono}`;
function trocarDeDono() {
  if (Object.keys(E.missoes).length) { try { localStorage.setItem(lugarDe(E.dono), JSON.stringify(progresso())); } catch { /* sem espaço */ } }
  E = { ...novo(), ajustes: { ...E.ajustes, nome: '' }, limpo: Math.max(Date.now(), (E.limpo || 0) + 1) };
}
function retomarGuardado(dono) {
  try {
    const g = JSON.parse(localStorage.getItem(lugarDe(dono)) || 'null'); if (!g) return;
    const n = arrumar(g), z = E.zero || 0;
    juntar(z > (n.zero || 0) ? { ...novo(), missoes: feitasDepois(z, n) } : n); localStorage.removeItem(lugarDe(dono));
  } catch { /* estragado ou sem armazenamento */ }
}
// Outro aparelho apagou o progresso da conta. O que foi feito aqui antes disso some junto; o que foi feito depois fica.
function feitasDepois(t, de = E) {
  const r = {};
  for (const [id, m] of Object.entries(de.missoes)) {
    const etapas = Object.fromEntries(Object.entries(m.etapas).filter(([, e]) => (e?.em || 0) > t)), concluida = !!m.concluida && (m.concluidaEm || 0) > t;
    if (concluida || Object.keys(etapas).length) r[id] = { ...m, etapas: concluida ? m.etapas : etapas, concluida, ...(concluida ? {} : { concluidaEm: undefined, nota: undefined }) };
  }
  return r;
}
const uniao = (a, b) => [...new Set([...lista(a), ...lista(b)])];
function juntar(n) {
  for (const [id, m] of Object.entries(n.missoes)) {
    const l = E.missoes[id];
    if (!l) { E.missoes[id] = m; continue; }
    const tm = m.passoEm || 0, tl = l.passoEm || 0;
    l.passo = tm === tl ? Math.max(l.passo || 0, m.passo || 0) : (tm > tl ? m.passo : l.passo) || 0; l.passoEm = Math.max(tm, tl);
    l.etapas = { ...m.etapas, ...l.etapas };
    l.transf = l.transf || m.transf || null;
    l.concluida = l.concluida || m.concluida || false;
    l.concluidaEm = Math.min(l.concluidaEm || Infinity, m.concluidaEm || Infinity);
    if (!isFinite(l.concluidaEm)) delete l.concluidaEm;
    if (m.nota || l.nota) l.nota = Math.max(m.nota || 0, l.nota || 0);
    l.previsoes = { ...m.previsoes, ...l.previsoes };
    l.erros = uniao(m.erros, l.erros).slice(-10);
    l.pulada = l.pulada || m.pulada || false;
  }
  E.licoes = { ...n.licoes, ...E.licoes };
  E.dias = uniao(n.dias, E.dias).sort((a, b) => a - b).slice(-400);
  if ((n.meta.em || 0) > (E.meta?.em || 0) || (!E.meta?.em && !E.meta?.porSemana)) E.meta = n.meta;
  if (n.rascunho && (n.rascunho.em || 0) > (E.rascunho?.em || 0)) E.rascunho = n.rascunho;
  for (const [id, r] of Object.entries(n.revisao)) { const l = E.revisao[id]; if (!l || r.t > l.t) E.revisao[id] = r; }
  E.revisoes = uniao(n.revisoes, E.revisoes).sort((a, b) => a - b).slice(-400);
  E.antesVisto = E.antesVisto || n.antesVisto;
  E.diagnostico = E.diagnostico || n.diagnostico || false;
  E.xp = Math.max(E.xp || 0, n.xp || 0);
}

// Esvazia o aparelho. Com dono (quem está na conta), marca também a conta, e o vazio vale por cima do que está lá.
export function limparProgresso(dono) {
  const aj = E.ajustes, agora = Math.max(Date.now(), (E.limpo || 0) + 1);
  E = { ...novo(), ajustes: aj, limpo: agora };
  if (dono) { E.zero = agora; E.dono = dono; }
  salvar();
}
// O projeto final é longo: cada passo registrado fica guardado (null descarta)
export function guardarRascunho(escolhas) { E.rascunho = { em: Date.now(), escolhas }; salvar(); }

export function missao(id) {
  return E.missoes[id] || (E.missoes[id] = { etapas: {}, transf: null, concluida: false, passo: 0, previsoes: {}, erros: [] });
}

export function registrarAtividade() {
  const d = hoje();
  if (E.dias[E.dias.length - 1] !== d) E.dias.push(d);
}

// Registra uma etapa resolvida. A primeira resolução vale; jogar de novo só melhora (tira a marca de exemplo).
export function registrarEtapa(id, indice, { pista = 0, demo = false, transf = false } = {}) {
  const m = missao(id);
  const novoReg = { pista, demo, em: Date.now() };
  if (transf) m.transf = !m.transf || (m.transf.demo && !demo) ? novoReg : m.transf;
  else { const a = m.etapas[indice]; m.etapas[indice] = !a || (a.demo && !demo) ? novoReg : a; }
  registrarAtividade();
  salvar();
}

// Previsão com grau de certeza (1 chute, 2 acho, 3 tenho certeza); a primeira vale, para a calibração ser honesta.
export function registrarPrevisao(id, indice, p) { const m = missao(id); if (!m.previsoes[indice]) { m.previsoes[indice] = p; salvar(); } }
export function registrarErro(id, texto) {
  const m = missao(id);
  m.erros = [...(m.erros || []), String(texto).slice(0, 200)].slice(-10);
  salvar();
}
export function salvarPasso(id, passo) { const m = missao(id); m.passo = passo; m.passoEm = Date.now(); E.ultima = id; salvar(); }
export function concluirMissao(id) {
  const m = missao(id);
  if (!m.concluida) { m.concluida = true; m.concluidaEm = Date.now(); }
  m.passo = 0; m.passoEm = Date.now();
  salvar();
}
export function marcarLicao(id) { E.licoes[id] = true; salvar(); }
export function marcarAntes() { E.antesVisto = true; salvar(); }
// Diagnóstico "Já sei um pouco": a missão que a pessoa já domina fica liberada (não conta como concluída para o certificado)
export function marcarPulada(id) { const m = missao(id); m.pulada = true; E.diagnostico = true; salvar(); }
export function ajustar(chave, valor) { E.ajustes[chave] = valor; salvar(); }

// ---------- revisão espaçada e meta semanal ----------
// Caixas de Leitner: acertar de primeira empurra a pergunta para a próxima caixa; errar volta para a primeira.
export function responderRevisao(item, acertou) {
  const r = E.revisao[item];
  const b = acertou ? Math.min((r?.b ?? 0) + 1, 5) : 0;
  E.revisao[item] = { b, t: hoje() };
  salvar();
}
export function concluirRevisao() {
  const d = hoje();
  if (!E.revisoes) E.revisoes = [];
  if (!E.revisoes.includes(d)) E.revisoes.push(d);
  registrarAtividade();
  salvar();
}
export function definirMeta(n) { E.meta = { ...(E.meta || {}), porSemana: n, em: Date.now() }; salvar(); }
// Dias com atividade na semana atual (de segunda a domingo). O dia 0 (1/1/1970) foi uma quinta-feira.
export function inicioDaSemana(d = hoje()) { return d - ((d + 3) % 7); }
export function diasNaSemana(d = hoje()) {
  const ini = inicioDaSemana(d);
  return E.dias.filter(x => x >= ini && x <= d).length;
}

// ---------- XP, nível e sequência ----------
export function ganharXp(n) { E.xp = (E.xp || 0) + n; salvar(); }
// Nível: cada um pede um pouco mais de XP que o anterior ; o último chega perto do fim da campanha (testes/niveis.mjs)
export const LIMIARES = [0, 60, 160, 320, 560, 900, 1360, 1650, 1950, 2250];
export function nivel(xp = E.xp || 0) {
  let n = 1;
  LIMIARES.forEach((l, i) => { if (xp >= l) n = i + 1; });
  const prox = LIMIARES[n] ?? null;
  return { n, atual: LIMIARES[n - 1], prox };
}
// Dias seguidos com atividade, contando até hoje (ou até ontem, se hoje ainda não jogou)
export function sequencia() {
  const d = new Set(E.dias), h = hoje();
  let x = d.has(h) ? h : h - 1, n = 0;
  while (d.has(x)) { n++; x--; }
  return n;
}

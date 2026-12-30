// Joga o Peacock.r inteiro pela interface, no Chromium: as 36 missões em ordem (cada tipo de exercício, com o
// R rodando de verdade), erra de propósito para ver o retorno, usa as dicas,
// confere o mapa, o caderno, a oficina livre, os selos, a revisão, o "Já sei um pouco", o projeto final e o certificado; também PT/EN e celular. Uso: node testes/jogo.mjs http://localhost:8765/ [1, 2 ou 3: mundos 1 a 6, mundos 7 a 12, o resto; as três podem rodar ao mesmo tempo]
import fs from 'fs';
import { createRequire } from 'module';
import { C, CHAVE, jogarMissao, fazerProjeto, responder, botao, semR } from './ajudante.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765/').replace(/\/?$/, '/');
const PARTE = +process.argv[3] || 0;
let falhas = 0, oks = 0;
const ok = (c, m) => { if (c) oks++; else { falhas++; console.log('  FALHOU:', m); } };

const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, locale: 'pt-BR' });
const p = await ctx.newPage(); p.setDefaultTimeout(8000);
const erros = [];
p.on('pageerror', e => erros.push(e.message));
p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|ERR_/.test(m.text())) erros.push(m.text()); });

const fim = async () => { ok(!erros.length, 'sem erros de JavaScript: ' + erros.join(' | ')); await b.close(); console.log(`jogo${PARTE ? ` (parte ${PARTE})` : ''}: ${oks} verificações certas, ${falhas} falhas`); process.exit(falhas ? 1 : 0); };
const semear = ids => p.evaluate(([k, ids]) => localStorage.setItem(k, JSON.stringify({ v: 1, xp: 1200, missoes: Object.fromEntries(ids.map(id => [id, { etapas: { 0: { pista: 0, demo: false } }, transf: null, concluida: true, concluidaEm: Date.now(), passo: 0, previsoes: {}, erros: [] }])) })), [CHAVE, ids]);

// início
await p.goto(BASE);
await p.locator('.entrada h1').waitFor();
ok(await p.locator('.trecho-mapa').count() === 12, 'o mapa tem os 12 trechos');
ok(await p.locator('.trecho-mapa.fechado').count() === 11, 'só o primeiro trecho aberto no começo');
ok(await p.locator('.volta-casa:not(.aberta)').count() === 1, 'projeto final fechado no começo');
await p.goto(`${BASE}#/projeto`); await p.locator('main .papel h1').waitFor();
ok(/36/.test(await p.locator('main .papel').textContent()), 'o projeto fechado diz quanto falta');
await p.goto(`${BASE}#/`); await p.locator('.entrada h1').waitFor();
ok(await p.locator('.voltar-cf[href="/code-fauna/"]').count() === 1, 'botão de voltar à Code Fauna no topo');
ok(await p.locator('a[href="/code-fauna/privacidade/"]').count() === 1, 'link de privacidade no rodapé');

if (PARTE < 2) {
// primeira missão: errar, pedir dica, depois acertar
const m1 = C.missoes.m01a;
await p.goto(`${BASE}#/missao/m01a`);
await botao(p, 'Começar a missão').click();
await botao(p, 'Verificar').click();
ok(await p.locator('.retorno.aviso').count() === 1, 'verificar sem escolher avisa');
await responder(p, m1.etapas[0], false);
await botao(p, 'Verificar').click();
ok(await p.locator('.retorno.nao').count() === 1, 'resposta errada mostra o retorno de erro');
ok((await p.locator('.balao').textContent()).length > 10, 'o Peacock dá a primeira dica sozinha depois do erro');
await p.locator('.piso-botoes .btn').first().click();
await p.locator('.piso-botoes .btn').first().click();
ok(await p.locator('.foco-corpo .raciocinio .rac-tit').count() === 1 && (await p.locator('.raciocinio').textContent()).length > 40, 'a última dica mostra o raciocínio inteiro na folha');
// sair no meio da missão pede confirmação; "continuar" fica na missão
await p.locator('.foco-fechar').click();
ok(await p.locator('dialog.sair-dialogo[open]').count() === 1, 'o ✕ no meio da missão pede confirmação');
await p.locator('dialog.sair-dialogo button', { hasText: 'Continuar na missão' }).click();
ok(await p.locator('dialog.sair-dialogo[open]').count() === 0 && /#\/missao\/m01a/.test(p.url()), 'continuar fecha o diálogo e fica na missão');

}

// todas as missões, em ordem
const tipos = new Set(), jogar = C.ordem.filter((_, i) => !PARTE || (PARTE === 1 ? i < 18 : PARTE === 2 && i >= 18));
if (PARTE > 1) { await semear(PARTE === 2 ? C.ordem.slice(0, 18) : C.ordem); await p.reload(); }
for (const id of jogar) {
  await jogarMissao(p, BASE, id, { aoExercicio: ex => tipos.add(ex.tipo) });
  const t1 = await p.locator('.fim h1').textContent();
  ok(t1.length > 4, `${id} concluída (${t1})`);
  ok(await botao(p, id === C.ordem.at(-1) ? 'Projeto final' : 'Próxima missão').count() === 1, `${id}: botão para seguir`);
}
if (!PARTE) ok(['escolha', 'multipla', 'classificar', 'ordenar', 'cacar', 'marcar', 'passos', 'bancada', 'codigo', 'numero'].every(t => tipos.has(t)), `todos os tipos jogados (${[...tipos].join(', ')})`);
if (PARTE === 1 || PARTE === 2) await fim();
const st = await p.evaluate(k => JSON.parse(localStorage.getItem(k)), CHAVE);
ok(C.ordem.length === 36 && C.ordem.every(id => st.missoes[id]?.concluida), 'progresso salvo com as 36 missões');
ok(st.xp > 1000, `XP acumulado (${st.xp})`);

// mapa pronto, mundo, caderno
await p.goto(BASE); await p.locator('.entrada h1').waitFor();
ok(await p.locator('.trecho-mapa.pronto').count() === 12, 'as 12 folhas prontas');
ok(await p.locator('.volta-casa.aberta').count() === 1, 'projeto final aberto');
await p.goto(`${BASE}#/mundo/5`); await p.locator('.sumario li').first().waitFor();
ok(await p.locator('.sumario li.concluida').count() === 3, 'mundo 5 com as 3 missões concluídas');
await p.goto(`${BASE}#/diario`); await p.locator('.regra-mundo').first().waitFor();
ok(await p.locator('.regra-mundo').count() === 12, 'caderno com as regras dos 12 mundos');

// projeto final e certificado
await fazerProjeto(p, BASE);
ok((await p.locator('.foco-corpo h1').textContent()).includes('está pronta'), 'projeto final aprovado com as melhores decisões');
await p.goto(`${BASE}#/conquistas`);
ok(await p.locator('.selos li.ganho').count() >= 6, 'selos ganhos');
await p.goto(`${BASE}#/certificado`);
await p.locator('.certificado').waitFor();
ok((await p.locator('.cert-texto').textContent()).includes('36 missões'), 'certificado com as 36 missões');

// oficina livre: pingar, pentear, desfazer, levar o desenho em R e rodar o R sem nota
await p.goto(`${BASE}#/oficina`); await p.locator('#of-tela').waitFor();
const of = nome => p.locator('.oficina button', { hasText: nome }), gotas = async () => parseInt(await p.locator('.of-tanque [role=status]').textContent(), 10);
await of(/^Limpar a água$/).click(); await of(/^Na horizontal$/).click(); ok(/Pingue/.test(await p.locator('.of-tanque [role=status]').textContent()), 'pentear a água vazia avisa');
await of(/^No meio$/).click(); await p.locator('#of-tela').click({ position: { x: 60, y: 60 } }); ok(await gotas() === 2, 'pingar por botão e por toque');
await of(/^Caracol$/).click(); await of(/^Na vertical$/).click();
{ const [d] = await Promise.all([p.waitForEvent('download'), of(/^Baixar a folha em R$/).click()]); ok(/\.R$/.test(d.suggestedFilename()) && /polygon/.test(fs.readFileSync(await d.path(), 'utf8')), 'baixa a folha em R'); }
{ const [d] = await Promise.all([p.waitForEvent('download'), of(/\(PNG\)$/).click()]); ok(fs.statSync(await d.path()).size > 5000, 'baixa a folha em PNG'); }
await p.locator('.of-mesa .cd-rodar').click(); await p.locator('.cd-painel table').first().waitFor({ timeout: 60000 }); ok(/Gentoo/.test(await p.locator('.cd-painel').textContent()), 'a mesa de R resume os pinguins');
await p.locator('#of-rec').selectOption('1'); await p.locator('.of-mesa .cd-rodar').click(); ok(await p.locator('.cd-painel svg').first().waitFor({ timeout: 60000 }).then(() => true, () => false), 'a mesa de R desenha um gráfico');
await p.goto(`${BASE}#/fontes`); await p.locator('.papel h1').waitFor(); ok(await p.locator('.papel a[href^="https://"]').count() >= 5, 'página de fontes e limites');

// mexer no código enquanto o R ainda roda: vale o que está escrito, não o resultado velho
{ const c5 = await b.newContext({ locale: 'pt-BR' }); const g = await c5.newPage(); g.setDefaultTimeout(60000);
  const k = C.missoes.m01b.etapas.findIndex(x => x.tipo === 'codigo') + 1;
  await g.addInitScript(([c, passo]) => localStorage.setItem(c, JSON.stringify({ v: 1, missoes: { m01a: { etapas: {}, previsoes: {}, erros: [], concluida: true }, m01b: { etapas: {}, previsoes: {}, erros: [], passo } } })), [CHAVE, k]);
  await g.goto(`${BASE}#/missao/m01b`); await g.locator('.cd-rodar').waitFor(); await g.locator('.foco-corpo .ed-area').fill('folhas <- c(1, 2)\ntotal <- 1'); await botao(g, 'Verificar').click();
  await responder(g, C.missoes.m01b.etapas[k - 1]);
  ok(await g.locator('.retorno.ok').waitFor().then(() => true, () => false), 'código mudado durante a execução: confere o texto de agora'); await c5.close(); }

// sem internet para o R: avisa, guarda o código e deixa tentar de novo
{ const c4 = await b.newContext({ locale: 'pt-BR' }); await semR(c4); const g = await c4.newPage(); g.setDefaultTimeout(30000);
  const k = C.missoes.m01b.etapas.findIndex(x => x.tipo === 'codigo') + 1;
  await g.addInitScript(([c, passo]) => localStorage.setItem(c, JSON.stringify({ v: 1, missoes: { m01a: { etapas: {}, previsoes: {}, erros: [], concluida: true }, m01b: { etapas: {}, previsoes: {}, erros: [], passo } } })), [CHAVE, k]);
  await g.goto(`${BASE}#/missao/m01b`); await responder(g, C.missoes.m01b.etapas[k - 1]); await g.locator('.cd-rodar').click();
  ok(await g.locator('.cd-estado button').waitFor().then(() => true, () => false), 'sem o R, avisa e oferece tentar de novo'); await c4.close(); }

// falha ao baixar o conteúdo: avisa e deixa tentar de novo
{ const c3 = await b.newContext({ locale: 'pt-BR' }), f = await c3.newPage(); p.setDefaultTimeout(6000); let cai = true;
  await f.route('**/conteudo/jogo.json*', r => cai ? r.abort() : r.continue());
  await f.goto(BASE); await f.locator('.erro-carga').waitFor(); cai = false; await f.locator('.erro-carga button').click();
  ok(await f.locator('.mapa').waitFor({ timeout: 5000 }).then(() => true, () => false), 'tentar de novo carrega o jogo'); await c3.close(); }

// revisão (fichas vencidas: volta a data de conclusão em 2 dias)
await p.evaluate(k => { const e = JSON.parse(localStorage.getItem(k)); for (const m of Object.values(e.missoes)) if (m.concluidaEm) m.concluidaEm -= 2 * 86400000; localStorage.setItem(k, JSON.stringify(e)); }, CHAVE);
await p.goto(`${BASE}#/revisao`); await p.reload();
await p.locator('.foco-corpo h1').waitFor();
ok(await p.locator('.foco-corpo .fichas label').count() >= 3, 'revisão mostra uma ficha');

// "Já sei um pouco" num navegador limpo libera o ato 2
const ctx2 = await b.newContext({ viewport: { width: 390, height: 844 }, locale: 'pt-BR', isMobile: true, hasTouch: true });
const q = await ctx2.newPage(); p.setDefaultTimeout(6000);
q.on('pageerror', e => erros.push(e.message));
await q.goto(`${BASE}#/diagnostico/2`);
const ato2 = C.mundos.filter(m => m.ato === 2);
for (const id of [0, 1, 2, 3].map(k => ato2[k % ato2.length].missoes[(k + Math.floor(k / ato2.length)) % 2])) {
  const ex = C.missoes[id].revisao[0];
  await q.locator('.foco-corpo .fichas label').nth(ex.opcoes.findIndex(o => o.certa)).click();
  await q.locator('.piso-botoes .btn').click();
}
await q.goto(BASE);
await q.locator('.entrada h1').waitFor();
ok(await q.locator('.mapa a[href="#/mundo/4"]').count() === 1, 'diagnóstico liberou o ato 2');
ok(await q.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'celular sem rolagem lateral');

// inglês
await q.goto(`${BASE}?lang=en`);
await q.locator('.entrada h1').waitFor();
ok(/Start|Continue/.test(await q.locator('.entrada .btn').textContent()), 'inglês pelo ?lang=en');
ok(await q.evaluate(() => document.documentElement.lang) === 'en', 'lang="en" no html');

await fim();

// O progresso não pode sumir por causa de outra aba, de outro aparelho ou do botão Sair.
// Supabase simulado (nenhuma requisição real sai daqui). O mais antigo grava sempre por último, que é o caso perigoso:
// 1) duas abas do mesmo navegador; 2) dois aparelhos na mesma conta; 3) sair sem internet ou com a conta fora do ar;
// 4) sair com tudo salvo; 5) apagar o progresso com outro aparelho aberto; 6) progresso estragado no armazenamento.
// Uso: node testes/aparelhos.mjs http://localhost:8765/   (servidor na raiz do repositório)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765/').replace(/\/?$/, '/'), SB = 'https://mssudkzjvzbbdnlwnxso.supabase.co', CHAVE = 'peacock-r:v1', ESTADO = new URL('js/jogo/estado.js', BASE).href;
let falhas = 0, oks = 0;
const ok = (cond, msg) => { if (cond) oks++; else { falhas++; console.log('  FALHOU:', msg); } };
const espera = async (cond, ms = 6000) => { for (let i = 0; i < ms; i += 100) { if (await cond()) return true; await new Promise(r => setTimeout(r, 100)); } return false; };
const agora = Math.floor(Date.now() / 1000), b64 = o => Buffer.from(JSON.stringify(o)).toString('base64url');
const user = { id: '00000000-0000-4000-8000-000000000001', aud: 'authenticated', role: 'authenticated', email: 'teste@example.com', user_metadata: { full_name: 'Pessoa Teste' }, app_metadata: { provider: 'github' } };
const sessao = JSON.stringify({ access_token: `${b64({ alg: 'HS256', typ: 'JWT' })}.${b64({ sub: user.id, role: 'authenticated', exp: agora + 3600 })}.teste`, refresh_token: 'teste', token_type: 'bearer', expires_in: 3600, expires_at: agora + 3600, user });
const b = await chromium.launch();

async function aparelho(nuvem) { // um navegador próprio; com nuvem, já conectado
  const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, locale: 'pt-BR', serviceWorkers: 'block' });
  await ctx.route(SB + '/**', r => {
    const q = r.request(), headers = { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*' };
    if (q.method() === 'OPTIONS') return r.fulfill({ status: 204, headers });
    if (nuvem?.semInternet) return r.abort();
    if (!q.url().includes('/rest/v1/progresso_')) return r.fulfill({ headers, json: {} });
    if (nuvem.fora) return r.fulfill({ status: 500, headers, json: { message: 'falha simulada' } });
    if (q.method() === 'GET') return r.fulfill({ headers, json: nuvem.dados ? [{ dados: nuvem.dados }] : [] });
    nuvem.dados = [].concat(q.postDataJSON())[0].dados; return r.fulfill({ status: 201, headers });
  });
  if (nuvem) await ctx.addInitScript(s => { if (sessionStorage.pronto) return; sessionStorage.pronto = 1; localStorage.setItem('sb-mssudkzjvzbbdnlwnxso-auth-token', s); }, sessao);
  return ctx;
}
const abrir = async (ctx, dentro) => { const p = await ctx.newPage(); p.setDefaultTimeout(8000); p.on('pageerror', e => ok(false, `erro na página: ${e.message}`)); await p.goto(BASE); await p.locator(dentro ? '.conta-btn.dentro' : '.conta-btn').first().waitFor(); await p.waitForTimeout(400); return p; };
const concluir = (p, id) => p.evaluate(async ([u, i]) => { (await import(u)).concluirMissao(i); }, [ESTADO, id]);
const feitas = d => Object.keys(d?.missoes || {}).filter(k => d.missoes[k].concluida).sort().join(' ');
const local = async p => feitas(await p.evaluate(k => JSON.parse(localStorage.getItem(k)), CHAVE));
const sair = async p => { await p.locator('.conta-btn').first().click(); await p.locator('dialog.conta button', { hasText: /^Sair$/ }).click(); await p.waitForTimeout(1200); };

const testes = {
  async abas() {
    const ctx = await aparelho(), velha = await abrir(ctx), nova = await abrir(ctx);
    await concluir(nova, 'm01a'); await concluir(nova, 'm01b'); await concluir(velha, 'm01c');
    ok(await local(nova) === 'm01a m01b m01c', `duas abas: as três missões continuam salvas (${await local(nova)})`);
    await velha.reload(); await velha.waitForTimeout(400); ok(await local(velha) === 'm01a m01b m01c', 'duas abas: recarregar não perde nada');
  },
  async aparelhos() {
    const nuvem = {}, velho = await abrir(await aparelho(nuvem), true), novo = await abrir(await aparelho(nuvem), true);
    await concluir(novo, 'm01a'); await concluir(novo, 'm01b'); ok(await espera(() => feitas(nuvem.dados) === 'm01a m01b'), 'o aparelho novo salva na conta');
    await concluir(velho, 'm01c'); ok(await espera(() => feitas(nuvem.dados) === 'm01a m01b m01c'), `dois aparelhos: o que estava aberto não apaga o que o outro fez (${feitas(nuvem.dados)})`);
  },
  async sairSemSubir() {
    for (const falha of ['semInternet', 'fora']) {
      const nuvem = {}, p = await abrir(await aparelho(nuvem), true); await concluir(p, 'm01a'); await espera(() => feitas(nuvem.dados) === 'm01a');
      nuvem[falha] = true; await concluir(p, 'm01b'); await p.waitForTimeout(1000); await p.keyboard.press('Escape'); await sair(p);
      ok(await local(p) === 'm01a m01b', `sair (${falha}): o que não subiu continua no aparelho (${await local(p)})`);
      nuvem[falha] = false;
    }
  },
  async sairSalvo() {
    const nuvem = {}, p = await abrir(await aparelho(nuvem), true); await concluir(p, 'm01a'); await espera(() => feitas(nuvem.dados) === 'm01a'); await sair(p);
    ok(await local(p) === '' && feitas(nuvem.dados) === 'm01a', 'sair com tudo salvo: limpa o aparelho e a conta fica inteira');
  },
  async apagar() {
    const nuvem = {}, outro = await abrir(await aparelho(nuvem), true), p = await abrir(await aparelho(nuvem), true);
    await concluir(outro, 'm01a'); await espera(() => feitas(nuvem.dados) === 'm01a'); await p.reload(); await p.locator('.conta-btn.dentro').first().waitFor(); await espera(async () => await local(p) === 'm01a');
    await p.locator('.topo-acoes .botao-icone:not(.conta-btn)').first().click(); const perigo = p.locator('dialog.ajustes .perigo'); ok(/na conta/.test(await perigo.textContent()), 'conectado, o botão diz que apaga também a conta');
    await perigo.click(); await perigo.click(); ok(await espera(() => feitas(nuvem.dados) === ''), 'apagar: a conta fica vazia');
    await concluir(outro, 'm01b'); await outro.waitForTimeout(1800); ok(feitas(nuvem.dados) === 'm01b', `apagar: outro aparelho aberto não traz de volta o que foi apagado (${feitas(nuvem.dados)})`);
  },
  async apagarSemInternet() {
    const nuvem = {}, ligar = { get dados() { return nuvem.dados; }, set dados(d) { nuvem.dados = d; } };
    const a = await abrir(await aparelho(ligar), true); await concluir(a, 'm01a'); await espera(() => feitas(nuvem.dados) === 'm01a');
    ligar.semInternet = true; await a.evaluate(async ([u, d]) => (await import(u)).limparProgresso(d), [ESTADO, user.id]); await a.waitForTimeout(1200);
    const b2 = await abrir(await aparelho(nuvem), true); await concluir(b2, 'm01b'); await espera(() => /m01b/.test(feitas(nuvem.dados))); await b2.context().close();
    ligar.semInternet = false; await a.reload(); await a.locator('.conta-btn.dentro').first().waitFor(); await concluir(a, 'm01c');
    ok(await espera(() => feitas(nuvem.dados) === 'm01b m01c'), `apagar sem internet: some só o que era de antes (${feitas(nuvem.dados)})`);
  },
  async outraPessoa() { // aparelho dividido: o progresso de quem saiu não entra na conta de quem chegou
    const p = await abrir(await aparelho());
    const r = await p.evaluate(async u => { const E = await import(u), f = () => Object.keys(E.progresso().missoes).filter(k => E.progresso().missoes[k].concluida).sort().join(' '), conta = id => ({ v: 1, missoes: { [id]: { concluida: true } } });
      E.juntarProgresso(conta('m01a'), 'pessoa-1'); E.concluirMissao('m01b'); const um = f(); E.juntarProgresso(conta('m01c'), 'pessoa-2'); const dois = f(); E.limparProgresso(); E.juntarProgresso(conta('m01a'), 'pessoa-1'); return [um, dois, f()]; }, ESTADO);
    ok(r[0] === 'm01a m01b' && r[1] === 'm01c' && r[2] === 'm01a m01b', `outra pessoa no mesmo aparelho: nada se mistura e nada se perde (${r.join(' | ')})`);
  },
  async semRedesenhar() { // a conta responde enquanto a pessoa trabalha: a tela não pode ser refeita por baixo dela
    const ctx = await aparelho(), p = await abrir(ctx), outra = await abrir(ctx);
    await p.goto(`${BASE}#/oficina`); await p.locator('.ed-area').first().fill('meu <- 1'); await p.locator('.ed-area').first().focus(); await concluir(outra, 'm01a'); await p.waitForTimeout(500);
    ok(await p.evaluate(() => document.activeElement.classList.contains('ed-area')), 'oficina: o cursor continua no editor quando outra aba grava');
    await p.goto(`${BASE}#/`); await p.waitForTimeout(300); await p.evaluate(() => scrollTo(0, 1200)); await concluir(outra, 'm01b'); await p.waitForTimeout(500);
    ok(Math.abs(await p.evaluate(() => scrollY) - 1200) < 60, 'início: a rolagem continua no lugar quando outra aba grava');
  },
  async estragado() {
    const ctx = await aparelho(); await ctx.addInitScript(k => { if (sessionStorage.x) return; sessionStorage.x = 1; localStorage.setItem(k, '{"v":1,"missoes":{"m01a":null,"m01b":{"concluida":true,"etapas":7}},"dias":"x","ajustes":null,"xp":"muito"}'); }, CHAVE);
    const p = await abrir(ctx); await concluir(p, 'm01c'); ok(await local(p) === 'm01b m01c', `progresso estragado: abre e guarda o que dá para aproveitar (${await local(p)})`);
  },
};
await Promise.all(Object.entries(testes).map(async ([n, f]) => { try { await f(); } catch (e) { ok(false, `${n}: ${e.message.slice(0, 300)}`); } }));
await b.close();
console.log(`aparelhos: ${oks} verificações certas, ${falhas} falhas`);
process.exit(falhas ? 1 : 0);

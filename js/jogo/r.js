// Peacock.r: conversa com o R que roda no navegador (webR, em r/webr/, dentro de um worker). preparar() adianta o download;
// rodar(pedido) devolve { sai, casos, passos, ok } ou { semR } se ele não abriu. Quem demora demais é encerrado e o R recomeça limpo.
const RAIZ = new URL('../../r/', import.meta.url).href;
export const TEMPO = 12000; // conta só depois de começar a rodar; o download não entra
let abrindo = null, webR = null, atual = null, fila = Promise.resolve();

const texto = v => JSON.stringify(String(v ?? '')); // as mesmas barras valem em R
async function abrir() {
  const { WebR, ChannelType } = await import(`${RAIZ}webr/webr.js`);
  const w = new WebR({ baseUrl: `${RAIZ}webr/`, channelType: ChannelType.PostMessage, interactive: false, RArgs: ['--quiet', '--no-save'], REnv: { R_HOME: '/usr/lib/R', LANG: 'en_US.UTF-8', TZ: 'UTC' } });
  let cai; const caiu = new Promise((_, nao) => { cai = nao; }), prazo = setTimeout(() => cai(new Error('prazo')), 90000);
  try {
    const fontes = await Promise.all(['pacotes', 'graficos', 'preludio'].map(async f => { const r = await fetch(`${RAIZ}${f}.R?v=1`); if (!r.ok) throw new Error(`${f} ${r.status}`); return r.text(); }));
    await Promise.race([w.init(), caiu]);
    await w.evalRVoid('Sys.setlocale("LC_COLLATE", "C")'); for (const f of fontes) await w.evalRVoid(f);
  } catch (e) { try { w.close(); } catch { /* já caiu */ } throw e; } finally { clearTimeout(prazo); }
  webR = w; return w;
}
export function preparar() { abrindo ||= abrir().catch(e => { abrindo = null; throw e; }); return abrindo.then(() => true, () => false); }
function desligar() { try { webR?.close(); } catch { /* nada */ } webR = null; abrindo = null; }
export function parar() { atual?.({ parou: 'Parado', sai: [], casos: [] }); }

async function executa(expr, aoRodar) {
  try { await (abrindo ||= abrir().catch(e => { abrindo = null; throw e; })); } catch (e) { return { semR: String(e?.message || e) }; }
  aoRodar?.();
  let t; const corte = new Promise(ok => { atual = ok; t = setTimeout(() => ok({ parou: 'Tempo', sai: [], casos: [] }), TEMPO); });
  const conta = webR.evalRString(expr).then(j => JSON.parse(j), e => ({ sai: [{ t: 'erro', msg: String(e?.message || e) }], erro: true, casos: [] }));
  const r = await Promise.race([conta, corte]); clearTimeout(t); atual = null;
  if (r.parou) { desligar(); preparar(); }
  return r;
}
const emFila = f => { const p = fila.then(f, f); fila = p.catch(() => {}); return p; };
export function rodar({ codigo, casos = [], antes = '', semente = 1 }, aoRodar) {
  const cs = casos.map(c => `list(${c.antes == null ? '' : `antes=${texto(c.antes)},`}teste=${texto(c.teste)})`).join(',');
  return emFila(() => executa(`.json(.rodar(${texto(codigo)}, list(${cs}), ${texto(antes)}, ${semente}L))`, aoRodar));
}

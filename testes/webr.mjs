// Roda no navegador, com o R do jogo (webR), todo exercício de código: a solução passa em todos os casos e o código inicial falha,
// nos dois idiomas. Uso: node testes/webr.mjs http://localhost:8765/
import fs from 'fs';
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765/').replace(/\/?$/, '/'), C = JSON.parse(fs.readFileSync(new URL('../conteudo/jogo.json', import.meta.url), 'utf8'));
const jobs = []; const poe = (onde, x) => { if (x?.tipo !== 'codigo') return; for (const l of ['pt', 'en']) for (const q of ['solucao', 'inicial']) jobs.push({ onde: `${onde} ${l} ${q}`, quer: q === 'solucao', codigo: x[q][l], antes: x.antes?.[l] || '', casos: x.casos.map(c => ({ teste: c.teste[l], antes: c.antes?.[l] ?? null })) }); };
for (const m of Object.values(C.missoes)) [...m.etapas, m.transf, ...m.revisao].forEach((x, k) => poe(`${m.id}.${k + 1}`, x)); C.projeto.decisoes.forEach((d, k) => poe(`projeto.${k + 1}`, d.lab));
const b = await chromium.launch(), N = 3;
const partes = await Promise.all([...Array(N).keys()].map(async i => { const p = await b.newPage(); await p.goto(BASE); return p.evaluate(async js => { const R = await import(new URL('js/jogo/r.js', location.href).href), t0 = performance.now(); if (!await R.preparar()) return { abriu: 0, ruins: ['o webR não abriu'] }; const abriu = Math.round(performance.now() - t0), ruins = []; let max = 0; for (const j of js) { const t = performance.now(), r = await R.rodar(j); max = Math.max(max, performance.now() - t); if (!!r.ok !== j.quer) ruins.push(`${j.onde}: ${JSON.stringify(r.semR || r.parou || r.casos).slice(0, 400)}`); } return { abriu, max: Math.round(max), ruins }; }, jobs.filter((_, k) => k % N === i)); }));
await b.close(); const ruins = partes.flatMap(p => p.ruins);
console.log(`webR: ${jobs.length} execuções, ${ruins.length} problema(s); abriu em ${partes.map(p => p.abriu).join('/')} ms; a mais lenta levou ${Math.max(...partes.map(p => p.max || 0))} ms`); if (ruins.length) { console.log(ruins.join('\n')); process.exit(1); }

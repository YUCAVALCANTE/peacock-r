"""Roda no R do computador todo código do jogo. Uso: python3 ferramentas/conferir_codigo.py [--real]
Sem --real: usa os pacotes de bolso, os mesmos do navegador. Com --real: usa dplyr, tidyr, ggplot2, purrr… de verdade.
Em cada exercício de código, a solução precisa passar em todos os casos e o código inicial precisa falhar. Com --real, a saída
também é comparada com a dos pacotes de bolso: mesmas linhas, colunas, tipos e valores."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
C = json.loads((RAIZ / "conteudo" / "jogo.json").read_text(encoding="utf-8")); RS = os.environ.get("PCK_RSCRIPT", "Rscript"); REAL = "--real" in sys.argv
LACO = r'''if (nzchar(Sys.getenv("PCK_REAL"))) suppressPackageStartupMessages({ for (p in c("dplyr","tidyr","tibble","readr","stringr","lubridate","forcats","purrr","ggplot2","broom","testthat")) loadNamespace(p) })
for (f in c("pacotes", "graficos", "preludio")) source(file.path(Sys.getenv("PCK_RAIZ"), "r", paste0(f, ".R")), encoding = "UTF-8"); .REAL <- nzchar(Sys.getenv("PCK_REAL")); con <- file("stdin", "r", encoding = "UTF-8")
while (length(l <- readLines(con, 1))) { a <- eval(parse(text = l, encoding = "UTF-8")); r <- tryCatch(.json(.rodar(a$codigo, a$casos, a$antes)), error = function(e) .json(list(falhou = conditionMessage(e)))); cat("\n@@", r, "\n", sep = "") }'''
q = lambda s: json.dumps(s, ensure_ascii=False).replace("\\/", "/").replace("\\b", "\\b")
def linha(j):
    cs = ",".join(f"list(teste={q(c['teste'])}" + (f",antes={q(c['antes'])}" if c.get("antes") else "") + ")" for c in j["casos"])
    return f"list(codigo={q(j['codigo'])},antes={q(j['antes'] or '')},casos=list({cs}))\n"
def lote(js, real):
    amb = {**os.environ, "PCK_RAIZ": str(RAIZ), "LC_ALL": "C.UTF-8"}; amb.pop("PCK_REAL", None)
    if real: amb["PCK_REAL"] = "1"
    p = subprocess.run([RS, "--vanilla", "-e", LACO], input="".join(map(linha, js)), capture_output=True, text=True, env=amb)
    r = [json.loads(l[2:]) for l in p.stdout.split("\n") if l.startswith("@@")]
    if len(r) != len(js): sys.exit(f"o R parou no meio: {len(r)} de {len(js)}\n{p.stderr[-1500:]}")
    return r
jobs = []
def exercicio(onde, x):
    if x["tipo"] == "codigo":
        for l in ("pt", "en"):
            a = (x.get("antes") or {}).get(l); cs = [{"teste": c["teste"][l], "antes": (c.get("antes") or {}).get(l)} for c in x["casos"]]
            jobs.append({"onde": f"{onde} {l} solução", "quer": True, "codigo": x["solucao"][l], "antes": a, "casos": cs}); jobs.append({"onde": f"{onde} {l} inicial", "quer": False, "codigo": x["inicial"][l], "antes": a, "casos": cs})
for m in C["missoes"].values():
    for k, x in enumerate([*m["etapas"], m["transf"], *m["revisao"]]): exercicio(f"{m['id']}.{k + 1}", x)
for k, d in enumerate(C["projeto"]["decisoes"]):
    if "lab" in d: exercicio(f"projeto.{k + 1}", d["lab"])
if REAL:   # também as tabelas, passos, textos e bancadas mostrados nas missões
    sys.path.insert(0, str(Path(__file__).resolve().parent)); import conteudo
    for a in ("ato1", "ato2", "ato3", "ato4", "projeto_final"): __import__(a)
    ja = {(j["codigo"], j["antes"] or "") for j in jobs}
    for c, a in dict.fromkeys(conteudo.PEDIDOS.values()):
        if (c, a or "") not in ja: jobs.append({"onde": "mostrado: " + c.replace("\n", " ")[:90], "quer": None, "codigo": c, "antes": a, "casos": []})
N = 4
def todos(real):
    fatias = [jobs[i::N] for i in range(N)]; r = [None] * len(jobs)
    with ThreadPoolExecutor(N) as ex:
        for i, rs in enumerate(ex.map(lambda f: lote(f, real), fatias)): r[i::N] = rs
    return r
ruins = []; bolso = todos(False); real = todos(True) if REAL else None
def tabs(r): return [{k: z.get(k) for k in ("linhas", "nomes", "tipos", "dados")} for z in r.get("sai", []) if z["t"] == "tabela"]
def textos(r): return [z['txt'] for z in r.get('sai', []) if z['t'] == 'texto']
def avisos(r): return [z["t"] for z in r.get("sai", []) if z["t"] in ("aviso", "erro")]
# o arquivo em Latin-1 lido como UTF-8: o readr de verdade guarda bytes inválidos, que não cabem em JSON
FORA = ("m04b.2 pt inicial", "m04b.2 en inicial")
for i, j in enumerate(jobs):
    for nome, r in (("bolso", bolso[i]), *((("real", real[i]),) if REAL else ())):
        if j["quer"] is not None and bool(r.get("ok")) != j["quer"]: ruins.append(f"{j['onde']} ({nome}): {'não passa' if j['quer'] else 'já passa'}: {json.dumps(r.get('casos') or r, ensure_ascii=False)[:500]}")
    if REAL and j["onde"] not in FORA and not (j["quer"] is None and "problems(" in j["codigo"]) and tabs(bolso[i]) != tabs(real[i]): ruins.append(f"{j['onde']}: tabela diferente\n   bolso {json.dumps(tabs(bolso[i]), ensure_ascii=False)[:500]}\n   real  {json.dumps(tabs(real[i]), ensure_ascii=False)[:500]}")
    if REAL and j["onde"] not in FORA and avisos(bolso[i]) != avisos(real[i]): ruins.append(f"{j['onde']}: avisos ou erros diferentes\n   bolso {[z.get('msg') for z in bolso[i]['sai'] if z['t'] in ('aviso','erro')]}\n   real  {[z.get('msg') for z in real[i]['sai'] if z['t'] in ('aviso','erro')]}")
    if REAL and j["quer"] is None and textos(bolso[i]) != textos(real[i]): ruins.append(f"{j['onde']}: texto diferente\n   bolso {textos(bolso[i])}\n   real  {textos(real[i])}")
print(f"{len(jobs)} execuções{' em cada versão dos pacotes' if REAL else ''}, {len(ruins)} problema(s)."); print("\n".join(ruins)); sys.exit(bool(ruins))

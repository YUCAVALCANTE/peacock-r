"""Peacock.r: peças para escrever o conteúdo das missões em Python (PT e EN lado a lado).
Os arquivos ato1.py … ato4.py usam estas funções; gerar_conteudo.py junta tudo em conteudo/jogo.json.

O código em R é escrito uma vez, com nomes em português, dentro de cod(...). A versão em inglês sai do glossário
(ferramentas/glossario.txt), palavra por palavra (por_dia vira per_day). Comentários e frases vão entre «português|inglês».
Tabelas, gráficos e saídas mostrados no jogo nunca são digitados: R(...) roda o código nos dois idiomas, no R do computador,
e guarda a resposta em ferramentas/cache_r.json (o CI usa o cache e não precisa de R para conferir o conteúdo)."""
import atexit, hashlib, json, os, re, subprocess
from pathlib import Path
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parent

GLOSS = dict(x.split("=") for x in (AQUI / "glossario.txt").read_text(encoding="utf-8").split())
IGUAIS = set((AQUI / "nomes_r.txt").read_text(encoding="utf-8").split()) | set("""csv tsv txt qmd rds html pdf png md r R na rm x y z i j k n f p m d id df aes by drop sd se lm fill colour color size shape alpha linetype dashed bins binwidth width height
names_to values_to names_from values_from values_fill names_transform names_prefix sep digits decreasing sort wt name method level conf int term estimate std error statistic value low high fitted resid squared nobs decimal_mark grouping_mark encoding latin1 utf UTF col_types show_col_types file format breaks labels limits title subtitle caption label dodge stack identity free free_x free_y none top bottom loess span
species island bill_len bill_dep flipper_len body_mass sex year female male Adelie Gentoo Chinstrap Biscoe Dream Torgersen Pygoscelis adeliae papua antarctica Penguin penguin Ozone Temp Wind Month Day cyl mpg wt am params data raw select keep groups last too_few too_many error keep_all relationship many one to every each direction down up fun na_rm with_ties prop replace default start end length out along first left right both side pattern replacement string Peacock Ocelo ISBN CPF CEP kg cm mm g A B C D E F Q1 Q2 Q3 Q4
library tidyverse dplyr ggplot2 readr tidyr stringr lubridate purrr broom testthat forcats renv quarto here Quarto RStudio YAML TRUE FALSE NULL NA Inf NaN function if else for in while repeat next return Date numeric character logical integer double factor list vector dbl chr int lgl fct date""".split())
_ID = re.compile(r"\\(?:x[0-9a-f]{2}|[nt])|(?:(?<![\w\])$.])\.)?[A-Za-zÀ-ÿ_][A-Za-zÀ-ÿ_0-9]*(?:\.[A-Za-zÀ-ÿ_][A-Za-zÀ-ÿ_0-9]*)*")
FALTAM = set()
def _palavra(w):
    if w in GLOSS: return GLOSS[w]
    if w.lower() in GLOSS: g = GLOSS[w.lower()]; return g.upper() if w.isupper() and len(w) > 1 else g[0].upper() + g[1:]
    return None
def _nome(m, avisa=True):
    w = m.group(0)
    if w[0] == "\\": return w
    if w == "data" and re.match(r"\s*=\s*[\w.]+\)", m.string[m.end():]): return w   # o argumento data= de lm() e companhia
    if w in GLOSS: return GLOSS[w]
    if w in IGUAIS: return w
    t = _palavra(w)
    if t: return t
    sai = []
    for p in re.split(r"([._]|\d+)", w):
        if not p or p in "._" or p.isdigit(): sai.append(p); continue
        t = p if p in IGUAIS and p not in GLOSS else _palavra(p)
        if t is None:
            if avisa and len(p) > 1: FALTAM.add(p)
            t = p
        sai.append(t)
    return "".join(sai)
def traduz(src, avisa=True):
    """Só o código; o que está em «pt|en» já vem escrito nos dois idiomas."""
    return "".join(p[1:-1].split("|")[1] if p.startswith("«") else _ID.sub(lambda m: _nome(m, avisa), p) for p in re.split(r"(«[^»]*»)", src))
def cod(src):
    if isinstance(src, dict): return src
    src = src.strip("\n")
    return {"pt": re.sub(r"«([^|»]*)\|[^»]*»", r"\1", src), "en": traduz(src)}
def L(pt, en):
    """Texto nos dois idiomas. Dentro de `crases`, o código fica em português nos dois: o inglês é traduzido pelo glossário."""
    def troca(m): c = next(k for k in ("```", "``", "`") if m.group(0).startswith(k)); return c + traduz(m.group(0)[len(c):-len(c)]) + c
    return {"pt": re.sub(r"«([^|»]*)\|[^»]*»", r"\1", pt), "en": re.sub(r"```\n.+?\n```(?!`)|``.+?``(?!`)|`[^`]+`", troca, en, flags=re.S)}

# ---------- o R do computador, com cache ----------
_ARQ = AQUI / "cache_r.json"; _CACHE = json.loads(_ARQ.read_text(encoding="utf-8")) if _ARQ.exists() else {}; _USADAS = {}; PEDIDOS = {}; _proc = None
_MOTOR = hashlib.sha1(b"".join((RAIZ / "r" / f"{f}.R").read_bytes() for f in ("pacotes", "graficos", "preludio"))).hexdigest()[:10]
_LACO = r'''for (f in c("pacotes", "graficos", "preludio")) source(file.path(Sys.getenv("PCK_RAIZ"), "r", paste0(f, ".R")), encoding = "UTF-8"); con <- file("stdin", "r", encoding = "UTF-8")
while (length(l <- readLines(con, 1))) { a <- eval(parse(text = l, encoding = "UTF-8")); options(pck.n = a$n); r <- tryCatch(.json(.rodar(a$codigo, a$casos, a$antes)), error = function(e) .json(list(falhou = conditionMessage(e)))); cat("\n@@", r, "\n", sep = ""); flush(stdout()) }'''
def _pede(codigo, antes, casos, n):
    global _proc
    if _proc is None:
        _proc = subprocess.Popen([os.environ.get("PCK_RSCRIPT", "Rscript"), "-e", _LACO], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8", env={**os.environ, "LC_ALL": "C.UTF-8", "PCK_RAIZ": str(RAIZ)}); atexit.register(_proc.kill)
    q = lambda s: json.dumps(s, ensure_ascii=False)
    cs = ",".join(f"list({'' if c.get('antes') is None else 'antes=' + q(c['antes']) + ','}teste={q(c['teste'])})" for c in casos)
    _proc.stdin.write(f"list(codigo={q(codigo)},antes={q(antes)},casos=list({cs}),n={n}L)\n"); _proc.stdin.flush()
    while True:
        l = _proc.stdout.readline()
        if not l: raise SystemExit("o R caiu em: " + codigo)
        if l.startswith("@@"): return json.loads(l[2:])
def roda(codigo, antes="", casos=(), n=8):
    k = hashlib.sha1(json.dumps([_MOTOR, codigo, antes, list(casos), n], ensure_ascii=False).encode()).hexdigest()[:16]
    PEDIDOS[k] = (codigo, antes)
    if k not in _CACHE: _CACHE[k] = _pede(codigo, antes, casos, n)
    _USADAS[k] = _CACHE[k]; return _CACHE[k]
def grava_cache(so_usadas): _ARQ.write_text(json.dumps(dict(sorted((_USADAS if so_usadas else _CACHE).items())), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
def _dois(src, antes, tipo, n=8, qual=-1):
    s, a, r = cod(src), cod(antes), {}
    for l in ("pt", "en"):
        x = roda(s[l], a[l], n=n); assert not x.get("erro") and "falhou" not in x, (s[l], x); achou = [z for z in x["sai"] if z["t"] == tipo]; assert achou, (s[l], x); r[l] = achou[qual]
    return r
def tab(src, antes="", n=8): return _dois(src, antes, "tabela", n)
def valor(src, antes=""): return float(_dois(f"cat(format({src}, digits = 12))", antes, "texto")["pt"]["txt"])

# ---------- contextos ----------
def codigo(arquivo, src): return {"tipo": "codigo", "arquivo": cod(arquivo), "codigo": cod(src)}
def saida(src, antes="", titulo=None):
    """O que o R mostra no console ao rodar src (textos e avisos, na ordem)."""
    s, a, r = cod(src), cod(antes), {}
    for l in ("pt", "en"): r[l] = "\n".join(z.get("txt") or ("Warning: " if z["t"] == "aviso" else "Error: " if z["t"] == "erro" else "") + z["msg"] for z in roda(s[l], a[l])["sai"] if z["t"] in ("texto", "aviso", "mensagem", "erro")); assert r[l], s[l]
    return {"tipo": "saida", "texto": r, **({"titulo": titulo} if titulo else {})}
def texto(pt, en, titulo=None): return {"tipo": "saida", "texto": {"pt": pt, "en": en}, **({"titulo": titulo} if titulo else {})}
def dados(nome, src=None, antes="", legenda=None, n=12): return {"tipo": "dados", "nome": cod(nome), "tab": tab(src or nome, antes, n), **({"legenda": legenda} if legenda else {})}
def grafico(src, antes="", alt=None, legenda=None): return {"tipo": "grafico", "spec": {k: v["spec"] for k, v in _dois("library(tidyverse)\n" + src.strip("\n"), antes, "grafico").items()}, **({"alt": alt} if alt else {}), **({"legenda": legenda} if legenda else {})}
def tabela(colunas, linhas, legenda=None): return {"tipo": "tabela", "colunas": colunas, "linhas": linhas, **({"legenda": legenda} if legenda else {})}
def nota(texto, titulo=None): return {"tipo": "nota", "texto": texto, **({"titulo": titulo} if titulo else {})}

# ---------- exercícios ----------
def _base(tipo, enunciado, explica, pistas, contexto=None, **extra):
    assert len(pistas) == 2, enunciado
    d = {"tipo": tipo, "enunciado": enunciado, "explica": explica, "pistas": pistas}
    if contexto: d["contexto"] = contexto if isinstance(contexto, list) else [contexto]
    d.update({k: v for k, v in extra.items() if v is not None})
    return d

_giro = [0]

def _girar(opcoes):
    """Põe a certa numa posição que gira (A, B, C, A...), mantendo a ordem das erradas.
    Sem isso, quem escreve tende a pôr a certa sempre no começo."""
    certa = next(o for o in opcoes if o[1])
    erradas = [o for o in opcoes if not o[1]]
    alvo = _giro[0] % len(opcoes)
    _giro[0] += 1
    return erradas[:alvo] + [certa] + erradas[alvo:]

def escolha(enunciado, opcoes, explica, pistas, contexto=None, apoio=None):
    """opcoes = [(texto, certa, porque)]: exatamente uma certa; o porquê aparece quando a pessoa escolhe aquela ficha."""
    assert sum(1 for o in opcoes if o[1]) == 1, enunciado
    opcoes = _girar(opcoes)
    return _base("escolha", enunciado, explica, pistas, contexto, apoio=apoio,
                 opcoes=[{"texto": t, "certa": c, "porque": p} for t, c, p in opcoes])

def multipla(enunciado, opcoes, explica, pistas, contexto=None, apoio=None):
    opcoes = [(o[0], o[1]) for o in opcoes]
    """opcoes = [(texto, certa)]"""
    assert any(c for _, c in opcoes) and not all(c for _, c in opcoes), enunciado
    return _base("multipla", enunciado, explica, pistas, contexto, apoio=apoio, opcoes=[{"texto": t, "certa": c} for t, c in opcoes])

def classificar(enunciado, categorias, itens, explica, pistas, contexto=None, apoio=None):
    """categorias = [(id, nome)]; itens = [(texto, id)]"""
    ids = {c[0] for c in categorias}
    assert all(i[1] in ids for i in itens), enunciado
    return _base("classificar", enunciado, explica, pistas, contexto, apoio=apoio,
                 categorias=[{"id": i, "nome": n} for i, n in categorias], itens=[{"texto": t, "cat": c} for t, c in itens])

def ordenar(enunciado, itens, explica, pistas, contexto=None, apoio=None):
    """itens já na ordem certa; o jogo embaralha"""
    return _base("ordenar", enunciado, explica, pistas, contexto, apoio=apoio, itens=itens)

def numero(enunciado, resposta, explica, pistas, contexto=None, unidade=None, tolerancia=0.05, rotulo=None, dica_erro=None, apoio=None):
    return _base("numero", enunciado, explica, pistas, contexto, apoio=apoio, resposta=resposta, unidade=unidade, tolerancia=tolerancia,
                 rotulo=rotulo, dicaErro=dica_erro)


def cacar(enunciado, arquivo, src, alvos, explica, pistas, porques=None, contexto=None):
    """Marcar linhas do código. alvos = trechos (em português) que identificam cada linha certa; porques = {trecho: por que não é essa}."""
    c = cod(src); pt, en = c["pt"].split("\n"), c["en"].split("\n"); assert len(pt) == len(en)
    def onde(t):
        q = [i for i, l in enumerate(pt) if t in l]; assert len(q) == 1, (t, q); return q[0]
    return _base("cacar", enunciado, explica, pistas, contexto, arquivo=cod(arquivo), linhas=[a if a == b else {"pt": a, "en": b} for a, b in zip(pt, en)], alvos=sorted(onde(a) for a in alvos),
                 porques={str(onde(k)): v for k, v in (porques or {}).items()} or None)

# ---------- os exercícios próprios do jogo ----------
def marcar(enunciado, nome, src, modo, alvos, explica, pistas, antes="", porques=None, contexto=None, apoio=None):
    """modo: linha, coluna ou celula. alvos: números de linha (de 1), nomes de coluna ou (linha, coluna). porques: {alvo errado: motivo}."""
    t = tab(src, antes, 14); nomes = _l(t["pt"]["nomes"])
    ch = lambda a: str(a - 1) if modo == "linha" else str(nomes.index(a)) if modo == "coluna" else f"{a[0] - 1}-{nomes.index(a[1])}"
    return _base("marcar", enunciado, explica, pistas, contexto, apoio=apoio, nome=cod(nome), tab=t, modo=modo, alvos=[ch(a) for a in alvos], porques={ch(k): v for k, v in (porques or {}).items()} or None)
_l = lambda v: v if isinstance(v, list) else [v]
def passos(enunciado, src, pede, explica, pistas, antes="", porques=None, contexto=None, apoio=None):
    """src: uma corrente com |>. pede: para cada passo (o 1º é a tabela de partida), 'linhas', 'colunas' ou None."""
    s, a, r = cod("library(tidyverse)\n" + src.strip("\n")), cod(antes), {}
    for l in ("pt", "en"): x = roda(s[l], a[l]); assert x.get("passos"), (s[l], x); r[l] = x["passos"]
    assert len(r["pt"]) == len(pede) and any(pede), (len(r["pt"]), pede); assert [p["tab"]["linhas"] for p in r["pt"]] == [p["tab"]["linhas"] for p in r["en"]]
    return _base("passos", enunciado, explica, pistas, contexto, apoio=apoio, passos=r, pede=pede, porques={str(k): v for k, v in (porques or {}).items()} or None)
def caso(nome, teste, antes=None, porque=None): return {"nome": nome, "teste": cod(teste), **({"antes": cod(antes)} if antes is not None else {}), **({"porque": porque} if porque else {})}
def emR(enunciado, arquivo, inicial, casos, solucao, explica, pistas, antes="", mostra=None, fixo=None, contexto=None, apoio=None):
    """A pessoa escreve R de verdade. mostra = nomes das tabelas de `antes` exibidas acima do editor. O inicial precisa falhar e a solução passar."""
    i, s, a = cod(inicial), cod(solucao), cod(antes); ex = _base("codigo", enunciado, explica, pistas, contexto, apoio=apoio, arquivo=cod(arquivo), inicial=i, casos=casos, solucao=s, antes=a if antes else None, dados=[{"nome": cod(x), "tab": tab(x, antes, 10)} for x in (mostra or [])] or None, fixo={"arquivo": cod(fixo[0]), "codigo": cod(fixo[1])} if fixo else None)
    for l in ("pt", "en"):
        cs = [{"antes": c["antes"][l] if "antes" in c else None, "teste": c["teste"][l]} for c in casos]; r = roda(s[l], a[l], cs); assert r.get("ok"), ("a solução não passa", l, s[l], json.dumps(r, ensure_ascii=False)[-900:]); q = roda(i[l], a[l], cs); assert not q.get("ok"), ("o código inicial já passa", i[l])
    return ex

def op(v, pt, en=None, c=None): return {"v": v, "t": L(pt, en or pt), **({"c": cod(c)} if c is not None else {})}
def param(id, rot, ops, ini=None, nota=None, curto=None):
    d = {"id": id, "rot": rot, "ops": ops}
    if ini is not None: d["ini"] = ini
    if nota: d["nota"] = nota
    if curto: d["curto"] = curto
    return d
def meta(texto, m, op, x, porque=None): return {"t": texto, "m": m, "op": op, "x": x, **({"porque": porque} if porque else {})}
def prever(q, ops, certa, fim): return {"q": q, "ops": ops, "certa": certa, "fim": fim}
def med(id, pt, en, casas=0, suf=""): return {"id": id, "rot": L(pt, en), "casas": casas, "suf": suf}
def bancada(enunciado, src, campos, medidas, solucao, explica, pistas, antes="", mede=None, metas=None, cobrir=None, cobrirTx=None, prever=None, contexto=None, apoio=None, mostra=("grafico", "tabela")):
    """src: código com {campo}. mede: {medida: expressão em R, que enxerga .ultimo}. Cada combinação é calculada agora, nos dois idiomas."""
    import itertools
    assert metas or cobrir; assert not cobrir or cobrirTx; s, a, res = cod(src), cod(antes), {}
    for ix in itertools.product(*[range(len(c["ops"])) for c in campos]):
        d = {}
        for l in ("pt", "en"):
            c = s[l]
            for f, i in zip(campos, ix): o = f["ops"][i]; v = o.get("c", o["t"]); c = c.replace("{" + f["id"] + "}", (v if isinstance(v, str) else v[l]).replace("`", ""))
            fim_ = "".join(f'\ncat("@{k}=", format(as.numeric({cod(e)[l].replace('.ultimo', '.r')}), digits = 12), "\\n", sep = "")' for k, e in (mede or {}).items()); x = roda("library(tidyverse)\n" + c + "\n.r <- .ultimo" + fim_, a[l]); assert not x.get("erro") and "falhou" not in x, (c, x)
            ms = {}; tx = []
            for z in x["sai"]:
                if z["t"] == "texto":
                    for ln in z["txt"].split("\n"):
                        m = re.match(r"@(\w+)=\s*(\S+)$", ln)
                        if m: ms[m.group(1)] = None if m.group(2) in ("NA", "NaN") else float(m.group(2))
                        else: tx.append(ln)
                elif z["t"] in ("aviso", "mensagem") and "saida" in mostra: tx.append(("Warning: " if z["t"] == "aviso" else "") + z["msg"])
                elif z["t"] == "grafico" and "grafico" in mostra: d.setdefault("graf", {})[l] = z["spec"]
                elif z["t"] == "tabela" and "tabela" in mostra: d.setdefault("tab", {})[l] = z
            if "".join(tx).strip() and "saida" in mostra: d.setdefault("saida", {})[l] = "\n".join(tx).strip("\n")
            d["m"] = ms
        res["-".join(map(str, ix))] = d
    ex = _base("bancada", enunciado, explica, pistas, contexto, apoio=apoio, codigo=s, campos=campos, medidas=medidas, solucao=solucao, metas=metas or [], cobrir=cobrir, cobrirTx=cobrirTx, prever=prever, res=res)
    u = res["-".join(str(next(i for i, o in enumerate(c["ops"]) if o["v"] == solucao[-1][c["id"]])) for c in campos)]["m"]
    for m in metas or []: assert {">=": u[m["m"]] >= m["x"], "<=": u[m["m"]] <= m["x"], "==": abs(u[m["m"]] - m["x"]) < 1e-9}[m["op"]], (enunciado, m, u)
    return ex

def termo(t, d): return {"t": t, "d": d}

def missao(id, titulo, quem, abertura, ideia, termos, etapas, transf, regra, revisao, desafio=False):
    assert quem in ("peacock", "pavoa", "galinhola", "faisao")
    assert 2 <= len(etapas) <= 3 and all(r["tipo"] == "escolha" for r in revisao) and revisao, id
    d = {"id": id, "mundo": int(id[1:3]), "titulo": titulo, "quem": quem, "abertura": abertura, "ideia": ideia, "termos": termos,
         "etapas": etapas, "transf": transf, "regra": regra, "revisao": revisao}
    if desafio: d["desafio"] = True
    return d

# ---------- mundos e atos (a ordem e os atos vêm do GDD e de conteudo/site.json) ----------
ATOS = [
    {"nome": L("Tinta", "Ink"), "frase": L("A linguagem: vetores, tipos, tabelas e listas.", "The language: vectors, types, tables and lists.")},
    {"nome": L("Banho", "Bath"), "frase": L("Importar, filtrar, resumir, arrumar e juntar.", "Import, filter, summarise, tidy and join.")},
    {"nome": L("Pente", "Comb"), "frase": L("Desenhar com ggplot2 e comparar com cautela.", "Draw with ggplot2 and compare with care.")},
    {"nome": L("Folha", "Leaf"), "frase": L("Automatizar, relatar com Quarto e publicar.", "Automate, report with Quarto and publish.")},
]
MUNDOS = [
    (1, "Drop", L("Vetores, contas e funções", "Vectors, sums and functions")),
    (2, "Ink", L("Tipos, fator, data e valor ausente", "Types, factors, dates and missing values")),
    (3, "Drawer", L("Tabelas, listas e seleção", "Tables, lists and selection")),
    (4, "Ledger", L("Importar com readr: CSV, vírgula e acentos", "Importing with readr: CSV, commas and accents")),
    (5, "Comb", L("dplyr: filter, mutate, group_by e summarise", "dplyr: filter, mutate, group_by and summarise")),
    (6, "Tidy", L("tidyr: pivot_longer, separar e tirar repetidos", "tidyr: pivot_longer, splitting and duplicates")),
    (7, "Join", L("left_join, anti_join e chaves", "left_join, anti_join and keys")),
    (8, "Plume", L("ggplot2: aes, geoms, escalas e facetas", "ggplot2: aes, geoms, scales and facets")),
    (9, "Pattern", L("Distribuição, intervalo e regressão com lm", "Distribution, intervals and regression with lm")),
    (10, "Rhythm", L("Funções próprias, purrr e testthat", "Your own functions, purrr and testthat")),
    (11, "Binding", L("Quarto, renv, parâmetros e dados pessoais", "Quarto, renv, parameters and personal data")),
    (12, "Peacock Leaf", L("Da pergunta ao relatório publicado", "From the question to the published report")),
]

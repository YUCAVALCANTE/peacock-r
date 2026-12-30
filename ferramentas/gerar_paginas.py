"""Gera as páginas do Peacock.r a partir do conteúdo: index.html (a casca do jogo), ementa/, aulas/ e 404.html.
As páginas estáticas trazem português e inglês (data-l); js/pagina.js mostra o idioma escolhido. Sem JavaScript, fica o português.
Uso: python3 ferramentas/gerar_paginas.py [--conferir]"""
import html, json, re, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
C = json.loads((RAIZ / "conteudo/jogo.json").read_text(encoding="utf-8"))
S = json.loads((RAIZ / "conteudo/site.json").read_text(encoding="utf-8"))["mundos"]
V = 1  # versão do CSS: suba ao mudar css/
URL = "https://yucavalcante.com/peacock-r/"
HORAS = 16
CSP = ("default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; style-src 'self'; img-src 'self' data: https://*.goatcounter.com; font-src 'self'; "
       "connect-src 'self' https://mssudkzjvzbbdnlwnxso.supabase.co https://*.goatcounter.com; worker-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'")
e = lambda s: html.escape(str(s), quote=False)
def neg(s): return re.sub(r"``(.+?)``(?!`)|`(.+?)`", lambda m: f"<code>{(m.group(1) or m.group(2)).strip()}</code>", re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", e(s))).replace("R$ ", "R$\u00a0")
def rico(s):
    sai, lista, tag, cod = [], [], "ul", None
    for l in s.split("\n") + [""]:
        if l == "```" or cod is not None:
            if l != "```": cod.append(l)
            elif cod is None:
                cod = []
                if lista: sai.append(f"<{tag}>" + "".join(lista) + f"</{tag}>"); lista = []
            else: sai.append('<pre class="trecho" tabindex="0"><code>' + e("\n".join(cod)) + "</code></pre>"); cod = None
            continue
        m = re.match(r"(- |\d+\. )", l)
        if m: tag = "ul" if m.group(1) == "- " else "ol"; lista.append(f"<li>{neg(l[m.end():])}</li>"); continue
        if lista: sai.append(f"<{tag}>" + "".join(lista) + f"</{tag}>"); lista = []
        if l.strip(): sai.append(f"<p>{neg(l)}</p>")
    return "".join(sai)
def duas(tag, pt, en, cls="", f=neg):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-l="pt">{f(pt)}</{tag}><{tag}{c} data-l="en" lang="en" hidden>{f(en)}</{tag}>'
def d(tag, o, cls="", f=neg):
    if isinstance(o, str): return f"<{tag}>{f(o)}</{tag}>"
    return duas(tag, o["pt"], o["en"], cls, f)
vai = lambda pt, en: f'<span data-l="pt">{neg(pt)}</span><span data-l="en" lang="en" hidden>{neg(en)}</span>'
QUEM = {"peacock": ("Peacock", "Peacock"), "pavoa": ("Dona Pavoa", "Dona Pavoa"), "galinhola": ("Galinhola", "Galinhola"), "faisao": ("Avô Faisão", "Grandpa Pheasant")}
ATO = [(a["nome"]["pt"], a["nome"]["en"], a["frase"]["pt"], a["frase"]["en"]) for a in C["atos"]]
img = lambda r, nome, w, h, cls="", extra=' loading="lazy"': f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="{r}img/{nome}" alt="" width="{w}" height="{h}"{extra}>'
PROV = {"@type": "Organization", "name": "Code Fauna", "url": "https://yucavalcante.com/code-fauna/"}

def cabeca(r, cam, titulo, desc, ld, tipo="website", jogo=False):
    assert len(titulo) <= 60 and len(desc) <= 155, (titulo, len(titulo), len(desc))
    u = URL + cam
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<title>{e(titulo)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="theme-color" content="#1b2140">
<link rel="canonical" href="{u}">
<link rel="alternate" hreflang="pt-BR" href="{u}">
<link rel="icon" href="{r}img/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="{r}img/apple-touch-icon.png">
<link rel="manifest" href="{r}manifest.webmanifest">
<meta property="og:type" content="{tipo}">
<meta property="og:site_name" content="Code Fauna">
<meta property="og:title" content="{html.escape(titulo)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{u}">
<meta property="og:image" content="{URL}img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="pt_BR">
<meta property="og:locale:alternate" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<link rel="preload" href="{r}fontes/young-serif-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}css/base.css?v={V}">
<link rel="stylesheet" href="{r}css/{"jogo" if jogo else "paginas"}.css?v={V}">
{"".join(f'<link rel="preload" href="img/{i}.webp" as="image">' for i in ("logo", "atelie", "peacock")) if jogo else ""}{f'<link rel="modulepreload" href="{r}js/jogo/app.js">' if jogo else f'<script src="{r}js/pagina.js" type="module"></script>'}
<script src="/code-fauna/js/medicao.js" defer></script>
</head>
'''
def topo(r, parte=1):
    return f'''<body>
<a class="pular" href="#conteudo">{vai("Pular para o conteúdo", "Skip to content")}</a>
<header class="topo"><div class="topo-in">
  <a class="voltar-cf" href="/code-fauna/" aria-label="Code Fauna"><span aria-hidden="true">‹</span><span class="vt">Code Fauna</span></a>
  <a class="marca" href="{r}">Peacock.r</a>
  <div class="lang" role="group" aria-label="Idioma / Language"><button type="button" data-lang="pt" aria-pressed="true" aria-label="PT, português">PT</button><button type="button" data-lang="en" aria-pressed="false" aria-label="EN, English">EN</button></div>
</div></header>
<main id="conteudo" tabindex="-1" data-parte="{parte}">
'''
def pe(r):
    return f'''</main>
<footer class="rodape">
  <p>{vai("Peacock.r faz parte da Code Fauna: jogos educacionais gratuitos e de código aberto, por Yury Cavalcante.", "Peacock.r is part of Code Fauna: free, open source educational games by Yury Cavalcante.")}</p>
  <p class="links"><a href="{r}">{vai("Jogar", "Play")}</a><a href="{r}ementa/">{vai("Ementa", "Syllabus")}</a><a href="{r}aulas/">{vai("Aulas para ler", "Lessons to read")}</a><a href="/code-fauna/">{vai("Todos os jogos", "All games")}</a><a href="https://github.com/YUCAVALCANTE/peacock-r">GitHub</a><a href="/code-fauna/privacidade/">{vai("Privacidade", "Privacy")}</a><a href="/code-fauna/termos/">{vai("Termos", "Terms")}</a></p>
</footer>
</body>
</html>
'''
def curso(u):
    return {"@context": "https://schema.org", "@type": "Course", "name": "Peacock.r · Curso de análise de dados com R", "url": u, "image": URL + "img/og.jpg",
      "description": "Linguagem R do zero para análise de dados: vetores, tipos, data frames, dplyr, tidyr, junções, ggplot2, intervalos e regressão, funções, purrr, testthat, Quarto e renv, com R rodando no navegador.",
      "inLanguage": ["pt-BR", "en"], "isAccessibleForFree": True, "educationalLevel": "Iniciante a intermediário", "coursePrerequisites": "Nenhum. Não precisa saber programar nem estatística.",
      "teaches": ["linguagem R", "data frames", "dplyr", "tidyr", "readr", "junções de tabelas", "ggplot2", "intervalo de confiança", "regressão linear", "purrr", "testthat", "Quarto", "renv", "relatório reproduzível"],
      "provider": PROV, "author": {"@type": "Person", "name": "Yury Cavalcante", "url": "https://yucavalcante.com/"},
      "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "Online", "courseWorkload": f"PT{HORAS}H"},
      "offers": {"@type": "Offer", "price": 0, "priceCurrency": "BRL", "category": "Free"},
      "syllabusSections": [{"@type": "Syllabus", "name": f"Mundo {m['numero']} · {S[m['numero'] - 1]['nome_pt']}", "description": m["tema"]["pt"]} for m in C["mundos"]]}
NM, NQ = len(C["mundos"]), len(C["ordem"])
saida = {}
# ---------- o jogo
lista = "\n".join(f'      <li><a href="aulas/{m["numero"]:02d}/">{e(S[m["numero"] - 1]["nome_pt"])}: {e(m["tema"]["pt"])}</a> ' + "; ".join(e(C["missoes"][i]["titulo"]["pt"]) for i in m["missoes"]) + "</li>" for m in C["mundos"])
saida["index.html"] = cabeca("", "", "Curso de R grátis: análise de dados · Peacock.r", "Aprenda R jogando: vetores, dplyr, tidyr, ggplot2, regressão, Quarto e mais, com R de verdade no navegador. Grátis, em português e inglês.", curso(URL), jogo=True) + f'''<body>
<a class="pular" href="#app">Pular para o conteúdo / Skip to content</a>
<header id="topo" class="topo"></header>
<main id="app" tabindex="-1">
  <div class="carregando">
    <h1>Peacock.r: curso gratuito de R para análise de dados</h1>
    <p>R é uma linguagem feita para trabalhar com dados. Com o Peacock, um pavão que marmoriza papel, você carrega arquivos bagunçados, arruma, desenha gráficos honestos e escreve um relatório que qualquer pessoa consegue refazer. São {NM} mundos, {NQ} missões, um projeto final e certificado gratuito, em português e inglês, sem instalar nada.</p>
    <p>Enchendo o tanque…</p>
    <ol>
{lista}
    </ol>
    <p><a href="ementa/">Ver a ementa completa</a></p>
  </div>
</main>
<noscript><p class="carregando">O jogo precisa de JavaScript. As <a href="aulas/">aulas para ler</a> funcionam sem ele.</p></noscript>
<script type="module" src="js/jogo/app.js"></script>
</body>
</html>
'''
# ---------- a ementa: o livro de amostras, com as doze folhas
def trecho(m):
    n = m["numero"]; w = S[n - 1]
    itens = "".join(f"<li>{d('span', C['missoes'][i]['titulo'])}</li>" for i in m["missoes"])
    return f'''<li class="trecho-em" id="mundo-{n}">
  <div class="te-arte">{img("../", f"cena-{n:02d}-pronto.webp", 620, 446)}</div>
  <article><h3>{vai(f"{n:02d}. " + w["nome_pt"], f"{n:02d}. " + w["nome"])}</h3>
    {duas("p", m["tema"]["pt"], m["tema"]["en"], "te-tema")}
    <ul class="te-missoes">{itens}</ul>
    <p class="te-sabe"><b>{vai("Você sai sabendo", "You'll be able to")}</b> {d("span", m["sabe"])}</p>
    <a class="te-aula" href="../aulas/{n:02d}/">{vai(f"Ler a aula de {w['nome_pt']}", f"Read the {w['nome']} lesson")}</a>
  </article></li>'''
partes = ""
for a in range(1, len(ATO) + 1):
    ms = [m for m in C["mundos"] if m["ato"] == a]; x = ATO[a - 1]
    if not ms: continue  # rascunho
    partes += f'<section class="parte" data-parte="{a}" aria-labelledby="parte-{a}"><h2 id="parte-{a}">{vai(f"Parte {a}", f"Part {a}")} <b>{vai(x[0], x[1])}</b></h2>{duas("p", x[2], x[3], "parte-frase")}<ol start="{ms[0]["numero"]}">{"".join(trecho(m) for m in ms)}</ol></section>'
gente = [("peacock", 1100, 714, "Peacock", "Peacock", "Pavão e marmorizador. Já abriu a cauda para o gráfico errado e nunca mais mostrou nada sem perguntar o que aquilo prova.", "A peacock and marbler. He once opened his tail for the wrong chart, and has never shown anything since without asking what it proves."),
 ("pavoa", 646, 700, "Dona Pavoa", "Dona Pavoa", "Dona do ateliê. Quer rodar o seu relatório no computador dela, do zero, antes de assinar embaixo.", "She owns the workshop. She wants to run your report on her own computer, from scratch, before signing it off."),
 ("galinhola", 700, 488, "Galinhola", "Galinhola", "Aprendiz com pressa. Copia, cola, erra e pergunta o que todo mundo tem vergonha de perguntar.", "An apprentice in a hurry. She copies, pastes, gets it wrong and asks what everyone is too shy to ask."),
 ("faisao", 860, 565, "Avô Faisão", "Grandpa Pheasant", "Anota tudo à mão há trinta anos. Os cadernos dele têm vírgula decimal, acento quebrado e “uns dez”.", "He has written everything by hand for thirty years. His notebooks have decimal commas, broken accents and “about ten”.")]
cast = "".join(f'<li>{img("../", f"{g[0]}.webp", g[1], g[2])}<div><h3>{vai(g[3], g[4])}</h3>{duas("p", g[5], g[6])}</div></li>' for g in gente)
# quem vem do Python: a mesma tarefa nas duas linguagens (GDD, fronteira com o Coral.py)
EQUIV = [("Guardar um valor", "Store a value", "preco = 12.5", "preco <- 12.5"),
 ("Primeiro item", "First item", "x[0]", "x[1]"),
 ("Valor que falta", "Missing value", "None, NaN, pd.NA", "NA"),
 ("Tabela", "Table", "pd.DataFrame", "tibble, data.frame"),
 ("Ler um CSV", "Read a CSV", 'pd.read_csv("vendas.csv")', 'read_csv("vendas.csv")'),
 ("Filtrar linhas", "Filter rows", 'df.query("folhas > 10")', "df |> filter(folhas > 10)"),
 ("Criar coluna", "Create a column", "df.assign(total=df.folhas * df.preco)", "df |> mutate(total = folhas * preco)"),
 ("Resumir por grupo", "Summarise by group", 'df.groupby("oficina").agg(media=("folhas", "mean"))', "df |> summarise(media = mean(folhas), .by = oficina)"),
 ("Juntar tabelas", "Join tables", 'a.merge(b, on="id", how="left")', 'a |> left_join(b, by = "id")'),
 ("Deixar comprida", "Make it long", "df.melt(...)", "pivot_longer(df, ...)"),
 ("Repetir para cada item", "Repeat for each item", "[f(x) for x in xs]", "map(xs, f)"),
 ("Testar", "Test", "pytest", "testthat"),
 ("Travar versões", "Lock versions", "uv, poetry", "renv")]
equiv = "".join(f"<tr><th scope='row'>{vai(a, b)}</th><td><code>{html.escape(c)}</code></td><td><code>{html.escape(e)}</code></td></tr>" for a, b, c, e in EQUIV)

perg = [("Preciso saber programar?", "Do I need to know how to program?", "Não. O curso começa em guardar um número num nome e explica cada palavra nova quando ela aparece. Se você já usa Python ou planilha, vai mais rápido no começo.", "No. The course starts with storing a number under a name and explains each new word as it comes up. If you already use Python or spreadsheets, the beginning goes faster."),
 ("Preciso saber estatística?", "Do I need to know statistics?", "Média basta. Intervalo de confiança e regressão aparecem no mundo 9, com calma e sem fórmula decorada. Para ir fundo, o Finch.stat é só disso.", "Averages are enough. Confidence intervals and regression come in world 9, slowly and with no formulas to memorise. To go deep, Finch.stat is all about it."),
 ("R ou Python?", "R or Python?", "Os dois servem. R nasceu para estatística e gráficos e aparece muito em pesquisa, saúde e setor público; Python é mais geral. O jogo mostra as equivalências, e quem fez o Sepia.lab reconhece metade do caminho.", "Both work. R was born for statistics and charts and shows up a lot in research, health and the public sector; Python is more general. The game shows the equivalents, and if you've done Sepia.lab you'll recognise half the way."),
 ("Preciso instalar ou pagar alguma coisa?", "Do I have to install or pay for anything?", "Não. O R roda no navegador e nada do que você escreve sai do aparelho. No mundo 11 você aprende a levar tudo para o RStudio, que também é gratuito.", "No. R runs in your browser and nothing you write leaves your device. In world 11 you learn to take it all to RStudio, which is also free."),
 ("Tem certificado?", "Is there a certificate?", f"Tem, gratuito, de {HORAS} horas, depois das {NQ} missões e do projeto final. É de conclusão de curso livre, e com a conta opcional ganha um código de verificação.", f"Yes, a free {HORAS}-hour one, after the {NQ} missions and the final project. It certifies completion of an open course, and with the optional account it gets a verification code.")]
bruto = lambda s: s
LINHAS = [("a", "Pouca gente comprou, e a média é baixa mesmo.", "Few people bought, so the average really is low.", "O menor pedido tem 8 folhas. Uma média nunca fica abaixo do menor valor, então 2,25 é impossível.", "The smallest order has 8 sheets. An average is never below the smallest value, so 2.25 is impossible."),
 ("b", "O R leu os números como categorias e fez a média das posições.", "R read the numbers as categories and averaged their positions.", "É isso! Os pedidos chegaram como `factor`, e o R usou 1, 3, 2 e 3, a posição de cada categoria. Nenhum erro, nenhum aviso. No mundo 2 você conserta esse código.", "That's it! The orders arrived as a `factor`, and R used 1, 3, 2 and 3, each category's position. No error, no warning. In world 2 you fix this code."),
 ("c", "O R tem um defeito e às vezes erra médias.", "R has a bug and sometimes gets averages wrong.", "A conta está certa para o que ele recebeu. O problema é o que ele recebeu, e olhar o tipo com `str()` mostra na hora.", "The sum is right for what it was given. The problem is what it was given, and looking at the type with `str()` shows it at once.")]
linhas = "".join(f'<label><input type="radio" name="linha" value="{v}">{vai(p, i)}</label>' for v, p, i, _, _ in LINHAS)
porques = "".join(f'<p data-porque="{v}" data-l="pt" hidden>{neg(p)}</p><p data-porque="{v}" data-l="en" lang="en" hidden>{neg(i)}</p>' for v, _, _, p, i in LINHAS)
saida["ementa/index.html"] = cabeca("../", "ementa/", "Ementa: R para análise de dados · Peacock.r", "Os 12 mundos do Peacock.r: vetores, tipos, data frames, dplyr, tidyr, junções, ggplot2, regressão, purrr, testthat, Quarto e renv.", curso(URL + "ementa/")) + topo("../") + f'''<section class="capa">
  <img class="capa-atelie" src="../img/atelie.webp" alt="" width="1920" height="730">
  <div class="capa-tx">
    <h1>{img("../", "logo.webp", 1591, 393, "capa-logo", "")}<span class="visualmente-oculto">Peacock.r: </span><span class="capa-h1">{vai("R para análise de dados, do zero", "R for data analysis, from scratch")}</span></h1>
    {duas("p", "Carregue. Arrume. Conte.", "Load it. Tidy it. Tell it.", "slogan")}
    {duas("p", "Em 12 mundos, você abre arquivos com vírgula trocada e acento quebrado, arruma a tabela, junta sem inventar dinheiro, desenha gráficos que não enganam e entrega um relatório que roda em outro computador.", "Across 12 worlds, you open files with swapped commas and broken accents, tidy the table, join without inventing money, draw charts that don't mislead and deliver a report that runs on another computer.", "lead")}
    <p class="acoes"><a class="btn tinta grande" href="../">{vai("Começar a jogar", "Start playing")}</a><a class="btn vazado" href="#livro">{vai("Ver os 12 mundos", "See the 12 worlds")}</a></p>
  </div>
  {img("../", "peacock-explica.webp", 1100, 714, "capa-bicho", "")}
</section>
<ul class="fatos"><li><b>{NQ}</b> {vai("missões", "missions")}</li><li><b>{HORAS} h</b> {vai("de curso", "of course")}</li><li><b>PT · EN</b> {vai("nos dois idiomas", "in both languages")}</li><li><b>R$ 0</b> {vai("com certificado", "certificate included")}</li></ul>
<section class="papel prova" aria-labelledby="prova-t">
  <h2 id="prova-t">{vai("Experimente: a média que encolheu", "Try it: the average that shrank")}</h2>
  {duas("p", "Quatro pedidos de papel: 12, 8, 30 e 8 folhas. A Galinhola pediu a média ao R, e ele respondeu **2,25**. O que aconteceu?", "Four paper orders: 12, 8, 30 and 8 sheets. Galinhola asked R for the average, and it answered **2.25**. What happened?")}
  <div data-prova><fieldset class="linhas"><legend class="visualmente-oculto">{vai("Escolha a explicação", "Choose the explanation")}</legend>{linhas}</fieldset><div class="porques" aria-live="polite">{duas("p", "Toque em uma resposta para ver o porquê.", "Tap an answer to see why.", "toque")}{porques}</div></div>
</section>
<div id="livro" class="livro-em">{partes}</div>
<section class="papel projeto-em"><div>
  <p class="kicker">{vai("Projeto final", "Final project")}</p><h2>{d("span", C["projeto"]["titulo"])}</h2>
  {duas("p", "Uma tabela de pinguins de verdade, do jeito que saiu do campo, e dez passos sem dica: importar, arrumar, juntar, desenhar, comparar e escrever a página que ajuda alguém a decidir.", "A real penguin table, as it came from the field, and ten steps with no hints: import, tidy, join, draw, compare and write the page that helps someone decide.")}
  {duas("p", "Com **75 pontos** e os passos essenciais certos, o certificado é seu.", "With **75 points** and the essential steps right, the certificate is yours.")}</div>
  {img("../", "selos/projeto.webp", 240, 240)}
</section>
<section class="turma" aria-labelledby="turma-t"><h2 id="turma-t">{vai("Quem trabalha no ateliê com você", "Who works in the workshop with you")}</h2><ul>{cast}</ul></section>
<section class="papel equiv"><h2>{vai("Já conhece Python?", "Already know Python?")}</h2>{duas("p", "A mesma tarefa nas duas linguagens. Duas armadilhas: em R a contagem começa em 1, e <code>x[-1]</code> tira o primeiro item em vez de pegar o último.", "The same task in both languages. Two traps: R counts from 1, and <code>x[-1]</code> drops the first item instead of taking the last.", f=bruto)}<div class="tab-rolagem" tabindex="0" role="region" aria-label="Python e R / Python and R"><table class="tab-papel"><thead><tr><th scope="col">{vai("Tarefa", "Task")}</th><th scope="col">Python (pandas)</th><th scope="col">R (tidyverse)</th></tr></thead><tbody>{equiv}</tbody></table></div></section>
<section class="papel perguntas"><h2>{vai("Perguntas antes de começar", "Questions before you start")}</h2>{"".join(f"<details><summary>{vai(q[0], q[1])}</summary>{duas('p', q[2], q[3], f=bruto)}</details>" for q in perg)}
  <p class="acoes"><a class="btn tinta grande" href="../">{vai("Começar pelo mundo 1", "Start with world 1")}</a></p></section>
''' + pe("../")

# ---------- aulas para ler
def pergunta(x):
    """A pergunta de revisão da missão, com as três respostas e a explicação fechada."""
    q = x["revisao"][0]
    return f'''<div class="aula-pergunta"><p class="ap-q">{d("span", q["enunciado"])}</p><ol type="A">{"".join(f"<li>{d('span', o['texto'])}</li>" for o in q["opcoes"])}</ol><details><summary>{vai("Pense antes de abrir a resposta", "Think before opening the answer")}</summary>{"".join(f"<p><strong>{'ABC'[k]}.</strong> {d('span', o['texto'])}</p>" for k, o in enumerate(q["opcoes"]) if o.get("certa"))}{d("div", q["explica"], "", rico)}</details></div>'''
def aula(m):
    n = m["numero"]; w = S[n - 1]; nome = w["nome_pt"]; corpo = ""
    for k, i in enumerate(m["missoes"], 1):
        x = C["missoes"][i]; q = x["quem"]
        termos = "".join(f'<dt>{d("span", t["t"])}</dt><dd>{d("span", t["d"])}</dd>' for t in x["termos"])
        corpo += f'''<section class="papel aula-parte" id="{i}">
  <p class="kicker">{vai(f"Parte {k} de {len(m['missoes'])}", f"Part {k} of {len(m['missoes'])}")}</p><h2>{d("span", x["titulo"])}</h2>
  <div class="fala"><img class="fala-ret" src="../../img/retrato-{q}.webp" alt="" width="200" height="200" loading="lazy"><div class="fala-papel"><p class="fala-quem">{vai(*QUEM[q])}</p>{d("div", x["abertura"], "", rico)}</div></div>
  {d("div", x["ideia"], "aula-ideia", rico)}
  {pergunta(x)}
  <div class="aula-termos"><h3>{vai("Palavras novas", "New words")}</h3><dl>{termos}</dl></div>
  <p class="aula-regra"><b>{vai("Para o caderno", "For the notebook")}</b> {d("span", x["regra"])}</p>
  <p><a class="btn vazado mini" href="../../#/missao/{i}">{vai("Praticar no jogo", "Practise in the game")}</a></p>
</section>'''
    ant = f'<a class="btn vazado" href="../{n-1:02d}/">{vai("‹ " + S[n-2]["nome_pt"], "‹ " + S[n-2]["nome"])}</a>' if n > 1 else ""
    prox = f'<a class="btn tinta" href="../{n+1:02d}/">{vai(S[n]["nome_pt"] + " ›", S[n]["nome"] + " ›")}</a>' if n < NM else f'<a class="btn tinta" href="../../">{vai("Começar a jogar", "Start playing")}</a>'
    u = f"aulas/{n:02d}/"
    ld = {"@context": "https://schema.org", "@type": "LearningResource", "name": f"{nome}: {m['tema']['pt']}", "url": URL + u, "inLanguage": ["pt-BR", "en"], "isAccessibleForFree": True, "learningResourceType": "Aula", "teaches": m["tema"]["pt"], "image": URL + "img/og.jpg",
          "isPartOf": {"@type": "Course", "name": "Peacock.r · Curso de análise de dados com R", "url": URL, "description": "Curso gratuito de linguagem R para análise de dados.", "provider": PROV}, "provider": PROV}
    tit = f"{nome}: {m['tema']['pt'].rstrip('.')} · Peacock.r"
    if len(tit) > 60: tit = f"{nome} · R para análise de dados · Peacock.r"
    desc = f"Aula grátis, {n} de 12: R para análise de dados. " + w["missao"]["pt"].replace("**", "")
    saida[u + "index.html"] = cabeca("../../", u, tit, desc[:155], ld, "article") + topo("../../", m["ato"]) + f'''<div class="pagina larga">
  <a class="voltar" href="../">{vai("‹ Todas as aulas", "‹ All lessons")}</a>
  <header class="aula-capa papel"><div><p class="kicker">{vai(f"Aula {n} de {NM}", f"Lesson {n} of {NM}")}</p><h1>{vai(nome, w["nome"])}</h1>{duas("p", m["tema"]["pt"], m["tema"]["en"], "lead")}{d("p", w["missao"])}</div>{img("../../", f"cena-{n:02d}-pronto.webp", 620, 446, "", "")}</header>
{corpo}
  <p class="acoes aula-nav">{ant}{prox}</p>
</div>''' + pe("../../")
for m in C["mundos"]: aula(m)
indice = "".join(f'<li><a href="{m["numero"]:02d}/">{img("../", f"cena-{m['numero']:02d}-pronto.webp", 620, 446)}<b>{m["numero"]}. {vai(S[m["numero"]-1]["nome_pt"], S[m["numero"]-1]["nome"])}</b>{duas("small", m["tema"]["pt"], m["tema"]["en"])}</a></li>' for m in C["mundos"])
saida["aulas/index.html"] = cabeca("../", "aulas/", "Aulas de R para ler · Peacock.r", "As 12 aulas do Peacock.r em texto: vetores, tipos, data frames, dplyr, tidyr, junções, ggplot2, regressão, purrr, testthat, Quarto e renv.",
    {"@context": "https://schema.org", "@type": "ItemList", "name": "Aulas do Peacock.r", "itemListElement": [{"@type": "ListItem", "position": m["numero"], "name": S[m["numero"]-1]["nome_pt"], "url": f"{URL}aulas/{m['numero']:02d}/"} for m in C["mundos"]]}) + topo("../") + f'''<div class="pagina larga"><header class="papel"><h1>{vai("O livro de receitas", "The recipe book")}</h1>{duas("p", "As mesmas lições do jogo, para ler com calma ou imprimir. A prática, com as tabelas, os gráficos e o R, fica no jogo.", "The same lessons as the game, to read at your own pace or print. The practice, with the tables, the charts and R, is in the game.", "lead")}<p class="acoes"><a class="btn tinta" href="../">{vai("Começar a jogar", "Start playing")}</a><a class="btn vazado" href="../ementa/">{vai("Ver a ementa", "See the syllabus")}</a></p></header>
<ol class="indice">{indice}</ol></div>''' + pe("../")
# ---------- 404 (caminhos absolutos: ela aparece em qualquer endereço)
B = "/peacock-r/"
saida["404.html"] = cabeca(B, "404.html", "Página não encontrada · Peacock.r", "Esta página não existe.", {"@context": "https://schema.org", "@type": "WebPage", "name": "404"}).replace('<link rel="canonical" href="' + URL + '404.html">', '<meta name="robots" content="noindex">') + topo(B) + f'''<div class="pagina"><section class="papel perdida">{img(B, "peacock-preocupa.webp", 1100, 714, "", "")}<div><p class="kicker">404</p><h1>{vai("Esta folha não está no livro", "This sheet isn't in the book")}</h1>{duas("p", "O endereço pode ter uma letra trocada. O Peacock já olhou nas quatro partes.", "The address may have one letter swapped. Peacock has checked all four parts.")}<p class="acoes"><a class="btn tinta" href="{B}">{vai("Voltar ao livro", "Back to the book")}</a><a class="btn vazado" href="{B}aulas/">{vai("Ver as aulas", "See the lessons")}</a></p></div></section></div>''' + pe(B)

errado = []
for cam, txt in saida.items():
    f = RAIZ / cam
    if "--conferir" in sys.argv:
        if not f.exists() or f.read_text(encoding="utf-8") != txt: errado.append(cam)
    else:
        f.parent.mkdir(parents=True, exist_ok=True); f.write_text(txt, encoding="utf-8")
if errado: sys.exit("fora de dia (rode python3 ferramentas/gerar_paginas.py): " + ", ".join(errado))
print(f"{len(saida)} páginas " + ("em dia" if "--conferir" in sys.argv else "geradas"))

"""Projeto final do Peacock.r: "A folha do pavão". Dez passos, 100 pontos, sem dica. Dados: penguins_raw, CC0, do próprio R."""
from conteudo import *

def dec(tema, dim, lab, pontos, ok, nao, essencial=False, contexto=None):
    e = {k: v for k, v in lab.items() if k != "enunciado"}
    d = {"tema": tema, "dimensao": dim, "enunciado": lab["enunciado"], "lab": e, "pontos": pontos, "porque_ok": ok, "porque_nao": nao}
    if essencial: d["essencial"] = True
    if contexto: d["contexto"] = contexto
    return d
def esc(tema, dim, enunciado, opcoes, essencial=False, contexto=None):
    d = {"tema": tema, "dimensao": dim, "enunciado": enunciado, "opcoes": [{"texto": t, "pontos": p, "porque": q} for t, p, q in opcoes]}
    if essencial: d["essencial"] = True
    if contexto: d["contexto"] = contexto
    return d
V = L("—", "—"); PV = [V, V]
BILHETE = nota(L("Da estação: “A balança quebrou e a nova demora. Medir a **nadadeira** com a régua é fácil e incomoda pouco a ave. Dá para estimar a **massa** pela nadadeira? Precisamos dela para calcular a dose de um remédio, e a veterinária aceita um erro de até **200 g**. Mandamos as 344 medidas cruas.”", "From the station: “The scale broke and the new one will take a while. Measuring the **flipper** with a ruler is easy and barely bothers the bird. Can we estimate **mass** from the flipper? We need it to work out the dose of a medicine, and the vet accepts an error of up to **200 g**. We're sending the 344 raw measurements.”"), L("A encomenda", "The commission"))
AVES = '''aves <- na.omit(data.frame(
  especie = sub(" .*", "", penguins_raw$Species),
  nadadeira = penguins_raw$`Flipper Length (mm)`,
  massa = penguins_raw$`Body Mass (g)`
))
rownames(aves) <- NULL'''
CRU = dados("penguins_raw", "penguins_raw[1:6, c('studyName', 'Species', 'Individual ID', 'Flipper Length (mm)', 'Body Mass (g)', 'Sex')]", legenda=L("As primeiras linhas, com 6 das 17 colunas", "The first rows, with 6 of the 17 columns"))

PROJETO = {
 "id": "projeto-final", "minimo": 75,
 "titulo": L("A folha do pavão", "The peacock's leaf"),
 "cenario": L("Uma estação na Antártica precisa decidir se troca a balança por uma régua. Você tem os dados crus e uma página para responder. Os dados são de verdade: `penguins_raw`, medidos por Kristen Gorman e colegas perto da Estação Palmer, de uso livre (CC0). A encomenda é inventada.", "A station in Antarctica must decide whether to swap the scale for a ruler. You have the raw data and one page to answer. The data are real: `penguins_raw`, measured by Kristen Gorman and colleagues near Palmer Station, free to use (CC0). The commission is made up."),
 "como": L("São dez passos, sem dica. Vale 100 pontos e passa com **75**.\n- Quatro passos são **essenciais**: limpar os dados, medir o erro do modelo, ler o resultado e revisar a página. Neles, só o acerto completo vale.\n- Dá para refazer quantas vezes quiser. Vale a melhor nota.\n- No fim, você leva o parecer por dimensão e a página pronta.", "There are ten steps and no hints. It's worth 100 points and the pass mark is **75**.\n- Four steps are **essential**: cleaning the data, measuring the model's error, reading the result and reviewing the page. On those, only a fully right answer counts.\n- You can redo it as many times as you like. Your best score counts.\n- At the end you get a verdict for each dimension and the finished page."),
 "entrega": L("""TÍTULO
A régua não substitui a balança para calcular a dose

RESPOSTA
Não use a nadadeira para dosar o remédio: em mais da metade das aves, o erro da estimativa passa de 200 g. Esperem a balança.

NÚMERO
Modelo massa ~ nadadeira + espécie, em 342 aves de três espécies.
Erro típico (desvio dos resíduos): 376 g.
Aves com erro de até 200 g: 44%. Em 90% delas, o erro fica abaixo de 610 g.
Dentro da mesma espécie, cada milímetro a mais corresponde, em média, a 41 g a mais (intervalo de 95%: 35 a 47).

GRÁFICOS
1. Massa por nadadeira, com cor e forma por espécie: mostra a relação.
2. Resíduos, com linhas em -200 g e +200 g: mostra o erro que importa para a dose.

LIMITES
Duas aves sem medida ficaram de fora.
60 etiquetas voltam em outro ano, e parte pode ser a mesma ave: as linhas podem não ser todas independentes, e os intervalos podem estar estreitos demais.
O erro foi medido nas mesmas aves do ajuste; em aves novas, tende a ser maior.
Três ilhas perto da Estação Palmer, de 2007 a 2009, na época de reprodução.

COMO REFAZER
Dados: penguins_raw (Gorman, Williams e Fraser, 2014; CC0), que vem com o R 4.5 ou mais novo.
Documento Quarto que roda do zero, com renv.lock na pasta.""", """TITLE
The ruler doesn't replace the scale for working out the dose

ANSWER
Don't use the flipper to dose the medicine: for more than half the birds, the estimate is off by more than 200 g. Wait for the scale.

NUMBER
Model mass ~ flipper + species, on 342 birds of three species.
Typical error (residual standard deviation): 376 g.
Birds with an error of up to 200 g: 44%. For 90% of them the error stays below 610 g.
Within the same species, each extra millimetre goes with 41 g more on average (95% interval: 35 to 47).

CHARTS
1. Mass by flipper, with colour and shape by species: shows the relation.
2. Residuals, with lines at -200 g and +200 g: shows the error that matters for the dose.

LIMITS
Two birds without measurements were left out.
60 labels come back in another year, and some may be the same bird: rows may not all be independent, and the intervals may be too narrow.
The error was measured on the same birds used for the fit; on new birds it tends to be larger.
Three islands near Palmer Station, from 2007 to 2009, in the breeding season.

HOW TO REDO IT
Data: penguins_raw (Gorman, Williams and Fraser, 2014; CC0), which ships with R 4.5 or newer.
A Quarto document that runs from scratch, with renv.lock in the folder."""),
 "decisoes": [
  esc(L("A pergunta", "The question"), "analise", L("Antes de abrir os dados, qual pergunta você anota?", "Before opening the data, which question do you write down?"),
    [(L("“Existe relação entre nadadeira e massa nos pinguins?”", "“Is there a relation between flipper and mass in penguins?”"), 0, L("Existe, e forte. E a estação continuaria sem saber o que fazer.", "There is, and a strong one. And the station still wouldn't know what to do.")),
     (L("“Com que erro a nadadeira estima a massa, e ele cabe em 200 g?”", "“How far off is mass estimated from the flipper, and does that fit in 200 g?”"), 5, L("Tem número, tem limite e leva a uma decisão.", "It has a number, a limit and leads to a decision.")),
     (L("“Como mostrar à estação que a régua pode substituir a balança?”", "“How do we show the station that measuring with a ruler can replace the broken scale?”"), 0, L("Já começa com a resposta que se quer achar.", "It starts with the answer you want to find."))], contexto=[BILHETE]),
  dec(L("Limpar as medidas", "Cleaning the measurements"), "limpeza", emR(L("De `penguins_raw`, monte `aves` com três colunas: `especie` (só a primeira palavra: Adelie, Chinstrap ou Gentoo), `nadadeira` e `massa`. Tire as aves sem medida", "From `penguins_raw`, build `aves` with three columns: `especie` (first word only: Adelie, Chinstrap or Gentoo), `nadadeira` and `massa`. Drop the birds with no measurement"), "limpar.R",
     'library(tidyverse)\n\n«# nomes com espaço vão entre crases: `Body Mass (g)`|# names with spaces go in backticks: `Body Mass (g)`»\naves <- penguins_raw\nglimpse(aves)', [
      caso(L("Três colunas, com os nomes pedidos", "Three columns, with the requested names"), 'setequal(names(aves), c("especie", "nadadeira", "massa"))'),
      caso(L("342 aves, nenhuma medida faltando", "342 birds, no missing measurement"), "nrow(aves) == 342 && !anyNA(aves$massa) && !anyNA(aves$nadadeira)"),
      caso(L("Três espécies com nome curto", "Three species with short names"), 'setequal(unique(as.character(aves$especie)), c("Adelie", "Chinstrap", "Gentoo"))'),
      caso(L("Os valores são os do arquivo", "The values are those in the file"), "sum(aves$massa) == sum(penguins_raw$`Body Mass (g)`, na.rm = TRUE) && sum(aves$nadadeira) == sum(penguins_raw$`Flipper Length (mm)`, na.rm = TRUE)")],
     'library(tidyverse)\n\naves <- penguins_raw |>\n  mutate(especie = str_extract(Species, "^[A-Za-z]+")) |>\n  select(especie, nadadeira = `Flipper Length (mm)`, massa = `Body Mass (g)`) |>\n  drop_na()\naves', V, PV), 15,
    L("Três colunas, 342 aves e a soma conferida com o arquivo original.", "Three columns, 342 birds and the total checked against the original file."), L("Um dos testes não passou. Uma saída: `mutate()` com `str_extract(Species, \"^[A-Za-z]+\")`, `select()` renomeando e `drop_na()`.", "One of the tests failed. One way: `mutate()` with `str_extract(Species, \"^[A-Za-z]+\")`, `select()` with renaming and `drop_na()`."), True, contexto=[CRU]),
  esc(L("A etiqueta que volta", "The label that comes back"), "limpeza", L("Você conta espécie com `Individual ID`: são **284** combinações em 344 linhas. As 60 que se repetem aparecem sempre em anos diferentes. O que você faz?", "You count species with `Individual ID`: there are **284** combinations in 344 rows. The 60 that repeat always show up in different years. What do you do?"),
    [(L("Uso `distinct()` para ficar com uma linha por etiqueta, já que são duplicatas de cadastro", "Use `distinct()` to keep one row per label, since they're duplicate records"), 0, L("Não são cópias: são medidas de outro ano, com outros valores. Apagar jogaria dado bom fora.", "They aren't copies: they're another year's measurements, with other values. Deleting them would throw away good data.")),
     (L("Mantenho as linhas e escrevo, nos limites, que elas podem não ser todas independentes", "Keep the rows and write, under limits, that they may not all be independent"), 10, L("Parte pode ser a mesma ave em outro ano; parte não é, porque 28 das 60 mudam de sexo ou de ilha. Sem como separar com segurança, avise: se houver aves repetidas, o intervalo está estreito demais.", "Some may be the same bird in another year; some aren't, because 28 of the 60 change sex or island. Since you can't tell them apart safely, say so: if birds do repeat, the interval is too narrow.")),
     (L("Não faço nada: 60 em 344 é pouco e a média não muda", "Do nothing: 60 in 344 is little and the mean doesn't change"), 0, L("É mais de uma linha em cada seis. E o que muda não é a média, é a incerteza.", "That's more than one row in six. And what changes isn't the mean, it's the uncertainty."))]),
  esc(L("Uma conferência que acusa", "A check that catches it"), "limpeza", L("No próximo ano chega um arquivo novo, e nele uma espécie vem escrita “gentoo”, em minúscula. Qual conferência no código **para** antes de o erro virar resultado?", "Next year a new file arrives, and in it one species is written “gentoo”, in lower case. Which check in the code **stops** before the mistake becomes a result?"),
    [(L("`stopifnot(nrow(aves) > 0)`", "`stopifnot(nrow(aves) > 0)`"), 0, L("Passaria: linhas não faltam, falta o nome certo.", "It would pass: there's no lack of rows, only of the right name.")),
     (L("`stopifnot(!anyNA(aves$especie))`", "`stopifnot(!anyNA(aves$especie))`"), 0, L("“gentoo” não é ausente. Passaria também.", "“gentoo” isn't missing. It would pass too.")),
     (L("`stopifnot(all(aves$especie %in% c(\"Adelie\", \"Chinstrap\", \"Gentoo\")))`", "`stopifnot(all(aves$especie %in% c(\"Adelie\", \"Chinstrap\", \"Gentoo\")))`"), 5, L("Declara o que é aceito. Qualquer grafia nova para o código na hora.", "It states what's accepted. Any new spelling stops the code at once."))]),
  dec(L("O primeiro gráfico", "The first chart"), "grafico", emR(L("Desenhe `massa` por `nadadeira`, com espécie em **cor e forma**, nomes de eixo com unidade e a fonte", "Draw `massa` by `nadadeira`, with species in **colour and shape**, axis names with units and the source"), "relacao.R",
     'library(tidyverse)\n\nggplot(aves, aes(x = nadadeira, y = massa)) +\n  geom_point()', [
      caso(L("Pontos, com nadadeira na horizontal e massa na vertical", "Points, with flipper across and mass up"), '"point" %in% .geoms(.ultimo) && .mapa(.ultimo, "x") == "nadadeira" && .mapa(.ultimo, "y") == "massa"'),
      caso(L("A espécie está na cor e na forma", "Species is in both colour and shape"), '.mapa(.ultimo, "colour") == "especie" && .mapa(.ultimo, "shape") == "especie"'),
      caso(L("Os dois eixos dizem a unidade: mm e g", "Both axes state the unit: mm and g"), 'isTRUE(grepl("mm|mil[ií]metro|millimet", .rotulos(.ultimo)$x)) && isTRUE(grepl("(^|[^a-z])k?g([^a-z]|$)|gram", tolower(.rotulos(.ultimo)$y)))'),
      caso(L("A fonte está no `caption`", "The source is in the `caption`"), 'isTRUE(nchar(.rotulos(.ultimo)$caption) > 5)')],
     'library(tidyverse)\n\nggplot(aves, aes(x = nadadeira, y = massa, colour = especie, shape = especie)) +\n  geom_point() +\n  labs(\n    x = "«Nadadeira (mm)|Flipper (mm)»",\n    y = "«Massa (g)|Mass (g)»",\n    caption = "«Fonte: penguins_raw, Gorman e colegas, CC0|Source: penguins_raw, Gorman and colleagues, CC0»"\n  )', V, PV, antes=AVES, mostra=["aves"]), 10,
    L("Quem não separa as cores lê as formas, e quem recebe a folha solta sabe as unidades e a origem.", "Whoever can't tell the colours reads the shapes, and whoever gets the loose sheet knows the units and the origin."), L("Um dos testes não passou. Confira `colour` e `shape` em `aes()`, e `x`, `y` e `caption` em `labs()`.", "One of the tests failed. Check `colour` and `shape` in `aes()`, and `x`, `y` and `caption` in `labs()`.")),
  dec(L("O tamanho do erro", "The size of the error"), "analise", emR(L("Ajuste `modelo`, com `massa` em função de `nadadeira` e `especie`, **somadas, sem interação** (`+`). Depois guarde em `cabe` a **proporção** de aves cujo erro, para mais ou para menos, é de até 200 g", "Fit `modelo`, with `massa` as a function of `nadadeira` and `especie`, **added, with no interaction** (`+`). Then store in `cabe` the **proportion** of birds whose error, either way, is up to 200 g"), "erro.R",
     'modelo <- lm(massa ~ nadadeira, data = aves)\ncabe <- mean(resid(modelo) <= 200)\ncabe', [
      caso(L("O modelo leva em conta a espécie", "The model takes species into account"), 'isTRUE(abs(sigma(modelo) - 375.535) < .01)'),
      caso(L("`cabe` conta erros para os dois lados", "`cabe` counts errors in both directions"), "isTRUE(abs(cabe - .4356725) < 1e-4)")],
     'modelo <- lm(massa ~ nadadeira + especie, data = aves)\ncabe <- mean(abs(resid(modelo)) <= 200)\ncabe', V, PV, antes=AVES, mostra=["aves"]), 15,
    L("Só 44% das aves ficam dentro de 200 g. É esse número, e não o R², que responde à estação.", "Only 44% of the birds fall within 200 g. That number, not R², is what answers the station."), L("Falta `+ especie` na fórmula, ou o erro para menos entrou na conta como acerto. Use `abs(resid(modelo)) <= 200`.", "Either `+ especie` is missing from the formula, or errors on the low side counted as hits. Use `abs(resid(modelo)) <= 200`."), True),
  esc(L("Ler o resultado", "Reading the result"), "analise", L("A nadadeira e a espécie explicam 78% da variação da massa (R² = 0,78), com p < 0,001. E só 44% das aves ficam dentro de 200 g. O que você responde à estação?", "Flipper and species explain 78% of the variation in mass (R² = 0.78), with p < 0.001. And only 44% of the birds fall within 200 g. What do you tell the station?"),
    [(L("“Pode usar a régua: a relação é forte e altamente significativa”", "“Go ahead with the ruler: the relation is strong and highly significant”"), 0, L("Forte no conjunto, frouxa para cada ave. A dose é de cada ave.", "Strong for the whole, loose for each bird. The dose is for each bird.")),
     (L("“Não serve para nada: melhor nem medir a nadadeira”", "“It's useless: don't even bother measuring the flipper”"), 0, L("Serve para estimar a massa média de um grupo. Não serve para esta dose.", "It's useful for estimating a group's average mass. It isn't for this dose.")),
     (L("“Para a dose, não: em mais da metade das aves o erro passa de 200 g”", "“Not for the dose: for more than half the birds the error exceeds 200 g”"), 10, L("Responde à pergunta feita, com o limite que a veterinária deu.", "It answers the question asked, with the limit the vet gave."))], True),
  esc(L("O segundo gráfico", "The second chart"), "grafico", L("O primeiro gráfico mostra a relação. Qual segundo gráfico tem **outra função** e ajuda a decidir?", "The first chart shows the relation. Which second chart does **another job** and helps the decision?"),
    [(L("Barras com a massa média de cada espécie, com o eixo começando em 3000 g para destacar a diferença", "Bars with each species' mean mass, with the axis starting at 3000 g to highlight the difference"), 0, L("Eixo de barra cortado, e a pergunta não é sobre médias.", "A cut bar axis, and the question isn't about means.")),
     (L("O erro de cada ave por espécie, em pontos, com linhas em −200 g e +200 g", "Each bird's error by species, as points, with lines at −200 g and +200 g"), 10, L("Mostra de uma olhada quantas aves ficam fora da faixa que a veterinária aceita.", "It shows at a glance how many birds fall outside the band the vet accepts.")),
     (L("O mesmo gráfico de pontos, agora com a reta de cada espécie e a faixa do intervalo da média", "The same scatter, now with each species' line and the confidence band for the mean"), 0, L("A faixa é da **média**, estreita e tranquilizadora. Cada ave se espalha muito além dela.", "The band is for the **mean**, narrow and reassuring. Individual birds spread far beyond it."))]),
  dec(L("Revisar a página", "Reviewing the page"), "entrega", cacar(L("A Galinhola escreveu a página. Marque as **três** linhas que não se sustentam", "Galinhola wrote the page. Mark the **three** lines that don't hold up"), "pagina.txt", """
«Não use a nadadeira para dosar: em 56% das aves o erro passa de 200 g.|Don't use the flipper for dosing: in 56% of birds the error exceeds 200 g.»
«Modelo com nadadeira e espécie, em 342 aves; erro típico de 376 g.|Model with flipper and species, on 342 birds; typical error of 376 g.»
«Em aves novas, o erro será exatamente o mesmo.|On new birds, the error will be exactly the same.»
«Aumentar a nadadeira em 1 mm faz a ave engordar 41 g.|Lengthening the flipper by 1 mm makes the bird gain 41 g.»
«Duas aves sem medida ficaram de fora.|Two birds without measurements were left out.»
«Há 60 etiquetas repetidas em outro ano, e isso pode estreitar os intervalos.|60 labels repeat in another year, which may make the intervals too narrow.»
«Está provado que as 342 linhas são 342 aves diferentes.|It's proven that the 342 rows are 342 different birds.»
""", ["exatamente o mesmo", "engordar", "342 aves diferentes"], V, PV), 10,
    L("O erro medido nas aves do próprio ajuste é otimista. A inclinação compara aves, não faz ninguém engordar. E a página se contradizia sobre as etiquetas repetidas.", "Error measured on the birds used for the fit is optimistic. The slope compares birds, it doesn't make any of them gain weight. And the page contradicted itself about the repeated labels."), L("Procure uma promessa sobre aves novas, uma causa que ninguém testou e uma linha que contradiz a vizinha.", "Look for a promise about new birds, a cause nobody tested and a line that contradicts its neighbour."), True),
  esc(L("Para outra pessoa refazer", "So someone else can redo it"), "entrega", L("O que vai na pasta que você entrega?", "What goes in the folder you deliver?"),
    [(L("O PDF final, os dois gráficos em alta resolução e a tabela limpa em Excel", "The final PDF, both charts in high resolution and the clean table in Excel"), 0, L("Bom para ler. Não dá para conferir como a tabela ficou limpa.", "Good for reading. There's no way to check how the table got clean.")),
     (L("O dado original, o `.qmd` que roda do zero, o `renv.lock` e um LEIA-ME com versão do R e licença", "The original data, the `.qmd` that runs from scratch, `renv.lock` and a README with R version and licence"), 10, L("Outra pessoa chega ao mesmo número, ou acha o erro.", "Someone else reaches the same number, or finds the mistake.")),
     (L("O código, o `.RData` com tudo o que estava na memória, a lista dos pacotes usados e as figuras já prontas", "The code, the `.RData` with everything that was in memory, a list of the packages used and the finished figures"), 0, L("O `.RData` esconde o que o código não cria, e lista sem versão não refaz o ambiente.", "The `.RData` hides what the code doesn't create, and a list without versions doesn't rebuild the environment."))]),
 ],
}
assert sum(d.get("pontos") or max(o["pontos"] for o in d["opcoes"]) for d in PROJETO["decisoes"]) == 100
assert {k: sum(d.get("pontos") or max(o["pontos"] for o in d["opcoes"]) for d in PROJETO["decisoes"] if d["dimensao"] == k) for k in ("limpeza", "analise", "grafico", "entrega")} == {"limpeza": 30, "analise": 30, "grafico": 20, "entrega": 20}

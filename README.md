# Peacock.r

**Carregue. Arrume. Conte.** · *Load it. Tidy it. Tell it.*

Jogo gratuito e bilíngue (PT/EN) para aprender a **linguagem R** e análise de dados do zero: vetores e tipos, data frames, importação com readr, dplyr, tidyr, junções, ggplot2, intervalo de confiança e regressão, funções, purrr e testes, Quarto, renv e um relatório que outra pessoa consegue refazer. É o 49º jogo da [Code Fauna](https://yucavalcante.com/code-fauna/).

- Jogar: https://yucavalcante.com/peacock-r/
- Ementa: https://yucavalcante.com/peacock-r/ementa/
- Aulas para ler, sem JavaScript: https://yucavalcante.com/peacock-r/aulas/

## O que tem

- 12 mundos, 36 missões, um caso novo em cada uma e um projeto final com nota. Cerca de 16 horas.
- **R de verdade no navegador** ([webR](https://docs.r-wasm.org/webr/latest/), R 4.6), servido por este repositório, sem instalar nada.
- **Prever a corrente**: quantas linhas e colunas sobram depois de cada `|>`, com a tabela de cada passo à vista.
- **Bancada**: mude um argumento, rode e compare as tentativas.
- **Oficina livre**: um tanque de marmorizar papel que exporta o desenho em R, e uma mesa de R sem nota.
- Certificado, revisão espaçada, "Já sei um pouco" e conta opcional.

## Os pacotes de bolso

O webR baixa os pacotes do CRAN de outro site, e um tidyverse inteiro passa de 30 MB. Para o jogo abrir rápido e não depender de terceiros, as partes de dplyr, tidyr, readr, stringr, forcats, lubridate, purrr, broom, testthat e ggplot2 que o curso usa foram reescritas em R puro (`r/pacotes.R` e `r/graficos.R`). `python3 ferramentas/conferir_codigo.py --real` roda todo o código do curso nas duas versões e compara linhas, colunas, tipos e valores com os pacotes oficiais. O que o jogo não cobre está dito na tela "Fontes e limites".

O projeto final usa `penguins_raw`, medido por Kristen Gorman e colegas perto da Estação Palmer (CC0), que vem com o R. O Ateliê Ocelo, as pessoas e as vendas são inventados.

## Como mexer

Site estático, sem etapa de build. Para abrir: `python3 -m http.server 8765` na raiz.

| Onde | O quê |
| --- | --- |
| `ferramentas/ato1.py` a `ato4.py`, `projeto_final.py` | missões e projeto, nos dois idiomas |
| `ferramentas/glossario.txt` | tradução dos nomes que aparecem no código |
| `ferramentas/gerar_conteudo.py`, `gerar_paginas.py` | escrevem `conteudo/jogo.json`, a página do jogo, a ementa e as aulas |
| `ferramentas/cache_r.json` | saída do R para cada tabela e gráfico do conteúdo; código novo precisa do R 4.5 ou mais novo no computador |
| `ferramentas/arte/` | desenha cenas, personagens e peças em papel marmorizado |
| `r/` | os pacotes de bolso, o preparo de cada execução e o webR |
| `js/jogo/quadros.js`, `bancada.js`, `grafico.js`, `tanque.js` | tabelas, código, gráficos e o tanque |

## Testes

```sh
python3 ferramentas/gerar_conteudo.py --conferir && python3 ferramentas/gerar_paginas.py --conferir
python3 ferramentas/conferir_respostas.py
python3 ferramentas/conferir_codigo.py --real   # precisa de R com tidyverse, broom e testthat
mkdir -p code-fauna/js && echo "// vazio" > code-fauna/js/medicao.js
npm install --no-save playwright axe-core && python3 -m http.server 8765 &
node testes/esquema.mjs && node testes/webr.mjs && node testes/jogo.mjs && node testes/conta.mjs && node testes/nuvem.mjs && node testes/aparelhos.mjs && node testes/acessibilidade.mjs
```

## Licenças

Código sob AGPL-3.0 (`LICENSE`); conteúdo educacional e arte sob CC BY-NC-SA 4.0 (`LICENSE-CONTEUDO`). O webR em `r/webr/` é distribuído sem alterações sob a GPL-3.0, com partes em MIT e outras licenças (`r/webr/LICENCAS.md`); o código-fonte está em https://github.com/r-wasm/webr. Fontes tipográficas sob SIL OFL (`fontes/`). Nome e logo seguem a política de marca da Code Fauna.

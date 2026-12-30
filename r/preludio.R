# Peacock.r: o corredor. Recebe o código da pessoa, roda expressão por expressão num ambiente novo, junta tabelas, textos, gráficos,
# avisos e erros na ordem em que aparecem e confere os casos do exercício. O mesmo arquivo roda no navegador (webR) e no R do computador.
options(stringsAsFactors = FALSE, warn = 1, width = 78, digits = 7, scipen = 0, cli.unicode = TRUE)
.PACOTES$tidyverse <- paste(unlist(.PACOTES[c("dplyr", "tidyr", "tibble", "readr", "stringr", "lubridate", "forcats", "purrr", "ggplot2")]), collapse = " ")
.REAL <- FALSE   # TRUE quando ferramentas/conferir_codigo.py usa os pacotes de verdade
for (.m in list(c("print", "tbl_df"), c("[", "tbl_df"), c("$", "tbl_df"))) if (!nzchar(Sys.getenv("PCK_REAL"))) registerS3method(.m[1], .m[2], .P[[paste(.m, collapse = ".")]], envir = baseenv())
if (!nzchar(Sys.getenv("PCK_REAL"))) registerS3method("+", "gg", .P$soma, envir = baseenv())
.json <- function(x) {
  if (is.null(x)) return("null"); if (inherits(x, "cru")) return(unclass(x)); if (is.list(x)) { if (!is.null(names(x))) return(paste0("{", paste0(.jtx(names(x)), ":", vapply(x, .json, ""), collapse = ","), "}")); return(paste0("[", paste(vapply(x, .json, ""), collapse = ","), "]")) }
  v <- if (is.character(x)) { r <- .jtx(x); r[is.na(x)] <- "null"; r } else if (is.logical(x)) { r <- ifelse(x, "true", "false"); r[is.na(x)] <- "null"; r } else { r <- vapply(as.numeric(x), function(z) if (is.finite(z)) format(z, digits = 7, scientific = FALSE, trim = TRUE, drop0trailing = TRUE) else "null", ""); r }
  if (length(v) == 1 && !inherits(x, "AsIs")) v else paste0("[", paste(v, collapse = ","), "]")
}
.jtx <- function(s) { s <- enc2utf8(as.character(s)); s <- gsub("\\", "\\\\", s, fixed = TRUE); s <- gsub("\"", "\\\"", s, fixed = TRUE); s <- gsub("\n", "\\n", s, fixed = TRUE); s <- gsub("\t", "\\t", s, fixed = TRUE); s <- gsub("[[:cntrl:]]", "", s); paste0("\"", s, "\"") }
.vetor <- function(v) structure(paste0("[", paste(v, collapse = ","), "]"), class = "cru")
.tab <- function(x, n = getOption("pck.n", 8L)) { g <- if (.REAL) dplyr::group_vars(x) else attr(x, "grupos"); d <- unclass(x); k <- min(n, nrow(x)); list(t = "tabela", linhas = nrow(x), grupos = if (length(g)) .vetor(.jtx(g)), nomes = .vetor(.jtx(names(x))), tipos = .vetor(.jtx(vapply(d, .P$siglas, ""))), dados = .vetor(vapply(seq_len(k), function(i) paste0("[", paste(vapply(d, function(v) { z <- .P$celulas(v[seq_len(k)])[i]; if (is.na(z)) "null" else .jtx(z) }, ""), collapse = ","), "]"), ""))) }
.spec <- function(p) if (inherits(p, "ggplot")) .P$desenha(p)
.VERBOS <- "filter select rename relocate mutate summarise summarize group_by ungroup arrange count distinct slice_head slice_tail slice_max slice_min left_join right_join inner_join full_join semi_join anti_join pivot_longer pivot_wider drop_na replace_na fill complete separate separate_wider_delim unite add_count"
# desfaz a corrente de |> em passos: a tabela depois de cada verbo
.passos <- function(e, env) { l <- list(); while (is.call(e) && length(e) > 1 && is.name(e[[1]])) { f <- as.character(e[[1]]); if (f %in% c("<-", "=")) { e <- e[[3]]; next }; if (!f %in% strsplit(.VERBOS, " ")[[1]]) break; curto <- e; curto[[2]] <- NULL; l <- c(list(list(e = e, rot = paste(deparse(as.call(as.list(e)[-2]), width.cutoff = 60), collapse = " "))), l); e <- e[[2]] }
  if (length(l) < 2) return(NULL); r <- list(list(rot = paste(deparse(e), collapse = " "), v = eval(e, env))); if (!is.data.frame(r[[1]]$v)) return(NULL); ant <- r[[1]]$v; for (z in l) { c1 <- z$e; c1[[2]] <- as.name(".ant"); e2 <- new.env(parent = env); e2$.ant <- ant; ant <- suppressMessages(suppressWarnings(eval(c1, e2))); if (!is.data.frame(ant)) break; r <- c(r, list(list(rot = z$rot, v = ant))) }; lapply(r, function(z) list(rot = z$rot, tab = .tab(z$v, 5L))) }
.anexa <- function(u, nome) { if (.REAL) { if (nome == "tidyverse") for (p in setdiff(names(.PACOTES), c("tidyverse", "broom", "testthat"))) .anexa(u, p) else { suppressWarnings(suppressPackageStartupMessages(base::library(nome, character.only = TRUE, quietly = TRUE))); e <- u$.pac; for (f in getNamespaceExports(nome)) assign(f, getExportedValue(nome, f), e) }; return(invisible()) }; ns <- strsplit(.PACOTES[[nome]], " ")[[1]]; for (f in ns) assign(f, .P[[f]], u$.pac) }
.ambiente <- function() {
  pac <- new.env(parent = globalenv()); u <- new.env(parent = pac); assign(".pac", pac, u)
  lib <- function(package, ...) { n <- as.character(substitute(package)); if (is.null(.PACOTES[[n]])) { if (n %in% c("stats", "utils", "graphics", "grDevices", "methods", "base", "datasets")) return(invisible(n)); stop(sprintf("there is no package called \u2018%s\u2019", n), call. = FALSE) }; .anexa(u, n); invisible(n) }
  pac$library <- lib; pac$require <- function(package, ...) { eval(call("lib", substitute(package))); invisible(TRUE) }; pac$suppressPackageStartupMessages <- function(expr) invisible(expr); pac$setwd <- function(dir) { stop("cannot change working directory", call. = FALSE) }; pac$quit <- pac$q <- function(...) stop("quit() is not available here.", call. = FALSE)
  if (!.REAL) pac$`::` <- function(pkg, name) { p <- as.character(substitute(pkg)); f <- as.character(substitute(name)); if (!is.null(.PACOTES[[p]])) { if (!f %in% strsplit(.PACOTES[[p]], " ")[[1]]) stop(sprintf("'%s' is not an exported object from 'namespace:%s'", f, p), call. = FALSE); .P[[f]] } else getExportedValue(p, f) }
  pac$`?` <- pac$help <- function(...) stop("the help pages are not available here", call. = FALSE); pac$plot <- pac$hist <- pac$barplot <- pac$boxplot <- pac$pie <- function(...) stop("base graphics are not available here", call. = FALSE); pac$Sys.sleep <- function(...) invisible(NULL); pac$View <- function(x, ...) x; pac$install.packages <- function(...) message("The packages are already installed here."); u
}
.limpo <- function(s) gsub("(\"(?:\\\\.|[^\"\\\\])*\"|'(?:\\\\.|[^'\\\\])*')|#[^\n]*", "\\1", s, perl = TRUE) # sem os comentários, que não contam na conferência
# o mesmo código com outros dados: resposta escrita à mão não acompanha
.troca <- function(cod, novo, env) { e <- new.env(parent = env); r <- eval(parse(text = sub("c[(][^)]*[)]", novo, cod)), e); list(e = e, r = r) }
.linha <- function(srcs, i) if (length(srcs) >= i) as.integer(srcs[[i]][1]) else NA
.erro <- function(e, linha) { m <- conditionMessage(e); p <- e$parent; while (!is.null(p)) { m <- paste0(m, "\n", conditionMessage(p)); p <- p$parent }; list(t = "erro", msg = m, linha = linha) }
.executa <- function(codigo, u, mostra = TRUE, passos = FALSE) {
  sai <- list(); poe <- function(x) if (length(sai) < 40) sai[[length(sai) + 1]] <<- x; ex <- tryCatch(parse(text = codigo, keep.source = TRUE), error = function(e) e)
  if (inherits(ex, "error")) { m <- conditionMessage(ex); l <- suppressWarnings(as.integer(sub("^<text>:(\\d+):.*", "\\1", strsplit(m, "\n")[[1]][1]))); return(list(sai = list(list(t = "erro", sintaxe = TRUE, msg = sub("^<text>:\\d+:\\d+: ", "", strsplit(m, "\n")[[1]][1]), linha = l)), erro = TRUE)) }
  srcs <- attr(ex, "srcref"); ultimo <- NULL; assign(".codigo", .limpo(codigo), u); assign(".avisos", character(), u); assign(".mensagens", character(), u)
  for (i in seq_along(ex)) {
    tc <- textConnection(NULL, "w", local = TRUE, encoding = "UTF-8"); sink(tc); aberto <- TRUE; fecha <- function() if (aberto) { aberto <<- FALSE; sink(); tx <- textConnectionValue(tc); close(tc); if (length(tx)) { if (length(tx) > 60) tx <- c(tx[1:60], "\u2026"); poe(list(t = "texto", txt = paste(tx, collapse = "\n"))) } }
    avisos <- list(); guarda <- function(tipo) function(w) { m <- sub("\n$", "", conditionMessage(w)); if (tipo == "aviso") u$.avisos <- c(u$.avisos, m) else u$.mensagens <- c(u$.mensagens, m); avisos[[length(avisos) + 1]] <<- list(t = tipo, msg = m); invokeRestart(if (tipo == "aviso") "muffleWarning" else "muffleMessage") }
    r <- tryCatch(withCallingHandlers({ v <- withVisible(eval(ex[[i]], u)); ultimo <- v$value; assign(".ultimo", v$value, u); if (mostra && v$visible) { x <- v$value; if (is.data.frame(x) && !inherits(x, "anova")) { fecha(); poe(.tab(x)) } else if (inherits(x, "ggplot")) { if (!.REAL) { s <- .spec(x); fecha(); poe(list(t = "grafico", spec = s)) } } else if (is.function(x)) cat("<function>\n") else print(x) }; NULL }, warning = guarda("aviso"), message = guarda("mensagem")), error = function(e) .erro(e, .linha(srcs, i)), interrupt = function(e) list(t = "erro", msg = "interrupt", linha = .linha(srcs, i)))
    fecha(); for (a in avisos) poe(a); if (!is.null(r)) { poe(r); return(list(sai = sai, erro = TRUE)) }
  }
  ps <- if (passos && length(ex)) tryCatch(.passos(ex[[length(ex)]], u), error = function(e) NULL); list(sai = sai, erro = FALSE, passos = ps)
}
# as peças que os testes usam: funcionam com o ggplot de bolso e com o de verdade
.geoms <- function(p) if (inherits(p$layers, "list") || !is.null(tryCatch(p$layers, error = function(e) NULL))) vapply(p$layers, function(l) if (!is.null(l$constructor)) sub("^geom_", "", sub("^.*::", "", as.character(l$constructor[[1]])[length(as.character(l$constructor[[1]]))])) else tolower(sub("^Geom", "", class(l$geom)[1])), "", USE.NAMES = FALSE) else vapply(p$camadas, `[[`, "", "geom")
.mapa <- function(p, a) { v <- c(list(p$mapping), if (.REAL) lapply(p$layers, `[[`, "mapping") else lapply(p$camadas, `[[`, "mapping")); for (m in v) { z <- m[[a]]; if (!is.null(z)) return(gsub("\\s+", " ", paste(if (inherits(z, "quosure")) rlang::as_label(z) else deparse(z), collapse = ""))) }; "" }
.rotulos <- function(p) if (.REAL) as.list(p$labels) else p$rot
.tem <- function(x) { n <- function(s) gsub("\\s+", "", gsub("'", "\"", s)); grepl(n(x), n(.GlobalEnv$.cod), fixed = TRUE) }
.igual <- function(a, b) isTRUE(all.equal(as.data.frame(.nu(a)), as.data.frame(.nu(b)), check.attributes = FALSE)) && identical(names(a), names(b)); .nu <- function(x) { if (.REAL) x <- dplyr::ungroup(x) else attr(x, "grupos") <- NULL; x }
.arquivos <- function() { d <- file.path(tempdir(), "projeto"); setwd(tempdir()); unlink(d, recursive = TRUE); if (!dir.exists(d)) dir.create(d); setwd(d) }
.rodar <- function(codigo, casos = list(), antes = "", semente = 1) {
  .arquivos(); u <- .ambiente(); set.seed(semente); if (nzchar(antes)) { suppressMessages(suppressWarnings(eval(parse(text = antes, encoding = "UTF-8"), u))) }; r <- .executa(codigo, u, TRUE, TRUE)
  cs <- lapply(casos, function(cc) { .arquivos(); v <- .ambiente(); set.seed(semente); suppressMessages(suppressWarnings(eval(parse(text = if (is.null(cc$antes)) antes else cc$antes, encoding = "UTF-8"), v))); assign(".cod", .limpo(codigo), globalenv()); z <- .executa(codigo, v, FALSE); if (z$erro) { e <- z$sai[[length(z$sai)]]; return(list(ok = FALSE, erro = e)) }; t0 <- tryCatch(withCallingHandlers(eval(parse(text = cc$teste, encoding = "UTF-8"), v), warning = function(w) invokeRestart("muffleWarning"), message = function(m) invokeRestart("muffleMessage")), error = function(e) conditionMessage(e)); if (isTRUE(t0)) list(ok = TRUE) else list(ok = FALSE, falta = if (is.character(t0)) t0) })
  list(sai = r$sai, erro = r$erro, passos = r$passos, casos = cs, ok = length(cs) > 0 && all(vapply(cs, `[[`, NA, "ok")))
}

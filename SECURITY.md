# Segurança

Encontrou uma falha? Não abra uma issue pública. Use **Security → Report a vulnerability** neste repositório (aviso privado).

## O que o jogo faz para se proteger

- **Conta a partir da segunda missão.** Sem conta, o progresso fica só no navegador (`peacock-r:v1`) e nada de login é carregado. Com conta (Supabase, PKCE), cada pessoa só lê e grava a própria linha em `progresso_r` (RLS). O jogo nunca grava antes de conseguir ler o que já estava na conta.
- **O código da pessoa não sai do aparelho.** O R roda em um worker, no próprio navegador, com limite de 12 segundos por execução.
- **O R vem deste repositório** (`r/webr/`), em versão fixa. O jogo não instala pacotes nem fala com o CRAN.
- **Certificado conferido no servidor**: o código `CF-PCK-…` exige as 36 missões e o projeto final (mínimo 37).
- **Métricas anônimas**: só eventos, nunca o que a pessoa digita. Dá para desligar; Do Not Track e Global Privacy Control são respeitados.
- **Content Security Policy** em todas as páginas, sem script ou estilo inline. A do jogo permite `wasm-unsafe-eval`, que o WebAssembly do R exige; `eval` de JavaScript continua proibido.
- **Biblioteca de login versionada** e conferida por SHA-256 no CI.
- **CI só de leitura**, com o teste de segurança comum da Code Fauna.

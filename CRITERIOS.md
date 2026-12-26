# Critérios de aceite (escritos antes da implementação)

Estado atual: não existe software; o Shazam (shazamio) instala no Python 3.15 e o monitor de áudio do sistema é capturável.

- AC-001: com uma música conhecida tocando no PC (qualquer programa), um clique mostra título e artista.
- AC-002: o som captado é o da saída do PC, nunca o do microfone.
- AC-003: sem som, o app avisa que não há nada tocando e não consulta nenhum serviço externo.
- AC-004: se o Shazam não reconhecer e houver chave de IA, a IA ouve o trecho e o letras.mus.br é consultado; o resultado aparece marcado como palpite.
- AC-005: sem chave de IA, o app funciona e diz que a IA está desligada.
- AC-006: falha de rede ou de serviço vira mensagem legível; o app continua utilizável.
- AC-007: o servidor só atende o próprio PC e recusa pedidos vindos de outros sites.
- AC-008: o áudio não é gravado em disco.

## Uso no Genshin Impact

- AC-009: no modo jogo o app escuta em ciclos e notifica só quando a música muda.
- AC-010: no modo jogo nenhum áudio é enviado à IA.

## Windows

- AC-011: no Windows, `abrir.bat` prepara o ambiente e abre o app.
- AC-012: no Windows, o app capta a saída de som padrão (loopback), não o microfone.

## Cache

- AC-013: a página de download e o app abrem com `?t=<horário>` no endereço, sem recarregar em laço.

## Executáveis e página

- AC-014: a página baixa um executável (não um zip) para Windows e para Linux, sempre da última versão.
- AC-015: o executável abre sem Python instalado e consegue falar com o Shazam.
- AC-016: a página tem visual de site de produto, feita com HTML, CSS e JS puros, e funciona em tela estreita.

## Aplicativo de desktop (substitui a interface em localhost; AC-007 e AC-013 do app deixam de valer)

- AC-017: o app é instalável no Windows e no Linux e aparece no menu de aplicativos.
- AC-018: abre em janela própria, sem servidor localhost nem navegador.
- AC-019: fechar a janela mantém o app em segundo plano; "Sair" encerra.
- AC-020: a interface lembra um player de música e todo controle tem função.
- AC-021: há tema rosa claro e escuro, e a escolha é lembrada.

## macOS e IA opcional

- AC-022: o botão se chama "IA (opcional)" e explica que o app funciona sem chave.
- AC-023: há .dmg para macOS 13+ (Apple Silicon e Intel) que abre e fala com o Shazam.
- AC-024: no macOS o app capta o som do sistema; sem permissão, explica como liberar.

## Site

- AC-025: o site apresenta o produto: como funciona, segundo plano, modo jogo, IA opcional passo a passo, serviços usados e instalação.
- AC-026: três temas rosados, cada um em claro e escuro, com a escolha lembrada; visual próprio, sem artes de terceiros.

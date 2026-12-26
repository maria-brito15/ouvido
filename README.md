# Ouvido

[Português](README.md) · [English](README.en.md)

**[Baixar](https://maria-brito15.github.io/ouvido/)**

Um "Shazam" para o PC: identifica a música que está saindo do computador (navegador, player, jogo, vídeo), sem usar o microfone.

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-WASAPI-0078D4)
![Linux](https://img.shields.io/badge/Linux-PipeWire%20%7C%20PulseAudio-FCC624?logo=linux&logoColor=black)
![Gemini](https://img.shields.io/badge/IA-Gemini-8E75B2?logo=googlegemini&logoColor=white)

![Tela do Ouvido mostrando uma música identificada](docs/tela.png)

## Sumário

- [Funcionalidades](#funcionalidades)
- [Tecnologias](#tecnologias)
- [Como executar](#como-executar)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Decisões de implementação](#decisões-de-implementação)
- [Privacidade](#privacidade)
- [Limitações](#limitações)

## Funcionalidades

- Escuta a saída de som padrão, de qualquer programa
- Reconhece a faixa pelo Shazam, com álbum, capa e link
- Plano B opcional: o Gemini ouve o trecho e o letras.mus.br é consultado (marcado como palpite)
- Avisa quando não há nada tocando, sem consultar serviços externos
- Histórico da sessão
- Modo jogo: escuta sozinho e notifica quando a música muda (pensado para descobrir a música de cada área no Genshin Impact)
- Interface no navegador ou só no terminal

## Tecnologias

| Camada | Escolha |
|---|---|
| Linguagem | Python 3 (servidor HTTP da biblioteca padrão) |
| Captura de áudio | `parec` no Linux, WASAPI loopback (`PyAudioWPatch`) no Windows |
| Reconhecimento | `shazamio` (API não oficial do Shazam) |
| IA | Gemini, via REST |
| Web scraping | índice de busca do letras.mus.br |
| Interface | HTML, CSS e JavaScript puros |
| Testes | `unittest` |

## Como executar

### Executável

Baixe pela [página](https://maria-brito15.github.io/ouvido/) o `Ouvido.exe` (Windows) ou o `ouvido-linux`. No Linux, rode `chmod +x ouvido-linux` antes. O `.env` fica ao lado do executável.

A partir do código-fonte:

### Windows

1. Instale o [Python](https://www.python.org/downloads/) 3.11 ou mais novo.
2. Baixe o projeto e extraia.
3. Dê dois cliques em `abrir.bat`.

### Linux

Precisa de PipeWire ou PulseAudio, `parec` e Python 3.

```bash
git clone https://github.com/maria-brito15/ouvido.git
cd ouvido
./abrir.sh              # cria o ambiente na primeira vez e abre no navegador
./abrir.sh --terminal   # só no terminal
./instalar-atalho.sh    # cria o atalho no menu
```

Para ligar a IA (opcional), crie uma chave no [Google AI Studio](https://aistudio.google.com/apikey), copie `.env.exemplo` para `.env` e preencha `GEMINI_API_KEY`.

Testes, depois de rodar o `./abrir.sh` uma vez:

```bash
.venv/bin/python -m unittest
```

## Estrutura do projeto

```
ouvido.py          captura, reconhecimento, plano B e servidor local
index.html         interface
test_ouvido.py     testes
docs/              página de download (GitHub Pages)
.github/workflows/ testes automáticos
abrir.bat          abre no Windows
abrir.sh           prepara o ambiente e abre o app
instalar-atalho.sh atalho no menu de aplicativos
CRITERIOS.md       critérios de aceite
```

## Decisões de implementação

- **Gemini como IA:** a API do Claude não aceita áudio como entrada.
- **Interface no navegador:** dispensa instalar o Tkinter ou um framework de desktop.
- **Tentativas progressivas:** consulta o Shazam aos 6, 11, 18, 27 e 36 segundos, para responder cedo quando dá.
- **Servidor só local:** confere o cabeçalho `Host` e exige um cabeçalho próprio, para outros sites não mandarem o app escutar.
- **Endereço com horário (`?t=`):** a página de download e o app abrem com um carimbo de tempo, para o navegador não mostrar uma versão antiga.
- **Testes no GitHub Actions:** rodam em Windows e Linux a cada envio; a captura de som em si não é testada lá.
- **Áudio só na memória:** nada é gravado em disco.

## Privacidade

O som captado é **tudo** que sai do PC, inclusive chamadas. No modo jogo, ele escuta em ciclos e o áudio não vai para a IA. O Shazam recebe uma impressão sonora. Com a IA ligada, o Gemini recebe o áudio em si.

## Limitações

- No Windows a captura ainda não foi testada em um PC com som.
- Só escuta a saída de som padrão.
- Shazam e letras.mus.br podem mudar e quebrar sem aviso.
- Música autoral, ao vivo, cover ou instrumental pode não ser identificada.
- O Gemini raramente sabe o nome de música instrumental; quem acerta é o Shazam.

---

Desenvolvido por [Maria Brito](https://mariabdev.netlify.app/)

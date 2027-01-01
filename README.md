# Ouvido

[Português](README.md) · [English](README.en.md)

**[Baixar](https://maria-brito15.github.io/ouvido/)**

Aplicativo de desktop, em forma de player de música, que identifica o que está tocando no computador sem usar o microfone.

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Qt](https://img.shields.io/badge/Qt-PySide6-41CD52?logo=qt&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-WASAPI-0078D4)
![macOS](https://img.shields.io/badge/macOS-13%2B-000000?logo=apple&logoColor=white)
![Linux](https://img.shields.io/badge/Linux-PipeWire%20%7C%20PulseAudio-FCC624?logo=linux&logoColor=black)
![Gemini](https://img.shields.io/badge/IA-Gemini-8E75B2?logo=googlegemini&logoColor=white)

![Tela do Ouvido](docs/tela.png)

## Sumário

- [Funcionalidades](#funcionalidades)
- [Tecnologias](#tecnologias)
- [Como executar](#como-executar)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Decisões de implementação](#decisões-de-implementação)
- [Privacidade](#privacidade)
- [Limitações](#limitações)

## Funcionalidades

- Player com disco que gira, capa, barra de tempo e playlist da sessão
- Tema rosa em modo claro e escuro
- Fica na bandeja do sistema ao fechar a janela
- Modo jogo: escuta em ciclos e notifica quando a música muda
- Plano B opcional: o Gemini dá um palpite e o letras.mus.br é consultado
- Uma cópia só: abrir de novo mostra a janela

## Tecnologias

| Camada | Escolha |
|---|---|
| Linguagem | Python 3 |
| Interface | Qt (PySide6) |
| Captura de áudio | `parec` no Linux, WASAPI loopback (`PyAudioWPatch`) no Windows, ScreenCaptureKit (Swift) no macOS |
| Reconhecimento | `shazamio` (API não oficial do Shazam) |
| IA | Gemini, via REST |
| Web scraping | índice de busca do letras.mus.br |
| Empacotamento | PyInstaller, Inno Setup, fpm |
| Testes | `unittest` e GitHub Actions |

## Como executar

Instale pela [página de download](https://maria-brito15.github.io/ouvido/): `Ouvido-Instalar.exe` no Windows, `ouvido.rpm` ou `ouvido.deb` no Linux, `.dmg` no macOS 13+ (Apple Silicon ou Intel).

A partir do código-fonte:

```bash
git clone https://github.com/maria-brito15/ouvido.git
cd ouvido
./abrir.sh      # no Windows: abrir.bat
.venv/bin/python -m unittest
```

Para ligar a IA, crie uma chave no [Google AI Studio](https://aistudio.google.com/apikey) e cole no botão **IA (opcional)**.

## Estrutura do projeto

```
app.py          interface, bandeja e modo jogo
ouvido.py       captura, reconhecimento e plano B
test_*.py       testes
empacotar/      instalador do Windows e pacotes do Linux
mac/            ajudante em Swift que captura o som no macOS
docs/           página de download (GitHub Pages)
CRITERIOS.md    critérios de aceite
```

## Decisões de implementação

- **App nativo:** sem servidor local nem navegador.
- **Qt:** uma biblioteca só para janela, bandeja e notificação nos dois sistemas.
- **Texto puro:** nomes vindos da internet nunca são interpretados como HTML.
- **Gemini como IA:** a API do Claude não aceita áudio como entrada.
- **Áudio só na memória:** nada é gravado em disco.

## Privacidade

O som captado é **tudo** que sai do PC, inclusive chamadas. O Shazam recebe uma impressão sonora. Com a IA ligada, o Gemini recebe o áudio. No modo jogo, o áudio não vai para a IA. A chave fica em um arquivo na pasta de configuração do usuário.

## Limitações

- Os instaladores não são assinados (certificados são pagos), então Windows e macOS mostram avisos de segurança. A [página de download](https://maria-brito15.github.io/ouvido/#seguranca) explica.
- A captura no Windows e no macOS ainda não foi testada em um computador com som.
- No macOS é preciso permitir a Gravação de Tela e Áudio do Sistema; como o app não é assinado, a permissão pode ser pedida de novo a cada versão.
- No GNOME, o ícone na bandeja precisa da extensão AppIndicator.
- Não atualiza sozinho: para atualizar, instale a versão nova.
- O Gemini raramente sabe o nome de música instrumental.
- Shazam e letras.mus.br podem mudar e quebrar sem aviso.

---

Desenvolvido por [Duda P. Brito](https://dudabrito.netlify.app/)

Se esta ferramenta te ajudou, [me paga um café no Ko-fi](https://ko-fi.com/dudapbrt) ☕

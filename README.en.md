# Ouvido

[Português](README.md) · [English](README.en.md)

**[Download](https://maria-brito15.github.io/ouvido/)**

A "Shazam" for the PC: identifies the music coming out of your computer (browser, player, game, video), without using the microphone. The interface is in Portuguese.

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-WASAPI-0078D4)
![Linux](https://img.shields.io/badge/Linux-PipeWire%20%7C%20PulseAudio-FCC624?logo=linux&logoColor=black)
![Gemini](https://img.shields.io/badge/IA-Gemini-8E75B2?logo=googlegemini&logoColor=white)

![Ouvido screen showing an identified song](docs/tela.png)

## Contents

- [Features](#features)
- [Tech stack](#tech-stack)
- [How to run](#how-to-run)
- [Project structure](#project-structure)
- [Implementation decisions](#implementation-decisions)
- [Privacy](#privacy)
- [Limitations](#limitations)

## Features

- Listens to the default audio output, from any program
- Recognizes the track with Shazam, with album, cover and link
- Optional fallback: Gemini listens to the clip and letras.mus.br is searched (labelled as a guess)
- Says when nothing is playing, without calling external services
- Session history
- Game mode: listens on its own and notifies when the music changes (made for finding each area's music in Genshin Impact)
- Browser interface or terminal only

## Tech stack

| Layer | Choice |
|---|---|
| Language | Python 3 (standard library HTTP server) |
| Audio capture | `parec` on Linux, WASAPI loopback (`PyAudioWPatch`) on Windows |
| Recognition | `shazamio` (unofficial Shazam API) |
| AI | Gemini, over REST |
| Web scraping | letras.mus.br search index |
| Interface | Plain HTML, CSS and JavaScript |
| Tests | `unittest` |

## How to run

### Executable

Download `Ouvido.exe` (Windows) or `ouvido-linux` from the [page](https://maria-brito15.github.io/ouvido/). On Linux, run `chmod +x ouvido-linux` first. The `.env` file goes next to the executable.

From source:

### Windows

1. Install [Python](https://www.python.org/downloads/) 3.11 or newer.
2. Download the project and extract it.
3. Double-click `abrir.bat`.

### Linux

Requires PipeWire or PulseAudio, `parec` and Python 3.

```bash
git clone https://github.com/maria-brito15/ouvido.git
cd ouvido
./abrir.sh              # sets up on first run and opens in the browser
./abrir.sh --terminal   # terminal only
./instalar-atalho.sh    # adds a menu shortcut
```

To enable AI (optional), create a key in [Google AI Studio](https://aistudio.google.com/apikey), copy `.env.exemplo` to `.env` and set `GEMINI_API_KEY`.

Tests, after running `./abrir.sh` once:

```bash
.venv/bin/python -m unittest
```

## Project structure

```
ouvido.py          capture, recognition, fallback and local server
index.html         interface
test_ouvido.py     tests
docs/              download page (GitHub Pages)
.github/workflows/ automated tests
abrir.bat          opens on Windows
abrir.sh           sets up the environment and opens the app
instalar-atalho.sh application menu shortcut
CRITERIOS.md       acceptance criteria (in Portuguese)
```

## Implementation decisions

- **Gemini as the AI:** the Claude API does not accept audio input.
- **Browser interface:** no need to install Tkinter or a desktop framework.
- **Progressive attempts:** Shazam is queried at 6, 11, 18, 27 and 36 seconds, to answer early when possible.
- **Local-only server:** checks the `Host` header and requires a custom header, so other websites cannot make the app listen.
- **Timestamped address (`?t=`):** the download page and the app open with a timestamp, so the browser does not show an old version.
- **GitHub Actions tests:** run on Windows and Linux on every push; audio capture itself is not tested there.
- **Audio in memory only:** nothing is written to disk.

## Privacy

The captured sound is **everything** the PC plays, including calls. In game mode it listens in cycles and no audio goes to the AI. Shazam receives an audio fingerprint. With AI on, Gemini receives the audio itself.

## Limitations

- On Windows, capture has not been tested yet on a PC with sound.
- Only listens to the default output.
- Shazam and letras.mus.br may change and break without notice.
- Original, live, cover or instrumental music may not be identified.
- Gemini rarely knows the name of instrumental music; Shazam is what gets it right.

---

Developed by [Maria Brito](https://mariabdev.netlify.app/)

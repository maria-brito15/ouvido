# Ouvido

[Português](README.md) · [English](README.en.md)

**[Download](https://maria-brito15.github.io/ouvido/)**

A desktop app, shaped like a music player, that identifies what is playing on your computer without using the microphone. The interface is in Portuguese.

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Qt](https://img.shields.io/badge/Qt-PySide6-41CD52?logo=qt&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-WASAPI-0078D4)
![macOS](https://img.shields.io/badge/macOS-13%2B-000000?logo=apple&logoColor=white)
![Linux](https://img.shields.io/badge/Linux-PipeWire%20%7C%20PulseAudio-FCC624?logo=linux&logoColor=black)
![Gemini](https://img.shields.io/badge/IA-Gemini-8E75B2?logo=googlegemini&logoColor=white)

![Ouvido screen](docs/tela.png)

## Contents

- [Features](#features)
- [Tech stack](#tech-stack)
- [How to run](#how-to-run)
- [Project structure](#project-structure)
- [Implementation decisions](#implementation-decisions)
- [Privacy](#privacy)
- [Limitations](#limitations)

## Features

- Player with spinning disc, cover art, time bar and session playlist
- Pink theme in light and dark mode
- Stays in the system tray when the window is closed
- Game mode: listens in cycles and notifies when the music changes
- Optional fallback: Gemini guesses and letras.mus.br is searched
- Single instance: opening again shows the window

## Tech stack

| Layer | Choice |
|---|---|
| Language | Python 3 |
| Interface | Qt (PySide6) |
| Audio capture | `parec` on Linux, WASAPI loopback (`PyAudioWPatch`) on Windows, ScreenCaptureKit (Swift) on macOS |
| Recognition | `shazamio` (unofficial Shazam API) |
| AI | Gemini, over REST |
| Web scraping | letras.mus.br search index |
| Packaging | PyInstaller, Inno Setup, fpm |
| Tests | `unittest` and GitHub Actions |

## How to run

Install from the [download page](https://maria-brito15.github.io/ouvido/): `Ouvido-Instalar.exe` on Windows, `ouvido.rpm` or `ouvido.deb` on Linux, `.dmg` on macOS 13+ (Apple Silicon or Intel).

From source:

```bash
git clone https://github.com/maria-brito15/ouvido.git
cd ouvido
./abrir.sh      # on Windows: abrir.bat
.venv/bin/python -m unittest
```

To enable AI, create a key in [Google AI Studio](https://aistudio.google.com/apikey) and paste it through the **IA (opcional)** button.

## Project structure

```
app.py          interface, tray and game mode
ouvido.py       capture, recognition and fallback
test_*.py       tests
empacotar/      Windows installer and Linux packages
mac/            Swift helper that captures sound on macOS
docs/           download page (GitHub Pages)
CRITERIOS.md    acceptance criteria
```

## Implementation decisions

- **Native app:** no local server, no browser.
- **Qt:** one library for window, tray and notifications on both systems.
- **Plain text:** names from the internet are never rendered as HTML.
- **Gemini as the AI:** the Claude API does not accept audio input.
- **Audio in memory only:** nothing is written to disk.

## Privacy

The captured sound is **everything** the PC plays, including calls. Shazam receives an audio fingerprint. With AI on, Gemini receives the audio. In game mode no audio goes to the AI. The key is stored in a file in the user configuration folder.

## Limitations

- Installers are not code-signed (certificates are paid), so Windows and macOS show security warnings. The [download page](https://maria-brito15.github.io/ouvido/#seguranca) explains why.
- Capture on Windows and macOS has not been tested on a computer with sound yet.
- macOS requires the Screen & System Audio Recording permission; since the app is unsigned, it may be asked again for each version.
- On GNOME, the tray icon needs the AppIndicator extension.
- No auto-update: install the new version to update.
- Gemini rarely knows the name of instrumental music.
- Shazam and letras.mus.br may change and break without notice.

---

Developed by [Duda P. Brito](https://dudabrito.netlify.app/)

If this tool helped you, [buy me a coffee on Ko-fi](https://ko-fi.com/dudapbrt) ☕

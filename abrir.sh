#!/usr/bin/env bash
# Prepara o ambiente na primeira vez e abre o Ouvido.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
command -v parec >/dev/null || { echo "Falta o 'parec' (pacote pulseaudio-utils)."; exit 1; }
if ! .venv/bin/python -c "import shazamio, PySide6" 2>/dev/null; then
  python3 -m venv .venv
  .venv/bin/pip install -q -r requirements.txt
fi
exec .venv/bin/python app.py "$@"

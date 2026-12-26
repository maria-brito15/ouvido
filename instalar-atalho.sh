#!/usr/bin/env bash
# Cria o atalho "Ouvido" no menu de aplicativos.
set -euo pipefail
pasta="$(dirname "$(readlink -f "$0")")"
destino="$HOME/.local/share/applications"
mkdir -p "$destino"
cat > "$destino/ouvido.desktop" <<FIM
[Desktop Entry]
Type=Application
Name=Ouvido
Comment=Identifica a música que está tocando no PC
Exec="$pasta/abrir.sh"
Icon=audio-x-generic
Terminal=true
Categories=AudioVideo;Audio;
FIM
echo "Atalho criado em $destino/ouvido.desktop"

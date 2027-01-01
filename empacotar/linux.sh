#!/usr/bin/env bash
# Monta os pacotes .rpm e .deb a partir de dist/ouvido. Uso: linux.sh VERSAO
set -euo pipefail
raiz=$(mktemp -d)
mkdir -p "$raiz"/{opt,usr/bin,usr/share/applications,usr/share/icons/hicolor/256x256/apps} saida
cp -a dist/ouvido "$raiz/opt/ouvido"
ln -s /opt/ouvido/ouvido "$raiz/usr/bin/ouvido"
cp empacotar/ouvido.desktop "$raiz/usr/share/applications/"
cp recursos/ouvido.png "$raiz/usr/share/icons/hicolor/256x256/apps/"
comum=(-s dir -n ouvido -v "$1" -C "$raiz" --depends pulseaudio-utils
       --maintainer "Duda P. Brito" --url https://github.com/maria-brito15/ouvido
       --description "Identifica a musica que esta tocando no PC")
fpm "${comum[@]}" -t rpm --rpm-rpmbuild-define "_build_id_links none" -p saida/ouvido.rpm .
fpm "${comum[@]}" -t deb -p saida/ouvido.deb .

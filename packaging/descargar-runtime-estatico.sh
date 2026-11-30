#!/usr/bin/env bash
# Obtiene el runtime x86_64 estático oficial de AppImage y verifica su hash.
set -euo pipefail
DESTINO="${1:?Indica el archivo de salida}"
URL=https://github.com/AppImage/type2-runtime/releases/download/continuous/runtime-x86_64
SHA256=617aa77314d57c8b8e4fae9c3f0b35af7b30d5529cb69e98f64f92510ed98a46
[[ ! -e "$DESTINO" ]] || { echo "El archivo de salida ya existe: $DESTINO" >&2; exit 1; }
mkdir -p "$(dirname -- "$DESTINO")"
curl -fL --retry 2 "$URL" -o "$DESTINO"
printf '%s  %s\n' "$SHA256" "$DESTINO" | sha256sum -c -
chmod 755 "$DESTINO"
if readelf -d "$DESTINO" | grep -q '(NEEDED)'; then
    echo 'El runtime descargado depende de bibliotecas dinámicas; no se utilizará.' >&2
    rm -f -- "$DESTINO"
    exit 1
fi

#!/usr/bin/env bash
# Runtime AppImage tipo 2, enlazado dinámicamente con las bibliotecas del sistema.
set -euo pipefail
DESTINO="${1:?Indica el archivo de salida}"
COMMIT=fedfad51acc2860b2916a1eef32ba4a500ff31ef
TMP_RUNTIME="$(mktemp -d)"
trap 'rm -rf "$TMP_RUNTIME"' EXIT
printf 'Descargando fuentes del runtime y squashfuse…\n'
git clone -q https://github.com/AppImage/type2-runtime.git "$TMP_RUNTIME/runtime"
git -C "$TMP_RUNTIME/runtime" checkout -q "$COMMIT"
curl -fsSL https://github.com/vasi/squashfuse/archive/0.5.2.tar.gz -o "$TMP_RUNTIME/squashfuse.tar.gz"
printf '%s  %s\n' db0238c5981dabbd80ee09ae15387f390091668ca060a7bc38047912491443d3 "$TMP_RUNTIME/squashfuse.tar.gz" | sha256sum -c -
tar xf "$TMP_RUNTIME/squashfuse.tar.gz" -C "$TMP_RUNTIME"
PREFIX="$TMP_RUNTIME/install"
(cd "$TMP_RUNTIME/squashfuse-0.5.2" && ./autogen.sh && ./configure --disable-shared --enable-static --prefix="$PREFIX" && make -j"$(nproc)" && make install)
cp "$TMP_RUNTIME/squashfuse-0.5.2/fuseprivate.h" "$PREFIX/include/squashfuse/"
(cd "$TMP_RUNTIME/runtime/src/runtime" && clang -std=gnu99 -Os -D_FILE_OFFSET_BITS=64 '-DGIT_COMMIT="fedfad5-dynamic"' -T data_sections.ld -ffunction-sections -fdata-sections -Wl,--gc-sections -I"$PREFIX/include" $(pkg-config --cflags fuse3) runtime.c -L"$PREFIX/lib" -lsquashfuse_ll -lsquashfuse -lfuse3 -lzstd -lz -llzma -llzo2 -llz4 -o "$DESTINO")
readelf -d "$DESTINO" | grep -q 'Shared library: \[libfuse3.so'
sha256sum "$DESTINO"

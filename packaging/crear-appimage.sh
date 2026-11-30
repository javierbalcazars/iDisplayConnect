#!/usr/bin/env bash
# Construye el AppImage a partir de las fuentes y entradas fijadas.
set -euo pipefail
RAIZ="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
APPIMAGETOOL="${APPIMAGETOOL:?Indica la ruta al AppRun de appimagetool extraído}"
RUNTIME="${RUNTIME:?Indica la ruta al runtime x86_64 verificado}"
PILLOW_WHEEL="${PILLOW_WHEEL:?Indica la ruta al wheel Pillow 13.0.0 cp314 x86_64}"
SALIDA="${1:-$RAIZ/iDisplayConnect-candidato-x86_64.AppImage}"
APPIMAGETOOL_SHA256=ed4ce84f0d9caff66f50bcca6ff6f35aae54ce8135408b3fa33abfc3cb384eb0
[[ ! -e "$SALIDA" ]] || { echo "El archivo de salida ya existe: $SALIDA" >&2; exit 1; }
[[ -x "$APPIMAGETOOL" ]] || { echo 'appimagetool no existe o no es ejecutable.' >&2; exit 1; }
printf '%s  %s\n' "$APPIMAGETOOL_SHA256" "$APPIMAGETOOL" | sha256sum -c -
readelf -d "$RUNTIME" | grep -q 'Shared library: \[libfuse3.so' || { echo 'Se requiere el runtime enlazado dinámicamente con libfuse3.' >&2; exit 1; }
if ldd "$RUNTIME" | grep -q 'not found'; then
    echo 'El runtime tiene dependencias dinámicas ausentes en este sistema.' >&2
    ldd "$RUNTIME" >&2
    exit 1
fi
sha256sum "$RUNTIME"
printf '%s  %s\n' e91c2b1cbeae768c98752e67e717e283d68dae45717b41f2d91eaee648e37b7d "$PILLOW_WHEEL" | sha256sum -c -
[[ -f "$RAIZ/hashi/python/hashi_host.py" ]] || { echo 'Falta HASHI: git submodule update --init' >&2; exit 1; }
(cd "$RAIZ" && sha256sum -c packaging/hashi-sha256.txt)
TMP_BUILD="$(mktemp -d)"
trap 'rm -rf "$TMP_BUILD"' EXIT
APPDIR="$TMP_BUILD/AppDir"
DATOS="$APPDIR/usr/share/idisplayconnect"
mkdir -p "$DATOS/hashi/python" "$DATOS/kwin-helper/build" "$DATOS/licencias"
mkdir -p "$APPDIR/usr/share/metainfo"
mkdir -p "$APPDIR/usr/share/applications"
make -C "$RAIZ/kwin-helper" BUILD_DIR="$TMP_BUILD/helper" >/dev/null
cp "$RAIZ"/{interfaz.py,pantalla.py,dock.py,accesos.py,diagnostico.py,README.md,PRUEBAS.md,CHANGELOG.md,THIRD_PARTY.md,LICENSE} "$DATOS/"
cp "$RAIZ"/hashi/python/hashi_*.py "$DATOS/hashi/python/"
cp "$RAIZ/hashi"/LICENSE-{MIT,APACHE} "$DATOS/hashi/"
cp "$TMP_BUILD/helper/tandem-kwin-helper" "$DATOS/kwin-helper/build/"
cp "$RAIZ/kwin-helper/LICENSE" "$DATOS/kwin-helper/"
cp "$RAIZ/licencias/LGPL-2.1-or-later.txt" "$DATOS/licencias/"
cp "$RAIZ/packaging/runtime-LICENSE" "$DATOS/licencias/runtime-LICENSE"
cp "$RAIZ"/packaging/*-LICENSE.txt "$DATOS/licencias/"
cp "$RAIZ/packaging/musl-COPYRIGHT.txt" "$DATOS/licencias/"
cp "$RAIZ/packaging/README.md" "$DATOS/licencias/CONSTRUCCION.md"
cp "$RAIZ/packaging/idisplayconnect.appdata.xml" "$APPDIR/usr/share/metainfo/io.github.javierbalcazars.idisplayconnect.appdata.xml"
cp "$RAIZ/packaging/io.github.javierbalcazars.idisplayconnect.desktop" "$APPDIR/"
cp "$RAIZ/packaging/io.github.javierbalcazars.idisplayconnect.desktop" "$APPDIR/usr/share/applications/"
appstreamcli validate "$APPDIR/usr/share/metainfo/io.github.javierbalcazars.idisplayconnect.appdata.xml"
desktop-file-validate "$APPDIR/io.github.javierbalcazars.idisplayconnect.desktop"
desktop-file-validate "$APPDIR/usr/share/applications/io.github.javierbalcazars.idisplayconnect.desktop"
mkdir -p "$DATOS/python"
python3 - "$PILLOW_WHEEL" "$DATOS/python" <<'PYWHEEL'
import pathlib, sys, zipfile
with zipfile.ZipFile(sys.argv[1]) as wheel:
    root = pathlib.Path(sys.argv[2]).resolve()
    for item in wheel.infolist():
        target = (root / item.filename).resolve()
        if not target.is_relative_to(root):
            raise ValueError('Ruta insegura dentro del wheel')
    wheel.extractall(root)
PYWHEEL
cp "$RAIZ/idisplayconnect.png" "$APPDIR/idisplayconnect.png"
cat > "$APPDIR/AppRun" <<'RUN'
#!/bin/sh
DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
export PYTHONPATH="$DIR/usr/share/idisplayconnect/python${PYTHONPATH:+:$PYTHONPATH}"
export IDISPLAY_APPIMAGE=1
if [ ! -x /usr/bin/python3 ]; then
    MENSAJE='No se encontró /usr/bin/python3. Este AppImage requiere Python 3.14; consulta el README de iDisplayConnect.'
    printf '%s\n' "$MENSAJE" >&2
    if command -v kdialog >/dev/null 2>&1; then kdialog --title iDisplayConnect --error "$MENSAJE"; fi
    exit 1
fi
/usr/bin/python3 "$DIR/usr/share/idisplayconnect/diagnostico.py" || exit 1
exec /usr/bin/python3 "$DIR/usr/share/idisplayconnect/interfaz.py" "$@"
RUN
chmod +x "$APPDIR/AppRun"
chmod -R a+rX "$APPDIR"
ARCH=x86_64 "$APPIMAGETOOL" --runtime-file "$RUNTIME" "$APPDIR" "$SALIDA"
printf '\nCandidato creado: %s\n' "$SALIDA"
sha256sum "$SALIDA"

# La limpieza solo afecta los AppImages de iDisplayConnect en el directorio
# de salida y se realiza después de que la construcción haya terminado bien.
DIR_SALIDA="$(cd -- "$(dirname -- "$SALIDA")" && pwd)"
NOMBRE_SALIDA="$(basename -- "$SALIDA")"
case "$NOMBRE_SALIDA" in
    iDisplayConnect*.AppImage)
        ENLACE_TEMP="$DIR_SALIDA/.idisplayconnect-actual-$$"
        ln -s -- "$NOMBRE_SALIDA" "$ENLACE_TEMP"
        mv -Tf -- "$ENLACE_TEMP" "$DIR_SALIDA/iDisplayConnect-actual.AppImage"
        find "$DIR_SALIDA" -maxdepth 1 -type f -name 'iDisplayConnect*.AppImage' ! -name "$NOMBRE_SALIDA" -delete
        ;;
    *) echo 'El nombre no sigue el formato iDisplayConnect*.AppImage; no se han eliminado versiones anteriores.' ;;
esac

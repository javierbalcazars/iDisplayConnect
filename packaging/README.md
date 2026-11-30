# Construcción experimental del AppImage

Este procedimiento crea un candidato para pruebas, no una versión lista para distribuir. La prueba se realiza en CachyOS x86_64 con KDE Plasma Wayland. Incluye Pillow 13.0.0 con su archivo de licencias y sus inventarios de componentes. Usa Python 3.14 y bibliotecas del sistema, entre ellas GTK 3, PyGObject, Ayatana AppIndicator, GStreamer, PipeWire y libfuse3; necesita también KDE y usbmuxd. No se garantiza que funcione en otras distribuciones.

## Runtime

`crear-runtime-dinamico.sh` descarga el código de [AppImage type2-runtime](https://github.com/AppImage/type2-runtime) en la revisión `fedfad51acc2860b2916a1eef32ba4a500ff31ef` y squashfuse 0.5.2, cuya descarga verifica por SHA-256. Compila squashfuse como biblioteca estática, y modifica el método de compilación del runtime para enlazar libfuse3 y las demás bibliotecas dinámicamente contra las instaladas en el sistema. No aplica el parche de libfuse de la construcción estática upstream; utiliza la libfuse3 del sistema. Squashfuse conserva su licencia BSD y su aviso se incluye en el paquete. Los requisitos incluyen git, curl, clang, make, autoconf, automake, libtool, pkg-config y cabeceras de fuse3, zlib, zstd, lzma, lzo y lz4.

```sh
./packaging/crear-runtime-dinamico.sh "$PWD/runtime-dinamico"
```

La receta fija las fuentes, pero utiliza las versiones de las herramientas y bibliotecas del sistema. No se garantiza una compilación bit a bit idéntica ni la compatibilidad del resultado fuera de ese sistema. Para una distribución debe documentarse el entorno de compilación y comprobarse que las licencias y avisos correspondan a las versiones utilizadas.

## Aplicación

Se necesita el submódulo HASHI (`git submodule update --init`), make, compilador C, pkg-config, wayland-scanner y cabeceras de Wayland. El script verifica las huellas de los archivos de HASHI incluidos, la huella del wheel Pillow y que el runtime tenga una dependencia dinámica de libfuse3. Requiere un `appimagetool` extraído y el wheel Pillow 13.0.0 para CPython 3.14 x86_64:

```sh
APPIMAGETOOL=/ruta/a/appimagetool-extraido/AppRun \
RUNTIME="$PWD/runtime-dinamico" \
PILLOW_WHEEL=/ruta/a/pillow-13.0.0-cp314-cp314-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl \
./packaging/crear-appimage.sh /ruta/de/salida.AppImage
```

El wheel debe tener SHA-256 `e91c2b1cbeae768c98752e67e717e283d68dae45717b41f2d91eaee648e37b7d`. La herramienta de la prueba fue appimagetool 370 (`11d54c9`), con SHA-256 `e8c1169c4af66c3184d7ee110713d4be04befe671fa358e2c1591ee840553b03` en su AppImage. Se comprobó la conexión con un iPad en el equipo indicado, pero falta fijar y verificar el entorno completo de construcción y probar otras configuraciones.

Las licencias del código de aplicación, HASHI, Tandem, los protocolos, Pillow y el runtime acompañan al candidato. La documentación y los avisos deben revisarse para cada artefacto que se publique; no se incluye software de Splashtop o Apple.

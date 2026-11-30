# Construcción y publicación del AppImage

## Alcance

La receta construye un AppImage x86_64. El entorno de construcción verificado para la versión 1.0.0 es CachyOS x86_64. El programa necesita el Python 3 del sistema y sus paquetes Pillow y PyGObject, además de dependencias gráficas y multimedia, KDE Plasma con Wayland, PipeWire y usbmuxd; el AppImage no es autónomo. No se declara soporte para otras distribuciones hasta probarlas.

El AppImage no incluye Pillow ni otros paquetes de Python; se resuelven con el Python del sistema y deben coincidir con sus módulos PyGObject. Usa el runtime estático oficial de AppImage type2-runtime, así que no depende de `libfuse3.so.4` como biblioteca dinámica; aún necesita que el sistema permita FUSE. El helper de KWin se compila desde su código fuente incluido. El archivo de fuentes publicado incluye el submódulo HASHI.

El candidato 1.0.0 se construyó en CachyOS rolling con GCC 16.2.1, Clang 23.1.5, Wayland 1.26.0 y Python 3.14.10. Se utilizó el AppImage oficial publicado en la etiqueta 1.9.1 de appimagetool; este informa el commit `8c8c91f` y build 296. Las versiones de las bibliotecas dinámicas del equipo se registran en `PRUEBAS.md` o en el inventario del sistema de construcción.

## Entradas fijadas

- **appimagetool 1.9.1 x86_64**: descarga oficial [AppImage](https://github.com/AppImage/appimagetool/releases/download/1.9.1/appimagetool-x86_64.AppImage), SHA-256 `ed4ce84f0d9caff66f50bcca6ff6f35aae54ce8135408b3fa33abfc3cb384eb0`.
- **Runtime estático x86_64**: binario oficial de AppImage type2-runtime, revisión `fedfad51acc2860b2916a1eef32ba4a500ff31ef`, SHA-256 `617aa77314d57c8b8e4fae9c3f0b35af7b30d5529cb69e98f64f92510ed98a46`. `descargar-runtime-estatico.sh` verifica el hash y que el ejecutable no tenga bibliotecas dinámicas requeridas.
- **HASHI**: submódulo fijado a `a62f85563a6920f5e3b3aba78f19818f34f0472b`; `crear-appimage.sh` comprueba las huellas de sus fuentes y licencias.

La descarga de appimagetool se publica bajo la etiqueta 1.9.1 y la receta verifica el hash del ejecutable antes de usarlo. El enlace `continuous` del runtime puede cambiar, pero el constructor acepta únicamente el hash fijado en el script. Los paquetes, el compilador y las bibliotecas del sistema no están fijados a una imagen inmutable; por eso no se promete que dos construcciones sean idénticas byte por byte. Conserva el hash SHA-256 del artefacto publicado.

## Construir

Instala en CachyOS/Arch Linux los paquetes de desarrollo que indica el README, además de `git`, `curl`, `make`, `pkgconf`, `wayland`, `fuse3`, `appstream` y `desktop-file-utils`. Inicializa HASHI y prepara los insumos:

```sh
git submodule update --init --recursive
mkdir -p empaquetado/insumos
curl -fL https://github.com/AppImage/appimagetool/releases/download/1.9.1/appimagetool-x86_64.AppImage \
  -o empaquetado/insumos/appimagetool-x86_64.AppImage
chmod +x empaquetado/insumos/appimagetool-x86_64.AppImage
./packaging/descargar-runtime-estatico.sh "$PWD/empaquetado/insumos/runtime-x86_64"
```

El constructor verifica los hashes de appimagetool, runtime y HASHI. Luego crea el AppImage, actualiza `iDisplayConnect-actual.AppImage` y elimina los AppImage anteriores de iDisplayConnect en el directorio de salida.

```sh
APPIMAGE_EXTRACT_AND_RUN=1 \
APPIMAGETOOL="$PWD/empaquetado/insumos/appimagetool-x86_64.AppImage" \
RUNTIME="$PWD/empaquetado/insumos/runtime-x86_64" \
./packaging/crear-appimage.sh "$PWD/iDisplayConnect-v1.0.0-x86_64.AppImage"
```

## Revisión previa a publicar

1. Ejecuta CI y `make -C kwin-helper EXTRA_CFLAGS=-Werror`.
2. Construye el AppImage desde un checkout limpio del commit que se etiquetará y comprueba que arranque.
3. En el sistema compatible, prueba conexión USB, imagen, duplicar/extender, toque, arrastre y desconexión.
4. Crea un archivo de fuentes desde el mismo tag, incluyendo el submódulo HASHI y los avisos de terceros.
5. Genera `SHA256SUMS.txt` para el AppImage y el archivo de fuentes; comprueba las sumas antes de adjuntarlos a la release.

No se incluye software ni recursos de Apple o Splashtop. `THIRD_PARTY.md` y los directorios de licencias del AppImage describen los componentes incluidos y sus avisos.

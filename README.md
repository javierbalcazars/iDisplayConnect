# iDisplayConnect

iDisplayConnect permite usar un iPad con Splashtop Wired XDisplay como pantalla adicional por USB en KDE Plasma con Wayland. Desde KDE se puede duplicar o extender el escritorio; el botón de la aplicación conecta o desconecta el iPad, y el icono de la bandeja permite mantenerla abierta junto al reloj.

## Descargar

Descarga la [última versión de prueba en GitHub](https://github.com/javierbalcazars/iDisplayConnect/releases), marca el archivo `.AppImage` como ejecutable y ábrelo. Conecta y desbloquea el iPad, abre Wired XDisplay en él y elige **30 o 60 fps** y pulsa **Conectar**. Para cambiar la velocidad, desconecta primero. Para cerrar el programa por completo, elige **Salir y desconectar** en el menú de su icono de bandeja.

**Compatibilidad:** versión experimental probada en CachyOS x86_64 con KDE Plasma 6 Wayland y un iPad con iOS 9.3.5. El AppImage incluye Pillow, pero **no es autónomo**: necesita `/usr/bin/python3` versión 3.14, PyGObject, GTK 3, Ayatana AppIndicator, GStreamer con `pipewiresrc` y `appsink`, PipeWire, KDE con `kscreen-doctor`, usbmuxd y bibliotecas del sistema como `libfuse3.so.4`, zstd, zlib, lzma, lzo y lz4. Es posible que otras distribuciones requieran dependencias adicionales; aún no se han comprobado. La entrada táctil no está implementada. El límite predeterminado es de 60 fps y puede cambiarse a 30 fps antes de conectar; la frecuencia real depende del contenido, la conexión y el equipo. Un límite mayor puede aumentar el consumo.

## Código fuente

```bash
git clone --recurse-submodules https://github.com/javierbalcazars/iDisplayConnect.git
cd iDisplayConnect
python3 -m venv --system-site-packages .venv
.venv/bin/python -m pip install Pillow
./iniciar.sh
```

Para compilar el auxiliar de KWin se necesitan compilador C, make, pkg-config, wayland-scanner y cabeceras de Wayland. El programa lo compila al iniciarse si falta. El entorno debe poder importar PyGObject, GTK 3 y Ayatana AppIndicator. Para comprobar la detección USB puede ejecutarse `./detectar.py` con libimobiledevice instalado. Las recetas experimentales para el AppImage están en [packaging/README.md](packaging/README.md). El archivo `duplicar.py` conserva el modo antiguo de capturas con Spectacle y no se usa en la aplicación principal. Para probar la resolución nativa del iPad mini de primera generación desde la terminal: `.venv/bin/python pantalla.py --fps 60 --resolucion 1024x768`. La resolución habitual sigue siendo 1280 × 960.

## Pruebas y limitaciones

La conexión USB, la pantalla extendida y duplicada, y el comportamiento al cambiar de modo se han probado con el equipo y el iPad descritos arriba. Las pruebas automatizadas cubren el ritmo de transmisión y las pruebas del protocolo de HASHI; consulta [PRUEBAS.md](PRUEBAS.md) para sus resultados y el alcance de las mediciones. No se han validado otros equipos, distribuciones, versiones de iOS ni pruebas prolongadas de estabilidad.

## Créditos y licencia

El proyecto integra [HASHI](https://github.com/ASPRNG-PRGMR/hashi) para el protocolo USB y un auxiliar de [Tandem](https://github.com/saharshbaiju/tandem) para crear la pantalla virtual. Es independiente y no está afiliado a sus autores, Apple ni Splashtop. El código propio se distribuye bajo [GPL-3.0](LICENSE). Los componentes de terceros conservan sus propias licencias y avisos; consulta [THIRD_PARTY.md](THIRD_PARTY.md).

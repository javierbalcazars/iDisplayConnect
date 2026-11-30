# iDisplayConnect

iDisplayConnect permite usar un iPad con Splashtop Wired XDisplay por USB en KDE Plasma con Wayland. Ofrece dos modos: **Pantalla**, para duplicar o extender el escritorio desde KDE, y **Botonera táctil**, para abrir aplicaciones del computador tocando sus botones en el iPad. El icono de la bandeja permite mantener la aplicación abierta junto al reloj.

## Descargar

Descarga la [última versión de prueba en GitHub](https://github.com/javierbalcazars/iDisplayConnect/releases), marca el archivo `.AppImage` como ejecutable y ábrelo. Conecta y desbloquea el iPad, abre Wired XDisplay en él, elige **Pantalla** o **Botonera táctil**, selecciona **30 o 60 fps** y pulsa **Conectar**. Para cambiar la velocidad, desconecta primero. Para cerrar el programa por completo, elige **Salir y desconectar** en el menú de su icono de bandeja.

**Compatibilidad:** versión experimental probada en CachyOS x86_64 con KDE Plasma 6 Wayland y un iPad con iOS 9.3.5. El AppImage incluye Pillow, pero **no es autónomo**: necesita `/usr/bin/python3` versión 3.14, PyGObject, GTK 3, Ayatana AppIndicator, GStreamer con `pipewiresrc` y `appsink`, PipeWire, KDE con `kscreen-doctor`, usbmuxd y bibliotecas del sistema como `libfuse3.so.4`, zstd, zlib, lzma, lzo y lz4. Es posible que otras distribuciones requieran dependencias adicionales; aún no se han comprobado. Ambos modos reciben toques por USB. En **Pantalla**, un dedo mueve el puntero y tocar/levantar hace clic; arrastrar mantiene pulsado mientras el dedo se mueve. El toque y el arrastre se probaron en el equipo descrito. La entrada sigue el protocolo de puntero de XDisplay y no ofrece multitáctil. El límite predeterminado es de 60 fps y puede cambiarse a 30 fps antes de conectar; la frecuencia real depende del contenido, la conexión y el equipo. Un límite mayor puede aumentar el consumo.



## Usar la botonera táctil

1. En la ventana del computador, pulsa **Administrar aplicaciones de la botonera** para agregar o quitar hasta 12 aplicaciones instaladas.
2. Selecciona **Botonera táctil** en el campo **Modo** y conecta el iPad.
3. Toca un botón en el iPad para abrir la aplicación en el computador. Para modificar la lista, utiliza el administrador del computador; los cambios se reflejan en la botonera conectada.

La lista se guarda localmente en `~/.config/iDisplayConnect/accesos.json` (o bajo `$XDG_CONFIG_HOME` si está definido). Para volver a usar el iPad como pantalla extendida, desconecta y elige **Pantalla**.

## Control táctil del escritorio

1. Selecciona **Pantalla** y pulsa **Conectar**.
2. Configura duplicar o extender en las opciones de pantalla de KDE.
3. Toca el iPad para mover el puntero y hacer clic; mantén el dedo sobre la pantalla y desplázalo para arrastrar.

El iPad envía eventos de puntero de un solo dedo. No se implementan gestos multitáctiles.

## Instalar dependencias en CachyOS o Arch Linux

En una sesión de **KDE Plasma con Wayland**, instala los paquetes necesarios con:

```bash
sudo pacman -S --needed python python-gobject gtk3 libayatana-appindicator \
  gstreamer gst-plugins-base-libs gst-plugin-pipewire pipewire wireplumber \
  usbmuxd libkscreen fuse3 zstd xz lzo lz4 wayland kdialog
```

El comando instala o conserva PipeWire y WirePlumber como gestor de sesión; si tu sistema utiliza otro gestor, revisa cualquier conflicto que indique Pacman. KDE Plasma debe estar instalado y abierto en Wayland. El AppImage incluye Pillow, por lo que no hace falta instalarlo por separado para esa versión. `kdialog` permite mostrar avisos gráficos y `libimobiledevice` es opcional para diagnosticar el USB.

Comprueba que `python3 --version` muestre **Python 3.14.x**: el Pillow incluido fue construido para esa versión. La instalación de paquetes no garantiza esa versión en el futuro ni en otras distribuciones. El AppImage está probado solo en CachyOS; las instrucciones de otros sistemas aún no están verificadas.

Al iniciar el AppImage, el programa comprueba Python, Pillow, KDE/Wayland, PyGObject, GTK, Ayatana AppIndicator, `kscreen-doctor`, `usbmuxd` y los componentes GStreamer que necesita. Si detecta un problema, muestra un aviso con los detalles cuando `kdialog` está disponible; también lo escribe en la terminal. El diagnóstico no instala nada ni comprueba todos los servicios, permisos o dispositivos USB. Algunas dependencias del runtime, como `libfuse3.so.4`, se cargan **antes** de que pueda ejecutarse el diagnóstico; si falta alguna, la ventana puede no abrir. Ejecuta el AppImage desde una terminal para ver el error y consulta sus bibliotecas con `ldd ./iDisplayConnect-*.AppImage` (usando el nombre exacto de tu archivo).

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

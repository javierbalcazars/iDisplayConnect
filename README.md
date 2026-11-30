# iDisplayConnect

iDisplayConnect permite usar un iPad con Splashtop Wired XDisplay por USB en KDE Plasma con Wayland. Ofrece dos modos: **Pantalla**, para duplicar o extender el escritorio desde KDE, y **Botonera táctil**, para abrir aplicaciones del computador tocando sus botones en el iPad. El icono de la bandeja permite mantener la aplicación abierta junto al reloj.

## Descargar

Descarga la [última versión estable en GitHub](https://github.com/javierbalcazars/iDisplayConnect/releases), marca el archivo `.AppImage` como ejecutable y ábrelo. Conecta y desbloquea el iPad, abre Wired XDisplay en él, elige **Pantalla** o **Botonera táctil**, selecciona **30 o 60 fps** y pulsa **Conectar**. Para cambiar la velocidad, desconecta primero. Para cerrar el programa por completo, elige **Salir y desconectar** en el menú de su icono de bandeja.

**Compatibilidad verificada:** CachyOS x86_64, KDE Plasma 6 con Wayland y iPad mini 1 (`iPad2,5`) con iOS 9.3.5 y Splashtop Wired XDisplay. No se ha validado otra distribución, modelo de iPad ni versión de iOS. El AppImage **no es autónomo**: necesita el Python 3 del sistema con Pillow, PyGObject, GTK 3, Ayatana AppIndicator, GStreamer con `pipewiresrc` y `appsink`, PipeWire, KDE con `kscreen-doctor`, usbmuxd y bibliotecas del sistema. El runtime AppImage es estático y no necesita `libfuse3.so.4`, pero el sistema aún debe permitir montajes FUSE. Ambos modos reciben toques por USB. En **Pantalla**, un dedo mueve el puntero y tocar/levantar hace clic; arrastrar mantiene pulsado mientras el dedo se mueve. No se ofrece multitáctil. El límite predeterminado es de 60 fps y puede cambiarse a 30 fps antes de conectar; la frecuencia efectiva depende del contenido, la conexión y el equipo.



## Usar la botonera táctil

1. En la ventana del computador, pulsa **Administrar aplicaciones de la botonera** para agregar o quitar hasta 12 aplicaciones instaladas.
2. Selecciona **Botonera táctil** en el campo **Modo** y conecta el iPad.
3. Toca un botón en el iPad para abrir la aplicación en el computador. Para modificar la lista, utiliza el administrador del computador; los cambios se reflejan en la botonera conectada.

La lista se guarda localmente en `~/.config/iDisplayConnect/accesos.json` (o bajo `$XDG_CONFIG_HOME` si está definido). Para volver a usar el iPad como pantalla extendida, desconecta y elige **Pantalla**.

Consulta el [registro de cambios](CHANGELOG.md) para ver las funciones y límites de esta versión.

## Control táctil del escritorio

1. Selecciona **Pantalla** y pulsa **Conectar**.
2. Configura duplicar o extender en las opciones de pantalla de KDE.
3. Toca el iPad para mover el puntero y hacer clic; mantén el dedo sobre la pantalla y desplázalo para arrastrar.

El iPad envía eventos de puntero de un solo dedo. No se implementan gestos multitáctiles.

## Instalar dependencias en CachyOS o Arch Linux

En una sesión de **KDE Plasma con Wayland**, instala los paquetes necesarios con:

```bash
sudo pacman -S --needed python python-pillow python-gobject gtk3 libayatana-appindicator \
  gstreamer gst-plugins-base-libs gst-plugin-pipewire pipewire wireplumber \
  usbmuxd libkscreen fuse3 zstd xz lzo lz4 wayland kdialog
```

El comando instala o conserva PipeWire y WirePlumber como gestor de sesión; si tu sistema utiliza otro gestor, revisa cualquier conflicto que indique Pacman. KDE Plasma debe estar instalado y abierto en Wayland. `python-pillow` proporciona Pillow al Python del sistema, de modo que el AppImage no depende de una versión fija de Python. `kdialog` permite mostrar avisos gráficos y `libimobiledevice` es opcional para diagnosticar el USB.

Comprueba que `python3 --version` corresponda al Python de tu distribución y que `python3 -c 'from PIL import Image'` no dé error. El AppImage está probado solo en CachyOS; las instrucciones de otros sistemas aún no están verificadas.

Al iniciar el AppImage, el programa comprueba Python, Pillow, KDE/Wayland, PyGObject, GTK, Ayatana AppIndicator, `kscreen-doctor`, `usbmuxd` y los componentes GStreamer que necesita. Si detecta un problema, muestra un aviso con los detalles cuando `kdialog` está disponible; también lo escribe en la terminal. El diagnóstico no instala nada ni comprueba todos los servicios, permisos o dispositivos USB. Si el kernel o los permisos del sistema impiden montar imágenes FUSE, el runtime puede fallar antes del diagnóstico; ejecútalo desde una terminal para ver el mensaje. Como alternativa temporal, prueba `./iDisplayConnect-vX.Y.Z-x86_64.AppImage --appimage-extract-and-run` con el nombre exacto del archivo.

## Código fuente

```bash
git clone --recurse-submodules https://github.com/javierbalcazars/iDisplayConnect.git
cd iDisplayConnect
python3 -m venv --system-site-packages .venv
./iniciar.sh
```

Para compilar el auxiliar de KWin desde las fuentes se necesitan compilador C, make, pkg-config, wayland-scanner y cabeceras de Wayland. El AppImage distribuido ya incluye el auxiliar compilado; al ejecutar desde las fuentes, el programa lo compila si falta. El entorno debe poder importar Pillow, PyGObject, GTK 3 y Ayatana AppIndicator. Para comprobar la detección USB puede ejecutarse `./detectar.py` con libimobiledevice instalado. La construcción y lista de comprobación para publicar el AppImage están en [packaging/README.md](packaging/README.md). Para probar la resolución nativa del iPad mini de primera generación desde la terminal: `.venv/bin/python pantalla.py --fps 60 --resolucion 1024x768`. La resolución habitual sigue siendo 1280 × 960.

## Pruebas y limitaciones

La conexión USB, la pantalla extendida y duplicada, los cambios de modo y el control táctil se han probado con el equipo y el iPad descritos arriba. Las pruebas automatizadas y su alcance están en [PRUEBAS.md](PRUEBAS.md). No se han validado otros equipos, distribuciones, versiones de iOS ni pruebas prolongadas de estabilidad.

## Créditos y licencia

El proyecto integra [HASHI](https://github.com/ASPRNG-PRGMR/hashi) para el protocolo USB y un auxiliar de [Tandem](https://github.com/saharshbaiju/tandem) para crear la pantalla virtual. Es independiente y no está afiliado a sus autores, Apple ni Splashtop. El código propio se distribuye bajo [GPL-3.0](LICENSE). Los componentes de terceros conservan sus propias licencias y avisos; consulta [THIRD_PARTY.md](THIRD_PARTY.md).

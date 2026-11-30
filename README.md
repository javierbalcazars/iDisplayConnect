# iDisplayConnect

Convierte un iPad con Splashtop Wired XDisplay en una pantalla adicional por USB para KDE Plasma en Wayland. Permite duplicar o extender el escritorio desde la configuración de KDE. La ventana ofrece un botón para conectar o desconectar; al cerrarla, la aplicación permanece en la bandeja del sistema. Para salir por completo, usa **Salir y desconectar** en el icono de la bandeja.

Este proyecto integra [HASHI](https://github.com/ASPRNG-PRGMR/hashi) para el protocolo USB y un auxiliar de [Tandem](https://github.com/saharshbaiju/tandem) para la pantalla virtual de KWin. No es un fork oficial ni está afiliado a sus autores, Apple o Splashtop. Véase [THIRD_PARTY.md](THIRD_PARTY.md) para procedencia, versiones y licencias.

## Estado y requisitos

Proyecto experimental probado en CachyOS con KDE Plasma 6 en Wayland y un iPad con iOS 9.3.5. Requiere XDisplay abierto y un iPad conectado por USB, usbmuxd, PipeWire, GStreamer con `pipewiresrc` y `appsink`, Python 3, PyGObject, GTK 3, Ayatana AppIndicator y Pillow. Para compilar el auxiliar de KWin se necesitan compilador C, make, pkg-config, wayland-scanner y cabeceras de Wayland. `kscreen-doctor` debe estar disponible. La entrada táctil aún no está implementada; el comportamiento puede variar según la versión de KDE y el iPad.

## Ejecutar desde el código fuente

```bash
git clone --recurse-submodules https://github.com/javierbalcazars/iDisplayConnect.git
cd iDisplayConnect
python3 -m venv --system-site-packages .venv
.venv/bin/python -m pip install Pillow
./iniciar.sh
```

El programa compila el auxiliar en el primer inicio si es necesario. La opción `--system-site-packages` permite que el entorno encuentre PyGObject instalado por la distribución. Para comprobar la detección USB puede ejecutarse `./detectar.py` con libimobiledevice instalado.

## Licencia

El código propio se distribuye bajo [GPL-3.0](LICENSE). Los componentes de terceros conservan sus propias licencias y avisos; consulta [THIRD_PARTY.md](THIRD_PARTY.md). Las recetas experimentales y requisitos para construir un AppImage se describen en [packaging/README.md](packaging/README.md).

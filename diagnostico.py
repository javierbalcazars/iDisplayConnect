#!/usr/bin/env python3
"""Comprueba requisitos accesibles una vez que se ejecuta Python."""
import importlib
import os
import shutil
import subprocess
import sys

PAQUETES_ARCH = (
    'python python-gobject gtk3 libayatana-appindicator gstreamer '
    'gst-plugins-base-libs gst-plugin-pipewire pipewire wireplumber '
    'usbmuxd libkscreen fuse3 zstd xz lzo lz4 wayland kdialog'
)


def comprobar():
    problemas = []
    if os.environ.get('IDISPLAY_APPIMAGE') == '1' and sys.version_info[:2] != (3, 14):
        problemas.append('Esta versión del AppImage necesita Python 3.14 del sistema.')
    try:
        importlib.import_module('PIL._imaging')
    except (ImportError, OSError) as error:
        problemas.append(f'Pillow o su biblioteca nativa no está disponible: {error}')
    if not shutil.which('kscreen-doctor'):
        problemas.append('Falta kscreen-doctor (paquete libkscreen en Arch/CachyOS).')
    if not shutil.which('usbmuxd'):
        problemas.append('Falta usbmuxd, necesario para conectar el iPad por USB.')
    if os.environ.get('XDG_SESSION_TYPE') != 'wayland' or 'KDE' not in os.environ.get('XDG_CURRENT_DESKTOP', '').upper():
        problemas.append('Inicia sesión en KDE Plasma con Wayland para usar esta versión.')
    try:
        gi = importlib.import_module('gi')
        for nombre, version in [('Gtk', '3.0'), ('AyatanaAppIndicator3', '0.1'), ('Gst', '1.0'), ('GstApp', '1.0')]:
            gi.require_version(nombre, version)
            importlib.import_module('gi.repository.' + nombre)
        gst = importlib.import_module('gi.repository.Gst')
        gst.init(None)
        faltantes = [n for n in ('pipewiresrc', 'videoconvert', 'videoscale', 'appsink') if gst.ElementFactory.find(n) is None]
        if faltantes:
            problemas.append('Faltan componentes de GStreamer: ' + ', '.join(faltantes) + '.')
    except (ImportError, ValueError, OSError) as error:
        problemas.append('Faltan PyGObject, GTK 3, Ayatana AppIndicator o GStreamer: ' + str(error))
    return problemas


def main():
    problemas = comprobar()
    if not problemas:
        return 0
    mensaje = ('No se puede iniciar iDisplayConnect:\n\n' + '\n'.join('• ' + p for p in problemas)
               + '\n\nEn CachyOS/Arch, consulta la sección de dependencias del README.\n'
               + 'Este diagnóstico no instala ni modifica paquetes.')
    print(mensaje, file=sys.stderr)
    if shutil.which('kdialog') and (os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY')):
        try:
            subprocess.run(['kdialog', '--title', 'iDisplayConnect', '--error', mensaje], check=False)
        except OSError:
            pass
    return 1


if __name__ == '__main__':
    sys.exit(main())

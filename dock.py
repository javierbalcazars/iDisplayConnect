#!/usr/bin/env python3
"""Botonera de aplicaciones controlada desde XDisplay a través de USB."""
import argparse
import io
import os
import pathlib
import subprocess
import socket
import sys
import time

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import GLib, Gtk
from PIL import Image, ImageDraw, ImageFont
import accesos

BASE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / 'hashi' / 'python'))
import hashi_host as host
import hashi_jpeg as jpeg

ANCHO, ALTO = 1280, 960
COLUMNAS, FILAS = 4, 3
IZQUIERDA, ARRIBA, PASO_X, PASO_Y = 48, 145, 300, 250
ANCHO_BOTON, ALTO_BOTON = 270, 220


def zona(indice):
    return (IZQUIERDA + indice % COLUMNAS * PASO_X,
            ARRIBA + indice // COLUMNAS * PASO_Y,
            ANCHO_BOTON, ALTO_BOTON)


def en_boton(x, y, cantidad):
    for i in range(min(cantidad, accesos.MAX_ACCESOS)):
        bx, by, w, h = zona(i)
        if bx <= x < bx + w and by <= y < by + h:
            return i
    return None


def tipo_letra(tamano):
    try:
        return ImageFont.truetype('DejaVuSans.ttf', tamano)
    except OSError:
        return ImageFont.load_default(size=tamano)


class Botonera(host.FrameSource):
    def __init__(self):
        self.ids = None
        self.apps = []
        self.payload = None
        self.proxima_lectura = 0.0
        self.pulsado = None
        self.mensaje = ''

    def actualizar(self):
        ids = accesos.leer_accesos()
        if ids != self.ids:
            self.ids = ids
            self.apps = [(identificador, accesos.buscar_aplicacion(identificador)) for identificador in ids]
            self.payload = None

    def next_payload(self):
        ahora = time.monotonic()
        if ahora >= self.proxima_lectura:
            self.actualizar()
            self.proxima_lectura = ahora + 1
        if self.payload is None:
            self.payload = self.renderizar()
        return self.payload

    def renderizar(self):
        imagen = Image.new('RGB', (ANCHO, ALTO), '#101d2d')
        dibujo = ImageDraw.Draw(imagen)
        dibujo.text((48, 36), 'iDisplayConnect', font=tipo_letra(42), fill='#f3f7ff')
        if self.mensaje:
            dibujo.text((48, 94), self.mensaje, font=tipo_letra(24), fill='#a5c9e9')
        entradas = self.apps
        if not entradas:
            dibujo.text((48, 190), 'Agrega aplicaciones desde iDisplayConnect en el computador.',
                        font=tipo_letra(26), fill='#d4e5f4')
        for i, (identificador, app) in enumerate(entradas):
            x, y, w, h = zona(i)
            dibujo.rounded_rectangle((x, y, x+w, y+h), radius=22, fill='#233c55', outline='#497798', width=2)
            nombre = app.get_display_name() if app else identificador.removesuffix('.desktop')
            original = nombre
            icono = app.get_icon() if app else None
            icono_pintado = False
            if icono:
                try:
                    info = Gtk.IconTheme.get_default().lookup_by_gicon(icono, 96, Gtk.IconLookupFlags.FORCE_SIZE)
                    if info:
                        pixbuf = info.load_icon()
                        ok, datos = pixbuf.save_to_bufferv('png', [], [])
                        if ok:
                            img = Image.open(io.BytesIO(datos)).convert('RGBA')
                            img.thumbnail((96, 96))
                            imagen.paste(img, (x+(w-img.width)//2, y+26), img)
                            icono_pintado = True
                except (OSError, ValueError, TypeError, GLib.Error):
                    pass
            if not icono_pintado:
                dibujo.text((x+w//2, y+68), nombre[:1].upper(), font=tipo_letra(58), fill='#9fd8ff', anchor='mm')
            fuente = tipo_letra(24)
            while dibujo.textbbox((0, 0), nombre, font=fuente)[2] > w-24 and len(nombre) > 1:
                nombre = nombre[:-1]
            if nombre != original:
                nombre = nombre[:-1] + '…' if len(nombre) > 1 else '…'
            dibujo.text((x+w//2, y+169), nombre, font=fuente, fill='#ffffff', anchor='mm')
        return jpeg.encode_frame(imagen)

    def objetivo(self, x, y):
        indice = en_boton(x, y, len(self.apps))
        return self.apps[indice][0] if indice is not None else None

    def evento(self, registro):
        if registro.tlv_type != 7:
            return
        objetivo = self.objetivo(registro.field1, registro.field2)
        if registro.field0 == 5:
            self.pulsado = objetivo
        elif registro.field0 == 6:
            pulsado, self.pulsado = self.pulsado, None
            if objetivo is None or objetivo != pulsado:
                return
            app = next((app for identificador, app in self.apps if identificador == objetivo), None)
            if app is not None:
                try:
                    entorno = os.environ.copy()
                    for variable in ('PYTHONPATH', 'IDISPLAY_APPIMAGE', 'APPDIR', 'APPIMAGE', 'ARGV0', 'OWD'):
                        entorno.pop(variable, None)
                    subprocess.Popen(['gtk-launch', objetivo], env=entorno, start_new_session=True,
                                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL, close_fds=True)
                    print('Aplicación iniciada:', app.get_display_name(), flush=True)
                except OSError:
                    self.mensaje = 'No se pudo abrir la aplicación.'
                    self.payload = None


def main():
    parser = argparse.ArgumentParser(description='Botonera táctil para XDisplay')
    parser.add_argument('--fps', type=int, choices=range(1, 61), default=30)
    parser.add_argument('--segundos', type=int, default=0)
    args = parser.parse_args()
    source = Botonera()
    source.next_payload()
    session = host.HostSession(source=source, fps=args.fps, inject=False)
    try:
        print('Conectando botonera…', flush=True)
        def conectar_socket():
            conexion = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            conexion.settimeout(10)
            conexion.connect('/var/run/usbmuxd')
            return conexion
        print('iPad conectado:', session.connect(socket_factory=conectar_socket), flush=True)
        session._socket.settimeout(None)
        fin = time.monotonic() + args.segundos if args.segundos else None
        while fin is None or time.monotonic() < fin:
            inicio = time.monotonic()
            session.run(frames=1, on_record=source.evento)
            espera = 1 / args.fps - (time.monotonic() - inicio)
            if espera > 0:
                time.sleep(espera)
    except KeyboardInterrupt:
        print('Sesión terminada.', flush=True)
    finally:
        session.close()


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        detalle = 'XDisplay no respondió. Abre la aplicación en el iPad y vuelve a intentarlo.' if isinstance(error, TimeoutError) else str(error)
        print('iDisplayConnect:', detalle, file=sys.stderr, flush=True)
        sys.exit(1)

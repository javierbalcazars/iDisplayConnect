#!/usr/bin/env python3
"""Control de iDisplayConnect y acceso desde la bandeja de KDE."""
import importlib.util
import os
import pathlib
import signal
import subprocess
import sys
import threading

import gi
gi.require_version('Gtk', '3.0')
gi.require_version('AyatanaAppIndicator3', '0.1')
from gi.repository import Gtk, GLib, Gdk, AyatanaAppIndicator3 as Indicator

BASE = pathlib.Path(__file__).resolve().parent


class Aplicacion:
    def __init__(self):
        self.proceso = None
        self.conectado = False
        self.cerrando = False
        self.solicitud_parada = False
        self.ventana = Gtk.Window(title='iDisplayConnect')
        self.ventana.set_resizable(False)
        self.ventana.set_default_size(390, 250)
        self.ventana.set_border_width(24)
        self.ventana.connect('delete-event', self.ocultar)
        estilo = Gtk.CssProvider()
        estilo.load_from_data(b'''
            combobox { font-size: 15px; }
            menu menuitem { font-size: 15px; min-height: 36px; padding: 6px 12px; }
        ''')
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), estilo, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.estilo = estilo
        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.ventana.add(caja)
        titulo = Gtk.Label()
        titulo.set_markup('<span size="x-large" weight="bold">iDisplayConnect</span>')
        caja.pack_start(titulo, False, False, 0)
        self.estado = Gtk.Label(label='Desconectado')
        caja.pack_start(self.estado, False, False, 0)
        self.detalle = Gtk.Label(label='Conecta el iPad por USB y abre XDisplay.')
        self.detalle.set_line_wrap(True)
        self.detalle.set_justify(Gtk.Justification.CENTER)
        self.detalle.set_max_width_chars(45)
        caja.pack_start(self.detalle, False, False, 0)
        opciones = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        opciones.set_halign(Gtk.Align.CENTER)
        opciones.pack_start(Gtk.Label(label='Velocidad máxima:'), False, False, 0)
        self.velocidad = Gtk.ComboBoxText()
        self.velocidad.set_size_request(150, 40)
        self.velocidad.append('30', '30 fps')
        self.velocidad.append('60', '60 fps')
        self.velocidad.set_active_id('30')
        opciones.pack_start(self.velocidad, False, False, 0)
        caja.pack_start(opciones, False, False, 0)
        self.boton = Gtk.Button(label='Conectar')
        self.boton.connect('clicked', self.alternar)
        caja.pack_start(self.boton, False, False, 0)

        self.indicador = Indicator.Indicator.new('idisplayconnect', 'video-display', Indicator.IndicatorCategory.APPLICATION_STATUS)
        self.indicador.set_title('iDisplayConnect')
        menu = Gtk.Menu()
        mostrar = Gtk.MenuItem(label='Abrir iDisplayConnect')
        mostrar.connect('activate', self.mostrar)
        menu.append(mostrar)
        self.accion = Gtk.MenuItem(label='Conectar')
        self.accion.connect('activate', self.alternar)
        menu.append(self.accion)
        menu.append(Gtk.SeparatorMenuItem())
        salir = Gtk.MenuItem(label='Salir y desconectar')
        salir.connect('activate', self.salir)
        menu.append(salir)
        menu.show_all()
        self.indicador.set_menu(menu)
        self.indicador.set_status(Indicator.IndicatorStatus.ACTIVE)
        self.ventana.show_all()

    def mostrar(self, *_):
        self.ventana.show_all()
        self.ventana.present()

    def ocultar(self, *_):
        self.ventana.hide()
        return True

    def alternar(self, *_):
        if self.proceso is not None:
            self.detener()
            return
        if importlib.util.find_spec('PIL') is None:
            self.estado.set_text('Falta una dependencia')
            self.detalle.set_text('Instala Pillow para Python en tu sistema y vuelve a intentarlo.')
            return
        self.solicitud_parada = False
        self.conectado = False
        self.estado.set_text('Conectando…')
        self.detalle.set_text('Buscando el iPad y preparando la pantalla virtual.')
        self.boton.set_label('Cancelar conexión')
        self.accion.set_label('Cancelar conexión')
        self.velocidad.set_sensitive(False)
        try:
            self.proceso = subprocess.Popen(
                [sys.executable, '-u', str(BASE / 'pantalla.py'), '--fps', self.velocidad.get_active_id()],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                bufsize=1, start_new_session=True)
        except OSError as error:
            self.proceso = None
            self.estado.set_text('No se pudo iniciar')
            self.detalle.set_text(str(error))
            self.boton.set_label('Conectar')
            self.accion.set_label('Conectar')
            self.velocidad.set_sensitive(True)
            return
        proceso = self.proceso
        def escuchar():
            for linea in proceso.stdout:
                GLib.idle_add(self.linea, linea.strip())
            GLib.idle_add(self.finalizado, proceso.wait())
        threading.Thread(target=escuchar, daemon=True).start()

    def linea(self, valor):
        if valor.startswith('iPad conectado:') and not self.solicitud_parada:
            self.conectado = True
            self.estado.set_text('Conectado')
            self.detalle.set_text('Configura duplicar o extender en las opciones de pantalla de KDE.')
            self.boton.set_label('Desconectar')
            self.accion.set_label('Desconectar')
        elif valor.startswith('Reconfigurando pantalla') and not self.solicitud_parada:
            self.estado.set_text('Actualizando pantalla…')
            self.detalle.set_text('KDE está cambiando el modo de pantalla.')
        elif valor.startswith('iDisplayConnect:') and not self.solicitud_parada:
            self.detalle.set_text(valor.removeprefix('iDisplayConnect:').strip())
        return False

    def detener(self):
        if self.proceso and self.proceso.poll() is None and not self.solicitud_parada:
            self.solicitud_parada = True
            self.estado.set_text('Desconectando…')
            self.detalle.set_text('Cerrando la pantalla virtual.')
            self.boton.set_sensitive(False)
            self.accion.set_sensitive(False)
            try:
                os.killpg(self.proceso.pid, signal.SIGINT)
            except ProcessLookupError:
                pass

    def finalizado(self, codigo):
        self.proceso = None
        if self.solicitud_parada or codigo == 0:
            self.estado.set_text('Desconectado')
            self.detalle.set_text('Conecta el iPad por USB y abre XDisplay.')
        else:
            self.estado.set_text('Conexión interrumpida' if self.conectado else 'No se pudo conectar')
            if self.detalle.get_text().startswith('Buscando'):
                self.detalle.set_text('Revisa el cable y abre XDisplay en el iPad.')
        self.boton.set_label('Conectar')
        self.accion.set_label('Conectar')
        self.boton.set_sensitive(True)
        self.accion.set_sensitive(True)
        self.velocidad.set_sensitive(True)
        if self.cerrando:
            self.indicador.set_status(Indicator.IndicatorStatus.PASSIVE)
            Gtk.main_quit()
        return False

    def salir(self, *_):
        if self.proceso is None:
            self.indicador.set_status(Indicator.IndicatorStatus.PASSIVE)
            Gtk.main_quit()
        else:
            self.cerrando = True
            self.ventana.hide()
            self.detener()


def main():
    Aplicacion()
    Gtk.main()


if __name__ == '__main__':
    main()

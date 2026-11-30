#!/usr/bin/env python3
"""Control de iDisplayConnect y acceso desde la bandeja de KDE."""
import importlib.util
import os
import pathlib
import shutil
import signal
import subprocess
import sys
import threading

import gi
gi.require_version('Gtk', '3.0')
gi.require_version('AyatanaAppIndicator3', '0.1')
from gi.repository import Gtk, GLib, Gdk, Gio, AyatanaAppIndicator3 as Indicator
import accesos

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
            combobox { font-size: 13px; }
            menu menuitem { font-size: 13px; min-height: 26px; padding: 2px 8px; }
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
        self.velocidad.set_size_request(82, 34)
        self.velocidad.append('30', '30 fps')
        self.velocidad.append('60', '60 fps')
        self.velocidad.set_active_id('60')
        opciones.pack_start(self.velocidad, False, False, 0)
        caja.pack_start(opciones, False, False, 0)
        modos = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        modos.set_halign(Gtk.Align.CENTER)
        modos.pack_start(Gtk.Label(label='Modo:'), False, False, 0)
        self.modo = Gtk.ComboBoxText()
        self.modo.append('pantalla', 'Pantalla')
        self.modo.append('dock', 'Botonera táctil')
        self.modo.set_active_id('pantalla')
        modos.pack_start(self.modo, False, False, 0)
        caja.pack_start(modos, False, False, 0)
        self.configurar = Gtk.Button(label='Administrar aplicaciones de la botonera')
        self.configurar.connect('clicked', self.administrar)
        caja.pack_start(self.configurar, False, False, 0)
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

    def administrar(self, *_):
        dialogo = Gtk.Dialog(title='Aplicaciones de la botonera', transient_for=self.ventana, flags=Gtk.DialogFlags.MODAL)
        dialogo.set_default_size(440, 420)
        dialogo.add_button('Cerrar', Gtk.ResponseType.CLOSE)
        contenido = dialogo.get_content_area()
        contenido.set_spacing(8)
        contenido.set_border_width(12)
        texto = Gtk.Label(label='Elige hasta 12 aplicaciones para abrirlas desde el iPad.')
        texto.set_line_wrap(True)
        contenido.pack_start(texto, False, False, 0)
        lista = Gtk.ListBox()
        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)
        scroll.add(lista)
        contenido.pack_start(scroll, True, True, 0)
        agregar = Gtk.Button(label='Agregar aplicación')
        contenido.pack_start(agregar, False, False, 0)

        def guardar(ids):
            try:
                accesos.guardar_accesos(ids)
                return True
            except (OSError, ValueError) as error:
                aviso = Gtk.MessageDialog(transient_for=dialogo, flags=Gtk.DialogFlags.MODAL,
                    message_type=Gtk.MessageType.ERROR, buttons=Gtk.ButtonsType.CLOSE,
                    text='No se pudieron guardar las aplicaciones')
                aviso.format_secondary_text(str(error))
                aviso.run()
                aviso.destroy()
                return False

        def refrescar():
            for fila in lista.get_children():
                lista.remove(fila)
            ids = accesos.leer_accesos()
            for identificador in ids:
                app = accesos.buscar_aplicacion(identificador)
                caja = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
                etiqueta = Gtk.Label(label=app.get_display_name() if app else identificador, xalign=0)
                caja.pack_start(etiqueta, True, True, 8)
                boton = Gtk.Button(label='Quitar')
                def quitar(_boton, elemento=identificador):
                    actuales = accesos.leer_accesos()
                    if guardar([x for x in actuales if x != elemento]):
                        refrescar()
                boton.connect('clicked', quitar)
                caja.pack_start(boton, False, False, 0)
                lista.add(caja)
            agregar.set_sensitive(len(ids) < accesos.MAX_ACCESOS)
            lista.show_all()

        def seleccionar(_boton):
            selector = Gtk.Dialog(title='Agregar aplicación', transient_for=dialogo, flags=Gtk.DialogFlags.MODAL)
            selector.set_default_size(440, 460)
            selector.add_button('Cancelar', Gtk.ResponseType.CANCEL)
            selector.add_button('Agregar', Gtk.ResponseType.OK)
            area = selector.get_content_area()
            area.set_border_width(12)
            area.set_spacing(8)
            buscar = Gtk.SearchEntry()
            buscar.set_placeholder_text('Buscar aplicación')
            area.pack_start(buscar, False, False, 0)
            opciones = Gtk.ListBox()
            opciones.set_selection_mode(Gtk.SelectionMode.SINGLE)
            ventana_lista = Gtk.ScrolledWindow()
            ventana_lista.set_vexpand(True)
            ventana_lista.add(opciones)
            area.pack_start(ventana_lista, True, True, 0)
            disponibles = sorted((a for a in Gio.AppInfo.get_all() if a.should_show() and a.get_id() and a.get_id().endswith('.desktop')), key=lambda a: a.get_display_name().casefold())
            for app in disponibles:
                fila = Gtk.ListBoxRow()
                fila.identificador = app.get_id()
                fila.nombre_busqueda = app.get_display_name().casefold()
                etiqueta = Gtk.Label(label=app.get_display_name(), xalign=0)
                etiqueta.set_margin_top(5)
                etiqueta.set_margin_bottom(5)
                fila.add(etiqueta)
                opciones.add(fila)
            opciones.set_filter_func(lambda fila, _datos: buscar.get_text().casefold() in fila.nombre_busqueda, None)
            buscar.connect('search-changed', lambda *_: opciones.invalidate_filter())
            selector.show_all()
            respuesta = selector.run()
            fila = opciones.get_selected_row()
            if respuesta == Gtk.ResponseType.OK and fila:
                actuales = accesos.leer_accesos()
                if fila.identificador not in actuales and len(actuales) < accesos.MAX_ACCESOS:
                    if guardar(actuales + [fila.identificador]):
                        refrescar()
            selector.destroy()

        agregar.connect('clicked', seleccionar)
        refrescar()
        dialogo.show_all()
        dialogo.run()
        dialogo.destroy()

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
        if self.modo.get_active_id() == 'dock' and not shutil.which('gtk-launch'):
            self.estado.set_text('Falta una dependencia')
            self.detalle.set_text('Instala GTK 3 para disponer de gtk-launch y abrir aplicaciones.')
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
        self.modo.set_sensitive(False)
        try:
            self.proceso = subprocess.Popen(
                [sys.executable, '-u', str(BASE / ('dock.py' if self.modo.get_active_id() == 'dock' else 'pantalla.py')), '--fps', self.velocidad.get_active_id()],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                bufsize=1, start_new_session=True)
        except OSError as error:
            self.proceso = None
            self.estado.set_text('No se pudo iniciar')
            self.detalle.set_text(str(error))
            self.boton.set_label('Conectar')
            self.accion.set_label('Conectar')
            self.velocidad.set_sensitive(True)
            self.modo.set_sensitive(True)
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
            self.detalle.set_text('Toca una aplicación en el iPad para abrirla.' if self.modo.get_active_id() == 'dock' else 'Configura duplicar o extender en KDE. Toca el iPad para controlar el escritorio.')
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
        self.modo.set_sensitive(True)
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

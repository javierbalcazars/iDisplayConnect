#!/usr/bin/env python3
"""Crea una pantalla virtual de KWin y la transmite por USB a XDisplay."""
import argparse
import json
import pathlib
import queue
import socket
import threading
import subprocess
import sys
import time

BASE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / 'hashi' / 'python'))
import hashi_host as host


class CapturaKWin(host.PipeWireFrameSource):
    """Acepta cambios de resolución de KDE y adapta la imagen al iPad."""

    def start(self):
        import gi
        gi.require_version('Gst', '1.0')
        gi.require_version('GstApp', '1.0')
        from gi.repository import Gst, GstApp  # GstApp habilita try_pull_sample
        if not Gst.is_initialized():
            Gst.init(None)
        pipeline = (
            f'pipewiresrc path={self.node_id} always-copy=true ! '
            'videoconvert ! videoscale ! '
            f'video/x-raw,format=RGB,width={self.width},height={self.height} ! '
            'appsink name=sink emit-signals=false max-buffers=1 drop=true sync=false'
        )
        self._pipeline = Gst.parse_launch(pipeline)
        self._sink = self._pipeline.get_by_name('sink')
        if self._sink is None:
            raise host.HostError('La captura no tiene un receptor de imágenes.')
        if self._pipeline.set_state(Gst.State.PLAYING) == Gst.StateChangeReturn.FAILURE:
            raise host.HostError('No se pudo iniciar la captura de pantalla de KDE.')


HELPER = BASE / 'kwin-helper/build/tandem-kwin-helper'
sesion_conservada = None

# XDisplay envía coordenadas relativas a su espacio de imagen 1280x960,
# incluso cuando el modo de la salida virtual tiene otra resolución.
ANCHO_ENTRADA = 1280
ALTO_ENTRADA = 960
BTN_LEFT = 272


class EntradaTactil:
    """Traduce los eventos de dedo de XDisplay a puntero y clics de KWin."""

    def __init__(self, helper, ancho=ANCHO_ENTRADA, alto=ALTO_ENTRADA):
        self.helper = helper
        self.ancho = ancho
        self.alto = alto
        self.activa = True

    def comando(self, registro):
        """Devuelve los comandos KWin para un registro de entrada conocido."""
        if registro.tlv_type != 7:
            return ()
        x = min(max(registro.field1, 0), self.ancho) / self.ancho
        y = min(max(registro.field2, 0), self.alto) / self.alto
        mover = f'pmove {x:.6f} {y:.6f}\n'
        if registro.field0 == 10:
            return (mover,)
        if registro.field0 == 5:  # dedo abajo: posicionar antes de pulsar
            return (mover, f'button {BTN_LEFT} 1\n')
        if registro.field0 == 6:  # dedo arriba
            return (mover, f'button {BTN_LEFT} 0\n')
        return ()

    def procesar(self, registro):
        if not self.activa:
            return
        comandos = self.comando(registro)
        if not comandos:
            return
        try:
            for comando in comandos:
                self.helper.stdin.write(comando)
            self.helper.stdin.flush()
        except (BrokenPipeError, OSError):
            # El auxiliar puede terminar si el usuario desconecta la pantalla.
            self.activa = False


class PantallaVirtualCerrada(RuntimeError):
    """KDE cerró la pantalla virtual durante la sesión."""


class CambioAExtendida(Exception):
    """KWin necesita crear de nuevo la captura al salir de duplicación."""


def configuracion_pantallas():
    """Detecta cambios relevantes sin depender de IDs inestables de KDE."""
    try:
        salida = subprocess.run(['kscreen-doctor', '-j'], capture_output=True,
                                text=True, timeout=3, check=True)
        salidas = json.loads(salida.stdout)['outputs']
        return tuple(sorted((o['name'], o.get('replicationSource', 0),
                             o.get('enabled', True), o.get('currentModeId'),
                             o.get('pos', {}).get('x'), o.get('pos', {}).get('y'),
                             o.get('rotation'), o.get('scale')) for o in salidas))
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError, AttributeError):
        return None


class MonitorPantallas:
    """Consulta KDE en segundo plano sin detener el envío de imágenes."""

    def __init__(self, intervalo=1.5):
        self.intervalo = intervalo
        self.eventos = queue.Queue(maxsize=1)
        self.detener = threading.Event()
        self.hilo = threading.Thread(target=self._vigilar, daemon=True)

    def iniciar(self):
        self.hilo.start()

    def _vigilar(self):
        while not self.detener.is_set():
            actual = configuracion_pantallas()
            if actual is not None and not self.detener.is_set():
                try:
                    self.eventos.get_nowait()
                except queue.Empty:
                    pass
                self.eventos.put_nowait(actual)
            if self.detener.wait(self.intervalo):
                break

    def leer(self):
        try:
            return self.eventos.get_nowait()
        except queue.Empty:
            return None

    def cerrar(self):
        self.detener.set()


def enviar_fotograma(session, fps=30, on_record=None):
    """Envía un fotograma y respeta el límite de frecuencia entre llamadas."""
    inicio = time.monotonic()
    if on_record is None:
        session.run(frames=1)
    else:
        session.run(frames=1, on_record=on_record)
    tiempo_restante = 1 / fps - (time.monotonic() - inicio)
    if tiempo_restante > 0:
        time.sleep(tiempo_restante)


def main():
    global sesion_conservada
    parser = argparse.ArgumentParser(description='Pantalla virtual KDE para XDisplay')
    parser.add_argument('--segundos', type=int, default=0)
    parser.add_argument('--fps', type=int, default=30, choices=range(1, 61), metavar='1-60', help='Límite de fotogramas por segundo (predeterminado: 30)')
    parser.add_argument('--resolucion', choices=('1280x960', '1024x768'), default='1280x960', help='Resolución experimental de la pantalla virtual')
    parser.add_argument('--estadisticas', action='store_true', help='Mostrar captura y envío cada cinco segundos')
    args = parser.parse_args()
    ancho, alto = map(int, args.resolucion.split('x'))
    if not HELPER.exists():
        subprocess.run(['make', '-C', str(HELPER.parent.parent)], check=True)
    helper = subprocess.Popen([str(HELPER), '--name', 'iDisplayConnect', '--width', str(ancho), '--height', str(alto)],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
    events = queue.Queue()
    threading.Thread(target=lambda: [events.put(line) for line in helper.stdout], daemon=True).start()
    source = None
    session = sesion_conservada
    sesion_conservada = None
    recuperar = False
    monitor = None
    try:
        deadline = time.monotonic() + 10
        node = None
        while node is None and time.monotonic() < deadline:
            try:
                line = events.get(timeout=1).strip()
            except queue.Empty:
                if helper.poll() is not None:
                    raise RuntimeError('El auxiliar de KDE terminó inesperadamente.')
                continue
            print(line, flush=True)
            if line.startswith('created '):
                node = int(line.split()[1])
            elif line.startswith(('failed ', 'error ', 'closed')):
                raise RuntimeError('KDE no pudo crear la pantalla: ' + line)
        if node is None:
            raise RuntimeError('KDE no respondió al crear la pantalla virtual.')
        print('Pantalla virtual creada. Conectando con XDisplay…', flush=True)
        source = CapturaKWin(node, fps=args.fps, width=ancho, height=alto)
        source.start()
        source.next_payload()
        if session is None:
            session = host.HostSession(source=source, fps=args.fps, inject=False)
        else:
            session.source = source
            session._last_sent = None
        def conectar_socket():
            sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            sock.settimeout(10)
            sock.connect('/var/run/usbmuxd')
            return sock
        if session._socket is None:
            print('iPad conectado:', session.connect(socket_factory=conectar_socket), flush=True)
            session._socket.settimeout(None)
        else:
            print('iPad conectado: sesión recuperada', flush=True)
        print('Usa las opciones de pantalla de KDE para duplicar o extender. Ctrl+C para salir.', flush=True)
        entrada = EntradaTactil(helper)
        print('Entrada táctil activa: toca el iPad para controlar el escritorio.', flush=True)
        end = time.monotonic() + args.segundos if args.segundos else None
        configuracion = None
        monitor = MonitorPantallas()
        monitor.iniciar()
        ultimo_informe = time.monotonic()
        ultima_captura = source.frames_captured
        ultimo_envio = session.stats.frames_sent
        while end is None or time.monotonic() < end:
            if helper.poll() is not None:
                raise PantallaVirtualCerrada('La pantalla virtual se cerró en KDE.')
            enviar_fotograma(session, fps=args.fps, on_record=entrada.procesar)
            ahora = time.monotonic()
            if args.estadisticas and ahora - ultimo_informe >= 5:
                segundos = ahora - ultimo_informe
                print(f'Captura: {(source.frames_captured - ultima_captura) / segundos:.1f} fps; '
                      f'envío: {(session.stats.frames_sent - ultimo_envio) / segundos:.1f} fps', flush=True)
                ultimo_informe = ahora
                ultima_captura = source.frames_captured
                ultimo_envio = session.stats.frames_sent
            actual = monitor.leer()
            if actual is not None:
                if configuracion is not None and actual != configuracion:
                    anterior = next((o for o in configuracion if o[0] == 'Virtual-iDisplayConnect'), None)
                    nueva = next((o for o in actual if o[0] == 'Virtual-iDisplayConnect'), None)
                    if anterior and nueva and anterior[1] and not nueva[1]:
                        raise CambioAExtendida()
                    print('Actualizando captura tras cambiar las pantallas…', flush=True)
                    source.close()
                    source = CapturaKWin(node, fps=args.fps, width=ancho, height=alto)
                    session.source = source
                    source.start()
                    source.next_payload()
                    ultima_captura = source.frames_captured
                    ultimo_informe = time.monotonic()
                    ultimo_envio = session.stats.frames_sent
                configuracion = actual
    except (CambioAExtendida, PantallaVirtualCerrada):
        recuperar = session is not None and session._socket is not None
        raise
    except KeyboardInterrupt:
        print('\nSesión terminada.')
    finally:
        if monitor is not None:
            monitor.cerrar()
        if recuperar:
            if source:
                source.close()
            sesion_conservada = session
        elif session:
            session.close()
        elif source:
            source.close()
        helper.terminate()
        try:
            helper.wait(timeout=3)
        except subprocess.TimeoutExpired:
            helper.kill()
            helper.wait()


if __name__ == '__main__':
    try:
        intentos = 0
        while True:
            try:
                main()
                break
            except CambioAExtendida:
                intentos = 0
                print('Reconfigurando pantalla tras un cambio en KDE…', flush=True)
                time.sleep(1)
            except PantallaVirtualCerrada:
                if intentos >= 3:
                    raise
                intentos += 1
                print('Reconfigurando pantalla tras un cambio en KDE…', flush=True)
                time.sleep(1)
    except Exception as error:
        detalle = str(error)
        if 'capture pipeline' in detalle or 'first frame' in detalle:
            detalle = 'No se pudo capturar la pantalla de KDE. Vuelve a conectar el iPad e inténtalo de nuevo.'
        elif isinstance(error, TimeoutError):
            detalle = 'XDisplay no respondió. Abre la aplicación en el iPad y vuelve a intentarlo.'
        if sesion_conservada is not None:
            sesion_conservada.close()
            sesion_conservada = None
        print(f'iDisplayConnect: {detalle}', file=sys.stderr)
        sys.exit(1)

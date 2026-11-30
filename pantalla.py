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
        original = host.capture_pipeline_description
        def pipeline(node_id, width, height, fps):
            return original(node_id, width, height, fps).replace(
                "videoconvert ! ", "videoconvert ! videoscale ! ")
        host.capture_pipeline_description = pipeline
        try:
            super().start()
        finally:
            host.capture_pipeline_description = original

HELPER = BASE / 'kwin-helper/build/tandem-kwin-helper'
sesion_conservada = None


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
    except (OSError, subprocess.SubprocessError, ValueError, KeyError):
        return None


def enviar_fotograma(session, fps=30):
    """Envía un fotograma y respeta el límite de frecuencia entre llamadas."""
    inicio = time.monotonic()
    session.run(frames=1)
    tiempo_restante = 1 / fps - (time.monotonic() - inicio)
    if tiempo_restante > 0:
        time.sleep(tiempo_restante)


def main():
    global sesion_conservada
    parser = argparse.ArgumentParser(description='Pantalla virtual KDE para XDisplay')
    parser.add_argument('--segundos', type=int, default=0)
    parser.add_argument('--fps', type=int, default=30, choices=range(1, 61), metavar='1-60', help='Límite de fotogramas por segundo (predeterminado: 30)')
    parser.add_argument('--estadisticas', action='store_true', help='Mostrar captura y envío cada cinco segundos')
    args = parser.parse_args()
    if not HELPER.exists():
        subprocess.run(['make', '-C', str(HELPER.parent.parent)], check=True)
    helper = subprocess.Popen([str(HELPER), '--name', 'iDisplayConnect', '--width', '1280', '--height', '960'],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
    events = queue.Queue()
    threading.Thread(target=lambda: [events.put(line) for line in helper.stdout], daemon=True).start()
    source = None
    session = sesion_conservada
    sesion_conservada = None
    recuperar = False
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
        source = CapturaKWin(node, fps=args.fps)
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
        end = time.monotonic() + args.segundos if args.segundos else None
        configuracion = configuracion_pantallas()
        proxima_revision = time.monotonic() + 1.5
        ultimo_informe = time.monotonic()
        ultima_captura = source.frames_captured
        ultimo_envio = session.stats.frames_sent
        while end is None or time.monotonic() < end:
            if helper.poll() is not None:
                raise RuntimeError('La pantalla virtual se cerró en KDE.')
            enviar_fotograma(session, fps=args.fps)
            ahora = time.monotonic()
            if args.estadisticas and ahora - ultimo_informe >= 5:
                segundos = ahora - ultimo_informe
                print(f'Captura: {(source.frames_captured - ultima_captura) / segundos:.1f} fps; '
                      f'envío: {(session.stats.frames_sent - ultimo_envio) / segundos:.1f} fps', flush=True)
                ultimo_informe = ahora
                ultima_captura = source.frames_captured
                ultimo_envio = session.stats.frames_sent
            if time.monotonic() >= proxima_revision:
                actual = configuracion_pantallas()
                proxima_revision = time.monotonic() + 1.5
                if actual is not None and configuracion is not None and actual != configuracion:
                    anterior = next((o for o in configuracion if o[0] == 'Virtual-iDisplayConnect'), None)
                    nueva = next((o for o in actual if o[0] == 'Virtual-iDisplayConnect'), None)
                    if anterior and nueva and anterior[1] and not nueva[1]:
                        raise CambioAExtendida()
                    print('Actualizando captura tras cambiar las pantallas…', flush=True)
                    source.close()
                    source = CapturaKWin(node, fps=args.fps)
                    session.source = source
                    source.start()
                    source.next_payload()
                    ultima_captura = source.frames_captured
                    ultimo_informe = time.monotonic()
                    ultimo_envio = session.stats.frames_sent
                if actual is not None:
                    configuracion = actual
    except (CambioAExtendida, RuntimeError) as error:
        if isinstance(error, CambioAExtendida) or str(error) == 'La pantalla virtual se cerró en KDE.':
            recuperar = session is not None and session._socket is not None
        raise
    except KeyboardInterrupt:
        print('\nSesión terminada.')
    finally:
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
            except RuntimeError as error:
                if str(error) != 'La pantalla virtual se cerró en KDE.' or intentos >= 3:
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

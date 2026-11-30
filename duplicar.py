#!/usr/bin/env python3
"""Modo antiguo experimental de duplicación con Spectacle; se conserva como referencia."""
import argparse
import pathlib
import subprocess
import sys
import tempfile
import time

BASE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / 'hashi' / 'python'))
from PIL import Image
import hashi_host as host
import hashi_jpeg as jpeg


class CapturaKDE(host.FrameSource):
    def __init__(self):
        self.temp = tempfile.TemporaryDirectory(prefix='ipad-captura-')
        self.path = pathlib.Path(self.temp.name) / 'pantalla.png'

    def next_payload(self):
        resultado = subprocess.run(['spectacle', '-b', '-n', '-m', '-p', '-o', str(self.path)],
                                   capture_output=True, text=True, timeout=15)
        if resultado.returncode or not self.path.exists():
            raise RuntimeError('No se pudo capturar la pantalla: ' + resultado.stderr.strip())
        with Image.open(self.path) as captura:
            # La pantalla completa se adapta al formato 4:3 del iPad.
            marco = captura.convert('RGB').resize((1280, 960), Image.Resampling.LANCZOS)
        self.path.unlink()
        return jpeg.encode_frame(marco)

    def close(self):
        self.temp.cleanup()


def main():
    parser = argparse.ArgumentParser(description='Duplicar la pantalla KDE en XDisplay por USB')
    parser.add_argument('--segundos', type=int, default=0, help='Detener después de este tiempo; 0 mantiene la sesión abierta')
    args = parser.parse_args()
    source = CapturaKDE()
    session = host.HostSession(source=source, fps=5, inject=False)
    try:
        print('Conectando con XDisplay…', flush=True)
        print('Conectado. Pulsa Ctrl+C para terminar.', session.connect(), flush=True)
        fin = time.monotonic() + args.segundos if args.segundos else None
        while fin is None or time.monotonic() < fin:
            session.run(frames=1)
    except KeyboardInterrupt:
        print('\nSesión terminada.')
    finally:
        session.close()


if __name__ == '__main__':
    main()

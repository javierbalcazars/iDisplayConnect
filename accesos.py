"""Lista local de aplicaciones visibles en la botonera del iPad."""
import json
import os
from pathlib import Path
import tempfile

MAX_ACCESOS = 12


def ruta_configuracion():
    base = os.environ.get('XDG_CONFIG_HOME')
    if not base or not os.path.isabs(base):
        base = str(Path.home() / '.config')
    return Path(base) / 'iDisplayConnect' / 'accesos.json'


def leer_accesos():
    try:
        datos = json.loads(ruta_configuracion().read_text(encoding='utf-8'))
        if not isinstance(datos, list):
            return []
        return [x for x in datos if isinstance(x, str) and x.endswith('.desktop') and '/' not in x and '\\' not in x][:MAX_ACCESOS]
    except (OSError, ValueError):
        return []


def guardar_accesos(ids):
    if len(ids) > MAX_ACCESOS or len(set(ids)) != len(ids) or any(not isinstance(x, str) or not x.endswith('.desktop') or '/' in x or '\\' in x for x in ids):
        raise ValueError('Lista de aplicaciones no válida')
    destino = ruta_configuracion()
    destino.parent.mkdir(parents=True, exist_ok=True)
    fd, temporal = tempfile.mkstemp(prefix='.accesos-', dir=destino.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as archivo:
            json.dump(ids, archivo, ensure_ascii=False, indent=2)
            archivo.write('\n')
        os.replace(temporal, destino)
    finally:
        if os.path.exists(temporal):
            os.unlink(temporal)


def buscar_aplicacion(identificador):
    """Devuelve la aplicación instalada, o None si ya no existe."""
    from gi.repository import Gio
    try:
        return Gio.DesktopAppInfo.new(identificador)
    except (TypeError, ValueError):
        return None

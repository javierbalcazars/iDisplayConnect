#!/usr/bin/env python3
"""Comprueba si libimobiledevice reconoce algún dispositivo iOS por USB."""
import shutil
import subprocess
import sys


def ejecutar(*comando):
    try:
        return subprocess.run(comando, capture_output=True, text=True, timeout=10)
    except subprocess.TimeoutExpired:
        print('La consulta al dispositivo tardó demasiado. Revisa el cable y vuelve a intentarlo.')
        sys.exit(1)


def main():
    if not shutil.which('idevice_id') or not shutil.which('ideviceinfo'):
        print('Faltan idevice_id o ideviceinfo. Instala libimobiledevice y usbmuxd.')
        return 1
    resultado = ejecutar('idevice_id', '-l')
    if resultado.returncode:
        print('No se pudo consultar usbmuxd:', resultado.stderr.strip() or 'error desconocido')
        return 1
    dispositivos = resultado.stdout.splitlines()
    if not dispositivos:
        print('No se encontró ningún dispositivo iOS. Revisa el cable, desbloquea el iPad y acepta «Confiar» si aparece.')
        return 1
    for identificador in dispositivos:
        info = ejecutar('ideviceinfo', '-u', identificador, '-s')
        if info.returncode:
            print('Dispositivo detectado, pero no se pudo consultar su información.')
            print(info.stderr.strip())
            continue
        datos = dict(linea.split(': ', 1) for linea in info.stdout.splitlines() if ': ' in linea)
        print('Dispositivo reconocido por USB')
        for etiqueta, clave in [('Nombre', 'DeviceName'), ('Tipo', 'DeviceClass'), ('Modelo', 'ProductType'), ('Versión de iOS', 'ProductVersion')]:
            print(f'  {etiqueta}: {datos.get(clave, "desconocido")}')
    print('\nLa detección USB no confirma la conexión con una aplicación del iPad.')
    return 0


if __name__ == '__main__':
    sys.exit(main())

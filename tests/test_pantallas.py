"""Verifica la lectura de KDE y la consulta fuera del hilo de vídeo."""
import json
import subprocess
import threading
import unittest
from unittest.mock import Mock, patch
import pantalla


class ConfiguracionTest(unittest.TestCase):
    def test_lee_y_ordena_pantallas(self):
        salida = {'outputs': [
            {'name': 'Virtual-iDisplayConnect', 'id': 8, 'replicationSource': 2, 'pos': {'x': 1920, 'y': 0}},
            {'name': 'eDP-1', 'id': 2, 'enabled': True, 'pos': {'x': 0, 'y': 0}},
        ]}
        with patch('pantalla.subprocess.run', return_value=Mock(stdout=json.dumps(salida))) as ejecutar:
            resultado = pantalla.configuracion_pantallas()
        self.assertEqual([p[0] for p in resultado], ['Virtual-iDisplayConnect', 'eDP-1'])
        self.assertEqual(resultado[0][1], 2)
        self.assertEqual(resultado[0][4:6], (1920, 0))
        ejecutar.assert_called_once()

    def test_fallos_y_datos_invalidos_no_se_interpretan_como_cambio(self):
        for resultado in ('no json', '{}', '{"outputs": [null]}'):
            with self.subTest(resultado=resultado), patch('pantalla.subprocess.run', return_value=Mock(stdout=resultado)):
                self.assertIsNone(pantalla.configuracion_pantallas())
        with patch('pantalla.subprocess.run', side_effect=subprocess.TimeoutExpired('kscreen-doctor', 3)):
            self.assertIsNone(pantalla.configuracion_pantallas())

    def test_consulta_lenta_no_bloquea_lectura(self):
        empezo = threading.Event()
        liberar = threading.Event()
        def consulta():
            empezo.set()
            liberar.wait(2)
            return (('eDP-1', 0),)
        with patch('pantalla.configuracion_pantallas', side_effect=consulta):
            monitor = pantalla.MonitorPantallas(intervalo=10)
            monitor.iniciar()
            self.assertTrue(empezo.wait(1))
            self.assertIsNone(monitor.leer())
            liberar.set()
            monitor.cerrar()
            monitor.hilo.join(2)
            self.assertFalse(monitor.hilo.is_alive())


if __name__ == '__main__':
    unittest.main()

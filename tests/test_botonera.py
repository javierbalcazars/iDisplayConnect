"""Pruebas de la botonera y sus accesos configurables."""
import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import accesos
import dock


class AccesosTest(unittest.TestCase):
    def test_guardar_y_leer_sin_tocar_configuracion_del_usuario(self):
        with tempfile.TemporaryDirectory() as temporal, patch.dict(os.environ, {'XDG_CONFIG_HOME': temporal}):
            self.assertEqual(accesos.leer_accesos(), [])
            accesos.guardar_accesos(['org.kde.kate.desktop'])
            self.assertEqual(accesos.leer_accesos(), ['org.kde.kate.desktop'])
            with self.assertRaises(ValueError):
                accesos.guardar_accesos(['../invalido.desktop'])
            self.assertEqual(accesos.leer_accesos(), ['org.kde.kate.desktop'])

    def test_limites_y_tap_valido(self):
        self.assertEqual(dock.en_boton(48, 145, 1), 0)
        self.assertIsNone(dock.en_boton(48 + dock.ANCHO_BOTON, 145, 1))
        source = dock.Botonera()
        app = Mock()
        source.apps = [('org.example.App.desktop', app)]
        evento = lambda tipo, x, y: SimpleNamespace(tlv_type=7, field0=tipo, field1=x, field2=y)
        with patch('dock.subprocess.Popen') as lanzar:
            source.evento(evento(5, 60, 160))
            source.evento(evento(6, 60, 160))
            lanzar.assert_called_once()
            self.assertEqual(lanzar.call_args.args[0], ['gtk-launch', 'org.example.App.desktop'])
            self.assertNotIn('PYTHONPATH', lanzar.call_args.kwargs['env'])
            self.assertEqual(lanzar.call_args.kwargs['stdout'], dock.subprocess.DEVNULL)
            self.assertEqual(lanzar.call_args.kwargs['stderr'], dock.subprocess.DEVNULL)
            source.evento(evento(6, 60, 160))
            self.assertEqual(lanzar.call_count, 1)

    def test_no_lanza_si_el_acceso_cambio_durante_el_toque(self):
        source = dock.Botonera()
        source.apps = [('original.desktop', Mock())]
        with patch('dock.subprocess.Popen') as lanzar:
            source.evento(SimpleNamespace(tlv_type=7, field0=5, field1=60, field2=160))
            source.apps = [('otro.desktop', Mock())]
            source.evento(SimpleNamespace(tlv_type=7, field0=6, field1=60, field2=160))
            lanzar.assert_not_called()

    def test_editar_y_agregar_quitar_desde_la_botonera(self):
        with tempfile.TemporaryDirectory() as temporal, patch.dict(os.environ, {'XDG_CONFIG_HOME': temporal}):
            source = dock.Botonera()
            source.actualizar()
            app = Mock()
            app.get_id.return_value = 'org.example.Prueba.desktop'
            source.modo = 'elegir'
            source.disponibles = [app]
            def tocar(x, y):
                for tipo in (5, 6):
                    source.evento(SimpleNamespace(tlv_type=7, field0=tipo, field1=x, field2=y))
            tocar(60, 160)
            self.assertEqual(accesos.leer_accesos(), ['org.example.Prueba.desktop'])
            self.assertEqual(source.modo, 'editar')
            tocar(60, 160)
            self.assertEqual(accesos.leer_accesos(), [])

    def test_no_lanza_si_se_suelta_fuera(self):
        source = dock.Botonera()
        source.apps = [('org.example.App.desktop', Mock())]
        with patch('dock.subprocess.Popen') as lanzar:
            source.evento(SimpleNamespace(tlv_type=7, field0=5, field1=60, field2=160))
            source.evento(SimpleNamespace(tlv_type=7, field0=6, field1=1, field2=1))
            lanzar.assert_not_called()


if __name__ == '__main__':
    unittest.main()

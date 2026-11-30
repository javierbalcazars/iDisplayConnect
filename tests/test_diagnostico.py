"""Comprueba avisos de requisitos sin depender del sistema de prueba."""
import os
import unittest
from unittest.mock import Mock, patch
import diagnostico


class DiagnosticoTest(unittest.TestCase):
    def setUp(self):
        self.gi = Mock()
        self.gst = Mock()
        self.gst.ElementFactory.find.return_value = object()
        self.otros = Mock()
        def importar(nombre):
            if nombre == 'gi':
                return self.gi
            if nombre == 'gi.repository.Gst':
                return self.gst
            return self.otros
        self.importar = importar
        self.entorno = patch.dict(os.environ, {'XDG_SESSION_TYPE': 'wayland', 'XDG_CURRENT_DESKTOP': 'KDE', 'IDISPLAY_APPIMAGE': '0'})
        self.entorno.start()
        self.addCleanup(self.entorno.stop)

    def test_sin_faltantes_no_genera_avisos(self):
        with patch.object(diagnostico.importlib, 'import_module', side_effect=self.importar), patch.object(diagnostico.shutil, 'which', return_value='/usr/bin/ejecutable'):
            self.assertEqual(diagnostico.comprobar(), [])

    def test_appimage_usa_la_version_de_python_del_sistema(self):
        with patch.dict(os.environ, {'IDISPLAY_APPIMAGE': '1'}), patch.object(diagnostico.sys, 'version_info', (3, 13, 0)), patch.object(diagnostico.importlib, 'import_module', side_effect=self.importar), patch.object(diagnostico.shutil, 'which', return_value='/usr/bin/ejecutable'):
            self.assertEqual(diagnostico.comprobar(), [])

    def test_identifica_elemento_faltante_y_executable(self):
        self.gst.ElementFactory.find.side_effect = lambda n: None if n == 'pipewiresrc' else object()
        with patch.object(diagnostico.importlib, 'import_module', side_effect=self.importar), patch.object(diagnostico.shutil, 'which', side_effect=lambda n: None if n == 'usbmuxd' else '/usr/bin/ejecutable'):
            problemas = diagnostico.comprobar()
        self.assertTrue(any('pipewiresrc' in p for p in problemas))
        self.assertTrue(any('usbmuxd' in p for p in problemas))

    def test_informa_entorno_grafico_incompatible(self):
        with patch.dict(os.environ, {'XDG_SESSION_TYPE': 'x11'}), patch.object(diagnostico.importlib, 'import_module', side_effect=self.importar), patch.object(diagnostico.shutil, 'which', return_value='/usr/bin/ejecutable'):
            self.assertTrue(any('Wayland' in p for p in diagnostico.comprobar()))


if __name__ == '__main__':
    unittest.main()

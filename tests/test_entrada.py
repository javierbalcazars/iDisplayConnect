"""Eventos táctiles de XDisplay para el modo Pantalla."""
from types import SimpleNamespace
from unittest.mock import Mock
import unittest

import pantalla


def evento(tipo, x, y, tlv_type=7):
    return SimpleNamespace(tlv_type=tlv_type, field0=tipo, field1=x, field2=y)


class EntradaTactilTest(unittest.TestCase):
    def setUp(self):
        self.helper = Mock()
        self.entrada = pantalla.EntradaTactil(self.helper)

    def test_movimiento_convierte_coordenadas_a_fracciones(self):
        self.assertEqual(self.entrada.comando(evento(10, 640, 240)),
                         ('pmove 0.500000 0.250000\n',))

    def test_toque_mueve_antes_de_presionar_y_soltar(self):
        self.assertEqual(self.entrada.comando(evento(5, 320, 480)),
                         ('pmove 0.250000 0.500000\n', 'button 272 1\n'))
        self.assertEqual(self.entrada.comando(evento(6, 320, 480)),
                         ('pmove 0.250000 0.500000\n', 'button 272 0\n'))

    def test_coordenadas_se_limitan_a_la_pantalla(self):
        self.assertEqual(self.entrada.comando(evento(10, -12, 2000)),
                         ('pmove 0.000000 1.000000\n',))

    def test_ignora_tipos_y_eventos_no_reconocidos(self):
        self.assertEqual(self.entrada.comando(evento(10, 0, 0, tlv_type=3)), ())
        self.assertEqual(self.entrada.comando(evento(99, 0, 0)), ())

    def test_envia_comandos_y_vacia_el_buffer(self):
        self.entrada.procesar(evento(5, 0, 0))
        self.helper.stdin.write.assert_any_call('pmove 0.000000 0.000000\n')
        self.helper.stdin.write.assert_any_call('button 272 1\n')
        self.helper.stdin.flush.assert_called_once_with()

    def test_error_de_escritura_desactiva_la_entrada(self):
        self.helper.stdin.write.side_effect = BrokenPipeError
        self.entrada.procesar(evento(10, 0, 0))
        self.assertFalse(self.entrada.activa)
        self.helper.stdin.write.reset_mock()
        self.entrada.procesar(evento(10, 1, 1))
        self.helper.stdin.write.assert_not_called()


if __name__ == '__main__':
    unittest.main()

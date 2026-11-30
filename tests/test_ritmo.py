"""Comprueba la cadencia del bucle de transmisión."""
import unittest
from unittest.mock import Mock, patch
import pantalla


class RitmoTest(unittest.TestCase):
    def test_espera_el_resto_del_intervalo(self):
        session = Mock()
        with patch('pantalla.time.monotonic', side_effect=[10.0, 10.02]), patch('pantalla.time.sleep') as dormir:
            pantalla.enviar_fotograma(session, fps=10)
        session.run.assert_called_once_with(frames=1)
        self.assertAlmostEqual(dormir.call_args.args[0], 0.08)

    def test_no_espera_si_el_envio_ya_tardo_mas_del_intervalo(self):
        with patch('pantalla.time.monotonic', side_effect=[10.0, 10.2]), patch('pantalla.time.sleep') as dormir:
            pantalla.enviar_fotograma(Mock(), fps=10)
        dormir.assert_not_called()


if __name__ == '__main__':
    unittest.main()

"""Regressioni UI aggiuntive per le schede e l'ottimizzazione esplicita."""

import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest


class TestInterfacciaSIM05(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file(str(Path(__file__).with_name("app.py")), default_timeout=20).run()
        self.assertFalse(self.app.exception)

    def test_conteggio_e_grafici(self):
        self.assertEqual(len(self.app.get("plotly_chart")),5)
        self.assertEqual(len(self.app.metric),3)

    def test_ottimizzazione_non_modifica_a_o_b_e_applicazione_esplicita(self):
        a = self.app.number_input(key="A_numero").value
        b = self.app.number_input(key="B_numero").value
        mescole_b = [self.app.selectbox(key=f"B_mescola_{i}").value for i in range(b+1)]
        self.app.button(key="cerca_ottimo").click().run()
        self.assertFalse(self.app.exception)
        r = self.app.session_state["ottimo_salvato"][1]
        self.assertEqual(self.app.number_input(key="A_numero").value,a)
        self.assertEqual(self.app.number_input(key="B_numero").value,b)
        self.app.button(key="applica_ottimo_A").click().run()
        self.assertFalse(self.app.exception)
        self.assertEqual(self.app.number_input(key="A_numero").value,len(r.soste))
        self.assertEqual([self.app.number_input(key=f"A_sosta_{i}").value for i in range(len(r.soste))],list(r.soste))
        self.assertEqual([self.app.selectbox(key=f"A_mescola_{i}").value for i in range(len(r.mescole))],list(r.mescole))
        self.assertEqual(self.app.number_input(key="B_numero").value,b)
        self.assertEqual([self.app.selectbox(key=f"B_mescola_{i}").value for i in range(b+1)],mescole_b)

    def test_ricerca_tre_giri_con_manuale_non_valido_e_risultato_scaduto(self):
        self.app.number_input(key="numero_giri").set_value(3).run()
        self.assertTrue(self.app.error)  # I pit stop manuali precedenti sono incompatibili.
        self.app.button(key="cerca_ottimo").click().run()
        self.assertFalse(self.app.exception)
        r = self.app.session_state["ottimo_salvato"][1]
        self.assertEqual(r.strategie_valutate,48)
        self.assertAlmostEqual(r.risultato.tempo_totale,268.8)
        self.app.number_input(key="perdita_box").set_value(0.0).run()
        self.assertFalse(any(b.key == "applica_ottimo_A" for b in self.app.button))
        self.app.button(key="cerca_ottimo").click().run()
        r = self.app.session_state["ottimo_salvato"][1]
        self.assertEqual((r.soste,r.mescole),((1,2),("Soft","Soft","Soft")))
        self.assertAlmostEqual(r.risultato.tempo_totale,268.5)
        self.app.button(key="applica_ottimo_B").click().run()
        self.assertFalse(self.app.exception)
        self.assertEqual(self.app.number_input(key="B_numero").value,2)
        self.assertEqual([self.app.number_input(key=f"B_sosta_{i}").value for i in range(2)],[1,2])
        self.assertEqual(self.app.selectbox(key="A_mescola_0").value,"Medium")

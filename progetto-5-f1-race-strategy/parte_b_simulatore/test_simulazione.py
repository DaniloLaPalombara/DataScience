"""Test del modello, eseguibili senza installare Streamlit."""

import unittest
from simulazione import ParametriMescola, formatta_tempo, simula_strategia


class TestSimulazione(unittest.TestCase):
    def setUp(self):
        self.parametri = {"Soft": ParametriMescola(-0.5, 0.1),
                          "Medium": ParametriMescola(0, 0.06),
                          "Hard": ParametriMescola(0.5, 0.035)}

    def test_senza_soste(self):
        r = simula_strategia(3, 90, self.parametri, [], ["Soft"], 22)
        self.assertAlmostEqual(r.tempo_totale, 89.5 + 89.6 + 89.7)
        self.assertEqual([g.eta_gomma for g in r.giri], [0, 1, 2])
        self.assertEqual(r.tempo_box, 0)

    def test_sosta_e_reset(self):
        r = simula_strategia(4, 90, self.parametri, [2], ["Soft", "Hard"], 22)
        self.assertEqual([g.mescola for g in r.giri], ["Soft", "Soft", "Hard", "Hard"])
        self.assertEqual([g.eta_gomma for g in r.giri], [0, 1, 0, 1])
        self.assertTrue(r.giri[1].pit_stop)
        self.assertAlmostEqual(r.tempo_totale, 89.5 + 89.6 + 90.5 + 90.535 + 22)
        self.assertAlmostEqual(r.giri[-1].cumulativo, r.tempo_totale)

    def test_input_non_validi(self):
        for soste in ([0], [5], [3, 1], [1, 1]):
            with self.subTest(soste=soste), self.assertRaises(ValueError):
                simula_strategia(5, 90, self.parametri, soste, ["Medium"] * (len(soste) + 1), 22)

    def test_giro_unico(self):
        r = simula_strategia(1, 90, self.parametri, [], ["Medium"], 22)
        self.assertEqual(r.tempo_totale, 90)

    def test_sosta_stessa_mescola(self):
        r = simula_strategia(3, 90, self.parametri, [1], ["Soft", "Soft"], 22)
        self.assertEqual([g.eta_gomma for g in r.giri], [0, 0, 1])

    def test_formattazione(self):
        self.assertEqual(formatta_tempo(3661.234), "01:01:01.234")
        self.assertEqual(formatta_tempo(59.9999), "00:01:00.000")


    def test_esempio_1_input_output_richiesto(self):
        """Tre giri su Soft, senza soste: verifica ogni giro e il totale atteso."""
        risultato = simula_strategia(3, 90.0, self.parametri, [], ["Soft"], 22.0)
        for giro, atteso in zip(risultato.giri, [89.5, 89.6, 89.7]):
            self.assertAlmostEqual(giro.passo, atteso, places=9)
            self.assertAlmostEqual(giro.tempo_giro, atteso, places=9)
        self.assertEqual(len(risultato.giri), 3)
        self.assertAlmostEqual(risultato.tempo_pista, 268.8, places=9)
        self.assertAlmostEqual(risultato.tempo_box, 0.0, places=9)
        self.assertAlmostEqual(risultato.tempo_totale, 268.8, places=9)

    def test_esempio_2_input_output_richiesto(self):
        """Soft-Hard con pit stop dopo il secondo giro: tempi e reset dell'età."""
        risultato = simula_strategia(4, 90.0, self.parametri, [2], ["Soft", "Hard"], 22.0)
        self.assertEqual(len(risultato.giri), 4)
        for giro, atteso in zip(risultato.giri, [89.5, 89.6, 90.5, 90.535]):
            self.assertAlmostEqual(giro.passo, atteso, places=9)
        self.assertAlmostEqual(risultato.tempo_pista, 360.135, places=9)
        self.assertAlmostEqual(risultato.tempo_box, 22.0, places=9)
        self.assertAlmostEqual(risultato.tempo_totale, 382.135, places=9)
        self.assertEqual([g.eta_gomma for g in risultato.giri], [0, 1, 0, 1])
        self.assertEqual([g.pit_stop for g in risultato.giri], [False, True, False, False])
        self.assertAlmostEqual(risultato.giri[1].tempo_giro, 111.6, places=9)


if __name__ == "__main__":
    unittest.main()

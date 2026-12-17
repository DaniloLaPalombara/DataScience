"""Verifica il distacco cumulativo e la sensibilità sul modello invariato."""

import unittest
from simulazione import ParametriMescola, simula_strategia
from analisi import analizza_sensibilita, distacco_cumulativo


class TestAnalisi(unittest.TestCase):
    def setUp(self):
        self.p = {"Soft": ParametriMescola(-0.5, 0.1),
                  "Medium": ParametriMescola(0, 0.06),
                  "Hard": ParametriMescola(0.5, 0.035)}

    def simula(self, n, soste, mescole, box=22):
        return simula_strategia(n, 90, self.p, soste, mescole, box)

    def test_italy_53_giri_riferimento(self):
        a = self.simula(53, [28], ["Medium", "Hard"])
        b = self.simula(53, [19, 38], ["Soft", "Medium", "Hard"])
        self.assertAlmostEqual(a.tempo_pista, 4815.680, places=9)
        self.assertAlmostEqual(b.tempo_pista, 4799.035, places=9)
        s = analizza_sensibilita(a, b)
        self.assertEqual((s.soste_a, s.soste_b), (1, 2))
        self.assertEqual(s.stato, "equilibrio")
        self.assertAlmostEqual(s.equilibrio, 16.645, places=9)
        ta, tb = s.tempi(22)
        self.assertAlmostEqual(ta, a.tempo_totale, places=9)
        self.assertAlmostEqual(tb, b.tempo_totale, places=9)
        self.assertAlmostEqual(tb - ta, 5.355, places=9)
        ta, tb = s.tempi(s.equilibrio)
        self.assertAlmostEqual(ta, tb, places=9)
        giri, distacchi = distacco_cumulativo(a, b)
        self.assertEqual(giri, list(range(54)))
        self.assertAlmostEqual(distacchi[-1], 5.355, places=9)

    def test_distacco_include_box_nel_giro_della_sosta(self):
        a = self.simula(3, [1], ["Medium", "Medium"])
        b = self.simula(3, [], ["Medium"])
        _, distacchi = distacco_cumulativo(a, b)
        self.assertEqual(distacchi[0], 0)
        self.assertAlmostEqual(distacchi[1], -22.0, places=9)
        self.assertAlmostEqual(distacchi[-1], b.tempo_totale - a.tempo_totale, places=9)

    def test_stesso_numero_soste_parallele(self):
        a = self.simula(3, [1], ["Soft", "Soft"])
        b = self.simula(3, [2], ["Hard", "Hard"])
        s = analizza_sensibilita(a, b)
        self.assertEqual(s.stato, "parallele")
        self.assertIsNone(s.equilibrio)
        self.assertAlmostEqual(s.tempi(0)[1] - s.tempi(0)[0], s.tempi(120)[1] - s.tempi(120)[0])

    def test_stesso_numero_soste_coincidenti(self):
        a = self.simula(3, [], ["Medium"])
        s = analizza_sensibilita(a, a)
        self.assertEqual(s.stato, "coincidenti")
        self.assertIsNone(s.equilibrio)
        self.assertEqual(s.tempi(0)[0], s.tempi(120)[1])

    def test_equilibrio_fuori_intervallo(self):
        a = self.simula(53, [28], ["Medium", "Hard"])
        b = self.simula(53, [19, 38], ["Soft", "Medium", "Hard"])
        s = analizza_sensibilita(a, b, 0, 10)
        self.assertEqual(s.stato, "fuori_intervallo")
        self.assertIsNone(s.equilibrio)

    def test_equilibrio_agli_estremi(self):
        # Degrado nullo e stesso passo: una sosta in più conviene soltanto a costo zero (parità).
        p = {"Medium": ParametriMescola(0, 0)}
        a = simula_strategia(3, 90, p, [], ["Medium"], 22)
        b = simula_strategia(3, 90, p, [1], ["Medium", "Medium"], 22)
        s = analizza_sensibilita(a, b)
        self.assertEqual(s.stato, "equilibrio")
        self.assertEqual(s.equilibrio, 0)
        # Il punto di riferimento Italy è incluso anche quando è sull'estremo superiore.
        a = self.simula(53, [28], ["Medium", "Hard"])
        b = self.simula(53, [19, 38], ["Soft", "Medium", "Hard"])
        self.assertAlmostEqual(analizza_sensibilita(a, b, 0, 16.645).equilibrio, 16.645)

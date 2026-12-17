"""Test di ricerca esaustiva, formula chiusa e verifica indipendente."""

import itertools
import math
import unittest
from unittest.mock import patch
from simulazione import MESCOLE, ParametriMescola, simula_strategia
from ottimizzazione import ottimizza_strategia, tempo_stint


class TestOttimizzazione(unittest.TestCase):
    def setUp(self):
        self.p = {"Soft": ParametriMescola(-0.5, 0.1),
                  "Medium": ParametriMescola(0, 0.06),
                  "Hard": ParametriMescola(0.5, 0.035)}

    def test_esempio_1_22_secondi(self):
        r = ottimizza_strategia(3, 90, self.p, 22, 2)
        self.assertEqual(r.soste, ())
        self.assertEqual(r.mescole, ("Soft",))
        self.assertAlmostEqual(r.risultato.tempo_totale, 268.8, places=9)
        self.assertEqual(r.strategie_valutate, 48)

    def test_esempio_2_zero_secondi(self):
        r = ottimizza_strategia(3, 90, self.p, 0, 2)
        self.assertEqual(r.soste, (1, 2))
        self.assertEqual(r.mescole, ("Soft", "Soft", "Soft"))
        self.assertAlmostEqual(r.risultato.tempo_totale, 268.5, places=9)
        self.assertEqual([g.eta_gomma for g in r.risultato.giri], [0, 0, 0])
        self.assertEqual(r.strategie_valutate, 48)

    def test_formula_chiusa_contro_modello_originale(self):
        for m in MESCOLE:
            for n in (1, 2, 53, 100):
                with self.subTest(m=m, n=n):
                    r = simula_strategia(n, 90, self.p, [], [m], 22)
                    self.assertAlmostEqual(tempo_stint(n, 90, self.p[m]), r.tempo_pista, places=8)

    def test_conteggi_limiti_e_giro_unico(self):
        for n in (1, 2, 3, 17, 100):
            for massimo in (0, 1, 2):
                with self.subTest(n=n, massimo=massimo):
                    r = ottimizza_strategia(n, 90, self.p, 22, massimo)
                    self.assertEqual(r.strategie_valutate, sum(math.comb(n-1, k)*3**(k+1)
                                                             for k in range(min(n-1, massimo)+1)))
                    self.assertLessEqual(len(r.soste), min(n-1, massimo))
        self.assertEqual(ottimizza_strategia(1, 90, self.p, 0, 2).soste, ())

    def test_confronto_contro_ricerca_giro_per_giro(self):
        # Oracolo indipendente: solo nei test si simulano tutti i candidati.
        for n, box in ((4, 0), (5, 0.21), (6, 22)):
            r = ottimizza_strategia(n, 90, self.p, box, 2)
            candidati = []
            for k in range(min(2, n-1)+1):
                for soste in itertools.combinations(range(1, n), k):
                    for mescole in itertools.product(MESCOLE, repeat=k+1):
                        t = simula_strategia(n, 90, self.p, list(soste), list(mescole), box).tempo_totale
                        candidati.append(t)
            self.assertEqual(r.strategie_valutate, len(candidati))
            self.assertAlmostEqual(r.risultato.tempo_totale, min(candidati), places=8)

    def test_parita_preferisce_meno_soste_e_soft(self):
        p = {m: ParametriMescola(0, 0) for m in MESCOLE}
        r = ottimizza_strategia(3, 90, p, 0, 2)
        self.assertEqual((r.soste, r.mescole), ((), ("Soft",)))

    def test_parita_ulteriore_preferisce_posizioni_lessicografiche(self):
        p = {m: ParametriMescola(0, 0.1) for m in MESCOLE}
        # Una sosta è più veloce di 0 e 2; giro 1 e 2 sono a pari merito.
        r = ottimizza_strategia(3, 90, p, 0.15, 2)
        self.assertEqual((r.soste, r.mescole), ((1,), ("Soft", "Soft")))

    def test_simulatore_originale_chiamato_una_sola_volta(self):
        with patch("ottimizzazione.simula_strategia", wraps=simula_strategia) as spy:
            r = ottimizza_strategia(53, 90, self.p, 22, 2)
            spy.assert_called_once()
            self.assertAlmostEqual(r.tempo_formula, r.risultato.tempo_totale, places=8)

    def test_input_non_validi(self):
        for n, base, box, k in [(0,90,22,2), (3,0,22,2), (3,90,-1,2), (3,90,22,3), (3,90,float('nan'),2), (3,90,22,1.5)]:
            with self.subTest(n=n,base=base,box=box,k=k), self.assertRaises(ValueError):
                ottimizza_strategia(n,base,self.p,box,k)
        with self.assertRaises(ValueError):
            ottimizza_strategia(3,90,{"Soft": self.p["Soft"]},22,2)

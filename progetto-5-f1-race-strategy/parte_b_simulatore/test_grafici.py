"""Controlli sulle curve e sui marcatori, senza interfaccia grafica o browser."""

import unittest
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from analisi import analizza_sensibilita
from grafici import (COLORI_MESCOLE, crea_grafico_passo, crea_grafico_distacco,
                     crea_grafico_sensibilita, separa_stint)
from simulazione import ParametriMescola, simula_strategia


class TestGrafici(unittest.TestCase):
    def setUp(self):
        p = {"Soft": ParametriMescola(-0.5, 0.1), "Medium": ParametriMescola(0, 0.06),
             "Hard": ParametriMescola(0.5, 0.035)}
        self.a = simula_strategia(4, 90, p, [1, 2], ["Soft", "Soft", "Hard"], 22)
        self.b = simula_strategia(4, 90, p, [1], ["Medium", "Hard"], 22)

    def test_passo_stint_colori_stili_e_marcatori(self):
        self.assertEqual([len(s) for s in separa_stint(self.a.giri)], [1, 1, 2])
        fig = crea_grafico_passo({"Strategia A": self.a, "Strategia B": self.b})
        self.addCleanup(plt.close, fig)
        ax = fig.axes[0]
        self.assertEqual(len(ax.lines), 5)
        self.assertEqual([l.get_color() for l in ax.lines],
                         [COLORI_MESCOLE[m] for m in ["Soft", "Soft", "Hard", "Medium", "Hard"]])
        self.assertEqual([l.get_linestyle() for l in ax.lines], ["-", "-", "-", "--", "--"])
        self.assertEqual(ax.lines[0].get_marker(), "o")
        self.assertEqual(ax.lines[3].get_marker(), "s")
        self.assertEqual([len(c.get_offsets()) for c in ax.collections], [2, 1])
        self.assertEqual(ax.get_legend().get_title().get_text(), "Strategia / sosta")

    def test_distacco_e_parita(self):
        fig = crea_grafico_distacco(self.a, self.b)
        self.addCleanup(plt.close, fig)
        ax = fig.axes[0]
        self.assertEqual(list(ax.lines[0].get_ydata()), [0, 0])
        self.assertAlmostEqual(ax.lines[1].get_ydata()[-1], self.b.tempo_totale - self.a.tempo_totale)

    def test_sensibilita_verso_e_perdita_corrente(self):
        s = analizza_sensibilita(self.a, self.b)
        fig = crea_grafico_sensibilita(s, 22)
        self.addCleanup(plt.close, fig)
        ax = fig.axes[0]
        self.assertEqual(list(ax.lines[0].get_xdata()), [0, 120])
        self.assertEqual(list(ax.lines[0].get_ydata()), [s.tempi(0)[0], s.tempi(120)[0]])
        self.assertEqual(list(ax.lines[1].get_ydata()), [s.tempi(0)[1], s.tempi(120)[1]])
        self.assertEqual(list(ax.lines[2].get_xdata()), [22, 22])

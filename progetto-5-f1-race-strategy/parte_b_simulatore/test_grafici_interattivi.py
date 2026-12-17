"""Controlli sui dati realmente visualizzati nei grafici Plotly."""

import unittest
from simulazione import ParametriMescola, simula_strategia
from analisi import analizza_sensibilita
from grafici import COLORI_MESCOLE
from grafici_interattivi import grafico_passo, grafico_distacco, grafico_sensibilita, grafico_strategie, grafico_composizione


class TestGraficiInterattivi(unittest.TestCase):
    def setUp(self):
        p = {"Soft": ParametriMescola(-0.5, 0.1), "Medium": ParametriMescola(0, 0.06), "Hard": ParametriMescola(0.5, 0.035)}
        self.a = simula_strategia(4, 90, p, [1, 2], ["Soft", "Soft", "Hard"], 22)
        self.b = simula_strategia(4, 90, p, [1], ["Medium", "Hard"], 22)
        self.r = {"Strategia A": self.a, "Strategia B": self.b}

    def test_passo_stili_colorazione_hover_e_giro_unico(self):
        f = grafico_passo(self.r)
        reali = [t for t in f.data if t.showlegend is False and "lines" in t.mode]
        self.assertEqual(len(reali), 5)
        self.assertEqual([t.line.color for t in reali], [COLORI_MESCOLE[m] for m in ["Soft", "Soft", "Hard", "Medium", "Hard"]])
        self.assertEqual([t.line.dash for t in reali], ["solid", "solid", "solid", "dash", "dash"])
        self.assertEqual(reali[0].marker.symbol, "circle")
        self.assertEqual(reali[3].marker.symbol, "square")
        self.assertTrue(all("markers" in t.mode for t in reali if len(t.x) == 1))
        self.assertTrue(all("Passo" in t.hovertemplate for t in reali))
        pit = [t for t in f.data if t.showlegend is False and t.mode == "markers"]
        self.assertEqual([list(t.x) for t in pit], [[1,2], [1]])
        self.assertTrue(all(t.marker.symbol == "x" for t in pit))

    def test_timeline_proporzionale_e_pit_stop(self):
        f = grafico_strategie(self.r)
        barre = [t for t in f.data if t.type == "bar"]
        self.assertEqual([t.x[0] for t in barre], [1, 1, 2, 1, 3])
        self.assertEqual([t.base[0] for t in barre], [0, 1, 2, 0, 1])
        self.assertEqual([t.marker.color for t in barre], [COLORI_MESCOLE[m] for m in ["Soft", "Soft", "Hard", "Medium", "Hard"]])
        self.assertTrue(all("Durata" in t.hovertemplate and "·" in t.text[0] for t in barre))
        self.assertEqual([list(t.x) for t in f.data if t.type == "scatter"], [[1,2],[1]])
        self.assertEqual(list(f.layout.xaxis.range), [0,4])

    def test_distacco_segnato_inclusi_box_e_parita(self):
        f = grafico_distacco(self.a, self.b)
        self.assertEqual(f.data[0].x[0],0)
        self.assertEqual(f.data[0].y[0],0)
        self.assertAlmostEqual(f.data[0].y[-1], self.b.tempo_totale - self.a.tempo_totale)
        self.assertEqual(f.layout.shapes[0].y0,0)

    def test_sensibilita_campioni_e_punto_equilibrio(self):
        s = analizza_sensibilita(self.a, self.b)
        f = grafico_sensibilita(s, 22)
        self.assertEqual(f.data[0].x[0],0)
        self.assertEqual(f.data[0].x[-1],120)
        self.assertAlmostEqual(f.data[0].y[-1],s.tempi(120)[0])
        self.assertAlmostEqual(f.data[1].y[-1],s.tempi(120)[1])
        if s.equilibrio is not None:
            self.assertEqual(f.data[-1].name,"Equilibrio")
            self.assertAlmostEqual(f.data[-1].x[0],s.equilibrio)

    def test_composizione_tempi_esatti(self):
        f = grafico_composizione(self.r)
        self.assertEqual(f.layout.barmode,"stack")
        self.assertEqual(list(f.data[0].x),[self.a.tempo_pista,self.b.tempo_pista])
        self.assertEqual(list(f.data[1].x),[self.a.tempo_box,self.b.tempo_box])

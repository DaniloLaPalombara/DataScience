"""Controlli offline sul manifest e sugli SVG effettivamente acquisiti."""

import json
from dataclasses import replace
from pathlib import Path
import shutil
import tempfile
import unittest
from gare import carica_gare
from circuiti import trova_circuito


class TestCircuiti(unittest.TestCase):
    def test_tutti_i_24_layout_verificati(self):
        gare = carica_gare()
        cartella = Path(__file__).with_name("assets") / "circuits"
        manifest = json.loads((cartella / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["layout"]), 24)
        self.assertEqual(len(list(cartella.glob("*.svg"))), 24)
        self.assertFalse(manifest["non_acquisiti"])
        self.assertTrue((cartella / "LICENSE-F1DB.txt").is_file())
        for gara in gare:
            with self.subTest(gara=gara.nome):
                immagine = trova_circuito(gara)
                self.assertIsNotNone(immagine)
                self.assertTrue(immagine.percorso.is_file())
                self.assertTrue(immagine.layout_id.startswith(gara.circuito + "-"))
                self.assertIn("<rect", immagine.svg_per_visualizzazione())
        monza = next(g for g in gare if g.nome == "Italy")
        self.assertEqual(trova_circuito(monza).layout_id, "monza-7")
        singapore = next(g for g in gare if g.nome == "Singapore")
        self.assertEqual(trova_circuito(singapore).layout_id, "marina-bay-4")

    def test_scenario_personalizzato_e_chiavi_non_corrispondenti(self):
        gara = carica_gare()[0]
        self.assertIsNone(trova_circuito(None))
        for modifica in ({"circuito": "monza"}, {"anno": 2023}, {"data": "2024-01-01"}, {"round": 2}):
            with self.subTest(modifica=modifica):
                self.assertIsNone(trova_circuito(replace(gara, **modifica)))

    def test_asset_mancante_o_corrotto(self):
        gara = carica_gare()[0]
        with tempfile.TemporaryDirectory() as tmp:
            cartella = Path(tmp)
            self.assertIsNone(trova_circuito(gara, cartella))
            sorgente = Path(__file__).with_name("assets") / "circuits"
            shutil.copyfile(sorgente / "manifest.json", cartella / "manifest.json")
            self.assertIsNone(trova_circuito(gara, cartella))
            (cartella / "bahrain-1.svg").write_text("<svg/>", encoding="utf-8")
            self.assertIsNone(trova_circuito(gara, cartella))

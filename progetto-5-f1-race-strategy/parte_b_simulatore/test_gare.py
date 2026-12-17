"""Verifiche sulla lettura del dataset F1DB 2024 fornito con il progetto."""

import tempfile
import unittest
from pathlib import Path
from gare import carica_gare


class TestGare(unittest.TestCase):
    def test_dataset_2024(self):
        gare = carica_gare()
        self.assertEqual(len(gare), 24)
        self.assertEqual([g.round for g in gare], list(range(1, 25)))
        self.assertTrue(all(g.anno == 2024 for g in gare))
        per_nome = {gara.nome: gara for gara in gare}
        self.assertEqual(per_nome["Bahrain"].giri, 57)
        self.assertEqual(per_nome["Australia"].giri, 58)
        self.assertEqual(per_nome["Belgium"].giri, 44)
        self.assertEqual(per_nome["Monaco"].giri, 78)
        self.assertEqual(per_nome["São Paulo"].giri, 69)

    def test_csv_non_disponibile(self):
        with tempfile.TemporaryDirectory() as cartella:
            with self.assertRaises(FileNotFoundError):
                carica_gare(Path(cartella) / "mancante.csv")

    def test_csv_colonne_non_valide(self):
        with tempfile.TemporaryDirectory() as cartella:
            percorso = Path(cartella) / "gare.csv"
            percorso.write_text("grandPrixName,laps\nBahrain,57\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "colonne richieste"):
                carica_gare(percorso)

    def test_csv_giri_non_validi(self):
        with tempfile.TemporaryDirectory() as cartella:
            percorso = Path(cartella) / "gare.csv"
            percorso.write_text("year,round,grandPrixName,date,circuitId,laps\n2024,1,Bahrain,2024-03-02,bahrain,0\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "riga 2"):
                carica_gare(percorso)


class TestProvenienzaGare(unittest.TestCase):
    """Verifica il layout condiviso usando esclusivamente file temporanei."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.radice = Path(self.temp.name)
        self.simulatore = self.radice / "parte_b_simulatore"
        self.simulatore.mkdir()
        self.locale = self.simulatore / "gare.csv"
        self.csv_originale = Path(__file__).with_name("gare.csv").read_bytes()
        self.locale.write_bytes(self.csv_originale)
        self.parte_a = self.radice / "dati" / "elaborati" / "gare.csv"
        self.parte_a.parent.mkdir(parents=True)

    def test_precedenza_parte_a_e_sola_lettura(self):
        # Valore volutamente diverso nel fixture per distinguere le due fonti.
        from gare import carica_gare_con_fonte, FONTE_PARTE_A
        dati_a = self.csv_originale.replace(b"bahrain,57,", b"bahrain,56,")
        self.parte_a.write_bytes(dati_a)
        dataset = carica_gare_con_fonte(self.simulatore)
        self.assertEqual(dataset.fonte, FONTE_PARTE_A)
        self.assertEqual(dataset.gare[0].giri, 56)
        self.assertIsNone(dataset.avviso)
        self.assertEqual(self.parte_a.read_bytes(), dati_a)
        self.assertEqual(self.locale.read_bytes(), self.csv_originale)

    def test_fallback_locale_se_parte_a_assente(self):
        from gare import carica_gare_con_fonte, FONTE_LOCALE
        dataset = carica_gare_con_fonte(self.simulatore)
        self.assertEqual(dataset.fonte, FONTE_LOCALE)
        self.assertEqual(dataset.gare[0].giri, 57)
        self.assertIsNone(dataset.avviso)

    def test_fallback_locale_se_parte_a_non_valida(self):
        from gare import carica_gare_con_fonte, FONTE_LOCALE
        self.parte_a.write_text("colonne,sbagliate\n", encoding="utf-8")
        dati_a = self.parte_a.read_bytes()
        dataset = carica_gare_con_fonte(self.simulatore)
        self.assertEqual(dataset.fonte, FONTE_LOCALE)
        self.assertIn("CSV della Parte A non utilizzabile", dataset.avviso)
        self.assertEqual(self.parte_a.read_bytes(), dati_a)

    def test_caricamento_se_entrambi_i_csv_assenti(self):
        from gare import carica_gare_con_fonte
        self.locale.unlink()
        with self.assertRaisesRegex(ValueError, "Copia locale non utilizzabile"):
            carica_gare_con_fonte(self.simulatore)

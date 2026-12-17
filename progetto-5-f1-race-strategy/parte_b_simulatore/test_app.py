"""Test di regressione Streamlit: interazioni simulate, senza server o browser."""

import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest


class TestInterfaccia(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file(str(Path(__file__).with_name("app.py")), default_timeout=20).run()
        self.assertFalse(self.app.exception)

    def numero(self, chiave):
        return self.app.number_input(key=chiave)

    def scelta(self, chiave):
        return self.app.selectbox(key=chiave)

    def verifica_risultati(self):
        self.assertFalse(self.app.exception)
        self.assertFalse(self.app.error)
        self.assertEqual(len(self.app.metric), 3)

    def imposta_tre_soste(self):
        self.numero("A_numero").set_value(3).run()
        for i, giro in enumerate((14, 30, 50)):
            self.numero(f"A_sosta_{i}").set_value(giro)
        for i, mescola in enumerate(("Soft", "Medium", "Hard", "Soft")):
            self.scelta(f"A_mescola_{i}").set_value(mescola)
        self.numero("B_sosta_0").set_value(22)
        self.numero("B_sosta_1").set_value(40)
        self.app.run()
        self.verifica_risultati()

    def verifica_tre_soste(self):
        self.assertEqual(self.numero("A_numero").value, 3)
        self.assertEqual([self.numero(f"A_sosta_{i}").value for i in range(3)], [14, 30, 50])
        self.assertEqual([self.scelta(f"A_mescola_{i}").value for i in range(4)],
                         ["Soft", "Medium", "Hard", "Soft"])
        self.assertEqual(self.numero("B_numero").value, 2)
        self.assertEqual([self.numero(f"B_sosta_{i}").value for i in range(2)], [22, 40])

    def test_default_uguale_alla_versione_precedente(self):
        self.verifica_risultati()
        self.assertEqual([m.value for m in self.app.metric],
                         ["01:26:43.390", "01:26:47.345", "Strategia A"])
        self.assertEqual(self.numero("numero_giri").value, 57)
        self.assertEqual(len(self.app.dataframe[1].value), 114)

    def test_regressione_57_58_giri_personalizzati(self):
        # Il difetto originale era la perdita del numero di pit stop (da 3 a 1).
        self.imposta_tre_soste()
        self.numero("degrado_Soft").set_value(0.125).run()
        self.numero("numero_giri").set_value(58).run()
        self.verifica_tre_soste()
        self.verifica_risultati()
        self.assertEqual(self.numero("degrado_Soft").value, 0.125)
        self.assertEqual(len(self.app.dataframe[1].value), 116)

    def test_gran_premio_e_ritorno_a_personalizzato(self):
        self.imposta_tre_soste()
        self.numero("numero_giri").set_value(59).run()
        self.scelta("scenario_gara").set_value("Bahrain").run()
        self.verifica_tre_soste()
        self.verifica_risultati()
        self.assertEqual(len(self.app.dataframe[1].value), 114)
        self.scelta("scenario_gara").set_value("Australia").run()
        self.verifica_tre_soste()
        self.verifica_risultati()
        self.assertEqual(len(self.app.dataframe[1].value), 116)
        self.scelta("scenario_gara").set_value("Scenario personalizzato").run()
        self.assertEqual(self.numero("numero_giri").value, 59)
        self.verifica_tre_soste()
        self.verifica_risultati()

    def test_gp_piu_corto_conserva_configurazione_e_blocca_simulazione(self):
        self.imposta_tre_soste()
        self.scelta("scenario_gara").set_value("Belgium").run()
        self.assertFalse(self.app.exception)
        self.verifica_tre_soste()
        self.assertEqual(len(self.app.metric), 0)
        self.assertIn("pit stop 3 (giro 50)", self.app.error[0].value)
        self.assertIn("1 a 43", self.app.error[0].value)
        self.scelta("scenario_gara").set_value("Australia").run()
        self.verifica_tre_soste()
        self.verifica_risultati()
        # Si può anche correggere a mano per rendere compatibile la gara corta.
        self.scelta("scenario_gara").set_value("Belgium").run()
        self.numero("A_sosta_2").set_value(42).run()
        self.verifica_risultati()
        self.assertEqual(self.numero("A_sosta_2").value, 42)

    def test_ripristino_stint_temporaneamente_nascosti(self):
        self.imposta_tre_soste()
        self.numero("A_numero").set_value(1).run()
        self.verifica_risultati()
        self.numero("A_numero").set_value(3).run()
        self.verifica_tre_soste()
        self.verifica_risultati()

    def test_gara_di_un_giro_e_strategie_senza_soste(self):
        self.imposta_tre_soste()
        self.numero("numero_giri").set_value(1).run()
        self.assertFalse(self.app.exception)
        self.verifica_tre_soste()
        self.assertEqual(len(self.app.metric), 0)
        self.assertIn("al massimo 0 pit stop", self.app.error[0].value)
        self.numero("A_numero").set_value(0)
        self.numero("B_numero").set_value(0)
        self.app.run()
        self.verifica_risultati()
        self.scelta("A_mescola_0").set_value("Medium")
        self.scelta("B_mescola_0").set_value("Medium")
        self.app.run()
        self.assertEqual(self.app.metric[2].value, "Parità")

    def test_soste_non_ordinate(self):
        self.imposta_tre_soste()
        self.numero("A_sosta_1").set_value(14).run()
        self.assertIn("distinti e in ordine crescente", self.app.error[0].value)
        self.assertEqual(len(self.app.metric), 0)
        self.numero("A_sosta_1").set_value(30).run()
        self.verifica_risultati()

    def test_esportazione_usa_scenario_e_parametri_effettivi(self):
        """Il pulsante di download riceve la provenienza e gli input correnti."""
        from unittest.mock import patch
        import csv
        import io
        from esportazione import esporta_csv
        from gare import carica_gare_con_fonte
        esportati = []

        def registra(*args, **kwargs):
            contenuto = esporta_csv(*args, **kwargs)
            esportati.append(list(csv.DictReader(io.StringIO(contenuto.decode("utf-8-sig")))))
            return contenuto

        with patch("esportazione.esporta_csv", side_effect=registra):
            self.numero("degrado_Soft").set_value(0.125).run()
            self.verifica_risultati()
            personalizzato = esportati[-1][0]
            self.assertEqual(personalizzato["Scenario"], "Scenario personalizzato")
            self.assertEqual(personalizzato["Fonte numero di giri"], "Impostato dall'utente")
            self.assertEqual(float(personalizzato["Degrado Soft (s/giro)"]), 0.125)
            self.scelta("scenario_gara").set_value("Australia").run()
            self.verifica_risultati()
            storico = esportati[-1][0]
            self.assertEqual(storico["Scenario"], "Australia")
            self.assertEqual(storico["Origine numero di giri"], "Storico F1DB 2024")
            self.assertEqual(storico["Fonte numero di giri"], carica_gare_con_fonte().fonte)
            self.assertEqual(int(storico["Numero di giri"]), 58)
            self.assertEqual(float(storico["Degrado Soft (s/giro)"]), 0.125)

    def test_italy_layout_grafici_e_punto_equilibrio(self):
        self.scelta("scenario_gara").set_value("Italy").run()
        self.verifica_risultati()
        self.assertEqual(len(self.app.dataframe[1].value), 106)
        self.assertTrue(any("16.645 s per pit stop" in m.value for m in self.app.markdown))
        self.assertIn("5.355", self.app.metric[2].delta)
        self.assertTrue(any("Layout 2024" in str(x.proto) and "monza-7" in str(x.proto)
                            for x in (self.app.get("image") or self.app.get("imgs"))))
        self.assertTrue(any("Distacco cumulativo" in x.value for x in self.app.subheader))
        self.assertTrue(any("Analisi di sensibilità" in x.value for x in self.app.subheader))

    def test_immagine_non_disponibile_non_blocca(self):
        from unittest.mock import patch
        with patch("circuiti.trova_circuito", return_value=None):
            self.scelta("scenario_gara").set_value("Italy").run()
            self.verifica_risultati()
            self.assertTrue(any("Layout verificato non disponibile" in c.value for c in self.app.caption))

"""Riproduce una simulazione utilizzando esclusivamente gli input salvati nel CSV."""

import csv
import io
import unittest
from esportazione import crea_dettaglio, esporta_csv
from gare import FONTE_PARTE_A, FONTE_LOCALE
from simulazione import MESCOLE, ParametriMescola, simula_strategia


class TestEsportazione(unittest.TestCase):
    def setUp(self):
        self.parametri = {"Soft": ParametriMescola(-0.5123456, 0.1234567),
                          "Medium": ParametriMescola(0.0, 0.0687654),
                          "Hard": ParametriMescola(0.5345678, 0.0354321)}
        self.passo = 90.12345678
        self.perdita_box = 22.23456789
        # Verifica anche il cambio su un nuovo set della stessa mescola.
        self.strategie = {"Strategia A": ([2, 4], ["Soft", "Soft", "Hard"]),
                          "Strategia B": ([], ["Medium"])}

    def verifica_riproducibilita(self, scenario, origine, fonte, n):
        risultati = {nome: simula_strategia(n, self.passo, self.parametri, soste, mescole,
                                          self.perdita_box)
                     for nome, (soste, mescole) in self.strategie.items()}
        dettaglio = crea_dettaglio(risultati)
        colonne_originali = list(dettaglio.columns)
        contenuto = esporta_csv(dettaglio, scenario=scenario, origine_numero_giri=origine,
                                fonte_numero_giri=fonte, numero_giri=n, passo_base=self.passo,
                                parametri=self.parametri, perdita_box=self.perdita_box,
                                strategie=self.strategie)
        self.assertEqual(list(dettaglio.columns), colonne_originali)
        righe = list(csv.DictReader(io.StringIO(contenuto.decode("utf-8-sig"))))
        self.assertEqual(len(righe), n * 2)
        for riga in righe:
            self.assertEqual(riga["Scenario"], scenario)
            self.assertEqual(riga["Origine numero di giri"], origine)
            self.assertEqual(riga["Fonte numero di giri"], fonte)
            self.assertEqual(int(riga["Numero di giri"]), n)
            self.assertEqual(float(riga["Passo base (s/giro)"]), self.passo)
            self.assertEqual(float(riga["Perdita per pit stop (s)"]), self.perdita_box)
            for m in MESCOLE:
                self.assertEqual(float(riga[f"Offset {m} (s)"]), self.parametri[m].offset)
                self.assertEqual(float(riga[f"Degrado {m} (s/giro)"]), self.parametri[m].degrado)

        for nome in {riga["Strategia"] for riga in righe}:
            dati = sorted([riga for riga in righe if riga["Strategia"] == nome],
                          key=lambda riga: int(riga["Giro"]))
            input_csv = dati[0]
            # Nessun input esterno: ricostruzione dagli stessi campi del CSV.
            soste = [int(giro) for giro in input_csv["Giri pit stop (dopo il giro)"].split(";") if giro]
            mescole = input_csv["Mescole per stint"].split(";")
            parametri = {m: ParametriMescola(float(input_csv[f"Offset {m} (s)"]),
                                             float(input_csv[f"Degrado {m} (s/giro)"])) for m in MESCOLE}
            self.assertEqual(len(soste), int(input_csv["Numero di pit stop"]))
            replica = simula_strategia(int(input_csv["Numero di giri"]),
                                      float(input_csv["Passo base (s/giro)"]),
                                      parametri, soste, mescole,
                                      float(input_csv["Perdita per pit stop (s)"]))
            self.assertEqual(replica, risultati[nome])
            self.assertEqual(len(replica.giri), len(dati))
            for giro, riga in zip(replica.giri, dati):
                self.assertEqual(giro.numero, int(riga["Giro"]))
                self.assertEqual(giro.mescola, riga["Mescola"])
                self.assertEqual(giro.eta_gomma, int(riga["Età gomma (giri)"]))
                self.assertEqual(giro.pit_stop, riga["Pit stop"] == "Sì")
                for valore, colonna in [(giro.passo, "Passo in pista (s)"),
                                        (giro.tempo_box, "Perdita box (s)"),
                                        (giro.tempo_giro, "Tempo giro totale (s)"),
                                        (giro.cumulativo, "Tempo cumulativo (s)")]:
                    self.assertAlmostEqual(round(valore, 3), float(riga[colonna]), places=9)
            self.assertAlmostEqual(round(replica.tempo_totale, 3),
                                   float(dati[-1]["Tempo cumulativo (s)"]), places=9)

    def test_csv_personalizzato(self):
        self.verifica_riproducibilita("Scenario personalizzato", "Personalizzato", "Impostato dall'utente", 6)

    def test_csv_gran_premio_parte_a(self):
        self.verifica_riproducibilita("Bahrain", "Storico F1DB 2024", FONTE_PARTE_A, 57)

    def test_csv_gran_premio_copia_locale(self):
        self.verifica_riproducibilita("Australia", "Storico F1DB 2024", FONTE_LOCALE, 58)

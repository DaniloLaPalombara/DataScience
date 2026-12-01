import csv
from collections import Counter
from pathlib import Path

# Controlliamo i VIN sulle vendite che hanno superato i due filtri iniziali.
percorso_csv = Path(__file__).resolve().parent / "dati" / "vendite_filtrate.csv"

# Per ogni VIN contiamo in quante righe compare.
frequenze_vin = Counter()
vin_vuoti = 0

with percorso_csv.open(encoding="utf-8", newline="") as file:
    for vendita in csv.DictReader(file):
        # Uniformiamo maiuscole e minuscole per confrontare gli identificativi.
        vin = vendita["vin"].strip().upper()

        if vin:
            frequenze_vin[vin] += 1
        else:
            vin_vuoti += 1

# Distinguiamo il numero di identificativi ripetuti dal numero di righe coinvolte.
vin_ripetuti = 0
righe_con_vin_ripetuto = 0

for frequenza in frequenze_vin.values():
    if frequenza > 1:
        vin_ripetuti += 1
        righe_con_vin_ripetuto += frequenza

print("Righe con VIN vuoto:", vin_vuoti)
print("VIN distinti non vuoti:", len(frequenze_vin))
print("VIN presenti in più righe:", vin_ripetuti)
print("Righe associate a questi VIN:", righe_con_vin_ripetuto)
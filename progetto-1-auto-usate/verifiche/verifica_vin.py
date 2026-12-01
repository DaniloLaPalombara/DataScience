import csv
from collections import Counter
from pathlib import Path


def main():
    cartella_progetto = Path(__file__).resolve().parents[1]
    percorso_csv = cartella_progetto / "dati" / "vendite_filtrate.csv"

    # Per ogni VIN contiamo quante vendite gli sono associate.
    frequenze_vin = Counter()
    vin_vuoti = 0

    with percorso_csv.open(encoding="utf-8", newline="") as file:
        for vendita in csv.DictReader(file):
            # Usiamo la stessa normalizzazione della divisione per VIN.
            vin = vendita["vin"].strip().upper()

            if vin:
                frequenze_vin[vin] += 1
            else:
                vin_vuoti += 1

    # Un VIN presente tre volte conta come un veicolo ripetuto e tre vendite.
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


if __name__ == "__main__":
    main()
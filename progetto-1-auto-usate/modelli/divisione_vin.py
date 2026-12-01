import csv
from collections import Counter
from pathlib import Path

from sklearn.model_selection import train_test_split


def dividi_vin(vin_distinti):
    """Suddivide i VIN distinti e restituisce gli insiemi di addestramento e test."""
    # Ordinare i VIN rende il sorteggio indipendente dall'ordine delle righe nel CSV.
    vin_ordinati = sorted(vin_distinti)

    vin_train, vin_test = train_test_split(
        vin_ordinati,
        test_size=0.20,
        random_state=42,
    )

    # La regressione usa questi insiemi per assegnare ogni vendita al suo gruppo.
    return set(vin_train), set(vin_test)


def main():
    cartella_progetto = Path(__file__).resolve().parents[1]
    percorso_csv = cartella_progetto / "dati" / "vendite_filtrate.csv"

    # Le chiavi sono i VIN distinti. Il valore di ogni chiave è il numero
    # di vendite associate a quel veicolo.
    vendite_per_vin = Counter()

    with percorso_csv.open(encoding="utf-8", newline="") as file:
        for vendita in csv.DictReader(file):
            vin = vendita["vin"].strip().upper()
            vendite_per_vin[vin] += 1

    # Ogni veicolo partecipa al sorteggio una volta, anche se ha più vendite.
    vin_train, vin_test = dividi_vin(vendite_per_vin.keys())

    # Dopo il sorteggio contiamo tutte le vendite dei VIN di ciascun insieme.
    righe_train = sum(vendite_per_vin[vin] for vin in vin_train)
    righe_test = sum(vendite_per_vin[vin] for vin in vin_test)

    print("VIN in addestramento:", len(vin_train))
    print("VIN in test:", len(vin_test))
    print("VIN in comune:", len(vin_train & vin_test))
    print("Vendite in addestramento:", righe_train)
    print("Vendite in test:", righe_test)
    print("Totale vendite assegnate:", righe_train + righe_test)


if __name__ == "__main__":
    main()
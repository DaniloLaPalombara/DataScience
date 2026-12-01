import csv
from collections import Counter
from math import isfinite
from pathlib import Path
from statistics import median


NOMI_FASCE = (
    "Meno di 25.000",
    "Da 25.000 a meno di 50.000",
    "Da 50.000 a meno di 100.000",
    "Da 100.000 in su",
)


def fascia_percorrenza(lettura):
    """Assegna una lettura valida a una delle quattro fasce della tesina."""
    if lettura < 25000:
        return NOMI_FASCE[0]
    if lettura < 50000:
        return NOMI_FASCE[1]
    if lettura < 100000:
        return NOMI_FASCE[2]
    return NOMI_FASCE[3]


def differenza_anni(saledate, year):
    """Calcola la differenza tra anno di vendita e anno del modello."""
    # Nel CSV, ad esempio "Tue Dec 16 2014 ...", l'anno è la quarta parte.
    parti_data = saledate.split()
    anno_modello = year.strip()

    if len(parti_data) < 4:
        return "anno non leggibile"

    anno_vendita = parti_data[3]
    if not anno_vendita.isdecimal() or not anno_modello.isdecimal():
        return "anno non leggibile"

    # Un modello può avere un anno successivo all'anno solare della vendita.
    return int(anno_vendita) - int(anno_modello)


def mediana_prezzi(prezzi):
    """Formatta la mediana anche quando una fascia è vuota."""
    if not prezzi:
        return "n.d."
    return f"{median(prezzi):.2f}"


def main():
    cartella_progetto = Path(__file__).resolve().parents[1]
    percorso_csv = cartella_progetto / "dati" / "vendite_filtrate.csv"

    mancanti = 0
    non_validi = 0
    negativi = 0
    letture = []

    # Una lista per fascia permette di calcolare le mediane dei prezzi.
    prezzi_per_fascia = {nome: [] for nome in NOMI_FASCE}
    prezzi_senza_estremi = {nome: [] for nome in NOMI_FASCE}

    # Queste sono le due letture esaminate nel confronto di sensibilità.
    estremi_per_anni = {1: Counter(), 999999: Counter()}

    with percorso_csv.open(encoding="utf-8", newline="") as file:
        for vendita in csv.DictReader(file):
            # Ogni riga rientra in una sola categoria: mancante, non valida,
            # negativa oppure utilizzabile per l'analisi.
            testo = vendita["odometer"].strip()
            if testo == "":
                mancanti += 1
                continue

            try:
                lettura = float(testo)
            except ValueError:
                non_validi += 1
                continue

            if not isfinite(lettura):
                non_validi += 1
                continue

            if lettura < 0:
                negativi += 1
                continue

            letture.append(lettura)

            # Il modulo analisi_prezzi.py ha verificato i prezzi del CSV filtrato.
            prezzo = float(vendita["sellingprice"])
            fascia = fascia_percorrenza(lettura)
            prezzi_per_fascia[fascia].append(prezzo)

            if lettura in estremi_per_anni:
                # Per le due letture estreme approfondiamo l'età del modello.
                anni = differenza_anni(vendita["saledate"], vendita["year"])
                estremi_per_anni[lettura][anni] += 1
            else:
                prezzi_senza_estremi[fascia].append(prezzo)

    # 1. Qualità e distribuzione delle letture del contachilometri.
    print("Celle vuote:", mancanti)
    print("Valori non numerici o non finiti:", non_validi)
    print("Letture negative:", negativi)
    print("Letture finite e non negative:", len(letture))

    if not letture:
        print("Nessuna lettura disponibile per il confronto.")
        return

    frequenze = Counter(letture)
    minimo = min(frequenze)
    massimo = max(frequenze)

    print("Di cui uguali a zero:", frequenze[0])
    print("Minimo:", minimo)
    print("Mediana:", median(letture))
    print("Massimo:", massimo)

    print("\nDieci letture distinte più alte:")
    for valore in sorted(frequenze, reverse=True)[:10]:
        print(f"  {valore:g}: {frequenze[valore]} vendite")

    print(f"Vendite con lettura minima ({minimo:g}): {frequenze[minimo]}")

    # 2. Distribuzione delle differenze di anno per le letture 1 e 999999.
    for lettura, conteggi in estremi_per_anni.items():
        print(f"\nOdometer {lettura} | totale: {sum(conteggi.values())}")
        for anni, numero in conteggi.most_common():
            print(f"  Differenza anni {anni}: {numero}")

    # 3. Confronto dei prezzi nelle stesse fasce, con e senza gli estremi.
    print("\nPrezzo per fascia di odometer")
    for fascia in NOMI_FASCE:
        tutti = prezzi_per_fascia[fascia]
        ridotti = prezzi_senza_estremi[fascia]

        print(
            f"{fascia} | n={len(tutti)} | mediana={mediana_prezzi(tutti)} | "
            f"senza estremi: n={len(ridotti)} | mediana={mediana_prezzi(ridotti)}"
        )


if __name__ == "__main__":
    main()
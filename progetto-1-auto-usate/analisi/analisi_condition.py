import csv
from collections import Counter
from pathlib import Path


def converti_condition(codice):
    """Converte un codice originale di condition nel punteggio adottato."""
    codice = codice.strip()

    # Una cella vuota rappresenta un punteggio mancante.
    if codice == "":
        return None

    # I codici da "1" a "5" rappresentano punteggi interi.
    if codice in ("1", "2", "3", "4", "5"):
        return float(codice)

    # Nei codici osservati a due cifre, la seconda cifra indica i decimi.
    # Per esempio, "11" diventa 1.1 e "49" diventa 4.9.
    if len(codice) == 2 and codice[0] in "1234" and codice[1] in "123456789":
        return int(codice) / 10

    raise ValueError(f"Codice condition inatteso: {codice!r}")


def main():
    cartella_progetto = Path(__file__).resolve().parents[1]
    percorso_csv = cartella_progetto / "dati" / "vendite_filtrate.csv"

    # Contiamo i codici così come compaiono nel CSV, tolti gli spazi esterni.
    frequenze_codici = Counter()
    celle_vuote = 0

    with percorso_csv.open(encoding="utf-8", newline="") as file:
        for vendita in csv.DictReader(file):
            codice = vendita["condition"].strip()
            if codice == "":
                celle_vuote += 1
            else:
                frequenze_codici[codice] += 1

    # Ogni codice viene convertito una sola volta. Al punteggio ottenuto
    # attribuiamo tutte le vendite che avevano quel codice.
    frequenze_punteggi = Counter()
    for codice, numero_vendite in frequenze_codici.items():
        punteggio = converti_condition(codice)
        frequenze_punteggi[punteggio] += numero_vendite

    # Costruiamo i 41 livelli attesi: 10/10, 11/10, ..., 50/10.
    livelli_attesi = [decimi / 10 for decimi in range(10, 51)]
    scala_completa = sorted(frequenze_punteggi) == livelli_attesi

    print("Valori presenti:", sum(frequenze_codici.values()))
    print("Celle vuote:", celle_vuote)
    print("Valori distinti:", len(frequenze_codici))

    print("\nValore originale | Numero di vendite")
    for codice, numero_vendite in frequenze_codici.most_common():
        print(f"{codice!r} | {numero_vendite}")

    print()
    print("Scala completa da 1,0 a 5,0:", scala_completa)
    print("Vendite con punteggio convertito:", sum(frequenze_punteggi.values()))
    print("Vendite con punteggio mancante:", celle_vuote)


if __name__ == "__main__":
    main()
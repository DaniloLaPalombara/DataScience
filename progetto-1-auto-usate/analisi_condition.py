import csv
from collections import Counter
from pathlib import Path

# Usiamo lo stesso dataset filtrato delle analisi precedenti.
percorso_csv = Path(__file__).resolve().parent / "dati" / "vendite_filtrate.csv"

# Contiamo ogni valore così come è scritto nel CSV e teniamo separati i vuoti.
frequenze = Counter()
celle_vuote = 0

with percorso_csv.open(encoding="utf-8", newline="") as file:
    for vendita in csv.DictReader(file):
        # Rimuoviamo solo gli spazi esterni, senza trasformare il valore in numero.
        condizione = vendita["condition"].strip()

        if condizione == "":
            celle_vuote += 1
        else:
            frequenze[condizione] += 1

# La somma di valori presenti e celle vuote deve restituire 558.799.
print("Valori presenti:", sum(frequenze.values()))
print("Celle vuote:", celle_vuote)
print("Valori distinti:", len(frequenze))

# Mostriamo prima i codici più frequenti. Le virgolette rendono visibile il testo originale.
print("Valore originale | Numero di vendite")
for valore, numero in frequenze.most_common():
    print(f"{valore!r} | {numero}")
    
def converti_condition(codice):
    """Converte un codice originale nel punteggio adottato dal gruppo."""
    codice = codice.strip()

    # Una cella vuota indica che la condizione del veicolo è sconosciuta.
    if codice == "":
        return None

    # I codici a una cifra sono già punteggi interi: "4" diventa 4.0.
    if codice in ("1", "2", "3", "4", "5"):
        return float(codice)

    # La prima cifra indica l'intero, la seconda i decimi: "41" diventa 4.1.
    if len(codice) == 2 and codice[0] in "1234" and codice[1] in "123456789":
        return int(codice) / 10

    # Un codice nuovo richiede una verifica prima di applicare la regola.
    raise ValueError(f"Codice condition inatteso: {codice!r}")


# Trasformiamo ogni codice distinto e conserviamo il suo numero di vendite.
frequenze_punteggi = Counter()
for codice, numero_vendite in frequenze.items():
    punteggio = converti_condition(codice)
    frequenze_punteggi[punteggio] += numero_vendite

# Confrontiamo i livelli ottenuti con la sequenza attesa: 1.0, 1.1, ..., 5.0.
livelli_attesi = [decimi / 10 for decimi in range(10, 51)]
print("Scala completa da 1,0 a 5,0:", sorted(frequenze_punteggi) == livelli_attesi)
print("Vendite con punteggio convertito:", sum(frequenze_punteggi.values()))
print("Vendite con punteggio mancante:", celle_vuote)
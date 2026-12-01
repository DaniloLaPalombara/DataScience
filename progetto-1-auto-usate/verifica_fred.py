import csv
from pathlib import Path
from datetime import date

# Costruiamo il percorso del CSV partendo dalla cartella dello script.
cartella_progetto = Path(__file__).resolve().parent
percorso_fred = cartella_progetto / "dati" / "CUUR0000SETA02.csv"

# DictReader usa i nomi delle colonne per leggere i valori di ogni riga.
with percorso_fred.open(encoding="utf-8-sig", newline="") as file:
    lettore = csv.DictReader(file)
    print("Colonne:", lettore.fieldnames)

    # La serie mensile è piccola: possiamo conservare tutte le righe in memoria.
    righe = list(lettore)

# Cerchiamo le date presenti nel CSV per cui la cella dell'indice è vuota.
date_senza_valore = []
for riga in righe:
    if riga["CUUR0000SETA02"].strip() == "":
        date_senza_valore.append(riga["observation_date"])

# La prima e l'ultima riga mostrano gli estremi del file nell'ordine di lettura.
print("Numero di righe:", len(righe))
print("Data nella prima riga:", righe[0]["observation_date"])
print("Data nell'ultima riga:", righe[-1]["observation_date"])

# Distinguiamo il numero di date presenti dal numero di celle indice compilate.
print("Valori presenti:", len(righe) - len(date_senza_valore))
print("Numero di celle indice vuote:", len(date_senza_valore))
print("Date con indice vuoto:", ", ".join(date_senza_valore))

# Convertiamo le date del CSV da testo a date Python, mantenendo l'ordine del file.
date_serie = [date.fromisoformat(riga["observation_date"]) for riga in righe]

# Contiamo i passaggi in cui una riga non segue cronologicamente la precedente di un mese.
passaggi_irregolari = 0

# Partiamo dalla seconda data, così possiamo confrontarla con quella precedente.
for i in range(1, len(date_serie)):
    precedente = date_serie[i - 1]
    corrente = date_serie[i]

    # Convertiamo la differenza tra anni in mesi e aggiungiamo la differenza tra mesi.
    distanza_mesi = (corrente.year - precedente.year) * 12 + corrente.month - precedente.month

    # Una distanza di 0 indica lo stesso mese, più di 1 un salto, meno di 0 un ritorno indietro.
    if distanza_mesi != 1:
        passaggi_irregolari += 1
        print(f"Passaggio irregolare: {precedente} -> {corrente}")

# Se il totale è zero, ogni riga appartiene al mese successivo alla riga precedente.
print("Passaggi mensili irregolari:", passaggi_irregolari)
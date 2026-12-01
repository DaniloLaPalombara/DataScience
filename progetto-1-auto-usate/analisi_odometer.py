import csv
from math import isfinite
from pathlib import Path
from statistics import median
# Counter conta quante volte compare ciascuna lettura del contachilometri.
from collections import Counter

# Analizziamo le stesse vendite usate per l'istogramma dei prezzi.
percorso_csv = Path(__file__).resolve().parent / "dati" / "vendite_filtrate.csv"

# Separiamo i valori mancanti, i valori illeggibili e le letture negative.
mancanti = 0
non_validi = 0
negativi = 0
letture = []

with percorso_csv.open(encoding="utf-8", newline="") as file:
    for vendita in csv.DictReader(file):
        # Togliamo gli spazi prima di controllare se la cella è vuota.
        testo = vendita["odometer"].strip()
        if testo == "":
            mancanti += 1
            continue

        # Convertiamo la lettura in numero per confrontarla con le altre.
        try:
            valore = float(testo)
        except ValueError:
            non_validi += 1
            continue

        # Contiamo a parte NaN e infinito, che non sono distanze utilizzabili.
        if not isfinite(valore):
            non_validi += 1
            continue

        # Una distanza percorsa negativa è anomala e va segnalata.
        if valore < 0:
            negativi += 1
            continue

        # Conserviamo tutte le letture finite e non negative, inclusi gli zeri.
        letture.append(valore)

# Questi quattro gruppi, sommati, devono coprire tutte le 558.799 vendite.
print("Celle vuote:", mancanti)
print("Valori non numerici o non finiti:", non_validi)
print("Letture negative:", negativi)
print("Letture finite e non negative:", len(letture))

# Gli zeri sono già inclusi nell'ultimo gruppo. Qui li contiamo per interpretarli.
if letture:
    print("Di cui uguali a zero:", letture.count(0))
    print("Minimo:", min(letture))
    print("Mediana:", median(letture))
    print("Massimo:", max(letture))

if letture:
    # Per ogni valore osservato calcoliamo il numero di vendite con quella lettura.
    frequenze = Counter(letture)

    # Ordiniamo i valori distinti dal più alto al più basso e prendiamo i primi dieci.
    letture_piu_alte = sorted(frequenze, reverse=True)[:10]

    # Confrontiamo la frequenza del massimo con quella dei valori vicini.
    print("Dieci letture distinte più alte:")
    for valore in letture_piu_alte:
        print(f"  {valore:g}: {frequenze[valore]} vendite")

    # Contiamo anche il minimo per verificare quanto spesso compare il valore 1.
    minimo = min(letture)
    print(f"Vendite con lettura minima ({minimo:g}): {frequenze[minimo]}")
    
# Per ciascuna lettura estrema contiamo le vendite per differenza tra gli anni.
estremi_per_anni = {1: Counter(), 999999: Counter()}

# Rileggiamo il CSV perché la lista "letture" contiene solo i valori di odometer.
with percorso_csv.open(encoding="utf-8", newline="") as file:
    for vendita in csv.DictReader(file):
        testo = vendita["odometer"].strip()

        # Dal controllo precedente sappiamo che tutti i valori presenti sono numerici.
        if not testo:
            continue
        lettura = float(testo)
        if lettura not in estremi_per_anni:
            continue

        # Nelle date osservate, come "Tue Dec 16 2014 ...", l'anno è la quarta parte.
        parti_data = vendita["saledate"].split()
        anno_modello = vendita["year"].strip()
        if len(parti_data) < 4 or not parti_data[3].isdigit() or not anno_modello.isdigit():
            estremi_per_anni[lettura]["anno non leggibile"] += 1
            continue

        # Manteniamo anche le differenze negative: il modello può avere
        # un anno successivo all'anno solare in cui è avvenuta la vendita.
        differenza_anni = int(parti_data[3]) - int(anno_modello)
        estremi_per_anni[lettura][differenza_anni] += 1

# Mostriamo la distribuzione separatamente per il minimo e per il massimo.
for lettura, conteggi in estremi_per_anni.items():
    print(f"\nOdometer {lettura} | totale: {sum(conteggi.values())}")
    for differenza, numero in conteggi.most_common():
        print(f"  Differenza anni {differenza}: {numero}")
        
# Per ogni fascia conserviamo i prezzi delle vendite con odometer disponibile.
nomi_fasce = ["Meno di 25000", "25000–49999", "50000–99999", "Da 100000"]
prezzi_per_fascia = {nome: [] for nome in nomi_fasce}

# Prepariamo lo stesso confronto escludendo soltanto le letture 1 e 999999.
prezzi_senza_estremi = {nome: [] for nome in nomi_fasce}

with percorso_csv.open(encoding="utf-8", newline="") as file:
    for vendita in csv.DictReader(file):
        # I controlli precedenti hanno verificato che ogni lettura presente è numerica.
        testo = vendita["odometer"].strip()
        if not testo:
            continue

        lettura = float(testo)
        prezzo = float(vendita["sellingprice"])

        # Gli intervalli sono consecutivi: ogni vendita entra in una sola fascia.
        if lettura < 25000:
            fascia = nomi_fasce[0]
        elif lettura < 50000:
            fascia = nomi_fasce[1]
        elif lettura < 100000:
            fascia = nomi_fasce[2]
        else:
            fascia = nomi_fasce[3]

        # Nel primo gruppo entrano tutte le letture disponibili.
        prezzi_per_fascia[fascia].append(prezzo)

        # Nel secondo cambiamo una sola condizione, così il confronto è interpretabile.
        if lettura not in (1, 999999):
            prezzi_senza_estremi[fascia].append(prezzo)

# Confrontiamo numero di vendite e prezzo mediano nelle due versioni.
print("\nPrezzo per fascia di odometer")
for fascia in nomi_fasce:
    tutti = prezzi_per_fascia[fascia]
    ridotti = prezzi_senza_estremi[fascia]
    print(
        f"{fascia} | n={len(tutti)} | mediana={median(tutti):.2f} | "
        f"senza estremi: n={len(ridotti)} | mediana={median(ridotti):.2f}"
    )
import csv
from math import isfinite
from pathlib import Path
# Funzioni della libreria standard per media aritmetica e quartili.
from statistics import mean, quantiles
# pyplot fornisce le funzioni per creare e salvare il grafico.
import matplotlib.pyplot as plt

# Leggiamo il CSV prodotto dai due filtri applicati alle vendite.
percorso_csv = Path(__file__).resolve().parent / "dati" / "vendite_filtrate.csv"

# Conserviamo i prezzi numerici per calcolare minimo e massimo.
prezzi = []
valori_non_validi = 0
prezzi_zero = 0
prezzi_negativi = 0

with percorso_csv.open(encoding="utf-8", newline="") as file:
    lettore = csv.DictReader(file)

    for vendita in lettore:
        # Nel CSV anche i numeri sono testo: convertiamo il prezzo per poterlo confrontare.
        try:
            prezzo = float(vendita["sellingprice"])
        except ValueError:
            valori_non_validi += 1
            continue

        # NaN e infinito sono accettati da float(), ma non rappresentano prezzi utilizzabili.
        if not isfinite(prezzo):
            valori_non_validi += 1
            continue

        # Conserviamo anche gli eventuali zeri e negativi per descrivere ciò che troviamo.
        prezzi.append(prezzo)
        if prezzo == 0:
            prezzi_zero += 1
        elif prezzo < 0:
            prezzi_negativi += 1

# I primi due conteggi, sommati, devono corrispondere alle 558.799 righe del CSV filtrato.
print("Prezzi numerici finiti:", len(prezzi))
print("Valori non validi:", valori_non_validi)
print("Prezzi uguali a zero:", prezzi_zero)
print("Prezzi negativi:", prezzi_negativi)

# Minimo e massimo si possono calcolare se è presente almeno un prezzo numerico.
if prezzi:
    print("Prezzo minimo:", min(prezzi))
    print("Prezzo massimo:", max(prezzi))
    
if prezzi:
    # Usiamo gli estremi effettivi del dataset, così il controllo resta riproducibile.
    prezzo_minimo = min(prezzi)
    prezzo_massimo = max(prezzi)

    # Per ciascun estremo contiamo tutte le vendite, mostrando al massimo tre esempi.
    conteggi_estremi = {prezzo_minimo: 0, prezzo_massimo: 0}

    with percorso_csv.open(encoding="utf-8", newline="") as file:
        lettore = csv.DictReader(file)

        for vendita in lettore:
            # Convertiamo il prezzo con la stessa regola usata nel controllo precedente.
            try:
                prezzo = float(vendita["sellingprice"])
            except ValueError:
                continue

            # Proseguiamo solo se il prezzo coincide con uno dei due estremi.
            if prezzo not in conteggi_estremi:
                continue

            conteggi_estremi[prezzo] += 1

            # Mostriamo le caratteristiche della vendita per interpretare il prezzo.
            if conteggi_estremi[prezzo] <= 3:
                print(
                    f"Prezzo {prezzo:g} | {vendita['year']} "
                    f"{vendita['make']} {vendita['model']} | "
                    f"odometer={vendita['odometer']} | mmr={vendita['mmr']}"
                )

    # Il conteggio comprende anche gli eventuali casi oltre i tre esempi mostrati.
    print("Vendite al prezzo minimo:", conteggi_estremi[prezzo_minimo])
    print("Vendite al prezzo massimo:", conteggi_estremi[prezzo_massimo])

# Riutilizziamo i prezzi già letti dal CSV per descrivere la distribuzione.
if len(prezzi) >= 2:
    # Dividiamo i prezzi ordinati in quattro parti.
    # I tre punti di divisione corrispondono al 25%, al 50% e al 75%.
    q1, mediana, q3 = quantiles(prezzi, n=4, method="inclusive")

    # La media tiene conto dell'importo di ogni vendita.
    prezzo_medio = mean(prezzi)

    # La distanza tra Q1 e Q3 misura l'ampiezza della fascia centrale.
    scarto_interquartile = q3 - q1

    # Visualizziamo due decimali senza arrotondare i valori usati nei calcoli.
    print(f"Prezzo medio: {prezzo_medio:.2f}")
    print(f"Primo quartile (Q1): {q1:.2f}")
    print(f"Mediana: {mediana:.2f}")
    print(f"Terzo quartile (Q3): {q3:.2f}")
    print(f"Scarto interquartile (IQR): {scarto_interquartile:.2f}")
    
# Creiamo una cartella per le figure da inserire nella tesina.
cartella_risultati = Path(__file__).resolve().parent / "risultati"
cartella_risultati.mkdir(exist_ok=True)

# Ogni barra raggruppa una fascia di prezzo ampia 2.000.
# Estendiamo le fasce fino al massimo per rappresentare tutte le vendite.
ampiezza_fascia = 2000
limiti_fasce = range(0, int(prezzo_massimo) + ampiezza_fascia + 1, ampiezza_fascia)

# L'altezza di ciascuna barra indica quante vendite rientrano nella fascia.
figura, asse = plt.subplots(figsize=(11, 5))
asse.hist(prezzi, bins=limiti_fasce, color="steelblue", edgecolor="white")

# Segniamo mediana e media per confrontarne la posizione con le barre.
asse.axvline(mediana, color="darkorange", linewidth=2, label=f"Mediana ({mediana:.0f})")
asse.axvline(prezzo_medio, color="black", linestyle="--", label=f"Media ({prezzo_medio:.0f})")

# Indichiamo la variabile sull'asse orizzontale e il conteggio su quello verticale.
asse.set_title("Distribuzione dei prezzi di vendita dei veicoli usati")
asse.set_xlabel("Prezzo di vendita")
asse.set_ylabel("Numero di vendite")
asse.legend()
figura.tight_layout()

# Salviamo la figura in PNG e mostriamo il percorso per ritrovarla in VS Code.
percorso_grafico = cartella_risultati / "distribuzione_prezzi.png"
figura.savefig(percorso_grafico, dpi=160)
plt.close(figura)
print("Grafico salvato in:", percorso_grafico)
import csv
from collections import defaultdict
from pathlib import Path
from statistics import median

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

if __package__:
    from .utilita_analisi import salva_figura
else:
    from utilita_analisi import salva_figura

if __package__:
    from .utilita_analisi import formato_migliaia_obbligatoria as formato_migliaia
else:
    from utilita_analisi import formato_migliaia_obbligatoria as formato_migliaia


# ---------------------------------------------------------
# 1. DEFINIZIONE DEI PERCORSI
# ---------------------------------------------------------

# Individua la cartella principale del progetto.
cartella_progetto = Path(__file__).resolve().parents[1]

# Dataset ottenuto dopo la fase di pulizia.
file_dati = cartella_progetto / "dati" / "vendite_filtrate.csv"

# Cartella nella quale salvare i grafici.
cartella_risultati = cartella_progetto / "risultati"
cartella_risultati.mkdir(exist_ok=True)


# ---------------------------------------------------------
# 2. LETTURA E RAGGRUPPAMENTO DEI DATI
# ---------------------------------------------------------

# Associa a ogni anno la lista dei prezzi di vendita.
prezzi_per_anno = defaultdict(list)

totale_vendite = 0
anni_mancanti = 0
anni_non_validi = 0

with open(file_dati, encoding="utf-8-sig", newline="") as file:

    lettore = csv.DictReader(file)

    for riga in lettore:

        totale_vendite += 1

        # Recupera l'anno del modello.
        valore_anno = riga["year"].strip()

        # Controlla se l'anno è mancante.
        if valore_anno == "":
            anni_mancanti += 1
            continue

        # Controlla che l'anno sia un numero intero positivo.
        try:
            anno = int(valore_anno)

            if anno <= 0:
                anni_non_validi += 1
                continue

        except ValueError:
            anni_non_validi += 1
            continue

        # Recupera il prezzo di vendita.
        # I prezzi sono già stati verificati negli script precedenti.
        prezzo = float(riga["sellingprice"])

        # Aggiunge il prezzo al gruppo dell'anno corrispondente.
        prezzi_per_anno[anno].append(prezzo)


# ---------------------------------------------------------
# 3. STATISTICHE DESCRITTIVE
# ---------------------------------------------------------

if not prezzi_per_anno:
    raise ValueError("Non sono presenti anni validi nel dataset.")

# Ordina cronologicamente gli anni dei modelli.
anni = sorted(prezzi_per_anno)

# Calcola il numero di vendite per ciascun anno.
conteggi = [len(prezzi_per_anno[anno]) for anno in anni]

# Calcola il prezzo mediano per ciascun anno.
prezzi_mediani = [
    median(prezzi_per_anno[anno])
    for anno in anni
]

# Individua l'anno del modello con più vendite.
anno_piu_frequente = max(
    anni,
    key=lambda anno: len(prezzi_per_anno[anno])
)

vendite_valide = sum(conteggi)

# Verifica che tutte le vendite siano state conteggiate.
assert (
    vendite_valide + anni_mancanti + anni_non_validi
    == totale_vendite
), "Errore nel conteggio delle vendite."


# ---------------------------------------------------------
# 4. STAMPA DEI RISULTATI
# ---------------------------------------------------------

print("\nANALISI DELL'ANNO DEI VEICOLI")
print("-" * 60)

print(f"Vendite totali: {totale_vendite}")
print(f"Vendite con anno valido: {vendite_valide}")
print(f"Anni mancanti: {anni_mancanti}")
print(f"Anni non validi: {anni_non_validi}")
print(f"Anno minimo osservato: {min(anni)}")
print(f"Anno massimo osservato: {max(anni)}")
print(f"Numero di anni distinti: {len(anni)}")
print(f"Anno più frequente: {anno_piu_frequente}")

print(
    f"Vendite dell'anno più frequente: "
    f"{len(prezzi_per_anno[anno_piu_frequente])}"
)

print("\nDISTRIBUZIONE DELLE VENDITE PER ANNO")
print("-" * 60)

print(
    f"{'Anno':<8}"
    f"{'Vendite':>12}"
    f"{'Quota (%)':>14}"
    f"{'Prezzo mediano (USD)':>24}"
)

for anno, conteggio, prezzo_mediano in zip(
    anni, conteggi, prezzi_mediani
):

    quota = conteggio / vendite_valide * 100

    print(
        f"{anno:<8}"
        f"{conteggio:>12}"
        f"{quota:>14.2f}"
        f"{prezzo_mediano:>24.2f}"
    )

print("-" * 60)
print(f"Totale vendite rappresentate: {vendite_valide}")


# ---------------------------------------------------------
# 5. FORMATTAZIONE DEI GRAFICI
# ---------------------------------------------------------

# La funzione condivisa è importata all'inizio dello script.

# Usa il punto come separatore delle migliaia.
# ---------------------------------------------------------
# 6. GRAFICO DELLA DISTRIBUZIONE DELLE VENDITE
# ---------------------------------------------------------

fig, ax = plt.subplots(figsize=(13, 6))

# Evidenzia l'anno del modello più frequente.
colori = [
    "#174A7E" if anno == anno_piu_frequente else "#83B5DB"
    for anno in anni
]

ax.bar(
    anni,
    conteggi,
    color=colori,
    edgecolor="white"
)

ax.set_title(
    "Distribuzione delle vendite di auto usate "
    "per anno del modello",
    fontsize=15,
    fontweight="bold",
    pad=15
)

ax.set_xlabel("Anno del modello del veicolo")
ax.set_ylabel("Numero di vendite")

ax.yaxis.set_major_formatter(
    FuncFormatter(formato_migliaia)
)

# Mostra un'etichetta ogni due anni.
ax.set_xticks(range(min(anni), max(anni) + 1, 2))

ax.tick_params(axis="x", rotation=45)

ax.grid(axis="y", alpha=0.25)
ax.set_axisbelow(True)

# Evidenzia il numero di vendite dell'anno più frequente.
massimo = len(prezzi_per_anno[anno_piu_frequente])

ax.annotate(
    f"{anno_piu_frequente}: "
    f"{formato_migliaia(massimo, None)} vendite",
    xy=(anno_piu_frequente, massimo),
    xytext=(0, 10),
    textcoords="offset points",
    ha="center",
    fontweight="bold",
    color="#174A7E"
)

ax.set_ylim(0, max(conteggi) * 1.15)

fig.text(
    0.5,
    0.02,
    f"Vendite rappresentate: "
    f"{formato_migliaia(vendite_valide, None)}. "
    "La barra più scura identifica l'anno più frequente.",
    ha="center",
    fontsize=10
)

fig.tight_layout(rect=[0, 0.06, 1, 1])

file_grafico_vendite = (
    cartella_risultati / "distribuzione_anni.png"
)

salva_figura(fig, file_grafico_vendite, dpi=200, bbox_inches='tight')


# ---------------------------------------------------------
# 7. GRAFICO DEL PREZZO MEDIANO PER ANNO
# ---------------------------------------------------------

fig, ax = plt.subplots(figsize=(13, 6))

# Rappresenta tutti gli anni osservati.
# Non uniamo i punti con una linea, perché gli anni
# identificano i modelli dei veicoli e non le date
# in cui sono state effettuate le vendite.

ax.scatter(
    anni,
    prezzi_mediani,
    color="#174A7E",
    s=50,
    alpha=0.85
)

ax.set_title(
    "Prezzo mediano di vendita delle auto usate "
    "per anno del modello",
    fontsize=15,
    fontweight="bold",
    pad=15
)

ax.set_xlabel("Anno del modello del veicolo")
ax.set_ylabel("Prezzo mediano di vendita (USD)")

ax.yaxis.set_major_formatter(
    FuncFormatter(formato_migliaia)
)

ax.set_xticks(range(min(anni), max(anni) + 1, 2))

ax.tick_params(axis="x", rotation=45)

ax.grid(alpha=0.25)
ax.set_axisbelow(True)
ax.set_ylim(bottom=0)

fig.text(
    0.5,
    0.02,
    "Ogni punto rappresenta il prezzo mediano "
    "delle vendite relative a uno specifico anno del modello.",
    ha="center",
    fontsize=10
)

fig.tight_layout(rect=[0, 0.06, 1, 1])

file_grafico_prezzi = (
    cartella_risultati / "prezzo_mediano_per_anno.png"
)

salva_figura(fig, file_grafico_prezzi, dpi=200, bbox_inches='tight')


# ---------------------------------------------------------
# 8. CONFERMA DEL SALVATAGGIO
# ---------------------------------------------------------

print("\nGrafici salvati in:")
print(file_grafico_vendite)
print(file_grafico_prezzi)

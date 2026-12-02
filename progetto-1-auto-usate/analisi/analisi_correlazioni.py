import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np

# SciPy è già una dipendenza di scikit-learn e statsmodels.
# Utilizziamo rankdata per calcolare i ranghi di Spearman,
# gestendo correttamente anche i valori ripetuti.
from scipy.stats import rankdata

# Riutilizza le funzioni già definite nell'analisi multivariata.
# In questo modo manteniamo la stessa normalizzazione
# dello stato di conservazione.
from analisi_multivariata import (
    numero_o_nan,
    converti_condition
)


# ---------------------------------------------------------
# 1. PARAMETRI DELL'ANALISI
# ---------------------------------------------------------

# Definisce i nomi delle variabili considerate.
NOMI_VARIABILI = [
    "year",
    "odometer",
    "condition_score",
    "sellingprice"
]

# Definisce le etichette italiane utilizzate nei grafici.
ETICHETTE_VARIABILI = [
    "Anno del modello",
    "Percorrenza",
    "Condizione",
    "Prezzo di vendita"
]

# Individua le due letture estreme già osservate
# durante le precedenti analisi.
PERCORRENZA_MINIMA_ANOMALA = 1
PERCORRENZA_MASSIMA_ANOMALA = 999999

# Definisce le fasce di anno utilizzate
# nelle precedenti heatmap.
LIMITI_ANNO = [
    0,
    2000,
    2005,
    2010,
    2013,
    2016
]

ETICHETTE_ANNO = [
    "Prima del 2000",
    "2000 - 2004",
    "2005 - 2009",
    "2010 - 2012",
    "2013 - 2015"
]

# Limite superiore della prima fascia di percorrenza.
LIMITE_PERCORRENZA_BASSA = 25000

# Limite superiore della seconda fascia di percorrenza.
LIMITE_SECONDA_FASCIA = 50000


# ---------------------------------------------------------
# 2. FUNZIONI DI SUPPORTO
# ---------------------------------------------------------

def formato_migliaia(valore, posizione=None):
    """Formatta i numeri con il punto delle migliaia."""

    return f"{valore:,.0f}".replace(",", ".")


def mediana_o_nan(valori):
    """Calcola la mediana se sono presenti osservazioni."""

    # Evita di calcolare la mediana di un gruppo vuoto.
    if len(valori) == 0:

        return np.nan

    return float(np.median(valori))


def formatta_statistica(valore):
    """Formatta una statistica oppure segnala dati assenti."""

    if not np.isfinite(valore):

        return "N/D"

    return f"{valore:.2f}"


# ---------------------------------------------------------
# 3. LETTURA DEL DATASET
# ---------------------------------------------------------

def leggi_dataset(percorso_csv):
    """Legge le quattro variabili numeriche."""

    # Inizializza una lista per ciascuna variabile.
    anni = []
    percorrenze = []
    condizioni = []
    prezzi = []

    with percorso_csv.open(
        encoding="utf-8-sig",
        newline=""
    ) as file:

        # Accede alle colonne utilizzando il loro nome.
        lettore = csv.DictReader(file)

        for vendita in lettore:

            # Recupera l'anno del modello.
            anni.append(
                numero_o_nan(vendita["year"])
            )

            # Recupera la lettura del contachilometri.
            percorrenze.append(
                numero_o_nan(vendita["odometer"])
            )

            # Applica la normalizzazione della condizione
            # già verificata nelle analisi precedenti.
            condizioni.append(
                converti_condition(vendita["condition"])
            )

            # Recupera il prezzo effettivo di vendita.
            prezzi.append(
                numero_o_nan(vendita["sellingprice"])
            )

    # Costruisce una matrice NumPy.
    # Ogni riga rappresenta una vendita.
    # Ogni colonna rappresenta una variabile.
    dati = np.column_stack([
        anni,
        percorrenze,
        condizioni,
        prezzi
    ])

    return dati


# ---------------------------------------------------------
# 4. CALCOLO DELLA CORRELAZIONE DI PEARSON
# ---------------------------------------------------------

def calcola_pearson(dati):
    """Calcola la matrice di correlazione di Pearson."""

    # rowvar=False indica che le variabili
    # sono rappresentate dalle colonne della matrice.
    matrice = np.corrcoef(
        dati,
        rowvar=False
    )

    return matrice


# ---------------------------------------------------------
# 5. CALCOLO DELLA CORRELAZIONE DI SPEARMAN
# ---------------------------------------------------------

def calcola_spearman(dati):
    """Calcola la matrice di correlazione di Spearman."""

    # Trasforma ciascuna variabile nei rispettivi ranghi.
    #
    # method="average" assegna il rango medio
    # alle osservazioni che presentano lo stesso valore.
    #
    # Questa scelta è importante perché year e
    # condition_score presentano molti valori ripetuti.
    ranghi = np.column_stack([
        rankdata(
            dati[:, indice],
            method="average"
        )
        for indice in range(dati.shape[1])
    ])

    # La correlazione di Spearman corrisponde
    # alla correlazione di Pearson calcolata sui ranghi.
    matrice = np.corrcoef(
        ranghi,
        rowvar=False
    )

    return matrice


# ---------------------------------------------------------
# 6. CONTROLLI DELLE MATRICI DI CORRELAZIONE
# ---------------------------------------------------------

def verifica_matrice(matrice):
    """Verifica le proprietà della matrice di correlazione."""

    # Verifica che la matrice abbia le dimensioni previste.
    assert matrice.shape == (4, 4)

    # Verifica che tutti i coefficienti siano disponibili.
    assert np.isfinite(matrice).all()

    # Verifica che la matrice sia simmetrica.
    assert np.allclose(
        matrice,
        matrice.T
    )

    # La correlazione di una variabile con sé stessa
    # deve essere pari a 1.
    assert np.allclose(
        np.diag(matrice),
        1
    )

    # Verifica che i coefficienti siano compresi
    # tra -1 e +1, considerando gli arrotondamenti numerici.
    assert (
        (matrice >= -1.00000001)
        & (matrice <= 1.00000001)
    ).all()


# ---------------------------------------------------------
# 7. STAMPA DELLE MATRICI
# ---------------------------------------------------------

def stampa_matrice(matrice, titolo):
    """Mostra una matrice di correlazione nel terminale."""

    print(f"\n{titolo}")
    print("-" * 100)

    # Stampa i nomi delle variabili nelle colonne.
    intestazione = f"{'Variabile':<22}"

    for nome in NOMI_VARIABILI:

        intestazione += f"{nome:>20}"

    print(intestazione)

    # Stampa ciascuna riga della matrice.
    for indice, nome in enumerate(NOMI_VARIABILI):

        riga = f"{nome:<22}"

        for valore in matrice[indice]:

            riga += f"{valore:>20.4f}"

        print(riga)


# ---------------------------------------------------------
# 8. CREAZIONE DELLE HEATMAP DI CORRELAZIONE
# ---------------------------------------------------------

def crea_heatmap_correlazione(
    matrice,
    titolo,
    numero_osservazioni,
    percorso
):
    """Crea una rappresentazione grafica delle correlazioni."""

    # Crea la figura.
    fig, ax = plt.subplots(figsize=(10, 8))

    # Utilizza una scala cromatica divergente:
    # blu per valori negativi;
    # bianco per valori vicini a zero;
    # rosso per valori positivi.
    #
    # Mantiene la stessa scala da -1 a +1
    # per confrontare correttamente le due matrici.
    immagine = ax.imshow(
        matrice,
        cmap="RdBu_r",
        vmin=-1,
        vmax=1
    )

    # Inserisce i nomi delle variabili sugli assi.
    ax.set_xticks(
        range(len(ETICHETTE_VARIABILI)),
        labels=ETICHETTE_VARIABILI
    )

    ax.set_yticks(
        range(len(ETICHETTE_VARIABILI)),
        labels=ETICHETTE_VARIABILI
    )

    # Ruota le etichette per migliorare la leggibilità.
    plt.setp(
        ax.get_xticklabels(),
        rotation=25,
        ha="right"
    )

    # Inserisce il coefficiente in ciascuna cella.
    for riga in range(matrice.shape[0]):

        for colonna in range(matrice.shape[1]):

            valore = matrice[riga, colonna]

            # Utilizza un colore del testo
            # che garantisca un contrasto adeguato.
            colore_testo = (
                "white"
                if abs(valore) >= 0.65
                else "black"
            )

            ax.text(
                colonna,
                riga,
                f"{valore:.3f}",
                ha="center",
                va="center",
                fontsize=14,
                fontweight="bold",
                color=colore_testo
            )

    # Inserisce il titolo descrittivo.
    ax.set_title(
        titolo,
        fontsize=16,
        fontweight="bold",
        pad=18
    )

    # Aggiunge la barra cromatica dei coefficienti.
    barra_colori = fig.colorbar(
        immagine,
        ax=ax,
        ticks=[-1, -0.5, 0, 0.5, 1]
    )

    barra_colori.set_label(
        "Coefficiente di correlazione"
    )

    # Specifica il numero di osservazioni utilizzate.
    fig.text(
        0.5,
        0.025,
        f"Analisi effettuata su "
        f"{formato_migliaia(numero_osservazioni)} "
        "vendite con tutte le variabili disponibili.",
        ha="center",
        fontsize=10
    )

    # Organizza gli elementi della figura.
    fig.tight_layout(rect=[0, 0.07, 1, 1])

    # Salva il grafico.
    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    # Chiude la figura liberando la memoria.
    plt.close(fig)


# ---------------------------------------------------------
# 9. CONFRONTO DELLE CORRELAZIONI CON IL PREZZO
# ---------------------------------------------------------

def confronta_correlazioni_prezzo(
    pearson,
    spearman,
    percorso
):
    """Confronta le correlazioni delle feature con il prezzo."""

    # L'ultima colonna rappresenta sellingprice.
    # Considera soltanto le prime tre variabili,
    # escludendo la correlazione del prezzo con sé stesso.
    valori_pearson = pearson[:3, 3]
    valori_spearman = spearman[:3, 3]

    print("\nCORRELAZIONI CON IL PREZZO DI VENDITA")
    print("-" * 85)

    print(
        f"{'Variabile':<22}"
        f"{'Pearson':>15}"
        f"{'Spearman':>15}"
        f"{'Differenza':>15}"
    )

    for indice in range(3):

        # Calcola la differenza tra i coefficienti.
        differenza = (
            valori_spearman[indice]
            - valori_pearson[indice]
        )

        print(
            f"{NOMI_VARIABILI[indice]:<22}"
            f"{valori_pearson[indice]:>15.4f}"
            f"{valori_spearman[indice]:>15.4f}"
            f"{differenza:>15.4f}"
        )

    # Crea le posizioni delle categorie.
    posizioni = np.arange(3)

    # Definisce la larghezza delle barre.
    larghezza = 0.35

    # Crea la figura.
    fig, ax = plt.subplots(figsize=(11, 6))

    # Rappresenta i coefficienti di Pearson.
    barre_pearson = ax.bar(
        posizioni - larghezza / 2,
        valori_pearson,
        larghezza,
        label="Pearson",
        color="#174A7E"
    )

    # Rappresenta i coefficienti di Spearman.
    barre_spearman = ax.bar(
        posizioni + larghezza / 2,
        valori_spearman,
        larghezza,
        label="Spearman",
        color="#83B5DB"
    )

    # Mostra i coefficienti accanto alle barre.
    ax.bar_label(
        barre_pearson,
        fmt="%.3f",
        padding=4
    )

    ax.bar_label(
        barre_spearman,
        fmt="%.3f",
        padding=4
    )

    # Inserisce le etichette delle variabili.
    ax.set_xticks(
        posizioni,
        labels=ETICHETTE_VARIABILI[:3]
    )

    # Mantiene visibile l'intero intervallo
    # dei coefficienti di correlazione.
    ax.set_ylim(-1.1, 1.1)

    # Evidenzia la linea corrispondente
    # all'assenza di correlazione.
    ax.axhline(
        0,
        color="#555555",
        linewidth=1
    )

    # Inserisce titolo ed etichetta dell'asse.
    ax.set_title(
        "Confronto delle correlazioni "
        "delle caratteristiche con il prezzo di vendita",
        fontsize=14,
        fontweight="bold",
        pad=15
    )

    ax.set_ylabel("Coefficiente di correlazione")

    # Inserisce la legenda e la griglia.
    ax.legend()

    ax.grid(
        axis="y",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    # Specifica che entrambe le analisi
    # utilizzano le stesse osservazioni.
    fig.text(
        0.5,
        0.025,
        "Pearson e Spearman sono calcolati "
        "sullo stesso insieme di osservazioni complete.",
        ha="center",
        fontsize=10
    )

    fig.tight_layout(rect=[0, 0.07, 1, 1])

    # Salva il grafico.
    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ---------------------------------------------------------
# 10. ANALISI DELLE PERCORRENZE ESTREME
# ---------------------------------------------------------

def analizza_percorrenze_estreme(dati):
    """Approfondisce le letture pari a 1 e 999.999."""

    # Recupera separatamente le colonne della matrice.
    anni = dati[:, 0]
    percorrenze = dati[:, 1]
    condizioni = dati[:, 2]
    prezzi = dati[:, 3]

    # Individua le vendite con percorrenza disponibile.
    maschera_disponibili = np.isfinite(percorrenze)

    numero_disponibili = int(
        maschera_disponibili.sum()
    )

    print("\nANALISI DELLE PERCORRENZE ESTREME")
    print("-" * 85)

    print(
        f"Vendite con percorrenza disponibile: "
        f"{numero_disponibili}"
    )

    # Analizza separatamente i due valori estremi.
    for valore in [
        PERCORRENZA_MINIMA_ANOMALA,
        PERCORRENZA_MASSIMA_ANOMALA
    ]:

        # Seleziona le vendite con la lettura considerata.
        maschera = percorrenze == valore

        numero = int(maschera.sum())

        print(f"\nPERCORRENZA PARI A {valore}")

        print(f"Numero di vendite: {numero}")

        print(
            f"Percentuale sulle percorrenze disponibili: "
            f"{numero / numero_disponibili * 100:.4f}%"
        )

        # Calcola le caratteristiche mediane del gruppo.
        anno_mediano = mediana_o_nan(
            anni[maschera]
        )

        prezzo_mediano = mediana_o_nan(
            prezzi[maschera]
        )

        # La condizione viene calcolata soltanto
        # utilizzando i punteggi disponibili.
        condizioni_gruppo = condizioni[maschera]

        condizioni_valide = condizioni_gruppo[
            np.isfinite(condizioni_gruppo)
        ]

        condizione_mediana = mediana_o_nan(
            condizioni_valide
        )

        print(
            f"Anno mediano: "
            f"{formatta_statistica(anno_mediano)}"
        )

        print(
            f"Prezzo mediano: "
            f"{formatta_statistica(prezzo_mediano)} USD"
        )

        print(
            f"Condizioni disponibili: "
            f"{len(condizioni_valide)}"
        )

        print(
            f"Condizione mediana: "
            f"{formatta_statistica(condizione_mediana)}"
        )

        # Mostra la distribuzione delle letture estreme
        # nelle fasce di anno già utilizzate.
        print("\nDistribuzione per fascia di anno:")

        for indice, etichetta in enumerate(ETICHETTE_ANNO):

            maschera_anno = (
                (anni >= LIMITI_ANNO[indice])
                & (anni < LIMITI_ANNO[indice + 1])
            )

            conteggio = int(
                (maschera & maschera_anno).sum()
            )

            print(
                f"{etichetta:<25}"
                f"{conteggio:>10}"
            )


# ---------------------------------------------------------
# 11. ANALISI DELLE PERCORRENZE BASSE
# ---------------------------------------------------------

def analizza_percorrenze_basse(dati, percorso):
    """Verifica l'effetto delle letture pari a 1."""

    # Recupera le variabili utilizzate.
    anni = dati[:, 0]
    percorrenze = dati[:, 1]
    prezzi = dati[:, 3]

    # Inizializza le liste per il grafico.
    mediane_originali = []
    mediane_senza_uno = []
    mediane_seconda_fascia = []

    print("\nANALISI DELLE PERCORRENZE INFERIORI A 25000")
    print("-" * 110)

    print(
        f"{'Fascia anno':<20}"
        f"{'Vendite':>10}"
        f"{'Odometer=1':>14}"
        f"{'Quota (%)':>12}"
        f"{'Mediana orig.':>17}"
        f"{'Med. senza 1':>17}"
        f"{'Med. 25-50k':>17}"
    )

    # Analizza separatamente ciascuna fascia di anno.
    for indice, etichetta in enumerate(ETICHETTE_ANNO):

        # Individua le vendite della fascia di anno.
        maschera_anno = (
            (anni >= LIMITI_ANNO[indice])
            & (anni < LIMITI_ANNO[indice + 1])
        )

        # Seleziona la prima fascia di percorrenza.
        maschera_bassa = (
            maschera_anno
            & np.isfinite(percorrenze)
            & (percorrenze >= 0)
            & (percorrenze < LIMITE_PERCORRENZA_BASSA)
        )

        # Individua le letture pari a 1.
        maschera_uno = (
            maschera_bassa
            & (percorrenze == PERCORRENZA_MINIMA_ANOMALA)
        )

        # Costruisce un gruppo alternativo che esclude
        # temporaneamente soltanto le letture pari a 1.
        maschera_senza_uno = (
            maschera_bassa
            & (percorrenze != PERCORRENZA_MINIMA_ANOMALA)
        )

        # Seleziona la seconda fascia di percorrenza.
        maschera_seconda = (
            maschera_anno
            & (percorrenze >= LIMITE_PERCORRENZA_BASSA)
            & (percorrenze < LIMITE_SECONDA_FASCIA)
        )

        # Calcola la numerosità dei gruppi.
        numero = int(maschera_bassa.sum())

        numero_uno = int(maschera_uno.sum())

        numero_senza_uno = int(
            maschera_senza_uno.sum()
        )

        numero_seconda = int(
            maschera_seconda.sum()
        )

        # Calcola la quota delle letture pari a 1
        # all'interno della prima fascia di percorrenza.
        quota_uno = (
            numero_uno / numero * 100
            if numero > 0
            else 0
        )

        # Calcola i prezzi mediani dei tre gruppi.
        mediana_originale = mediana_o_nan(
            prezzi[maschera_bassa]
        )

        mediana_senza_uno = mediana_o_nan(
            prezzi[maschera_senza_uno]
        )

        mediana_seconda = mediana_o_nan(
            prezzi[maschera_seconda]
        )

        # Conserva i risultati per il grafico.
        mediane_originali.append(mediana_originale)
        mediane_senza_uno.append(mediana_senza_uno)
        mediane_seconda_fascia.append(mediana_seconda)

        # Mostra i risultati numerici.
        print(
            f"{etichetta:<20}"
            f"{numero:>10}"
            f"{numero_uno:>14}"
            f"{quota_uno:>12.2f}"
            f"{formatta_statistica(mediana_originale):>17}"
            f"{formatta_statistica(mediana_senza_uno):>17}"
            f"{formatta_statistica(mediana_seconda):>17}"
        )

        # Riporta anche le numerosità dei gruppi alternativi,
        # necessarie per interpretare correttamente le mediane.
        print(
            f"  Vendite dopo esclusione temporanea: "
            f"{numero_senza_uno}; "
            f"vendite seconda fascia: {numero_seconda}"
        )

    # -----------------------------------------------------
    # CREAZIONE DEL GRAFICO DI CONFRONTO
    # -----------------------------------------------------

    # Definisce le posizioni delle fasce di anno.
    posizioni = np.arange(len(ETICHETTE_ANNO))

    larghezza = 0.25

    # Crea la figura.
    fig, ax = plt.subplots(figsize=(14, 7))

    # Rappresenta le mediane originali della prima fascia.
    ax.bar(
        posizioni - larghezza,
        mediane_originali,
        larghezza,
        color="#174A7E",
        label="0 - 24.999: tutti i valori"
    )

    # Rappresenta le mediane della prima fascia
    # dopo l'esclusione temporanea delle letture pari a 1.
    ax.bar(
        posizioni,
        mediane_senza_uno,
        larghezza,
        color="#83B5DB",
        label="0 - 24.999: senza letture pari a 1"
    )

    # Rappresenta le mediane della seconda fascia.
    ax.bar(
        posizioni + larghezza,
        mediane_seconda_fascia,
        larghezza,
        color="#E0A052",
        label="25.000 - 49.999"
    )

    # Inserisce le etichette delle fasce di anno.
    ax.set_xticks(
        posizioni,
        labels=ETICHETTE_ANNO
    )

    # Inserisce il titolo.
    ax.set_title(
        "Effetto delle letture del contachilometri pari a 1 "
        "sui prezzi mediani",
        fontsize=14,
        fontweight="bold",
        pad=15
    )

    # Specifica l'unità dei prezzi.
    ax.set_ylabel("Prezzo mediano di vendita (USD)")

    ax.set_xlabel("Fascia dell'anno del modello")

    # Formatta l'asse verticale.
    ax.yaxis.set_major_formatter(
        FuncFormatter(formato_migliaia)
    )

    # Inserisce legenda e griglia.
    ax.legend()

    ax.grid(
        axis="y",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    # Specifica che il confronto non comporta
    # la rimozione definitiva delle vendite.
    fig.text(
        0.5,
        0.025,
        "Esclusione temporanea a scopo esplorativo. "
        "Nessuna modifica al dataset filtrato.",
        ha="center",
        fontsize=10
    )

    fig.tight_layout(rect=[0, 0.07, 1, 1])

    # Salva il grafico.
    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ---------------------------------------------------------
# 12. ANALISI DI SENSIBILITA' DELLE CORRELAZIONI
# ---------------------------------------------------------

def analisi_sensibilita(
    dati_completi,
    pearson_originale,
    spearman_originale,
    percorso
):
    """Verifica la sensibilità ai valori estremi."""

    # Individua le percorrenze delle osservazioni complete.
    percorrenze = dati_completi[:, 1]

    # Costruisce una maschera che esclude temporaneamente
    # soltanto le letture pari a 1 e 999.999.
    maschera = (
        (percorrenze != PERCORRENZA_MINIMA_ANOMALA)
        & (percorrenze != PERCORRENZA_MASSIMA_ANOMALA)
    )

    # Crea un nuovo insieme di osservazioni
    # senza modificare la matrice originale.
    dati_alternativi = dati_completi[maschera]

    numero_esclusi = (
        len(dati_completi)
        - len(dati_alternativi)
    )

    print("\nANALISI DI SENSIBILITA' DELLE CORRELAZIONI")
    print("-" * 100)

    print(
        f"Osservazioni complete originali: "
        f"{len(dati_completi)}"
    )

    print(
        f"Osservazioni temporaneamente escluse: "
        f"{numero_esclusi}"
    )

    print(
        f"Osservazioni complete alternative: "
        f"{len(dati_alternativi)}"
    )

    # Ricalcola entrambe le matrici sullo stesso
    # insieme alternativo di osservazioni.
    pearson_alternativo = calcola_pearson(
        dati_alternativi
    )

    spearman_alternativo = calcola_spearman(
        dati_alternativi
    )

    # Verifica le proprietà delle nuove matrici.
    verifica_matrice(pearson_alternativo)
    verifica_matrice(spearman_alternativo)

    # Mostra le matrici ottenute.
    stampa_matrice(
        pearson_alternativo,
        "PEARSON SENZA PERCORRENZE ESTREME"
    )

    stampa_matrice(
        spearman_alternativo,
        "SPEARMAN SENZA PERCORRENZE ESTREME"
    )

    # Calcola le variazioni di tutti i coefficienti.
    differenze_pearson = (
        pearson_alternativo - pearson_originale
    )

    differenze_spearman = (
        spearman_alternativo - spearman_originale
    )

    # Mostra il confronto di tutte le coppie di variabili.
    print("\nVARIAZIONI DELLE CORRELAZIONI")
    print("-" * 115)

    print(
        f"{'Coppia di variabili':<38}"
        f"{'Pearson orig.':>15}"
        f"{'Pearson alt.':>15}"
        f"{'Delta P':>12}"
        f"{'Spearman orig.':>17}"
        f"{'Spearman alt.':>16}"
        f"{'Delta S':>12}"
    )

    # Analizza soltanto le celle sopra la diagonale,
    # evitando di riportare due volte la stessa coppia.
    for riga in range(4):

        for colonna in range(riga + 1, 4):

            coppia = (
                f"{NOMI_VARIABILI[riga]} - "
                f"{NOMI_VARIABILI[colonna]}"
            )

            print(
                f"{coppia:<38}"
                f"{pearson_originale[riga, colonna]:>15.4f}"
                f"{pearson_alternativo[riga, colonna]:>15.4f}"
                f"{differenze_pearson[riga, colonna]:>12.4f}"
                f"{spearman_originale[riga, colonna]:>17.4f}"
                f"{spearman_alternativo[riga, colonna]:>16.4f}"
                f"{differenze_spearman[riga, colonna]:>12.4f}"
            )

    # -----------------------------------------------------
    # CREAZIONE DEL GRAFICO DI SENSIBILITA'
    # -----------------------------------------------------

    # Seleziona le correlazioni della percorrenza
    # con anno, condizione e prezzo.
    indici = [0, 2, 3]

    etichette = [
        "Anno del modello",
        "Condizione",
        "Prezzo di vendita"
    ]

    posizioni = np.arange(len(indici))

    larghezza = 0.19

    # Crea la figura.
    fig, ax = plt.subplots(figsize=(13, 7))

    # Confronta Pearson originale e alternativo.
    barre_p_originale = ax.bar(
        posizioni - 1.5 * larghezza,
        pearson_originale[1, indici],
        larghezza,
        color="#174A7E",
        label="Pearson originale"
    )

    barre_p_alternativo = ax.bar(
        posizioni - 0.5 * larghezza,
        pearson_alternativo[1, indici],
        larghezza,
        color="#83B5DB",
        label="Pearson senza estremi"
    )

    # Confronta Spearman originale e alternativo.
    barre_s_originale = ax.bar(
        posizioni + 0.5 * larghezza,
        spearman_originale[1, indici],
        larghezza,
        color="#236B45",
        label="Spearman originale"
    )

    barre_s_alternativo = ax.bar(
        posizioni + 1.5 * larghezza,
        spearman_alternativo[1, indici],
        larghezza,
        color="#8BC6A2",
        label="Spearman senza estremi"
    )

    # Riporta i coefficienti accanto alle barre.
    for barre in [
        barre_p_originale,
        barre_p_alternativo,
        barre_s_originale,
        barre_s_alternativo
    ]:

        ax.bar_label(
            barre,
            fmt="%.3f",
            padding=4,
            fontsize=9
        )

    # Inserisce le etichette delle categorie.
    ax.set_xticks(
        posizioni,
        labels=etichette
    )

    # Mantiene una scala comune dei coefficienti.
    ax.set_ylim(-1.1, 1.1)

    # Evidenzia la linea dello zero.
    ax.axhline(
        0,
        color="#555555",
        linewidth=1
    )

    # Inserisce il titolo.
    ax.set_title(
        "Sensibilità delle correlazioni della percorrenza "
        "alle letture estreme",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_ylabel("Coefficiente di correlazione")

    # Inserisce la legenda.
    ax.legend(
        ncol=2,
        loc="upper center"
    )

    # Inserisce una griglia orizzontale.
    ax.grid(
        axis="y",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    # Specifica le osservazioni escluse temporaneamente.
    fig.text(
        0.5,
        0.025,
        f"Confronto dopo l'esclusione temporanea di "
        f"{formato_migliaia(numero_esclusi)} vendite "
        "con percorrenza pari a 1 o 999.999.",
        ha="center",
        fontsize=10
    )

    fig.tight_layout(rect=[0, 0.07, 1, 1])

    # Salva il grafico.
    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ---------------------------------------------------------
# 13. FUNZIONE PRINCIPALE
# ---------------------------------------------------------

def main():

    # Individua la cartella principale del progetto.
    cartella_progetto = Path(__file__).resolve().parents[1]

    # Definisce il percorso del dataset filtrato.
    percorso_csv = (
        cartella_progetto
        / "dati"
        / "vendite_filtrate.csv"
    )

    # Definisce e crea la cartella dei risultati.
    cartella_risultati = (
        cartella_progetto / "risultati"
    )

    cartella_risultati.mkdir(exist_ok=True)

    # Legge il dataset.
    dati = leggi_dataset(percorso_csv)

    # Seleziona le osservazioni che presentano
    # tutte e quattro le variabili disponibili.
    maschera_complete = np.isfinite(dati).all(
        axis=1
    )

    dati_completi = dati[maschera_complete]

    # Calcola il numero di osservazioni.
    totale_vendite = len(dati)

    numero_complete = len(dati_completi)

    numero_incomplete = (
        totale_vendite - numero_complete
    )

    # Verifica la completezza dei conteggi.
    assert (
        numero_complete + numero_incomplete
        == totale_vendite
    )

    # Verifica che sia disponibile un numero
    # sufficiente di osservazioni complete.
    assert numero_complete >= 2

    # Verifica che nessuna variabile sia costante.
    assert (
        np.std(dati_completi, axis=0) > 0
    ).all()

    # Mostra i controlli iniziali.
    print("\nANALISI DELLE CORRELAZIONI")
    print("-" * 85)

    print(f"Vendite complessive: {totale_vendite}")

    print(
        f"Vendite complete: "
        f"{numero_complete}"
    )

    print(
        f"Vendite incomplete: "
        f"{numero_incomplete}"
    )

    print(
        f"Percentuale di osservazioni complete: "
        f"{numero_complete / totale_vendite * 100:.2f}%"
    )


    # -----------------------------------------------------
    # 14. CALCOLO DELLE MATRICI ORIGINALI
    # -----------------------------------------------------

    # Calcola le correlazioni di Pearson.
    pearson = calcola_pearson(
        dati_completi
    )

    # Calcola le correlazioni di Spearman.
    spearman = calcola_spearman(
        dati_completi
    )

    # Verifica la correttezza strutturale delle matrici.
    verifica_matrice(pearson)

    verifica_matrice(spearman)

    # Mostra le matrici nel terminale.
    stampa_matrice(
        pearson,
        "MATRICE DI CORRELAZIONE PEARSON"
    )

    stampa_matrice(
        spearman,
        "MATRICE DI CORRELAZIONE SPEARMAN"
    )


    # -----------------------------------------------------
    # 15. CREAZIONE DELLE HEATMAP
    # -----------------------------------------------------

    # Definisce il percorso della matrice di Pearson.
    file_pearson = (
        cartella_risultati
        / "correlazione_pearson.png"
    )

    crea_heatmap_correlazione(
        pearson,
        "Matrice di correlazione di Pearson",
        numero_complete,
        file_pearson
    )

    # Definisce il percorso della matrice di Spearman.
    file_spearman = (
        cartella_risultati
        / "correlazione_spearman.png"
    )

    crea_heatmap_correlazione(
        spearman,
        "Matrice di correlazione di Spearman",
        numero_complete,
        file_spearman
    )


    # -----------------------------------------------------
    # 16. CONFRONTO DELLE CORRELAZIONI CON IL PREZZO
    # -----------------------------------------------------

    file_confronto = (
        cartella_risultati
        / "correlazioni_con_prezzo.png"
    )

    confronta_correlazioni_prezzo(
        pearson,
        spearman,
        file_confronto
    )


    # -----------------------------------------------------
    # 17. ANALISI DELLE LETTURE ESTREME
    # -----------------------------------------------------

    # Utilizza l'intero dataset, perché l'analisi
    # delle percorrenze non richiede necessariamente
    # la disponibilità dello stato di conservazione.
    analizza_percorrenze_estreme(dati)


    # -----------------------------------------------------
    # 18. ANALISI DELLE PERCORRENZE BASSE
    # -----------------------------------------------------

    file_percorrenze_basse = (
        cartella_risultati
        / "verifica_percorrenze_basse.png"
    )

    analizza_percorrenze_basse(
        dati,
        file_percorrenze_basse
    )


    # -----------------------------------------------------
    # 19. ANALISI DI SENSIBILITA'
    # -----------------------------------------------------

    file_sensibilita = (
        cartella_risultati
        / "sensibilita_correlazioni_odometer.png"
    )

    analisi_sensibilita(
        dati_completi,
        pearson,
        spearman,
        file_sensibilita
    )


    # -----------------------------------------------------
    # 20. CONFERMA DEL SALVATAGGIO
    # -----------------------------------------------------

    print("\nGrafici salvati in:")

    print(file_pearson)
    print(file_spearman)
    print(file_confronto)
    print(file_percorrenze_basse)
    print(file_sensibilita)

    print("\nIl dataset filtrato non è stato modificato.")


# Esegue la funzione principale soltanto quando
# lo script viene avviato direttamente.
if __name__ == "__main__":
    main()
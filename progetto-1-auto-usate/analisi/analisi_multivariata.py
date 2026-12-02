import csv
from collections import defaultdict
from pathlib import Path
from statistics import median

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np


# ---------------------------------------------------------
# 1. PARAMETRI DELL'ANALISI
# ---------------------------------------------------------

# Numero massimo di osservazioni rappresentate
# nei diagrammi a dispersione.
#
# Il campionamento riguarda soltanto la visualizzazione:
# le statistiche vengono calcolate su tutti i dati validi.
DIMENSIONE_CAMPIONE = 20000

# Imposta un seme casuale fisso per rendere
# il campionamento riproducibile.
RANDOM_STATE = 42

# Limite grafico della percorrenza negli scatter plot.
# Serve a ingrandire la zona contenente la maggior parte
# delle osservazioni, senza modificare il dataset.
LIMITE_PERCORRENZA_GRAFICO = 300000

# Numero minimo di osservazioni richiesto
# per visualizzare il prezzo mediano nelle heatmap.
MINIMO_VENDITE = 100

# Definisce le fasce di percorrenza già utilizzate
# durante le precedenti analisi.
LIMITI_PERCORRENZA = [
    0,
    25000,
    50000,
    100000,
    float("inf")
]

ETICHETTE_PERCORRENZA = [
    "0 - 24.999",
    "25.000 - 49.999",
    "50.000 - 99.999",
    "100.000 e oltre"
]

# Definisce intervalli dell'anno del modello.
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

# Definisce le fasce dello stato di conservazione.
LIMITI_CONDIZIONE = [
    1,
    2,
    3,
    4,
    5.1
]

ETICHETTE_CONDIZIONE = [
    "1,0 - 1,9",
    "2,0 - 2,9",
    "3,0 - 3,9",
    "4,0 - 5,0"
]


# ---------------------------------------------------------
# 2. FUNZIONI DI SUPPORTO
# ---------------------------------------------------------

def numero_o_nan(valore):
    """Converte un campo numerico in float."""

    # Elimina eventuali spazi.
    valore = valore.strip()

    # Una cella vuota viene rappresentata con NaN.
    return float(valore) if valore else np.nan


def converti_condition(codice):
    """Normalizza lo stato di conservazione."""

    # Riprende la convenzione già verificata
    # durante l'analisi della variabile condition.
    codice = codice.strip()

    # Gestisce i valori mancanti.
    if not codice:

        return np.nan

    # I codici interi da 1 a 5 mantengono
    # il proprio valore.
    if codice in ("1", "2", "3", "4", "5"):

        return float(codice)

    # I codici a due cifre rappresentano
    # punteggi con una cifra decimale.
    # Ad esempio, 19 diventa 1.9.
    if (
        len(codice) == 2
        and codice[0] in "1234"
        and codice[1] in "123456789"
    ):

        return int(codice) / 10

    # Segnala eventuali codici inattesi.
    raise ValueError(
        f"Codice condition non riconosciuto: {codice}"
    )


def formato_migliaia(valore, posizione=None):
    """Formatta i numeri con il punto delle migliaia."""

    return f"{valore:,.0f}".replace(",", ".")


def individua_fascia(valore, limiti):
    """Individua l'intervallo contenente il valore."""

    # Gli intervalli sono chiusi a sinistra
    # e aperti a destra.
    for indice in range(len(limiti) - 1):

        if limiti[indice] <= valore < limiti[indice + 1]:

            return indice

    # Segnala eventuali valori esterni
    # agli intervalli definiti.
    raise ValueError(
        f"Valore fuori dagli intervalli: {valore}"
    )


# ---------------------------------------------------------
# 3. FUNZIONE PER I DIAGRAMMI A DISPERSIONE
# ---------------------------------------------------------

def crea_scatter(
    x,
    y,
    titolo,
    etichetta_x,
    etichetta_y,
    percorso,
    formatta_x=False,
    formatta_y=False,
    limite_y=None,
    limite_x=None
):
    """Crea un diagramma a dispersione riproducibile."""

    # Seleziona soltanto le osservazioni
    # con entrambe le variabili disponibili.
    maschera = np.isfinite(x) & np.isfinite(y)

    x_validi = x[maschera]
    y_validi = y[maschera]

    numero_validi = len(x_validi)

    # Verifica che siano presenti osservazioni.
    if numero_validi == 0:

        raise ValueError(
            "Nessuna osservazione valida per lo scatter plot."
        )

    # Inizializza il generatore casuale.
    generatore = np.random.default_rng(RANDOM_STATE)

    # Seleziona un campione casuale senza reinserimento.
    # Utilizza tutti i dati se il gruppo è più piccolo
    # della dimensione massima del campione.
    numero_campione = min(
        DIMENSIONE_CAMPIONE,
        numero_validi
    )

    indici = generatore.choice(
        numero_validi,
        size=numero_campione,
        replace=False
    )

    x_campione = x_validi[indici]
    y_campione = y_validi[indici]

    # Crea la figura.
    fig, ax = plt.subplots(figsize=(13, 7))

    # Utilizza punti piccoli e semitrasparenti
    # per ridurre la sovrapposizione delle osservazioni.
    ax.scatter(
        x_campione,
        y_campione,
        s=9,
        alpha=0.15,
        color="#174A7E",
        edgecolors="none",
        rasterized=True
    )

    # Inserisce il titolo descrittivo.
    ax.set_title(
        titolo,
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    # Specifica le variabili rappresentate.
    ax.set_xlabel(etichetta_x)
    ax.set_ylabel(etichetta_y)

    # Formatta gli assi numerici quando necessario.
    if formatta_x:

        ax.xaxis.set_major_formatter(
            FuncFormatter(formato_migliaia)
        )

    if formatta_y:

        ax.yaxis.set_major_formatter(
            FuncFormatter(formato_migliaia)
        )

    # Imposta eventuali limiti grafici degli assi.
    # Questi limiti modificano soltanto la rappresentazione
    # e non comportano l'eliminazione delle osservazioni.
    if limite_x is not None:

        ax.set_xlim(*limite_x)

    if limite_y is not None:

        ax.set_ylim(*limite_y)

    # Inizializza una maschera per contare le osservazioni
    # del campione comprese nei limiti grafici.
    maschera_visibili = np.ones(
        numero_campione,
        dtype=bool
    )

    # Verifica quali punti rientrano nei limiti
    # dell'asse orizzontale.
    if limite_x is not None:

        maschera_visibili &= (
            (x_campione >= limite_x[0])
            & (x_campione <= limite_x[1])
        )

    # Verifica quali punti rientrano nei limiti
    # dell'asse verticale.
    if limite_y is not None:

        maschera_visibili &= (
            (y_campione >= limite_y[0])
            & (y_campione <= limite_y[1])
        )

    # Calcola il numero di osservazioni visibili
    # e di osservazioni esterne all'area rappresentata.
    numero_visibili = int(maschera_visibili.sum())

    numero_fuori_grafico = (
        numero_campione - numero_visibili
    )

    # Mostra nel terminale i risultati del controllo.
    print(f"\n{titolo}")
    print(f"Punti del campione: {numero_campione}")
    print(f"Punti visibili: {numero_visibili}")
    print(f"Punti fuori dai limiti grafici: {numero_fuori_grafico}")

    # Inserisce una griglia leggera.
    ax.grid(alpha=0.20)
    ax.set_axisbelow(True)

    # Riporta la dimensione del campione
    # e il numero di osservazioni effettivamente visibili.
    fig.text(
        0.5,
        0.045,
        f"Campione casuale di "
        f"{formato_migliaia(numero_campione)} vendite "
        f"su {formato_migliaia(numero_validi)} "
        "osservazioni valide.",
        ha="center",
        fontsize=10
    )

    # Specifica che i limiti grafici non modificano
    # le osservazioni contenute nel dataset.
    fig.text(
        0.5,
        0.02,
        f"Punti visibili: "
        f"{formato_migliaia(numero_visibili)}. "
        f"Fuori dai limiti grafici: "
        f"{formato_migliaia(numero_fuori_grafico)}. "
        "Nessuna vendita eliminata dal dataset.",
        ha="center",
        fontsize=10
    )

    # Lascia spazio per entrambe le note esplicative.
    fig.tight_layout(rect=[0, 0.09, 1, 1])

    # Salva il diagramma a dispersione.
    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    # Chiude la figura liberando la memoria.
    plt.close(fig)

    # Restituisce la numerosità dei dati utilizzabili.
    return numero_validi, numero_campione


# ---------------------------------------------------------
# 4. FUNZIONE PER IL BOXPLOT DELLA CONDIZIONE
# ---------------------------------------------------------

def crea_boxplot_condizione(
    anni,
    condizioni,
    percorso
):
    """Confronta la condizione per fascia di anno."""

    # Crea una lista per ciascuna fascia di anno.
    gruppi = defaultdict(list)

    # Seleziona soltanto le osservazioni complete.
    maschera = (
        np.isfinite(anni)
        & np.isfinite(condizioni)
    )

    # Raggruppa i punteggi di conservazione
    # nelle rispettive fasce di anno.
    for anno, condizione in zip(
        anni[maschera],
        condizioni[maschera]
    ):

        indice = individua_fascia(
            anno,
            LIMITI_ANNO
        )

        gruppi[indice].append(condizione)

    # Seleziona le fasce contenenti osservazioni.
    indici_validi = [
        indice
        for indice in range(len(ETICHETTE_ANNO))
        if gruppi[indice]
    ]

    # Recupera le distribuzioni da rappresentare.
    dati_boxplot = [
        gruppi[indice]
        for indice in indici_validi
    ]

    # Costruisce le etichette con la numerosità
    # di ciascun gruppo.
    etichette = [
        f"{ETICHETTE_ANNO[indice]}\n"
        f"(n={formato_migliaia(len(gruppi[indice]))})"
        for indice in indici_validi
    ]

    # Crea la figura.
    fig, ax = plt.subplots(figsize=(13, 7))

    # Rappresenta i punteggi di conservazione.
    # In questo caso mostriamo anche gli outlier,
    # poiché la variabile è limitata tra 1 e 5.
    ax.boxplot(
        dati_boxplot,
        tick_labels=etichette,
        patch_artist=True,
        showfliers=True,
        whis=1.5,
        boxprops={
            "facecolor": "#83B5DB",
            "edgecolor": "#487EAF"
        },
        medianprops={
            "color": "#174A7E",
            "linewidth": 2.5
        },
        flierprops={
            "marker": "o",
            "markersize": 3,
            "markerfacecolor": "#487EAF",
            "markeredgecolor": "#487EAF",
            "alpha": 0.3
        }
    )

    # Inserisce il titolo e le etichette.
    ax.set_title(
        "Distribuzione dello stato di conservazione "
        "per anno del modello",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_xlabel("Fascia dell'anno del modello")
    ax.set_ylabel("Punteggio di conservazione")

    # Mantiene visibile l'intera scala della condizione.
    ax.set_ylim(0.8, 5.2)

    ax.set_yticks(
        np.arange(1, 5.1, 0.5)
    )

    # Inserisce una griglia orizzontale.
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)

    # Specifica che non è stato effettuato
    # alcun campionamento per i boxplot.
    fig.text(
        0.5,
        0.025,
        "Sono utilizzate tutte le vendite con "
        "anno e condizione disponibili.",
        ha="center",
        fontsize=10
    )

    # Organizza gli elementi della figura.
    fig.tight_layout(rect=[0, 0.07, 1, 1])

    # Salva il boxplot.
    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)

    # Mostra le statistiche dei gruppi.
    print("\nCONDIZIONE PER FASCIA DI ANNO")
    print("-" * 75)

    print(
        f"{'Fascia anno':<25}"
        f"{'Vendite':>12}"
        f"{'Q1':>12}"
        f"{'Mediana':>12}"
        f"{'Q3':>12}"
    )

    for indice in indici_validi:

        # Calcola i quartili utilizzando
        # tutte le osservazioni del gruppo.
        q1, q2, q3 = np.percentile(
            gruppi[indice],
            [25, 50, 75]
        )

        print(
            f"{ETICHETTE_ANNO[indice]:<25}"
            f"{len(gruppi[indice]):>12}"
            f"{q1:>12.2f}"
            f"{q2:>12.2f}"
            f"{q3:>12.2f}"
        )


# ---------------------------------------------------------
# 5. FUNZIONE PER LA CREAZIONE DELLE HEATMAP
# ---------------------------------------------------------

def crea_heatmap(
    variabile_righe,
    percorrenze,
    prezzi,
    limiti_righe,
    etichette_righe,
    etichetta_asse_y,
    titolo,
    percorso
):
    """Crea una matrice dei prezzi mediani per gruppi."""

    # Seleziona le osservazioni con tutte
    # le variabili necessarie disponibili.
    maschera = (
        np.isfinite(variabile_righe)
        & np.isfinite(percorrenze)
        & np.isfinite(prezzi)
    )

    # Crea un dizionario per raggruppare i prezzi
    # secondo la combinazione delle due fasce.
    gruppi = defaultdict(list)

    # Raggruppa tutte le osservazioni valide.
    for valore, percorrenza, prezzo in zip(
        variabile_righe[maschera],
        percorrenze[maschera],
        prezzi[maschera]
    ):

        # Individua la fascia relativa alla riga.
        riga = individua_fascia(
            valore,
            limiti_righe
        )

        # Individua la fascia di percorrenza.
        colonna = individua_fascia(
            percorrenza,
            LIMITI_PERCORRENZA
        )

        # Conserva il prezzo nella cella corrispondente.
        gruppi[(riga, colonna)].append(prezzo)

    # Definisce le dimensioni della matrice.
    numero_righe = len(etichette_righe)
    numero_colonne = len(ETICHETTE_PERCORRENZA)

    # Inizializza la matrice delle mediane con NaN.
    # Le celle non disponibili rimarranno distinte
    # dai gruppi con prezzo effettivamente basso.
    matrice_mediane = np.full(
        (numero_righe, numero_colonne),
        np.nan
    )

    # Inizializza la matrice delle frequenze.
    matrice_conteggi = np.zeros(
        (numero_righe, numero_colonne),
        dtype=int
    )

    # Calcola la mediana di ogni gruppo.
    for (riga, colonna), valori in gruppi.items():

        numero = len(valori)

        matrice_conteggi[riga, colonna] = numero

        # Visualizza la mediana soltanto se il gruppo
        # raggiunge la soglia minima di vendite.
        if numero >= MINIMO_VENDITE:

            matrice_mediane[riga, colonna] = median(
                valori
            )

    # Verifica la completezza del raggruppamento.
    assert (
        matrice_conteggi.sum() == maschera.sum()
    ), "Errore nel raggruppamento della heatmap."

    # Verifica che esistano celle rappresentabili.
    if not np.isfinite(matrice_mediane).any():

        raise ValueError(
            "Nessuna cella raggiunge la soglia minima."
        )

    # Crea la figura.
    fig, ax = plt.subplots(figsize=(13, 8))

    # Utilizza una scala cromatica sequenziale.
    scala_colori = plt.get_cmap("Blues").copy()

    # Rappresenta in grigio le celle prive
    # di osservazioni o con numerosità insufficiente.
    scala_colori.set_bad("#E5E7EB")

    # Disegna la matrice dei prezzi mediani.
    immagine = ax.imshow(
        matrice_mediane,
        cmap=scala_colori,
        aspect="auto",
        vmin=0
    )

    # Inserisce le etichette delle colonne e delle righe.
    ax.set_xticks(
        range(numero_colonne),
        labels=ETICHETTE_PERCORRENZA
    )

    ax.set_yticks(
        range(numero_righe),
        labels=etichette_righe
    )

    # Inserisce i valori numerici nelle celle.
    for riga in range(numero_righe):

        for colonna in range(numero_colonne):

            prezzo = matrice_mediane[riga, colonna]
            numero = matrice_conteggi[riga, colonna]

            # Per le celle valide mostra sia
            # il prezzo mediano sia la numerosità.
            if np.isfinite(prezzo):

                testo = (
                    f"{formato_migliaia(prezzo)} USD\n"
                    f"n={formato_migliaia(numero)}"
                )

                # Utilizza testo bianco sulle celle scure
                # e testo nero sulle celle chiare.
                colore_rgba = scala_colori(
                    immagine.norm(prezzo)
                )

                luminosita = (
                    0.2126 * colore_rgba[0]
                    + 0.7152 * colore_rgba[1]
                    + 0.0722 * colore_rgba[2]
                )

                colore_testo = (
                    "white"
                    if luminosita < 0.5
                    else "black"
                )

            else:

                # Distingue le celle senza osservazioni
                # da quelle con numerosità insufficiente.
                testo = (
                    "Nessun dato"
                    if numero == 0
                    else f"n={numero}\nDati insufficienti"
                )

                colore_testo = "#555555"

            # Inserisce il testo al centro della cella.
            ax.text(
                colonna,
                riga,
                testo,
                ha="center",
                va="center",
                fontsize=10,
                color=colore_testo
            )

    # Inserisce il titolo descrittivo.
    ax.set_title(
        titolo,
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    # Specifica le variabili rappresentate.
    ax.set_xlabel("Fascia di percorrenza")
    ax.set_ylabel(etichetta_asse_y)

    # Inserisce la barra cromatica dei prezzi.
    barra_colori = fig.colorbar(
        immagine,
        ax=ax,
        format=FuncFormatter(formato_migliaia)
    )

    barra_colori.set_label(
        "Prezzo mediano di vendita (USD)"
    )

    # Inserisce il criterio di selezione delle celle.
    fig.text(
        0.5,
        0.025,
        f"Ciascuna cella riporta il prezzo mediano "
        f"e il numero di vendite. "
        f"Soglia minima: {MINIMO_VENDITE} osservazioni.",
        ha="center",
        fontsize=10
    )

    # Organizza gli elementi della figura.
    fig.tight_layout(rect=[0, 0.07, 1, 1])

    # Salva la heatmap.
    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)

    # Mostra i risultati numerici nel terminale.
    print(f"\n{titolo.upper()}")
    print("-" * 100)

    print(
        f"Osservazioni valide: {int(maschera.sum())}"
    )

    print(
        f"Celle rappresentate: "
        f"{int(np.isfinite(matrice_mediane).sum())} "
        f"su {matrice_mediane.size}"
    )

    # Mostra tutte le combinazioni delle fasce.
    for riga in range(numero_righe):

        print(f"\n{etichette_righe[riga]}")

        for colonna in range(numero_colonne):

            numero = matrice_conteggi[riga, colonna]
            prezzo = matrice_mediane[riga, colonna]

            # Mostra la mediana soltanto
            # se la cella è sufficientemente rappresentata.
            prezzo_testo = (
                f"{prezzo:.2f} USD"
                if np.isfinite(prezzo)
                else "N/D"
            )

            print(
                f"  {ETICHETTE_PERCORRENZA[colonna]:<22}"
                f"n={numero:>7}  "
                f"mediana={prezzo_testo}"
            )


# ---------------------------------------------------------
# 6. FUNZIONE PRINCIPALE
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

    # Definisce la cartella dei risultati.
    cartella_risultati = (
        cartella_progetto / "risultati"
    )

    cartella_risultati.mkdir(exist_ok=True)


    # -----------------------------------------------------
    # 7. LETTURA DEL DATASET
    # -----------------------------------------------------

    # Inizializza le liste delle quattro variabili.
    anni = []
    percorrenze = []
    condizioni = []
    prezzi = []

    with percorso_csv.open(
        encoding="utf-8-sig",
        newline=""
    ) as file:

        # Accede alle colonne tramite il loro nome.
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

            # Applica la normalizzazione
            # dello stato di conservazione.
            condizioni.append(
                converti_condition(vendita["condition"])
            )

            # Recupera il prezzo effettivo.
            prezzi.append(
                numero_o_nan(vendita["sellingprice"])
            )

    # Converte le liste in array NumPy,
    # facilitando le operazioni numeriche
    # e la selezione delle osservazioni valide.
    anni = np.asarray(anni, dtype=float)

    percorrenze = np.asarray(
        percorrenze,
        dtype=float
    )

    condizioni = np.asarray(
        condizioni,
        dtype=float
    )

    prezzi = np.asarray(prezzi, dtype=float)


    # -----------------------------------------------------
    # 8. CONTROLLI DI COERENZA
    # -----------------------------------------------------

    totale_vendite = len(prezzi)

    # Verifica che tutte le variabili
    # contengano lo stesso numero di osservazioni.
    assert (
        len(anni)
        == len(percorrenze)
        == len(condizioni)
        == totale_vendite
    ), "Errore nella lettura delle variabili."

    # Verifica la disponibilità degli anni e dei prezzi,
    # già controllati nelle analisi precedenti.
    assert np.isfinite(anni).all()

    assert np.isfinite(prezzi).all()

    # Verifica la validità dei punteggi di conservazione.
    condizioni_valide = condizioni[
        np.isfinite(condizioni)
    ]

    assert (
        (condizioni_valide >= 1)
        & (condizioni_valide <= 5)
    ).all(), "Punteggi condition non validi."

    # Verifica che gli anni siano compresi
    # nell'intervallo previsto per questo dataset.
    assert (
        (anni >= 1982)
        & (anni <= 2015)
    ).all(), "Anno del modello non previsto."

    # Verifica che le percorrenze disponibili
    # non siano negative.
    percorrenze_valide = percorrenze[
        np.isfinite(percorrenze)
    ]

    assert (
        percorrenze_valide >= 0
    ).all(), "Percorrenza negativa."


    # -----------------------------------------------------
    # 9. DISPONIBILITA' DELLE VARIABILI
    # -----------------------------------------------------

    print("\nANALISI MULTIVARIATA")
    print("-" * 75)

    print(f"Vendite complessive: {totale_vendite}")

    # Conta i valori disponibili e mancanti
    # per ciascuna variabile.
    variabili = {
        "year": anni,
        "odometer": percorrenze,
        "condition_score": condizioni,
        "sellingprice": prezzi
    }

    print(
        f"{'Variabile':<22}"
        f"{'Disponibili':>15}"
        f"{'Mancanti':>15}"
    )

    for nome, valori in variabili.items():

        disponibili = int(
            np.isfinite(valori).sum()
        )

        mancanti = totale_vendite - disponibili

        print(
            f"{nome:<22}"
            f"{disponibili:>15}"
            f"{mancanti:>15}"
        )

    # Individua le vendite con tutte
    # le quattro variabili disponibili.
    maschera_complete = (
        np.isfinite(anni)
        & np.isfinite(percorrenze)
        & np.isfinite(condizioni)
        & np.isfinite(prezzi)
    )

    numero_complete = int(
        maschera_complete.sum()
    )

    print(
        f"\nVendite con tutte le variabili disponibili: "
        f"{numero_complete}"
    )

    print(
        f"Vendite con almeno un valore mancante: "
        f"{totale_vendite - numero_complete}"
    )


    # -----------------------------------------------------
    # 10. SCATTER PLOT ANNO E PERCORRENZA
    # -----------------------------------------------------

    file_anno_percorrenza = (
        cartella_risultati
        / "scatter_anno_percorrenza.png"
    )

    # Rappresenta la relazione tra anno e percorrenza,
    # limitando graficamente l'asse verticale a 300.000.
    validi, campione = crea_scatter(
        x=anni,
        y=percorrenze,
        titolo=(
            "Relazione tra anno del modello "
            "e percorrenza del veicolo"
        ),
        etichetta_x="Anno del modello",
        etichetta_y="Lettura del contachilometri",
        percorso=file_anno_percorrenza,
        formatta_y=True,
        limite_y=(0, LIMITE_PERCORRENZA_GRAFICO)
    )

    print("\nSCATTER PLOT ANNO E PERCORRENZA")
    print(f"Osservazioni valide: {validi}")
    print(f"Osservazioni rappresentate: {campione}")


    # -----------------------------------------------------
    # 11. BOXPLOT ANNO E CONDIZIONE
    # -----------------------------------------------------

    file_anno_condizione = (
        cartella_risultati
        / "boxplot_condizione_per_anno.png"
    )

    crea_boxplot_condizione(
        anni=anni,
        condizioni=condizioni,
        percorso=file_anno_condizione
    )


    # -----------------------------------------------------
    # 12. SCATTER PLOT PERCORRENZA E CONDIZIONE
    # -----------------------------------------------------

    file_percorrenza_condizione = (
        cartella_risultati
        / "scatter_percorrenza_condizione.png"
    )

    # Rappresenta la relazione tra percorrenza e condizione,
    # limitando graficamente l'asse orizzontale a 300.000
    # e mantenendo visibile l'intera scala della condizione.
    validi, campione = crea_scatter(
        x=percorrenze,
        y=condizioni,
        titolo=(
            "Relazione tra percorrenza "
            "e stato di conservazione del veicolo"
        ),
        etichetta_x="Lettura del contachilometri",
        etichetta_y="Punteggio di conservazione",
        percorso=file_percorrenza_condizione,
        formatta_x=True,
        limite_y=(0.8, 5.2),
        limite_x=(0, LIMITE_PERCORRENZA_GRAFICO)
    )

    print("\nSCATTER PLOT PERCORRENZA E CONDIZIONE")
    print(f"Osservazioni valide: {validi}")
    print(f"Osservazioni rappresentate: {campione}")


    # -----------------------------------------------------
    # 13. HEATMAP PREZZO, ANNO E PERCORRENZA
    # -----------------------------------------------------

    file_heatmap_anno = (
        cartella_risultati
        / "heatmap_prezzo_anno_percorrenza.png"
    )

    crea_heatmap(
        variabile_righe=anni,
        percorrenze=percorrenze,
        prezzi=prezzi,
        limiti_righe=LIMITI_ANNO,
        etichette_righe=ETICHETTE_ANNO,
        etichetta_asse_y="Fascia dell'anno del modello",
        titolo=(
            "Prezzo mediano di vendita per anno "
            "del modello e percorrenza"
        ),
        percorso=file_heatmap_anno
    )


    # -----------------------------------------------------
    # 14. HEATMAP PREZZO, CONDIZIONE E PERCORRENZA
    # -----------------------------------------------------

    file_heatmap_condizione = (
        cartella_risultati
        / "heatmap_prezzo_condizione_percorrenza.png"
    )

    crea_heatmap(
        variabile_righe=condizioni,
        percorrenze=percorrenze,
        prezzi=prezzi,
        limiti_righe=LIMITI_CONDIZIONE,
        etichette_righe=ETICHETTE_CONDIZIONE,
        etichetta_asse_y="Fascia di conservazione",
        titolo=(
            "Prezzo mediano di vendita per "
            "stato di conservazione e percorrenza"
        ),
        percorso=file_heatmap_condizione
    )


    # -----------------------------------------------------
    # 15. CONFERMA DEL SALVATAGGIO
    # -----------------------------------------------------

    print("\nGrafici salvati in:")

    print(file_anno_percorrenza)
    print(file_anno_condizione)
    print(file_percorrenza_condizione)
    print(file_heatmap_anno)
    print(file_heatmap_condizione)


# Esegue la funzione principale soltanto quando
# lo script viene avviato direttamente.
if __name__ == "__main__":
    main()
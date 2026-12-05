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
from utilita_analisi import normalizza_condition

def numero_o_nan(valore):
    return float(valore.strip()) if valore.strip() else np.nan

def converti_condition(codice):
    return normalizza_condition(codice, np.nan, 'Codice condition non riconosciuto: {codice}')

if __package__:
    from .utilita_analisi import salva_figura
else:
    from utilita_analisi import salva_figura

if __package__:
    from .utilita_analisi import formato_migliaia
else:
    from utilita_analisi import formato_migliaia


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
    salva_figura(fig, percorso, dpi=200, bbox_inches='tight')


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
    salva_figura(fig, percorso, dpi=200, bbox_inches='tight')


# ---------------------------------------------------------
# 10. ANALISI DELLE PERCORRENZE ESTREME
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


    print('Analisi delle correlazioni completata.')


if __name__ == '__main__':
    main()

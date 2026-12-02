import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np

from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline


# ---------------------------------------------------------
# 1. PERCORSI E RIUTILIZZO DEL CODICE
# ---------------------------------------------------------

# Individua la cartella principale del progetto.
CARTELLA_PROGETTO = Path(__file__).resolve().parents[1]

# Aggiunge le cartelle contenenti le funzioni
# già sviluppate durante le precedenti analisi.
sys.path.insert(
    0,
    str(CARTELLA_PROGETTO / "modelli")
)

sys.path.insert(
    0,
    str(CARTELLA_PROGETTO / "analisi")
)

# Riutilizza la suddivisione originale per VIN.
# In questo modo manteniamo la separazione tra
# training e test già utilizzata nel progetto.
from divisione_vin import dividi_vin

# Riutilizza le funzioni di conversione numerica
# e normalizzazione dello stato di conservazione.
from analisi_multivariata import (
    numero_o_nan,
    converti_condition
)


# ---------------------------------------------------------
# 2. PARAMETRI DELL'ESPERIMENTO
# ---------------------------------------------------------

# Numero di fold utilizzati nella cross-validation.
NUMERO_FOLD = 5

# Letture sospette individuate durante l'EDA.
PERCORRENZA_MINIMA_SOSPETTA = 1
PERCORRENZA_MASSIMA_SOSPETTA = 999999

# Definisce i nomi delle strategie da confrontare.
NOMI_STRATEGIE = [
    "A - Valori originali",
    "B - Imputazione",
    "C - Imputazione e indicatore"
]


# ---------------------------------------------------------
# 3. FUNZIONI DI SUPPORTO
# ---------------------------------------------------------

def formato_migliaia(valore, posizione=None):
    """Formatta i numeri con il punto delle migliaia."""

    return f"{valore:,.0f}".replace(",", ".")


def individua_percorrenze_sospette(percorrenze):
    """Individua le letture pari a 1 e 999.999."""

    # Restituisce una maschera booleana.
    # True indica una lettura sospetta.
    return (
        (percorrenze == PERCORRENZA_MINIMA_SOSPETTA)
        | (percorrenze == PERCORRENZA_MASSIMA_SOSPETTA)
    )


# ---------------------------------------------------------
# 4. LETTURA DEL DATASET
# ---------------------------------------------------------

def leggi_dataset(percorso_csv):
    """Legge le variabili necessarie alla regressione."""

    # Inizializza le liste delle caratteristiche,
    # dei prezzi e dei VIN.
    caratteristiche = []
    prezzi = []
    vin = []

    with percorso_csv.open(
        encoding="utf-8-sig",
        newline=""
    ) as file:

        # Accede alle colonne attraverso il loro nome.
        lettore = csv.DictReader(file)

        for vendita in lettore:

            # Recupera l'anno del modello.
            anno = numero_o_nan(
                vendita["year"]
            )

            # Recupera la percorrenza originale.
            percorrenza = numero_o_nan(
                vendita["odometer"]
            )

            # Normalizza lo stato di conservazione
            # secondo la convenzione già adottata.
            condizione = converti_condition(
                vendita["condition"]
            )

            # Recupera il prezzo effettivo di vendita,
            # che rappresenta la variabile target.
            prezzo = numero_o_nan(
                vendita["sellingprice"]
            )

            # Uniforma il VIN secondo la stessa procedura
            # utilizzata nelle precedenti regressioni.
            identificativo = vendita["vin"].strip().upper()

            # Conserva le tre caratteristiche numeriche.
            caratteristiche.append([
                anno,
                percorrenza,
                condizione
            ])

            # Conserva separatamente target e VIN.
            prezzi.append(prezzo)
            vin.append(identificativo)

    # Converte le liste in array NumPy.
    X = np.asarray(
        caratteristiche,
        dtype=float
    )

    y = np.asarray(
        prezzi,
        dtype=float
    )

    gruppi = np.asarray(
        vin,
        dtype=str
    )

    # Restituisce feature, target e identificativi.
    return X, y, gruppi


# ---------------------------------------------------------
# 5. SUDDIVISIONE PER VIN
# ---------------------------------------------------------

def seleziona_training(X, y, gruppi):
    """Riproduce la suddivisione originale per VIN."""

    # Individua tutti i VIN distinti.
    vin_distinti = set(gruppi)

    # Riutilizza la funzione già sviluppata.
    vin_train, vin_test = dividi_vin(
        vin_distinti
    )

    # Verifica che nessun VIN appartenga
    # contemporaneamente ai due insiemi.
    assert not vin_train.intersection(vin_test)

    # Individua le righe appartenenti al training set.
    maschera_train = np.asarray([
        identificativo in vin_train
        for identificativo in gruppi
    ])

    # Individua le righe appartenenti al test set.
    maschera_test = np.asarray([
        identificativo in vin_test
        for identificativo in gruppi
    ])

    # Verifica che tutte le vendite siano assegnate
    # a uno e un solo insieme.
    assert not (
        maschera_train & maschera_test
    ).any()

    assert (
        maschera_train | maschera_test
    ).all()

    # Mostra i risultati della suddivisione.
    print("\nSUDDIVISIONE PER VIN")
    print("-" * 75)

    print(f"VIN complessivi: {len(vin_distinti)}")
    print(f"VIN training: {len(vin_train)}")
    print(f"VIN test: {len(vin_test)}")

    print(
        f"Vendite training: "
        f"{int(maschera_train.sum())}"
    )

    print(
        f"Vendite test: "
        f"{int(maschera_test.sum())}"
    )

    print("VIN condivisi tra training e test: 0")

    # Verifica che la suddivisione coincida
    # con quella già utilizzata nel progetto.
    assert len(vin_train) == 440227
    assert len(vin_test) == 110057

    assert int(maschera_train.sum()) == 447030
    assert int(maschera_test.sum()) == 111769

    # Restituisce esclusivamente il training set.
    #
    # Il test set non viene utilizzato per confrontare
    # o scegliere le strategie di feature engineering.
    return (
        X[maschera_train],
        y[maschera_train],
        gruppi[maschera_train]
    )


# ---------------------------------------------------------
# 6. COSTRUZIONE DELLE TRE STRATEGIE
# ---------------------------------------------------------

def prepara_strategia(X, strategia):
    """Costruisce le feature secondo la strategia scelta."""

    # Crea una copia indipendente delle caratteristiche.
    # Evita di modificare la matrice originale.
    X_modificato = X.copy()

    # La percorrenza rappresenta la seconda colonna.
    percorrenze = X_modificato[:, 1]

    # Individua le letture sospette prima di modificarle.
    maschera_sospette = individua_percorrenze_sospette(
        percorrenze
    )

    # STRATEGIA A:
    # mantiene tutte le letture originali.
    if strategia == "A":

        return X_modificato

    # STRATEGIE B E C:
    # rappresentano le letture sospette come valori mancanti.
    if strategia in ("B", "C"):

        X_modificato[maschera_sospette, 1] = np.nan

    # STRATEGIA B:
    # restituisce le tre caratteristiche modificate.
    if strategia == "B":

        return X_modificato

    # STRATEGIA C:
    # aggiunge una quarta caratteristica binaria.
    if strategia == "C":

        # Converte la maschera booleana in valori 0 e 1.
        indicatore_sospetto = maschera_sospette.astype(
            float
        )

        # Aggiunge la nuova feature alla matrice.
        X_modificato = np.column_stack([
            X_modificato,
            indicatore_sospetto
        ])

        return X_modificato

    # Segnala eventuali strategie non riconosciute.
    raise ValueError(
        f"Strategia non riconosciuta: {strategia}"
    )


# ---------------------------------------------------------
# 7. COSTRUZIONE DELLA PIPELINE
# ---------------------------------------------------------

def crea_modello():
    """Crea una pipeline di imputazione e regressione."""

    # SimpleImputer sostituisce i valori mancanti
    # con la mediana della rispettiva caratteristica.
    #
    # LinearRegression costruisce il modello lineare.
    #
    # L'utilizzo della pipeline garantisce che
    # l'imputazione venga appresa esclusivamente
    # durante l'addestramento di ciascun fold.
    modello = make_pipeline(
        SimpleImputer(strategy="median"),
        LinearRegression()
    )

    return modello


# ---------------------------------------------------------
# 8. CALCOLO DELLE METRICHE
# ---------------------------------------------------------

def calcola_metriche(y_reale, y_previsto):
    """Calcola MAE, RMSE e coefficiente R²."""

    # Errore assoluto medio, espresso in USD.
    mae = mean_absolute_error(
        y_reale,
        y_previsto
    )

    # Radice dell'errore quadratico medio.
    # Penalizza maggiormente gli errori elevati.
    rmse = np.sqrt(
        mean_squared_error(
            y_reale,
            y_previsto
        )
    )

    # Coefficiente di determinazione.
    # Misura la capacità del modello di spiegare
    # la variabilità del prezzo di vendita.
    r2 = r2_score(
        y_reale,
        y_previsto
    )

    return {
        "mae": mae,
        "rmse": rmse,
        "r2": r2
    }


# ---------------------------------------------------------
# 9. CROSS-VALIDATION PER VIN
# ---------------------------------------------------------

def valuta_strategia(
    X,
    y,
    gruppi,
    fold,
    strategia
):
    """Valuta una strategia mediante GroupKFold."""

    # Costruisce le caratteristiche della strategia.
    #
    # Questa trasformazione è deterministica:
    # non calcola statistiche sull'intero training set.
    X_strategia = prepara_strategia(
        X,
        strategia
    )

    # Individua le percorrenze sospette originali.
    # La maschera viene utilizzata per valutare
    # separatamente le prestazioni su questi casi.
    maschera_sospette = individua_percorrenze_sospette(
        X[:, 1]
    )

    # Inizializza le liste delle metriche dei fold.
    risultati_fold = []

    # Inizializza le previsioni out-of-fold.
    #
    # Ogni osservazione riceverà una previsione
    # da un modello che non l'ha utilizzata
    # durante l'addestramento.
    previsioni_oof = np.full(
        len(y),
        np.nan
    )

    # Conta quante volte ogni osservazione
    # viene utilizzata per la validazione.
    conteggio_validazioni = np.zeros(
        len(y),
        dtype=int
    )

    print(f"\nSTRATEGIA {strategia}")
    print("-" * 100)

    print(
        f"{'Fold':<8}"
        f"{'Training':>12}"
        f"{'Validazione':>15}"
        f"{'Sospette val.':>16}"
        f"{'MAE':>14}"
        f"{'RMSE':>14}"
        f"{'R2':>12}"
    )

    # Utilizza le stesse suddivisioni
    # per tutte e tre le strategie.
    for numero_fold, (
        indici_train,
        indici_validazione
    ) in enumerate(fold, start=1):

        # Verifica che non esistano VIN condivisi
        # tra addestramento e validazione.
        vin_train_fold = set(
            gruppi[indici_train]
        )

        vin_validazione_fold = set(
            gruppi[indici_validazione]
        )

        assert not vin_train_fold.intersection(
            vin_validazione_fold
        )

        # Seleziona le caratteristiche di addestramento.
        X_train = X_strategia[indici_train]

        y_train = y[indici_train]

        # Seleziona le osservazioni di validazione.
        X_validazione = X_strategia[
            indici_validazione
        ]

        y_validazione = y[
            indici_validazione
        ]

        # Crea una nuova pipeline per ciascun fold.
        modello = crea_modello()

        # Addestra imputazione e regressione
        # utilizzando soltanto i dati del fold di training.
        modello.fit(
            X_train,
            y_train
        )

        # Produce le previsioni sul fold di validazione.
        previsioni = modello.predict(
            X_validazione
        )

        # Calcola le metriche del fold.
        metriche = calcola_metriche(
            y_validazione,
            previsioni
        )

        risultati_fold.append(metriche)

        # Conserva le previsioni out-of-fold
        # nelle posizioni originali.
        previsioni_oof[indici_validazione] = previsioni

        conteggio_validazioni[indici_validazione] += 1

        # Conta le letture sospette presenti
        # nel fold di validazione.
        numero_sospette = int(
            maschera_sospette[
                indici_validazione
            ].sum()
        )

        # Mostra i risultati del fold.
        print(
            f"{numero_fold:<8}"
            f"{len(indici_train):>12}"
            f"{len(indici_validazione):>15}"
            f"{numero_sospette:>16}"
            f"{metriche['mae']:>14.2f}"
            f"{metriche['rmse']:>14.2f}"
            f"{metriche['r2']:>12.4f}"
        )

    # Verifica che ogni osservazione sia stata
    # utilizzata una sola volta per la validazione.
    assert (
        conteggio_validazioni == 1
    ).all()

    # Verifica che tutte le osservazioni
    # abbiano ricevuto una previsione valida.
    assert np.isfinite(previsioni_oof).all()

    # Calcola le metriche complessive utilizzando
    # tutte le previsioni out-of-fold.
    metriche_oof = calcola_metriche(
        y,
        previsioni_oof
    )

    # Calcola media e deviazione standard
    # delle metriche ottenute nei cinque fold.
    media_mae = np.mean([
        risultato["mae"]
        for risultato in risultati_fold
    ])

    deviazione_mae = np.std([
        risultato["mae"]
        for risultato in risultati_fold
    ])

    media_rmse = np.mean([
        risultato["rmse"]
        for risultato in risultati_fold
    ])

    deviazione_rmse = np.std([
        risultato["rmse"]
        for risultato in risultati_fold
    ])

    media_r2 = np.mean([
        risultato["r2"]
        for risultato in risultati_fold
    ])

    deviazione_r2 = np.std([
        risultato["r2"]
        for risultato in risultati_fold
    ])


    # -----------------------------------------------------
    # 9.1 VALUTAZIONE DELLE PERCORRENZE SOSPETTE
    # -----------------------------------------------------

    # Seleziona le osservazioni con letture sospette.
    y_sospette = y[maschera_sospette]

    previsioni_sospette = previsioni_oof[
        maschera_sospette
    ]

    # Calcola l'errore specifico su queste osservazioni.
    mae_sospette = mean_absolute_error(
        y_sospette,
        previsioni_sospette
    )

    # Seleziona tutte le altre osservazioni,
    # incluse quelle con percorrenza mancante.
    maschera_altre = ~maschera_sospette

    mae_altre = mean_absolute_error(
        y[maschera_altre],
        previsioni_oof[maschera_altre]
    )

    # Valuta separatamente le due letture sospette.
    maschera_uno = (
        X[:, 1] == PERCORRENZA_MINIMA_SOSPETTA
    )

    maschera_massimo = (
        X[:, 1] == PERCORRENZA_MASSIMA_SOSPETTA
    )

    mae_uno = mean_absolute_error(
        y[maschera_uno],
        previsioni_oof[maschera_uno]
    )

    mae_massimo = mean_absolute_error(
        y[maschera_massimo],
        previsioni_oof[maschera_massimo]
    )

    # Mostra le prestazioni complessive.
    print("\nRISULTATI COMPLESSIVI")

    print(
        f"MAE medio dei fold: "
        f"{media_mae:.2f} USD"
    )

    print(
        f"Deviazione standard MAE: "
        f"{deviazione_mae:.2f} USD"
    )

    print(
        f"RMSE medio dei fold: "
        f"{media_rmse:.2f} USD"
    )

    print(
        f"Deviazione standard RMSE: "
        f"{deviazione_rmse:.2f} USD"
    )

    print(f"R2 medio dei fold: {media_r2:.4f}")

    print(
        f"Deviazione standard R2: "
        f"{deviazione_r2:.4f}"
    )

    print(
        f"MAE complessivo OOF: "
        f"{metriche_oof['mae']:.2f} USD"
    )

    print(
        f"RMSE complessivo OOF: "
        f"{metriche_oof['rmse']:.2f} USD"
    )

    print(
        f"R2 complessivo OOF: "
        f"{metriche_oof['r2']:.4f}"
    )

    print("\nRISULTATI PER TIPO DI PERCORRENZA")

    print(
        f"MAE percorrenze sospette: "
        f"{mae_sospette:.2f} USD"
    )

    print(
        f"MAE percorrenze pari a 1: "
        f"{mae_uno:.2f} USD"
    )

    print(
        f"MAE percorrenze pari a 999999: "
        f"{mae_massimo:.2f} USD"
    )

    print(
        f"MAE altre osservazioni: "
        f"{mae_altre:.2f} USD"
    )

    # Restituisce tutti i risultati necessari
    # al confronto finale e alla creazione dei grafici.
    return {
        "strategia": strategia,
        "numero_feature": X_strategia.shape[1],
        "mae_medio": media_mae,
        "deviazione_mae": deviazione_mae,
        "rmse_medio": media_rmse,
        "deviazione_rmse": deviazione_rmse,
        "r2_medio": media_r2,
        "deviazione_r2": deviazione_r2,
        "mae_oof": metriche_oof["mae"],
        "rmse_oof": metriche_oof["rmse"],
        "r2_oof": metriche_oof["r2"],
        "mae_sospette": mae_sospette,
        "mae_uno": mae_uno,
        "mae_massimo": mae_massimo,
        "mae_altre": mae_altre
    }


# ---------------------------------------------------------
# 10. CONFRONTO FINALE DELLE STRATEGIE
# ---------------------------------------------------------

def confronta_strategie(risultati):
    """Confronta le strategie utilizzando il MAE OOF."""

    print("\nCONFRONTO FINALE DELLE STRATEGIE")
    print("-" * 115)

    print(
        f"{'Strategia':<15}"
        f"{'Feature':>10}"
        f"{'MAE OOF':>15}"
        f"{'RMSE OOF':>15}"
        f"{'R2 OOF':>12}"
        f"{'MAE sospette':>17}"
        f"{'MAE altre':>15}"
    )

    # Utilizza la strategia A come riferimento.
    mae_riferimento = risultati[0]["mae_oof"]

    for risultato in risultati:

        print(
            f"{risultato['strategia']:<15}"
            f"{risultato['numero_feature']:>10}"
            f"{risultato['mae_oof']:>15.2f}"
            f"{risultato['rmse_oof']:>15.2f}"
            f"{risultato['r2_oof']:>12.4f}"
            f"{risultato['mae_sospette']:>17.2f}"
            f"{risultato['mae_altre']:>15.2f}"
        )

        # Calcola il miglioramento rispetto alla
        # strategia che mantiene i valori originali.
        miglioramento = (
            mae_riferimento
            - risultato["mae_oof"]
        )

        miglioramento_percentuale = (
            miglioramento
            / mae_riferimento
            * 100
        )

        print(
            f"  Riduzione MAE rispetto ad A: "
            f"{miglioramento:.2f} USD "
            f"({miglioramento_percentuale:.4f}%)"
        )

    # Individua la strategia con MAE OOF minore.
    migliore = min(
        risultati,
        key=lambda risultato: risultato["mae_oof"]
    )

    print(
        f"\nStrategia con MAE OOF minimo: "
        f"{migliore['strategia']}"
    )

    print(
        f"MAE OOF minimo: "
        f"{migliore['mae_oof']:.2f} USD"
    )

    # Il risultato rappresenta una selezione preliminare.
    # Non costituisce una valutazione definitiva
    # delle prestazioni sul test set.
    return migliore


# ---------------------------------------------------------
# 11. GRAFICO DELLE PRESTAZIONI COMPLESSIVE
# ---------------------------------------------------------

def crea_grafico_complessivo(
    risultati,
    percorso
):
    """Confronta MAE e RMSE delle tre strategie."""

    # Definisce le posizioni delle categorie.
    posizioni = np.arange(len(risultati))

    larghezza = 0.35

    # Recupera le metriche complessive OOF.
    mae = [
        risultato["mae_oof"]
        for risultato in risultati
    ]

    rmse = [
        risultato["rmse_oof"]
        for risultato in risultati
    ]

    # Crea la figura.
    fig, ax = plt.subplots(figsize=(13, 7))

    # Rappresenta l'errore assoluto medio.
    barre_mae = ax.bar(
        posizioni - larghezza / 2,
        mae,
        larghezza,
        label="MAE",
        color="#174A7E"
    )

    # Rappresenta l'errore quadratico medio
    # espresso nella stessa unità del prezzo.
    barre_rmse = ax.bar(
        posizioni + larghezza / 2,
        rmse,
        larghezza,
        label="RMSE",
        color="#83B5DB"
    )

    # Riporta le metriche sopra le barre.
    for barre in [barre_mae, barre_rmse]:

        ax.bar_label(
            barre,
            labels=[
                f"{barra.get_height():.2f}"
                for barra in barre
            ],
            padding=4,
            fontsize=10
        )

    # Inserisce nomi e descrizioni delle strategie.
    ax.set_xticks(
        posizioni,
        labels=[
            "A\nValori originali",
            "B\nImputazione",
            "C\nImputazione e indicatore"
        ]
    )

    # Inserisce un titolo descrittivo.
    ax.set_title(
        "Confronto delle strategie di gestione "
        "delle percorrenze sospette",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_ylabel("Errore di previsione (USD)")

    # Mantiene l'origine dell'asse a zero.
    ax.set_ylim(
        0,
        max(mae + rmse) * 1.20
    )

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

    # Specifica la procedura di validazione.
    fig.text(
        0.5,
        0.025,
        "Regressione lineare - GroupKFold a 5 fold. "
        "Metriche out-of-fold sul training set.",
        ha="center",
        fontsize=10
    )

    fig.tight_layout(
        rect=[0, 0.07, 1, 1]
    )

    # Salva il grafico.
    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ---------------------------------------------------------
# 12. GRAFICO DEGLI ERRORI PER TIPO DI PERCORRENZA
# ---------------------------------------------------------

def crea_grafico_sospette(
    risultati,
    percorso
):
    """Confronta gli errori nei diversi gruppi."""

    # Definisce le categorie da confrontare.
    etichette = [
        "Odometer = 1",
        "Odometer = 999.999",
        "Altre osservazioni"
    ]

    posizioni = np.arange(
        len(etichette)
    )

    larghezza = 0.25

    # Mantiene colori coerenti con il resto del progetto.
    colori = [
        "#174A7E",
        "#83B5DB",
        "#E0A052"
    ]

    # Crea la figura.
    fig, ax = plt.subplots(figsize=(13, 7))

    # Rappresenta i risultati di ogni strategia.
    for indice, risultato in enumerate(risultati):

        valori = [
            risultato["mae_uno"],
            risultato["mae_massimo"],
            risultato["mae_altre"]
        ]

        barre = ax.bar(
            posizioni + (indice - 1) * larghezza,
            valori,
            larghezza,
            color=colori[indice],
            label=NOMI_STRATEGIE[indice]
        )

        # Mostra i valori numerici sopra le barre.
        ax.bar_label(
            barre,
            fmt="%.0f",
            padding=4,
            fontsize=9
        )

    # Inserisce le categorie sull'asse orizzontale.
    ax.set_xticks(
        posizioni,
        labels=etichette
    )

    # Inserisce il titolo descrittivo.
    ax.set_title(
        "Errore di previsione per tipo "
        "di lettura del contachilometri",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_ylabel("MAE (USD)")

    ax.yaxis.set_major_formatter(
        FuncFormatter(formato_migliaia)
    )

    # Lascia spazio alle etichette e alla legenda.
    ax.set_ylim(
        0,
        ax.get_ylim()[1] * 1.20
    )

    ax.legend()

    ax.grid(
        axis="y",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    # Specifica che si utilizzano esclusivamente
    # le previsioni di validazione del training set.
    fig.text(
        0.5,
        0.045,
        "Confronto delle previsioni out-of-fold "
        "ottenute mediante GroupKFold.",
        ha="center",
        fontsize=10
    )

    fig.text(
        0.5,
        0.02,
        "Le altre osservazioni comprendono anche "
        "le percorrenze originariamente mancanti.",
        ha="center",
        fontsize=10
    )

    fig.tight_layout(
        rect=[0, 0.09, 1, 1]
    )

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

    # Definisce il percorso del dataset filtrato.
    percorso_csv = (
        CARTELLA_PROGETTO
        / "dati"
        / "vendite_filtrate.csv"
    )

    # Definisce e crea la cartella dei risultati.
    cartella_risultati = (
        CARTELLA_PROGETTO / "risultati"
    )

    cartella_risultati.mkdir(exist_ok=True)

    # Legge caratteristiche, prezzi e VIN.
    X, y, gruppi = leggi_dataset(
        percorso_csv
    )


    # -----------------------------------------------------
    # 14. CONTROLLI DI COERENZA
    # -----------------------------------------------------

    # Verifica la corrispondenza delle dimensioni.
    assert len(X) == len(y) == len(gruppi)

    # Verifica il numero di osservazioni previsto.
    assert len(y) == 558799

    # Verifica che tutti i prezzi siano disponibili.
    assert np.isfinite(y).all()

    # Verifica che nessun VIN sia mancante.
    assert (gruppi != "").all()

    # Verifica che gli anni siano disponibili.
    assert np.isfinite(X[:, 0]).all()

    # Conta le letture sospette nell'intero dataset.
    numero_sospette = int(
        individua_percorrenze_sospette(
            X[:, 1]
        ).sum()
    )

    # Verifica la coerenza con l'EDA.
    assert numero_sospette == 1387

    print("\nFEATURE ENGINEERING")
    print("GESTIONE DELLE PERCORRENZE SOSPETTE")
    print("-" * 75)

    print(f"Vendite complessive: {len(y)}")

    print(
        f"Percorrenze mancanti originali: "
        f"{int(np.isnan(X[:, 1]).sum())}"
    )

    print(
        f"Percorrenze sospette complessive: "
        f"{numero_sospette}"
    )


    # -----------------------------------------------------
    # 15. SELEZIONE DEL TRAINING SET
    # -----------------------------------------------------

    # Mantiene il test set separato dall'esperimento.
    X_train, y_train, gruppi_train = seleziona_training(
        X,
        y,
        gruppi
    )

    # Recupera le percorrenze originali del training.
    percorrenze_train = X_train[:, 1]

    # Conta i diversi tipi di osservazioni.
    numero_uno = int(
        (percorrenze_train == 1).sum()
    )

    numero_massimo = int(
        (percorrenze_train == 999999).sum()
    )

    numero_mancanti = int(
        np.isnan(percorrenze_train).sum()
    )

    print("\nCARATTERISTICHE DEL TRAINING SET")
    print("-" * 75)

    print(f"Percorrenze pari a 1: {numero_uno}")

    print(
        f"Percorrenze pari a 999999: "
        f"{numero_massimo}"
    )

    print(
        f"Percorrenze sospette complessive: "
        f"{numero_uno + numero_massimo}"
    )

    print(
        f"Percorrenze mancanti originali: "
        f"{numero_mancanti}"
    )

    print(
        f"Percorrenze da imputare nelle strategie B e C: "
        f"{numero_mancanti + numero_uno + numero_massimo}"
    )

    # Verifica che entrambi i gruppi sospetti
    # siano rappresentati nel training set.
    assert numero_uno > 0
    assert numero_massimo > 0


    # -----------------------------------------------------
    # 16. PREPARAZIONE DEI FOLD
    # -----------------------------------------------------

    # Crea una cross-validation a cinque fold,
    # raggruppando le osservazioni per VIN.
    validazione = GroupKFold(
        n_splits=NUMERO_FOLD
    )

    # Materializza le suddivisioni una sola volta.
    #
    # Tutte le strategie utilizzeranno esattamente
    # gli stessi fold, garantendo un confronto equo.
    fold = list(
        validazione.split(
            X_train,
            y_train,
            groups=gruppi_train
        )
    )

    assert len(fold) == NUMERO_FOLD


    # -----------------------------------------------------
    # 17. VALUTAZIONE DELLE STRATEGIE
    # -----------------------------------------------------

    risultati = []

    # Confronta tutte le strategie utilizzando
    # lo stesso algoritmo di regressione.
    for strategia in ["A", "B", "C"]:

        risultato = valuta_strategia(
            X_train,
            y_train,
            gruppi_train,
            fold,
            strategia
        )

        risultati.append(risultato)


    # -----------------------------------------------------
    # 18. CONFRONTO FINALE
    # -----------------------------------------------------

    confronta_strategie(risultati)


    # -----------------------------------------------------
    # 19. CREAZIONE DEI GRAFICI
    # -----------------------------------------------------

    # Definisce il percorso del confronto complessivo.
    file_complessivo = (
        cartella_risultati
        / "confronto_strategie_percorrenza.png"
    )

    crea_grafico_complessivo(
        risultati,
        file_complessivo
    )

    # Definisce il percorso del confronto
    # relativo alle letture sospette.
    file_sospette = (
        cartella_risultati
        / "errore_percorrenze_sospette.png"
    )

    crea_grafico_sospette(
        risultati,
        file_sospette
    )


    # -----------------------------------------------------
    # 20. CONFERMA DEL SALVATAGGIO
    # -----------------------------------------------------

    print("\nGrafici salvati in:")

    print(file_complessivo)
    print(file_sospette)

    print("\nIl dataset filtrato non è stato modificato.")

    print(
        "Il test set non è stato utilizzato "
        "per confrontare le strategie."
    )


# Esegue la funzione principale soltanto quando
# lo script viene avviato direttamente.
if __name__ == "__main__":
    main()
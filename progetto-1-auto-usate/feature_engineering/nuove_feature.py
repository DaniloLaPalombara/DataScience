import numpy as np
import matplotlib.pyplot as plt

from matplotlib.ticker import FuncFormatter
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer

# Riutilizza la lettura del dataset, la suddivisione
# per VIN e le metriche degli esperimenti precedenti.
from gestione_percorrenze import (
    CARTELLA_PROGETTO,
    NUMERO_FOLD,
    leggi_dataset,
    seleziona_training,
    calcola_metriche,
    formato_migliaia
)

# Riutilizza la strategia E, selezionata durante
# l'esperimento sulla gestione dei valori mancanti.
from gestione_mancanti import prepara_feature

# Riutilizza la funzione di estrazione
# dell'anno effettivo di vendita.
from verifica_nuove_feature import leggi_anni_vendita


# ---------------------------------------------------------
# 1. PARAMETRI DELL'ESPERIMENTO
# ---------------------------------------------------------

# Definisce le strategie da confrontare.
STRATEGIE = ["H", "I", "J", "K", "L", "M", "N"]

# Associa a ciascuna strategia una descrizione.
DESCRIZIONI = {
    "H": "Riferimento",
    "I": "Eta' del veicolo",
    "J": "Percorrenza annua",
    "K": "Logaritmo percorrenza",
    "L": "Eta' ed eta' quadratica",
    "M": "Interazione eta'-condizione",
    "N": "Trasformazioni combinate"
}

# MAE della strategia E ottenuto
# durante il precedente esperimento.
MAE_RIFERIMENTO_PRECEDENTE = 4979.06

# Soglia minima utilizzata per rappresentare
# i prezzi mediani dei veicoli per eta'.
MINIMO_VENDITE_GRAFICO = 100

# Definisce i nomi delle caratteristiche
# effettivamente utilizzate da ciascuna strategia.
NOMI_FEATURE = {
    "H": [
        "year",
        "odometer",
        "condition_score",
        "odometer_sospetto",
        "condition_mancante"
    ],
    "I": [
        "eta_veicolo",
        "odometer",
        "condition_score",
        "odometer_sospetto",
        "condition_mancante"
    ],
    "J": [
        "year",
        "odometer",
        "condition_score",
        "odometer_sospetto",
        "condition_mancante",
        "percorrenza_annua"
    ],
    "K": [
        "year",
        "log_odometer",
        "condition_score",
        "odometer_sospetto",
        "condition_mancante"
    ],
    "L": [
        "eta_veicolo",
        "odometer",
        "condition_score",
        "odometer_sospetto",
        "condition_mancante",
        "eta_quadrato"
    ],
    "M": [
        "eta_veicolo",
        "odometer",
        "condition_score",
        "odometer_sospetto",
        "condition_mancante",
        "eta_condizione"
    ],
    "N": [
        "eta_veicolo",
        "log_odometer",
        "condition_score",
        "odometer_sospetto",
        "condition_mancante",
        "percorrenza_annua",
        "eta_quadrato",
        "eta_condizione"
    ]
}


# ---------------------------------------------------------
# 2. PREPARAZIONE DELLE CARATTERISTICHE DI BASE
# ---------------------------------------------------------

def prepara_dati_base(X):
    """Applica la strategia E e conserva l'anno di vendita."""

    # Le prime tre colonne contengono le caratteristiche
    # originali: anno, percorrenza e condizione.
    X_originale = X[:, :3]

    # Applica il trattamento delle percorrenze sospette
    # e aggiunge l'indicatore della condizione mancante.
    X_base = prepara_feature(
        X_originale,
        "E"
    )

    # Recupera l'anno effettivo di vendita.
    anni_vendita = X[:, 3]

    # Aggiunge l'anno di vendita come informazione
    # necessaria per costruire le nuove caratteristiche.
    #
    # Questa colonna non sara' utilizzata direttamente
    # come feature dalla regressione.
    X_base = np.column_stack([
        X_base,
        anni_vendita
    ])

    # Verifica la struttura della matrice.
    assert X_base.shape[1] == 6

    return X_base


# ---------------------------------------------------------
# 3. COSTRUZIONE DELLE NUOVE FEATURE
# ---------------------------------------------------------

def trasforma_feature(X, strategia):
    """Costruisce le caratteristiche della strategia scelta."""

    # Questa funzione viene eseguita dopo l'imputazione
    # all'interno della pipeline.
    #
    # Tutti i valori devono quindi essere disponibili.
    assert np.isfinite(X).all()

    # Recupera le sei colonne della matrice di ingresso.
    anno_modello = X[:, 0]
    percorrenza = X[:, 1]
    condizione = X[:, 2]
    odometer_sospetto = X[:, 3]
    condition_mancante = X[:, 4]
    anno_vendita = X[:, 5]

    # Verifica che le percorrenze non siano negative.
    assert (percorrenza >= 0).all()

    # Calcola l'eta' approssimativa del veicolo.
    #
    # Le eta' pari a -1 vengono mantenute,
    # poiche' possono riguardare modelli commercializzati
    # durante l'anno precedente al relativo model year.
    eta = anno_vendita - anno_modello

    # Calcola la percorrenza annua approssimativa.
    #
    # Il denominatore minimo pari a 1 evita
    # divisioni per zero o per valori negativi.
    percorrenza_annua = (
        percorrenza / np.maximum(eta, 1)
    )

    # Calcola il logaritmo naturale della percorrenza.
    #
    # L'aggiunta di 1 rende la trasformazione definita
    # anche per eventuali percorrenze pari a zero.
    log_odometer = np.log1p(percorrenza)

    # Calcola il quadrato dell'eta' per rappresentare
    # eventuali relazioni non lineari con il prezzo.
    eta_quadrato = eta ** 2

    # Costruisce l'interazione tra eta' e condizione.
    #
    # Questa feature permette al modello di rappresentare
    # un effetto della condizione che dipende dall'eta'.
    eta_condizione = eta * condizione

    # -----------------------------------------------------
    # STRATEGIA H: MODELLO DI RIFERIMENTO
    # -----------------------------------------------------

    if strategia == "H":

        risultato = X[:, :5]

    # -----------------------------------------------------
    # STRATEGIA I: ETA' AL POSTO DELL'ANNO
    # -----------------------------------------------------

    elif strategia == "I":

        risultato = np.column_stack([
            eta,
            percorrenza,
            condizione,
            odometer_sospetto,
            condition_mancante
        ])

    # -----------------------------------------------------
    # STRATEGIA J: AGGIUNTA DELLA PERCORRENZA ANNUA
    # -----------------------------------------------------

    elif strategia == "J":

        risultato = np.column_stack([
            X[:, :5],
            percorrenza_annua
        ])

    # -----------------------------------------------------
    # STRATEGIA K: TRASFORMAZIONE LOGARITMICA
    # -----------------------------------------------------

    elif strategia == "K":

        risultato = np.column_stack([
            anno_modello,
            log_odometer,
            condizione,
            odometer_sospetto,
            condition_mancante
        ])

    # -----------------------------------------------------
    # STRATEGIA L: ETA' ED ETA' QUADRATICA
    # -----------------------------------------------------

    elif strategia == "L":

        risultato = np.column_stack([
            eta,
            percorrenza,
            condizione,
            odometer_sospetto,
            condition_mancante,
            eta_quadrato
        ])

    # -----------------------------------------------------
    # STRATEGIA M: INTERAZIONE ETA' E CONDIZIONE
    # -----------------------------------------------------

    elif strategia == "M":

        risultato = np.column_stack([
            eta,
            percorrenza,
            condizione,
            odometer_sospetto,
            condition_mancante,
            eta_condizione
        ])

    # -----------------------------------------------------
    # STRATEGIA N: TRASFORMAZIONI COMBINATE
    # -----------------------------------------------------

    elif strategia == "N":

        risultato = np.column_stack([
            eta,
            log_odometer,
            condizione,
            odometer_sospetto,
            condition_mancante,
            percorrenza_annua,
            eta_quadrato,
            eta_condizione
        ])

    # Segnala eventuali strategie non riconosciute.
    else:

        raise ValueError(
            f"Strategia non riconosciuta: {strategia}"
        )

    # Verifica il numero di caratteristiche prodotte.
    assert risultato.shape[1] == len(
        NOMI_FEATURE[strategia]
    )

    # Verifica che le trasformazioni non abbiano
    # introdotto valori mancanti o infiniti.
    assert np.isfinite(risultato).all()

    return risultato


# ---------------------------------------------------------
# 4. COSTRUZIONE DELLA PIPELINE
# ---------------------------------------------------------

def crea_pipeline(strategia):
    """Crea la pipeline relativa alla strategia."""

    # La pipeline esegue tre operazioni:
    #
    # 1. apprende le mediane sui dati di addestramento;
    # 2. costruisce le caratteristiche trasformate;
    # 3. addestra la regressione lineare.
    #
    # La validazione utilizza esclusivamente
    # le statistiche apprese durante l'addestramento.
    return make_pipeline(
        SimpleImputer(strategy="median"),

        FunctionTransformer(
            trasforma_feature,
            kw_args={"strategia": strategia},
            validate=True
        ),

        LinearRegression()
    )


# ---------------------------------------------------------
# 5. VALUTAZIONE MEDIANTE CROSS-VALIDATION
# ---------------------------------------------------------

def valuta_strategia(X, y, vin, fold, strategia):
    """Valuta una strategia mediante GroupKFold."""

    # Inizializza le previsioni out-of-fold.
    previsioni_oof = np.full(
        len(y),
        np.nan
    )

    # Conta il numero di validazioni
    # ricevute da ciascuna osservazione.
    conteggio_validazioni = np.zeros(
        len(y),
        dtype=int
    )

    # Conserva le metriche dei singoli fold.
    metriche_fold = []

    print(
        f"\nSTRATEGIA {strategia} - "
        f"{DESCRIZIONI[strategia]}"
    )

    print("-" * 100)

    print(
        f"{'Fold':<8}"
        f"{'Training':>12}"
        f"{'Validazione':>15}"
        f"{'MAE':>15}"
        f"{'RMSE':>15}"
        f"{'R2':>12}"
        f"{'Prev. negative':>18}"
    )

    # Utilizza le stesse suddivisioni
    # per tutte le strategie.
    for numero_fold, (
        indici_train,
        indici_val
    ) in enumerate(fold, start=1):

        # Verifica che nessun VIN sia condiviso
        # tra addestramento e validazione.
        vin_train = set(vin[indici_train])

        vin_val = set(vin[indici_val])

        assert not vin_train.intersection(vin_val)

        # Crea una nuova pipeline per il fold.
        modello = crea_pipeline(strategia)

        # Addestra tutte le componenti della pipeline.
        modello.fit(
            X[indici_train],
            y[indici_train]
        )

        # Produce le previsioni di validazione.
        previsioni = modello.predict(
            X[indici_val]
        )

        # Verifica che tutte le previsioni siano finite.
        assert np.isfinite(previsioni).all()

        # Calcola le metriche del fold.
        metriche = calcola_metriche(
            y[indici_val],
            previsioni
        )

        metriche_fold.append(metriche)

        # Conserva le previsioni nelle posizioni originali.
        previsioni_oof[indici_val] = previsioni

        conteggio_validazioni[indici_val] += 1

        # Conta le previsioni economicamente non plausibili.
        #
        # Non vengono corrette in questa fase,
        # per mantenere confrontabili le regressioni.
        numero_negative = int(
            (previsioni < 0).sum()
        )

        # Mostra i risultati del fold.
        print(
            f"{numero_fold:<8}"
            f"{len(indici_train):>12}"
            f"{len(indici_val):>15}"
            f"{metriche['mae']:>15.2f}"
            f"{metriche['rmse']:>15.2f}"
            f"{metriche['r2']:>12.4f}"
            f"{numero_negative:>18}"
        )

    # Verifica che ciascuna osservazione abbia ricevuto
    # esattamente una previsione di validazione.
    assert (conteggio_validazioni == 1).all()

    assert np.isfinite(previsioni_oof).all()

    # Calcola le metriche complessive OOF.
    metriche_oof = calcola_metriche(
        y,
        previsioni_oof
    )

    # Calcola la variabilita' del MAE tra i fold.
    deviazione_mae = np.std([
        risultato["mae"]
        for risultato in metriche_fold
    ])

    # Conta tutte le previsioni negative.
    numero_negative = int(
        (previsioni_oof < 0).sum()
    )

    # Calcola la relativa percentuale.
    quota_negative = (
        numero_negative / len(y) * 100
    )

    # Mostra le prestazioni aggregate.
    print("\nRISULTATI COMPLESSIVI")

    print(
        f"Numero di feature: "
        f"{len(NOMI_FEATURE[strategia])}"
    )

    print(
        "Feature utilizzate:",
        ", ".join(NOMI_FEATURE[strategia])
    )

    print(
        f"MAE OOF: "
        f"{metriche_oof['mae']:.2f} USD"
    )

    print(
        f"RMSE OOF: "
        f"{metriche_oof['rmse']:.2f} USD"
    )

    print(
        f"R2 OOF: "
        f"{metriche_oof['r2']:.4f}"
    )

    print(
        f"Deviazione standard MAE: "
        f"{deviazione_mae:.2f} USD"
    )

    print(
        f"Previsioni negative: "
        f"{numero_negative}"
    )

    print(
        f"Percentuale previsioni negative: "
        f"{quota_negative:.4f}%"
    )

    print(
        f"Prezzo minimo previsto: "
        f"{previsioni_oof.min():.2f} USD"
    )

    print(
        f"Prezzo massimo previsto: "
        f"{previsioni_oof.max():.2f} USD"
    )

    # Restituisce i risultati necessari
    # al confronto finale e ai grafici.
    return {
        "strategia": strategia,
        "numero_feature": len(NOMI_FEATURE[strategia]),
        "mae": metriche_oof["mae"],
        "rmse": metriche_oof["rmse"],
        "r2": metriche_oof["r2"],
        "deviazione_mae": deviazione_mae,
        "negative": numero_negative,
        "quota_negative": quota_negative
    }


# ---------------------------------------------------------
# 6. CONFRONTO FINALE DELLE STRATEGIE
# ---------------------------------------------------------

def confronta_strategie(risultati):
    """Confronta le strategie con il riferimento H."""

    # Recupera il MAE del modello di riferimento.
    mae_riferimento = risultati[0]["mae"]

    # Verifica la riproducibilita' rispetto
    # alla precedente strategia E.
    differenza = abs(
        mae_riferimento - MAE_RIFERIMENTO_PRECEDENTE
    )

    print("\nCONTROLLO DI RIPRODUCIBILITA'")
    print("-" * 85)

    print(
        f"MAE precedente strategia E: "
        f"{MAE_RIFERIMENTO_PRECEDENTE:.2f} USD"
    )

    print(
        f"MAE attuale strategia H: "
        f"{mae_riferimento:.2f} USD"
    )

    print(
        f"Differenza assoluta: "
        f"{differenza:.4f} USD"
    )

    # Interrompe l'esperimento prima di interpretare
    # i risultati se il riferimento non viene riprodotto.
    assert differenza <= 0.02, (
        "Il modello H non riproduce la strategia E."
    )

    print("Controllo di riproducibilita' superato.")

    print("\nCONFRONTO FINALE DELLE STRATEGIE")
    print("-" * 120)

    print(
        f"{'Strategia':<12}"
        f"{'Feature':>10}"
        f"{'MAE OOF':>15}"
        f"{'RMSE OOF':>15}"
        f"{'R2 OOF':>12}"
        f"{'Riduzione MAE':>18}"
        f"{'Riduzione (%)':>18}"
        f"{'Negative':>12}"
    )

    # Confronta tutte le configurazioni.
    for risultato in risultati:

        # Calcola il miglioramento assoluto.
        riduzione = (
            mae_riferimento - risultato["mae"]
        )

        # Calcola il miglioramento percentuale.
        riduzione_percentuale = (
            riduzione / mae_riferimento * 100
        )

        print(
            f"{risultato['strategia']:<12}"
            f"{risultato['numero_feature']:>10}"
            f"{risultato['mae']:>15.2f}"
            f"{risultato['rmse']:>15.2f}"
            f"{risultato['r2']:>12.4f}"
            f"{riduzione:>18.2f}"
            f"{riduzione_percentuale:>18.4f}"
            f"{risultato['negative']:>12}"
        )

    # Individua la strategia con MAE OOF minimo.
    migliore = min(
        risultati,
        key=lambda risultato: risultato["mae"]
    )

    print(
        f"\nStrategia con MAE OOF minimo: "
        f"{migliore['strategia']}"
    )

    print(
        f"Descrizione: "
        f"{DESCRIZIONI[migliore['strategia']]}"
    )

    print(
        f"MAE minimo: "
        f"{migliore['mae']:.2f} USD"
    )

    # La configurazione migliore dovra' essere
    # valutata anche considerando le altre metriche.
    return migliore


# ---------------------------------------------------------
# 7. GRAFICO DEL PREZZO MEDIANO PER ETA'
# ---------------------------------------------------------

def crea_grafico_eta(eta, prezzi, percorso):
    """Rappresenta i prezzi mediani per eta' del veicolo."""

    # Inizializza le liste dei risultati.
    eta_grafico = []
    mediane = []

    # Calcola il prezzo mediano per ciascuna eta'.
    for valore in np.unique(eta):

        # Seleziona le osservazioni del gruppo.
        maschera = eta == valore

        numero = int(maschera.sum())

        # Rappresenta soltanto i gruppi che raggiungono
        # la soglia minima di osservazioni.
        if numero >= MINIMO_VENDITE_GRAFICO:

            eta_grafico.append(int(valore))

            mediane.append(
                np.median(prezzi[maschera])
            )

    # Crea la figura.
    fig, ax = plt.subplots(figsize=(13, 7))

    # Rappresenta i prezzi mediani osservati.
    ax.plot(
        eta_grafico,
        mediane,
        color="#174A7E",
        marker="o",
        markersize=5,
        linewidth=2
    )

    # Inserisce un titolo descrittivo.
    ax.set_title(
        "Relazione tra eta' del veicolo "
        "e prezzo mediano di vendita",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    # Specifica le variabili rappresentate.
    ax.set_xlabel(
        "Eta' del veicolo al momento della vendita (anni)"
    )

    ax.set_ylabel(
        "Prezzo mediano di vendita (USD)"
    )

    # Inserisce le eta' rappresentate sull'asse.
    ax.set_xticks(eta_grafico)

    # Mantiene l'origine verticale a zero.
    ax.set_ylim(bottom=0)

    # Formatta i prezzi con il punto delle migliaia.
    ax.yaxis.set_major_formatter(
        FuncFormatter(formato_migliaia)
    )

    # Aggiunge una griglia orizzontale.
    ax.grid(axis="y", alpha=0.25)

    ax.set_axisbelow(True)

    # Specifica la popolazione utilizzata
    # e la soglia minima di rappresentazione.
    fig.text(
        0.5,
        0.025,
        "Statistiche calcolate sul training set. "
        f"Almeno {MINIMO_VENDITE_GRAFICO} "
        "vendite per ciascuna eta'.",
        ha="center",
        fontsize=10
    )

    # Organizza e salva il grafico.
    fig.tight_layout(
        rect=[0, 0.07, 1, 1]
    )

    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ---------------------------------------------------------
# 8. GRAFICO DEL CONFRONTO TRA LE STRATEGIE
# ---------------------------------------------------------

def crea_grafico_confronto(risultati, percorso):
    """Confronta MAE e RMSE delle sette strategie."""

    # Recupera le metriche OOF.
    mae = [
        risultato["mae"]
        for risultato in risultati
    ]

    rmse = [
        risultato["rmse"]
        for risultato in risultati
    ]

    # Definisce le posizioni delle categorie.
    posizioni = np.arange(len(risultati))

    larghezza = 0.35

    # Crea la figura.
    fig, ax = plt.subplots(figsize=(16, 8))

    # Rappresenta il MAE.
    barre_mae = ax.bar(
        posizioni - larghezza / 2,
        mae,
        larghezza,
        label="MAE",
        color="#174A7E"
    )

    # Rappresenta il RMSE.
    barre_rmse = ax.bar(
        posizioni + larghezza / 2,
        rmse,
        larghezza,
        label="RMSE",
        color="#83B5DB"
    )

    # Inserisce i valori numerici sopra le barre.
    for barre in [barre_mae, barre_rmse]:

        ax.bar_label(
            barre,
            fmt="%.2f",
            padding=4,
            fontsize=9
        )

    # Definisce etichette sintetiche e leggibili.
    ax.set_xticks(
        posizioni,
        labels=[
            "H\nRiferimento",
            "I\nEta'",
            "J\nPercorrenza\nannua",
            "K\nLogaritmo\npercorrenza",
            "L\nEta'\nquadratica",
            "M\nInterazione\neta'-condizione",
            "N\nTrasformazioni\ncombinate"
        ]
    )

    # Inserisce titolo ed etichetta dell'asse.
    ax.set_title(
        "Confronto delle prestazioni "
        "delle nuove caratteristiche numeriche",
        fontsize=16,
        fontweight="bold",
        pad=15
    )

    ax.set_ylabel("Errore di previsione (USD)")

    # Mantiene la scala verticale con origine a zero.
    ax.set_ylim(
        0,
        max(mae + rmse) * 1.20
    )

    # Formatta le etichette numeriche.
    ax.yaxis.set_major_formatter(
        FuncFormatter(formato_migliaia)
    )

    # Inserisce legenda e griglia.
    ax.legend()

    ax.grid(axis="y", alpha=0.25)

    ax.set_axisbelow(True)

    # Specifica la procedura sperimentale.
    fig.text(
        0.5,
        0.025,
        "Regressione lineare - GroupKFold a 5 fold. "
        "Metriche out-of-fold sul training set.",
        ha="center",
        fontsize=10
    )

    # Organizza e salva il grafico.
    fig.tight_layout(
        rect=[0, 0.07, 1, 1]
    )

    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ---------------------------------------------------------
# 9. GRAFICO DEL MIGLIORAMENTO DEL MAE
# ---------------------------------------------------------

def crea_grafico_miglioramento(risultati, percorso):
    """Mostra il contributo delle trasformazioni al MAE."""

    # Recupera il MAE della strategia H.
    riferimento = risultati[0]["mae"]

    # Considera le sei strategie alternative.
    alternative = risultati[1:]

    # Calcola la riduzione del MAE rispetto a H.
    #
    # Valori positivi indicano un miglioramento.
    # Valori negativi indicano un peggioramento.
    miglioramenti = [
        riferimento - risultato["mae"]
        for risultato in alternative
    ]

    # Costruisce le etichette delle strategie.
    etichette = [
        f"{risultato['strategia']} - "
        f"{DESCRIZIONI[risultato['strategia']]}"
        for risultato in alternative
    ]

    # Distingue i miglioramenti dai peggioramenti
    # mediante colori differenti.
    colori = [
        "#269B72" if valore >= 0 else "#C75B52"
        for valore in miglioramenti
    ]

    # Crea la figura.
    fig, ax = plt.subplots(figsize=(13, 7))

    # Rappresenta le variazioni mediante barre orizzontali.
    barre = ax.barh(
        etichette,
        miglioramenti,
        color=colori
    )

    # Inserisce i valori numerici accanto alle barre.
    ax.bar_label(
        barre,
        fmt="%+.2f",
        padding=5,
        fontsize=10
    )

    # Evidenzia la linea corrispondente
    # alle prestazioni del modello di riferimento.
    ax.axvline(
        0,
        color="#555555",
        linewidth=1
    )

    # Mantiene le strategie nell'ordine dell'esperimento.
    ax.invert_yaxis()

    # Lascia spazio alle etichette numeriche.
    ax.margins(x=0.20)

    # Inserisce un titolo descrittivo.
    ax.set_title(
        "Contributo delle nuove feature "
        "alla riduzione dell'errore di previsione",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_xlabel(
        "Riduzione del MAE rispetto alla strategia H (USD)"
    )

    # Inserisce una griglia verticale.
    ax.grid(axis="x", alpha=0.25)

    ax.set_axisbelow(True)

    # Spiega il significato delle variazioni.
    fig.text(
        0.5,
        0.045,
        f"MAE del modello di riferimento: "
        f"{riferimento:.2f} USD.",
        ha="center",
        fontsize=10
    )

    fig.text(
        0.5,
        0.02,
        "Valori positivi: miglioramento. "
        "Valori negativi: peggioramento.",
        ha="center",
        fontsize=10
    )

    # Organizza e salva il grafico.
    fig.tight_layout(
        rect=[0, 0.09, 1, 1]
    )

    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ---------------------------------------------------------
# 10. FUNZIONE PRINCIPALE
# ---------------------------------------------------------

def main():

    # Definisce il percorso del dataset filtrato.
    percorso_csv = (
        CARTELLA_PROGETTO
        / "dati"
        / "vendite_filtrate.csv"
    )

    # Definisce la cartella dei risultati.
    cartella_risultati = (
        CARTELLA_PROGETTO / "risultati"
    )

    cartella_risultati.mkdir(exist_ok=True)

    # Legge caratteristiche originali, prezzi e VIN.
    X, y, vin = leggi_dataset(percorso_csv)

    # Recupera gli anni effettivi di vendita
    # utilizzando la funzione gia' verificata.
    anni_vendita = leggi_anni_vendita(
        percorso_csv,
        vin
    )

    # Verifica la corrispondenza delle dimensioni.
    assert len(X) == len(y) == len(vin)
    assert len(X) == len(anni_vendita)
    assert len(X) == 558799

    # Aggiunge temporaneamente l'anno di vendita
    # alle caratteristiche originali.
    X_esteso = np.column_stack([
        X,
        anni_vendita
    ])

    print("\nFEATURE ENGINEERING")
    print("VALUTAZIONE DELLE NUOVE FEATURE NUMERICHE")
    print("-" * 85)


    # -----------------------------------------------------
    # 11. SELEZIONE DEL TRAINING SET
    # -----------------------------------------------------

    # Mantiene la suddivisione originale per VIN.
    #
    # Il test set non viene utilizzato
    # per confrontare le nuove caratteristiche.
    X_train, y_train, vin_train = seleziona_training(
        X_esteso,
        y,
        vin
    )

    # Conserva una copia delle caratteristiche originali
    # per verificare che non vengano modificate.
    X_originale = X_train.copy()

    # Calcola l'eta' per le statistiche descrittive.
    eta = X_train[:, 3] - X_train[:, 0]

    # Verifica la coerenza con l'analisi preliminare.
    assert len(eta) == 447030
    assert (eta < 0).sum() == 161
    assert (eta == 0).sum() == 11542

    # Costruisce le caratteristiche di base.
    X_base = prepara_dati_base(X_train)

    print("\nCARATTERISTICHE DI BASE")
    print("-" * 85)

    print(f"Vendite training: {len(X_base)}")

    print(
        f"Colonne prima delle trasformazioni: "
        f"{X_base.shape[1]}"
    )

    print(
        f"Percorrenze da imputare: "
        f"{int(np.isnan(X_base[:, 1]).sum())}"
    )

    print(
        f"Condizioni da imputare: "
        f"{int(np.isnan(X_base[:, 2]).sum())}"
    )

    # Verifica i conteggi degli esperimenti precedenti.
    assert np.isnan(X_base[:, 1]).sum() == 1180

    assert np.isnan(X_base[:, 2]).sum() == 9474


    # -----------------------------------------------------
    # 12. PREPARAZIONE DELLA CROSS-VALIDATION
    # -----------------------------------------------------

    # Crea la cross-validation per gruppi di VIN.
    validazione = GroupKFold(
        n_splits=NUMERO_FOLD
    )

    # Materializza le suddivisioni una sola volta
    # per garantire la confrontabilita'.
    fold = list(
        validazione.split(
            X_base,
            y_train,
            groups=vin_train
        )
    )

    assert len(fold) == NUMERO_FOLD


    # -----------------------------------------------------
    # 13. VALUTAZIONE DELLE STRATEGIE
    # -----------------------------------------------------

    risultati = []

    # Addestra le sette configurazioni
    # utilizzando le stesse suddivisioni.
    for strategia in STRATEGIE:

        risultato = valuta_strategia(
            X_base,
            y_train,
            vin_train,
            fold,
            strategia
        )

        risultati.append(risultato)

    # Verifica che le caratteristiche originali
    # siano rimaste invariate.
    assert np.array_equal(
        X_train,
        X_originale,
        equal_nan=True
    )


    # -----------------------------------------------------
    # 14. CONFRONTO FINALE
    # -----------------------------------------------------

    confronta_strategie(risultati)


    # -----------------------------------------------------
    # 15. CREAZIONE DEI GRAFICI
    # -----------------------------------------------------

    # Genera il grafico descrittivo dell'eta'.
    file_eta = (
        cartella_risultati
        / "prezzo_mediano_per_eta.png"
    )

    crea_grafico_eta(
        eta,
        y_train,
        file_eta
    )

    # Genera il confronto complessivo delle metriche.
    file_confronto = (
        cartella_risultati
        / "confronto_nuove_feature.png"
    )

    crea_grafico_confronto(
        risultati,
        file_confronto
    )

    # Genera il grafico delle variazioni del MAE.
    file_miglioramento = (
        cartella_risultati
        / "miglioramento_nuove_feature.png"
    )

    crea_grafico_miglioramento(
        risultati,
        file_miglioramento
    )


    # -----------------------------------------------------
    # 16. CONFERMA DEL SALVATAGGIO
    # -----------------------------------------------------

    print("\nGrafici salvati in:")

    print(file_eta)

    print(file_confronto)

    print(file_miglioramento)

    print(
        "\nModelli complessivamente addestrati:",
        len(STRATEGIE) * NUMERO_FOLD
    )

    print(
        "Il dataset filtrato non e' stato modificato."
    )

    print(
        "Il test set non e' stato utilizzato "
        "per confrontare le strategie."
    )


# Esegue la funzione principale soltanto quando
# lo script viene avviato direttamente.
if __name__ == "__main__":
    main()
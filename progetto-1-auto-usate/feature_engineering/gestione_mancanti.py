import numpy as np
import matplotlib.pyplot as plt

from matplotlib.ticker import FuncFormatter
from sklearn.model_selection import GroupKFold
from sklearn.metrics import mean_absolute_error

# Riutilizza le funzioni già sviluppate e verificate
# durante l'esperimento sulle percorrenze sospette.
#
# In questo modo manteniamo la stessa lettura dei dati,
# suddivisione per VIN, pipeline e metriche.
from gestione_percorrenze import (
    CARTELLA_PROGETTO,
    NUMERO_FOLD,
    leggi_dataset,
    seleziona_training,
    prepara_strategia,
    crea_modello,
    calcola_metriche,
    formato_migliaia
)


# ---------------------------------------------------------
# 1. PARAMETRI DELL'ESPERIMENTO
# ---------------------------------------------------------

# Definisce le strategie da confrontare.
STRATEGIE = ["D", "E", "F", "G"]

# Associa a ciascuna strategia una descrizione.
DESCRIZIONI = {
    "D": "Senza nuovi indicatori",
    "E": "Condizione mancante",
    "F": "Percorrenza mancante",
    "G": "Entrambi gli indicatori"
}

# Definisce i colori delle strategie nei grafici.
COLORI = [
    "#174A7E",
    "#83B5DB",
    "#E0A052",
    "#269B72"
]

# MAE ottenuto dalla strategia C
# durante il precedente esperimento.
MAE_RIFERIMENTO_PRECEDENTE = 4995.61


# ---------------------------------------------------------
# 2. COSTRUZIONE DELLE NUOVE FEATURE
# ---------------------------------------------------------

def prepara_feature(X, strategia):
    """Costruisce le caratteristiche della strategia."""

    # Individua le percorrenze originariamente mancanti.
    #
    # La maschera viene costruita prima di convertire
    # le letture sospette in valori mancanti.
    odometer_mancante = np.isnan(
        X[:, 1]
    ).astype(float)

    # Individua i punteggi di conservazione mancanti.
    condition_mancante = np.isnan(
        X[:, 2]
    ).astype(float)

    # Applica la strategia C selezionata
    # durante il precedente esperimento.
    #
    # La matrice contiene:
    # year, odometer trattato, condition_score
    # e odometer_sospetto.
    X_base = prepara_strategia(X, "C")

    # STRATEGIA D:
    # mantiene le quattro caratteristiche originali
    # della strategia C.
    if strategia == "D":

        return X_base

    # STRATEGIA E:
    # aggiunge l'indicatore della condizione mancante.
    if strategia == "E":

        return np.column_stack([
            X_base,
            condition_mancante
        ])

    # STRATEGIA F:
    # aggiunge l'indicatore della percorrenza
    # originariamente mancante.
    if strategia == "F":

        return np.column_stack([
            X_base,
            odometer_mancante
        ])

    # STRATEGIA G:
    # aggiunge entrambi gli indicatori.
    if strategia == "G":

        return np.column_stack([
            X_base,
            condition_mancante,
            odometer_mancante
        ])

    # Segnala eventuali strategie non riconosciute.
    raise ValueError(
        f"Strategia non riconosciuta: {strategia}"
    )


# ---------------------------------------------------------
# 3. INDIVIDUAZIONE DEI GRUPPI DI VALORI MANCANTI
# ---------------------------------------------------------

def individua_gruppi(X):
    """Costruisce quattro gruppi di osservazioni disgiunti."""

    # Individua i valori originariamente mancanti.
    odometer_mancante = np.isnan(X[:, 1])

    condition_mancante = np.isnan(X[:, 2])

    # Costruisce quattro gruppi reciprocamente esclusivi.
    #
    # Ogni vendita appartiene a un solo gruppo.
    gruppi = {
        "Completi": (
            ~odometer_mancante
            & ~condition_mancante
        ),
        "Solo condizione mancante": (
            ~odometer_mancante
            & condition_mancante
        ),
        "Solo percorrenza mancante": (
            odometer_mancante
            & ~condition_mancante
        ),
        "Entrambi mancanti": (
            odometer_mancante
            & condition_mancante
        )
    }

    # Verifica che ogni osservazione appartenga
    # esattamente a uno dei quattro gruppi.
    appartenenze = np.column_stack(
        list(gruppi.values())
    )

    assert (
        appartenenze.sum(axis=1) == 1
    ).all()

    return gruppi


# ---------------------------------------------------------
# 4. ANALISI DEI VALORI MANCANTI NEL TRAINING SET
# ---------------------------------------------------------

def analizza_gruppi(X, y, gruppi):
    """Mostra numerosità e prezzi mediani dei gruppi."""

    print("\nVALORI MANCANTI NEL TRAINING SET")
    print("-" * 85)

    print(
        f"{'Gruppo':<32}"
        f"{'Vendite':>12}"
        f"{'Quota (%)':>15}"
        f"{'Prezzo mediano':>20}"
    )

    # Analizza separatamente ciascun gruppo.
    for nome, maschera in gruppi.items():

        # Conta le osservazioni del gruppo.
        numero = int(maschera.sum())

        # Calcola la quota sul training set.
        quota = numero / len(X) * 100

        # Calcola il prezzo mediano soltanto
        # quando sono presenti osservazioni.
        mediana = (
            np.median(y[maschera])
            if numero > 0
            else np.nan
        )

        print(
            f"{nome:<32}"
            f"{numero:>12}"
            f"{quota:>15.4f}"
            f"{mediana:>20.2f}"
        )

    # Mostra i conteggi complessivi dei valori mancanti.
    print(
        "\nCondizioni mancanti:",
        int(np.isnan(X[:, 2]).sum())
    )

    print(
        "Percorrenze mancanti originali:",
        int(np.isnan(X[:, 1]).sum())
    )


# ---------------------------------------------------------
# 5. VALUTAZIONE DELLE STRATEGIE
# ---------------------------------------------------------

def valuta_strategia(
    X,
    y,
    vin,
    fold,
    gruppi_mancanti,
    strategia
):
    """Valuta una strategia mediante GroupKFold."""

    # Costruisce la matrice delle caratteristiche.
    #
    # Le trasformazioni sono deterministiche
    # e non utilizzano il prezzo di vendita.
    X_strategia = prepara_feature(
        X,
        strategia
    )

    # Inizializza le previsioni out-of-fold.
    previsioni_oof = np.full(
        len(y),
        np.nan
    )

    # Conta quante volte ciascuna osservazione
    # appartiene alla validazione.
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

    print("-" * 85)

    print(
        f"{'Fold':<8}"
        f"{'Training':>12}"
        f"{'Validazione':>15}"
        f"{'MAE':>15}"
        f"{'RMSE':>15}"
        f"{'R2':>12}"
    )

    # Utilizza le stesse suddivisioni
    # per tutte le strategie.
    for numero_fold, (
        indici_train,
        indici_val
    ) in enumerate(fold, start=1):

        # Verifica l'assenza di VIN condivisi
        # tra addestramento e validazione.
        vin_train = set(vin[indici_train])

        vin_val = set(vin[indici_val])

        assert not vin_train.intersection(vin_val)

        # Crea una nuova pipeline.
        #
        # La mediana viene appresa soltanto
        # sulle osservazioni di addestramento.
        modello = crea_modello()

        # Addestra imputazione e regressione lineare.
        modello.fit(
            X_strategia[indici_train],
            y[indici_train]
        )

        # Produce le previsioni di validazione.
        previsioni = modello.predict(
            X_strategia[indici_val]
        )

        # Calcola MAE, RMSE e R² del fold.
        metriche = calcola_metriche(
            y[indici_val],
            previsioni
        )

        metriche_fold.append(metriche)

        # Conserva le previsioni nelle posizioni originali.
        previsioni_oof[indici_val] = previsioni

        conteggio_validazioni[indici_val] += 1

        # Mostra le prestazioni del singolo fold.
        print(
            f"{numero_fold:<8}"
            f"{len(indici_train):>12}"
            f"{len(indici_val):>15}"
            f"{metriche['mae']:>15.2f}"
            f"{metriche['rmse']:>15.2f}"
            f"{metriche['r2']:>12.4f}"
        )

    # Verifica che ogni vendita abbia ricevuto
    # una sola previsione out-of-fold.
    assert (
        conteggio_validazioni == 1
    ).all()

    # Verifica la disponibilità delle previsioni.
    assert np.isfinite(previsioni_oof).all()

    # Calcola le metriche complessive.
    metriche_oof = calcola_metriche(
        y,
        previsioni_oof
    )

    # Calcola la variabilità del MAE nei cinque fold.
    deviazione_mae = np.std([
        risultato["mae"]
        for risultato in metriche_fold
    ])

    # -----------------------------------------------------
    # 5.1 PRESTAZIONI COMPLESSIVE
    # -----------------------------------------------------

    print("\nRISULTATI COMPLESSIVI")

    print(
        f"Numero di feature: "
        f"{X_strategia.shape[1]}"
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

    # -----------------------------------------------------
    # 5.2 PRESTAZIONI PER GRUPPO
    # -----------------------------------------------------

    errori_gruppi = {}

    print("\nMAE PER TIPO DI VALORE MANCANTE")

    # Calcola separatamente l'errore dei quattro gruppi.
    for nome, maschera in gruppi_mancanti.items():

        numero = int(maschera.sum())

        # Evita di calcolare il MAE su gruppi vuoti.
        if numero == 0:

            errore = np.nan

        else:

            errore = mean_absolute_error(
                y[maschera],
                previsioni_oof[maschera]
            )

        errori_gruppi[nome] = errore

        print(
            f"{nome:<32}"
            f"n={numero:>7}  "
            f"MAE={errore:.2f} USD"
        )

    # -----------------------------------------------------
    # 5.3 PRESTAZIONI AGGREGATE DEI VALORI MANCANTI
    # -----------------------------------------------------

    # Individua tutte le osservazioni con
    # condizione originariamente mancante.
    maschera_condizione = np.isnan(X[:, 2])

    # Individua tutte le osservazioni con
    # percorrenza originariamente mancante.
    maschera_percorrenza = np.isnan(X[:, 1])

    # Individua le osservazioni con almeno
    # una delle due caratteristiche mancanti.
    maschera_almeno_uno = (
        maschera_condizione
        | maschera_percorrenza
    )

    gruppi_aggregati = {
        "Condizione mancante": maschera_condizione,
        "Percorrenza mancante": maschera_percorrenza,
        "Almeno un valore mancante": maschera_almeno_uno
    }

    errori_aggregati = {}

    print("\nMAE DEI GRUPPI AGGREGATI")

    for nome, maschera in gruppi_aggregati.items():

        numero = int(maschera.sum())

        errore = (
            mean_absolute_error(
                y[maschera],
                previsioni_oof[maschera]
            )
            if numero > 0
            else np.nan
        )

        errori_aggregati[nome] = errore

        print(
            f"{nome:<32}"
            f"n={numero:>7}  "
            f"MAE={errore:.2f} USD"
        )

    # -----------------------------------------------------
    # 5.4 CONTROLLO DI COERENZA DEL MAE
    # -----------------------------------------------------

    # Ricostruisce il MAE complessivo come media
    # ponderata degli errori dei quattro gruppi disgiunti.
    #
    # Questo controllo verifica che nessuna osservazione
    # sia stata conteggiata due volte o dimenticata.
    mae_ponderato = sum(
        errori_gruppi[nome] * maschera.sum()
        for nome, maschera in gruppi_mancanti.items()
        if maschera.any()
    ) / len(y)

    assert np.isclose(
        mae_ponderato,
        metriche_oof["mae"]
    )

    # Restituisce i risultati necessari al confronto.
    return {
        "strategia": strategia,
        "numero_feature": X_strategia.shape[1],
        "mae": metriche_oof["mae"],
        "rmse": metriche_oof["rmse"],
        "r2": metriche_oof["r2"],
        "deviazione_mae": deviazione_mae,
        "errori_gruppi": errori_gruppi,
        "errori_aggregati": errori_aggregati
    }


# ---------------------------------------------------------
# 6. CONFRONTO FINALE DELLE STRATEGIE
# ---------------------------------------------------------

def confronta_strategie(risultati):
    """Confronta le strategie rispetto al riferimento D."""

    # Utilizza la strategia D come riferimento.
    mae_riferimento = risultati[0]["mae"]

    print("\nCONTROLLO DI RIPRODUCIBILITA'")
    print("-" * 85)

    print(
        f"MAE precedente strategia C: "
        f"{MAE_RIFERIMENTO_PRECEDENTE:.2f} USD"
    )

    print(
        f"MAE attuale strategia D: "
        f"{mae_riferimento:.2f} USD"
    )

    # Calcola la differenza rispetto
    # al precedente esperimento.
    differenza = abs(
        mae_riferimento
        - MAE_RIFERIMENTO_PRECEDENTE
    )

    print(
        f"Differenza assoluta: "
        f"{differenza:.4f} USD"
    )

    # Segnala eventuali differenze non trascurabili.
    if differenza > 0.02:

        print(
            "ATTENZIONE: verificare la riproducibilita'."
        )

    else:

        print(
            "Controllo di riproducibilita' superato."
        )

    print("\nCONFRONTO FINALE DELLE STRATEGIE")
    print("-" * 110)

    print(
        f"{'Strategia':<12}"
        f"{'Feature':>10}"
        f"{'MAE OOF':>15}"
        f"{'RMSE OOF':>15}"
        f"{'R2':>12}"
        f"{'Riduzione MAE':>18}"
        f"{'Riduzione (%)':>18}"
    )

    # Confronta ciascuna strategia con D.
    for risultato in risultati:

        riduzione = (
            mae_riferimento
            - risultato["mae"]
        )

        riduzione_percentuale = (
            riduzione
            / mae_riferimento
            * 100
        )

        print(
            f"{risultato['strategia']:<12}"
            f"{risultato['numero_feature']:>10}"
            f"{risultato['mae']:>15.2f}"
            f"{risultato['rmse']:>15.2f}"
            f"{risultato['r2']:>12.4f}"
            f"{riduzione:>18.2f}"
            f"{riduzione_percentuale:>18.4f}"
        )

    # Individua la strategia con MAE complessivo minimo.
    migliore = min(
        risultati,
        key=lambda risultato: risultato["mae"]
    )

    print(
        f"\nStrategia con MAE OOF minimo: "
        f"{migliore['strategia']}"
    )

    print(
        f"MAE minimo: "
        f"{migliore['mae']:.2f} USD"
    )

    # La scelta definitiva verrà effettuata considerando
    # anche gli errori dei gruppi e la complessità.
    return migliore


# ---------------------------------------------------------
# 7. GRAFICO DELLE PRESTAZIONI COMPLESSIVE
# ---------------------------------------------------------

def crea_grafico_complessivo(
    risultati,
    percorso
):
    """Confronta MAE e RMSE delle quattro strategie."""

    # Recupera le metriche complessive.
    mae = [
        risultato["mae"]
        for risultato in risultati
    ]

    rmse = [
        risultato["rmse"]
        for risultato in risultati
    ]

    # Definisce le posizioni e la larghezza delle barre.
    posizioni = np.arange(len(STRATEGIE))

    larghezza = 0.35

    # Crea la figura.
    fig, ax = plt.subplots(figsize=(14, 7))

    # Rappresenta MAE e RMSE.
    barre_mae = ax.bar(
        posizioni - larghezza / 2,
        mae,
        larghezza,
        label="MAE",
        color="#174A7E"
    )

    barre_rmse = ax.bar(
        posizioni + larghezza / 2,
        rmse,
        larghezza,
        label="RMSE",
        color="#83B5DB"
    )

    # Mostra i valori numerici sopra le barre.
    for barre in [barre_mae, barre_rmse]:

        ax.bar_label(
            barre,
            fmt="%.2f",
            padding=4,
            fontsize=10
        )

    # Inserisce nomi e descrizioni delle strategie.
    ax.set_xticks(
        posizioni,
        labels=[
            "D\nSenza nuovi indicatori",
            "E\nCondizione mancante",
            "F\nPercorrenza mancante",
            "G\nEntrambi gli indicatori"
        ]
    )

    # Inserisce titolo ed etichetta dell'asse verticale.
    ax.set_title(
        "Confronto delle strategie di gestione "
        "dei valori mancanti",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_ylabel("Errore di previsione (USD)")

    # Mantiene l'origine dell'asse verticale a zero.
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

    ax.grid(axis="y", alpha=0.25)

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
# 8. GRAFICO DEGLI ERRORI PER GRUPPO
# ---------------------------------------------------------

def crea_grafico_gruppi(
    risultati,
    gruppi_mancanti,
    percorso
):
    """Confronta gli errori nei quattro gruppi disgiunti."""

    # Recupera i nomi dei gruppi non vuoti.
    nomi = [
        nome
        for nome, maschera in gruppi_mancanti.items()
        if maschera.any()
    ]

    # Definisce le etichette descrittive.
    etichette = {
        "Completi": "Entrambi disponibili",
        "Solo condizione mancante": "Solo condizione\nmancante",
        "Solo percorrenza mancante": "Solo percorrenza\nmancante",
        "Entrambi mancanti": "Entrambi mancanti"
    }

    # Aggiunge la numerosità alle etichette dei gruppi.
    etichette_grafico = [
        f"{etichette[nome]}\n"
        f"(n={formato_migliaia(gruppi_mancanti[nome].sum())})"
        for nome in nomi
    ]

    # Definisce le posizioni delle categorie.
    posizioni = np.arange(len(nomi))

    larghezza = 0.19

    # Crea la figura.
    fig, ax = plt.subplots(figsize=(14, 8))

    # Rappresenta i risultati di ogni strategia.
    for indice, risultato in enumerate(risultati):

        valori = [
            risultato["errori_gruppi"][nome]
            for nome in nomi
        ]

        barre = ax.bar(
            posizioni + (indice - 1.5) * larghezza,
            valori,
            larghezza,
            color=COLORI[indice],
            label=(
                f"{risultato['strategia']} - "
                f"{DESCRIZIONI[risultato['strategia']]}"
            )
        )

        # Riporta i valori numerici sopra le barre.
        ax.bar_label(
            barre,
            fmt="%.0f",
            padding=4,
            fontsize=9
        )

    # Inserisce le categorie sull'asse orizzontale.
    ax.set_xticks(
        posizioni,
        labels=etichette_grafico
    )

    # Inserisce titolo ed etichetta.
    ax.set_title(
        "Errore di previsione in funzione "
        "della disponibilità delle caratteristiche",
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
        ax.get_ylim()[1] * 1.25
    )

    ax.legend(ncol=2)

    ax.grid(axis="y", alpha=0.25)

    ax.set_axisbelow(True)

    # Specifica che i gruppi dipendono
    # dai valori mancanti originali.
    fig.text(
        0.5,
        0.045,
        "Previsioni out-of-fold ottenute "
        "mediante GroupKFold a 5 fold.",
        ha="center",
        fontsize=10
    )

    fig.text(
        0.5,
        0.02,
        "I gruppi sono definiti in base ai valori "
        "originariamente mancanti. "
        "Le letture sospette non sono considerate mancanti.",
        ha="center",
        fontsize=9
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
# 9. FUNZIONE PRINCIPALE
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
        CARTELLA_PROGETTO
        / "risultati"
    )

    cartella_risultati.mkdir(exist_ok=True)

    # Legge il dataset mediante la funzione
    # già utilizzata nell'esperimento precedente.
    X, y, vin = leggi_dataset(percorso_csv)


    # -----------------------------------------------------
    # 10. CONTROLLI DI COERENZA
    # -----------------------------------------------------

    # Verifica il numero di osservazioni.
    assert len(X) == len(y) == len(vin)

    assert len(y) == 558799

    # Verifica la disponibilità del target.
    assert np.isfinite(y).all()

    # Verifica la disponibilità dei VIN.
    assert (vin != "").all()

    # Verifica la coerenza con i risultati dell'EDA.
    assert np.isnan(X[:, 1]).sum() == 94

    assert np.isnan(X[:, 2]).sum() == 11794

    # Verifica il numero di osservazioni
    # con entrambe le caratteristiche mancanti.
    assert (
        np.isnan(X[:, 1])
        & np.isnan(X[:, 2])
    ).sum() == 65

    print("\nFEATURE ENGINEERING")
    print("GESTIONE DEI VALORI MANCANTI")
    print("-" * 85)

    print(f"Vendite complessive: {len(y)}")


    # -----------------------------------------------------
    # 11. SELEZIONE DEL TRAINING SET
    # -----------------------------------------------------

    # Riproduce la suddivisione originale per VIN.
    #
    # Restituisce esclusivamente il training set.
    # Il test set non viene utilizzato nell'esperimento.
    X_train, y_train, vin_train = seleziona_training(
        X,
        y,
        vin
    )

    # Verifica il numero di percorrenze mancanti
    # già osservato nell'esperimento precedente.
    assert np.isnan(X_train[:, 1]).sum() == 75

    # Conserva una copia delle caratteristiche originali
    # per verificare che non vengano modificate.
    X_originale = X_train.copy()


    # -----------------------------------------------------
    # 12. ANALISI DEI GRUPPI
    # -----------------------------------------------------

    # Individua i quattro gruppi disgiunti.
    gruppi_mancanti = individua_gruppi(
        X_train
    )

    # Mostra numerosità e prezzi mediani.
    analizza_gruppi(
        X_train,
        y_train,
        gruppi_mancanti
    )


    # -----------------------------------------------------
    # 13. PREPARAZIONE DELLA CROSS-VALIDATION
    # -----------------------------------------------------

    # Utilizza lo stesso numero di fold
    # del precedente esperimento.
    validazione = GroupKFold(
        n_splits=NUMERO_FOLD
    )

    # Costruisce le suddivisioni una sola volta.
    #
    # Tutte le strategie utilizzano quindi
    # esattamente gli stessi fold.
    fold = list(
        validazione.split(
            X_train,
            y_train,
            groups=vin_train
        )
    )

    assert len(fold) == NUMERO_FOLD


    # -----------------------------------------------------
    # 14. VALUTAZIONE DELLE STRATEGIE
    # -----------------------------------------------------

    risultati = []

    # Addestra e valuta le quattro strategie.
    for strategia in STRATEGIE:

        risultato = valuta_strategia(
            X_train,
            y_train,
            vin_train,
            fold,
            gruppi_mancanti,
            strategia
        )

        risultati.append(risultato)

    # Verifica che le caratteristiche originali
    # non siano state modificate.
    assert np.array_equal(
        X_train,
        X_originale,
        equal_nan=True
    )


    # -----------------------------------------------------
    # 15. CONFRONTO FINALE
    # -----------------------------------------------------

    confronta_strategie(risultati)


    # -----------------------------------------------------
    # 16. CREAZIONE DEI GRAFICI
    # -----------------------------------------------------

    # Definisce il percorso del grafico complessivo.
    file_complessivo = (
        cartella_risultati
        / "confronto_strategie_mancanti.png"
    )

    crea_grafico_complessivo(
        risultati,
        file_complessivo
    )

    # Definisce il percorso del grafico dei sottogruppi.
    file_gruppi = (
        cartella_risultati
        / "errore_valori_mancanti.png"
    )

    crea_grafico_gruppi(
        risultati,
        gruppi_mancanti,
        file_gruppi
    )


    # -----------------------------------------------------
    # 17. CONFERMA DEL SALVATAGGIO
    # -----------------------------------------------------

    print("\nGrafici salvati in:")

    print(file_complessivo)

    print(file_gruppi)

    print(
        "\nIl dataset filtrato non è stato modificato."
    )

    print(
        "Il test set non è stato utilizzato "
        "per confrontare le strategie."
    )


# Esegue la funzione principale soltanto quando
# lo script viene avviato direttamente.
if __name__ == "__main__":
    main()

import csv
from time import perf_counter

import matplotlib.pyplot as plt
import numpy as np

from scipy.sparse import hstack, csr_matrix
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler


# ---------------------------------------------------------
# 1. IMPORTAZIONE DELLE FUNZIONI GIA' IMPLEMENTATE
# ---------------------------------------------------------

# Recupera le impostazioni generali del progetto
# e le funzioni utilizzate negli esperimenti precedenti.
from gestione_percorrenze import (
    CARTELLA_PROGETTO,
    NUMERO_FOLD,
    calcola_metriche
)

# Recupera il training set con la suddivisione originale
# delle vendite per VIN.
from ottimizzazione_soglia import prepara_training

# Riutilizza il preprocessing della configurazione AB
# con le trasformazioni numeriche centrate.
from selezione_feature_categoriche import prepara_fold

# Riutilizza le funzioni della selezione combinata.
# In questo modo viene riprodotta esattamente AY.
from selezione_combinata import (
    STRATEGIE,
    seleziona_caratteristiche,
    costruisci_matrice,
    recupera_sottogruppi,
    TOLLERANZA
)

# Mantiene lo stile grafico degli esperimenti precedenti.
from selezione_feature_numeriche import salva_grafico


# ---------------------------------------------------------
# 2. PARAMETRI DELL'ESPERIMENTO
# ---------------------------------------------------------

# Valori storici utilizzati esclusivamente per verificare
# la riproducibilita' dei risultati.
MAE_STORICO_AY = 1891.42
RMSE_STORICO_AY = 3036.74
MAE_STORICO_MMR = 1085.96
RMSE_STORICO_MMR = 1744.80

# Definisce le cinque configurazioni sperimentali.
CONFIGURAZIONI = {
    "BL": "MMR diretto",
    "BM": "Regressione MMR",
    "BN": "Configurazione AY",
    "BO": "AY + MMR",
    "BP": "Correzione residui MMR"
}

# Definisce le fasce di prezzo utilizzate
# nella precedente analisi preliminare.
LIMITI_PREZZO = [
    0,
    5000,
    10000,
    20000,
    30000,
    50000,
    np.inf
]

ETICHETTE_PREZZO = [
    "Meno di 5.000",
    "5.000 - 9.999",
    "10.000 - 19.999",
    "20.000 - 29.999",
    "30.000 - 49.999",
    "50.000 e oltre"
]

# Mantiene lo stile cromatico del progetto.
BLU = "#174A7E"
AZZURRO = "#83B5DB"
VERDE = "#269B72"
ROSSO = "#C75B52"
ARANCIONE = "#E0A052"


# ---------------------------------------------------------
# 3. RECUPERO DELLA VARIABILE MMR
# ---------------------------------------------------------

def recupera_mmr(y, vin):
    """Recupera il MMR delle sole vendite del training."""

    percorso = (
        CARTELLA_PROGETTO
        / "dati"
        / "vendite_filtrate.csv"
    )

    # Normalizza i VIN per controllare la corrispondenza
    # tra le righe originali e quelle del training set.
    vin_attesi = [
        str(valore).strip().upper()
        for valore in vin
    ]

    insieme_vin = set(vin_attesi)

    vin_letti = []
    prezzi_letti = []
    valori_mmr = []

    # Rilegge il dataset senza effettuare modifiche.
    with percorso.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        lettore = csv.DictReader(file)

        for riga in lettore:

            codice_vin = riga["vin"].strip().upper()

            # Esclude tutte le osservazioni
            # appartenenti al test set.
            if codice_vin not in insieme_vin:
                continue

            vin_letti.append(codice_vin)

            prezzi_letti.append(
                float(riga["sellingprice"])
            )

            valore = riga["mmr"].strip()

            # Rappresenta eventuali valori mancanti
            # mediante NaN.
            valori_mmr.append(
                float(valore)
                if valore
                else np.nan
            )

    # Verifica l'allineamento delle osservazioni.
    assert len(vin_letti) == len(y)

    assert vin_letti == vin_attesi, (
        "Ordine dei VIN non corrispondente."
    )

    assert np.array_equal(
        np.asarray(prezzi_letti),
        y
    ), "Ordine dei prezzi non corrispondente."

    mmr = np.asarray(
        valori_mmr,
        dtype=float
    )

    # Verifica la riproducibilita' dell'analisi precedente.
    # Tutti i MMR del training set devono essere positivi
    # e finiti.
    validi = np.isfinite(mmr) & (mmr > 0)

    assert validi.all(), (
        "Sono presenti valori MMR non utilizzabili."
    )

    print("\nVERIFICA DELLA VARIABILE MMR")
    print("-" * 75)

    print(
        f"MMR recuperati: {len(mmr)}"
    )

    print(
        f"MMR positivi e finiti: {validi.sum()}"
    )

    print(
        f"MMR minimo: {mmr.min():.2f} USD"
    )

    print(
        f"MMR massimo: {mmr.max():.2f} USD"
    )

    print(
        "Controllo di allineamento superato."
    )

    return mmr


# ---------------------------------------------------------
# 4. INIZIALIZZAZIONE DEI RISULTATI
# ---------------------------------------------------------

def inizializza_risultati(numero_vendite):
    """Prepara le strutture delle previsioni OOF."""

    risultati = {}

    for strategia in CONFIGURAZIONI:

        risultati[strategia] = {

            # Conserva una previsione per ogni vendita.
            "previsioni": np.full(
                numero_vendite,
                np.nan
            ),

            # Controlla che ogni osservazione venga
            # validata esattamente una volta.
            "validazioni": np.zeros(
                numero_vendite,
                dtype=np.uint8
            ),

            # Conserva le metriche dei singoli fold.
            "metriche_fold": [],

            # Registra il numero delle caratteristiche.
            "feature_fold": [],

            # Registra separatamente i tempi
            # delle operazioni effettuate.
            "tempo_preprocessing": 0.0,
            "tempo_addestramento": 0.0,
            "tempo_previsione": 0.0,

            # Conserva eventuali coefficienti del MMR.
            "coefficienti_mmr": [],

            # Conserva le intercette della regressione
            # effettuata sul solo MMR.
            "intercette_mmr": []
        }

    return risultati


# ---------------------------------------------------------
# 5. REGISTRAZIONE DELLE PREVISIONI
# ---------------------------------------------------------

def registra_risultati(
    risultato,
    indici_val,
    y_val,
    previsioni,
    numero_feature,
    tempo_preprocessing,
    tempo_addestramento,
    tempo_previsione
):
    """Registra previsioni, metriche e tempi del fold."""

    # Controlla che tutte le previsioni siano finite.
    assert np.isfinite(previsioni).all()

    assert len(previsioni) == len(y_val)

    # Conserva le previsioni nelle posizioni originali.
    risultato["previsioni"][
        indici_val
    ] = previsioni

    risultato["validazioni"][
        indici_val
    ] += 1

    # Calcola le metriche senza correggere
    # eventuali prezzi previsti negativi.
    metriche = calcola_metriche(
        y_val,
        previsioni
    )

    risultato["metriche_fold"].append(
        metriche
    )

    risultato["feature_fold"].append(
        numero_feature
    )

    risultato["tempo_preprocessing"] += (
        tempo_preprocessing
    )

    risultato["tempo_addestramento"] += (
        tempo_addestramento
    )

    risultato["tempo_previsione"] += (
        tempo_previsione
    )

    print(
        f"Feature utilizzate: {numero_feature}"
    )

    print(
        f"MAE: {metriche['mae']:.2f} USD"
    )

    print(
        f"RMSE: {metriche['rmse']:.2f} USD"
    )

    print(
        f"R2: {metriche['r2']:.6f}"
    )

    print(
        "Previsioni negative:",
        int((previsioni < 0).sum())
    )

    print(
        f"Tempo addestramento: "
        f"{tempo_addestramento:.2f} s"
    )


# ---------------------------------------------------------
# 6. FUNZIONE DI ADDESTRAMENTO
# ---------------------------------------------------------

def addestra_regressione(
    matrice_train,
    matrice_val,
    target_train
):
    """Addestra una regressione e genera le previsioni."""

    # Utilizza la tolleranza selezionata
    # durante gli esperimenti precedenti.
    modello = LinearRegression(
        tol=TOLLERANZA
    )

    # Misura il tempo di addestramento.
    inizio = perf_counter()

    modello.fit(
        matrice_train,
        target_train
    )

    tempo_addestramento = (
        perf_counter() - inizio
    )

    # Misura separatamente il tempo di previsione.
    inizio = perf_counter()

    previsioni = modello.predict(
        matrice_val
    )

    tempo_previsione = (
        perf_counter() - inizio
    )

    return (
        modello,
        previsioni,
        tempo_addestramento,
        tempo_previsione
    )


# ---------------------------------------------------------
# 7. CROSS-VALIDATION DELLE STRATEGIE
# ---------------------------------------------------------

def valuta_strategie(X, y, vin, mmr):
    """Confronta le cinque strategie sugli stessi fold."""

    validazione = GroupKFold(
        n_splits=NUMERO_FOLD
    )

    risultati = inizializza_risultati(
        len(y)
    )

    # Recupera le rimozioni della configurazione AY.
    rimozioni_ay = STRATEGIE["AY"]

    # AY deve eliminare esclusivamente la trasmissione.
    assert rimozioni_ay == ("T",)

    # Valuta tutte le strategie sugli stessi fold.
    for numero_fold, (
        indici_train,
        indici_val
    ) in enumerate(
        validazione.split(X, y, groups=vin),
        start=1
    ):

        print("\n" + "=" * 95)

        print(
            f"FOLD {numero_fold} DI {NUMERO_FOLD}"
        )

        print("=" * 95)

        # Impedisce che uno stesso veicolo compaia
        # contemporaneamente in training e validazione.
        assert not set(
            vin[indici_train]
        ).intersection(
            vin[indici_val]
        )

        y_train = y[indici_train]
        y_val = y[indici_val]

        mmr_train = mmr[indici_train]
        mmr_val = mmr[indici_val]

        print(
            f"Vendite addestramento: {len(y_train)}"
        )

        print(
            f"Vendite validazione: {len(y_val)}"
        )


        # -------------------------------------------------
        # 7.1. PREPROCESSING CONDIVISO DELLA STRATEGIA AY
        # -------------------------------------------------

        print("\nPreparazione della configurazione AY...")

        # Riutilizza il preprocessing precedente
        # senza duplicarne le trasformazioni.
        (
            numeriche_train,
            numeriche_val,
            categoriche_train,
            categoriche_val,
            colonne_ab,
            colonne_per_blocco,
            feature_riferimento,
            tempo_preprocessing
        ) = prepara_fold(
            X[indici_train],
            X[indici_val]
        )

        assert numeriche_train.shape[1] == 8

        assert numeriche_val.shape[1] == 8

        inizio = perf_counter()

        # Seleziona le caratteristiche della strategia AY.
        (
            indici_numerici,
            indici_categorici
        ) = seleziona_caratteristiche(
            colonne_ab,
            colonne_per_blocco,
            rimozioni_ay
        )

        # Costruisce le matrici sparse di AY.
        matrice_train_ay = costruisci_matrice(
            numeriche_train,
            categoriche_train,
            indici_numerici,
            indici_categorici
        )

        matrice_val_ay = costruisci_matrice(
            numeriche_val,
            categoriche_val,
            indici_numerici,
            indici_categorici
        )

        numero_feature_ay = (
            matrice_train_ay.shape[1]
        )

        assert numero_feature_ay == (
            matrice_val_ay.shape[1]
        )

        tempo_ay = (
            tempo_preprocessing
            + perf_counter()
            - inizio
        )

        print(
            f"Feature AY: {numero_feature_ay}"
        )

        print(
            f"Tempo preprocessing AY: "
            f"{tempo_ay:.2f} s"
        )

        # Libera le matrici intermedie ormai inutilizzate.
        del numeriche_train
        del numeriche_val
        del categoriche_train
        del categoriche_val


        # -------------------------------------------------
        # 7.2. STANDARDIZZAZIONE DEL MMR
        # -------------------------------------------------

        inizio = perf_counter()

        # Standardizza MMR per renderne la scala
        # compatibile con le altre feature numeriche.
        #
        # Media e deviazione standard vengono apprese
        # soltanto sul training del fold.
        scaler_mmr = StandardScaler()

        mmr_train_scalato = (
            scaler_mmr.fit_transform(
                mmr_train.reshape(-1, 1)
            )
        )

        mmr_val_scalato = (
            scaler_mmr.transform(
                mmr_val.reshape(-1, 1)
            )
        )

        tempo_scaler_mmr = (
            perf_counter() - inizio
        )


        # -------------------------------------------------
        # 7.3. STRATEGIA BL - MMR DIRETTO
        # -------------------------------------------------

        print("\nSTRATEGIA BL - MMR diretto")
        print("-" * 75)

        # Non viene addestrato alcun modello:
        # la valutazione MMR costituisce direttamente
        # il prezzo previsto.
        inizio = perf_counter()

        previsioni = mmr_val.copy()

        tempo_previsione = (
            perf_counter() - inizio
        )

        registra_risultati(
            risultati["BL"],
            indici_val,
            y_val,
            previsioni,
            1,
            0.0,
            0.0,
            tempo_previsione
        )


        # -------------------------------------------------
        # 7.4. STRATEGIA BM - REGRESSIONE SUL SOLO MMR
        # -------------------------------------------------

        print("\nSTRATEGIA BM - Regressione MMR")
        print("-" * 75)

        # Verifica se una semplice calibrazione lineare
        # del MMR migliora la previsione diretta.
        #
        # Prezzo previsto = intercetta + coefficiente * MMR.
        (
            modello,
            previsioni,
            tempo_addestramento,
            tempo_previsione
        ) = addestra_regressione(
            mmr_train_scalato,
            mmr_val_scalato,
            y_train
        )

        # Riporta il coefficiente sulla scala originale
        # del MMR per facilitarne l'interpretazione.
        coefficiente = float(
            modello.coef_[0]
            / scaler_mmr.scale_[0]
        )

        intercetta = float(
            modello.intercept_
            - coefficiente * scaler_mmr.mean_[0]
        )

        risultati["BM"][
            "coefficienti_mmr"
        ].append(coefficiente)

        risultati["BM"][
            "intercette_mmr"
        ].append(intercetta)

        print(
            f"Coefficiente MMR: {coefficiente:.6f}"
        )

        print(
            f"Intercetta: {intercetta:.2f} USD"
        )

        registra_risultati(
            risultati["BM"],
            indici_val,
            y_val,
            previsioni,
            1,
            tempo_scaler_mmr,
            tempo_addestramento,
            tempo_previsione
        )

        del modello


        # -------------------------------------------------
        # 7.5. STRATEGIA BN - CONFIGURAZIONE AY
        # -------------------------------------------------

        print("\nSTRATEGIA BN - Configurazione AY")
        print("-" * 75)

        # Riaddestra il modello autonomo senza MMR.
        # Questo costituisce il riferimento interno
        # dell'esperimento corrente.
        (
            modello,
            previsioni,
            tempo_addestramento,
            tempo_previsione
        ) = addestra_regressione(
            matrice_train_ay,
            matrice_val_ay,
            y_train
        )

        registra_risultati(
            risultati["BN"],
            indici_val,
            y_val,
            previsioni,
            numero_feature_ay,
            tempo_ay,
            tempo_addestramento,
            tempo_previsione
        )

        del modello


        # -------------------------------------------------
        # 7.6. STRATEGIA BO - AY + MMR
        # -------------------------------------------------

        print("\nSTRATEGIA BO - AY + MMR")
        print("-" * 75)

        inizio = perf_counter()

        # Aggiunge MMR come nuova colonna numerica
        # mantenendo la rappresentazione sparsa.
        matrice_train_bo = hstack(
            [
                matrice_train_ay,
                csr_matrix(mmr_train_scalato)
            ],
            format="csr"
        )

        matrice_val_bo = hstack(
            [
                matrice_val_ay,
                csr_matrix(mmr_val_scalato)
            ],
            format="csr"
        )

        matrice_train_bo.eliminate_zeros()
        matrice_val_bo.eliminate_zeros()

        assert matrice_train_bo.shape[1] == (
            numero_feature_ay + 1
        )

        assert np.isfinite(
            matrice_train_bo.data
        ).all()

        assert np.isfinite(
            matrice_val_bo.data
        ).all()

        tempo_aggiunta_mmr = (
            perf_counter() - inizio
        )

        # Addestra il modello utilizzando sia le
        # caratteristiche dei veicoli sia il MMR.
        (
            modello,
            previsioni,
            tempo_addestramento,
            tempo_previsione
        ) = addestra_regressione(
            matrice_train_bo,
            matrice_val_bo,
            y_train
        )

        # Recupera il coefficiente del MMR sulla
        # sua scala originale.
        coefficiente = float(
            modello.coef_[-1]
            / scaler_mmr.scale_[0]
        )

        risultati["BO"][
            "coefficienti_mmr"
        ].append(coefficiente)

        print(
            f"Coefficiente MMR: {coefficiente:.6f}"
        )

        registra_risultati(
            risultati["BO"],
            indici_val,
            y_val,
            previsioni,
            numero_feature_ay + 1,
            (
                tempo_ay
                + tempo_scaler_mmr
                + tempo_aggiunta_mmr
            ),
            tempo_addestramento,
            tempo_previsione
        )

        del matrice_train_bo
        del matrice_val_bo
        del modello


        # -------------------------------------------------
        # 7.7. STRATEGIA BP - REGRESSIONE DEI RESIDUI
        # -------------------------------------------------

        print("\nSTRATEGIA BP - Correzione residui MMR")
        print("-" * 75)

        inizio = perf_counter()

        # Costruisce il nuovo target utilizzando
        # esclusivamente il training del fold.
        #
        # Residuo = prezzo effettivo - MMR.
        residui_train = y_train - mmr_train

        tempo_target = (
            perf_counter() - inizio
        )

        # Addestra il modello a prevedere la correzione
        # da applicare alla valutazione MMR.
        (
            modello,
            residui_previsti,
            tempo_addestramento,
            tempo_previsione
        ) = addestra_regressione(
            matrice_train_ay,
            matrice_val_ay,
            residui_train
        )

        inizio = perf_counter()

        # Ricostruisce il prezzo finale.
        #
        # Prezzo previsto = MMR + residuo previsto.
        previsioni = (
            mmr_val + residui_previsti
        )

        tempo_previsione += (
            perf_counter() - inizio
        )

        # MMR entra nel prezzo finale con coefficiente
        # unitario, fissato e non appreso dal modello.
        risultati["BP"][
            "coefficienti_mmr"
        ].append(1.0)

        registra_risultati(
            risultati["BP"],
            indici_val,
            y_val,
            previsioni,
            numero_feature_ay,
            tempo_ay + tempo_target,
            tempo_addestramento,
            tempo_previsione
        )

        del modello
        del matrice_train_ay
        del matrice_val_ay

    return risultati


# ---------------------------------------------------------
# 8. CALCOLO DELLE METRICHE COMPLESSIVE
# ---------------------------------------------------------

def calcola_riepilogo(risultati, y):
    """Calcola le metriche aggregate delle previsioni OOF."""

    riepilogo = {}

    for strategia, dati in risultati.items():

        # Ogni osservazione deve essere stata
        # validata una sola volta.
        assert (
            dati["validazioni"] == 1
        ).all()

        previsioni = dati["previsioni"]

        assert np.isfinite(previsioni).all()

        metriche = calcola_metriche(
            y,
            previsioni
        )

        # Calcola gli scostamenti con segno.
        # Valori positivi indicano sottostime.
        scostamenti = y - previsioni

        errori_assoluti = np.abs(
            scostamenti
        )

        riepilogo[strategia] = {

            "mae": metriche["mae"],
            "rmse": metriche["rmse"],
            "r2": metriche["r2"],

            # Misura la stabilita' del MAE nei fold.
            "deviazione_mae": float(
                np.std([
                    m["mae"]
                    for m in dati["metriche_fold"]
                ])
            ),

            # Numero medio di feature effettivamente
            # utilizzate nelle matrici dei modelli.
            "feature_medie": float(
                np.mean(dati["feature_fold"])
            ),

            "negative": int(
                (previsioni < 0).sum()
            ),

            "errore_medio": float(
                scostamenti.mean()
            ),

            "errore_mediano": float(
                np.median(scostamenti)
            ),

            "sottostime": int(
                (scostamenti > 0).sum()
            ),

            "sovrastime": int(
                (scostamenti < 0).sum()
            ),

            "coincidenze": int(
                (scostamenti == 0).sum()
            ),

            "entro_500": float(
                (errori_assoluti <= 500).mean()
                * 100
            ),

            "entro_1000": float(
                (errori_assoluti <= 1000).mean()
                * 100
            ),

            "entro_2000": float(
                (errori_assoluti <= 2000).mean()
                * 100
            ),

            "entro_5000": float(
                (errori_assoluti <= 5000).mean()
                * 100
            ),

            # Somma i tempi per ottenere il costo
            # equivalente della singola configurazione.
            "tempo_equivalente": (
                dati["tempo_preprocessing"]
                + dati["tempo_addestramento"]
                + dati["tempo_previsione"]
            ),

            "tempo_addestramento":
                dati["tempo_addestramento"]
        }

    return riepilogo


# ---------------------------------------------------------
# 9. CONTROLLO DI RIPRODUCIBILITA'
# ---------------------------------------------------------

def verifica_riferimenti(riepilogo):
    """Verifica i risultati storici di AY e MMR."""

    print("\nCONTROLLO DI RIPRODUCIBILITA'")
    print("-" * 95)

    riferimenti = {
        "BL": (
            MAE_STORICO_MMR,
            RMSE_STORICO_MMR
        ),
        "BN": (
            MAE_STORICO_AY,
            RMSE_STORICO_AY
        )
    }

    for strategia, (
        mae_storico,
        rmse_storico
    ) in riferimenti.items():

        mae_attuale = riepilogo[
            strategia
        ]["mae"]

        rmse_attuale = riepilogo[
            strategia
        ]["rmse"]

        differenza_mae = abs(
            mae_attuale - mae_storico
        )

        differenza_rmse = abs(
            rmse_attuale - rmse_storico
        )

        print(f"\nStrategia {strategia}")

        print(
            f"MAE storico: {mae_storico:.2f} USD"
        )

        print(
            f"MAE attuale: {mae_attuale:.2f} USD"
        )

        print(
            f"Differenza MAE: {differenza_mae:.4f}"
        )

        print(
            f"Differenza RMSE: {differenza_rmse:.4f}"
        )

        # Ammette piccole differenze dovute alla
        # precisione numerica e agli arrotondamenti.
        assert differenza_mae <= 0.10, (
            f"MAE di {strategia} non riprodotto."
        )

        assert differenza_rmse <= 0.10, (
            f"RMSE di {strategia} non riprodotto."
        )

    print(
        "\nControlli di riproducibilita' superati."
    )


# ---------------------------------------------------------
# 10. CONFRONTO DELLE CONFIGURAZIONI
# ---------------------------------------------------------

def mostra_riepilogo(riepilogo):
    """Confronta le metriche delle cinque strategie."""

    mae_mmr = riepilogo["BL"]["mae"]

    mae_ay = riepilogo["BN"]["mae"]

    print("\nCONFRONTO FINALE DELLE STRATEGIE")
    print("-" * 130)

    print(
        f"{'Strategia':<12}"
        f"{'Feature':>12}"
        f"{'MAE OOF':>14}"
        f"{'RMSE OOF':>14}"
        f"{'R2 OOF':>12}"
        f"{'Dev. MAE':>12}"
        f"{'Negative':>12}"
        f"{'Tempo (s)':>14}"
    )

    for strategia, dati in riepilogo.items():

        # Valori positivi indicano una riduzione
        # dell'errore rispetto al riferimento.
        dati["riduzione_mae_mmr"] = (
            mae_mmr - dati["mae"]
        )

        dati["riduzione_mae_ay"] = (
            mae_ay - dati["mae"]
        )

        dati["riduzione_mmr_percentuale"] = (
            dati["riduzione_mae_mmr"]
            / mae_mmr * 100
        )

        dati["riduzione_ay_percentuale"] = (
            dati["riduzione_mae_ay"]
            / mae_ay * 100
        )

        print(
            f"{strategia:<12}"
            f"{dati['feature_medie']:>12.2f}"
            f"{dati['mae']:>14.2f}"
            f"{dati['rmse']:>14.2f}"
            f"{dati['r2']:>12.6f}"
            f"{dati['deviazione_mae']:>12.2f}"
            f"{dati['negative']:>12}"
            f"{dati['tempo_equivalente']:>14.2f}"
        )

    print("\nRIDUZIONE DEL MAE RISPETTO AI RIFERIMENTI")
    print("-" * 95)

    print(
        f"{'Strategia':<12}"
        f"{'Rispetto a BL':>18}"
        f"{'Riduzione (%)':>18}"
        f"{'Rispetto a BN':>18}"
        f"{'Riduzione (%)':>18}"
    )

    for strategia, dati in riepilogo.items():

        print(
            f"{strategia:<12}"
            f"{dati['riduzione_mae_mmr']:>+18.2f}"
            f"{dati['riduzione_mmr_percentuale']:>+18.4f}"
            f"{dati['riduzione_mae_ay']:>+18.2f}"
            f"{dati['riduzione_ay_percentuale']:>+18.4f}"
        )

    # Identifica il risultato migliore senza assumere
    # che sia automaticamente utilizzabile in produzione.
    migliore = min(
        riepilogo,
        key=lambda s: riepilogo[s]["mae"]
    )

    print(
        "\nStrategia con MAE minimo:",
        migliore
    )

    print(
        f"MAE minimo: "
        f"{riepilogo[migliore]['mae']:.2f} USD"
    )


# ---------------------------------------------------------
# 11. ANALISI DEGLI SCOSTAMENTI
# ---------------------------------------------------------

def mostra_errori(riepilogo):
    """Analizza la direzione e l'entita' degli errori."""

    print("\nANALISI DEGLI SCOSTAMENTI")
    print("-" * 120)

    for strategia, dati in riepilogo.items():

        print(
            f"\n{strategia} - "
            f"{CONFIGURAZIONI[strategia]}"
        )

        print(
            f"Errore medio con segno: "
            f"{dati['errore_medio']:.2f} USD"
        )

        print(
            f"Errore mediano con segno: "
            f"{dati['errore_mediano']:.2f} USD"
        )

        print(
            f"Sottostime: {dati['sottostime']}"
        )

        print(
            f"Sovrastime: {dati['sovrastime']}"
        )

        print(
            f"Coincidenze: {dati['coincidenze']}"
        )

        for soglia in [500, 1000, 2000, 5000]:

            percentuale = dati[
                f"entro_{soglia}"
            ]

            print(
                f"Errori entro {soglia} USD: "
                f"{percentuale:.2f}%"
            )


# ---------------------------------------------------------
# 12. ANALISI DEI COEFFICIENTI MMR
# ---------------------------------------------------------

def mostra_coefficienti(risultati):
    """Mostra il comportamento del MMR nei modelli."""

    print("\nCOEFFICIENTI DEL MMR")
    print("-" * 95)

    for strategia in ["BM", "BO", "BP"]:

        coefficienti = np.asarray(
            risultati[strategia][
                "coefficienti_mmr"
            ]
        )

        print(
            f"\n{strategia} - "
            f"{CONFIGURAZIONI[strategia]}"
        )

        for indice, coefficiente in enumerate(
            coefficienti,
            start=1
        ):

            print(
                f"Fold {indice}: "
                f"{coefficiente:.6f}"
            )

        print(
            f"Coefficiente medio: "
            f"{coefficienti.mean():.6f}"
        )

        print(
            f"Deviazione standard: "
            f"{coefficienti.std():.6f}"
        )

    # Mostra l'intercetta media del modello
    # di calibrazione lineare del MMR.
    intercette = risultati["BM"][
        "intercette_mmr"
    ]

    print(
        f"\nIntercetta media BM: "
        f"{np.mean(intercette):.2f} USD"
    )

    print(
        "Il coefficiente MMR della strategia BP "
        "e' fissato a 1."
    )


# ---------------------------------------------------------
# 13. ANALISI PER FASCIA DI PREZZO
# ---------------------------------------------------------

def analizza_fasce(risultati, y):
    """Calcola gli errori nelle diverse fasce di prezzo."""

    risultati_fasce = []

    print("\nERRORI PER FASCIA DI PREZZO EFFETTIVO")

    for indice, nome in enumerate(
        ETICHETTE_PREZZO
    ):

        limite_inferiore = LIMITI_PREZZO[
            indice
        ]

        limite_superiore = LIMITI_PREZZO[
            indice + 1
        ]

        # Definisce i gruppi utilizzando il prezzo
        # effettivo solo a scopo di valutazione.
        # Il prezzo non viene utilizzato come feature.
        maschera = (
            (y >= limite_inferiore)
            & (y < limite_superiore)
        )

        numero = int(maschera.sum())

        assert numero > 0

        prezzo_medio = float(
            y[maschera].mean()
        )

        print(f"\nFASCIA: {nome} USD")

        print(
            f"Numero vendite: {numero}"
        )

        print(
            f"Prezzo medio: {prezzo_medio:.2f} USD"
        )

        print("-" * 95)

        print(
            f"{'Strategia':<12}"
            f"{'MAE':>15}"
            f"{'RMSE':>15}"
            f"{'MAE relativo (%)':>22}"
            f"{'Negative':>12}"
        )

        for strategia, dati in risultati.items():

            previsioni = dati[
                "previsioni"
            ][maschera]

            metriche = calcola_metriche(
                y[maschera],
                previsioni
            )

            # Normalizza il MAE rispetto al prezzo
            # medio effettivo della fascia.
            #
            # Questa metrica non coincide con il MAPE.
            mae_relativo = (
                metriche["mae"]
                / prezzo_medio * 100
            )

            negative = int(
                (previsioni < 0).sum()
            )

            risultati_fasce.append({

                "strategia": strategia,
                "fascia": nome,
                "numero": numero,
                "prezzo_medio": prezzo_medio,
                "mae": metriche["mae"],
                "rmse": metriche["rmse"],
                "mae_relativo": mae_relativo,
                "negative": negative
            })

            print(
                f"{strategia:<12}"
                f"{metriche['mae']:>15.2f}"
                f"{metriche['rmse']:>15.2f}"
                f"{mae_relativo:>22.2f}"
                f"{negative:>12}"
            )

    # Verifica che le fasce coprano tutte le vendite.
    totale = sum(
        riga["numero"]
        for riga in risultati_fasce
        if riga["strategia"] == "BL"
    )

    assert totale == len(y)

    return risultati_fasce


# ---------------------------------------------------------
# 14. ANALISI DEI SOTTOGRUPPI PROBLEMATICI
# ---------------------------------------------------------

def analizza_sottogruppi(
    risultati,
    y,
    sottogruppi
):
    """Valuta le prestazioni nei gruppi problematici."""

    righe = []

    print("\nERRORI NEI SOTTOGRUPPI PROBLEMATICI")

    for nome, maschera in sottogruppi.items():

        numero = int(maschera.sum())

        assert numero > 0

        print(
            f"\n{nome} - n={numero}"
        )

        print("-" * 95)

        for strategia, dati in risultati.items():

            previsioni = dati[
                "previsioni"
            ][maschera]

            errori = (
                y[maschera] - previsioni
            )

            mae = float(
                np.abs(errori).mean()
            )

            rmse = float(
                np.sqrt(
                    np.mean(errori ** 2)
                )
            )

            negative = int(
                (previsioni < 0).sum()
            )

            righe.append({

                "strategia": strategia,
                "sottogruppo": nome,
                "numero": numero,
                "mae": mae,
                "rmse": rmse,
                "negative": negative
            })

            print(
                f"{strategia:<8}"
                f"MAE={mae:>10.2f} USD | "
                f"RMSE={rmse:>10.2f} USD | "
                f"Negative={negative}"
            )

    return righe


# ---------------------------------------------------------
# 15. CONFRONTO APPAIATO TRA I FOLD
# ---------------------------------------------------------

def confronta_fold(risultati):
    """Confronta i MAE ottenuti negli stessi fold."""

    riferimento = np.asarray([
        m["mae"]
        for m in risultati["BL"]["metriche_fold"]
    ])

    print("\nDIFFERENZE APPAIATE RISPETTO AL MMR DIRETTO")
    print("-" * 95)

    print(
        f"{'Strategia':<12}"
        f"{'Delta medio':>18}"
        f"{'Delta minimo':>18}"
        f"{'Delta massimo':>18}"
        f"{'Fold migliori':>18}"
    )

    for strategia, dati in risultati.items():

        mae_fold = np.asarray([
            m["mae"]
            for m in dati["metriche_fold"]
        ])

        differenze = (
            mae_fold - riferimento
        )

        # Valori negativi indicano che la strategia
        # migliora rispetto alla previsione MMR diretta.
        print(
            f"{strategia:<12}"
            f"{differenze.mean():>+18.4f}"
            f"{differenze.min():>+18.4f}"
            f"{differenze.max():>+18.4f}"
            f"{int((differenze < 0).sum()):>18}"
        )


# ---------------------------------------------------------
# 16. SALVATAGGIO DEI RISULTATI NUMERICI
# ---------------------------------------------------------

def salva_csv(
    percorso,
    righe
):
    """Salva una sequenza di dizionari in formato CSV."""

    assert len(righe) > 0

    with percorso.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        scrittore = csv.DictWriter(
            file,
            fieldnames=list(righe[0].keys())
        )

        scrittore.writeheader()

        scrittore.writerows(righe)

    print(percorso)


def salva_risultati(
    risultati,
    riepilogo,
    fasce,
    sottogruppi,
    cartella
):
    """Conserva i risultati senza ripetere gli addestramenti."""

    print("\nSALVATAGGIO DEI RISULTATI NUMERICI")

    # Salva le metriche aggregate.
    righe = [
        {
            "strategia": strategia,
            **dati
        }
        for strategia, dati in riepilogo.items()
    ]

    salva_csv(
        cartella / "risultati_confronto_mmr.csv",
        righe
    )

    # Salva le metriche dei singoli fold.
    righe_fold = []

    for strategia, dati in risultati.items():

        for indice, metriche in enumerate(
            dati["metriche_fold"]
        ):

            righe_fold.append({

                "strategia": strategia,
                "fold": indice + 1,
                "mae": metriche["mae"],
                "rmse": metriche["rmse"],
                "r2": metriche["r2"],
                "feature": dati[
                    "feature_fold"
                ][indice]
            })

    salva_csv(
        cartella / "fold_confronto_mmr.csv",
        righe_fold
    )

    # Salva gli errori per fascia di prezzo.
    salva_csv(
        cartella / "fasce_confronto_mmr.csv",
        fasce
    )

    # Salva gli errori dei gruppi problematici.
    salva_csv(
        cartella / "sottogruppi_confronto_mmr.csv",
        sottogruppi
    )

    # Salva i coefficienti appresi del MMR
    # e il coefficiente unitario fissato in BP.
    righe_coefficienti = []

    for strategia in ["BM", "BO", "BP"]:

        for indice, coefficiente in enumerate(
            risultati[strategia][
                "coefficienti_mmr"
            ]
        ):

            intercetta = ""

            if strategia == "BM":

                intercetta = risultati[
                    strategia
                ]["intercette_mmr"][indice]

            righe_coefficienti.append({

                "strategia": strategia,
                "fold": indice + 1,
                "coefficiente_mmr": coefficiente,
                "intercetta_bm": intercetta,
                "coefficiente_fissato": (
                    strategia == "BP"
                )
            })

    salva_csv(
        cartella / "coefficienti_confronto_mmr.csv",
        righe_coefficienti
    )


# ---------------------------------------------------------
# 17. GRAFICO DELLE PRESTAZIONI PREDITTIVE
# ---------------------------------------------------------

def grafico_prestazioni(riepilogo, cartella):
    """Confronta MAE e RMSE delle cinque strategie."""

    strategie = list(CONFIGURAZIONI)

    posizioni = np.arange(
        len(strategie)
    )

    mae = [
        riepilogo[s]["mae"]
        for s in strategie
    ]

    rmse = [
        riepilogo[s]["rmse"]
        for s in strategie
    ]

    fig, ax = plt.subplots(
        figsize=(14, 8)
    )

    larghezza = 0.36

    # Utilizza barre affiancate per confrontare
    # le due metriche di errore.
    barre_mae = ax.bar(
        posizioni - larghezza / 2,
        mae,
        larghezza,
        label="MAE",
        color=BLU
    )

    barre_rmse = ax.bar(
        posizioni + larghezza / 2,
        rmse,
        larghezza,
        label="RMSE",
        color=AZZURRO
    )

    ax.bar_label(
        barre_mae,
        fmt="%.2f",
        padding=4
    )

    ax.bar_label(
        barre_rmse,
        fmt="%.2f",
        padding=4
    )

    ax.set_xticks(
        posizioni,
        labels=[
            f"{s}\n{CONFIGURAZIONI[s]}"
            for s in strategie
        ]
    )

    ax.set_title(
        "Confronto delle prestazioni predittive "
        "con e senza valutazione MMR",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_ylabel(
        "Errore di previsione (USD)"
    )

    ax.set_ylim(
        0,
        max(mae + rmse) * 1.18
    )

    ax.legend()

    ax.grid(
        axis="y",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    salva_grafico(
        fig,
        cartella / "prestazioni_confronto_mmr.png",
        "GroupKFold a 5 fold - Metriche OOF sul training set.\n"
        "BL utilizza direttamente MMR; BN non utilizza MMR."
    )


# ---------------------------------------------------------
# 18. GRAFICO DEL MIGLIORAMENTO RISPETTO AL MMR
# ---------------------------------------------------------

def grafico_miglioramento(riepilogo, cartella):
    """Verifica se i modelli migliorano il MMR diretto."""

    strategie = [
        "BM",
        "BN",
        "BO",
        "BP"
    ]

    valori = [
        riepilogo[s]["riduzione_mae_mmr"]
        for s in strategie
    ]

    colori = [
        VERDE if valore > 0 else ROSSO
        for valore in valori
    ]

    fig, ax = plt.subplots(
        figsize=(13, 7)
    )

    barre = ax.barh(
        [
            f"{s} - {CONFIGURAZIONI[s]}"
            for s in strategie
        ],
        valori,
        color=colori
    )

    ax.bar_label(
        barre,
        fmt="%+.2f",
        padding=5
    )

    ax.axvline(
        0,
        color="black",
        linewidth=0.8
    )

    ax.invert_yaxis()

    ax.set_title(
        "Miglioramento dell'accuratezza rispetto "
        "alla valutazione MMR diretta",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel(
        "Riduzione del MAE rispetto a BL (USD)"
    )

    ax.margins(x=0.20)

    ax.grid(
        axis="x",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    salva_grafico(
        fig,
        cartella / "miglioramento_confronto_mmr.png",
        f"MAE di riferimento BL: "
        f"{riepilogo['BL']['mae']:.2f} USD.\n"
        "Valori positivi: miglioramento rispetto al MMR diretto."
    )


# ---------------------------------------------------------
# 19. GRAFICO DEL MAE RELATIVO DEL MMR DIRETTO
# ---------------------------------------------------------

def grafico_mmr_relativo(fasce, cartella):
    """Completa l'analisi preliminare del MMR."""

    # Recupera soltanto le metriche della strategia BL.
    dati = [
        riga
        for riga in fasce
        if riga["strategia"] == "BL"
    ]

    valori = [
        riga["mae_relativo"]
        for riga in dati
    ]

    fig, ax = plt.subplots(
        figsize=(14, 8)
    )

    barre = ax.bar(
        ETICHETTE_PREZZO,
        valori,
        color=BLU
    )

    ax.bar_label(
        barre,
        labels=[
            f"{v:.2f}%"
            for v in valori
        ],
        padding=4
    )

    ax.set_title(
        "Errore relativo della valutazione MMR "
        "per fascia di prezzo",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel(
        "Fascia del prezzo effettivo (USD)"
    )

    ax.set_ylabel(
        "MAE relativo (%)"
    )

    ax.set_ylim(
        0,
        max(valori) * 1.20
    )

    ax.grid(
        axis="y",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    salva_grafico(
        fig,
        cartella / "errore_relativo_mmr_per_fascia.png",
        "MAE relativo = MAE / prezzo medio effettivo della fascia.\n"
        "Statistiche calcolate sul training set. "
        "La metrica non coincide con il MAPE."
    )


# ---------------------------------------------------------
# 20. CONFRONTO DEGLI ERRORI PER FASCIA
# ---------------------------------------------------------

def grafico_fasce(
    fasce,
    cartella,
    metrica,
    nome_file,
    titolo,
    etichetta_y
):
    """Confronta gli errori dei modelli per fascia."""

    strategie = list(CONFIGURAZIONI)

    posizioni = np.arange(
        len(ETICHETTE_PREZZO)
    )

    colori = [
        BLU,
        AZZURRO,
        ARANCIONE,
        VERDE,
        "#8266A8"
    ]

    larghezza = 0.15

    fig, ax = plt.subplots(
        figsize=(17, 8)
    )

    # Rappresenta tutte le configurazioni
    # per ciascuna fascia di prezzo.
    for indice, strategia in enumerate(
        strategie
    ):

        valori = [
            riga[metrica]
            for riga in fasce
            if riga["strategia"] == strategia
        ]

        assert len(valori) == len(
            ETICHETTE_PREZZO
        )

        barre = ax.bar(
            posizioni
            + (indice - 2) * larghezza,
            valori,
            larghezza,
            label=strategia,
            color=colori[indice]
        )

        formato = (
            "%.1f%%"
            if metrica == "mae_relativo"
            else "%.0f"
        )

        ax.bar_label(
            barre,
            fmt=formato,
            fontsize=8,
            padding=3
        )

    ax.set_xticks(
        posizioni,
        labels=ETICHETTE_PREZZO
    )

    ax.set_title(
        titolo,
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel(
        "Fascia del prezzo effettivo (USD)"
    )

    ax.set_ylabel(
        etichetta_y
    )

    ax.set_ylim(
        0,
        max(
            riga[metrica]
            for riga in fasce
        ) * 1.23
    )

    ax.legend(
        ncol=5
    )

    ax.grid(
        axis="y",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    salva_grafico(
        fig,
        cartella / nome_file,
        "GroupKFold a 5 fold - Previsioni OOF sul training set.\n"
        "Le fasce del prezzo effettivo sono utilizzate "
        "esclusivamente per valutare gli errori."
    )


# ---------------------------------------------------------
# 21. GRAFICO DEL COEFFICIENTE DI DETERMINAZIONE
# ---------------------------------------------------------

def grafico_r2(riepilogo, cartella):
    """Confronta il coefficiente di determinazione."""

    strategie = list(CONFIGURAZIONI)

    valori = [
        riepilogo[s]["r2"]
        for s in strategie
    ]

    fig, ax = plt.subplots(
        figsize=(14, 7)
    )

    barre = ax.bar(
        strategie,
        valori,
        color=[
            BLU,
            AZZURRO,
            ARANCIONE,
            VERDE,
            "#8266A8"
        ]
    )

    ax.bar_label(
        barre,
        fmt="%.4f",
        padding=5
    )

    ax.set_title(
        "Coefficiente di determinazione delle "
        "configurazioni con e senza MMR",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_ylabel(
        "Coefficiente di determinazione (R²)"
    )

    # Mantiene una scala non troncata per evitare
    # di amplificare visivamente piccole differenze.
    ax.set_ylim(
        min(0, min(valori) * 1.1),
        max(1.08, max(valori) * 1.08)
    )

    ax.grid(
        axis="y",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    salva_grafico(
        fig,
        cartella / "r2_confronto_mmr.png",
        "GroupKFold a 5 fold - R² calcolato "
        "sulle previsioni OOF complessive."
    )


# ---------------------------------------------------------
# 22. GRAFICO DELLE PREVISIONI NEGATIVE
# ---------------------------------------------------------

def grafico_negative(riepilogo, cartella):
    """Confronta la plausibilita' economica delle previsioni."""

    strategie = list(CONFIGURAZIONI)

    valori = [
        riepilogo[s]["negative"]
        for s in strategie
    ]

    fig, ax = plt.subplots(
        figsize=(13, 7)
    )

    barre = ax.bar(
        strategie,
        valori,
        color=[
            VERDE if valore == 0 else ROSSO
            for valore in valori
        ]
    )

    ax.bar_label(
        barre,
        fmt="%.0f",
        padding=4
    )

    ax.set_title(
        "Numero di prezzi previsti negativi "
        "nelle configurazioni con e senza MMR",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_ylabel(
        "Numero di previsioni negative"
    )

    ax.set_ylim(
        0,
        max(max(valori) * 1.20, 1)
    )

    ax.grid(
        axis="y",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    salva_grafico(
        fig,
        cartella / "negative_confronto_mmr.png",
        "Previsioni OOF sul training set.\n"
        "Nessuna correzione dei prezzi previsti negativi."
    )


# ---------------------------------------------------------
# 23. GRAFICO DEI COSTI COMPUTAZIONALI
# ---------------------------------------------------------

def grafico_tempi(riepilogo, cartella):
    """Confronta il costo computazionale delle strategie."""

    strategie = list(CONFIGURAZIONI)

    valori = [
        riepilogo[s]["tempo_equivalente"]
        for s in strategie
    ]

    fig, ax = plt.subplots(
        figsize=(14, 7)
    )

    barre = ax.bar(
        strategie,
        valori,
        color=BLU
    )

    ax.bar_label(
        barre,
        fmt="%.2f s",
        padding=4
    )

    ax.set_title(
        "Costo computazionale delle strategie "
        "di previsione con e senza MMR",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_ylabel(
        "Tempo equivalente per cinque fold (secondi)"
    )

    ax.set_ylim(
        0,
        max(max(valori) * 1.20, 1)
    )

    ax.grid(
        axis="y",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    salva_grafico(
        fig,
        cartella / "tempi_confronto_mmr.png",
        "Tempi equivalenti: preprocessing, "
        "addestramento e previsione.\n"
        "Il preprocessing condiviso viene attribuito "
        "a ogni configurazione che lo utilizza."
    )


# ---------------------------------------------------------
# 24. GRAFICO DEI COEFFICIENTI DEL MMR
# ---------------------------------------------------------

def grafico_coefficienti(risultati, cartella):
    """Mostra i coefficienti del MMR nei cinque fold."""

    fig, ax = plt.subplots(
        figsize=(12, 7)
    )

    fold = np.arange(
        1,
        NUMERO_FOLD + 1
    )

    # BL e BP utilizzano MMR con coefficiente fissato
    # a uno; BM e BO apprendono il coefficiente.
    ax.axhline(
        1,
        linestyle="--",
        color=ROSSO,
        label="Coefficiente unitario - BL e BP"
    )

    for strategia, colore in [
        ("BM", BLU),
        ("BO", VERDE)
    ]:

        ax.plot(
            fold,
            risultati[strategia][
                "coefficienti_mmr"
            ],
            marker="o",
            linewidth=2,
            color=colore,
            label=CONFIGURAZIONI[strategia]
        )

    ax.set_xticks(fold)

    ax.set_title(
        "Stabilita' del coefficiente del MMR "
        "nei fold di validazione",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel(
        "Fold di validazione"
    )

    ax.set_ylabel(
        "Coefficiente sulla scala originale del MMR"
    )

    ax.legend()

    ax.grid(
        alpha=0.25
    )

    salva_grafico(
        fig,
        cartella / "coefficienti_confronto_mmr.png",
        "I coefficienti sono riportati sulla scala originale "
        "del MMR dopo la standardizzazione.\n"
        "In BL e BP il coefficiente e' fissato a 1."
    )


# ---------------------------------------------------------
# 25. FUNZIONE PRINCIPALE
# ---------------------------------------------------------

def main():

    print("\nFEATURE ENGINEERING")

    print(
        "VALUTAZIONE PREDITTIVA DEL MMR"
    )

    print("=" * 95)

    # Recupera soltanto le vendite del training set.
    X, y, vin = prepara_training()

    assert len(X) == 447030

    assert len(y) == len(X)

    assert len(vin) == len(X)

    # Recupera i MMR originali e verifica
    # l'allineamento con le altre caratteristiche.
    mmr = recupera_mmr(
        y,
        vin
    )

    # Recupera i sottogruppi gia' utilizzati
    # negli esperimenti precedenti.
    sottogruppi = recupera_sottogruppi(
        y,
        vin
    )

    print("\nCONFIGURAZIONI SPERIMENTALI")
    print("-" * 75)

    for strategia, nome in CONFIGURAZIONI.items():

        print(
            f"{strategia}: {nome}"
        )

    print(
        f"\nNumero fold: {NUMERO_FOLD}"
    )

    print(
        f"Tolleranza: {TOLLERANZA:.0e}"
    )

    # Misura il tempo effettivo dell'intero confronto.
    inizio = perf_counter()

    risultati = valuta_strategie(
        X,
        y,
        vin,
        mmr
    )

    tempo_effettivo = (
        perf_counter() - inizio
    )

    # Calcola le metriche aggregate.
    riepilogo = calcola_riepilogo(
        risultati,
        y
    )

    # Verifica la riproducibilita' dei riferimenti
    # prima di interpretare i nuovi risultati.
    verifica_riferimenti(
        riepilogo
    )

    mostra_riepilogo(
        riepilogo
    )

    mostra_errori(
        riepilogo
    )

    mostra_coefficienti(
        risultati
    )

    confronta_fold(
        risultati
    )

    # Approfondisce le prestazioni dei modelli.
    risultati_fasce = analizza_fasce(
        risultati,
        y
    )

    risultati_sottogruppi = (
        analizza_sottogruppi(
            risultati,
            y,
            sottogruppi
        )
    )


    # -----------------------------------------------------
    # 26. SALVATAGGIO DEI RISULTATI
    # -----------------------------------------------------

    cartella = (
        CARTELLA_PROGETTO
        / "risultati"
    )

    cartella.mkdir(
        exist_ok=True
    )

    # Salva i risultati numerici prima dei grafici,
    # per consentire successive elaborazioni
    # senza ripetere la cross-validation.
    salva_risultati(
        risultati,
        riepilogo,
        risultati_fasce,
        risultati_sottogruppi,
        cartella
    )

    # Genera i grafici del confronto predittivo.
    grafico_prestazioni(
        riepilogo,
        cartella
    )

    grafico_miglioramento(
        riepilogo,
        cartella
    )

    # Completa l'analisi preliminare del MMR
    # con il grafico dell'errore relativo.
    grafico_mmr_relativo(
        risultati_fasce,
        cartella
    )

    # Confronta gli errori assoluti per fascia.
    grafico_fasce(
        risultati_fasce,
        cartella,
        "mae",
        "mae_fasce_confronto_mmr.png",
        "Errore assoluto medio delle strategie "
        "per fascia di prezzo",
        "MAE (USD)"
    )

    # Confronta gli errori normalizzati per fascia.
    grafico_fasce(
        risultati_fasce,
        cartella,
        "mae_relativo",
        "mae_relativo_fasce_confronto_mmr.png",
        "Errore relativo delle strategie "
        "per fascia di prezzo",
        "MAE relativo (%)"
    )

    grafico_r2(
        riepilogo,
        cartella
    )

    grafico_negative(
        riepilogo,
        cartella
    )

    grafico_tempi(
        riepilogo,
        cartella
    )

    grafico_coefficienti(
        risultati,
        cartella
    )


    # -----------------------------------------------------
    # 27. RIEPILOGO FINALE
    # -----------------------------------------------------

    print("\nRIEPILOGO DELL'ESPERIMENTO")
    print("-" * 95)

    print(
        "Configurazioni valutate:",
        len(CONFIGURAZIONI)
    )

    # BL non richiede alcun addestramento.
    print(
        "Modelli addestrati:",
        (len(CONFIGURAZIONI) - 1) * NUMERO_FOLD
    )

    print(
        "Operazioni complete di preprocessing AY:",
        NUMERO_FOLD
    )

    print(
        "Previsioni OOF complessive:",
        len(CONFIGURAZIONI) * len(y)
    )

    print(
        f"Tempo effettivo delle valutazioni: "
        f"{tempo_effettivo:.2f} secondi"
    )

    print(
        "\nIl modello autonomo AY e' stato riaddestrato."
    )

    print(
        "Il dataset filtrato non e' stato modificato."
    )

    print(
        "Il test set non e' stato utilizzato."
    )

    print(
        "Nessuna correzione delle previsioni negative."
    )

    print(
        "L'utilizzabilita' del MMR richiede "
        "la verifica della sua disponibilita' "
        "prima della vendita."
    )


# Avvia l'esperimento soltanto quando lo script
# viene eseguito direttamente.
if __name__ == "__main__":
    main()

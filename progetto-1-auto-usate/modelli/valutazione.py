
import csv

from time import perf_counter

import numpy as np

from sklearn.base import clone
from sklearn.model_selection import GroupKFold
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


# =========================================================
# 1. IMPORTAZIONE DEL PREPROCESSING CONDIVISO
# =========================================================

from preprocessing import (
    NUMERO_FOLD,
    prepara_configurazioni
)


# =========================================================
# 2. CALCOLO DELLE METRICHE PREDITTIVE
# =========================================================

def calcola_metriche(y_reale, y_previsto):
    """Calcola le principali metriche di regressione."""

    # Verifica la corrispondenza delle dimensioni.
    assert y_reale.shape == y_previsto.shape

    # Controlla la validita' numerica delle previsioni.
    assert np.isfinite(y_reale).all()
    assert np.isfinite(y_previsto).all()

    # Calcola gli scostamenti con segno.
    # Valori positivi indicano sottostime.
    residui = y_reale - y_previsto

    # Calcola gli errori assoluti.
    errori_assoluti = np.abs(residui)

    return {

        # Errore assoluto medio.
        "mae": float(
            mean_absolute_error(
                y_reale,
                y_previsto
            )
        ),

        # Radice dell'errore quadratico medio.
        "rmse": float(
            np.sqrt(
                mean_squared_error(
                    y_reale,
                    y_previsto
                )
            )
        ),

        # Coefficiente di determinazione.
        "r2": float(
            r2_score(
                y_reale,
                y_previsto
            )
        ),

        # Numero di previsioni economicamente
        # non plausibili.
        "negative": int(
            (y_previsto < 0).sum()
        ),

        # Errore medio con segno.
        "errore_medio": float(
            residui.mean()
        ),

        # Errore mediano con segno.
        "errore_mediano": float(
            np.median(residui)
        ),

        # Percentuali di previsioni comprese
        # entro determinate soglie di errore.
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
        )
    }


# =========================================================
# 3. INIZIALIZZAZIONE DEI RISULTATI
# =========================================================

def inizializza_risultati(
    modelli,
    configurazioni,
    numero_vendite
):
    """Prepara le strutture per la cross-validation."""

    risultati = {}

    # Crea una struttura indipendente per ogni
    # combinazione algoritmo-configurazione.
    for nome_modello in modelli:

        for configurazione in configurazioni:

            chiave = (
                nome_modello,
                configurazione
            )

            risultati[chiave] = {

                # Memorizza le previsioni OOF
                # nelle posizioni originali.
                "previsioni": np.full(
                    numero_vendite,
                    np.nan
                ),

                # Conta il numero di validazioni
                # effettuate per ogni osservazione.
                "copertura": np.zeros(
                    numero_vendite,
                    dtype=np.uint8
                ),

                # Conserva i risultati dei singoli fold.
                "fold": []
            }

    return risultati


# =========================================================
# 4. ADDESTRAMENTO E PREVISIONE
# =========================================================

def addestra_modello(
    modello_base,
    matrice_train,
    matrice_val,
    y_train
):
    """Addestra una copia indipendente del regressore."""

    # Crea un nuovo modello con gli stessi parametri.
    #
    # Questo impedisce di riutilizzare accidentalmente
    # un modello gia' addestrato in un altro fold.
    modello = clone(modello_base)

    # Misura il tempo di addestramento.
    inizio = perf_counter()

    modello.fit(
        matrice_train,
        y_train
    )

    tempo_addestramento = (
        perf_counter() - inizio
    )

    # Misura separatamente il tempo di previsione.
    inizio = perf_counter()

    previsioni = np.asarray(
        modello.predict(matrice_val),
        dtype=float
    ).ravel()

    tempo_previsione = (
        perf_counter() - inizio
    )

    # Verifica che il modello abbia prodotto
    # una previsione valida per ogni osservazione.
    assert len(previsioni) == (
        matrice_val.shape[0]
    )

    assert np.isfinite(previsioni).all()

    # Non corregge eventuali previsioni negative.
    return (
        previsioni,
        tempo_addestramento,
        tempo_previsione
    )


# =========================================================
# 5. REGISTRAZIONE DEI RISULTATI DEL FOLD
# =========================================================

def registra_fold(
    risultato,
    numero_fold,
    indici_val,
    y_val,
    previsioni,
    dati_preprocessing,
    tempo_addestramento,
    tempo_previsione
):
    """Registra previsioni, metriche e tempi del fold."""

    # Verifica che le osservazioni non siano state
    # precedentemente utilizzate in validazione.
    assert (
        risultato["copertura"][indici_val] == 0
    ).all()

    # Registra le previsioni OOF.
    risultato["previsioni"][
        indici_val
    ] = previsioni

    risultato["copertura"][
        indici_val
    ] += 1

    # Calcola le metriche del fold.
    metriche = calcola_metriche(
        y_val,
        previsioni
    )

    # Costruisce il riepilogo del fold.
    dati_fold = {

        "fold": numero_fold,

        "numero_training":
            dati_preprocessing["train"].shape[0],

        "numero_validazione":
            len(y_val),

        "numero_feature":
            dati_preprocessing["numero_feature"],

        **metriche,

        "tempo_preprocessing":
            dati_preprocessing[
                "tempo_preprocessing"
            ],

        "tempo_addestramento":
            tempo_addestramento,

        "tempo_previsione":
            tempo_previsione
    }

    # Calcola il costo equivalente della configurazione.
    dati_fold["tempo_totale"] = (
        dati_fold["tempo_preprocessing"]
        + tempo_addestramento
        + tempo_previsione
    )

    risultato["fold"].append(
        dati_fold
    )

    # Mostra i risultati durante l'esecuzione.
    print(
        f"Feature: "
        f"{dati_fold['numero_feature']}"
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
        f"Previsioni negative: "
        f"{metriche['negative']}"
    )

    print(
        f"Tempo addestramento: "
        f"{tempo_addestramento:.2f} s"
    )

    print(
        f"Tempo previsione: "
        f"{tempo_previsione:.4f} s"
    )


# =========================================================
# 6. CROSS-VALIDATION CONDIVISA
# =========================================================

def valuta_modelli(dati, modelli):
    """Confronta i regressori utilizzando gli stessi fold."""

    # Recupera il training set originale.
    X = dati["X"]
    y = dati["y"]
    vin = dati["vin"]
    mmr = dati["mmr"]

    # AY viene sempre valutata.
    configurazioni = ["AY"]

    # BO viene valutata soltanto quando MMR
    # e' disponibile.
    if mmr is not None:

        configurazioni.append("BO")

    # Prepara le strutture dei risultati.
    risultati = inizializza_risultati(
        modelli,
        configurazioni,
        len(y)
    )

    # Mantiene il protocollo di validazione
    # utilizzato durante il feature engineering.
    validazione = GroupKFold(
        n_splits=NUMERO_FOLD
    )

    # Valuta tutti gli algoritmi negli stessi fold.
    for numero_fold, (
        indici_train,
        indici_val
    ) in enumerate(
        validazione.split(
            X,
            y,
            groups=vin
        ),
        start=1
    ):

        print("\n" + "=" * 95)

        print(
            f"FOLD {numero_fold} DI {NUMERO_FOLD}"
        )

        print("=" * 95)

        # Impedisce la condivisione di uno stesso VIN
        # tra addestramento e validazione.
        assert not set(
            vin[indici_train]
        ).intersection(
            vin[indici_val]
        )

        y_train = y[indici_train]

        y_val = y[indici_val]

        print(
            f"Vendite addestramento: {len(y_train)}"
        )

        print(
            f"Vendite validazione: {len(y_val)}"
        )

        # Recupera MMR soltanto quando disponibile.
        mmr_train = (
            mmr[indici_train]
            if mmr is not None
            else None
        )

        mmr_val = (
            mmr[indici_val]
            if mmr is not None
            else None
        )

        # Esegue il preprocessing una sola volta
        # per ciascun fold.
        #
        # Tutti i regressori utilizzano esattamente
        # le stesse matrici.
        dati_fold = prepara_configurazioni(
            X[indici_train],
            X[indici_val],
            mmr_train,
            mmr_val
        )

        # Valuta separatamente AY e BO.
        for configurazione, matrici in (
            dati_fold.items()
        ):

            for nome_modello, modello in (
                modelli.items()
            ):

                print(
                    f"\n{nome_modello} - "
                    f"{configurazione}"
                )

                print("-" * 75)

                # Addestra il modello sul training
                # e genera le previsioni di validazione.
                (
                    previsioni,
                    tempo_addestramento,
                    tempo_previsione
                ) = addestra_modello(
                    modello,
                    matrici["train"],
                    matrici["val"],
                    y_train
                )

                chiave = (
                    nome_modello,
                    configurazione
                )

                # Conserva le previsioni e le metriche.
                registra_fold(
                    risultati[chiave],
                    numero_fold,
                    indici_val,
                    y_val,
                    previsioni,
                    matrici,
                    tempo_addestramento,
                    tempo_previsione
                )

                del previsioni

        # Libera le matrici prima di preparare
        # il fold successivo.
        del matrici
        del dati_fold

    return risultati


# =========================================================
# 7. METRICHE AGGREGATE OUT-OF-FOLD
# =========================================================

def calcola_riepilogo(risultati, y):
    """Calcola le metriche OOF complessive."""

    riepilogo = {}

    for chiave, risultato in (
        risultati.items()
    ):

        # Verifica che ogni osservazione sia stata
        # validata esattamente una volta.
        assert (
            risultato["copertura"] == 1
        ).all()

        assert len(
            risultato["fold"]
        ) == NUMERO_FOLD

        previsioni = risultato["previsioni"]

        assert np.isfinite(previsioni).all()

        # Calcola le metriche sulle previsioni OOF
        # complessive, non sulla media dei fold.
        metriche = calcola_metriche(
            y,
            previsioni
        )

        fold = risultato["fold"]

        riepilogo[chiave] = {

            **metriche,

            # Deviazione standard del MAE tra i fold.
            "deviazione_mae": float(
                np.std([
                    r["mae"]
                    for r in fold
                ])
            ),

            # Numero medio di caratteristiche.
            "feature_medie": float(
                np.mean([
                    r["numero_feature"]
                    for r in fold
                ])
            ),

            # Tempi complessivi delle operazioni.
            "tempo_preprocessing": sum(
                r["tempo_preprocessing"]
                for r in fold
            ),

            "tempo_addestramento": sum(
                r["tempo_addestramento"]
                for r in fold
            ),

            "tempo_previsione": sum(
                r["tempo_previsione"]
                for r in fold
            ),

            "tempo_totale": sum(
                r["tempo_totale"]
                for r in fold
            )
        }

    return riepilogo


# =========================================================
# 8. VISUALIZZAZIONE DEI RISULTATI
# =========================================================

def mostra_riepilogo(riepilogo):
    """Stampa il confronto complessivo dei regressori."""

    print("\nCONFRONTO COMPLESSIVO DEI REGRESSORI")

    print("-" * 140)

    print(
        f"{'Modello':<25}"
        f"{'Config.':>10}"
        f"{'Feature':>12}"
        f"{'MAE':>13}"
        f"{'RMSE':>13}"
        f"{'R2':>12}"
        f"{'Dev. MAE':>13}"
        f"{'Negative':>12}"
        f"{'Tempo (s)':>14}"
    )

    for (
        nome,
        configurazione
    ), metriche in riepilogo.items():

        print(
            f"{nome:<25}"
            f"{configurazione:>10}"
            f"{metriche['feature_medie']:>12.2f}"
            f"{metriche['mae']:>13.2f}"
            f"{metriche['rmse']:>13.2f}"
            f"{metriche['r2']:>12.6f}"
            f"{metriche['deviazione_mae']:>13.2f}"
            f"{metriche['negative']:>12}"
            f"{metriche['tempo_totale']:>14.2f}"
        )


# =========================================================
# 9. SALVATAGGIO GENERICO DEI FILE CSV
# =========================================================

def salva_csv(percorso, righe):
    """Salva i risultati numerici in formato CSV."""

    assert len(righe) > 0

    # Crea la cartella di destinazione,
    # se non e' ancora presente.
    percorso.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with percorso.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        scrittore = csv.DictWriter(
            file,
            fieldnames=list(
                righe[0].keys()
            )
        )

        scrittore.writeheader()

        scrittore.writerows(righe)

    print(percorso)


# =========================================================
# 10. SALVATAGGIO DELLE VALUTAZIONI
# =========================================================

def salva_valutazioni(
    risultati,
    riepilogo,
    cartella,
    suffisso
):
    """Salva metriche complessive e risultati dei fold."""

    righe_riepilogo = []

    for (
        nome,
        configurazione
    ), metriche in riepilogo.items():

        righe_riepilogo.append({

            "modello": nome,

            "configurazione":
                configurazione,

            **metriche
        })

    # Salva le metriche aggregate.
    salva_csv(
        cartella / f"risultati_{suffisso}.csv",
        righe_riepilogo
    )

    righe_fold = []

    for (
        nome,
        configurazione
    ), risultato in risultati.items():

        for fold in risultato["fold"]:

            righe_fold.append({

                "modello": nome,

                "configurazione":
                    configurazione,

                **fold
            })

    # Salva i risultati dettagliati dei singoli fold.
    salva_csv(
        cartella / f"fold_{suffisso}.csv",
        righe_fold
    )


import csv

from time import perf_counter

from sklearn.ensemble import RandomForestRegressor


# =========================================================
# 1. IMPORTAZIONE DEI MODULI CONDIVISI
# =========================================================

from preprocessing import (
    CARTELLA_PROGETTO,
    NUMERO_FOLD,
    carica_training
)

from valutazione import (
    valuta_modelli,
    calcola_riepilogo,
    mostra_riepilogo,
    salva_valutazioni,
    salva_csv
)


# =========================================================
# 2. PARAMETRI DELL'ESPERIMENTO
# =========================================================

# Numero iniziale di alberi della Random Forest.
N_ESTIMATORS = 50

# Mantiene i vincoli strutturali utilizzati
# nel precedente esperimento con Decision Tree.
MAX_DEPTH = 20

MIN_SAMPLES_SPLIT = 20

MIN_SAMPLES_LEAF = 10

# Considera casualmente una frazione delle
# caratteristiche candidate a ogni suddivisione.
MAX_FEATURES = 0.3

# Utilizza campioni bootstrap con reinserimento.
BOOTSTRAP = True

# Numero di estrazioni bootstrap pari all'80%
# delle osservazioni di training del fold.
MAX_SAMPLES = 0.8

# Limita il parallelismo per contenere
# il consumo di memoria.
N_JOBS = 4

# Garantisce la riproducibilita'.
RANDOM_STATE = 42

# Cartella destinata ai risultati.
CARTELLA_RISULTATI = (
    CARTELLA_PROGETTO / "risultati"
)


# =========================================================
# 3. CREAZIONE DELLA RANDOM FOREST
# =========================================================

def crea_modello():
    """Costruisce il regressore Random Forest."""

    return RandomForestRegressor(

        # Numero di alberi dell'ensemble.
        n_estimators=N_ESTIMATORS,

        # Criterio di suddivisione dei nodi.
        criterion="squared_error",

        # Limita la profondita' degli alberi.
        max_depth=MAX_DEPTH,

        # Controlla la dimensione minima dei nodi.
        min_samples_split=MIN_SAMPLES_SPLIT,

        # Controlla la dimensione minima delle foglie.
        min_samples_leaf=MIN_SAMPLES_LEAF,

        # Introduce casualita' nella selezione
        # delle caratteristiche candidate.
        max_features=MAX_FEATURES,

        # Introduce casualita' nel campionamento
        # delle osservazioni di addestramento.
        bootstrap=BOOTSTRAP,

        max_samples=MAX_SAMPLES,

        # Addestra piu' alberi in parallelo.
        n_jobs=N_JOBS,

        # Mantiene un seme casuale fisso.
        random_state=RANDOM_STATE,

        # Non utilizza la valutazione out-of-bag:
        # manteniamo la GroupKFold per VIN.
        oob_score=False
    )


# =========================================================
# 4. CARICAMENTO DEI RISULTATI PRECEDENTI
# =========================================================

def carica_riferimenti():
    """Recupera le metriche dei modelli gia' valutati."""

    # Legge i risultati effettivamente salvati nei CSV,
    # evitando di utilizzare valori arrotondati.
    file_riferimenti = {

        "Linear Regression":
            "risultati_regressione_riferimento.csv",

        "Ridge Regression":
            "risultati_regressione_ridge.csv",

        "Decision Tree":
            "risultati_regressione_albero.csv"
    }

    riferimenti = {}

    for nome_modello, nome_file in (
        file_riferimenti.items()
    ):

        percorso = (
            CARTELLA_RISULTATI / nome_file
        )

        # Apre il CSV senza modificare
        # i risultati degli esperimenti precedenti.
        with percorso.open(
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            lettore = csv.DictReader(file)

            for riga in lettore:

                configurazione = (
                    riga["configurazione"]
                )

                chiave = (
                    nome_modello,
                    configurazione
                )

                # Impedisce la presenza di duplicati.
                assert chiave not in riferimenti

                assert riga["modello"] == nome_modello

                riferimenti[chiave] = {

                    "mae":
                        float(riga["mae"]),

                    "rmse":
                        float(riga["rmse"]),

                    "r2":
                        float(riga["r2"]),

                    "negative":
                        int(riga["negative"]),

                    "feature_medie":
                        float(riga["feature_medie"]),

                    "deviazione_mae":
                        float(riga["deviazione_mae"]),

                    "tempo_totale":
                        float(riga["tempo_totale"])
                }

    # Verifica che siano presenti entrambe
    # le configurazioni di tutti e tre i modelli.
    chiavi_attese = {
        (nome, configurazione)
        for nome in file_riferimenti
        for configurazione in ["AY", "BO"]
    }

    assert set(riferimenti) == chiavi_attese

    print(
        "\nRisultati precedenti caricati:",
        len(riferimenti)
    )

    return riferimenti


# =========================================================
# 5. CONFRONTO CON I MODELLI PRECEDENTI
# =========================================================

def confronta_riferimenti(
    riepilogo,
    riferimenti
):
    """Confronta Random Forest con gli altri regressori."""

    righe_confronto = []

    for configurazione in ["AY", "BO"]:

        # Recupera le metriche della Random Forest.
        foresta = riepilogo[
            ("Random Forest", configurazione)
        ]

        print(
            f"\nCONFRONTO CONFIGURAZIONE "
            f"{configurazione}"
        )

        print("=" * 100)

        # Con target positivi, tutte le previsioni
        # devono essere non negative per costruzione.
        assert foresta["negative"] == 0

        for (
            nome_modello,
            config_riferimento
        ), riferimento in riferimenti.items():

            # Confronta soltanto configurazioni
            # che utilizzano le stesse caratteristiche.
            if config_riferimento != configurazione:

                continue

            # Verifica la dimensionalita'.
            assert abs(
                foresta["feature_medie"]
                - riferimento["feature_medie"]
            ) <= 0.01

            # Calcola le riduzioni degli errori.
            # Valori positivi indicano miglioramenti.
            riduzione_mae = (
                riferimento["mae"]
                - foresta["mae"]
            )

            riduzione_rmse = (
                riferimento["rmse"]
                - foresta["rmse"]
            )

            riduzione_mae_percentuale = (
                riduzione_mae
                / riferimento["mae"] * 100
            )

            riduzione_rmse_percentuale = (
                riduzione_rmse
                / riferimento["rmse"] * 100
            )

            delta_r2 = (
                foresta["r2"]
                - riferimento["r2"]
            )

            riduzione_negative = (
                riferimento["negative"]
                - foresta["negative"]
            )

            # Calcola il costo computazionale relativo.
            # Valori superiori a uno indicano che
            # Random Forest richiede piu' tempo.
            rapporto_tempi = (
                foresta["tempo_totale"]
                / riferimento["tempo_totale"]
            )

            print(
                f"\nRiferimento: {nome_modello}"
            )

            print("-" * 75)

            print(
                f"MAE riferimento: "
                f"{riferimento['mae']:.2f} USD"
            )

            print(
                f"MAE Random Forest: "
                f"{foresta['mae']:.2f} USD"
            )

            print(
                f"Riduzione MAE: "
                f"{riduzione_mae:+.2f} USD"
            )

            print(
                f"Riduzione MAE percentuale: "
                f"{riduzione_mae_percentuale:+.4f}%"
            )

            print(
                f"Riduzione RMSE: "
                f"{riduzione_rmse:+.2f} USD"
            )

            print(
                f"Variazione R2: "
                f"{delta_r2:+.6f}"
            )

            print(
                f"Riduzione previsioni negative: "
                f"{riduzione_negative:+d}"
            )

            print(
                f"Rapporto tempi: "
                f"{rapporto_tempi:.2f}x"
            )

            # Conserva i risultati del confronto.
            righe_confronto.append({

                "configurazione": configurazione,

                "modello_riferimento": nome_modello,

                "n_estimators": N_ESTIMATORS,

                "max_depth": MAX_DEPTH,

                "min_samples_split":
                    MIN_SAMPLES_SPLIT,

                "min_samples_leaf":
                    MIN_SAMPLES_LEAF,

                "max_features": MAX_FEATURES,

                "bootstrap": BOOTSTRAP,

                "max_samples": MAX_SAMPLES,

                "n_jobs": N_JOBS,

                "random_state": RANDOM_STATE,

                "mae_riferimento":
                    riferimento["mae"],

                "mae_random_forest":
                    foresta["mae"],

                "riduzione_mae":
                    riduzione_mae,

                "riduzione_mae_percentuale":
                    riduzione_mae_percentuale,

                "rmse_riferimento":
                    riferimento["rmse"],

                "rmse_random_forest":
                    foresta["rmse"],

                "riduzione_rmse":
                    riduzione_rmse,

                "riduzione_rmse_percentuale":
                    riduzione_rmse_percentuale,

                "r2_riferimento":
                    riferimento["r2"],

                "r2_random_forest":
                    foresta["r2"],

                "delta_r2": delta_r2,

                "negative_riferimento":
                    riferimento["negative"],

                "negative_random_forest":
                    foresta["negative"],

                "riduzione_negative":
                    riduzione_negative,

                "tempo_riferimento":
                    riferimento["tempo_totale"],

                "tempo_random_forest":
                    foresta["tempo_totale"],

                "rapporto_tempi":
                    rapporto_tempi
            })

    return righe_confronto


# =========================================================
# 6. FUNZIONE PRINCIPALE
# =========================================================

def main():

    print("\nMACHINE LEARNING")
    print("RANDOM FOREST REGRESSOR")
    print("=" * 95)

    # Recupera i risultati precedenti prima
    # di iniziare gli addestramenti.
    riferimenti = carica_riferimenti()

    # Recupera esclusivamente le osservazioni
    # appartenenti al training set.
    dati = carica_training(
        includi_mmr=True
    )

    # Definisce l'algoritmo da valutare.
    modelli = {
        "Random Forest": crea_modello()
    }

    print("\nPARAMETRI DELL'ESPERIMENTO")
    print("-" * 75)

    print(
        f"Vendite training: "
        f"{len(dati['y'])}"
    )

    print(f"Numero fold: {NUMERO_FOLD}")

    print("Configurazioni: AY e BO")

    print(f"Numero alberi: {N_ESTIMATORS}")

    print(f"Profondita' massima: {MAX_DEPTH}")

    print(f"Min samples split: {MIN_SAMPLES_SPLIT}")

    print(f"Min samples leaf: {MIN_SAMPLES_LEAF}")

    print(f"Max features: {MAX_FEATURES}")

    print(f"Bootstrap: {BOOTSTRAP}")

    print(f"Max samples: {MAX_SAMPLES}")

    print(f"N jobs: {N_JOBS}")

    print(f"Random state: {RANDOM_STATE}")

    print("\nPARAMETRI COMPLETI DEL MODELLO")

    print(
        modelli["Random Forest"].get_params()
    )

    # =====================================================
    # 7. CROSS-VALIDATION
    # =====================================================

    inizio = perf_counter()

    # Riutilizza la stessa GroupKFold per VIN
    # utilizzata negli esperimenti precedenti.
    risultati = valuta_modelli(
        dati,
        modelli
    )

    tempo_effettivo = (
        perf_counter() - inizio
    )

    # Calcola le metriche aggregate OOF.
    riepilogo = calcola_riepilogo(
        risultati,
        dati["y"]
    )

    mostra_riepilogo(riepilogo)

    # Verifica che tutte le previsioni
    # siano strettamente positive.
    for risultato in risultati.values():

        assert (
            risultato["previsioni"] > 0
        ).all()

    print(
        "\nControllo di positivita' "
        "delle previsioni superato."
    )

    # =====================================================
    # 8. CONFRONTO DEI REGRESSORI
    # =====================================================

    righe_confronto = confronta_riferimenti(
        riepilogo,
        riferimenti
    )

    # =====================================================
    # 9. SALVATAGGIO DEI RISULTATI
    # =====================================================

    print("\nSALVATAGGIO DEI RISULTATI")

    # Salva i risultati aggregati
    # e quelli dei singoli fold.
    salva_valutazioni(
        risultati,
        riepilogo,
        CARTELLA_RISULTATI,
        "regressione_random_forest"
    )

    # Salva il confronto con tutti i regressori
    # precedentemente valutati.
    salva_csv(
        CARTELLA_RISULTATI
        / "confronto_random_forest.csv",
        righe_confronto
    )

    # =====================================================
    # 10. RIEPILOGO FINALE
    # =====================================================

    numero_modelli = (
        len(risultati) * NUMERO_FOLD
    )

    print("\nRIEPILOGO FINALE")
    print("=" * 95)

    print("Algoritmi valutati:", len(modelli))

    print("Configurazioni:", len(risultati))

    print(
        "Modelli Random Forest addestrati:",
        numero_modelli
    )

    print(
        "Alberi complessivamente addestrati:",
        numero_modelli * N_ESTIMATORS
    )

    print(
        "Operazioni complete di preprocessing:",
        NUMERO_FOLD
    )

    print(
        "Previsioni OOF complessive:",
        len(risultati) * len(dati["y"])
    )

    print(
        f"Tempo effettivo delle valutazioni: "
        f"{tempo_effettivo:.2f} secondi"
    )

    print(
        "\nIperparametri non ancora ottimizzati."
    )

    print(
        "Tutte le previsioni sono positive."
    )

    print(
        "Nessuna correzione artificiale "
        "delle previsioni."
    )

    print(
        "Il test set non e' stato utilizzato."
    )

    print(
        "Il dataset originale non e' stato modificato."
    )


# Avvia l'esperimento soltanto quando
# lo script viene eseguito direttamente.
if __name__ == "__main__":
    main()

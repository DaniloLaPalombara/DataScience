
import csv

from time import perf_counter

from sklearn.ensemble import GradientBoostingRegressor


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

# Recupera i risultati dei primi tre regressori.
from regressione_random_forest import (
    carica_riferimenti
)


# =========================================================
# 2. PARAMETRI DELL'ESPERIMENTO
# =========================================================

# Numero di stadi sequenziali del boosting.
N_ESTIMATORS = 50

# Intensita' del contributo di ogni nuovo albero.
LEARNING_RATE = 0.1

# Utilizza alberi relativamente poco profondi
# per contenere il costo computazionale.
MAX_DEPTH = 4

MIN_SAMPLES_SPLIT = 20

MIN_SAMPLES_LEAF = 10

# Utilizza il 50% delle osservazioni
# per addestrare ciascun albero.
SUBSAMPLE = 0.5

# Frazione delle caratteristiche candidate
# durante la ricerca delle suddivisioni.
MAX_FEATURES = 0.3

# Garantisce la riproducibilita'.
RANDOM_STATE = 42

CARTELLA_RISULTATI = (
    CARTELLA_PROGETTO / "risultati"
)


# =========================================================
# 3. CREAZIONE DEL GRADIENT BOOSTING
# =========================================================

def crea_modello():
    """Costruisce il regressore Gradient Boosting."""

    return GradientBoostingRegressor(

        # Utilizza la funzione di perdita quadratica.
        loss="squared_error",

        # Numero di alberi sequenziali.
        n_estimators=N_ESTIMATORS,

        # Peso del contributo dei nuovi alberi.
        learning_rate=LEARNING_RATE,

        # Controlla la complessita' dei singoli alberi.
        max_depth=MAX_DEPTH,

        min_samples_split=MIN_SAMPLES_SPLIT,

        min_samples_leaf=MIN_SAMPLES_LEAF,

        # Introduce un campionamento casuale
        # delle osservazioni di addestramento.
        subsample=SUBSAMPLE,

        # Limita le caratteristiche candidate.
        max_features=MAX_FEATURES,

        random_state=RANDOM_STATE,

        # Mostra l'avanzamento degli addestramenti
        # per evitare lunghi periodi senza output.
        verbose=1,

        # Non utilizza una validazione interna
        # aggiuntiva per l'early stopping.
        n_iter_no_change=None
    )


# =========================================================
# 4. RECUPERO DI TUTTI I RIFERIMENTI
# =========================================================

def carica_tutti_riferimenti():
    """Recupera le metriche dei quattro regressori."""

    # Carica Linear Regression, Ridge e Decision Tree.
    riferimenti = carica_riferimenti()

    # Aggiunge i risultati della Random Forest.
    percorso = (
        CARTELLA_RISULTATI
        / "risultati_regressione_random_forest.csv"
    )

    with percorso.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        lettore = csv.DictReader(file)

        for riga in lettore:

            assert riga["modello"] == "Random Forest"

            chiave = (
                riga["modello"],
                riga["configurazione"]
            )

            assert chiave not in riferimenti

            riferimenti[chiave] = {

                "mae": float(riga["mae"]),

                "rmse": float(riga["rmse"]),

                "r2": float(riga["r2"]),

                "negative": int(riga["negative"]),

                "feature_medie":
                    float(riga["feature_medie"]),

                "deviazione_mae":
                    float(riga["deviazione_mae"]),

                "tempo_totale":
                    float(riga["tempo_totale"])
            }

    # Verifica che siano presenti tutti i riferimenti.
    chiavi_attese = {
        (nome, configurazione)
        for nome in [
            "Linear Regression",
            "Ridge Regression",
            "Decision Tree",
            "Random Forest"
        ]
        for configurazione in ["AY", "BO"]
    }

    assert set(riferimenti) == chiavi_attese

    print(
        "\nRiferimenti complessivi:",
        len(riferimenti)
    )

    return riferimenti


# =========================================================
# 5. CONFRONTO CON I MODELLI PRECEDENTI
# =========================================================

def confronta_riferimenti(riepilogo, riferimenti):
    """Confronta Gradient Boosting con gli altri modelli."""

    righe_confronto = []

    for configurazione in ["AY", "BO"]:

        boosting = riepilogo[
            ("Gradient Boosting", configurazione)
        ]

        print(
            f"\nCONFRONTO CONFIGURAZIONE "
            f"{configurazione}"
        )

        print("=" * 95)

        for (
            nome,
            config_riferimento
        ), riferimento in riferimenti.items():

            # Confronta soltanto modelli appartenenti
            # alla stessa configurazione.
            if config_riferimento != configurazione:

                continue

            # Verifica la coerenza del preprocessing.
            assert abs(
                boosting["feature_medie"]
                - riferimento["feature_medie"]
            ) <= 0.01

            # Calcola le riduzioni degli errori.
            # Valori positivi indicano miglioramenti.
            riduzione_mae = (
                riferimento["mae"]
                - boosting["mae"]
            )

            riduzione_rmse = (
                riferimento["rmse"]
                - boosting["rmse"]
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
                boosting["r2"]
                - riferimento["r2"]
            )

            riduzione_negative = (
                riferimento["negative"]
                - boosting["negative"]
            )

            rapporto_tempi = (
                boosting["tempo_totale"]
                / riferimento["tempo_totale"]
            )

            print(f"\nRiferimento: {nome}")

            print("-" * 75)

            print(
                f"MAE riferimento: "
                f"{riferimento['mae']:.2f} USD"
            )

            print(
                f"MAE Gradient Boosting: "
                f"{boosting['mae']:.2f} USD"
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
                f"Variazione R2: {delta_r2:+.6f}"
            )

            print(
                f"Riduzione previsioni negative: "
                f"{riduzione_negative:+d}"
            )

            print(
                f"Rapporto tempi: "
                f"{rapporto_tempi:.2f}x"
            )

            # Conserva metriche e parametri utilizzati.
            righe_confronto.append({

                "configurazione": configurazione,

                "modello_riferimento": nome,

                "n_estimators": N_ESTIMATORS,

                "learning_rate": LEARNING_RATE,

                "max_depth": MAX_DEPTH,

                "min_samples_split":
                    MIN_SAMPLES_SPLIT,

                "min_samples_leaf":
                    MIN_SAMPLES_LEAF,

                "subsample": SUBSAMPLE,

                "max_features": MAX_FEATURES,

                "random_state": RANDOM_STATE,

                "mae_riferimento":
                    riferimento["mae"],

                "mae_gradient_boosting":
                    boosting["mae"],

                "riduzione_mae":
                    riduzione_mae,

                "riduzione_mae_percentuale":
                    riduzione_mae_percentuale,

                "rmse_riferimento":
                    riferimento["rmse"],

                "rmse_gradient_boosting":
                    boosting["rmse"],

                "riduzione_rmse":
                    riduzione_rmse,

                "riduzione_rmse_percentuale":
                    riduzione_rmse_percentuale,

                "r2_riferimento":
                    riferimento["r2"],

                "r2_gradient_boosting":
                    boosting["r2"],

                "delta_r2": delta_r2,

                "negative_riferimento":
                    riferimento["negative"],

                "negative_gradient_boosting":
                    boosting["negative"],

                "riduzione_negative":
                    riduzione_negative,

                "tempo_riferimento":
                    riferimento["tempo_totale"],

                "tempo_gradient_boosting":
                    boosting["tempo_totale"],

                "rapporto_tempi":
                    rapporto_tempi
            })

    return righe_confronto


# =========================================================
# 6. FUNZIONE PRINCIPALE
# =========================================================

def main():

    print("\nMACHINE LEARNING")
    print("GRADIENT BOOSTING REGRESSOR")
    print("=" * 95)

    # Recupera i risultati precedenti.
    riferimenti = carica_tutti_riferimenti()

    # Carica esclusivamente il training set
    # utilizzato negli esperimenti precedenti.
    dati = carica_training(
        includi_mmr=True
    )

    modelli = {
        "Gradient Boosting": crea_modello()
    }

    print("\nPARAMETRI DELL'ESPERIMENTO")
    print("-" * 75)

    print(
        f"Vendite training: {len(dati['y'])}"
    )

    print(f"Numero fold: {NUMERO_FOLD}")

    print("Configurazioni: AY e BO")

    print("\nPARAMETRI COMPLETI DEL MODELLO")

    print(
        modelli["Gradient Boosting"].get_params()
    )


    # =====================================================
    # 7. CROSS-VALIDATION
    # =====================================================

    inizio = perf_counter()

    # Utilizza lo stesso protocollo di validazione
    # per gruppi di VIN degli altri regressori.
    risultati = valuta_modelli(
        dati,
        modelli
    )

    tempo_effettivo = (
        perf_counter() - inizio
    )

    # Calcola le metriche sulle previsioni OOF.
    riepilogo = calcola_riepilogo(
        risultati,
        dati["y"]
    )

    mostra_riepilogo(riepilogo)


    # =====================================================
    # 8. CONFRONTO CON I RIFERIMENTI
    # =====================================================

    # Non imponiamo la positivita' delle previsioni:
    # Gradient Boosting puo' produrre prezzi negativi.
    righe_confronto = confronta_riferimenti(
        riepilogo,
        riferimenti
    )


    # =====================================================
    # 9. SALVATAGGIO DEI RISULTATI
    # =====================================================

    print("\nSALVATAGGIO DEI RISULTATI")

    salva_valutazioni(
        risultati,
        riepilogo,
        CARTELLA_RISULTATI,
        "regressione_gradient_boosting"
    )

    salva_csv(
        CARTELLA_RISULTATI
        / "confronto_gradient_boosting.csv",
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
        "Modelli addestrati:",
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
        "Nessuna correzione delle "
        "previsioni negative."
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

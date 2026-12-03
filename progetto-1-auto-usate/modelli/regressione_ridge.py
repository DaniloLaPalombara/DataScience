
from time import perf_counter

from sklearn.linear_model import Ridge


# =========================================================
# 1. IMPORTAZIONE DEI MODULI CONDIVISI
# =========================================================

# Recupera il preprocessing gia' verificato.
from preprocessing import (
    CARTELLA_PROGETTO,
    NUMERO_FOLD,
    carica_training
)

# Recupera le funzioni condivise di valutazione.
from valutazione import (
    valuta_modelli,
    calcola_riepilogo,
    mostra_riepilogo,
    salva_valutazioni
)

# Recupera le metriche storiche della regressione
# lineare senza ripetere gli addestramenti.
from confronto_regressori import RIFERIMENTI


# =========================================================
# 2. PARAMETRI DELL'ESPERIMENTO
# =========================================================

# Intensita' iniziale della regolarizzazione.
ALPHA = 1.0

# Solutore iterativo compatibile con matrici sparse.
SOLVER = "lsqr"

# Tolleranza numerica del solutore.
TOLLERANZA = 1e-6

# Numero massimo di iterazioni.
MAX_ITER = 10000

# Cartella destinata ai risultati numerici.
CARTELLA_RISULTATI = (
    CARTELLA_PROGETTO / "risultati"
)


# =========================================================
# 3. CREAZIONE DEL MODELLO RIDGE
# =========================================================

def crea_modello():
    """Costruisce il regressore Ridge."""

    return Ridge(

        # Intensita' della penalizzazione L2.
        alpha=ALPHA,

        # Mantiene l'intercetta del modello.
        fit_intercept=True,

        # Evita la conversione delle matrici
        # complete in rappresentazione densa.
        solver=SOLVER,

        # Impostazioni di convergenza numerica.
        tol=TOLLERANZA,
        max_iter=MAX_ITER
    )


# =========================================================
# 4. CONFRONTO CON LA REGRESSIONE LINEARE
# =========================================================

def confronta_riferimenti(riepilogo):
    """Confronta Ridge con i risultati lineari storici."""

    print("\nCONFRONTO CON LA REGRESSIONE LINEARE")
    print("=" * 95)

    righe_confronto = []

    for configurazione, riferimento in (
        RIFERIMENTI.items()
    ):

        # Recupera le metriche ottenute da Ridge.
        ridge = riepilogo[
            ("Ridge Regression", configurazione)
        ]

        # Calcola le riduzioni degli errori.
        # Valori positivi indicano un miglioramento.
        riduzione_mae = (
            riferimento["mae"] - ridge["mae"]
        )

        riduzione_rmse = (
            riferimento["rmse"] - ridge["rmse"]
        )

        riduzione_mae_percentuale = (
            riduzione_mae
            / riferimento["mae"] * 100
        )

        riduzione_rmse_percentuale = (
            riduzione_rmse
            / riferimento["rmse"] * 100
        )

        # Calcola la variazione del coefficiente R2.
        delta_r2 = (
            ridge["r2"] - riferimento["r2"]
        )

        # Calcola la riduzione delle previsioni negative.
        riduzione_negative = (
            riferimento["negative"]
            - ridge["negative"]
        )

        # Verifica che il numero medio di feature
        # sia rimasto invariato.
        assert abs(
            ridge["feature_medie"]
            - riferimento["feature_medie"]
        ) <= 0.01

        print(
            f"\nCONFIGURAZIONE {configurazione}"
        )

        print("-" * 95)

        print(
            f"{'Metrica':<25}"
            f"{'Lineare':>18}"
            f"{'Ridge':>18}"
        )

        for metrica in [
            "mae",
            "rmse",
            "r2",
            "negative",
            "feature_medie"
        ]:

            print(
                f"{metrica:<25}"
                f"{riferimento[metrica]:>18.6f}"
                f"{ridge[metrica]:>18.6f}"
            )

        print(
            f"\nRiduzione MAE: "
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
            f"Riduzione RMSE percentuale: "
            f"{riduzione_rmse_percentuale:+.4f}%"
        )

        print(
            f"Variazione R2: {delta_r2:+.6f}"
        )

        print(
            f"Riduzione previsioni negative: "
            f"{riduzione_negative:+d}"
        )

        # Conserva i risultati del confronto.
        righe_confronto.append({

            "configurazione": configurazione,

            "alpha": ALPHA,

            "mae_lineare": riferimento["mae"],

            "mae_ridge": ridge["mae"],

            "riduzione_mae": riduzione_mae,

            "riduzione_mae_percentuale":
                riduzione_mae_percentuale,

            "rmse_lineare": riferimento["rmse"],

            "rmse_ridge": ridge["rmse"],

            "riduzione_rmse": riduzione_rmse,

            "riduzione_rmse_percentuale":
                riduzione_rmse_percentuale,

            "r2_lineare": riferimento["r2"],

            "r2_ridge": ridge["r2"],

            "delta_r2": delta_r2,

            "negative_lineare":
                riferimento["negative"],

            "negative_ridge":
                ridge["negative"],

            "riduzione_negative":
                riduzione_negative
        })

    return righe_confronto


# =========================================================
# 5. FUNZIONE PRINCIPALE
# =========================================================

def main():

    print("\nMACHINE LEARNING")
    print("REGRESSIONE RIDGE")
    print("=" * 95)

    # Recupera esclusivamente le osservazioni
    # appartenenti al training set.
    dati = carica_training(
        includi_mmr=True
    )

    # Definisce l'algoritmo da valutare.
    modelli = {
        "Ridge Regression": crea_modello()
    }

    print("\nPARAMETRI DELL'ESPERIMENTO")
    print("-" * 75)

    print(
        f"Vendite training: {len(dati['y'])}"
    )

    print(f"Numero fold: {NUMERO_FOLD}")

    print("Configurazioni: AY e BO")

    print(f"Alpha: {ALPHA}")

    print(f"Solver: {SOLVER}")

    print(f"Tolleranza: {TOLLERANZA:.0e}")

    print(f"Max iterazioni: {MAX_ITER}")

    print("\nPARAMETRI DEL MODELLO")

    print(
        modelli["Ridge Regression"].get_params()
    )

    # =====================================================
    # 6. CROSS-VALIDATION
    # =====================================================

    inizio = perf_counter()

    # Riutilizza la stessa cross-validation
    # della regressione lineare.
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

    # Mostra i risultati aggregati.
    mostra_riepilogo(riepilogo)

    # =====================================================
    # 7. CONFRONTO CON IL RIFERIMENTO
    # =====================================================

    righe_confronto = confronta_riferimenti(
        riepilogo
    )

    # =====================================================
    # 8. SALVATAGGIO DEI RISULTATI
    # =====================================================

    print("\nSALVATAGGIO DEI RISULTATI")

    # Salva i risultati complessivi
    # e quelli dei singoli fold.
    salva_valutazioni(
        risultati,
        riepilogo,
        CARTELLA_RISULTATI,
        "regressione_ridge"
    )

    # Recupera la funzione generica
    # di salvataggio dei CSV.
    from valutazione import salva_csv

    # Salva il confronto con la regressione lineare.
    salva_csv(
        CARTELLA_RISULTATI
        / "confronto_lineare_ridge.csv",
        righe_confronto
    )

    # =====================================================
    # 9. RIEPILOGO FINALE
    # =====================================================

    print("\nRIEPILOGO FINALE")
    print("=" * 95)

    print("Algoritmi valutati:", len(modelli))

    print("Configurazioni:", len(risultati))

    print(
        "Modelli addestrati:",
        len(risultati) * NUMERO_FOLD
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
        "\nAlpha non ancora ottimizzato."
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

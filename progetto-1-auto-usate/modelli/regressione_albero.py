
from time import perf_counter

from sklearn.tree import DecisionTreeRegressor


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
    salva_valutazioni,
    salva_csv
)

# Recupera le metriche della regressione lineare.
from confronto_regressori import RIFERIMENTI


# =========================================================
# 2. PARAMETRI DELL'ESPERIMENTO
# =========================================================

# Definisce il criterio di suddivisione dei nodi.
CRITERIO = "squared_error"

# Limita la profondita' massima dell'albero.
PROFONDITA_MASSIMA = 20

# Numero minimo di osservazioni necessario
# per tentare la suddivisione di un nodo.
MIN_CAMPIONI_SPLIT = 20

# Numero minimo di osservazioni in ogni foglia.
MIN_CAMPIONI_FOGLIA = 10

# Mantiene la riproducibilita' dell'esperimento.
RANDOM_STATE = 42

# Individua la cartella dei risultati.
CARTELLA_RISULTATI = (
    CARTELLA_PROGETTO / "risultati"
)


# =========================================================
# 3. CREAZIONE DEL DECISION TREE
# =========================================================

def crea_modello():
    """Costruisce il regressore ad albero decisionale."""

    return DecisionTreeRegressor(

        # Utilizza la riduzione dell'errore quadratico.
        criterion=CRITERIO,

        # Cerca la migliore suddivisione disponibile.
        splitter="best",

        # Limita la complessita' dell'albero.
        max_depth=PROFONDITA_MASSIMA,

        # Impedisce la suddivisione di nodi troppo piccoli.
        min_samples_split=MIN_CAMPIONI_SPLIT,

        # Garantisce una numerosita' minima delle foglie.
        min_samples_leaf=MIN_CAMPIONI_FOGLIA,

        # Considera tutte le caratteristiche disponibili.
        max_features=None,

        # Non introduce ancora una potatura aggiuntiva.
        ccp_alpha=0.0,

        # Mantiene la riproducibilita'.
        random_state=RANDOM_STATE
    )


# =========================================================
# 4. CONFRONTO CON LA REGRESSIONE LINEARE
# =========================================================

def confronta_riferimenti(riepilogo):
    """Confronta l'albero con la regressione lineare."""

    print("\nCONFRONTO CON LA REGRESSIONE LINEARE")
    print("=" * 95)

    righe_confronto = []

    for configurazione, riferimento in (
        RIFERIMENTI.items()
    ):

        # Recupera le metriche del Decision Tree.
        albero = riepilogo[
            ("Decision Tree", configurazione)
        ]

        # Calcola le riduzioni degli errori.
        #
        # Valori positivi indicano un miglioramento.
        riduzione_mae = (
            riferimento["mae"]
            - albero["mae"]
        )

        riduzione_rmse = (
            riferimento["rmse"]
            - albero["rmse"]
        )

        riduzione_mae_percentuale = (
            riduzione_mae
            / riferimento["mae"]
            * 100
        )

        riduzione_rmse_percentuale = (
            riduzione_rmse
            / riferimento["rmse"]
            * 100
        )

        # Calcola la variazione del coefficiente R2.
        delta_r2 = (
            albero["r2"]
            - riferimento["r2"]
        )

        # Calcola la riduzione dei prezzi previsti negativi.
        riduzione_negative = (
            riferimento["negative"]
            - albero["negative"]
        )

        # Verifica che il numero medio delle feature
        # coincida con quello della regressione lineare.
        assert abs(
            albero["feature_medie"]
            - riferimento["feature_medie"]
        ) <= 0.01

        # Le foglie contengono medie di prezzi positivi.
        # Non devono quindi esistere previsioni negative.
        assert albero["negative"] == 0

        print(
            f"\nCONFIGURAZIONE {configurazione}"
        )

        print("-" * 95)

        print(
            f"{'Metrica':<25}"
            f"{'Lineare':>18}"
            f"{'Decision Tree':>18}"
        )

        # Mostra le principali metriche del confronto.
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
                f"{albero[metrica]:>18.6f}"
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

            "max_depth": PROFONDITA_MASSIMA,

            "min_samples_split":
                MIN_CAMPIONI_SPLIT,

            "min_samples_leaf":
                MIN_CAMPIONI_FOGLIA,

            "mae_lineare": riferimento["mae"],

            "mae_albero": albero["mae"],

            "riduzione_mae": riduzione_mae,

            "riduzione_mae_percentuale":
                riduzione_mae_percentuale,

            "rmse_lineare": riferimento["rmse"],

            "rmse_albero": albero["rmse"],

            "riduzione_rmse": riduzione_rmse,

            "riduzione_rmse_percentuale":
                riduzione_rmse_percentuale,

            "r2_lineare": riferimento["r2"],

            "r2_albero": albero["r2"],

            "delta_r2": delta_r2,

            "negative_lineare":
                riferimento["negative"],

            "negative_albero":
                albero["negative"],

            "riduzione_negative":
                riduzione_negative
        })

    return righe_confronto


# =========================================================
# 5. FUNZIONE PRINCIPALE
# =========================================================

def main():

    print("\nMACHINE LEARNING")
    print("DECISION TREE REGRESSOR")
    print("=" * 95)

    # Recupera esclusivamente le osservazioni
    # appartenenti al training set.
    dati = carica_training(
        includi_mmr=True
    )

    # Costruisce l'algoritmo da valutare.
    modelli = {
        "Decision Tree": crea_modello()
    }

    print("\nPARAMETRI DELL'ESPERIMENTO")
    print("-" * 75)

    print(
        f"Vendite training: {len(dati['y'])}"
    )

    print(
        f"Numero fold: {NUMERO_FOLD}"
    )

    print("Configurazioni: AY e BO")

    print(
        f"Criterio: {CRITERIO}"
    )

    print(
        f"Profondita' massima: "
        f"{PROFONDITA_MASSIMA}"
    )

    print(
        f"Minimo campioni per split: "
        f"{MIN_CAMPIONI_SPLIT}"
    )

    print(
        f"Minimo campioni per foglia: "
        f"{MIN_CAMPIONI_FOGLIA}"
    )

    print(
        f"Random state: {RANDOM_STATE}"
    )

    print("\nPARAMETRI DEL MODELLO")

    print(
        modelli["Decision Tree"].get_params()
    )


    # =====================================================
    # 6. CROSS-VALIDATION
    # =====================================================

    inizio = perf_counter()

    # Riutilizza la stessa cross-validation
    # utilizzata per Linear Regression e Ridge.
    #
    # Ogni algoritmo riceve le matrici sparse
    # delle configurazioni AY e BO.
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
    mostra_riepilogo(
        riepilogo
    )


    # =====================================================
    # 7. CONFRONTO CON IL RIFERIMENTO
    # =====================================================

    righe_confronto = confronta_riferimenti(
        riepilogo
    )

    # Verifica che tutte le previsioni siano positive.
    #
    # Il controllo viene effettuato sulle previsioni
    # originali, senza applicare clipping.
    for chiave, risultato in risultati.items():

        assert (
            risultato["previsioni"] > 0
        ).all(), (
            f"Previsioni non positive per {chiave}."
        )

    print(
        "\nControllo di positivita' "
        "delle previsioni superato."
    )


    # =====================================================
    # 8. SALVATAGGIO DEI RISULTATI
    # =====================================================

    print("\nSALVATAGGIO DEI RISULTATI")

    # Salva le metriche complessive e quelle
    # dei singoli fold.
    salva_valutazioni(
        risultati,
        riepilogo,
        CARTELLA_RISULTATI,
        "regressione_albero"
    )

    # Salva il confronto con la regressione lineare.
    salva_csv(
        CARTELLA_RISULTATI
        / "confronto_lineare_albero.csv",
        righe_confronto
    )


    # =====================================================
    # 9. RIEPILOGO FINALE
    # =====================================================

    print("\nRIEPILOGO FINALE")
    print("=" * 95)

    print(
        "Algoritmi valutati:",
        len(modelli)
    )

    print(
        "Configurazioni:",
        len(risultati)
    )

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

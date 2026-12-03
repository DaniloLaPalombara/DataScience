
from time import perf_counter

import numpy as np

from sklearn.linear_model import LinearRegression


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
    salva_valutazioni
)


# =========================================================
# 2. CONFIGURAZIONE DELL'ESPERIMENTO
# =========================================================

# Mantiene la tolleranza numerica selezionata
# durante il feature engineering.
TOLLERANZA = 1e-6

# Mantiene un seme comune per i futuri algoritmi
# che prevedono componenti casuali.
RANDOM_STATE = 42

# Definisce la cartella dei risultati.
CARTELLA_RISULTATI = (
    CARTELLA_PROGETTO
    / "risultati"
)

# Conserva i risultati precedentemente ottenuti
# nell'esperimento di valutazione MMR.
RIFERIMENTI = {

    "AY": {
        "mae": 1891.42,
        "rmse": 3036.74,
        "r2": 0.902743,
        "feature_medie": 3543.2,
        "negative": 11172
    },

    "BO": {
        "mae": 967.77,
        "rmse": 1531.95,
        "r2": 0.975249,
        "feature_medie": 3544.2,
        "negative": 1636
    }
}


# =========================================================
# 3. DEFINIZIONE DEGLI ALGORITMI
# =========================================================

def crea_modelli():
    """Definisce gli algoritmi da confrontare."""

    # In questa prima esecuzione viene utilizzata
    # esclusivamente la regressione lineare.
    #
    # I prossimi algoritmi verranno aggiunti
    # progressivamente a questo dizionario.
    modelli = {

        "Linear Regression": LinearRegression(
            tol=TOLLERANZA
        )
    }

    return modelli


# =========================================================
# 4. CONTROLLO DI RIPRODUCIBILITA'
# =========================================================

def verifica_riproducibilita(riepilogo):
    """Confronta la regressione con i risultati storici."""

    print("\nCONTROLLO DI RIPRODUCIBILITA'")

    print("=" * 95)

    # Definisce le tolleranze utilizzate
    # per confrontare le metriche arrotondate.
    tolleranze = {

        "mae": 0.10,

        "rmse": 0.10,

        "r2": 0.000002,

        "feature_medie": 0.01,

        "negative": 0
    }

    # Verifica entrambe le configurazioni.
    for configurazione, riferimento in (
        RIFERIMENTI.items()
    ):

        chiave = (
            "Linear Regression",
            configurazione
        )

        metriche_attuali = riepilogo[
            chiave
        ]

        print(
            f"\nCONFIGURAZIONE {configurazione}"
        )

        print("-" * 95)

        print(
            f"{'Metrica':<20}"
            f"{'Storica':>18}"
            f"{'Attuale':>18}"
            f"{'Differenza':>18}"
        )

        for metrica, valore_storico in (
            riferimento.items()
        ):

            valore_attuale = metriche_attuali[
                metrica
            ]

            differenza = abs(
                valore_attuale
                - valore_storico
            )

            print(
                f"{metrica:<20}"
                f"{valore_storico:>18.6f}"
                f"{valore_attuale:>18.6f}"
                f"{differenza:>18.6f}"
            )

            # Interrompe l'esecuzione se il nuovo codice
            # non riproduce le prestazioni precedenti.
            assert np.isclose(
                valore_attuale,
                valore_storico,
                atol=tolleranze[metrica],
                rtol=0
            ), (
                f"Metrica {metrica} non riprodotta "
                f"per {configurazione}."
            )

        print(
            f"\nConfigurazione {configurazione}: "
            "controlli superati."
        )

    print(
        "\nTutti i controlli di "
        "riproducibilita' sono stati superati."
    )


# =========================================================
# 5. FUNZIONE PRINCIPALE
# =========================================================

def main():

    print("\nMACHINE LEARNING")

    print(
        "CONFRONTO DEGLI ALGORITMI DI REGRESSIONE"
    )

    print("=" * 95)

    # Recupera esclusivamente le osservazioni
    # appartenenti al training set.
    dati = carica_training(
        includi_mmr=True
    )

    # Recupera gli algoritmi da valutare.
    modelli = crea_modelli()

    print("\nPARAMETRI DELL'ESPERIMENTO")

    print("-" * 75)

    print(
        f"Vendite training: "
        f"{len(dati['y'])}"
    )

    print(
        f"Numero fold: {NUMERO_FOLD}"
    )

    print(
        f"Tolleranza regressione lineare: "
        f"{TOLLERANZA:.0e}"
    )

    print(
        "Configurazioni: AY e BO"
    )

    print("\nALGORITMI VALUTATI")

    for nome, modello in modelli.items():

        print(f"\n{nome}")

        print(
            modello.get_params()
        )

    # Misura il tempo effettivo della valutazione.
    inizio = perf_counter()

    # Esegue la cross-validation condivisa.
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

    # Mostra il confronto delle configurazioni.
    mostra_riepilogo(
        riepilogo
    )

    # Verifica la riproduzione dei risultati storici.
    verifica_riproducibilita(
        riepilogo
    )

    # Salva i risultati utilizzando nuovi nomi,
    # senza sovrascrivere gli esperimenti precedenti.
    print("\nSALVATAGGIO DEI RISULTATI")

    salva_valutazioni(
        risultati,
        riepilogo,
        CARTELLA_RISULTATI,
        "regressione_riferimento"
    )

    # Mostra il riepilogo conclusivo.
    print("\nRIEPILOGO FINALE")

    print("=" * 95)

    print(
        f"Algoritmi valutati: "
        f"{len(modelli)}"
    )

    print(
        f"Combinazioni algoritmo-configurazione: "
        f"{len(risultati)}"
    )

    print(
        f"Modelli addestrati: "
        f"{len(risultati) * NUMERO_FOLD}"
    )

    print(
        f"Operazioni complete di preprocessing: "
        f"{NUMERO_FOLD}"
    )

    print(
        f"Previsioni OOF complessive: "
        f"{len(risultati) * len(dati['y'])}"
    )

    print(
        f"Tempo effettivo delle valutazioni: "
        f"{tempo_effettivo:.2f} secondi"
    )

    print(
        "\nNessuna correzione delle "
        "previsioni negative."
    )

    print(
        "Nessuna conversione completa "
        "delle matrici in formato denso."
    )

    print(
        "Il test set non e' stato utilizzato."
    )

    print(
        "Il dataset originale non e' stato modificato."
    )


# Avvia il confronto soltanto quando
# lo script viene eseguito direttamente.
if __name__ == "__main__":
    main()


from time import perf_counter

import numpy as np

from sklearn.model_selection import GroupKFold


# =========================================================
# 1. IMPORTAZIONE DEL PREPROCESSING CONDIVISO
# =========================================================

from preprocessing import (
    NUMERO_FOLD,
    CONFIGURAZIONI,
    FEATURE_MEDIE_STORICHE,
    carica_training,
    prepara_configurazioni,
    statistiche_matrice
)


# =========================================================
# 2. VISUALIZZAZIONE DELLE STATISTICHE
# =========================================================

def mostra_statistiche(nome, matrice):
    """Mostra dimensionalita', densita' e memoria."""

    dati = statistiche_matrice(
        matrice
    )

    print(f"\n{nome}")

    print("-" * 75)

    print(
        f"Dimensioni: "
        f"{dati['righe']} x {dati['colonne']}"
    )

    print(
        "Elementi non nulli:",
        dati["elementi_non_nulli"]
    )

    print(
        f"Densita': "
        f"{dati['densita_percentuale']:.4f}%"
    )

    print(
        f"Memoria CSR: "
        f"{dati['memoria_sparse_mib']:.2f} MiB"
    )

    print(
        f"Memoria teorica densa: "
        f"{dati['memoria_dense_mib']:.2f} MiB"
    )

    # Calcola il risparmio di memoria ottenuto
    # utilizzando la rappresentazione sparsa.
    risparmio = (
        1
        - dati["memoria_sparse_mib"]
        / dati["memoria_dense_mib"]
    ) * 100

    print(
        f"Risparmio di memoria: "
        f"{risparmio:.4f}%"
    )


# =========================================================
# 3. VERIFICA DEL PREPROCESSING
# =========================================================

def main():

    print("\nMACHINE LEARNING")

    print(
        "VERIFICA DEL PREPROCESSING CONDIVISO"
    )

    print("=" * 90)

    # Recupera le stesse osservazioni utilizzate
    # durante il feature engineering.
    dati = carica_training(
        includi_mmr=True
    )

    X = dati["X"]

    y = dati["y"]

    vin = dati["vin"]

    mmr = dati["mmr"]

    # Definisce la validazione per gruppi di VIN.
    validazione = GroupKFold(
        n_splits=NUMERO_FOLD
    )

    # Conserva le dimensionalita' dei cinque fold.
    dimensioni = {
        "AY": [],
        "BO": []
    }

    # Conserva i tempi di preprocessing.
    tempi = {
        "AY": [],
        "BO": []
    }

    # Controlla che ogni osservazione venga
    # utilizzata una sola volta in validazione.
    copertura = np.zeros(
        len(y),
        dtype=np.uint8
    )

    inizio = perf_counter()

    # Riproduce gli stessi cinque fold.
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

        print("\n" + "=" * 90)

        print(
            f"FOLD {numero_fold} DI {NUMERO_FOLD}"
        )

        print("=" * 90)

        # Verifica l'assenza di VIN condivisi.
        assert not set(
            vin[indici_train]
        ).intersection(
            vin[indici_val]
        )

        # Verifica il numero delle osservazioni.
        assert len(indici_train) == 357624

        assert len(indici_val) == 89406

        copertura[indici_val] += 1

        # Costruisce le configurazioni AY e BO
        # utilizzando il nuovo modulo condiviso.
        configurazioni = prepara_configurazioni(
            X[indici_train],
            X[indici_val],
            mmr[indici_train],
            mmr[indici_val]
        )

        for nome, risultato in (
            configurazioni.items()
        ):

            print(
                f"\nCONFIGURAZIONE {nome} - "
                f"{CONFIGURAZIONI[nome]}"
            )

            print("-" * 75)

            dimensioni[nome].append(
                risultato["numero_feature"]
            )

            tempi[nome].append(
                risultato["tempo_preprocessing"]
            )

            print(
                "Feature utilizzate:",
                risultato["numero_feature"]
            )

            print(
                f"Tempo preprocessing: "
                f"{risultato['tempo_preprocessing']:.2f} s"
            )

            mostra_statistiche(
                "MATRICE TRAINING",
                risultato["train"]
            )

            mostra_statistiche(
                "MATRICE VALIDAZIONE",
                risultato["val"]
            )

        # Verifica che BO mantenga esattamente
        # le colonne originali della matrice AY.
        #
        # L'unica differenza deve essere
        # l'aggiunta dell'ultima colonna MMR.
        for insieme in ["train", "val"]:

            matrice_ay = configurazioni[
                "AY"
            ][insieme]

            matrice_bo = configurazioni[
                "BO"
            ][insieme]

            assert matrice_bo.shape[1] == (
                matrice_ay.shape[1] + 1
            )

            differenza = (
                matrice_bo[:, :-1]
                - matrice_ay
            )

            differenza.eliminate_zeros()

            assert differenza.nnz == 0, (
                "Le caratteristiche AY e BO "
                "non corrispondono."
            )

            # Verifica anche l'ultima colonna di BO.
            scaler = configurazioni[
                "BO"
            ]["scaler_mmr"]

            indici = (
                indici_train
                if insieme == "train"
                else indici_val
            )

            mmr_atteso = scaler.transform(
                mmr[indici].reshape(-1, 1)
            ).ravel()

            # Converte soltanto la singola colonna
            # MMR, mai l'intera matrice sparsa.
            mmr_effettivo = (
                matrice_bo[:, -1]
                .toarray()
                .ravel()
            )

            assert np.allclose(
                mmr_effettivo,
                mmr_atteso,
                atol=1e-12,
                rtol=0
            )

            del matrice_ay
            del matrice_bo
            del differenza
            del mmr_atteso
            del mmr_effettivo

        print(
            "\nCorrispondenza AY e BO verificata."
        )

        # Libera le matrici del fold prima
        # di preparare quello successivo.
        del risultato
        del configurazioni

    # Verifica che ogni vendita del training
    # sia stata validata esattamente una volta.
    assert (copertura == 1).all()

    # =====================================================
    # 4. CONTROLLO DI RIPRODUCIBILITA'
    # =====================================================

    print("\nCONTROLLO DI RIPRODUCIBILITA'")
    print("=" * 90)

    for nome in CONFIGURAZIONI:

        media = np.mean(
            dimensioni[nome]
        )

        riferimento = (
            FEATURE_MEDIE_STORICHE[nome]
        )

        print(f"\nConfigurazione {nome}")

        print(
            "Feature nei cinque fold:",
            dimensioni[nome]
        )

        print(
            f"Feature medie attuali: "
            f"{media:.2f}"
        )

        print(
            f"Feature medie storiche: "
            f"{riferimento:.2f}"
        )

        print(
            f"Tempo equivalente: "
            f"{sum(tempi[nome]):.2f} s"
        )

        # Verifica la dimensionalita' ottenuta
        # negli esperimenti precedenti.
        assert np.isclose(
            media,
            riferimento,
            atol=0.01,
            rtol=0
        )

    # =====================================================
    # 5. RIEPILOGO FINALE
    # =====================================================

    print("\nRIEPILOGO FINALE")
    print("=" * 90)

    print(
        "Fold verificati:",
        NUMERO_FOLD
    )

    print(
        "Osservazioni validate:",
        len(y)
    )

    print(
        "Configurazioni verificate:",
        len(CONFIGURAZIONI)
    )

    print(
        f"Tempo complessivo: "
        f"{perf_counter() - inizio:.2f} s"
    )

    print(
        "\nControlli di dimensionalita' superati."
    )

    print(
        "Matrici AY e BO coerenti."
    )

    print(
        "Nessun modello addestrato."
    )

    print(
        "Nessuna matrice completa convertita "
        "in formato denso."
    )

    print(
        "Il test set non e' stato utilizzato "
        "per apprendere il preprocessing."
    )

    print(
        "Il dataset originale non e' stato modificato."
    )


# Avvia la verifica soltanto quando
# lo script viene eseguito direttamente.
if __name__ == "__main__":
    main()

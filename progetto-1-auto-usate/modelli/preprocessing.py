
import sys

from pathlib import Path
from time import perf_counter

import numpy as np

from scipy.sparse import csr_matrix, hstack
from sklearn.preprocessing import StandardScaler


# =========================================================
# 1. CONFIGURAZIONE DEI PERCORSI
# =========================================================

# Individua la cartella principale del progetto,
# indipendentemente dalla directory di esecuzione.
CARTELLA_PROGETTO = Path(
    __file__
).resolve().parents[1]

# Individua la cartella contenente le funzioni
# sviluppate durante il feature engineering.
CARTELLA_FEATURE_ENGINEERING = (
    CARTELLA_PROGETTO
    / "feature_engineering"
)

# Permette di importare gli script gia' esistenti
# senza spostarli o modificarli.
if str(CARTELLA_FEATURE_ENGINEERING) not in sys.path:

    sys.path.insert(
        0,
        str(CARTELLA_FEATURE_ENGINEERING)
    )


# =========================================================
# 2. IMPORTAZIONE DELLE FUNZIONI ESISTENTI
# =========================================================

# Recupera i parametri generali della validazione.
from gestione_percorrenze import NUMERO_FOLD

# Recupera il training set originale.
from ottimizzazione_soglia import prepara_training

# Riutilizza la configurazione numerica Z
# e la configurazione categorica AB.
from selezione_feature_categoriche import (
    prepara_fold,
    SOGLIA,
    STRATEGIA_NUMERICA,
    STRATEGIA_CATEGORICA
)

# Recupera la selezione delle caratteristiche AY.
from selezione_combinata import (
    STRATEGIE,
    seleziona_caratteristiche,
    costruisci_matrice
)

# Recupera la variabile MMR mantenendo
# l'allineamento con le altre osservazioni.
from confronto_mmr import recupera_mmr


# =========================================================
# 3. CONFIGURAZIONI DEFINITIVE
# =========================================================

# Configurazioni selezionate durante
# la precedente fase di feature engineering.
CONFIGURAZIONI = {
    "AY": "Modello autonomo senza MMR",
    "BO": "Modello assistito con MMR"
}

# Numero di osservazioni del training set.
NUMERO_TRAINING = 447030

# Numero delle caratteristiche numeriche
# appartenenti alla configurazione AY.
NUMERO_NUMERICHE = 8

# Numero medio di colonne osservato
# durante la precedente cross-validation.
FEATURE_MEDIE_STORICHE = {
    "AY": 3543.2,
    "BO": 3544.2
}

# Verifica che le impostazioni del preprocessing
# non siano cambiate rispetto agli esperimenti.
assert SOGLIA == 5

assert STRATEGIA_NUMERICA == "Z"

assert STRATEGIA_CATEGORICA == "AB"

assert STRATEGIE["AY"] == ("T",)

assert NUMERO_FOLD == 5


# =========================================================
# 4. CARICAMENTO DEL TRAINING SET
# =========================================================

def carica_training(includi_mmr=True):
    """Recupera il training set originale del progetto."""

    # Riutilizza la procedura gia' verificata.
    # In questo modo vengono mantenuti gli stessi VIN
    # e lo stesso ordine delle osservazioni.
    X, y, vin = prepara_training()

    # Verifica la riproducibilita' del training set.
    assert len(X) == NUMERO_TRAINING

    assert len(y) == len(X)

    assert len(vin) == len(X)

    # La matrice contiene le informazioni originali
    # necessarie per costruire le feature.
    assert X.shape[1] == 12

    assert len(np.unique(vin)) == 440227

    # Verifica la validita' della variabile target.
    assert np.isfinite(y).all()

    assert (y > 0).all()

    # Recupera MMR soltanto quando richiesto.
    #
    # Questo permette di utilizzare il modulo
    # anche per il solo modello autonomo.
    if includi_mmr:

        mmr = recupera_mmr(
            y,
            vin
        )

        assert len(mmr) == len(y)

        assert np.isfinite(mmr).all()

        assert (mmr > 0).all()

    else:

        mmr = None

    # Restituisce una struttura condivisa
    # utilizzabile dai diversi algoritmi.
    return {
        "X": X,
        "y": y,
        "vin": vin,
        "mmr": mmr
    }


# =========================================================
# 5. COSTRUZIONE DELLA CONFIGURAZIONE AY
# =========================================================

def prepara_ay(X_train, X_val):
    """Costruisce le matrici sparse del modello autonomo."""

    inizio = perf_counter()

    # Riproduce il preprocessing AB gia' verificato
    # durante la selezione delle caratteristiche.
    #
    # Tutti i parametri delle trasformazioni
    # sono appresi esclusivamente sul training.
    (
        numeriche_train,
        numeriche_val,
        categoriche_train,
        categoriche_val,
        colonne_ab,
        colonne_per_blocco,
        feature_riferimento,
        _
    ) = prepara_fold(
        X_train,
        X_val
    )

    # Verifica il numero delle feature numeriche.
    assert numeriche_train.shape[1] == (
        NUMERO_NUMERICHE
    )

    assert numeriche_val.shape[1] == (
        NUMERO_NUMERICHE
    )

    # Recupera la configurazione AY.
    #
    # AY elimina solamente il blocco categorico
    # della trasmissione.
    rimozioni = STRATEGIE["AY"]

    (
        indici_numerici,
        indici_categorici
    ) = seleziona_caratteristiche(
        colonne_ab,
        colonne_per_blocco,
        rimozioni
    )

    # Verifica che tutte le otto feature numeriche
    # siano state conservate.
    assert np.array_equal(
        indici_numerici,
        np.arange(NUMERO_NUMERICHE)
    )

    # Recupera le colonne appartenenti
    # al blocco della trasmissione.
    colonne_trasmissione = (
        colonne_per_blocco["transmission"]
    )

    # Verifica che nessuna colonna della trasmissione
    # sia ancora presente nella configurazione AY.
    assert not np.intersect1d(
        indici_categorici,
        colonne_trasmissione
    ).size

    # Costruisce la matrice del training.
    matrice_train = costruisci_matrice(
        numeriche_train,
        categoriche_train,
        indici_numerici,
        indici_categorici
    )

    # Applica la stessa selezione alla validazione.
    matrice_val = costruisci_matrice(
        numeriche_val,
        categoriche_val,
        indici_numerici,
        indici_categorici
    )

    # Verifica la dimensionalita' della configurazione.
    assert matrice_train.shape[1] == (
        feature_riferimento
        - len(colonne_trasmissione)
    )

    # Verifica la validita' delle matrici.
    verifica_matrici(
        matrice_train,
        matrice_val,
        len(X_train),
        len(X_val)
    )

    # Registra il tempo complessivo del preprocessing.
    tempo = perf_counter() - inizio

    # Restituisce le matrici senza convertirle
    # in rappresentazioni dense.
    return {
        "train": matrice_train,
        "val": matrice_val,
        "numero_feature": matrice_train.shape[1],
        "tempo_preprocessing": tempo
    }


# =========================================================
# 6. COSTRUZIONE DELLA CONFIGURAZIONE BO
# =========================================================

def prepara_bo(dati_ay, mmr_train, mmr_val):
    """Aggiunge MMR alla configurazione autonoma AY."""

    inizio = perf_counter()

    # Recupera le matrici AY gia' preparate.
    # Non ripete inutilmente il preprocessing.
    matrice_train_ay = dati_ay["train"]

    matrice_val_ay = dati_ay["val"]

    # Converte MMR in un array numerico.
    mmr_train = np.asarray(
        mmr_train,
        dtype=float
    ).reshape(-1, 1)

    mmr_val = np.asarray(
        mmr_val,
        dtype=float
    ).reshape(-1, 1)

    # Verifica la corrispondenza delle dimensioni.
    assert len(mmr_train) == (
        matrice_train_ay.shape[0]
    )

    assert len(mmr_val) == (
        matrice_val_ay.shape[0]
    )

    # L'esperimento precedente ha verificato che
    # tutti i valori MMR del training sono validi.
    #
    # Eventuali anomalie interrompono l'esecuzione:
    # non vengono introdotte nuove imputazioni.
    assert np.isfinite(mmr_train).all()

    assert np.isfinite(mmr_val).all()

    assert (mmr_train > 0).all()

    assert (mmr_val > 0).all()

    # Standardizza MMR utilizzando esclusivamente
    # media e deviazione standard del training.
    scaler_mmr = StandardScaler()

    mmr_train_scalato = (
        scaler_mmr.fit_transform(
            mmr_train
        )
    )

    # Applica alla validazione i parametri
    # appresi sul training.
    mmr_val_scalato = (
        scaler_mmr.transform(
            mmr_val
        )
    )

    # Aggiunge MMR come ultima colonna
    # della matrice sparsa di training.
    matrice_train_bo = hstack(
        [
            matrice_train_ay,
            csr_matrix(mmr_train_scalato)
        ],
        format="csr"
    )

    # Applica la stessa operazione alla validazione.
    matrice_val_bo = hstack(
        [
            matrice_val_ay,
            csr_matrix(mmr_val_scalato)
        ],
        format="csr"
    )

    # Elimina eventuali zeri espliciti.
    matrice_train_bo.eliminate_zeros()

    matrice_val_bo.eliminate_zeros()

    # Verifica che sia stata aggiunta
    # una sola caratteristica.
    assert matrice_train_bo.shape[1] == (
        dati_ay["numero_feature"] + 1
    )

    verifica_matrici(
        matrice_train_bo,
        matrice_val_bo,
        len(mmr_train),
        len(mmr_val)
    )

    # Registra il costo aggiuntivo del MMR.
    tempo_aggiuntivo = (
        perf_counter() - inizio
    )

    # Il tempo equivalente di BO comprende
    # il preprocessing AY e l'aggiunta del MMR.
    return {
        "train": matrice_train_bo,
        "val": matrice_val_bo,

        "numero_feature":
            matrice_train_bo.shape[1],

        "tempo_preprocessing": (
            dati_ay["tempo_preprocessing"]
            + tempo_aggiuntivo
        ),

        "tempo_aggiunta_mmr":
            tempo_aggiuntivo,

        # Conserva lo scaler per eventuali
        # interpretazioni dei coefficienti.
        "scaler_mmr": scaler_mmr
    }


# =========================================================
# 7. CONTROLLO DELLE MATRICI
# =========================================================

def verifica_matrici(
    matrice_train,
    matrice_val,
    numero_train,
    numero_val
):
    """Verifica dimensioni e validita' delle matrici."""

    # Mantiene il formato CSR, necessario per
    # limitare il consumo di memoria.
    assert matrice_train.format == "csr"

    assert matrice_val.format == "csr"

    # Verifica il numero delle osservazioni.
    assert matrice_train.shape[0] == numero_train

    assert matrice_val.shape[0] == numero_val

    # Training e validazione devono utilizzare
    # esattamente lo stesso numero di caratteristiche.
    assert matrice_train.shape[1] == (
        matrice_val.shape[1]
    )

    # Controlla l'assenza di NaN e valori infiniti.
    assert np.isfinite(
        matrice_train.data
    ).all()

    assert np.isfinite(
        matrice_val.data
    ).all()


# =========================================================
# 8. MISURAZIONE DELLA DENSITA' E DELLA MEMORIA
# =========================================================

def statistiche_matrice(matrice):
    """Calcola dimensionalita', densita' e memoria."""

    righe, colonne = matrice.shape

    # Calcola il numero teorico di elementi
    # di una rappresentazione densa.
    elementi_totali = righe * colonne

    # Calcola la percentuale di elementi non nulli.
    densita = (
        matrice.nnz
        / elementi_totali
        * 100
    )

    # Calcola la memoria occupata dai tre array
    # principali della rappresentazione CSR.
    memoria_sparse = (
        matrice.data.nbytes
        + matrice.indices.nbytes
        + matrice.indptr.nbytes
    )

    # Stima la memoria necessaria per rappresentare
    # la stessa matrice in formato denso.
    #
    # Non viene effettuata alcuna conversione.
    memoria_dense = (
        elementi_totali
        * matrice.dtype.itemsize
    )

    return {
        "righe": righe,
        "colonne": colonne,
        "elementi_non_nulli": matrice.nnz,
        "densita_percentuale": densita,

        "memoria_sparse_mib":
            memoria_sparse / (1024 ** 2),

        "memoria_dense_mib":
            memoria_dense / (1024 ** 2)
    }


# =========================================================
# 9. PREPARAZIONE CONDIVISA DELLE CONFIGURAZIONI
# =========================================================

def prepara_configurazioni(
    X_train,
    X_val,
    mmr_train=None,
    mmr_val=None
):
    """Prepara AY ed eventualmente BO per un fold."""

    # Verifica che i due array MMR siano entrambi
    # presenti oppure entrambi assenti.
    if (mmr_train is None) != (mmr_val is None):

        raise ValueError(
            "MMR deve essere disponibile sia per "
            "il training sia per la validazione."
        )

    # Costruisce AY una sola volta.
    dati_ay = prepara_ay(
        X_train,
        X_val
    )

    configurazioni = {
        "AY": dati_ay
    }

    # BO riutilizza le matrici AY,
    # aggiungendo esclusivamente MMR.
    if mmr_train is not None:

        configurazioni["BO"] = prepara_bo(
            dati_ay,
            mmr_train,
            mmr_val
        )

    return configurazioni

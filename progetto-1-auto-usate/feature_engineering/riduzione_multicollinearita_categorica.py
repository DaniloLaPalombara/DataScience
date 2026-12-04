from utilita_esperimenti import (
    intestazione_fold, fit_predict_cronometrati,
    accumula_tempi_fold, mostra_errori_fold, registra_oof_fold,
)
from utilita_esperimenti import base_riepilogo_oof, tempo_equivalente_oof
from utilita_esperimenti import barre_prestazioni, barre_tempi
from utilita_esperimenti import inizializza_oof, salva_grafico, unisci_blocchi_csr

from gestione_percorrenze import fold_vin
from time import perf_counter

import numpy as np
import matplotlib.pyplot as plt

from scipy.sparse import hstack, csr_matrix

from sklearn.linear_model import LinearRegression

# Riutilizza i parametri e le funzioni già verificati.
from gestione_percorrenze import (
    CARTELLA_PROGETTO,
    NUMERO_FOLD,
    calcola_metriche
)

# Recupera il training set degli esperimenti precedenti.
from ottimizzazione_soglia import prepara_training

# Riutilizza il preprocessore categorico originale.
from codifica_categoriche import (
    crea_preprocessore,
    VARIABILI_CATEGORICHE
)

# Riutilizza le funzioni della strategia numerica Z.
from riduzione_multicollinearita_numerica import (
    recupera_numeriche_originali,
    prepara_numeriche,
    NUMERO_NUMERICHE
)


# ---------------------------------------------------------
# 1. PARAMETRI DELL'ESPERIMENTO
# ---------------------------------------------------------

# Mantiene i parametri selezionati negli esperimenti
# di ottimizzazione della codifica categorica.
SOGLIA = 5

TOLLERANZA = 1e-6

STRATEGIA_NUMERICA = "Z"

# Definisce le configurazioni da confrontare.
STRATEGIE = {
    "AA": "Riferimento",
    "AB": "Categorie di riferimento",
    "AC": "Senza marca",
    "AD": "Senza marca e modello",
    "AE": "Riduzione combinata"
}

# La strategia AA è già stata valutata durante
# la riduzione della multicollinearità numerica.
NUOVE_STRATEGIE = ["AB", "AC", "AD", "AE"]

# Conserva le metriche già ottenute per la strategia Z.
RIFERIMENTO = {
    "mae": 1891.51,
    "rmse": 3036.52,
    "r2": 0.9028,
    "deviazione_mae": 4.28,
    "negative": 11154,
    "feature_medie": 3554.2,
    "tempo_totale": 109.96
}

# Definisce i blocchi da eliminare nelle strategie
# che riducono la gerarchia categorica.
BLOCCHI_ESCLUSI = {
    "AA": set(),
    "AB": set(),
    "AC": {"make"},
    "AD": {"make", "marca_modello"},
    "AE": {"make", "marca_modello"}
}

# Definisce le strategie che eliminano anche
# le categorie di riferimento e le colonne nulle.
STRATEGIE_CODIFICA_RIDOTTA = {"AB", "AE"}

# Definisce una soglia diagnostica per distinguere
# gli allestimenti codificati con minore supporto.
#
# Questa soglia non modifica il preprocessing:
# serve soltanto per analizzare gli errori.
SOGLIA_SUPPORTO = 20


# ---------------------------------------------------------
# 2. INDIVIDUAZIONE DEI BLOCCHI CATEGORICI
# ---------------------------------------------------------

def identifica_blocchi(preprocessore, matrice):
    """Individua le colonne associate a ciascuna variabile."""

    # Recupera l'encoder già addestrato.
    encoder = (
        preprocessore.named_transformers_["categoriche"]
    )

    # Recupera le categorie effettivamente codificate.
    categorie = encoder.encoder_.categories_

    # Verifica che il numero dei blocchi coincida
    # con quello delle variabili categoriche.
    assert len(categorie) == len(
        VARIABILI_CATEGORICHE
    )

    blocchi = {}

    inizio = 0

    # Costruisce la corrispondenza tra ogni variabile
    # categorica e le rispettive colonne One-Hot.
    for nome, valori in zip(
        VARIABILI_CATEGORICHE,
        categorie
    ):

        fine = inizio + len(valori)

        blocchi[nome] = {
            "inizio": inizio,
            "fine": fine,
            "categorie": valori
        }

        inizio = fine

    # Verifica che tutte le colonne categoriche
    # siano state associate a un blocco.
    assert inizio == matrice.shape[1]

    return blocchi


# ---------------------------------------------------------
# 3. ANALISI DELLE FREQUENZE DELLE CATEGORIE
# ---------------------------------------------------------

def analizza_blocchi(matrice_train, blocchi):
    """Individua colonne attive, nulle e di riferimento."""

    informazioni = {}

    print("\nSTRUTTURA DEI BLOCCHI CATEGORICI")
    print("-" * 115)

    print(
        f"{'Variabile':<30}"
        f"{'Colonne':>12}"
        f"{'Nulle':>10}"
        f"{'Frequenza rif.':>18}"
        f"{'Categoria di riferimento':>40}"
    )

    # Analizza separatamente ciascun blocco.
    for nome, dati in blocchi.items():

        inizio = dati["inizio"]

        fine = dati["fine"]

        # Estrae il blocco mantenendo
        # la rappresentazione sparsa.
        blocco = matrice_train[:, inizio:fine]

        # Calcola la frequenza di ciascuna categoria
        # utilizzando soltanto le vendite di training.
        frequenze = np.asarray(
            blocco.sum(axis=0)
        ).ravel()

        # Verifica che le colonne contengano
        # esclusivamente indicatori One-Hot.
        assert np.all(
            (blocco.data == 0)
            | (blocco.data == 1)
        )

        # Individua le colonne mai attivate
        # nel training del fold.
        indici_nulli = np.flatnonzero(
            frequenze == 0
        )

        indici_attivi = np.flatnonzero(
            frequenze > 0
        )

        # Deve esistere almeno una categoria attiva.
        assert len(indici_attivi) > 0

        # Verifica che ogni osservazione di training
        # appartenga esattamente a una categoria.
        somme_righe = np.asarray(
            blocco.sum(axis=1)
        ).ravel()

        assert np.allclose(
            somme_righe,
            1.0
        ), f"Blocco non unitario: {nome}"

        # Seleziona la categoria maggiormente
        # rappresentata come riferimento.
        indice_riferimento = int(
            np.argmax(frequenze)
        )

        categoria_riferimento = (
            dati["categorie"][indice_riferimento]
        )

        informazioni[nome] = {

            # Conserva le informazioni necessarie
            # per applicare le riduzioni.
            "frequenze": frequenze,

            "indici_nulli": indici_nulli,

            "indici_attivi": indici_attivi,

            "indice_riferimento":
                indice_riferimento,

            "categoria_riferimento":
                categoria_riferimento
        }

        print(
            f"{nome:<30}"
            f"{len(frequenze):>12}"
            f"{len(indici_nulli):>10}"
            f"{int(frequenze[indice_riferimento]):>18}"
            f"{str(categoria_riferimento)[:40]:>40}"
        )

    return informazioni


# ---------------------------------------------------------
# 4. SELEZIONE DELLE COLONNE CATEGORICHE
# ---------------------------------------------------------

def seleziona_colonne(
    strategia,
    blocchi,
    informazioni
):
    """Determina le colonne da mantenere."""

    colonne_mantenute = []

    colonne_blocchi_eliminati = 0

    colonne_nulle_eliminate = 0

    riferimenti_eliminati = 0

    # Analizza i blocchi nell'ordine originale
    # del preprocessore.
    for nome, dati in blocchi.items():

        inizio = dati["inizio"]

        fine = dati["fine"]

        # Elimina completamente i blocchi previsti
        # dalla strategia corrente.
        if nome in BLOCCHI_ESCLUSI[strategia]:

            colonne_blocchi_eliminati += (
                fine - inizio
            )

            continue

        # Costruisce gli indici locali del blocco.
        indici_locali = np.arange(
            fine - inizio
        )

        # Nelle strategie AB e AE elimina
        # le colonne nulle e la categoria di riferimento.
        if strategia in STRATEGIE_CODIFICA_RIDOTTA:

            info = informazioni[nome]

            da_eliminare = set(
                info["indici_nulli"].tolist()
            )

            da_eliminare.add(
                info["indice_riferimento"]
            )

            colonne_nulle_eliminate += len(
                info["indici_nulli"]
            )

            riferimenti_eliminati += 1

            indici_locali = np.array([
                indice
                for indice in indici_locali
                if indice not in da_eliminare
            ], dtype=int)

        # Converte gli indici locali negli indici
        # globali della matrice categorica.
        colonne_mantenute.extend(
            (inizio + indici_locali).tolist()
        )

    colonne_mantenute = np.array(
        colonne_mantenute,
        dtype=int
    )

    # Verifica che non esistano colonne duplicate.
    assert len(colonne_mantenute) == len(
        np.unique(colonne_mantenute)
    )

    # Calcola il numero complessivo di colonne eliminate.
    totale_eliminate = (
        colonne_blocchi_eliminati
        + colonne_nulle_eliminate
        + riferimenti_eliminati
    )

    numero_colonne_originali = sum(
        dati["fine"] - dati["inizio"]
        for dati in blocchi.values()
    )

    # Verifica la coerenza dei conteggi.
    assert (
        len(colonne_mantenute)
        + totale_eliminate
        == numero_colonne_originali
    )

    riepilogo = {
        "blocchi_eliminati":
            colonne_blocchi_eliminati,

        "colonne_nulle":
            colonne_nulle_eliminate,

        "riferimenti":
            riferimenti_eliminati,

        "totale":
            totale_eliminate
    }

    return colonne_mantenute, riepilogo


# ---------------------------------------------------------
# 5. ANALISI DEL SUPPORTO DEGLI ALLESTIMENTI
# ---------------------------------------------------------

def classifica_supporto(
    matrice_val,
    blocchi,
    informazioni
):
    """Classifica le vendite secondo il supporto categorico."""

    # Utilizza il blocco più dettagliato della gerarchia:
    # marca, modello e allestimento.
    nome = "marca_modello_trim"

    dati = blocchi[nome]

    inizio = dati["inizio"]

    fine = dati["fine"]

    blocco = matrice_val[:, inizio:fine]

    # Recupera le frequenze apprese nel training.
    frequenze = informazioni[nome]["frequenze"]

    # Verifica che ciascuna vendita abbia
    # al massimo una categoria attiva.
    somme = np.asarray(
        blocco.sum(axis=1)
    ).ravel()

    assert np.all(
        (somme == 0) | (somme == 1)
    )

    # Associa a ciascuna vendita la frequenza
    # della propria categoria codificata nel training.
    supporto = np.asarray(
        blocco @ frequenze
    ).ravel()

    # Distingue tre gruppi di osservazioni.
    #
    # 0: nessun supporto nel training;
    # 1: supporto compreso tra 1 e 20;
    # 2: supporto superiore a 20.
    gruppi = np.full(
        len(supporto),
        2,
        dtype=int
    )

    gruppi[supporto == 0] = 0

    gruppi[
        (supporto > 0)
        & (supporto <= SOGLIA_SUPPORTO)
    ] = 1

    # Il supporto riguarda le categorie codificate
    # dopo il raggruppamento delle categorie rare.
    #
    # Non coincide necessariamente con la frequenza
    # della denominazione originale dell'allestimento.
    return gruppi


# ---------------------------------------------------------
# 6. INIZIALIZZAZIONE DEI RISULTATI
# ---------------------------------------------------------

def inizializza_risultati(numero_vendite):
    """Prepara le strutture della cross-validation."""
    return inizializza_oof(
        NUOVE_STRATEGIE, numero_vendite, int,
        liste_aggiuntive=("eliminate_fold", "densita_fold"),
        tempo_intermedio="tempo_selezione"
    )


# ---------------------------------------------------------
# 7. COSTRUZIONE DELLE MATRICI RIDOTTE
# ---------------------------------------------------------

def costruisci_matrice(numeriche, categoriche, colonne):
    """Unisce le feature numeriche e categoriche selezionate."""
    return unisci_blocchi_csr(
        numeriche, categoriche[:, colonne], NUMERO_NUMERICHE + len(colonne)
    )


# ---------------------------------------------------------
# 8. CROSS-VALIDATION DELLE STRATEGIE
# ---------------------------------------------------------

def valuta_strategie(X, y, vin):
    """Confronta le configurazioni mediante GroupKFold."""

    # Mantiene le suddivisioni per VIN degli
    # esperimenti precedenti.

    risultati = inizializza_risultati(
        len(y)
    )

    # Conserva il gruppo di supporto categorico
    # di ciascuna osservazione OOF.
    gruppi_oof = np.full(
        len(y),
        -1,
        dtype=int
    )

    feature_riferimento = []

    for numero_fold, (
        indici_train,
        indici_val
    ) in enumerate(
        fold_vin(X, y, vin),
        start=1
    ):

        intestazione_fold(numero_fold, NUMERO_FOLD, 100, vin,
                          indici_train, indici_val)


        # -------------------------------------------------
        # 8.1 PREPROCESSING CONDIVISO
        # -------------------------------------------------

        inizio = perf_counter()

        # Costruisce il preprocessore originale
        # della strategia V.
        preprocessore = crea_preprocessore(
            "V",
            SOGLIA
        )

        # Apprende il preprocessing esclusivamente
        # sul training del fold.
        matrice_train = (
            preprocessore.fit_transform(
                X[indici_train]
            )
        )

        # Applica le trasformazioni alla validazione
        # senza apprendere nuove informazioni.
        matrice_val = preprocessore.transform(
            X[indici_val]
        )

        assert hasattr(matrice_train, "nnz")

        assert hasattr(matrice_val, "nnz")

        # Registra il numero di caratteristiche
        # della configurazione AA.
        numero_feature_originali = (
            matrice_train.shape[1]
        )

        feature_riferimento.append(
            numero_feature_originali
        )

        # Recupera le caratteristiche numeriche
        # prima della standardizzazione.
        numeriche_train = (
            recupera_numeriche_originali(
                matrice_train,
                preprocessore
            )
        )

        numeriche_val = (
            recupera_numeriche_originali(
                matrice_val,
                preprocessore
            )
        )

        # Applica la strategia numerica Z,
        # utilizzando soltanto le statistiche del training.
        numeriche_train, numeriche_val = (
            prepara_numeriche(
                numeriche_train,
                numeriche_val,
                STRATEGIA_NUMERICA
            )
        )

        # Converte soltanto il piccolo blocco
        # numerico in formato sparso.
        numeriche_train = csr_matrix(
            numeriche_train
        )

        numeriche_val = csr_matrix(
            numeriche_val
        )

        # Separa il blocco categorico.
        categoriche_train = (
            matrice_train[:, NUMERO_NUMERICHE:]
            .tocsc()
        )

        categoriche_val = (
            matrice_val[:, NUMERO_NUMERICHE:]
            .tocsc()
        )

        # Individua le colonne appartenenti
        # a ciascuna variabile categorica.
        blocchi = identifica_blocchi(
            preprocessore,
            categoriche_train
        )

        # Analizza le frequenze delle categorie
        # utilizzando esclusivamente il training.
        informazioni = analizza_blocchi(
            categoriche_train,
            blocchi
        )

        # Classifica le osservazioni di validazione
        # secondo il supporto categorico disponibile.
        assert (
            gruppi_oof[indici_val] == -1
        ).all()

        gruppi_oof[indici_val] = (
            classifica_supporto(
                categoriche_val,
                blocchi,
                informazioni
            )
        )

        # Libera le matrici originali per contenere
        # il consumo di memoria.
        del matrice_train
        del matrice_val
        del preprocessore

        tempo_preprocessing = (
            perf_counter() - inizio
        )

        print(
            f"\nFeature originali: "
            f"{numero_feature_originali}"
        )

        print(
            f"Tempo preprocessing condiviso: "
            f"{tempo_preprocessing:.2f} s"
        )


        # -------------------------------------------------
        # 8.2 VALUTAZIONE DELLE NUOVE STRATEGIE
        # -------------------------------------------------

        for strategia in NUOVE_STRATEGIE:

            print(
                f"\nSTRATEGIA {strategia} - "
                f"{STRATEGIE[strategia]}"
            )

            print("-" * 90)

            inizio = perf_counter()

            # Seleziona le colonne esclusivamente
            # sulla base delle informazioni del training.
            colonne, riduzione = seleziona_colonne(
                strategia,
                blocchi,
                informazioni
            )

            # Applica la stessa selezione al training
            # e alla validazione.
            X_train = costruisci_matrice(
                numeriche_train,
                categoriche_train,
                colonne
            )

            X_val = costruisci_matrice(
                numeriche_val,
                categoriche_val,
                colonne
            )

            # Verifica la coerenza delle matrici.
            assert (
                X_train.shape[1]
                == X_val.shape[1]
            )

            assert (
                numero_feature_originali
                - X_train.shape[1]
                == riduzione["totale"]
            )

            tempo_selezione = (
                perf_counter() - inizio
            )

            # Stessa regressione, stesso target e misurazioni separate.
            modello, previsioni, tempo_addestramento, tempo_previsione = (
                fit_predict_cronometrati(LinearRegression(tol=TOLLERANZA),
                    X_train, X_val, lambda: y[indici_train], perf_counter)
            )

            assert np.isfinite(
                previsioni
            ).all()

            # Calcola MAE, RMSE e R2.
            metriche = calcola_metriche(
                y[indici_val],
                previsioni
            )

            risultato = risultati[strategia]

            registra_oof_fold(risultato, indici_val, previsioni, metriche,
                              X_train.shape[1])

            risultato["eliminate_fold"].append(
                riduzione["totale"]
            )

            # Calcola la densità della matrice
            # dopo la riduzione categorica.
            densita = (
                X_train.nnz
                / (
                    X_train.shape[0]
                    * X_train.shape[1]
                )
                * 100
            )

            risultato["densita_fold"].append(
                densita
            )

            accumula_tempi_fold(risultato, tempo_preprocessing,
                                tempo_addestramento, tempo_previsione,
                                intermedio=("tempo_selezione", tempo_selezione))

            # Mostra i risultati del fold.
            print(
                f"Feature mantenute: "
                f"{X_train.shape[1]}"
            )

            print(
                f"Colonne eliminate: "
                f"{riduzione['totale']}"
            )

            print(
                "  Colonne dei blocchi eliminati:",
                riduzione["blocchi_eliminati"]
            )

            print(
                "  Colonne nulle:",
                riduzione["colonne_nulle"]
            )

            print(
                "  Categorie di riferimento:",
                riduzione["riferimenti"]
            )

            print(
                f"Densita' della matrice: "
                f"{densita:.4f}%"
            )

            mostra_errori_fold(metriche, previsioni)

            print(
                f"Tempo selezione: "
                f"{tempo_selezione:.2f} s"
            )

            print(
                f"Tempo addestramento: "
                f"{tempo_addestramento:.2f} s"
            )

            # Libera le strutture specifiche
            # della strategia corrente.
            del modello
            del X_train
            del X_val

        # Libera le strutture condivise prima
        # di iniziare il fold successivo.
        del numeriche_train
        del numeriche_val
        del categoriche_train
        del categoriche_val

    # Verifica che tutte le osservazioni siano
    # state classificate secondo il supporto.
    assert (gruppi_oof >= 0).all()

    # Verifica la riproducibilità della dimensionalità
    # della configurazione di riferimento.
    assert np.isclose(
        np.mean(feature_riferimento),
        RIFERIMENTO["feature_medie"],
        atol=0.01,
        rtol=0
    ), "Dimensionalita' di riferimento non riprodotta."

    return risultati, gruppi_oof


# ---------------------------------------------------------
# 9. CALCOLO DELLE METRICHE COMPLESSIVE
# ---------------------------------------------------------

def calcola_riepilogo(risultati, y):
    """Calcola le metriche aggregate out-of-fold."""

    # Recupera le metriche già disponibili
    # della strategia di riferimento.
    riepilogo = {
        "AA": RIFERIMENTO.copy()
    }

    riepilogo["AA"]["eliminate_medie"] = 0

    for strategia, risultato in risultati.items():
        previsioni, metriche, deviazione_mae = base_riepilogo_oof(
            risultato, y, calcola_metriche
        )


        # Calcola la dimensionalità media.
        feature_medie = np.mean(
            risultato["feature_fold"]
        )

        eliminate_medie = np.mean(
            risultato["eliminate_fold"]
        )

        # Calcola il tempo equivalente di valutazione
        # autonoma della strategia.
        #
        # Il preprocessing condiviso è attribuito
        # a ciascuna configurazione per consentire
        # un confronto indicativo.
        tempo_totale = tempo_equivalente_oof(risultato, "tempo_selezione")

        riepilogo[strategia] = {
            "mae": metriche["mae"],

            "rmse": metriche["rmse"],

            "r2": metriche["r2"],

            "deviazione_mae": deviazione_mae,

            "negative": int(
                (previsioni < 0).sum()
            ),

            "feature_medie": feature_medie,

            "eliminate_medie": eliminate_medie,

            "densita_media": np.mean(
                risultato["densita_fold"]
            ),

            "tempo_totale": tempo_totale,

            "tempo_addestramento":
                risultato["tempo_addestramento"]
        }

    return riepilogo


# ---------------------------------------------------------
# 10. CONFRONTO DELLE PRESTAZIONI
# ---------------------------------------------------------

def confronta_risultati(riepilogo):
    """Mostra accuratezza, dimensionalità e tempi."""

    print("\nCONFRONTO FINALE DELLE STRATEGIE")
    print("-" * 145)

    print(
        f"{'Strategia':<12}"
        f"{'Feature':>12}"
        f"{'Eliminate':>12}"
        f"{'MAE OOF':>15}"
        f"{'RMSE OOF':>15}"
        f"{'R2 OOF':>12}"
        f"{'Dev. MAE':>12}"
        f"{'Negative':>12}"
        f"{'Tempo (s)':>15}"
    )

    for strategia, dati in riepilogo.items():

        print(
            f"{strategia:<12}"
            f"{dati['feature_medie']:>12.2f}"
            f"{dati['eliminate_medie']:>12.2f}"
            f"{dati['mae']:>15.2f}"
            f"{dati['rmse']:>15.2f}"
            f"{dati['r2']:>12.4f}"
            f"{dati['deviazione_mae']:>12.2f}"
            f"{dati['negative']:>12}"
            f"{dati['tempo_totale']:>15.2f}"
        )

    print("\nCONFRONTO RISPETTO ALLA STRATEGIA AA")
    print("-" * 115)

    print(
        f"{'Strategia':<15}"
        f"{'Variazione MAE':>20}"
        f"{'Variazione MAE (%)':>23}"
        f"{'Riduzione feature (%)':>25}"
        f"{'Risparmio tempo (%)':>25}"
    )

    for strategia, dati in riepilogo.items():

        # Un valore positivo rappresenta
        # un aumento dell'errore.
        variazione_mae = (
            dati["mae"]
            - RIFERIMENTO["mae"]
        )

        variazione_percentuale = (
            variazione_mae
            / RIFERIMENTO["mae"]
            * 100
        )

        # Calcola la riduzione percentuale
        # del numero delle caratteristiche.
        riduzione_feature = (
            1
            - dati["feature_medie"]
            / RIFERIMENTO["feature_medie"]
        ) * 100

        # Calcola il risparmio temporale osservato.
        risparmio_tempo = (
            1
            - dati["tempo_totale"]
            / RIFERIMENTO["tempo_totale"]
        ) * 100

        print(
            f"{strategia:<15}"
            f"{variazione_mae:>+20.4f}"
            f"{variazione_percentuale:>+23.4f}"
            f"{riduzione_feature:>25.4f}"
            f"{risparmio_tempo:>25.2f}"
        )

    # Individua le strategie migliori
    # secondo i singoli criteri.
    migliore_mae = min(
        riepilogo,
        key=lambda s: riepilogo[s]["mae"]
    )

    minore_dimensionalita = min(
        riepilogo,
        key=lambda s: (
            riepilogo[s]["feature_medie"]
        )
    )

    minore_tempo = min(
        riepilogo,
        key=lambda s: (
            riepilogo[s]["tempo_totale"]
        )
    )

    print(
        f"\nStrategia con MAE minimo: "
        f"{migliore_mae}"
    )

    print(
        "Strategia con dimensionalita' minima:",
        minore_dimensionalita
    )

    print(
        f"Strategia con tempo minimo: "
        f"{minore_tempo}"
    )


# ---------------------------------------------------------
# 11. ANALISI DEGLI ERRORI PER SUPPORTO CATEGORICO
# ---------------------------------------------------------

def analizza_errori_supporto(
    risultati,
    y,
    gruppi
):
    """Valuta gli errori secondo il supporto categorico."""

    nomi_gruppi = {
        0: "Supporto nullo",

        1: "Supporto da 1 a 20",

        2: "Supporto superiore a 20"
    }

    riepilogo = {}

    print("\nERRORI PER SUPPORTO CATEGORICO")
    print("-" * 105)

    # Analizza i tre gruppi definiti
    # durante la cross-validation.
    for gruppo, nome in nomi_gruppi.items():

        maschera = gruppi == gruppo

        numero = int(maschera.sum())

        print(
            f"\n{nome}: {numero} vendite"
        )

        riepilogo[gruppo] = {
            "nome": nome,
            "numero": numero,
            "metriche": {}
        }

        if numero == 0:

            print("Nessuna osservazione nel gruppo.")

            continue

        # Confronta gli errori delle nuove strategie
        # sullo stesso sottoinsieme di osservazioni.
        for strategia in NUOVE_STRATEGIE:

            previsioni = risultati[
                strategia
            ]["previsioni"]

            errori = np.abs(
                y[maschera]
                - previsioni[maschera]
            )

            mae = float(errori.mean())

            riepilogo[gruppo]["metriche"][
                strategia
            ] = mae

            print(
                f"{strategia}: {mae:.2f} USD"
            )

    # Verifica la completezza dei gruppi.
    assert sum(
        dati["numero"]
        for dati in riepilogo.values()
    ) == len(y)

    print(
        "\nLa strategia AA non compare nei risultati "
        "per supporto perche' le sue previsioni "
        "OOF individuali non sono disponibili."
    )

    return riepilogo


# ---------------------------------------------------------
# 12. FUNZIONE COMUNE PER SALVARE I GRAFICI
# ---------------------------------------------------------

# La funzione condivisa è importata all'inizio dello script.

# ---------------------------------------------------------
# 13. GRAFICO DELLE PRESTAZIONI PREDITTIVE
# ---------------------------------------------------------

def grafico_prestazioni(riepilogo, percorso):
    """Confronta MAE e RMSE."""

    strategie = list(STRATEGIE)
    etichette = [
        f"{s}\n{STRATEGIE[s]}"
        for s in STRATEGIE
    ]
    fig = barre_prestazioni(
        riepilogo, strategie, etichette,
        dimensioni=(15, 8), larghezza=0.35,
        titolo=("Prestazioni predittive dopo la riduzione "
        "delle ridondanze categoriche"),
        dimensione_titolo=15, formato="%.2f", padding=4,
    )

    salva_grafico(
        fig,
        percorso,
        "GroupKFold a 5 fold - Metriche OOF. "
        "Centratura numerica Z. "
        "Riferimento AA da precedente esecuzione."
    )


# ---------------------------------------------------------
# 14. GRAFICO DELLA DIMENSIONALITA'
# ---------------------------------------------------------

def grafico_dimensionalita(
    riepilogo,
    percorso
):
    """Confronta il numero medio di caratteristiche."""

    etichette = [
        f"{s}\n{STRATEGIE[s]}"
        for s in STRATEGIE
    ]

    valori = [
        riepilogo[s]["feature_medie"]
        for s in STRATEGIE
    ]

    fig, ax = plt.subplots(
        figsize=(15, 8)
    )

    # Rappresenta il numero medio di colonne
    # ottenuto nei cinque fold.
    barre = ax.bar(
        etichette,
        valori,
        color=[
            "#E0A052",
            "#487EAF",
            "#487EAF",
            "#487EAF",
            "#487EAF"
        ]
    )

    ax.bar_label(
        barre,
        fmt="%.1f",
        padding=4
    )

    ax.set_title(
        "Riduzione della dimensionalità "
        "delle caratteristiche categoriche",
        fontsize=15,
        fontweight="bold"
    )

    ax.set_ylabel(
        "Numero medio di caratteristiche complessive"
    )

    ax.set_ylim(
        0,
        max(valori) * 1.18
    )

    ax.grid(axis="y", alpha=0.25)

    ax.set_axisbelow(True)

    salva_grafico(
        fig,
        percorso,
        "Media sui cinque fold. "
        "Tutte le configurazioni mantengono "
        "le otto caratteristiche numeriche."
    )


# ---------------------------------------------------------
# 15. GRAFICO DEL COMPROMESSO ACCURATEZZA-DIMENSIONALITA'
# ---------------------------------------------------------

def grafico_compromesso(
    riepilogo,
    percorso
):
    """Confronta accuratezza e dimensionalità."""

    fig, ax = plt.subplots(
        figsize=(12, 8)
    )

    # Rappresenta ciascuna configurazione mediante
    # dimensionalità media e MAE OOF.
    for strategia, dati in riepilogo.items():

        colore = (
            "#E0A052"
            if strategia == "AA"
            else "#174A7E"
        )

        ax.scatter(
            dati["feature_medie"],
            dati["mae"],
            s=110,
            color=colore
        )

        # Differenzia la posizione delle etichette
        # per le configurazioni potenzialmente vicine.
        spostamento = {
            "AA": (-12, 12),
            "AB": (-12, -18),
            "AC": (12, 12),
            "AD": (12, 12),
            "AE": (12, -18)
        }[strategia]

        ax.annotate(
            strategia,
            (
                dati["feature_medie"],
                dati["mae"]
            ),
            xytext=spostamento,
            textcoords="offset points",
            ha="right" if strategia in (
                "AA", "AB"
            ) else "left",
            fontsize=11,
            fontweight="bold"
        )

    ax.set_title(
        "Compromesso tra accuratezza predittiva "
        "e riduzione delle ridondanze categoriche",
        fontsize=15,
        fontweight="bold"
    )

    ax.set_xlabel(
        "Numero medio di caratteristiche"
    )

    ax.set_ylabel(
        "MAE out-of-fold (USD)"
    )

    ax.margins(x=0.12, y=0.20)

    ax.grid(alpha=0.25)

    salva_grafico(
        fig,
        percorso,
        "Metriche OOF sul training set. "
        "Scala verticale adattata "
        "per evidenziare le differenze."
    )


# ---------------------------------------------------------
# 16. GRAFICO DEL COSTO COMPUTAZIONALE
# ---------------------------------------------------------

def grafico_tempi(riepilogo, percorso):
    """Confronta i tempi di valutazione."""

    strategie = list(STRATEGIE)
    etichette = [
        f"{s}\n{STRATEGIE[s]}"
        for s in STRATEGIE
    ]
    colori = [
            "#E0A052",
            "#487EAF",
            "#487EAF",
            "#487EAF",
            "#487EAF"
        ]
    fig = barre_tempi(
        riepilogo, strategie, etichette,
        chiave_tempo='tempo_totale', colori=colori, dimensioni=(15, 8),
        titolo=("Costo computazionale dopo la riduzione "
        "delle ridondanze categoriche"),
        dimensione_titolo=15, formato="%.2f s",
        ylabel='Tempo per cinque fold (secondi)',
        margine=1.18,
    )

    salva_grafico(
        fig,
        percorso,
        "Il riferimento AA proviene dalla precedente esecuzione.\n"
        "I nuovi tempi includono preprocessing, "
        "selezione, addestramento e previsione."
    )


# ---------------------------------------------------------
# 17. GRAFICO DEGLI ERRORI PER SUPPORTO CATEGORICO
# ---------------------------------------------------------

def grafico_supporto(riepilogo, percorso):
    """Confronta gli errori nei gruppi di supporto."""

    # Esclude dal grafico i gruppi privi
    # di osservazioni.
    gruppi = [
        gruppo
        for gruppo, dati in riepilogo.items()
        if dati["numero"] > 0
    ]

    etichette = [
        f"{riepilogo[g]['nome']}\n"
        f"(n={riepilogo[g]['numero']:,})"
        for g in gruppi
    ]

    posizioni = np.arange(
        len(gruppi)
    )

    larghezza = 0.19

    colori = [
        "#174A7E",
        "#83B5DB",
        "#E0A052",
        "#269B72"
    ]

    fig, ax = plt.subplots(
        figsize=(15, 8)
    )

    valori_complessivi = []

    # Rappresenta il MAE delle nuove strategie
    # separatamente per ciascun gruppo.
    for indice, strategia in enumerate(
        NUOVE_STRATEGIE
    ):

        valori = [
            riepilogo[g]["metriche"][strategia]
            for g in gruppi
        ]

        valori_complessivi.extend(
            valori
        )

        barre = ax.bar(
            posizioni
            + (indice - 1.5) * larghezza,
            valori,
            larghezza,
            label=strategia,
            color=colori[indice]
        )

        ax.bar_label(
            barre,
            fmt="%.0f",
            padding=4,
            fontsize=9
        )

    ax.set_xticks(
        posizioni,
        labels=etichette
    )

    ax.set_title(
        "Errore di previsione in funzione "
        "del supporto delle categorie di allestimento",
        fontsize=15,
        fontweight="bold"
    )

    ax.set_ylabel(
        "MAE (USD)"
    )

    ax.set_ylim(
        0,
        max(valori_complessivi) * 1.20
    )

    ax.legend(ncol=4)

    ax.grid(axis="y", alpha=0.25)

    ax.set_axisbelow(True)

    salva_grafico(
        fig,
        percorso,
        "Supporto calcolato sul training del fold "
        "dopo il raggruppamento delle categorie rare.\n"
        "AA esclusa: previsioni OOF individuali "
        "non disponibili."
    )


# ---------------------------------------------------------
# 18. FUNZIONE PRINCIPALE
# ---------------------------------------------------------

def main():

    print("\nFEATURE ENGINEERING")

    print(
        "RIDUZIONE DELLA MULTICOLLINEARITA' CATEGORICA"
    )

    print("-" * 100)

    # Recupera lo stesso training set
    # utilizzato negli esperimenti precedenti.
    X_train, y_train, vin_train = (
        prepara_training()
    )

    assert len(X_train) == 447030

    assert len(X_train) == len(y_train)

    assert len(X_train) == len(vin_train)

    assert X_train.shape[1] == 12

    print(
        f"\nStrategia numerica: "
        f"{STRATEGIA_NUMERICA}"
    )

    print(
        f"Frequenza minima: {SOGLIA}"
    )

    print(
        f"Tolleranza: {TOLLERANZA:.0e}"
    )


    # -----------------------------------------------------
    # 19. ESECUZIONE DELLA CROSS-VALIDATION
    # -----------------------------------------------------

    inizio = perf_counter()

    risultati, gruppi = valuta_strategie(
        X_train,
        y_train,
        vin_train
    )

    # Calcola le metriche complessive.
    riepilogo = calcola_riepilogo(
        risultati,
        y_train
    )

    confronta_risultati(
        riepilogo
    )

    # Analizza il comportamento delle strategie
    # in funzione del supporto categorico.
    risultati_supporto = (
        analizza_errori_supporto(
            risultati,
            y_train,
            gruppi
        )
    )

    tempo_effettivo = (
        perf_counter() - inizio
    )


    # -----------------------------------------------------
    # 20. CREAZIONE DEI GRAFICI
    # -----------------------------------------------------

    cartella = (
        CARTELLA_PROGETTO / "risultati"
    )

    cartella.mkdir(exist_ok=True)

    # Definisce i percorsi dei nuovi grafici.
    file_prestazioni = (
        cartella
        / "prestazioni_riduzione_categoriche.png"
    )

    file_dimensionalita = (
        cartella
        / "dimensionalita_riduzione_categoriche.png"
    )

    file_compromesso = (
        cartella
        / "compromesso_riduzione_categoriche.png"
    )

    file_tempi = (
        cartella
        / "tempi_riduzione_categoriche.png"
    )

    file_supporto = (
        cartella
        / "errore_supporto_categorico.png"
    )

    # Genera i cinque grafici dell'esperimento.
    grafico_prestazioni(
        riepilogo,
        file_prestazioni
    )

    grafico_dimensionalita(
        riepilogo,
        file_dimensionalita
    )

    grafico_compromesso(
        riepilogo,
        file_compromesso
    )

    grafico_tempi(
        riepilogo,
        file_tempi
    )

    grafico_supporto(
        risultati_supporto,
        file_supporto
    )


    # -----------------------------------------------------
    # 21. CONFERMA DEL COMPLETAMENTO
    # -----------------------------------------------------

    print("\nGrafici salvati in:")

    print(file_prestazioni)
    print(file_dimensionalita)
    print(file_compromesso)
    print(file_tempi)
    print(file_supporto)

    print(
        "\nNuovi modelli predittivi addestrati:",
        len(NUOVE_STRATEGIE) * NUMERO_FOLD
    )

    print(
        "Operazioni complete di preprocessing:",
        NUMERO_FOLD
    )

    print(
        f"Tempo effettivo delle nuove valutazioni: "
        f"{tempo_effettivo:.2f} secondi"
    )

    print(
        "La strategia AA non e' stata "
        "nuovamente addestrata."
    )

    print(
        "Le matrici categoriche sono rimaste sparse."
    )

    print(
        "Le otto caratteristiche numeriche "
        "sono state mantenute."
    )

    print(
        "Il rango esatto della matrice complessiva "
        "non e' stato calcolato."
    )

    print(
        "Il dataset filtrato non e' stato modificato."
    )

    print(
        "Il test set non e' stato utilizzato."
    )


# Esegue la funzione principale soltanto quando
# lo script viene avviato direttamente.
if __name__ == "__main__":
    main()

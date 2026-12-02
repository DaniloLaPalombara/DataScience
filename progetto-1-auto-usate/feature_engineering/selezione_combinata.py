
import csv

from itertools import combinations
from time import perf_counter

import matplotlib.pyplot as plt
import numpy as np

from scipy.sparse import hstack
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupKFold


# ---------------------------------------------------------
# 1. IMPORTAZIONE DELLE FUNZIONI GIA' IMPLEMENTATE
# ---------------------------------------------------------

# Recupera le impostazioni generali del progetto
# e la funzione di calcolo delle metriche.
from gestione_percorrenze import (
    CARTELLA_PROGETTO,
    NUMERO_FOLD,
    calcola_metriche
)

# Recupera il training set con la suddivisione
# originale delle vendite per VIN.
from ottimizzazione_soglia import prepara_training

# Riutilizza il preprocessing condiviso della
# precedente Feature Ablation categorica.
from selezione_feature_categoriche import prepara_fold

# Riutilizza la funzione di salvataggio dei grafici.
from selezione_feature_numeriche import salva_grafico


# ---------------------------------------------------------
# 2. PARAMETRI DELL'ESPERIMENTO
# ---------------------------------------------------------

TOLLERANZA = 1e-6

SOGLIA_PEGGIORAMENTO = 0.5

MAE_STORICO = 1891.52

RMSE_STORICO = 3036.56

NUMERO_NUMERICHE = 8

# Ordine delle caratteristiche numeriche
# nella configurazione AB con centratura Z.
NOMI_NUMERICHE = [
    "eta_veicolo",
    "log_odometer",
    "condition_score",
    "odometer_sospetto",
    "condition_mancante",
    "percorrenza_annua",
    "eta_quadrato",
    "eta_condizione"
]

# Associa le caratteristiche numeriche candidate
# agli indici delle rispettive colonne.
CANDIDATE_NUMERICHE = {
    "P": NOMI_NUMERICHE.index("odometer_sospetto"),
    "I": NOMI_NUMERICHE.index("eta_condizione")
}

# Associa le caratteristiche categoriche candidate
# ai blocchi della codifica One-Hot.
CANDIDATE_CATEGORICHE = {
    "T": "transmission",
    "G": "state"
}

# Definisce i nomi completi delle candidate.
NOMI_CANDIDATE = {
    "P": "Indicatore percorrenza sospetta",
    "I": "Interazione eta-condizione",
    "T": "Trasmissione",
    "G": "Area geografica"
}


# ---------------------------------------------------------
# 3. GENERAZIONE DELLE CONFIGURAZIONI
# ---------------------------------------------------------

def genera_strategie():
    """Genera tutte le combinazioni delle quattro candidate."""

    # Definisce l'ordine delle caratteristiche.
    candidate = ["P", "I", "T", "G"]

    # La combinazione vuota rappresenta
    # il modello completo di riferimento.
    combinazioni = [()]

    # Genera tutte le possibili rimozioni:
    # singole, doppie, triple e quadruple.
    for numero in range(1, len(candidate) + 1):

        combinazioni.extend(
            combinations(candidate, numero)
        )

    # Assegna un identificativo a ogni configurazione.
    identificativi = [
        "AV", "AW", "AX", "AY", "AZ",
        "BA", "BB", "BC", "BD", "BE", "BF",
        "BG", "BH", "BI", "BJ", "BK"
    ]

    strategie = dict(
        zip(identificativi, combinazioni)
    )

    # Verifica di avere esattamente 2^4 configurazioni.
    assert len(strategie) == 16

    assert len(set(strategie.values())) == 16

    return strategie


STRATEGIE = genera_strategie()


# ---------------------------------------------------------
# 4. RECUPERO DEI SOTTOGRUPPI ORIGINALI
# ---------------------------------------------------------

def recupera_sottogruppi(y, vin):
    """Identifica le osservazioni problematiche originali."""

    # Utilizza il dataset filtrato senza modificarlo.
    percorso = (
        CARTELLA_PROGETTO
        / "dati"
        / "vendite_filtrate.csv"
    )

    # Normalizza i VIN soltanto per verificare
    # la corrispondenza tra le osservazioni.
    vin_attesi = [
        str(valore).strip().upper()
        for valore in vin
    ]

    insieme_vin = set(vin_attesi)

    vin_letti = []

    prezzi_letti = []

    percorrenze = []

    condizioni_mancanti = []

    # Rilegge le vendite originali per identificare
    # i sottogruppi prima delle imputazioni.
    with percorso.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        lettore = csv.DictReader(file)

        for riga in lettore:

            codice_vin = (
                riga["vin"].strip().upper()
            )

            # Esclude tutte le vendite appartenenti
            # ai VIN del test set.
            if codice_vin not in insieme_vin:
                continue

            vin_letti.append(codice_vin)

            prezzi_letti.append(
                float(riga["sellingprice"])
            )

            odometer = riga["odometer"].strip()

            # Una percorrenza originariamente assente
            # viene rappresentata mediante NaN.
            percorrenze.append(
                float(odometer)
                if odometer
                else np.nan
            )

            condizioni_mancanti.append(
                riga["condition"].strip() == ""
            )

    # Verifica che il numero di osservazioni coincida
    # con quello del training set.
    assert len(vin_letti) == len(y)

    # Verifica la corrispondenza dell'ordine dei VIN.
    #
    # Interrompe l'esecuzione se le osservazioni
    # non sono correttamente allineate.
    assert vin_letti == vin_attesi, (
        "Ordine dei VIN non corrispondente."
    )

    # Verifica anche la corrispondenza dei prezzi.
    assert np.array_equal(
        np.asarray(prezzi_letti),
        y
    ), "Ordine dei prezzi non corrispondente."

    percorrenze = np.asarray(
        percorrenze,
        dtype=float
    )

    condizioni_mancanti = np.asarray(
        condizioni_mancanti,
        dtype=bool
    )

    # Identifica le letture sospette già studiate.
    odometer_1 = percorrenze == 1

    odometer_999999 = percorrenze == 999999

    sospette = odometer_1 | odometer_999999

    mancanti = np.isnan(percorrenze)

    # Costruisce i sottogruppi di interesse.
    #
    # Alcuni gruppi possono sovrapporsi perché
    # descrivono problemi differenti.
    sottogruppi = {
        "Percorrenze sospette": sospette,

        "Odometer = 1": odometer_1,

        "Odometer = 999999": odometer_999999,

        "Altre percorrenze": ~sospette,

        "Condizione mancante": condizioni_mancanti,

        "Percorrenza mancante": mancanti,

        "Entrambi mancanti": (
            mancanti & condizioni_mancanti
        ),

        "Entrambi disponibili": (
            ~mancanti & ~condizioni_mancanti
        )
    }

    # Verifica la riproducibilita' dei conteggi
    # rispetto agli esperimenti precedenti.
    assert sospette.sum() == 1105

    assert odometer_1.sum() == 1050

    assert odometer_999999.sum() == 55

    assert mancanti.sum() == 75

    assert condizioni_mancanti.sum() == 9474

    assert (
        mancanti & condizioni_mancanti
    ).sum() == 53

    print("\nVERIFICA DEI SOTTOGRUPPI")

    print("-" * 75)

    for nome, maschera in sottogruppi.items():

        print(
            f"{nome:<35}"
            f"{int(maschera.sum()):>10}"
        )

    return sottogruppi


# ---------------------------------------------------------
# 5. SELEZIONE COMBINATA DELLE COLONNE
# ---------------------------------------------------------

def seleziona_caratteristiche(
    colonne_ab,
    colonne_per_blocco,
    rimozioni
):
    """Determina le colonne numeriche e categoriche."""

    # Parte dalle otto caratteristiche numeriche.
    numeriche = np.arange(
        NUMERO_NUMERICHE
    )

    # Parte dalle colonne categoriche della
    # configurazione AB.
    categoriche = np.asarray(
        colonne_ab,
        dtype=int
    ).copy()

    # Applica tutte le rimozioni previste
    # dalla configurazione corrente.
    for caratteristica in rimozioni:

        if caratteristica in CANDIDATE_NUMERICHE:

            indice = CANDIDATE_NUMERICHE[
                caratteristica
            ]

            # Elimina una singola colonna numerica.
            numeriche = numeriche[
                numeriche != indice
            ]

        elif caratteristica in CANDIDATE_CATEGORICHE:

            nome_blocco = (
                CANDIDATE_CATEGORICHE[
                    caratteristica
                ]
            )

            colonne_rimosse = (
                colonne_per_blocco[nome_blocco]
            )

            # Elimina l'intero blocco categorico.
            categoriche = categoriche[
                ~np.isin(
                    categoriche,
                    colonne_rimosse
                )
            ]

        else:

            raise ValueError(
                f"Caratteristica sconosciuta: "
                f"{caratteristica}"
            )

    # Verifica l'assenza di colonne duplicate.
    assert len(np.unique(numeriche)) == len(numeriche)

    assert len(np.unique(categoriche)) == len(categoriche)

    return numeriche, categoriche


# ---------------------------------------------------------
# 6. COSTRUZIONE DELLE MATRICI SPARSE
# ---------------------------------------------------------

def costruisci_matrice(
    numeriche,
    categoriche,
    indici_numerici,
    indici_categorici
):
    """Unisce le caratteristiche mantenute."""

    # Seleziona le colonne numeriche e categoriche
    # senza convertire la matrice complessiva
    # in una rappresentazione densa.
    matrice = hstack(
        [
            numeriche[:, indici_numerici],

            categoriche[:, indici_categorici]
        ],
        format="csr"
    )

    # Elimina gli eventuali zeri espliciti.
    matrice.eliminate_zeros()

    # Verifica la dimensionalita' finale.
    assert matrice.shape[1] == (
        len(indici_numerici)
        + len(indici_categorici)
    )

    # Verifica l'assenza di valori non validi.
    assert np.isfinite(matrice.data).all()

    return matrice


# ---------------------------------------------------------
# 7. INIZIALIZZAZIONE DEI RISULTATI
# ---------------------------------------------------------

def inizializza_risultati(numero_vendite):
    """Prepara le strutture dei risultati OOF."""

    risultati = {}

    for strategia in STRATEGIE:

        risultati[strategia] = {

            # Conserva una previsione per ogni vendita
            # appartenente al training set.
            "previsioni": np.full(
                numero_vendite,
                np.nan
            ),

            # Verifica che ogni osservazione venga
            # validata esattamente una volta.
            "validazioni": np.zeros(
                numero_vendite,
                dtype=np.uint8
            ),

            # Conserva le metriche dei singoli fold.
            "metriche_fold": [],

            # Registra le dimensionalita' ottenute.
            "feature_fold": [],

            # Registra il costo delle operazioni.
            "tempo_preprocessing": 0.0,

            "tempo_selezione": 0.0,

            "tempo_addestramento": 0.0,

            "tempo_previsione": 0.0
        }

    return risultati


# ---------------------------------------------------------
# 8. CROSS-VALIDATION DELLE CONFIGURAZIONI
# ---------------------------------------------------------

def valuta_strategie(X, y, vin):
    """Valuta tutte le combinazioni mediante GroupKFold."""

    validazione = GroupKFold(
        n_splits=NUMERO_FOLD
    )

    risultati = inizializza_risultati(
        len(y)
    )

    # Utilizza gli stessi fold per tutte le strategie.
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

        print(
            f"Vendite addestramento: "
            f"{len(indici_train)}"
        )

        print(
            f"Vendite validazione: "
            f"{len(indici_val)}"
        )

        # Riproduce il preprocessing della
        # configurazione AB una sola volta per fold.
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

        # Verifica la struttura del blocco numerico.
        assert numeriche_train.shape[1] == 8

        assert numeriche_val.shape[1] == 8

        y_train = y[indici_train]

        y_val = y[indici_val]

        # Valuta tutte le sedici configurazioni
        # utilizzando lo stesso preprocessing.
        for posizione, (
            strategia,
            rimozioni
        ) in enumerate(
            STRATEGIE.items(),
            start=1
        ):

            print(
                f"\nSTRATEGIA {strategia} "
                f"({posizione}/{len(STRATEGIE)})"
            )

            print("-" * 75)

            print(
                "Caratteristiche rimosse:",
                ", ".join(rimozioni)
                if rimozioni
                else "Nessuna"
            )

            inizio = perf_counter()

            # Individua le colonne mantenute.
            (
                indici_numerici,
                indici_categorici
            ) = seleziona_caratteristiche(
                colonne_ab,
                colonne_per_blocco,
                rimozioni
            )

            # Costruisce le matrici specifiche
            # della configurazione corrente.
            matrice_train = costruisci_matrice(
                numeriche_train,
                categoriche_train,
                indici_numerici,
                indici_categorici
            )

            matrice_val = costruisci_matrice(
                numeriche_val,
                categoriche_val,
                indici_numerici,
                indici_categorici
            )

            assert matrice_train.shape[1] == (
                matrice_val.shape[1]
            )

            if strategia == "AV":

                # Il riferimento deve mantenere
                # tutte le caratteristiche AB.
                assert matrice_train.shape[1] == (
                    feature_riferimento
                )

            tempo_selezione = (
                perf_counter() - inizio
            )

            # Utilizza la regressione lineare con
            # la tolleranza precedentemente selezionata.
            modello = LinearRegression(
                tol=TOLLERANZA
            )

            # Addestra il modello esclusivamente
            # sulle osservazioni del training del fold.
            inizio = perf_counter()

            modello.fit(
                matrice_train,
                y_train
            )

            tempo_addestramento = (
                perf_counter() - inizio
            )

            # Genera le previsioni sul fold
            # di validazione.
            inizio = perf_counter()

            previsioni = modello.predict(
                matrice_val
            )

            tempo_previsione = (
                perf_counter() - inizio
            )

            assert np.isfinite(previsioni).all()

            # Calcola le metriche senza correggere
            # artificialmente le previsioni negative.
            metriche = calcola_metriche(
                y_val,
                previsioni
            )

            risultato = risultati[strategia]

            # Registra le previsioni nelle posizioni
            # originali delle osservazioni validate.
            risultato["previsioni"][
                indici_val
            ] = previsioni

            risultato["validazioni"][
                indici_val
            ] += 1

            risultato["metriche_fold"].append(
                metriche
            )

            risultato["feature_fold"].append(
                matrice_train.shape[1]
            )

            # Attribuisce il preprocessing condiviso
            # a ogni configurazione per calcolare
            # il costo equivalente autonomo.
            risultato["tempo_preprocessing"] += (
                tempo_preprocessing
            )

            risultato["tempo_selezione"] += (
                tempo_selezione
            )

            risultato["tempo_addestramento"] += (
                tempo_addestramento
            )

            risultato["tempo_previsione"] += (
                tempo_previsione
            )

            print(
                f"Feature mantenute: "
                f"{matrice_train.shape[1]}"
            )

            print(
                f"MAE: {metriche['mae']:.2f} USD"
            )

            print(
                f"RMSE: {metriche['rmse']:.2f} USD"
            )

            print(
                f"R2: {metriche['r2']:.4f}"
            )

            print(
                "Previsioni negative:",
                int((previsioni < 0).sum())
            )

            print(
                f"Tempo addestramento: "
                f"{tempo_addestramento:.2f} s"
            )

            # Libera la memoria prima di passare
            # alla configurazione successiva.
            del matrice_train
            del matrice_val
            del modello

        # Libera le matrici condivise prima
        # di iniziare il fold successivo.
        del numeriche_train
        del numeriche_val
        del categoriche_train
        del categoriche_val

    return risultati


# ---------------------------------------------------------
# 9. CALCOLO DELLE METRICHE COMPLESSIVE
# ---------------------------------------------------------

def calcola_riepilogo(
    risultati,
    y,
    sottogruppi
):
    """Calcola le metriche aggregate e per sottogruppo."""

    riepilogo = {}

    for strategia, risultato in risultati.items():

        # Verifica che ogni vendita sia stata
        # utilizzata esattamente una volta
        # come osservazione di validazione.
        assert (
            risultato["validazioni"] == 1
        ).all()

        previsioni = risultato["previsioni"]

        assert np.isfinite(previsioni).all()

        metriche = calcola_metriche(
            y,
            previsioni
        )

        # Calcola gli errori assoluti individuali.
        errori = np.abs(
            y - previsioni
        )

        # Valuta separatamente tutti i sottogruppi.
        metriche_gruppi = {}

        for nome, maschera in sottogruppi.items():

            assert maschera.sum() > 0

            metriche_gruppi[nome] = {

                "numero": int(
                    maschera.sum()
                ),

                "mae": float(
                    errori[maschera].mean()
                ),

                "negative": int(
                    (
                        previsioni[maschera] < 0
                    ).sum()
                )
            }

        # Calcola la variabilita' del MAE
        # tra i cinque fold.
        deviazione_mae = np.std([
            dati["mae"]
            for dati in risultato["metriche_fold"]
        ])

        # Somma i tempi delle singole operazioni.
        tempo_equivalente = (
            risultato["tempo_preprocessing"]
            + risultato["tempo_selezione"]
            + risultato["tempo_addestramento"]
            + risultato["tempo_previsione"]
        )

        riepilogo[strategia] = {

            "mae": metriche["mae"],

            "rmse": metriche["rmse"],

            "r2": metriche["r2"],

            "deviazione_mae": deviazione_mae,

            "feature_medie": float(
                np.mean(
                    risultato["feature_fold"]
                )
            ),

            "negative": int(
                (previsioni < 0).sum()
            ),

            "tempo_equivalente": tempo_equivalente,

            "tempo_addestramento":
                risultato["tempo_addestramento"],

            "sottogruppi": metriche_gruppi
        }

    return riepilogo


# ---------------------------------------------------------
# 10. CONTROLLO DI RIPRODUCIBILITA'
# ---------------------------------------------------------

def verifica_riferimento(riepilogo):
    """Confronta AV con il precedente riferimento AB."""

    riferimento = riepilogo["AV"]

    differenza_mae = abs(
        riferimento["mae"] - MAE_STORICO
    )

    differenza_rmse = abs(
        riferimento["rmse"] - RMSE_STORICO
    )

    print("\nCONTROLLO DI RIPRODUCIBILITA'")

    print("-" * 95)

    print(
        f"MAE storico AB: {MAE_STORICO:.2f} USD"
    )

    print(
        f"MAE attuale AV: "
        f"{riferimento['mae']:.2f} USD"
    )

    print(
        f"Differenza MAE: "
        f"{differenza_mae:.4f} USD"
    )

    print(
        f"Differenza RMSE: "
        f"{differenza_rmse:.4f} USD"
    )

    # Consente piccole differenze dovute
    # alla precisione numerica e all'arrotondamento
    # delle metriche storiche.
    assert differenza_mae <= 0.10, (
        "MAE di riferimento non riprodotto."
    )

    assert differenza_rmse <= 0.10, (
        "RMSE di riferimento non riprodotto."
    )

    assert np.isclose(
        riferimento["feature_medie"],
        3545.2,
        atol=0.01,
        rtol=0
    ), "Dimensionalita' di riferimento non riprodotta."

    print(
        "Controllo di riproducibilita' superato."
    )


# ---------------------------------------------------------
# 11. CONFRONTO CON IL NUOVO RIFERIMENTO
# ---------------------------------------------------------

def confronta_strategie(
    riepilogo,
    risultati
):
    """Confronta le configurazioni con il riferimento AV."""

    riferimento = riepilogo["AV"]

    # Calcola la soglia utilizzando il riferimento
    # realmente riaddestrato nello stesso esperimento.
    mae_massimo = (
        riferimento["mae"]
        * (
            1 + SOGLIA_PEGGIORAMENTO / 100
        )
    )

    print("\nCONFRONTO FINALE DELLE STRATEGIE")

    print("-" * 150)

    print(
        f"{'Strategia':<12}"
        f"{'Rimozioni':<16}"
        f"{'Feature':>12}"
        f"{'MAE OOF':>13}"
        f"{'RMSE OOF':>13}"
        f"{'R2 OOF':>10}"
        f"{'Dev. MAE':>12}"
        f"{'Negative':>12}"
        f"{'Delta MAE %':>15}"
        f"{'Tempo (s)':>12}"
    )

    ammissibili = []

    for strategia, dati in riepilogo.items():

        # Calcola le variazioni rispetto ad AV.
        dati["delta_mae"] = (
            dati["mae"]
            - riferimento["mae"]
        )

        dati["delta_mae_percentuale"] = (
            dati["delta_mae"]
            / riferimento["mae"]
            * 100
        )

        dati["delta_rmse"] = (
            dati["rmse"]
            - riferimento["rmse"]
        )

        dati["delta_negative"] = (
            dati["negative"]
            - riferimento["negative"]
        )

        dati["feature_eliminate"] = (
            riferimento["feature_medie"]
            - dati["feature_medie"]
        )

        dati["ammissibile"] = (
            dati["mae"] <= mae_massimo
        )

        # Calcola le differenze appaiate del MAE:
        # ciascun fold viene confrontato con
        # lo stesso fold del riferimento.
        mae_fold_riferimento = np.asarray([
            m["mae"]
            for m in risultati["AV"]["metriche_fold"]
        ])

        mae_fold_attuale = np.asarray([
            m["mae"]
            for m in risultati[
                strategia
            ]["metriche_fold"]
        ])

        differenze_fold = (
            mae_fold_attuale
            - mae_fold_riferimento
        )

        dati["delta_fold_medio"] = float(
            differenze_fold.mean()
        )

        dati["delta_fold_minimo"] = float(
            differenze_fold.min()
        )

        dati["delta_fold_massimo"] = float(
            differenze_fold.max()
        )

        if dati["ammissibile"]:

            ammissibili.append(strategia)

        etichetta = (
            "+".join(STRATEGIE[strategia])
            or "Nessuna"
        )

        print(
            f"{strategia:<12}"
            f"{etichetta:<16}"
            f"{dati['feature_medie']:>12.2f}"
            f"{dati['mae']:>13.2f}"
            f"{dati['rmse']:>13.2f}"
            f"{dati['r2']:>10.4f}"
            f"{dati['deviazione_mae']:>12.2f}"
            f"{dati['negative']:>12}"
            f"{dati['delta_mae_percentuale']:>+15.4f}"
            f"{dati['tempo_equivalente']:>12.2f}"
        )

    print("\nCONFIGURAZIONI ENTRO LA SOGLIA DEL MAE")

    print("-" * 95)

    print(
        f"MAE massimo: {mae_massimo:.4f} USD"
    )

    # Ordina le configurazioni ammissibili
    # dalla meno alla piu' complessa.
    ammissibili.sort(
        key=lambda s: (
            riepilogo[s]["feature_medie"],
            riepilogo[s]["mae"]
        )
    )

    for strategia in ammissibili:

        dati = riepilogo[strategia]

        print(
            f"{strategia}: "
            f"MAE={dati['mae']:.2f} USD | "
            f"Feature={dati['feature_medie']:.2f} | "
            f"Negative={dati['negative']}"
        )

    # Identifica separatamente le configurazioni
    # migliori secondo criteri differenti.
    migliore_mae = min(
        riepilogo,
        key=lambda s: riepilogo[s]["mae"]
    )

    migliore_dimensione = min(
        ammissibili,
        key=lambda s: (
            riepilogo[s]["feature_medie"],
            riepilogo[s]["mae"]
        )
    )

    print(
        "\nStrategia con MAE minimo:",
        migliore_mae
    )

    print(
        "Strategia ammissibile con meno feature:",
        migliore_dimensione
    )

    # Queste indicazioni non costituiscono
    # ancora la selezione definitiva.
    return ammissibili, mae_massimo


# ---------------------------------------------------------
# 12. ANALISI DEGLI ERRORI PER SOTTOGRUPPO
# ---------------------------------------------------------

def mostra_sottogruppi(
    riepilogo,
    sottogruppi
):
    """Confronta gli errori dei gruppi problematici."""

    riferimento = riepilogo["AV"]

    for nome, maschera in sottogruppi.items():

        print("\nSOTTOGRUPPO:", nome)

        print(
            "Numero osservazioni:",
            int(maschera.sum())
        )

        print("-" * 95)

        print(
            f"{'Strategia':<12}"
            f"{'MAE':>15}"
            f"{'Delta MAE':>15}"
            f"{'Delta MAE %':>18}"
            f"{'Negative':>12}"
        )

        mae_riferimento = riferimento[
            "sottogruppi"
        ][nome]["mae"]

        for strategia, dati in riepilogo.items():

            metriche = dati[
                "sottogruppi"
            ][nome]

            delta = (
                metriche["mae"]
                - mae_riferimento
            )

            percentuale = (
                delta / mae_riferimento * 100
                if mae_riferimento > 0
                else np.nan
            )

            print(
                f"{strategia:<12}"
                f"{metriche['mae']:>15.2f}"
                f"{delta:>+15.2f}"
                f"{percentuale:>+18.4f}"
                f"{metriche['negative']:>12}"
            )


# ---------------------------------------------------------
# 13. CONFRONTO APPAIATO TRA I FOLD
# ---------------------------------------------------------

def mostra_differenze_fold(riepilogo):
    """Mostra la stabilita' delle variazioni del MAE."""

    print("\nDIFFERENZE APPAIATE RISPETTO AD AV")

    print("-" * 95)

    print(
        f"{'Strategia':<15}"
        f"{'Delta medio':>18}"
        f"{'Delta minimo':>18}"
        f"{'Delta massimo':>18}"
    )

    for strategia, dati in riepilogo.items():

        print(
            f"{strategia:<15}"
            f"{dati['delta_fold_medio']:>+18.4f}"
            f"{dati['delta_fold_minimo']:>+18.4f}"
            f"{dati['delta_fold_massimo']:>+18.4f}"
        )


# ---------------------------------------------------------
# 14. SALVATAGGIO DEI RISULTATI NUMERICI
# ---------------------------------------------------------

def salva_risultati_csv(
    riepilogo,
    risultati,
    sottogruppi,
    cartella
):
    """Salva le metriche per le analisi successive."""

    # Salva le metriche aggregate per evitare
    # di ripetere gli addestramenti quando
    # sara' necessario produrre altri grafici.
    percorso = (
        cartella
        / "risultati_selezione_combinata.csv"
    )

    campi = [
        "strategia",
        "rimozioni",
        "mae",
        "rmse",
        "r2",
        "deviazione_mae",
        "feature_medie",
        "feature_eliminate",
        "negative",
        "delta_negative",
        "delta_mae",
        "delta_mae_percentuale",
        "delta_rmse",
        "ammissibile",
        "tempo_equivalente",
        "tempo_addestramento",
        "delta_fold_medio",
        "delta_fold_minimo",
        "delta_fold_massimo"
    ]

    with percorso.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        scrittore = csv.DictWriter(
            file,
            fieldnames=campi
        )

        scrittore.writeheader()

        for strategia, dati in riepilogo.items():

            riga = {
                campo: dati[campo]
                for campo in campi
                if campo in dati
            }

            riga["strategia"] = strategia

            riga["rimozioni"] = (
                "+".join(STRATEGIE[strategia])
            )

            scrittore.writerow(riga)

    # Salva separatamente le metriche dei sottogruppi.
    percorso_gruppi = (
        cartella
        / "sottogruppi_selezione_combinata.csv"
    )

    with percorso_gruppi.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        scrittore = csv.writer(file)

        scrittore.writerow([
            "strategia",
            "sottogruppo",
            "numero_osservazioni",
            "mae",
            "delta_mae",
            "previsioni_negative"
        ])

        for strategia, dati in riepilogo.items():

            for nome in sottogruppi:

                gruppo = dati[
                    "sottogruppi"
                ][nome]

                mae_riferimento = riepilogo[
                    "AV"
                ]["sottogruppi"][nome]["mae"]

                scrittore.writerow([
                    strategia,
                    nome,
                    gruppo["numero"],
                    gruppo["mae"],
                    gruppo["mae"] - mae_riferimento,
                    gruppo["negative"]
                ])

    # Salva le metriche dei singoli fold
    # per consentire confronti appaiati futuri.
    percorso_fold = (
        cartella
        / "fold_selezione_combinata.csv"
    )

    with percorso_fold.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        scrittore = csv.writer(file)

        scrittore.writerow([
            "strategia",
            "fold",
            "mae",
            "rmse",
            "r2",
            "feature"
        ])

        for strategia, dati in risultati.items():

            for indice, metriche in enumerate(
                dati["metriche_fold"]
            ):

                scrittore.writerow([
                    strategia,
                    indice + 1,
                    metriche["mae"],
                    metriche["rmse"],
                    metriche["r2"],
                    dati["feature_fold"][indice]
                ])

    print("\nRisultati numerici salvati in:")

    print(percorso)

    print(percorso_gruppi)

    print(percorso_fold)


# ---------------------------------------------------------
# 15. GRAFICO DELLE PRESTAZIONI PREDITTIVE
# ---------------------------------------------------------

def grafico_prestazioni(
    riepilogo,
    cartella
):
    """Confronta MAE e RMSE delle sedici strategie."""

    strategie = list(STRATEGIE)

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
        figsize=(19, 9)
    )

    larghezza = 0.36

    # Utilizza barre affiancate per confrontare
    # le metriche delle diverse configurazioni.
    barre_mae = ax.bar(
        posizioni - larghezza / 2,
        mae,
        larghezza,
        label="MAE",
        color="#174A7E"
    )

    barre_rmse = ax.bar(
        posizioni + larghezza / 2,
        rmse,
        larghezza,
        label="RMSE",
        color="#83B5DB"
    )

    ax.bar_label(
        barre_mae,
        fmt="%.0f",
        fontsize=8,
        padding=3
    )

    ax.bar_label(
        barre_rmse,
        fmt="%.0f",
        fontsize=8,
        padding=3
    )

    etichette = [
        s + "\n" + (
            "+".join(STRATEGIE[s])
            or "Rif."
        )
        for s in strategie
    ]

    ax.set_xticks(
        posizioni,
        labels=etichette
    )

    ax.set_title(
        "Prestazioni predittive delle combinazioni "
        "di caratteristiche selezionate",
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
        cartella / "prestazioni_selezione_combinata.png",
        "GroupKFold a 5 fold - Metriche OOF sul training set.\n"
        "P: percorrenza sospetta; I: interazione eta-condizione; "
        "T: trasmissione; G: area geografica."
    )


# ---------------------------------------------------------
# 16. GRAFICO DELLA VARIAZIONE DEL MAE
# ---------------------------------------------------------

def grafico_variazione_mae(
    riepilogo,
    mae_massimo,
    cartella
):
    """Mostra quali combinazioni rispettano il criterio."""

    # Ordina le configurazioni per variazione del MAE.
    strategie = sorted(
        riepilogo,
        key=lambda s: riepilogo[s]["delta_mae"]
    )

    valori = [
        riepilogo[s]["delta_mae"]
        for s in strategie
    ]

    etichette = [
        s + " - " + (
            "+".join(STRATEGIE[s])
            or "Riferimento"
        )
        for s in strategie
    ]

    # Verde: configurazione ammissibile.
    # Rosso: configurazione oltre la soglia.
    # Arancione: riferimento.
    colori = [
        "#E0A052"
        if s == "AV"
        else "#269B72"
        if riepilogo[s]["ammissibile"]
        else "#C75B52"
        for s in strategie
    ]

    fig, ax = plt.subplots(
        figsize=(15, 11)
    )

    barre = ax.barh(
        etichette,
        valori,
        color=colori
    )

    ax.bar_label(
        barre,
        fmt="%+.2f",
        padding=4
    )

    ax.axvline(
        0,
        color="black",
        linewidth=0.8
    )

    # Inserisce il peggioramento massimo consentito.
    ax.axvline(
        mae_massimo - riepilogo["AV"]["mae"],
        color="#E0A052",
        linestyle="--",
        linewidth=2,
        label="Peggioramento massimo: 0,5%"
    )

    ax.invert_yaxis()

    ax.set_title(
        "Variazione del MAE dopo la rimozione "
        "combinata delle caratteristiche",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel(
        "Variazione del MAE rispetto ad AV (USD)"
    )

    ax.margins(x=0.20)

    ax.legend()

    ax.grid(
        axis="x",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    salva_grafico(
        fig,
        cartella / "variazione_mae_selezione_combinata.png",
        "Valori negativi: miglioramento. "
        "Valori positivi: peggioramento.\n"
        "Il riferimento AV e' stato riaddestrato "
        "negli stessi fold."
    )


# ---------------------------------------------------------
# 17. GRAFICO DEI SOTTOGRUPPI PROBLEMATICI
# ---------------------------------------------------------

def grafico_sottogruppi(
    riepilogo,
    ammissibili,
    cartella
):
    """Confronta gli errori nei sottogruppi principali."""

    gruppi = [
        "Odometer = 1",
        "Odometer = 999999",
        "Condizione mancante",
        "Percorrenza mancante",
        "Entrambi mancanti"
    ]

    # Visualizza soltanto le configurazioni
    # che rispettano il criterio del MAE globale.
    strategie = [
        "AV"
    ] + [
        s for s in ammissibili
        if s != "AV"
    ]

    # Costruisce una matrice delle variazioni
    # percentuali del MAE nei sottogruppi.
    matrice = np.zeros(
        (
            len(strategie),
            len(gruppi)
        )
    )

    for i, strategia in enumerate(strategie):

        for j, nome in enumerate(gruppi):

            mae_rif = riepilogo[
                "AV"
            ]["sottogruppi"][nome]["mae"]

            mae_attuale = riepilogo[
                strategia
            ]["sottogruppi"][nome]["mae"]

            matrice[i, j] = (
                (mae_attuale - mae_rif)
                / mae_rif * 100
                if mae_rif > 0
                else 0
            )

    fig, ax = plt.subplots(
        figsize=(
            14,
            max(6, len(strategie) * 0.55 + 3)
        )
    )

    # Utilizza una scala cromatica simmetrica:
    # verde per i miglioramenti,
    # rosso per i peggioramenti.
    limite = max(
        float(np.abs(matrice).max()),
        0.01
    )

    immagine = ax.imshow(
        matrice,
        cmap="RdYlGn_r",
        vmin=-limite,
        vmax=limite,
        aspect="auto"
    )

    etichette_gruppi = []

    for nome in gruppi:

        numero = riepilogo[
            "AV"
        ]["sottogruppi"][nome]["numero"]

        etichette_gruppi.append(
            f"{nome}\n(n={numero:,})"
            .replace(",", ".")
        )

    ax.set_xticks(
        np.arange(len(gruppi)),
        labels=etichette_gruppi
    )

    ax.set_yticks(
        np.arange(len(strategie)),
        labels=strategie
    )

    # Inserisce il valore percentuale
    # all'interno di ogni cella.
    for i in range(len(strategie)):

        for j in range(len(gruppi)):

            valore = matrice[i, j]

            colore = (
                "white"
                if abs(valore) > limite * 0.65
                else "black"
            )

            ax.text(
                j,
                i,
                f"{valore:+.2f}%",
                ha="center",
                va="center",
                color=colore,
                fontsize=10
            )

    barra = fig.colorbar(
        immagine,
        ax=ax
    )

    barra.set_label(
        "Variazione del MAE (%)"
    )

    ax.set_title(
        "Effetto della selezione combinata "
        "sugli errori dei sottogruppi problematici",
        fontsize=15,
        fontweight="bold"
    )

    ax.set_ylabel(
        "Strategia"
    )

    salva_grafico(
        fig,
        cartella / "errori_sottogruppi_selezione_combinata.png",
        "Sono rappresentate soltanto le configurazioni "
        "entro la soglia del MAE globale.\n"
        "I sottogruppi possono sovrapporsi. "
        "Interpretare con cautela i gruppi poco numerosi."
    )


# ---------------------------------------------------------
# 18. GRAFICO DELLE PREVISIONI NEGATIVE
# ---------------------------------------------------------

def grafico_negative(
    riepilogo,
    cartella
):
    """Confronta la plausibilita' delle previsioni."""

    strategie = list(STRATEGIE)

    valori = [
        riepilogo[s]["negative"]
        for s in strategie
    ]

    riferimento = riepilogo["AV"]["negative"]

    colori = [
        "#E0A052"
        if s == "AV"
        else "#C75B52"
        if riepilogo[s]["negative"] > riferimento
        else "#269B72"
        for s in strategie
    ]

    fig, ax = plt.subplots(
        figsize=(17, 8)
    )

    barre = ax.bar(
        strategie,
        valori,
        color=colori
    )

    ax.bar_label(
        barre,
        fmt="%.0f",
        padding=4,
        fontsize=9
    )

    ax.axhline(
        riferimento,
        linestyle="--",
        color="#174A7E",
        label="Riferimento AV"
    )

    ax.set_title(
        "Numero di previsioni negative dopo "
        "la selezione combinata delle caratteristiche",
        fontsize=15,
        fontweight="bold"
    )

    ax.set_xlabel(
        "Strategia"
    )

    ax.set_ylabel(
        "Numero di previsioni negative"
    )

    ax.set_ylim(
        0,
        max(valori) * 1.20
    )

    ax.legend()

    ax.grid(
        axis="y",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    salva_grafico(
        fig,
        cartella / "negative_selezione_combinata.png",
        "Previsioni OOF della regressione lineare "
        "sul training set.\n"
        "Non e' stata applicata alcuna correzione "
        "alle previsioni negative."
    )


# ---------------------------------------------------------
# 19. GRAFICO DELLA DIMENSIONALITA'
# ---------------------------------------------------------

def grafico_dimensionalita(
    riepilogo,
    cartella
):
    """Mostra il numero di colonne eliminate."""

    strategie = list(STRATEGIE)

    valori = [
        riepilogo[s]["feature_eliminate"]
        for s in strategie
    ]

    colori = [
        "#E0A052"
        if s == "AV"
        else "#269B72"
        if riepilogo[s]["ammissibile"]
        else "#487EAF"
        for s in strategie
    ]

    fig, ax = plt.subplots(
        figsize=(17, 8)
    )

    # Rappresenta le colonne eliminate anziche'
    # quelle mantenute per rendere visibili
    # anche le riduzioni di una sola caratteristica.
    barre = ax.bar(
        strategie,
        valori,
        color=colori
    )

    ax.bar_label(
        barre,
        fmt="%.0f",
        padding=4
    )

    ax.set_title(
        "Riduzione della dimensionalita' "
        "nelle configurazioni combinate",
        fontsize=15,
        fontweight="bold"
    )

    ax.set_xlabel(
        "Strategia"
    )

    ax.set_ylabel(
        "Numero medio di colonne eliminate"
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
        cartella / "dimensionalita_selezione_combinata.png",
        "Riduzione rispetto alla configurazione AV.\n"
        "Verde: configurazioni entro la soglia "
        "di peggioramento del MAE."
    )


# ---------------------------------------------------------
# 20. GRAFICO DEL COSTO COMPUTAZIONALE
# ---------------------------------------------------------

def grafico_tempi(
    riepilogo,
    cartella
):
    """Confronta il costo computazionale delle strategie."""

    strategie = list(STRATEGIE)

    valori = [
        riepilogo[s]["tempo_equivalente"]
        for s in strategie
    ]

    colori = [
        "#E0A052"
        if s == "AV"
        else "#487EAF"
        for s in strategie
    ]

    fig, ax = plt.subplots(
        figsize=(17, 8)
    )

    barre = ax.bar(
        strategie,
        valori,
        color=colori
    )

    ax.bar_label(
        barre,
        fmt="%.1f s",
        padding=4,
        fontsize=9
    )

    ax.set_title(
        "Costo computazionale delle configurazioni "
        "di selezione combinata",
        fontsize=15,
        fontweight="bold"
    )

    ax.set_xlabel(
        "Strategia"
    )

    ax.set_ylabel(
        "Tempo equivalente per cinque fold (secondi)"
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
        cartella / "tempi_selezione_combinata.png",
        "I tempi includono preprocessing, selezione, "
        "addestramento e previsione.\n"
        "Il riferimento AV e' stato valutato "
        "nella stessa esecuzione."
    )


# ---------------------------------------------------------
# 21. FUNZIONE PRINCIPALE
# ---------------------------------------------------------

def main():

    print("\nFEATURE ENGINEERING")

    print(
        "SELEZIONE COMBINATA DELLE CARATTERISTICHE"
    )

    print("-" * 95)

    # Recupera esclusivamente le osservazioni
    # appartenenti al training set.
    X, y, vin = prepara_training()

    assert len(X) == 447030

    assert len(y) == len(X)

    assert len(vin) == len(X)

    print(
        f"\nVendite training: {len(X)}"
    )

    print(
        f"Numero configurazioni: {len(STRATEGIE)}"
    )

    print(
        f"Numero fold: {NUMERO_FOLD}"
    )

    print(
        f"Tolleranza: {TOLLERANZA:.0e}"
    )

    print(
        f"Peggioramento massimo del MAE: "
        f"{SOGLIA_PEGGIORAMENTO}%"
    )

    print("\nCONFIGURAZIONI SPERIMENTALI")

    for strategia, rimozioni in STRATEGIE.items():

        print(
            f"{strategia}: "
            f"{'+'.join(rimozioni) or 'Riferimento'}"
        )

    # Recupera i sottogruppi originali e verifica
    # l'allineamento prima degli addestramenti.
    sottogruppi = recupera_sottogruppi(
        y,
        vin
    )

    # Misura il tempo effettivo delle valutazioni.
    inizio = perf_counter()

    risultati = valuta_strategie(
        X,
        y,
        vin
    )

    tempo_effettivo = (
        perf_counter() - inizio
    )

    # Calcola le metriche aggregate.
    riepilogo = calcola_riepilogo(
        risultati,
        y,
        sottogruppi
    )

    # Verifica la riproducibilita' della
    # configurazione completa.
    verifica_riferimento(
        riepilogo
    )

    # Confronta tutte le combinazioni.
    (
        ammissibili,
        mae_massimo
    ) = confronta_strategie(
        riepilogo,
        risultati
    )

    # Analizza gli errori dei sottogruppi.
    mostra_sottogruppi(
        riepilogo,
        sottogruppi
    )

    # Analizza le variazioni appaiate tra fold.
    mostra_differenze_fold(
        riepilogo
    )


    # -----------------------------------------------------
    # 22. SALVATAGGIO DEI RISULTATI
    # -----------------------------------------------------

    cartella = (
        CARTELLA_PROGETTO
        / "risultati"
    )

    cartella.mkdir(
        exist_ok=True
    )

    # Salva prima i risultati numerici.
    # In questo modo le metriche saranno disponibili
    # anche senza ripetere gli addestramenti.
    salva_risultati_csv(
        riepilogo,
        risultati,
        sottogruppi,
        cartella
    )

    # Genera i sei grafici dell'esperimento.
    grafico_prestazioni(
        riepilogo,
        cartella
    )

    grafico_variazione_mae(
        riepilogo,
        mae_massimo,
        cartella
    )

    grafico_sottogruppi(
        riepilogo,
        ammissibili,
        cartella
    )

    grafico_negative(
        riepilogo,
        cartella
    )

    grafico_dimensionalita(
        riepilogo,
        cartella
    )

    grafico_tempi(
        riepilogo,
        cartella
    )


    # -----------------------------------------------------
    # 23. RIEPILOGO FINALE
    # -----------------------------------------------------

    print("\nRIEPILOGO DELL'ESPERIMENTO")

    print("-" * 95)

    print(
        "Configurazioni valutate:",
        len(STRATEGIE)
    )

    print(
        "Modelli addestrati:",
        len(STRATEGIE) * NUMERO_FOLD
    )

    print(
        "Operazioni complete di preprocessing:",
        NUMERO_FOLD
    )

    print(
        "Previsioni OOF complessive:",
        len(STRATEGIE) * len(y)
    )

    print(
        "Configurazioni ammissibili:",
        len(ammissibili)
    )

    print(
        f"Tempo effettivo delle valutazioni: "
        f"{tempo_effettivo:.2f} secondi"
    )

    print(
        "Il riferimento AV e' stato riaddestrato."
    )

    print(
        "Il dataset filtrato non e' stato modificato."
    )

    print(
        "Il test set non e' stato utilizzato."
    )

    print(
        "Nessuna caratteristica e' stata "
        "definitivamente eliminata."
    )

    print(
        "La selezione finale richiede l'analisi "
        "congiunta delle metriche."
    )


# Avvia l'esperimento soltanto quando lo script
# viene eseguito direttamente.
if __name__ == "__main__":
    main()

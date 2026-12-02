
from time import perf_counter

import numpy as np
import matplotlib.pyplot as plt

from scipy.sparse import csr_matrix, hstack

from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupKFold


# ---------------------------------------------------------
# 1. IMPORTAZIONE DELLE FUNZIONI GIA' IMPLEMENTATE
# ---------------------------------------------------------

# Recupera i parametri generali e il calcolo delle metriche.
from gestione_percorrenze import (
    CARTELLA_PROGETTO,
    NUMERO_FOLD,
    calcola_metriche
)

# Recupera la suddivisione originale del training set.
from ottimizzazione_soglia import prepara_training

# Riutilizza il preprocessore della strategia V.
from codifica_categoriche import crea_preprocessore

# Recupera le funzioni per la centratura numerica.
from riduzione_multicollinearita_numerica import (
    recupera_numeriche_originali,
    prepara_numeriche,
    NUMERO_NUMERICHE
)

# Recupera le funzioni per la riduzione categorica.
from riduzione_multicollinearita_categorica import (
    identifica_blocchi,
    analizza_blocchi,
    seleziona_colonne
)

# Riutilizza la funzione di salvataggio dei grafici
# implementata nell'esperimento precedente.
from selezione_feature_numeriche import salva_grafico


# ---------------------------------------------------------
# 2. PARAMETRI DELL'ESPERIMENTO
# ---------------------------------------------------------

# Mantiene invariata la configurazione selezionata
# durante gli esperimenti precedenti.
SOGLIA = 5

TOLLERANZA = 1e-6

STRATEGIA_NUMERICA = "Z"

STRATEGIA_CATEGORICA = "AB"

SOGLIA_PEGGIORAMENTO = 0.5

# Definisce i blocchi categorici da rimuovere.
#
# La strategia AO mantiene tutte le caratteristiche
# e recupera le metriche della strategia AB.
STRATEGIE = {
    "AO": None,
    "AP": "make",
    "AQ": "marca_modello",
    "AR": "body",
    "AS": "transmission",
    "AT": "state",
    "AU": "marca_modello_trim"
}

# Definisce le denominazioni utilizzate nei grafici.
ETICHETTE = {
    "AO": "Riferimento",
    "AP": "Marca",
    "AQ": "Marca-modello",
    "AR": "Carrozzeria",
    "AS": "Trasmissione",
    "AT": "Area geografica",
    "AU": "Marca-modello-allestimento"
}

NUOVE_STRATEGIE = [
    s for s in STRATEGIE
    if s != "AO"
]

# Recupera le metriche della configurazione AB.
#
# Non viene effettuato un nuovo addestramento
# della configurazione di riferimento.
RIFERIMENTO = {
    "mae": 1891.52,
    "rmse": 3036.56,
    "r2": 0.9028,
    "deviazione_mae": 4.22,
    "negative": 11157,
    "feature_medie": 3545.2,
    "tempo_totale": 111.52,
    "colonne_eliminate": 0
}


# ---------------------------------------------------------
# 3. PREPROCESSING CONDIVISO
# ---------------------------------------------------------

def prepara_fold(X_train, X_val):
    """Riproduce la configurazione AB per il fold."""

    inizio = perf_counter()

    # Costruisce il preprocessore categorico e numerico
    # della strategia V.
    preprocessore = crea_preprocessore(
        "V",
        SOGLIA
    )

    # Apprende i parametri soltanto sul training.
    matrice_train = preprocessore.fit_transform(
        X_train
    )

    # Applica alla validazione le trasformazioni
    # apprese durante l'addestramento.
    matrice_val = preprocessore.transform(
        X_val
    )

    # Verifica che le matrici siano sparse.
    assert hasattr(matrice_train, "nnz")
    assert hasattr(matrice_val, "nnz")

    # Recupera le caratteristiche numeriche
    # prima della standardizzazione.
    numeriche_train = recupera_numeriche_originali(
        matrice_train,
        preprocessore
    )

    numeriche_val = recupera_numeriche_originali(
        matrice_val,
        preprocessore
    )

    # Costruisce le caratteristiche numeriche centrate
    # della strategia Z.
    #
    # La centratura e la standardizzazione utilizzano
    # esclusivamente i parametri appresi sul training.
    numeriche_train, numeriche_val = prepara_numeriche(
        numeriche_train,
        numeriche_val,
        STRATEGIA_NUMERICA
    )

    # Mantiene tutte le otto caratteristiche numeriche.
    assert NUMERO_NUMERICHE == 8

    assert numeriche_train.shape[1] == 8
    assert numeriche_val.shape[1] == 8

    # Converte il piccolo blocco numerico in formato CSR.
    numeriche_train = csr_matrix(numeriche_train)
    numeriche_val = csr_matrix(numeriche_val)

    # Separa il blocco categorico dalla matrice originale.
    #
    # Il formato CSC permette di selezionare
    # efficientemente le colonne.
    categoriche_train = (
        matrice_train[:, NUMERO_NUMERICHE:]
        .tocsc()
    )

    categoriche_val = (
        matrice_val[:, NUMERO_NUMERICHE:]
        .tocsc()
    )

    # Identifica gli intervalli delle colonne appartenenti
    # alle sei rappresentazioni categoriche.
    blocchi = identifica_blocchi(
        preprocessore,
        categoriche_train
    )

    # Verifica che tutti i blocchi previsti siano presenti.
    assert set(blocchi) == {
        nome
        for nome in STRATEGIE.values()
        if nome is not None
    }

    # Analizza le frequenze delle categorie
    # utilizzando soltanto il training del fold.
    informazioni = analizza_blocchi(
        categoriche_train,
        blocchi
    )

    # Riproduce la selezione categorica AB:
    # elimina le colonne nulle e le categorie
    # di riferimento.
    colonne_ab, riduzione = seleziona_colonne(
        STRATEGIA_CATEGORICA,
        blocchi,
        informazioni
    )

    # Converte gli indici in un array NumPy.
    colonne_ab = np.asarray(
        colonne_ab,
        dtype=int
    )

    # Verifica che gli indici non siano duplicati.
    assert len(np.unique(colonne_ab)) == len(colonne_ab)

    # Verifica la riproducibilità della riduzione AB.
    assert riduzione["totale"] == 9

    # Associa a ciascun blocco gli indici originali
    # delle colonne sopravvissute alla riduzione AB.
    #
    # Questa operazione è fondamentale perché gli
    # intervalli originali cambierebbero dopo
    # l'eliminazione delle colonne.
    colonne_per_blocco = {}

    for nome, informazioni_blocco in blocchi.items():

        inizio_blocco = informazioni_blocco["inizio"]

        fine_blocco = informazioni_blocco["fine"]

        # Mantiene soltanto le colonne AB appartenenti
        # all'intervallo originale del blocco.
        colonne_per_blocco[nome] = colonne_ab[
            (colonne_ab >= inizio_blocco)
            & (colonne_ab < fine_blocco)
        ]

    # Verifica che ogni colonna AB appartenga
    # esattamente a uno dei sei blocchi categorici.
    colonne_ricostruite = np.concatenate(
        list(colonne_per_blocco.values())
    )

    assert np.array_equal(
        np.sort(colonne_ricostruite),
        np.sort(colonne_ab)
    )

    # Verifica che nessun blocco sia completamente vuoto.
    assert all(
        len(colonne) > 0
        for colonne in colonne_per_blocco.values()
    )

    # Calcola il numero complessivo di caratteristiche
    # della configurazione di riferimento.
    feature_riferimento = (
        NUMERO_NUMERICHE
        + len(colonne_ab)
    )

    assert (
        matrice_train.shape[1]
        - feature_riferimento
        == riduzione["totale"]
    )

    # Controlla la validità numerica delle matrici.
    assert np.isfinite(numeriche_train.data).all()
    assert np.isfinite(numeriche_val.data).all()

    assert np.isfinite(categoriche_train.data).all()
    assert np.isfinite(categoriche_val.data).all()

    tempo = perf_counter() - inizio

    print("\nPREPROCESSING CONDIVISO")

    print("-" * 75)

    print(
        f"Feature numeriche: {NUMERO_NUMERICHE}"
    )

    print(
        f"Feature categoriche AB: {len(colonne_ab)}"
    )

    print(
        f"Feature complessive AO: {feature_riferimento}"
    )

    print(
        f"Colonne eliminate nella strategia AB: "
        f"{riduzione['totale']}"
    )

    print("\nDIMENSIONALITA' DEI BLOCCHI CATEGORICI")

    for nome, colonne in colonne_per_blocco.items():

        print(
            f"{nome:<30}"
            f"{len(colonne):>8}"
        )

    print(
        f"\nTempo preprocessing: {tempo:.2f} s"
    )

    # Restituisce le matrici e gli indici dei blocchi
    # affinché siano riutilizzati nelle sei strategie.
    return (
        numeriche_train,
        numeriche_val,
        categoriche_train,
        categoriche_val,
        colonne_ab,
        colonne_per_blocco,
        feature_riferimento,
        tempo
    )


# ---------------------------------------------------------
# 4. RIMOZIONE DI UN BLOCCO CATEGORICO
# ---------------------------------------------------------

def seleziona_blocco(
    colonne_ab,
    colonne_per_blocco,
    blocco_rimosso
):
    """Determina le colonne da mantenere."""

    # Recupera gli indici delle colonne appartenenti
    # al blocco da eliminare.
    colonne_rimosse = colonne_per_blocco[
        blocco_rimosso
    ]

    # Rimuove esclusivamente le colonne del blocco
    # selezionato, mantenendo la codifica AB.
    colonne_mantenute = colonne_ab[
        ~np.isin(
            colonne_ab,
            colonne_rimosse
        )
    ]

    # Verifica che il numero di colonne eliminate
    # coincida con la dimensionalità del blocco.
    assert (
        len(colonne_ab)
        - len(colonne_mantenute)
        == len(colonne_rimosse)
    )

    # Verifica che nessuna colonna rimossa
    # sia ancora presente nella selezione.
    assert not np.intersect1d(
        colonne_mantenute,
        colonne_rimosse
    ).size

    return (
        colonne_mantenute,
        len(colonne_rimosse)
    )


# ---------------------------------------------------------
# 5. COSTRUZIONE DELLA MATRICE FINALE
# ---------------------------------------------------------

def costruisci_matrice(
    numeriche,
    categoriche,
    colonne_mantenute
):
    """Unisce le feature numeriche e categoriche."""

    # Mantiene tutte le otto caratteristiche numeriche
    # e soltanto le colonne categoriche selezionate.
    matrice = hstack(
        [
            numeriche,
            categoriche[:, colonne_mantenute]
        ],
        format="csr"
    )

    # Elimina gli eventuali zeri espliciti.
    matrice.eliminate_zeros()

    # Verifica la corretta dimensionalità.
    assert matrice.shape[1] == (
        NUMERO_NUMERICHE
        + len(colonne_mantenute)
    )

    # Controlla l'assenza di valori non validi.
    assert np.isfinite(matrice.data).all()

    return matrice


# ---------------------------------------------------------
# 6. INIZIALIZZAZIONE DEI RISULTATI
# ---------------------------------------------------------

def inizializza_risultati(numero_vendite):
    """Prepara le strutture della cross-validation."""

    risultati = {}

    for strategia in NUOVE_STRATEGIE:

        risultati[strategia] = {

            # Conserva le previsioni out-of-fold.
            "previsioni": np.full(
                numero_vendite,
                np.nan
            ),

            # Controlla che ogni osservazione
            # venga validata una sola volta.
            "validazioni": np.zeros(
                numero_vendite,
                dtype=np.uint8
            ),

            # Conserva le metriche dei singoli fold.
            "metriche_fold": [],

            # Registra le dimensionalità.
            "feature_fold": [],

            "colonne_eliminate_fold": [],

            # Registra separatamente i tempi
            # delle operazioni.
            "tempo_preprocessing": 0.0,

            "tempo_selezione": 0.0,

            "tempo_addestramento": 0.0,

            "tempo_previsione": 0.0
        }

    return risultati


# ---------------------------------------------------------
# 7. CROSS-VALIDATION DELLE STRATEGIE
# ---------------------------------------------------------

def valuta_strategie(X, y, vin):
    """Valuta la rimozione dei singoli blocchi categorici."""

    # Mantiene le stesse suddivisioni per VIN
    # degli esperimenti precedenti.
    validazione = GroupKFold(
        n_splits=NUMERO_FOLD
    )

    risultati = inizializza_risultati(
        len(y)
    )

    dimensioni_riferimento = []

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

        # Verifica che training e validazione
        # non condividano alcun VIN.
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

        # Esegue il preprocessing una sola volta
        # per ciascun fold.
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

        dimensioni_riferimento.append(
            feature_riferimento
        )

        # Recupera i prezzi di addestramento
        # e di validazione.
        y_train = y[indici_train]

        y_val = y[indici_val]

        # Valuta tutte le rimozioni categoriche
        # sullo stesso insieme di osservazioni.
        for strategia in NUOVE_STRATEGIE:

            blocco_rimosso = STRATEGIE[
                strategia
            ]

            print(
                f"\nSTRATEGIA {strategia}"
            )

            print("-" * 75)

            print(
                f"Blocco rimosso: {blocco_rimosso}"
            )

            inizio = perf_counter()

            # Individua le colonne da mantenere.
            (
                colonne_mantenute,
                numero_eliminate
            ) = seleziona_blocco(
                colonne_ab,
                colonne_per_blocco,
                blocco_rimosso
            )

            # Applica la stessa selezione al training
            # e alla validazione.
            matrice_train = costruisci_matrice(
                numeriche_train,
                categoriche_train,
                colonne_mantenute
            )

            matrice_val = costruisci_matrice(
                numeriche_val,
                categoriche_val,
                colonne_mantenute
            )

            # Verifica che la rimozione riguardi
            # esclusivamente il blocco selezionato.
            assert matrice_train.shape[1] == (
                feature_riferimento
                - numero_eliminate
            )

            assert matrice_train.shape[1] == (
                matrice_val.shape[1]
            )

            tempo_selezione = (
                perf_counter() - inizio
            )

            # Costruisce la regressione lineare
            # con la tolleranza numerica selezionata.
            modello = LinearRegression(
                tol=TOLLERANZA
            )

            # Addestra il modello.
            inizio = perf_counter()

            modello.fit(
                matrice_train,
                y_train
            )

            tempo_addestramento = (
                perf_counter() - inizio
            )

            # Genera le previsioni sulle osservazioni
            # appartenenti al fold di validazione.
            inizio = perf_counter()

            previsioni = modello.predict(
                matrice_val
            )

            tempo_previsione = (
                perf_counter() - inizio
            )

            # Verifica che tutte le previsioni
            # siano numericamente valide.
            assert np.isfinite(previsioni).all()

            # Calcola le metriche del fold.
            metriche = calcola_metriche(
                y_val,
                previsioni
            )

            risultato = risultati[strategia]

            # Registra le previsioni OOF
            # nelle rispettive posizioni originali.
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

            risultato[
                "colonne_eliminate_fold"
            ].append(
                numero_eliminate
            )

            # Attribuisce il preprocessing condiviso
            # a ciascuna strategia per stimarne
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
                f"Colonne eliminate: "
                f"{numero_eliminate}"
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

            # Libera le matrici specifiche prima
            # di valutare la strategia successiva.
            del matrice_train
            del matrice_val
            del modello

        # Libera le matrici condivise prima
        # di iniziare il fold successivo.
        del numeriche_train
        del numeriche_val
        del categoriche_train
        del categoriche_val

    # Verifica la riproducibilità della dimensionalità
    # media della configurazione AB.
    dimensione_media = np.mean(
        dimensioni_riferimento
    )

    assert np.isclose(
        dimensione_media,
        RIFERIMENTO["feature_medie"],
        atol=0.01,
        rtol=0
    ), "Dimensionalita' di riferimento non riprodotta."

    return risultati


# ---------------------------------------------------------
# 8. CALCOLO DELLE METRICHE COMPLESSIVE
# ---------------------------------------------------------

def calcola_riepilogo(risultati, y):
    """Calcola le metriche aggregate out-of-fold."""

    riepilogo = {
        "AO": RIFERIMENTO.copy()
    }

    for strategia, risultato in risultati.items():

        # Verifica che ogni osservazione sia stata
        # validata esattamente una volta.
        assert (
            risultato["validazioni"] == 1
        ).all()

        previsioni = risultato["previsioni"]

        assert np.isfinite(previsioni).all()

        # Calcola le metriche sulle previsioni OOF.
        metriche = calcola_metriche(
            y,
            previsioni
        )

        # Misura la variabilità del MAE tra i fold.
        deviazione_mae = np.std([
            dati["mae"]
            for dati in risultato["metriche_fold"]
        ])

        # Calcola il numero medio di colonne mantenute.
        feature_medie = np.mean(
            risultato["feature_fold"]
        )

        # Calcola la dimensionalità media
        # del blocco eliminato.
        colonne_eliminate = np.mean(
            risultato["colonne_eliminate_fold"]
        )

        # Verifica la coerenza della dimensionalità.
        assert np.isclose(
            feature_medie + colonne_eliminate,
            RIFERIMENTO["feature_medie"],
            atol=0.01,
            rtol=0
        )

        # Calcola il costo equivalente autonomo.
        tempo_totale = (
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

            "negative": int(
                (previsioni < 0).sum()
            ),

            "feature_medie": feature_medie,

            "colonne_eliminate": colonne_eliminate,

            "tempo_totale": tempo_totale,

            "tempo_addestramento":
                risultato["tempo_addestramento"]
        }

    return riepilogo


# ---------------------------------------------------------
# 9. CONFRONTO DEI RISULTATI
# ---------------------------------------------------------

def confronta_risultati(riepilogo):
    """Calcola il contributo marginale dei blocchi."""

    print("\nCONFRONTO FINALE DELLE STRATEGIE")

    print("-" * 150)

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
            f"{dati['colonne_eliminate']:>12.2f}"
            f"{dati['mae']:>15.2f}"
            f"{dati['rmse']:>15.2f}"
            f"{dati['r2']:>12.4f}"
            f"{dati['deviazione_mae']:>12.2f}"
            f"{dati['negative']:>12}"
            f"{dati['tempo_totale']:>15.2f}"
        )

    contributi = {}

    print("\nCONTRIBUTO PREDITTIVO DEI BLOCCHI")

    print("-" * 135)

    print(
        f"{'Strategia':<12}"
        f"{'Blocco rimosso':<30}"
        f"{'Delta MAE':>15}"
        f"{'Delta MAE (%)':>18}"
        f"{'Delta RMSE':>15}"
        f"{'Delta R2':>15}"
        f"{'Rid. feature (%)':>20}"
    )

    for strategia in NUOVE_STRATEGIE:

        dati = riepilogo[strategia]

        # Calcola la variazione del MAE.
        #
        # Valori positivi indicano un peggioramento.
        delta_mae = (
            dati["mae"]
            - RIFERIMENTO["mae"]
        )

        delta_percentuale = (
            delta_mae
            / RIFERIMENTO["mae"]
            * 100
        )

        # Calcola la variazione delle altre metriche.
        delta_rmse = (
            dati["rmse"]
            - RIFERIMENTO["rmse"]
        )

        delta_r2 = (
            dati["r2"]
            - RIFERIMENTO["r2"]
        )

        # Calcola la riduzione della dimensionalità.
        riduzione_feature = (
            dati["colonne_eliminate"]
            / RIFERIMENTO["feature_medie"]
            * 100
        )

        # Calcola il risparmio computazionale indicativo.
        risparmio_tempo = (
            1
            - dati["tempo_totale"]
            / RIFERIMENTO["tempo_totale"]
        ) * 100

        contributi[strategia] = {

            "delta_mae": delta_mae,

            "delta_percentuale":
                delta_percentuale,

            "delta_rmse": delta_rmse,

            "delta_r2": delta_r2,

            "riduzione_feature":
                riduzione_feature,

            "risparmio_tempo":
                risparmio_tempo
        }

        print(
            f"{strategia:<12}"
            f"{STRATEGIE[strategia]:<30}"
            f"{delta_mae:>+15.4f}"
            f"{delta_percentuale:>+18.4f}"
            f"{delta_rmse:>+15.4f}"
            f"{delta_r2:>+15.6f}"
            f"{riduzione_feature:>20.4f}"
        )

    return contributi


# ---------------------------------------------------------
# 10. SELEZIONE DELLE CANDIDATE
# ---------------------------------------------------------

def classifica_blocchi(contributi):
    """Ordina i blocchi per contributo marginale."""

    ordine = sorted(
        contributi,
        key=lambda s: contributi[s]["delta_mae"],
        reverse=True
    )

    print("\nCLASSIFICA DEL CONTRIBUTO MARGINALE")

    print("-" * 90)

    for posizione, strategia in enumerate(
        ordine,
        start=1
    ):

        print(
            f"{posizione:>2}. "
            f"{STRATEGIE[strategia]:<30}"
            f"{contributi[strategia]['delta_mae']:>+12.4f} USD"
        )

    # Applica lo stesso criterio utilizzato
    # nella selezione delle feature numeriche.
    mae_massimo = (
        RIFERIMENTO["mae"]
        * (
            1 + SOGLIA_PEGGIORAMENTO / 100
        )
    )

    print("\nCRITERIO DI SELEZIONE")

    print("-" * 90)

    print(
        f"Peggioramento massimo ammesso: "
        f"{SOGLIA_PEGGIORAMENTO:.2f}%"
    )

    print(
        f"MAE massimo: "
        f"{mae_massimo:.2f} USD"
    )

    print("\nBLOCCHI CANDIDATI ALLA RIMOZIONE")

    candidate = []

    for strategia in ordine:

        dati = contributi[strategia]

        if (
            dati["delta_percentuale"]
            <= SOGLIA_PEGGIORAMENTO
        ):

            candidate.append(
                STRATEGIE[strategia]
            )

            print(
                f"{STRATEGIE[strategia]:<30}"
                f"{dati['delta_percentuale']:>+10.4f}%"
            )

    if not candidate:

        print(
            "Nessun blocco rispetta il criterio."
        )

    # Non elimina automaticamente i blocchi candidati.
    #
    # Le rimozioni combinate possono produrre effetti
    # differenti dalle singole rimozioni.
    print(
        "\nLe candidate richiedono una "
        "successiva valutazione congiunta."
    )

    return ordine, candidate


# ---------------------------------------------------------
# 11. ANALISI DELLE METRICHE PER FOLD
# ---------------------------------------------------------

def mostra_metriche_fold(risultati):
    """Mostra il MAE nei singoli fold."""

    print("\nMAE DELLE STRATEGIE NEI SINGOLI FOLD")

    print("-" * 95)

    intestazione = f"{'Strategia':<15}"

    for fold in range(
        1,
        NUMERO_FOLD + 1
    ):

        intestazione += (
            f"{'Fold ' + str(fold):>14}"
        )

    print(intestazione)

    for strategia in NUOVE_STRATEGIE:

        riga = f"{strategia:<15}"

        for metriche in risultati[
            strategia
        ]["metriche_fold"]:

            riga += (
                f"{metriche['mae']:>14.2f}"
            )

        print(riga)

    # AO recupera soltanto le metriche aggregate.
    #
    # Non vengono calcolate differenze appaiate
    # tra AO e le altre strategie per singolo fold.


# ---------------------------------------------------------
# 12. GRAFICO DELLE PRESTAZIONI PREDITTIVE
# ---------------------------------------------------------

def grafico_prestazioni(riepilogo, percorso):
    """Confronta MAE e RMSE."""

    etichette = [
        "AO\nRiferimento",
        "AP\nSenza marca",
        "AQ\nSenza marca-\nmodello",
        "AR\nSenza\ncarrozzeria",
        "AS\nSenza\ntrasmissione",
        "AT\nSenza area\ngeografica",
        "AU\nSenza marca-\nmodello-allestimento"
    ]

    mae = [
        riepilogo[s]["mae"]
        for s in STRATEGIE
    ]

    rmse = [
        riepilogo[s]["rmse"]
        for s in STRATEGIE
    ]

    posizioni = np.arange(
        len(STRATEGIE)
    )

    larghezza = 0.35

    fig, ax = plt.subplots(
        figsize=(17, 9)
    )

    # Utilizza barre affiancate per confrontare
    # le due metriche di errore.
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

    for barre in (
        barre_mae,
        barre_rmse
    ):

        ax.bar_label(
            barre,
            fmt="%.2f",
            padding=4,
            fontsize=10
        )

    ax.set_xticks(
        posizioni,
        labels=etichette
    )

    ax.set_title(
        "Prestazioni predittive dopo la rimozione "
        "dei singoli blocchi categorici",
        fontsize=15,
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
        percorso,
        "GroupKFold a 5 fold - Metriche out-of-fold "
        "sul training set.\n"
        "Il riferimento AO proviene dalla strategia AB."
    )


# ---------------------------------------------------------
# 13. GRAFICO DEL CONTRIBUTO MARGINALE
# ---------------------------------------------------------

def grafico_contributi(
    contributi,
    ordine,
    percorso
):
    """Mostra l'effetto della rimozione dei blocchi."""

    etichette = [
        f"{s} - {ETICHETTE[s]}"
        for s in ordine
    ]

    valori = [
        contributi[s]["delta_mae"]
        for s in ordine
    ]

    # Distingue i peggioramenti dai miglioramenti.
    colori = [
        "#C75B52" if valore > 0
        else "#269B72"
        for valore in valori
    ]

    fig, ax = plt.subplots(
        figsize=(15, 8)
    )

    barre = ax.barh(
        etichette,
        valori,
        color=colori
    )

    ax.bar_label(
        barre,
        fmt="%+.2f",
        padding=5,
        fontsize=10
    )

    # Evidenzia l'assenza di variazione.
    ax.axvline(
        0,
        color="black",
        linewidth=0.8
    )

    # Inserisce il limite progettuale dello 0,5%.
    limite = (
        RIFERIMENTO["mae"]
        * SOGLIA_PEGGIORAMENTO
        / 100
    )

    ax.axvline(
        limite,
        color="#E0A052",
        linestyle="--",
        linewidth=1.5,
        label="Peggioramento massimo: 0,5%"
    )

    ax.invert_yaxis()

    ax.set_title(
        "Contributo predittivo marginale "
        "dei blocchi categorici",
        fontsize=15,
        fontweight="bold"
    )

    ax.set_xlabel(
        "Variazione del MAE dopo la rimozione (USD)"
    )

    ax.margins(x=0.18)

    ax.legend()

    ax.grid(
        axis="x",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    salva_grafico(
        fig,
        percorso,
        "MAE di riferimento: 1.891,52 USD.\n"
        "Valori positivi: rimozione dannosa. "
        "Valori negativi: miglioramento dopo la rimozione."
    )


# ---------------------------------------------------------
# 14. GRAFICO DELLA DIMENSIONALITA'
# ---------------------------------------------------------

def grafico_dimensionalita(
    riepilogo,
    percorso
):
    """Confronta il numero medio di feature."""

    strategie = list(STRATEGIE)

    valori = [
        riepilogo[s]["feature_medie"]
        for s in strategie
    ]

    colori = [
        "#E0A052" if s == "AO"
        else "#487EAF"
        for s in strategie
    ]

    fig, ax = plt.subplots(
        figsize=(14, 8)
    )

    barre = ax.bar(
        strategie,
        valori,
        color=colori
    )

    ax.bar_label(
        barre,
        fmt="%.1f",
        padding=4
    )

    ax.set_title(
        "Riduzione della dimensionalità dopo "
        "la selezione dei blocchi categorici",
        fontsize=15,
        fontweight="bold"
    )

    ax.set_xlabel(
        "Strategia"
    )

    ax.set_ylabel(
        "Numero medio di caratteristiche"
    )

    ax.set_ylim(
        0,
        max(valori) * 1.18
    )

    ax.grid(
        axis="y",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    salva_grafico(
        fig,
        percorso,
        "Media sui cinque fold. Tutte le configurazioni "
        "mantengono le otto caratteristiche numeriche."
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
        figsize=(14, 8)
    )

    # Calcola il MAE massimo consentito.
    mae_massimo = (
        RIFERIMENTO["mae"]
        * (
            1 + SOGLIA_PEGGIORAMENTO / 100
        )
    )

    # Evidenzia la soglia progettuale.
    ax.axhline(
        mae_massimo,
        color="#C75B52",
        linestyle="--",
        linewidth=1.5,
        label="MAE massimo ammesso"
    )

    # Utilizza posizioni diverse per ridurre
    # la sovrapposizione delle etichette.
    posizioni_etichette = {
        "AO": (10, -15),
        "AP": (-25, 12),
        "AQ": (10, 10),
        "AR": (-25, 12),
        "AS": (10, -20),
        "AT": (-25, -18),
        "AU": (10, 10)
    }

    for strategia, dati in riepilogo.items():

        # Distingue il riferimento, le strategie
        # ammissibili e quelle oltre la soglia.
        if strategia == "AO":

            colore = "#E0A052"

        elif dati["mae"] <= mae_massimo:

            colore = "#269B72"

        else:

            colore = "#174A7E"

        ax.scatter(
            dati["feature_medie"],
            dati["mae"],
            s=110,
            color=colore,
            zorder=3
        )

        ax.annotate(
            strategia,
            (
                dati["feature_medie"],
                dati["mae"]
            ),
            xytext=posizioni_etichette[strategia],
            textcoords="offset points",
            fontsize=11,
            fontweight="bold"
        )

    ax.set_title(
        "Compromesso tra accuratezza predittiva "
        "e dimensionalità dei blocchi categorici",
        fontsize=15,
        fontweight="bold"
    )

    ax.set_xlabel(
        "Numero medio di caratteristiche"
    )

    ax.set_ylabel(
        "MAE out-of-fold (USD)"
    )

    ax.margins(
        x=0.10,
        y=0.15
    )

    ax.legend()

    ax.grid(
        alpha=0.25
    )

    ax.set_axisbelow(True)

    salva_grafico(
        fig,
        percorso,
        "Metriche OOF sul training set. "
        "Verde: strategie entro la soglia progettuale.\n"
        "Scala verticale adattata per evidenziare "
        "le differenze tra le configurazioni."
    )


# ---------------------------------------------------------
# 16. GRAFICO DEL COSTO COMPUTAZIONALE
# ---------------------------------------------------------

def grafico_tempi(
    riepilogo,
    percorso
):
    """Confronta i tempi delle configurazioni."""

    strategie = list(STRATEGIE)

    valori = [
        riepilogo[s]["tempo_totale"]
        for s in strategie
    ]

    colori = [
        "#E0A052" if s == "AO"
        else "#487EAF"
        for s in strategie
    ]

    fig, ax = plt.subplots(
        figsize=(14, 8)
    )

    barre = ax.bar(
        strategie,
        valori,
        color=colori
    )

    ax.bar_label(
        barre,
        fmt="%.2f s",
        padding=4
    )

    ax.set_title(
        "Costo computazionale dopo la rimozione "
        "dei blocchi categorici",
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
        percorso,
        "Il riferimento AO proviene da una "
        "precedente esecuzione.\n"
        "I nuovi tempi includono preprocessing, "
        "selezione, addestramento e previsione."
    )


# ---------------------------------------------------------
# 17. FUNZIONE PRINCIPALE
# ---------------------------------------------------------

def main():

    print("\nFEATURE ENGINEERING")

    print(
        "SELEZIONE DELLE CARATTERISTICHE CATEGORICHE"
    )

    print("-" * 95)

    # Recupera esclusivamente il training set.
    X, y, vin = prepara_training()

    # Verifica la riproducibilità della suddivisione.
    assert len(X) == 447030
    assert len(y) == len(X)
    assert len(vin) == len(X)

    print(
        f"\nVendite training: {len(X)}"
    )

    print(
        f"Strategia numerica: {STRATEGIA_NUMERICA}"
    )

    print(
        f"Strategia categorica: {STRATEGIA_CATEGORICA}"
    )

    print(
        f"Frequenza minima: {SOGLIA}"
    )

    print(
        f"Tolleranza: {TOLLERANZA:.0e}"
    )

    print(
        f"MAE riferimento AO: "
        f"{RIFERIMENTO['mae']:.2f} USD"
    )

    # Misura il tempo effettivo complessivo.
    inizio = perf_counter()

    # Esegue le sei rimozioni individuali.
    risultati = valuta_strategie(
        X,
        y,
        vin
    )

    # Calcola le metriche aggregate.
    riepilogo = calcola_riepilogo(
        risultati,
        y
    )

    # Valuta il contributo dei blocchi categorici.
    contributi = confronta_risultati(
        riepilogo
    )

    # Individua i blocchi candidati alla rimozione.
    ordine, candidate = classifica_blocchi(
        contributi
    )

    mostra_metriche_fold(
        risultati
    )

    tempo_effettivo = (
        perf_counter() - inizio
    )


    # -----------------------------------------------------
    # 18. GENERAZIONE DEI GRAFICI
    # -----------------------------------------------------

    cartella = (
        CARTELLA_PROGETTO / "risultati"
    )

    cartella.mkdir(exist_ok=True)

    # Definisce i percorsi dei cinque grafici.
    file_prestazioni = (
        cartella
        / "prestazioni_selezione_categoriche.png"
    )

    file_contributi = (
        cartella
        / "contributo_blocchi_categorici.png"
    )

    file_dimensionalita = (
        cartella
        / "dimensionalita_selezione_categoriche.png"
    )

    file_compromesso = (
        cartella
        / "compromesso_selezione_categoriche.png"
    )

    file_tempi = (
        cartella
        / "tempi_selezione_categoriche.png"
    )

    # Genera il confronto delle prestazioni.
    grafico_prestazioni(
        riepilogo,
        file_prestazioni
    )

    # Genera la classifica del contributo marginale.
    grafico_contributi(
        contributi,
        ordine,
        file_contributi
    )

    # Genera il confronto delle dimensionalità.
    grafico_dimensionalita(
        riepilogo,
        file_dimensionalita
    )

    # Genera il grafico del compromesso
    # tra accuratezza e complessità.
    grafico_compromesso(
        riepilogo,
        file_compromesso
    )

    # Genera il confronto dei tempi di elaborazione.
    grafico_tempi(
        riepilogo,
        file_tempi
    )


    # -----------------------------------------------------
    # 19. RIEPILOGO FINALE
    # -----------------------------------------------------

    print("\nGrafici salvati in:")

    print(file_prestazioni)
    print(file_contributi)
    print(file_dimensionalita)
    print(file_compromesso)
    print(file_tempi)

    print(
        "\nNuovi modelli addestrati:",
        len(NUOVE_STRATEGIE) * NUMERO_FOLD
    )

    print(
        "Operazioni complete di preprocessing:",
        NUMERO_FOLD
    )

    print(
        "Blocchi candidati alla rimozione:",
        len(candidate)
    )

    print(
        f"Tempo effettivo delle nuove valutazioni: "
        f"{tempo_effettivo:.2f} secondi"
    )

    print(
        "Il riferimento AO non e' stato "
        "nuovamente addestrato."
    )

    print(
        "Tutte le otto caratteristiche numeriche "
        "sono state mantenute."
    )

    print(
        "Nessun blocco categorico e' stato "
        "definitivamente eliminato."
    )

    print(
        "Le matrici complessive sono rimaste sparse."
    )

    print(
        "Il dataset filtrato non e' stato modificato."
    )

    print(
        "Il test set non e' stato utilizzato "
        "per confrontare le strategie."
    )


# Avvia l'esperimento soltanto quando il file
# viene eseguito direttamente.
if __name__ == "__main__":
    main()

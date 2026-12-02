
from time import perf_counter

import numpy as np
import matplotlib.pyplot as plt

from scipy.sparse import csr_matrix, hstack

from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupKFold


# ---------------------------------------------------------
# 1. IMPORTAZIONE DELLE FUNZIONI GIA' IMPLEMENTATE
# ---------------------------------------------------------

# Recupera i parametri generali del progetto
# e la funzione di calcolo delle metriche.
from gestione_percorrenze import (
    CARTELLA_PROGETTO,
    NUMERO_FOLD,
    calcola_metriche
)

# Recupera il training set utilizzato
# negli esperimenti precedenti.
from ottimizzazione_soglia import prepara_training

# Riutilizza il preprocessore della strategia V.
from codifica_categoriche import crea_preprocessore

# Recupera le funzioni utilizzate per costruire
# la rappresentazione numerica centrata Z.
from riduzione_multicollinearita_numerica import (
    recupera_numeriche_originali,
    prepara_numeriche,
    NUMERO_NUMERICHE
)

# Riutilizza le funzioni di riduzione categorica
# già verificate nella strategia AB.
from riduzione_multicollinearita_categorica import (
    identifica_blocchi,
    analizza_blocchi,
    seleziona_colonne
)


# ---------------------------------------------------------
# 2. PARAMETRI DELL'ESPERIMENTO
# ---------------------------------------------------------

# Mantiene i parametri selezionati durante
# la fase di feature engineering.
SOGLIA = 5

TOLLERANZA = 1e-6

STRATEGIA_NUMERICA = "Z"

STRATEGIA_CATEGORICA = "AB"

# Definisce l'ordine delle caratteristiche numeriche
# nella matrice della strategia Z.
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

# Definisce le configurazioni sperimentali.
#
# Il valore associato a ciascuna strategia
# rappresenta l'indice della feature da rimuovere.
#
# AF mantiene tutte le caratteristiche.
STRATEGIE = {
    "AF": None,
    "AG": 0,
    "AH": 1,
    "AI": 2,
    "AJ": 3,
    "AK": 4,
    "AL": 5,
    "AM": 6,
    "AN": 7
}

# Definisce le etichette da utilizzare
# nelle tabelle e nei grafici.
ETICHETTE = {
    "AF": "Riferimento",
    "AG": "Età del veicolo",
    "AH": "Logaritmo percorrenza",
    "AI": "Stato di conservazione",
    "AJ": "Percorrenza sospetta",
    "AK": "Condizione mancante",
    "AL": "Percorrenza annua",
    "AM": "Età quadratica",
    "AN": "Interazione età-condizione"
}

# Non riaddestra il riferimento AF:
# recupera le metriche della strategia AB.
NUOVE_STRATEGIE = [
    s for s in STRATEGIE
    if s != "AF"
]

RIFERIMENTO = {
    "mae": 1891.52,
    "rmse": 3036.56,
    "r2": 0.9028,
    "deviazione_mae": 4.22,
    "negative": 11157,
    "feature_medie": 3545.2,
    "tempo_totale": 111.52
}

# Definisce la soglia progettuale di incremento
# massimo del MAE utilizzata nella fase precedente.
#
# Non rappresenta una soglia di significatività
# statistica, ma un criterio operativo.
SOGLIA_PEGGIORAMENTO = 0.5


# ---------------------------------------------------------
# 3. PREPARAZIONE CONDIVISA DELLE CARATTERISTICHE
# ---------------------------------------------------------

def prepara_fold(X_train, X_val):
    """Costruisce la rappresentazione della strategia AB."""

    inizio = perf_counter()

    # Costruisce il preprocessore della strategia V
    # con frequenza minima delle categorie pari a 5.
    preprocessore = crea_preprocessore(
        "V",
        SOGLIA
    )

    # Apprende le trasformazioni esclusivamente
    # sulle osservazioni di addestramento.
    matrice_train = preprocessore.fit_transform(
        X_train
    )

    # Applica le stesse trasformazioni
    # alle osservazioni di validazione.
    matrice_val = preprocessore.transform(
        X_val
    )

    # Verifica che la rappresentazione complessiva
    # sia rimasta in formato sparso.
    assert hasattr(matrice_train, "nnz")
    assert hasattr(matrice_val, "nnz")

    # Recupera le otto caratteristiche numeriche
    # prima della standardizzazione.
    numeriche_train = recupera_numeriche_originali(
        matrice_train,
        preprocessore
    )

    numeriche_val = recupera_numeriche_originali(
        matrice_val,
        preprocessore
    )

    # Costruisce le caratteristiche numeriche
    # della strategia Z.
    #
    # La centratura e la standardizzazione
    # apprendono i parametri soltanto dal training.
    numeriche_train, numeriche_val = prepara_numeriche(
        numeriche_train,
        numeriche_val,
        STRATEGIA_NUMERICA
    )

    # Verifica la dimensionalità del blocco numerico.
    assert NUMERO_NUMERICHE == len(NOMI_NUMERICHE)

    assert numeriche_train.shape[1] == NUMERO_NUMERICHE
    assert numeriche_val.shape[1] == NUMERO_NUMERICHE

    # Converte il piccolo blocco numerico
    # in rappresentazione sparsa CSR.
    numeriche_train = csr_matrix(numeriche_train)
    numeriche_val = csr_matrix(numeriche_val)

    # Separa le caratteristiche categoriche
    # dalle caratteristiche numeriche.
    categoriche_train = (
        matrice_train[:, NUMERO_NUMERICHE:]
        .tocsc()
    )

    categoriche_val = (
        matrice_val[:, NUMERO_NUMERICHE:]
        .tocsc()
    )

    # Identifica le colonne dei diversi blocchi
    # categorici attraverso l'encoder addestrato.
    blocchi = identifica_blocchi(
        preprocessore,
        categoriche_train
    )

    # Calcola le frequenze delle categorie
    # sul solo insieme di addestramento.
    informazioni = analizza_blocchi(
        categoriche_train,
        blocchi
    )

    # Riproduce esattamente la riduzione categorica
    # selezionata nella strategia AB.
    colonne, riduzione = seleziona_colonne(
        STRATEGIA_CATEGORICA,
        blocchi,
        informazioni
    )

    # Applica gli stessi indici delle colonne
    # al training e alla validazione.
    categoriche_train = (
        categoriche_train[:, colonne]
        .tocsr()
    )

    categoriche_val = (
        categoriche_val[:, colonne]
        .tocsr()
    )

    # Calcola la dimensionalità della configurazione
    # completa prima della rimozione numerica.
    feature_riferimento = (
        NUMERO_NUMERICHE
        + categoriche_train.shape[1]
    )

    # Verifica la coerenza con la strategia AB.
    assert (
        matrice_train.shape[1]
        - feature_riferimento
        == riduzione["totale"]
    )

    assert categoriche_train.shape[1] == (
        categoriche_val.shape[1]
    )

    assert np.isfinite(numeriche_train.data).all()
    assert np.isfinite(numeriche_val.data).all()
    assert np.isfinite(categoriche_train.data).all()
    assert np.isfinite(categoriche_val.data).all()

    tempo = perf_counter() - inizio

    print("\nPREPROCESSING CONDIVISO")

    print(
        f"Feature numeriche: "
        f"{NUMERO_NUMERICHE}"
    )

    print(
        f"Feature categoriche: "
        f"{categoriche_train.shape[1]}"
    )

    print(
        f"Feature riferimento AF: "
        f"{feature_riferimento}"
    )

    print(
        f"Colonne categoriche eliminate: "
        f"{riduzione['totale']}"
    )

    print(
        f"Tempo preprocessing: {tempo:.2f} s"
    )

    # Restituisce i blocchi già elaborati affinché
    # possano essere riutilizzati nelle otto strategie.
    return (
        numeriche_train,
        numeriche_val,
        categoriche_train,
        categoriche_val,
        feature_riferimento,
        tempo
    )


# ---------------------------------------------------------
# 4. RIMOZIONE DELLA CARATTERISTICA NUMERICA
# ---------------------------------------------------------

def costruisci_matrice(
    numeriche,
    categoriche,
    indice_rimosso
):
    """Costruisce la matrice senza una feature numerica."""

    # Individua le caratteristiche numeriche
    # che devono essere mantenute.
    indici = [
        indice
        for indice in range(NUMERO_NUMERICHE)
        if indice != indice_rimosso
    ]

    # Seleziona le sette caratteristiche numeriche
    # rimanenti e mantiene tutte quelle categoriche.
    matrice = hstack(
        [
            numeriche[:, indici],
            categoriche
        ],
        format="csr"
    )

    # Elimina gli eventuali zeri espliciti
    # dalla rappresentazione sparsa.
    matrice.eliminate_zeros()

    # Verifica la corretta dimensionalità.
    assert matrice.shape[1] == (
        NUMERO_NUMERICHE - 1
        + categoriche.shape[1]
    )

    # Verifica l'assenza di valori non validi.
    assert np.isfinite(matrice.data).all()

    return matrice


# ---------------------------------------------------------
# 5. INIZIALIZZAZIONE DEI RISULTATI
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

            # Conserva il numero di feature.
            "feature_fold": [],

            # Registra separatamente i tempi
            # delle diverse operazioni.
            "tempo_preprocessing": 0.0,

            "tempo_selezione": 0.0,

            "tempo_addestramento": 0.0,

            "tempo_previsione": 0.0
        }

    return risultati


# ---------------------------------------------------------
# 6. CROSS-VALIDATION DELLE STRATEGIE
# ---------------------------------------------------------

def valuta_strategie(X, y, vin):
    """Valuta la rimozione delle singole feature."""

    # Mantiene le suddivisioni per VIN
    # utilizzate negli esperimenti precedenti.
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

        # Verifica che lo stesso veicolo
        # non compaia nei due insiemi.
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
        # per il fold corrente.
        (
            numeriche_train,
            numeriche_val,
            categoriche_train,
            categoriche_val,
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

        # Valuta tutte le rimozioni numeriche
        # utilizzando lo stesso preprocessing.
        for strategia in NUOVE_STRATEGIE:

            indice = STRATEGIE[strategia]

            nome = NOMI_NUMERICHE[indice]

            print(
                f"\nSTRATEGIA {strategia}"
            )

            print("-" * 75)

            print(
                f"Feature rimossa: {nome}"
            )

            # Costruisce le matrici senza
            # la caratteristica selezionata.
            inizio = perf_counter()

            matrice_train = costruisci_matrice(
                numeriche_train,
                categoriche_train,
                indice
            )

            matrice_val = costruisci_matrice(
                numeriche_val,
                categoriche_val,
                indice
            )

            # Ogni strategia deve contenere
            # esattamente una colonna in meno.
            assert matrice_train.shape[1] == (
                feature_riferimento - 1
            )

            assert matrice_val.shape[1] == (
                matrice_train.shape[1]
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

            # Genera le previsioni sul fold
            # di validazione.
            inizio = perf_counter()

            previsioni = modello.predict(
                matrice_val
            )

            tempo_previsione = (
                perf_counter() - inizio
            )

            # Controlla che tutte le previsioni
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

            # Libera le matrici specifiche
            # prima della strategia successiva.
            del matrice_train
            del matrice_val
            del modello

        # Libera i blocchi condivisi prima
        # di iniziare il fold successivo.
        del numeriche_train
        del numeriche_val
        del categoriche_train
        del categoriche_val

    # Controlla la riproducibilità della dimensionalità
    # della configurazione AB.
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
# 7. CALCOLO DELLE METRICHE COMPLESSIVE
# ---------------------------------------------------------

def calcola_riepilogo(risultati, y):
    """Calcola le metriche aggregate out-of-fold."""

    # Recupera i risultati della strategia AB.
    riepilogo = {
        "AF": RIFERIMENTO.copy()
    }

    for strategia, risultato in risultati.items():

        # Verifica che ogni osservazione sia stata
        # validata esattamente una volta.
        assert (
            risultato["validazioni"] == 1
        ).all()

        previsioni = risultato["previsioni"]

        assert np.isfinite(previsioni).all()

        # Calcola le metriche complessive utilizzando
        # tutte le previsioni out-of-fold.
        metriche = calcola_metriche(
            y,
            previsioni
        )

        # Calcola la variabilità del MAE
        # tra le cinque suddivisioni.
        deviazione_mae = np.std([
            dati["mae"]
            for dati in risultato["metriche_fold"]
        ])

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

            "feature_medie": np.mean(
                risultato["feature_fold"]
            ),

            "tempo_totale": tempo_totale,

            "tempo_addestramento":
                risultato["tempo_addestramento"]
        }

    return riepilogo


# ---------------------------------------------------------
# 8. CONFRONTO DELLE CONFIGURAZIONI
# ---------------------------------------------------------

def confronta_risultati(riepilogo):
    """Mostra le metriche e il contributo delle feature."""

    print("\nCONFRONTO FINALE DELLE STRATEGIE")

    print("-" * 140)

    print(
        f"{'Strategia':<12}"
        f"{'Feature':>12}"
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
            f"{dati['mae']:>15.2f}"
            f"{dati['rmse']:>15.2f}"
            f"{dati['r2']:>12.4f}"
            f"{dati['deviazione_mae']:>12.2f}"
            f"{dati['negative']:>12}"
            f"{dati['tempo_totale']:>15.2f}"
        )

    print("\nCONTRIBUTO PREDITTIVO DELLE FEATURE")

    print("-" * 120)

    print(
        f"{'Strategia':<12}"
        f"{'Feature rimossa':<30}"
        f"{'Delta MAE':>15}"
        f"{'Delta MAE (%)':>18}"
        f"{'Delta RMSE':>15}"
        f"{'Delta R2':>15}"
    )

    contributi = {}

    for strategia in NUOVE_STRATEGIE:

        dati = riepilogo[strategia]

        # Un incremento del MAE indica
        # un peggioramento dopo la rimozione.
        delta_mae = (
            dati["mae"]
            - RIFERIMENTO["mae"]
        )

        delta_percentuale = (
            delta_mae
            / RIFERIMENTO["mae"]
            * 100
        )

        delta_rmse = (
            dati["rmse"]
            - RIFERIMENTO["rmse"]
        )

        delta_r2 = (
            dati["r2"]
            - RIFERIMENTO["r2"]
        )

        contributi[strategia] = {

            "delta_mae": delta_mae,

            "delta_percentuale":
                delta_percentuale,

            "delta_rmse": delta_rmse,

            "delta_r2": delta_r2
        }

        print(
            f"{strategia:<12}"
            f"{NOMI_NUMERICHE[STRATEGIE[strategia]]:<30}"
            f"{delta_mae:>+15.4f}"
            f"{delta_percentuale:>+18.4f}"
            f"{delta_rmse:>+15.4f}"
            f"{delta_r2:>+15.6f}"
        )

    return contributi


# ---------------------------------------------------------
# 9. CLASSIFICAZIONE DEL CONTRIBUTO DELLE FEATURE
# ---------------------------------------------------------

def classifica_feature(contributi):
    """Ordina le caratteristiche per contributo marginale."""

    # Ordina le caratteristiche dalla rimozione
    # più dannosa a quella meno dannosa.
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

        nome = NOMI_NUMERICHE[
            STRATEGIE[strategia]
        ]

        delta = contributi[
            strategia
        ]["delta_mae"]

        print(
            f"{posizione:>2}. "
            f"{nome:<30}"
            f"{delta:>+12.4f} USD"
        )

    # Calcola il limite massimo di MAE
    # previsto dal criterio progettuale.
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

    print("\nCANDIDATE ALLA RIMOZIONE")

    candidate = []

    for strategia in ordine:

        dati = contributi[strategia]

        if (
            dati["delta_percentuale"]
            <= SOGLIA_PEGGIORAMENTO
        ):

            nome = NOMI_NUMERICHE[
                STRATEGIE[strategia]
            ]

            candidate.append(nome)

            print(
                f"{nome:<30}"
                f"{dati['delta_percentuale']:>+10.4f}%"
            )

    if not candidate:

        print(
            "Nessuna caratteristica rispetta il criterio."
        )

    # Le candidate non vengono automaticamente
    # eliminate tutte insieme.
    #
    # La rimozione congiunta deve essere verificata
    # sperimentalmente perché le caratteristiche
    # possono compensarsi reciprocamente.
    print(
        "\nLe candidate richiedono una successiva "
        "valutazione congiunta."
    )

    print(
        "La selezione finale deve rispettare "
        "la gerarchia dei termini derivati."
    )

    return ordine, candidate


# ---------------------------------------------------------
# 10. ANALISI DELLE METRICHE PER FOLD
# ---------------------------------------------------------

def mostra_metriche_fold(risultati):
    """Mostra il MAE delle strategie nei singoli fold."""

    print("\nMAE DELLE STRATEGIE NEI SINGOLI FOLD")

    print("-" * 95)

    intestazione = f"{'Strategia':<15}"

    for fold in range(1, NUMERO_FOLD + 1):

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

    # Il riferimento AF dispone soltanto delle
    # metriche aggregate recuperate in questo script.
    #
    # Non vengono quindi calcolate differenze
    # appaiate rispetto ad AF per singolo fold.


# ---------------------------------------------------------
# 11. FUNZIONE COMUNE PER SALVARE I GRAFICI
# ---------------------------------------------------------

def salva_grafico(fig, percorso, nota):
    """Salva una figura con risoluzione uniforme."""

    # Inserisce la nota metodologica.
    fig.text(
        0.5,
        0.025,
        nota,
        ha="center",
        fontsize=10
    )

    # Riserva spazio alla nota e alle etichette.
    fig.tight_layout(
        rect=[0, 0.10, 1, 1]
    )

    # Mantiene la risoluzione grafica del progetto.
    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ---------------------------------------------------------
# 12. GRAFICO DELLE PRESTAZIONI PREDITTIVE
# ---------------------------------------------------------

def grafico_prestazioni(riepilogo, percorso):
    """Confronta MAE e RMSE delle strategie."""

    etichette = [
        "AF\nRiferimento",
        "AG\nSenza età",
        "AH\nSenza log\npercorrenza",
        "AI\nSenza\ncondizione",
        "AJ\nSenza indicatore\npercorrenza",
        "AK\nSenza indicatore\ncondizione",
        "AL\nSenza percorrenza\nannua",
        "AM\nSenza età\nquadratica",
        "AN\nSenza\ninterazione"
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
        figsize=(19, 9)
    )

    # Rappresenta MAE e RMSE mediante
    # barre affiancate.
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

    for barre in (barre_mae, barre_rmse):

        ax.bar_label(
            barre,
            fmt="%.2f",
            padding=4,
            fontsize=9
        )

    ax.set_xticks(
        posizioni,
        labels=etichette
    )

    ax.set_title(
        "Prestazioni predittive dopo la rimozione "
        "delle singole caratteristiche numeriche",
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
        "Il riferimento AF proviene dalla strategia AB."
    )


# ---------------------------------------------------------
# 13. GRAFICO DEL CONTRIBUTO MARGINALE
# ---------------------------------------------------------

def grafico_contributi(
    contributi,
    ordine,
    percorso
):
    """Mostra l'aumento del MAE dopo ciascuna rimozione."""

    etichette = [
        f"{s} - {ETICHETTE[s]}"
        for s in ordine
    ]

    valori = [
        contributi[s]["delta_mae"]
        for s in ordine
    ]

    # Utilizza il rosso quando la rimozione
    # aumenta il MAE oltre il riferimento.
    #
    # Utilizza il verde quando la rimozione
    # riduce l'errore.
    colori = [
        "#C75B52" if valore > 0
        else "#269B72"
        for valore in valori
    ]

    fig, ax = plt.subplots(
        figsize=(14, 8)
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

    # Inserisce il limite progettuale
    # di incremento massimo del MAE.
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
        "delle caratteristiche numeriche",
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
# 14. GRAFICO DEL COSTO COMPUTAZIONALE
# ---------------------------------------------------------

def grafico_tempi(riepilogo, percorso):
    """Confronta i tempi delle diverse configurazioni."""

    strategie = list(STRATEGIE)

    valori = [
        riepilogo[s]["tempo_totale"]
        for s in strategie
    ]

    fig, ax = plt.subplots(
        figsize=(14, 8)
    )

    # Distingue il riferimento dalle nuove strategie.
    colori = [
        "#E0A052" if s == "AF"
        else "#487EAF"
        for s in strategie
    ]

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
        "delle caratteristiche numeriche",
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
        "Il riferimento AF proviene da una "
        "precedente esecuzione.\n"
        "I nuovi tempi includono preprocessing, "
        "selezione, addestramento e previsione."
    )


# ---------------------------------------------------------
# 15. FUNZIONE PRINCIPALE
# ---------------------------------------------------------

def main():

    print("\nFEATURE ENGINEERING")

    print(
        "SELEZIONE DELLE CARATTERISTICHE NUMERICHE"
    )

    print("-" * 95)

    # Recupera il training set già utilizzato
    # negli esperimenti precedenti.
    X, y, vin = prepara_training()

    # Verifica la coerenza con la suddivisione
    # originale del dataset.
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
        f"MAE riferimento AF: "
        f"{RIFERIMENTO['mae']:.2f} USD"
    )

    # Avvia la misurazione del tempo complessivo.
    inizio = perf_counter()

    # Valuta le otto rimozioni individuali.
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

    # Confronta il contributo predittivo
    # delle caratteristiche numeriche.
    contributi = confronta_risultati(
        riepilogo
    )

    # Individua le candidate da approfondire
    # durante la selezione combinata.
    ordine, candidate = classifica_feature(
        contributi
    )

    # Mostra i risultati dei singoli fold.
    mostra_metriche_fold(
        risultati
    )

    tempo_effettivo = (
        perf_counter() - inizio
    )


    # -----------------------------------------------------
    # 16. GENERAZIONE DEI GRAFICI
    # -----------------------------------------------------

    cartella = (
        CARTELLA_PROGETTO / "risultati"
    )

    cartella.mkdir(exist_ok=True)

    # Definisce i percorsi dei grafici.
    file_prestazioni = (
        cartella
        / "prestazioni_selezione_numeriche.png"
    )

    file_contributi = (
        cartella
        / "contributo_feature_numeriche.png"
    )

    file_tempi = (
        cartella
        / "tempi_selezione_numeriche.png"
    )

    # Genera i tre grafici dell'esperimento.
    grafico_prestazioni(
        riepilogo,
        file_prestazioni
    )

    grafico_contributi(
        contributi,
        ordine,
        file_contributi
    )

    grafico_tempi(
        riepilogo,
        file_tempi
    )


    # -----------------------------------------------------
    # 17. RIEPILOGO FINALE
    # -----------------------------------------------------

    print("\nGrafici salvati in:")

    print(file_prestazioni)
    print(file_contributi)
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
        "Feature candidate alla rimozione:",
        len(candidate)
    )

    print(
        f"Tempo effettivo delle nuove valutazioni: "
        f"{tempo_effettivo:.2f} secondi"
    )

    print(
        "Il riferimento AF non e' stato "
        "nuovamente addestrato."
    )

    print(
        "Nessuna caratteristica e' stata "
        "definitivamente eliminata."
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


# Esegue l'esperimento soltanto quando
# lo script viene avviato direttamente.
if __name__ == "__main__":
    main()

import json
from collections import Counter

import numpy as np
import matplotlib.pyplot as plt

from matplotlib.ticker import FuncFormatter

from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import (
    FunctionTransformer,
    OneHotEncoder,
    StandardScaler
)

# Riutilizza la lettura del dataset, la suddivisione
# per VIN e le metriche degli esperimenti precedenti.
from gestione_percorrenze import (
    CARTELLA_PROGETTO,
    NUMERO_FOLD,
    leggi_dataset,
    seleziona_training,
    calcola_metriche,
    formato_migliaia
)

# Riutilizza l'estrazione dell'anno di vendita.
from verifica_nuove_feature import leggi_anni_vendita

# Riutilizza la costruzione delle feature numeriche
# della strategia N.
from nuove_feature import (
    prepara_dati_base,
    trasforma_feature,
    NOMI_FEATURE
)

# Riutilizza la lettura e la normalizzazione
# delle caratteristiche categoriche.
from verifica_categoriche import (
    leggi_categoriche,
    costruisci_categorie_composte
)


# ---------------------------------------------------------
# 1. PARAMETRI DELL'ESPERIMENTO
# ---------------------------------------------------------

# Definisce la frequenza minima necessaria affinché
# una categoria mantenga una propria colonna.
#
# La frequenza viene calcolata esclusivamente
# sui dati di addestramento di ciascun fold.
SOGLIA_FREQUENZA = 20

# Definisce il MAE della precedente strategia N.
MAE_RIFERIMENTO = 4814.02

# Definisce tutte le variabili categoriche disponibili
# per il presente esperimento.
VARIABILI_CATEGORICHE = [
    "make",
    "marca_modello",
    "body",
    "transmission",
    "state",
    "marca_modello_trim"
]

# Associa a ciascuna strategia le variabili
# categoriche da aggiungere alle feature numeriche.
STRATEGIE = {
    "O": [],
    "P": ["make"],
    "Q": ["make", "marca_modello"],
    "R": ["body"],
    "S": ["transmission"],
    "T": ["state"],
    "U": [
        "make",
        "marca_modello",
        "body",
        "transmission",
        "state"
    ],
    "V": [
        "make",
        "marca_modello",
        "body",
        "transmission",
        "state",
        "marca_modello_trim"
    ]
}

# Definisce descrizioni sintetiche delle strategie.
DESCRIZIONI = {
    "O": "Riferimento numerico",
    "P": "Marca",
    "Q": "Marca e modello",
    "R": "Carrozzeria",
    "S": "Trasmissione",
    "T": "Area geografica",
    "U": "Categoriche senza allestimento",
    "V": "Categoriche con allestimento"
}

# Definisce due etichette riservate.
#
# Le categorie effettivamente osservate verranno
# codificate con un prefisso differente per evitare
# collisioni con queste etichette.
CATEGORIA_MANCANTE = "__MANCANTE__"
CATEGORIA_RARA = "__RARA_O_SCONOSCIUTA__"


# ---------------------------------------------------------
# 2. TRASFORMAZIONE DELLE CATEGORIE IN STRINGHE
# ---------------------------------------------------------

def serializza_categoria(valore):
    """Converte una categoria in una stringa univoca."""

    # Mantiene separati i valori mancanti.
    if valore is None:
        return CATEGORIA_MANCANTE

    # Utilizza JSON per rappresentare in modo univoco
    # sia le categorie semplici sia quelle composte.
    #
    # Evita possibili ambiguità dovute alla semplice
    # concatenazione delle stringhe.
    return "categoria:" + json.dumps(
        valore,
        ensure_ascii=False
    )


# ---------------------------------------------------------
# 3. ENCODER DELLE VARIABILI CATEGORICHE
# ---------------------------------------------------------

class EncoderCategorieRare(
    BaseEstimator,
    TransformerMixin
):
    """Gestisce categorie rare, mancanti e sconosciute."""

    def __init__(self, soglia=20):

        # Conserva il parametro senza modificarlo,
        # rispettando la struttura degli estimator
        # di scikit-learn.
        self.soglia = soglia

    def fit(self, X, y=None):
        """Apprende le categorie dal training del fold."""

        # Converte l'ingresso in una matrice di oggetti.
        X = np.asarray(X, dtype=object)

        # Conserva il numero delle colonne in ingresso.
        self.n_features_in_ = X.shape[1]

        # Inizializza le liste delle categorie frequenti
        # e delle categorie disponibili per l'encoder.
        self.categorie_frequenti_ = []
        categorie_encoder = []

        # Analizza separatamente ogni variabile.
        for indice in range(X.shape[1]):

            # Conta le categorie realmente osservate.
            #
            # I valori mancanti non partecipano
            # al raggruppamento delle categorie rare.
            conteggi = Counter(
                valore
                for valore in X[:, indice]
                if valore != CATEGORIA_MANCANTE
            )

            # Individua le categorie che raggiungono
            # la frequenza minima.
            frequenti = {
                valore
                for valore, numero in conteggi.items()
                if numero >= self.soglia
            }

            # Conserva le categorie frequenti
            # apprese durante l'addestramento.
            self.categorie_frequenti_.append(
                frequenti
            )

            # Riserva sempre due categorie distinte:
            # una per i mancanti e una per i valori
            # rari o sconosciuti.
            categorie = sorted(
                frequenti
                | {
                    CATEGORIA_MANCANTE,
                    CATEGORIA_RARA
                }
            )

            categorie_encoder.append(categorie)

        # Applica il raggruppamento appreso
        # alle osservazioni di addestramento.
        X_raggruppato = self.raggruppa(X)

        # Costruisce l'encoder One-Hot.
        #
        # sparse_output=True evita la costruzione
        # di una matrice categorica densa.
        self.encoder_ = OneHotEncoder(
            categories=categorie_encoder,
            handle_unknown="ignore",
            sparse_output=True,
            dtype=np.float64
        )

        # Apprende la codifica esclusivamente
        # dalle osservazioni di addestramento.
        self.encoder_.fit(X_raggruppato)

        # Restituisce l'oggetto addestrato.
        return self

    def raggruppa(self, X):
        """Applica il raggruppamento già appreso."""

        # Crea una copia indipendente delle categorie.
        risultato = np.asarray(
            X,
            dtype=object
        ).copy()

        # Verifica la coerenza del numero di colonne.
        assert risultato.shape[1] == len(
            self.categorie_frequenti_
        )

        # Applica le regole apprese a ogni colonna.
        for indice, frequenti in enumerate(
            self.categorie_frequenti_
        ):

            risultato[:, indice] = [
                valore
                if (
                    valore == CATEGORIA_MANCANTE
                    or valore in frequenti
                )
                else CATEGORIA_RARA

                for valore in risultato[:, indice]
            ]

        return risultato

    def transform(self, X):
        """Produce la rappresentazione One-Hot sparsa."""

        # Applica le categorie apprese nel training.
        X_raggruppato = self.raggruppa(X)

        # Trasforma senza apprendere nuove informazioni
        # dalle osservazioni di validazione.
        return self.encoder_.transform(
            X_raggruppato
        )


# ---------------------------------------------------------
# 4. COSTRUZIONE DELLA MATRICE DI INGRESSO
# ---------------------------------------------------------

def prepara_matrice(X_numerico, dati_categorici):
    """Unisce le informazioni numeriche e categoriche."""

    # Applica la preparazione numerica già verificata.
    #
    # La matrice contiene sei colonne prima
    # delle trasformazioni della strategia N.
    X_base = prepara_dati_base(X_numerico)

    # Inizializza la matrice complessiva.
    #
    # Il tipo object consente di conservare
    # contemporaneamente numeri e stringhe.
    numero_colonne = (
        X_base.shape[1]
        + len(VARIABILI_CATEGORICHE)
    )

    X = np.empty(
        (len(X_base), numero_colonne),
        dtype=object
    )

    # Inserisce le caratteristiche numeriche.
    X[:, :6] = X_base

    # Inserisce le variabili categoriche normalizzate.
    for indice, nome in enumerate(
        VARIABILI_CATEGORICHE,
        start=6
    ):

        X[:, indice] = [
            serializza_categoria(valore)
            for valore in dati_categorici[nome]
        ]

    # Verifica la struttura della matrice.
    assert X.shape == (
        len(X_base),
        6 + len(VARIABILI_CATEGORICHE)
    )

    return X


# ---------------------------------------------------------
# 5. PIPELINE DELLE FEATURE NUMERICHE
# ---------------------------------------------------------

def crea_pipeline_numerica():
    """Costruisce le otto caratteristiche numeriche N."""

    # L'imputazione viene appresa esclusivamente
    # sui dati di addestramento del fold.
    #
    # Le trasformazioni vengono effettuate dopo
    # l'imputazione, come nell'esperimento precedente.
    #
    # StandardScaler riduce le differenze di scala
    # tra le caratteristiche numeriche.
    return make_pipeline(
        SimpleImputer(strategy="median"),

        FunctionTransformer(
            trasforma_feature,
            kw_args={"strategia": "N"},
            validate=True
        ),

        StandardScaler()
    )


# ---------------------------------------------------------
# 6. COSTRUZIONE DEL PREPROCESSORE
# ---------------------------------------------------------

def crea_preprocessore(strategia, soglia):
    """Applica trattamenti distinti alle variabili."""

    # Le prime sei colonne contengono le informazioni
    # necessarie per costruire le otto feature numeriche.
    trasformatori = [
        (
            "numeriche",
            crea_pipeline_numerica(),
            list(range(6))
        )
    ]

    # Recupera le variabili categoriche
    # previste dalla strategia.
    categoriche = STRATEGIE[strategia]

    # Aggiunge il ramo categorico soltanto
    # quando sono presenti variabili da codificare.
    if categoriche:

        # Individua le colonne categoriche selezionate.
        indici = [
            6 + VARIABILI_CATEGORICHE.index(nome)
            for nome in categoriche
        ]

        # Aggiunge l'encoder al preprocessore.
        trasformatori.append(
            (
                "categoriche",
                EncoderCategorieRare(soglia=soglia),
                indici
            )
        )

    # ColumnTransformer combina le caratteristiche
    # numeriche e categoriche.
    #
    # sparse_threshold=1.0 favorisce il mantenimento
    # della rappresentazione sparsa quando presente.
    return ColumnTransformer(
        transformers=trasformatori,
        remainder="drop",
        sparse_threshold=1.0
    )


# ---------------------------------------------------------
# 7. VALUTAZIONE MEDIANTE CROSS-VALIDATION
# ---------------------------------------------------------

def valuta_strategia(
    X,
    y,
    vin,
    fold,
    strategia,
    soglia
):
    """Valuta una configurazione mediante GroupKFold."""

    # Inizializza le previsioni out-of-fold.
    previsioni_oof = np.full(
        len(y),
        np.nan
    )

    # Verifica che ogni osservazione venga validata
    # una sola volta.
    conteggio_validazioni = np.zeros(
        len(y),
        dtype=int
    )

    # Conserva le metriche e il numero di feature
    # ottenuti nei singoli fold.
    metriche_fold = []
    numero_feature_fold = []
    densita_fold = []

    print(
        f"\nSTRATEGIA {strategia} - "
        f"{DESCRIZIONI[strategia]}"
    )

    print("-" * 115)

    print(
        f"{'Fold':<7}"
        f"{'Training':>12}"
        f"{'Validazione':>14}"
        f"{'Feature':>10}"
        f"{'MAE':>13}"
        f"{'RMSE':>13}"
        f"{'R2':>10}"
        f"{'Negative':>12}"
    )

    # Utilizza le medesime suddivisioni per VIN
    # per tutte le strategie.
    for numero_fold, (
        indici_train,
        indici_val
    ) in enumerate(fold, start=1):

        # Verifica l'assenza di VIN condivisi
        # tra addestramento e validazione.
        assert not set(
            vin[indici_train]
        ).intersection(
            set(vin[indici_val])
        )

        # Crea un nuovo preprocessore per il fold.
        preprocessore = crea_preprocessore(
            strategia,
            soglia
        )

        # Apprende imputazione, standardizzazione,
        # categorie frequenti e codifica One-Hot
        # esclusivamente dal training del fold.
        X_train = preprocessore.fit_transform(
            X[indici_train]
        )

        # Trasforma le osservazioni di validazione
        # senza apprendere nuove statistiche.
        X_val = preprocessore.transform(
            X[indici_val]
        )

        # Verifica la coerenza della dimensionalità.
        assert X_train.shape[1] == X_val.shape[1]

        numero_feature = X_train.shape[1]

        numero_feature_fold.append(numero_feature)

        # Verifica se la matrice è sparsa
        # e ne calcola la densità effettiva.
        if hasattr(X_train, "nnz"):

            densita = (
                X_train.nnz
                / (X_train.shape[0] * X_train.shape[1])
            )

            assert np.isfinite(X_train.data).all()
            assert np.isfinite(X_val.data).all()

        else:

            densita = (
                np.count_nonzero(X_train)
                / X_train.size
            )

            assert np.isfinite(X_train).all()
            assert np.isfinite(X_val).all()

            # Una matrice densa è prevista soltanto
            # per il riferimento privo di categoriche.
            if STRATEGIE[strategia]:
                raise RuntimeError(
                    "La matrice categorica non è sparsa."
                )

        densita_fold.append(densita)

        # Costruisce la regressione lineare.
        #
        # La tolleranza ridotta favorisce una soluzione
        # più accurata del problema ai minimi quadrati
        # quando vengono utilizzate matrici sparse.
        modello = LinearRegression(
            tol=1e-8
        )

        # Addestra il modello sulle feature trasformate.
        modello.fit(
            X_train,
            y[indici_train]
        )

        # Produce le previsioni sul fold di validazione.
        previsioni = modello.predict(X_val)

        assert np.isfinite(previsioni).all()

        # Calcola le metriche del singolo fold.
        metriche = calcola_metriche(
            y[indici_val],
            previsioni
        )

        metriche_fold.append(metriche)

        # Conserva le previsioni nelle posizioni originali.
        previsioni_oof[indici_val] = previsioni

        conteggio_validazioni[indici_val] += 1

        # Conta le previsioni negative senza correggerle.
        numero_negative = int(
            (previsioni < 0).sum()
        )

        print(
            f"{numero_fold:<7}"
            f"{len(indici_train):>12}"
            f"{len(indici_val):>14}"
            f"{numero_feature:>10}"
            f"{metriche['mae']:>13.2f}"
            f"{metriche['rmse']:>13.2f}"
            f"{metriche['r2']:>10.4f}"
            f"{numero_negative:>12}"
        )

        # Libera i riferimenti alle matrici trasformate
        # prima di procedere con il fold successivo.
        del X_train
        del X_val
        del modello
        del preprocessore

    # Verifica la copertura completa delle previsioni.
    assert (conteggio_validazioni == 1).all()
    assert np.isfinite(previsioni_oof).all()

    # Calcola le metriche complessive.
    metriche_oof = calcola_metriche(
        y,
        previsioni_oof
    )

    # Calcola la variabilità del MAE tra i fold.
    deviazione_mae = np.std([
        risultato["mae"]
        for risultato in metriche_fold
    ])

    # Conta le previsioni negative complessive.
    numero_negative = int(
        (previsioni_oof < 0).sum()
    )

    quota_negative = (
        numero_negative / len(y) * 100
    )

    # Mostra i risultati aggregati.
    print("\nRISULTATI COMPLESSIVI")

    print(
        f"MAE OOF: "
        f"{metriche_oof['mae']:.2f} USD"
    )

    print(
        f"RMSE OOF: "
        f"{metriche_oof['rmse']:.2f} USD"
    )

    print(
        f"R2 OOF: "
        f"{metriche_oof['r2']:.4f}"
    )

    print(
        f"Deviazione standard MAE: "
        f"{deviazione_mae:.2f} USD"
    )

    print(
        f"Feature minime per fold: "
        f"{min(numero_feature_fold)}"
    )

    print(
        f"Feature massime per fold: "
        f"{max(numero_feature_fold)}"
    )

    print(
        f"Feature medie per fold: "
        f"{np.mean(numero_feature_fold):.2f}"
    )

    print(
        f"Densita' media delle matrici: "
        f"{np.mean(densita_fold) * 100:.4f}%"
    )

    print(
        f"Previsioni negative: "
        f"{numero_negative}"
    )

    print(
        f"Percentuale previsioni negative: "
        f"{quota_negative:.4f}%"
    )

    print(
        f"Prezzo minimo previsto: "
        f"{previsioni_oof.min():.2f} USD"
    )

    print(
        f"Prezzo massimo previsto: "
        f"{previsioni_oof.max():.2f} USD"
    )

    # Restituisce le informazioni necessarie
    # per il confronto e i grafici.
    return {
        "strategia": strategia,
        "mae": metriche_oof["mae"],
        "rmse": metriche_oof["rmse"],
        "r2": metriche_oof["r2"],
        "deviazione_mae": deviazione_mae,
        "feature_min": min(numero_feature_fold),
        "feature_max": max(numero_feature_fold),
        "feature_medie": np.mean(numero_feature_fold),
        "densita": np.mean(densita_fold),
        "negative": numero_negative
    }


# ---------------------------------------------------------
# 8. CONTROLLO DI RIPRODUCIBILITA'
# ---------------------------------------------------------

def verifica_riferimento(risultato):
    """Verifica che O riproduca la strategia N."""

    differenza = abs(
        risultato["mae"] - MAE_RIFERIMENTO
    )

    print("\nCONTROLLO DI RIPRODUCIBILITA'")
    print("-" * 85)

    print(
        f"MAE precedente strategia N: "
        f"{MAE_RIFERIMENTO:.2f} USD"
    )

    print(
        f"MAE attuale strategia O: "
        f"{risultato['mae']:.2f} USD"
    )

    print(
        f"Differenza assoluta: "
        f"{differenza:.4f} USD"
    )

    # Interrompe l'esperimento se la configurazione
    # numerica non riproduce il riferimento.
    assert differenza <= 0.02, (
        "La strategia O non riproduce "
        "la precedente strategia N."
    )

    assert risultato["feature_min"] == 8
    assert risultato["feature_max"] == 8

    print("Controllo di riproducibilita' superato.")


# ---------------------------------------------------------
# 9. CONFRONTO FINALE DELLE STRATEGIE
# ---------------------------------------------------------

def confronta_strategie(risultati):
    """Confronta le configurazioni categoriche."""

    riferimento = risultati[0]["mae"]

    print("\nCONFRONTO FINALE DELLE STRATEGIE")
    print("-" * 125)

    print(
        f"{'Strategia':<12}"
        f"{'Feature medie':>15}"
        f"{'MAE OOF':>15}"
        f"{'RMSE OOF':>15}"
        f"{'R2':>10}"
        f"{'Riduzione MAE':>18}"
        f"{'Riduzione (%)':>18}"
        f"{'Negative':>12}"
    )

    # Confronta ciascuna strategia con O.
    for risultato in risultati:

        riduzione = (
            riferimento - risultato["mae"]
        )

        riduzione_percentuale = (
            riduzione / riferimento * 100
        )

        print(
            f"{risultato['strategia']:<12}"
            f"{risultato['feature_medie']:>15.2f}"
            f"{risultato['mae']:>15.2f}"
            f"{risultato['rmse']:>15.2f}"
            f"{risultato['r2']:>10.4f}"
            f"{riduzione:>18.2f}"
            f"{riduzione_percentuale:>18.4f}"
            f"{risultato['negative']:>12}"
        )

    # Individua la strategia con MAE OOF minimo.
    migliore = min(
        risultati,
        key=lambda risultato: risultato["mae"]
    )

    print(
        f"\nStrategia con MAE OOF minimo: "
        f"{migliore['strategia']}"
    )

    print(
        f"Descrizione: "
        f"{DESCRIZIONI[migliore['strategia']]}"
    )

    print(
        f"MAE minimo: "
        f"{migliore['mae']:.2f} USD"
    )

    # Isola il contributo del modello dell'automobile.
    risultati_per_nome = {
        risultato["strategia"]: risultato
        for risultato in risultati
    }

    contributo_modello = (
        risultati_per_nome["P"]["mae"]
        - risultati_per_nome["Q"]["mae"]
    )

    # Isola il contributo aggiuntivo dell'allestimento.
    contributo_trim = (
        risultati_per_nome["U"]["mae"]
        - risultati_per_nome["V"]["mae"]
    )

    print(
        f"\nRiduzione MAE dovuta all'aggiunta "
        f"del modello (P -> Q): "
        f"{contributo_modello:.2f} USD"
    )

    print(
        f"Riduzione MAE dovuta all'aggiunta "
        f"dell'allestimento (U -> V): "
        f"{contributo_trim:.2f} USD"
    )

    return migliore


# ---------------------------------------------------------
# 10. GRAFICO DELLE PRESTAZIONI COMPLESSIVE
# ---------------------------------------------------------

def crea_grafico_confronto(risultati, percorso):
    """Confronta MAE e RMSE delle strategie."""

    # Recupera le metriche complessive.
    mae = [
        risultato["mae"]
        for risultato in risultati
    ]

    rmse = [
        risultato["rmse"]
        for risultato in risultati
    ]

    posizioni = np.arange(len(risultati))

    larghezza = 0.35

    # Crea la figura.
    fig, ax = plt.subplots(figsize=(16, 8))

    # Rappresenta MAE e RMSE mediante barre affiancate.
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

    # Inserisce le metriche sopra le barre.
    for barre in [barre_mae, barre_rmse]:

        ax.bar_label(
            barre,
            fmt="%.2f",
            padding=4,
            fontsize=9
        )

    # Definisce etichette sintetiche.
    ax.set_xticks(
        posizioni,
        labels=[
            "O\nRiferimento",
            "P\nMarca",
            "Q\nMarca e\nmodello",
            "R\nCarrozzeria",
            "S\nTrasmissione",
            "T\nArea\ngeografica",
            "U\nSenza\nallestimento",
            "V\nCon\nallestimento"
        ]
    )

    ax.set_title(
        "Confronto delle prestazioni "
        "delle variabili categoriche",
        fontsize=16,
        fontweight="bold",
        pad=15
    )

    ax.set_ylabel("Errore di previsione (USD)")

    # Mantiene l'origine verticale a zero.
    ax.set_ylim(
        0,
        max(mae + rmse) * 1.20
    )

    ax.yaxis.set_major_formatter(
        FuncFormatter(formato_migliaia)
    )

    ax.legend()

    ax.grid(axis="y", alpha=0.25)

    ax.set_axisbelow(True)

    # Specifica la procedura di validazione
    # e la frequenza minima utilizzata.
    fig.text(
        0.5,
        0.025,
        "Regressione lineare - GroupKFold a 5 fold. "
        f"Frequenza minima delle categorie: "
        f"{SOGLIA_FREQUENZA}.",
        ha="center",
        fontsize=10
    )

    fig.tight_layout(
        rect=[0, 0.07, 1, 1]
    )

    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ---------------------------------------------------------
# 11. GRAFICO DEL CONTRIBUTO DELLE CATEGORICHE
# ---------------------------------------------------------

def crea_grafico_miglioramento(
    risultati,
    percorso
):
    """Rappresenta le variazioni del MAE."""

    riferimento = risultati[0]["mae"]

    alternative = risultati[1:]

    # Calcola il miglioramento rispetto a O.
    miglioramenti = [
        riferimento - risultato["mae"]
        for risultato in alternative
    ]

    etichette = [
        f"{risultato['strategia']} - "
        f"{DESCRIZIONI[risultato['strategia']]}"
        for risultato in alternative
    ]

    # Distingue miglioramenti e peggioramenti.
    colori = [
        "#269B72" if valore >= 0 else "#C75B52"
        for valore in miglioramenti
    ]

    fig, ax = plt.subplots(figsize=(14, 8))

    barre = ax.barh(
        etichette,
        miglioramenti,
        color=colori
    )

    ax.bar_label(
        barre,
        fmt="%+.2f",
        padding=5,
        fontsize=10
    )

    ax.axvline(
        0,
        color="#555555",
        linewidth=1
    )

    ax.invert_yaxis()

    ax.margins(x=0.20)

    ax.set_title(
        "Contributo delle variabili categoriche "
        "alla riduzione dell'errore di previsione",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_xlabel(
        "Riduzione del MAE rispetto alla strategia O (USD)"
    )

    ax.grid(axis="x", alpha=0.25)

    ax.set_axisbelow(True)

    fig.text(
        0.5,
        0.045,
        f"MAE del riferimento numerico: "
        f"{riferimento:.2f} USD.",
        ha="center",
        fontsize=10
    )

    fig.text(
        0.5,
        0.02,
        "Valori positivi: miglioramento. "
        "Valori negativi: peggioramento.",
        ha="center",
        fontsize=10
    )

    fig.tight_layout(
        rect=[0, 0.09, 1, 1]
    )

    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ---------------------------------------------------------
# 12. GRAFICO DELLA DIMENSIONALITA'
# ---------------------------------------------------------

def crea_grafico_dimensionalita(
    risultati,
    percorso
):
    """Confronta il numero medio di feature."""

    # Recupera la dimensionalità media
    # osservata nei cinque fold.
    colonne = [
        risultato["feature_medie"]
        for risultato in risultati
    ]

    etichette = [
        risultato["strategia"]
        for risultato in risultati
    ]

    fig, ax = plt.subplots(figsize=(13, 7))

    # Rappresenta il numero medio di colonne.
    barre = ax.bar(
        etichette,
        colonne,
        color="#487EAF"
    )

    ax.bar_label(
        barre,
        fmt="%.1f",
        padding=4,
        fontsize=10
    )

    ax.set_title(
        "Dimensionalità delle caratteristiche "
        "dopo la codifica One-Hot",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_xlabel("Strategia")

    ax.set_ylabel(
        "Numero medio di caratteristiche"
    )

    ax.set_ylim(
        0,
        max(colonne) * 1.20
    )

    ax.yaxis.set_major_formatter(
        FuncFormatter(formato_migliaia)
    )

    ax.grid(axis="y", alpha=0.25)

    ax.set_axisbelow(True)

    # Specifica perché il numero di colonne
    # può cambiare tra i diversi fold.
    fig.text(
        0.5,
        0.025,
        "Media sui cinque fold. Le categorie frequenti "
        "vengono apprese separatamente in ogni fold.",
        ha="center",
        fontsize=10
    )

    fig.tight_layout(
        rect=[0, 0.07, 1, 1]
    )

    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ---------------------------------------------------------
# 13. FUNZIONE PRINCIPALE
# ---------------------------------------------------------

def main():

    # Definisce il percorso del dataset filtrato.
    percorso_csv = (
        CARTELLA_PROGETTO
        / "dati"
        / "vendite_filtrate.csv"
    )

    # Definisce la cartella dei risultati.
    cartella_risultati = (
        CARTELLA_PROGETTO / "risultati"
    )

    cartella_risultati.mkdir(exist_ok=True)

    # Legge caratteristiche numeriche, prezzi e VIN.
    X_numerico, y, vin = leggi_dataset(
        percorso_csv
    )

    # Recupera gli anni effettivi di vendita.
    anni_vendita = leggi_anni_vendita(
        percorso_csv,
        vin
    )

    # Legge e normalizza le categorie originali.
    dati_categorici = leggi_categoriche(
        percorso_csv,
        vin
    )

    # Verifica la coerenza delle dimensioni.
    assert len(X_numerico) == len(y) == len(vin)
    assert len(anni_vendita) == len(vin)
    assert len(vin) == 558799

    # Aggiunge l'anno di vendita alle informazioni
    # numeriche originali.
    X_numerico = np.column_stack([
        X_numerico,
        anni_vendita
    ])

    print("\nFEATURE ENGINEERING")
    print("CODIFICA DELLE VARIABILI CATEGORICHE")
    print("-" * 100)

    print(
        f"Frequenza minima delle categorie: "
        f"{SOGLIA_FREQUENZA}"
    )


    # -----------------------------------------------------
    # 14. SELEZIONE DEL TRAINING SET
    # -----------------------------------------------------

    # Costruisce gli indici originali delle osservazioni.
    indici_originali = np.arange(
        len(vin)
    ).reshape(-1, 1)

    # Recupera gli indici appartenenti al training set
    # mediante la suddivisione per VIN già verificata.
    indici_train, y_train, vin_train = (
        seleziona_training(
            indici_originali,
            y,
            vin
        )
    )

    indici_train = indici_train.ravel()

    # Seleziona esclusivamente le informazioni
    # appartenenti al training set.
    X_numerico_train = X_numerico[indici_train]

    dati_train = {
        nome: valori[indici_train]
        for nome, valori in dati_categorici.items()
    }

    # Verifica la numerosità e l'ordine delle righe.
    assert len(indici_train) == 447030

    assert np.array_equal(
        vin[indici_train],
        vin_train
    )

    assert np.array_equal(
        y[indici_train],
        y_train
    )

    # Libera i riferimenti ai dati completi.
    del X_numerico
    del dati_categorici
    del anni_vendita


    # -----------------------------------------------------
    # 15. PREPARAZIONE DELLE CATEGORIE COMPOSTE
    # -----------------------------------------------------

    # Costruisce marca-modello e
    # marca-modello-allestimento.
    dati_train = costruisci_categorie_composte(
        dati_train
    )

    # Unisce caratteristiche numeriche e categoriche.
    X_train = prepara_matrice(
        X_numerico_train,
        dati_train
    )

    assert len(X_train) == len(y_train)
    assert len(X_train) == len(vin_train)

    print("\nMATRICE DI INGRESSO")
    print("-" * 85)

    print(f"Vendite training: {len(X_train)}")

    print(
        f"Colonne numeriche prima delle trasformazioni: 6"
    )

    print(
        f"Variabili categoriche disponibili: "
        f"{len(VARIABILI_CATEGORICHE)}"
    )

    print(
        f"Colonne complessive prima della codifica: "
        f"{X_train.shape[1]}"
    )

    print(
        f"Feature numeriche dopo le trasformazioni: "
        f"{len(NOMI_FEATURE['N'])}"
    )

    # Libera le strutture non più necessarie.
    del X_numerico_train
    del dati_train


    # -----------------------------------------------------
    # 16. PREPARAZIONE DELLA CROSS-VALIDATION
    # -----------------------------------------------------

    # Costruisce la medesima procedura di validazione
    # utilizzata negli esperimenti precedenti.
    validazione = GroupKFold(
        n_splits=NUMERO_FOLD
    )

    # Materializza i fold una sola volta.
    fold = list(
        validazione.split(
            X_train,
            y_train,
            groups=vin_train
        )
    )

    assert len(fold) == NUMERO_FOLD


    # -----------------------------------------------------
    # 17. VALUTAZIONE DEL RIFERIMENTO NUMERICO
    # -----------------------------------------------------

    risultati = []

    # Valuta innanzitutto la strategia O.
    riferimento = valuta_strategia(
        X_train,
        y_train,
        vin_train,
        fold,
        "O",
        SOGLIA_FREQUENZA
    )

    # Verifica la riproducibilità prima di addestrare
    # le configurazioni categoriche.
    verifica_riferimento(riferimento)

    risultati.append(riferimento)


    # -----------------------------------------------------
    # 18. VALUTAZIONE DELLE VARIABILI CATEGORICHE
    # -----------------------------------------------------

    # Confronta tutte le configurazioni alternative.
    for strategia in STRATEGIE:

        # Il riferimento è già stato valutato.
        if strategia == "O":
            continue

        risultato = valuta_strategia(
            X_train,
            y_train,
            vin_train,
            fold,
            strategia,
            SOGLIA_FREQUENZA
        )

        risultati.append(risultato)


    # -----------------------------------------------------
    # 19. CONFRONTO FINALE
    # -----------------------------------------------------

    confronta_strategie(risultati)


    # -----------------------------------------------------
    # 20. CREAZIONE DEI GRAFICI
    # -----------------------------------------------------

    # Definisce i percorsi dei grafici.
    file_confronto = (
        cartella_risultati
        / "confronto_variabili_categoriche.png"
    )

    file_miglioramento = (
        cartella_risultati
        / "miglioramento_variabili_categoriche.png"
    )

    file_dimensionalita = (
        cartella_risultati
        / "dimensionalita_one_hot.png"
    )

    # Genera il confronto complessivo.
    crea_grafico_confronto(
        risultati,
        file_confronto
    )

    # Genera il confronto delle riduzioni del MAE.
    crea_grafico_miglioramento(
        risultati,
        file_miglioramento
    )

    # Genera il grafico della dimensionalità.
    crea_grafico_dimensionalita(
        risultati,
        file_dimensionalita
    )


    # -----------------------------------------------------
    # 21. CONFERMA DEL COMPLETAMENTO
    # -----------------------------------------------------

    print("\nGrafici salvati in:")

    print(file_confronto)
    print(file_miglioramento)
    print(file_dimensionalita)

    print(
        "\nModelli complessivamente addestrati:",
        len(STRATEGIE) * NUMERO_FOLD
    )

    print(
        "Il dataset filtrato non è stato modificato."
    )

    print(
        "Il test set non è stato utilizzato "
        "per confrontare le strategie."
    )


# Esegue la funzione principale soltanto quando
# lo script viene avviato direttamente.
if __name__ == "__main__":
    main()
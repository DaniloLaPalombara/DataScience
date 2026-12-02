from time import perf_counter

import numpy as np
import matplotlib.pyplot as plt

from scipy.sparse import hstack, csr_matrix

from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

# Riutilizza i parametri e le metriche degli
# esperimenti precedenti.
from gestione_percorrenze import (
    CARTELLA_PROGETTO,
    NUMERO_FOLD,
    calcola_metriche
)

# Recupera lo stesso training set.
from ottimizzazione_soglia import prepara_training

# Riutilizza il preprocessore già verificato.
from codifica_categoriche import crea_preprocessore

# Recupera i nomi delle caratteristiche numeriche.
from nuove_feature import NOMI_FEATURE

# Riutilizza le funzioni di analisi diagnostica.
from analisi_multicollinearita import (
    calcola_vif,
    analizza_condizionamento
)


# ---------------------------------------------------------
# 1. PARAMETRI DELL'ESPERIMENTO
# ---------------------------------------------------------

# Mantiene la frequenza minima delle categorie
# selezionata durante il precedente esperimento.
SOGLIA = 5

# Mantiene la tolleranza numerica selezionata.
TOLLERANZA = 1e-6

# Recupera i nomi delle otto feature numeriche.
NOMI = list(NOMI_FEATURE["N"])

NUMERO_NUMERICHE = len(NOMI)

assert NUMERO_NUMERICHE == 8

# Individua le colonne da trasformare attraverso
# i rispettivi nomi, evitando indici arbitrari.
INDICE_ETA = NOMI.index("eta_veicolo")

INDICE_CONDIZIONE = NOMI.index("condition_score")

INDICE_QUADRATO = NOMI.index("eta_quadrato")

INDICE_INTERAZIONE = NOMI.index("eta_condizione")

# Definisce le configurazioni sperimentali.
STRATEGIE = {
    "W": "Riferimento",
    "X": "Eta' quadratica centrata",
    "Y": "Interazione centrata",
    "Z": "Trasformazioni combinate"
}

# Definisce le strategie che richiedono
# nuovi addestramenti.
NUOVE_STRATEGIE = ["X", "Y", "Z"]

# Conserva le metriche della configurazione
# già valutata nel precedente esperimento.
RIFERIMENTO = {
    "mae": 1891.51,
    "rmse": 3036.52,
    "r2": 0.9028,
    "deviazione_mae": 4.27,
    "negative": 11156,
    "feature_medie": 3554.2,
    "tempo_totale": 107.06
}

# MAE dei singoli fold del riferimento.
MAE_FOLD_RIFERIMENTO = [
    1895.63,
    1884.08,
    1894.13,
    1894.30,
    1889.42
]


# ---------------------------------------------------------
# 2. RECUPERO DELLE FEATURE NUMERICHE ORIGINALI
# ---------------------------------------------------------

def recupera_numeriche_originali(
    matrice,
    preprocessore
):
    """Recupera le feature prima della standardizzazione."""

    # Cerca il ramo numerico del ColumnTransformer.
    #
    # La ricerca per tipo di ultimo componente
    # evita di dipendere dal nome del ramo.
    scaler = None

    for trasformatore in (
        preprocessore.named_transformers_.values()
    ):

        if hasattr(trasformatore, "steps"):

            ultimo = trasformatore.steps[-1][1]

            if isinstance(ultimo, StandardScaler):

                scaler = ultimo

                break

    # Verifica di aver individuato lo scaler
    # della pipeline numerica.
    assert scaler is not None, (
        "StandardScaler numerico non trovato."
    )

    assert scaler.n_features_in_ == NUMERO_NUMERICHE

    # Converte in formato denso esclusivamente
    # le otto colonne numeriche.
    numeriche_standardizzate = (
        matrice[:, :NUMERO_NUMERICHE]
        .toarray()
    )

    # Inverte la standardizzazione per recuperare
    # le caratteristiche numeriche già imputate
    # e trasformate dalla pipeline originale.
    numeriche_originali = scaler.inverse_transform(
        numeriche_standardizzate
    )

    # Verifica la validità dei valori recuperati.
    assert np.isfinite(
        numeriche_originali
    ).all()

    # Recupera l'età e la condizione.
    eta = numeriche_originali[:, INDICE_ETA]

    condizione = (
        numeriche_originali[:, INDICE_CONDIZIONE]
    )

    # Verifica che il termine quadratico originale
    # corrisponda effettivamente all'età al quadrato.
    assert np.allclose(
        numeriche_originali[:, INDICE_QUADRATO],
        eta ** 2,
        rtol=1e-8,
        atol=1e-8
    ), "Termine quadratico originale non coerente."

    # Verifica che l'interazione originale
    # corrisponda al prodotto età-condizione.
    assert np.allclose(
        numeriche_originali[:, INDICE_INTERAZIONE],
        eta * condizione,
        rtol=1e-8,
        atol=1e-8
    ), "Interazione originale non coerente."

    return numeriche_originali


# ---------------------------------------------------------
# 3. COSTRUZIONE DELLE FEATURE CENTRATE
# ---------------------------------------------------------

def trasforma_numeriche(
    X,
    strategia,
    media_eta,
    media_condizione
):
    """Costruisce le rappresentazioni alternative."""

    # Copia la matrice per evitare modifiche
    # alla configurazione numerica originale.
    risultato = X.copy()

    # Recupera le variabili principali.
    eta = X[:, INDICE_ETA]

    condizione = X[:, INDICE_CONDIZIONE]

    # Centra le variabili utilizzando esclusivamente
    # le medie apprese dal training.
    eta_centrata = eta - media_eta

    condizione_centrata = (
        condizione - media_condizione
    )

    # Nelle strategie X e Z sostituisce
    # il termine quadratico originale.
    if strategia in ("X", "Z"):

        risultato[:, INDICE_QUADRATO] = (
            eta_centrata ** 2
        )

    # Nelle strategie Y e Z sostituisce
    # l'interazione originale.
    if strategia in ("Y", "Z"):

        risultato[:, INDICE_INTERAZIONE] = (
            eta_centrata * condizione_centrata
        )

    # Mantiene tutte le altre caratteristiche.
    #
    # I termini principali vengono centrati
    # dalla successiva standardizzazione.
    assert risultato.shape == X.shape

    assert np.isfinite(risultato).all()

    return risultato


# ---------------------------------------------------------
# 4. STANDARDIZZAZIONE DELLE NUOVE FEATURE
# ---------------------------------------------------------

def prepara_numeriche(
    X_train,
    X_val,
    strategia
):
    """Trasforma training e validazione senza leakage."""

    # Calcola le medie esclusivamente sul training.
    media_eta = X_train[:, INDICE_ETA].mean()

    media_condizione = (
        X_train[:, INDICE_CONDIZIONE].mean()
    )

    # Costruisce le nuove caratteristiche
    # utilizzando le medie del training.
    train_trasformato = trasforma_numeriche(
        X_train,
        strategia,
        media_eta,
        media_condizione
    )

    # Applica le stesse trasformazioni
    # alle osservazioni di validazione.
    val_trasformato = trasforma_numeriche(
        X_val,
        strategia,
        media_eta,
        media_condizione
    )

    # Standardizza le feature dopo aver costruito
    # i termini quadratici e le interazioni.
    scaler = StandardScaler()

    train_standardizzato = scaler.fit_transform(
        train_trasformato
    )

    val_standardizzato = scaler.transform(
        val_trasformato
    )

    return (
        train_standardizzato,
        val_standardizzato
    )


# ---------------------------------------------------------
# 5. ANALISI DIAGNOSTICA SUL TRAINING COMPLETO
# ---------------------------------------------------------

def analisi_diagnostica(X):
    """Confronta VIF e condizionamento delle strategie."""

    print("\nANALISI DIAGNOSTICA")
    print("-" * 100)

    # Costruisce il preprocessore della strategia V.
    preprocessore = crea_preprocessore(
        "V",
        SOGLIA
    )

    # Apprende il preprocessing sul training completo.
    #
    # Questa operazione è esclusivamente diagnostica:
    # le matrici non vengono riutilizzate nella
    # successiva cross-validation.
    matrice = preprocessore.fit_transform(X)

    # Recupera le otto caratteristiche numeriche
    # prima della standardizzazione.
    numeriche = recupera_numeriche_originali(
        matrice,
        preprocessore
    )

    # Libera la matrice complessiva, poiché
    # l'analisi diagnostica è soltanto numerica.
    del matrice
    del preprocessore

    # Calcola le medie del training completo.
    media_eta = numeriche[:, INDICE_ETA].mean()

    media_condizione = (
        numeriche[:, INDICE_CONDIZIONE].mean()
    )

    print(f"\nEta' media: {media_eta:.6f}")

    print(
        f"Condizione media dopo imputazione: "
        f"{media_condizione:.6f}"
    )

    risultati = {}

    # Analizza tutte e quattro le rappresentazioni.
    for strategia in STRATEGIE:

        print("\n" + "=" * 100)

        print(
            f"STRATEGIA {strategia} - "
            f"{STRATEGIE[strategia]}"
        )

        print("=" * 100)

        # Costruisce la rappresentazione numerica
        # corrispondente alla strategia.
        trasformate = trasforma_numeriche(
            numeriche,
            strategia,
            media_eta,
            media_condizione
        )

        # Standardizza le feature numeriche.
        standardizzate = (
            StandardScaler().fit_transform(
                trasformate
            )
        )

        # Calcola la matrice di correlazione.
        correlazioni = np.corrcoef(
            standardizzate,
            rowvar=False
        )

        # Calcola il VIF delle otto caratteristiche.
        vif = calcola_vif(
            standardizzate,
            NOMI
        )

        # Calcola il numero di condizionamento.
        condizionamento = analizza_condizionamento(
            standardizzate
        )

        # Conserva i risultati diagnostici.
        risultati[strategia] = {
            "correlazioni": correlazioni,
            "vif": {
                elemento["nome"]: elemento["vif"]
                for elemento in vif
            },
            "condizionamento": condizionamento,
            "vif_massimo": max(
                elemento["vif"]
                for elemento in vif
            ),
            "vif_critici": sum(
                elemento["vif"] >= 10
                for elemento in vif
            ),
            "vif_elevati": sum(
                elemento["vif"] >= 5
                for elemento in vif
            )
        }

    # Verifica che la rappresentazione W riproduca
    # il VIF dell'età ottenuto nel precedente script.
    assert np.isclose(
        risultati["W"]["vif"]["eta_veicolo"],
        62.5505,
        atol=0.01,
        rtol=0
    ), "Il VIF originale non e' stato riprodotto."

    # Verifica anche il numero di condizionamento.
    assert np.isclose(
        risultati["W"]["condizionamento"],
        17.942772,
        atol=0.01,
        rtol=0
    )

    print("\nControllo diagnostico di riproducibilita' superato.")

    return risultati


# ---------------------------------------------------------
# 6. CONFRONTO DEI RISULTATI DIAGNOSTICI
# ---------------------------------------------------------

def confronta_diagnostica(risultati):
    """Mostra la variazione della multicollinearità."""

    print("\nCONFRONTO DEI VIF")
    print("-" * 100)

    print(
        f"{'Feature':<30}"
        + "".join(
            f"{strategia:>15}"
            for strategia in STRATEGIE
        )
    )

    # Confronta ciascuna caratteristica nelle
    # quattro rappresentazioni numeriche.
    for nome in NOMI:

        print(
            f"{nome:<30}"
            + "".join(
                f"{risultati[s]['vif'][nome]:>15.4f}"
                for s in STRATEGIE
            )
        )

    print("\nRIEPILOGO DELLA MULTICOLLINEARITA'")
    print("-" * 100)

    print(
        f"{'Strategia':<15}"
        f"{'VIF massimo':>18}"
        f"{'VIF >= 5':>15}"
        f"{'VIF >= 10':>15}"
        f"{'Condizionamento':>22}"
    )

    # Mostra gli indicatori complessivi.
    for strategia, dati in risultati.items():

        print(
            f"{strategia:<15}"
            f"{dati['vif_massimo']:>18.4f}"
            f"{dati['vif_elevati']:>15}"
            f"{dati['vif_critici']:>15}"
            f"{dati['condizionamento']:>22.4f}"
        )


# ---------------------------------------------------------
# 7. INIZIALIZZAZIONE DELLA CROSS-VALIDATION
# ---------------------------------------------------------

def inizializza_risultati(numero_vendite):
    """Prepara le strutture delle nuove strategie."""

    risultati = {}

    for strategia in NUOVE_STRATEGIE:

        risultati[strategia] = {

            # Conserva una previsione out-of-fold
            # per ciascuna vendita del training.
            "previsioni": np.full(
                numero_vendite,
                np.nan
            ),

            # Verifica che ciascuna vendita venga
            # validata esattamente una volta.
            "validazioni": np.zeros(
                numero_vendite,
                dtype=int
            ),

            "metriche_fold": [],

            "feature_fold": [],

            "tempo_preprocessing": 0.0,

            "tempo_trasformazioni": 0.0,

            "tempo_addestramento": 0.0,

            "tempo_previsione": 0.0
        }

    return risultati


# ---------------------------------------------------------
# 8. VALUTAZIONE PREDITTIVA
# ---------------------------------------------------------

def valuta_strategie(X, y, vin):
    """Valuta le rappresentazioni mediante GroupKFold."""

    # Costruisce le stesse suddivisioni per VIN
    # utilizzate negli esperimenti precedenti.
    validazione = GroupKFold(
        n_splits=NUMERO_FOLD
    )

    fold = list(
        validazione.split(
            X,
            y,
            groups=vin
        )
    )

    # Inizializza le strutture dei risultati.
    risultati = inizializza_risultati(len(y))

    for numero_fold, (
        indici_train,
        indici_val
    ) in enumerate(fold, start=1):

        print("\n" + "=" * 100)

        print(
            f"FOLD {numero_fold} DI {NUMERO_FOLD}"
        )

        print("=" * 100)

        # Verifica l'assenza di VIN condivisi
        # tra training e validazione.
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


        # -------------------------------------------------
        # 8.1 PREPROCESSING CONDIVISO
        # -------------------------------------------------

        inizio = perf_counter()

        # Costruisce un solo preprocessore
        # per tutte le strategie del fold.
        preprocessore = crea_preprocessore(
            "V",
            SOGLIA
        )

        # Apprende le trasformazioni esclusivamente
        # sul training del fold.
        matrice_train = preprocessore.fit_transform(
            X[indici_train]
        )

        # Trasforma la validazione senza apprendere
        # ulteriori informazioni.
        matrice_val = preprocessore.transform(
            X[indici_val]
        )

        # Verifica la rappresentazione sparsa.
        assert hasattr(matrice_train, "nnz")

        assert hasattr(matrice_val, "nnz")

        # Recupera le feature numeriche prima
        # della standardizzazione originale.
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

        # Conserva il blocco categorico.
        #
        # Questo blocco rimane invariato per tutte
        # le rappresentazioni numeriche.
        categoriche_train = (
            matrice_train[:, NUMERO_NUMERICHE:]
            .tocsr()
        )

        categoriche_val = (
            matrice_val[:, NUMERO_NUMERICHE:]
            .tocsr()
        )

        numero_feature_originali = (
            matrice_train.shape[1]
        )

        # Libera le matrici complete originali.
        del matrice_train
        del matrice_val
        del preprocessore

        tempo_preprocessing = (
            perf_counter() - inizio
        )

        print(
            f"Tempo preprocessing condiviso: "
            f"{tempo_preprocessing:.2f} s"
        )

        print(
            f"Feature complessive: "
            f"{numero_feature_originali}"
        )


        # -------------------------------------------------
        # 8.2 VALUTAZIONE DELLE NUOVE STRATEGIE
        # -------------------------------------------------

        for strategia in NUOVE_STRATEGIE:

            print(
                f"\nSTRATEGIA {strategia} - "
                f"{STRATEGIE[strategia]}"
            )

            print("-" * 80)

            inizio = perf_counter()

            # Costruisce e standardizza
            # le nuove caratteristiche numeriche.
            (
                numeriche_train_nuove,
                numeriche_val_nuove
            ) = prepara_numeriche(
                numeriche_train,
                numeriche_val,
                strategia
            )

            # Unisce il blocco numerico trasformato
            # con il blocco categorico invariato.
            #
            # La matrice complessiva rimane sparsa.
            X_train = hstack([
                csr_matrix(numeriche_train_nuove),
                categoriche_train
            ], format="csr")

            X_val = hstack([
                csr_matrix(numeriche_val_nuove),
                categoriche_val
            ], format="csr")

            # Verifica che nessuna caratteristica
            # sia stata aggiunta o eliminata.
            assert (
                X_train.shape[1]
                == numero_feature_originali
            )

            assert X_train.shape[1] == X_val.shape[1]

            assert np.isfinite(X_train.data).all()

            assert np.isfinite(X_val.data).all()

            tempo_trasformazioni = (
                perf_counter() - inizio
            )

            # Costruisce il modello mantenendo
            # la tolleranza selezionata.
            modello = LinearRegression(
                tol=TOLLERANZA
            )

            # Misura il tempo di addestramento.
            inizio = perf_counter()

            modello.fit(
                X_train,
                y[indici_train]
            )

            tempo_addestramento = (
                perf_counter() - inizio
            )

            # Misura il tempo di previsione.
            inizio = perf_counter()

            previsioni = modello.predict(X_val)

            tempo_previsione = (
                perf_counter() - inizio
            )

            # Verifica la validità delle previsioni.
            assert np.isfinite(previsioni).all()

            # Calcola le metriche del fold.
            metriche = calcola_metriche(
                y[indici_val],
                previsioni
            )

            risultato = risultati[strategia]

            # Conserva le previsioni OOF
            # nelle rispettive posizioni.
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
                X_train.shape[1]
            )

            # Registra i tempi delle operazioni.
            risultato["tempo_preprocessing"] += (
                tempo_preprocessing
            )

            risultato["tempo_trasformazioni"] += (
                tempo_trasformazioni
            )

            risultato["tempo_addestramento"] += (
                tempo_addestramento
            )

            risultato["tempo_previsione"] += (
                tempo_previsione
            )

            # Confronta il MAE con quello dello
            # stesso fold dell'esperimento precedente.
            differenza = (
                metriche["mae"]
                - MAE_FOLD_RIFERIMENTO[
                    numero_fold - 1
                ]
            )

            print(
                f"MAE: {metriche['mae']:.2f} USD"
            )

            print(
                f"RMSE: {metriche['rmse']:.2f} USD"
            )

            print(f"R2: {metriche['r2']:.4f}")

            print(
                f"Differenza MAE rispetto a W: "
                f"{differenza:+.4f} USD"
            )

            print(
                "Previsioni negative:",
                int((previsioni < 0).sum())
            )

            print(
                f"Tempo trasformazioni: "
                f"{tempo_trasformazioni:.2f} s"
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
            del numeriche_train_nuove
            del numeriche_val_nuove

        # Libera le strutture condivise prima
        # di passare al fold successivo.
        del numeriche_train
        del numeriche_val
        del categoriche_train
        del categoriche_val

    return risultati


# ---------------------------------------------------------
# 9. CALCOLO DELLE METRICHE COMPLESSIVE
# ---------------------------------------------------------

def calcola_riepilogo(risultati, y):
    """Calcola le metriche aggregate out-of-fold."""

    # Inserisce il riferimento già disponibile.
    riepilogo = {
        "W": RIFERIMENTO.copy()
    }

    for strategia, risultato in risultati.items():

        # Verifica la copertura completa
        # delle osservazioni di validazione.
        assert (
            risultato["validazioni"] == 1
        ).all()

        previsioni = risultato["previsioni"]

        assert np.isfinite(previsioni).all()

        # Calcola le metriche su tutte
        # le previsioni out-of-fold.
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

        # Calcola la dimensionalità media.
        feature_medie = np.mean(
            risultato["feature_fold"]
        )

        # Verifica che la dimensionalità coincida
        # con quella della strategia di riferimento.
        assert np.isclose(
            feature_medie,
            RIFERIMENTO["feature_medie"]
        )

        # Stima il tempo di valutazione autonoma
        # della configurazione.
        tempo_totale = (
            risultato["tempo_preprocessing"]
            + risultato["tempo_trasformazioni"]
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
            "tempo_totale": tempo_totale,
            "tempo_addestramento":
                risultato["tempo_addestramento"]
        }

    return riepilogo


# ---------------------------------------------------------
# 10. CONFRONTO PREDITTIVO FINALE
# ---------------------------------------------------------

def confronta_prestazioni(riepilogo):
    """Confronta accuratezza e costo computazionale."""

    print("\nCONFRONTO FINALE DELLE PRESTAZIONI")
    print("-" * 135)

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

    print("\nCONFRONTO RISPETTO ALLA STRATEGIA W")
    print("-" * 110)

    print(
        f"{'Strategia':<15}"
        f"{'Variazione MAE':>20}"
        f"{'Variazione MAE (%)':>25}"
        f"{'Risparmio tempo (%)':>25}"
    )

    for strategia, dati in riepilogo.items():

        # Un aumento positivo indica
        # un peggioramento del MAE.
        variazione_mae = (
            dati["mae"]
            - RIFERIMENTO["mae"]
        )

        variazione_percentuale = (
            variazione_mae
            / RIFERIMENTO["mae"]
            * 100
        )

        # Un risparmio positivo indica
        # una diminuzione del tempo osservato.
        risparmio_tempo = (
            1
            - dati["tempo_totale"]
            / RIFERIMENTO["tempo_totale"]
        ) * 100

        print(
            f"{strategia:<15}"
            f"{variazione_mae:>+20.4f}"
            f"{variazione_percentuale:>+25.6f}"
            f"{risparmio_tempo:>25.2f}"
        )


# ---------------------------------------------------------
# 11. GRAFICO DEL CONFRONTO DEI VIF
# ---------------------------------------------------------

def crea_grafico_vif(risultati, percorso):
    """Confronta i VIF prima e dopo la centratura."""

    posizioni = np.arange(NUMERO_NUMERICHE)

    larghezza = 0.19

    colori = [
        "#174A7E",
        "#83B5DB",
        "#E0A052",
        "#269B72"
    ]

    fig, ax = plt.subplots(figsize=(15, 8))

    # Rappresenta le quattro configurazioni
    # mediante barre affiancate.
    for indice, strategia in enumerate(STRATEGIE):

        valori = [
            risultati[strategia]["vif"][nome]
            for nome in NOMI
        ]

        # Il grafico è progettato per VIF finiti.
        # Un valore infinito richiede una
        # rappresentazione grafica specifica.
        assert np.isfinite(valori).all()

        ax.bar(
            posizioni
            + (indice - 1.5) * larghezza,
            valori,
            larghezza,
            label=strategia,
            color=colori[indice]
        )

    # Evidenzia le soglie diagnostiche.
    ax.axhline(
        5,
        color="#E0A052",
        linestyle="--",
        linewidth=1.5,
        label="VIF = 5"
    )

    ax.axhline(
        10,
        color="#C75B52",
        linestyle="--",
        linewidth=1.5,
        label="VIF = 10"
    )

    # Inserisce i nomi delle caratteristiche.
    ax.set_xticks(
        posizioni,
        labels=[
            nome.replace("_", " ")
            for nome in NOMI
        ],
        rotation=30,
        ha="right"
    )

    ax.set_title(
        "Effetto della centratura delle caratteristiche "
        "sulla multicollinearita' numerica",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_ylabel(
        "Variance Inflation Factor (VIF)"
    )

    ax.legend(ncol=3)

    ax.grid(axis="y", alpha=0.25)

    ax.set_axisbelow(True)

    # Specifica la procedura diagnostica.
    fig.text(
        0.5,
        0.025,
        "Analisi sul training set completo. "
        "W: riferimento; X: quadrato centrato; "
        "Y: interazione centrata; Z: entrambe.",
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
# 12. GRAFICO DEL CONDIZIONAMENTO NUMERICO
# ---------------------------------------------------------

def crea_grafico_condizionamento(
    risultati,
    percorso
):
    """Confronta il condizionamento delle strategie."""

    etichette = [
        f"{s}\n{STRATEGIE[s]}"
        for s in STRATEGIE
    ]

    valori = [
        risultati[s]["condizionamento"]
        for s in STRATEGIE
    ]

    assert np.isfinite(valori).all()

    fig, ax = plt.subplots(figsize=(12, 7))

    # Rappresenta il numero di condizionamento
    # del blocco numerico standardizzato.
    barre = ax.bar(
        etichette,
        valori,
        color=[
            "#174A7E",
            "#83B5DB",
            "#E0A052",
            "#269B72"
        ]
    )

    ax.bar_label(
        barre,
        fmt="%.2f",
        padding=5
    )

    ax.set_title(
        "Effetto della centratura sul condizionamento "
        "delle caratteristiche numeriche",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_ylabel(
        "Numero di condizionamento"
    )

    ax.set_ylim(
        0,
        max(valori) * 1.20
    )

    ax.grid(axis="y", alpha=0.25)

    ax.set_axisbelow(True)

    # Precisa che il condizionamento riguarda
    # esclusivamente il blocco numerico.
    fig.text(
        0.5,
        0.025,
        "Blocco numerico standardizzato "
        "comprendente l'intercetta. "
        "Statistiche calcolate sul training set.",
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
# 13. GRAFICO DELLE PRESTAZIONI PREDITTIVE
# ---------------------------------------------------------

def crea_grafico_prestazioni(
    riepilogo,
    percorso
):
    """Confronta MAE e RMSE delle rappresentazioni."""

    etichette = [
        f"{s}\n{STRATEGIE[s]}"
        for s in STRATEGIE
    ]

    mae = [
        riepilogo[s]["mae"]
        for s in STRATEGIE
    ]

    rmse = [
        riepilogo[s]["rmse"]
        for s in STRATEGIE
    ]

    posizioni = np.arange(len(STRATEGIE))

    larghezza = 0.35

    fig, ax = plt.subplots(figsize=(13, 7))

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

    # Inserisce i valori sopra le barre.
    for barre in (barre_mae, barre_rmse):

        ax.bar_label(
            barre,
            fmt="%.2f",
            padding=4
        )

    ax.set_xticks(
        posizioni,
        labels=etichette
    )

    ax.set_title(
        "Prestazioni predittive dopo la riduzione "
        "della multicollinearita' numerica",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_ylabel(
        "Errore di previsione (USD)"
    )

    ax.set_ylim(
        0,
        max(mae + rmse) * 1.20
    )

    ax.legend()

    ax.grid(axis="y", alpha=0.25)

    ax.set_axisbelow(True)

    # Specifica la procedura di validazione
    # e la provenienza del riferimento.
    fig.text(
        0.5,
        0.025,
        "GroupKFold a 5 fold - Metriche OOF. "
        "Riferimento W da precedente esecuzione.",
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
# 14. GRAFICO DEI TEMPI DI CALCOLO
# ---------------------------------------------------------

def crea_grafico_tempi(riepilogo, percorso):
    """Confronta i tempi delle quattro configurazioni."""

    etichette = [
        f"{s}\n{STRATEGIE[s]}"
        for s in STRATEGIE
    ]

    tempi = [
        riepilogo[s]["tempo_totale"]
        for s in STRATEGIE
    ]

    fig, ax = plt.subplots(figsize=(13, 7))

    # Rappresenta il costo computazionale
    # stimato per ciascuna configurazione autonoma.
    barre = ax.bar(
        etichette,
        tempi,
        color=[
            "#E0A052",
            "#487EAF",
            "#487EAF",
            "#487EAF"
        ]
    )

    ax.bar_label(
        barre,
        fmt="%.2f s",
        padding=4
    )

    ax.set_title(
        "Costo computazionale delle rappresentazioni "
        "numeriche alternative",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_ylabel(
        "Tempo per cinque fold (secondi)"
    )

    ax.set_ylim(
        0,
        max(tempi) * 1.20
    )

    ax.grid(axis="y", alpha=0.25)

    ax.set_axisbelow(True)

    # Specifica i limiti del confronto temporale.
    fig.text(
        0.5,
        0.045,
        "Il riferimento W proviene "
        "dal precedente esperimento.",
        ha="center",
        fontsize=10
    )

    fig.text(
        0.5,
        0.02,
        "I nuovi tempi includono preprocessing, "
        "trasformazioni, addestramento e previsione.",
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
# 15. FUNZIONE PRINCIPALE
# ---------------------------------------------------------

def main():

    print("\nFEATURE ENGINEERING")

    print(
        "RIDUZIONE DELLA MULTICOLLINEARITA' NUMERICA"
    )

    print("-" * 100)

    # Recupera lo stesso training set
    # degli esperimenti precedenti.
    X_train, y_train, vin_train = (
        prepara_training()
    )

    # Verifica le dimensioni delle strutture.
    assert len(X_train) == 447030

    assert len(X_train) == len(y_train)

    assert len(X_train) == len(vin_train)

    assert X_train.shape[1] == 12

    print(f"\nFrequenza minima: {SOGLIA}")

    print(f"Tolleranza: {TOLLERANZA:.0e}")


    # -----------------------------------------------------
    # 16. ESECUZIONE DELL'ANALISI DIAGNOSTICA
    # -----------------------------------------------------

    inizio_diagnostica = perf_counter()

    diagnostica = analisi_diagnostica(
        X_train
    )

    confronta_diagnostica(
        diagnostica
    )

    tempo_diagnostica = (
        perf_counter() - inizio_diagnostica
    )


    # -----------------------------------------------------
    # 17. ESECUZIONE DELLA CROSS-VALIDATION
    # -----------------------------------------------------

    inizio_validazione = perf_counter()

    risultati = valuta_strategie(
        X_train,
        y_train,
        vin_train
    )

    riepilogo = calcola_riepilogo(
        risultati,
        y_train
    )

    confronta_prestazioni(
        riepilogo
    )

    tempo_validazione = (
        perf_counter() - inizio_validazione
    )


    # -----------------------------------------------------
    # 18. CREAZIONE DEI GRAFICI
    # -----------------------------------------------------

    # Definisce la cartella dei risultati.
    cartella = (
        CARTELLA_PROGETTO / "risultati"
    )

    cartella.mkdir(exist_ok=True)

    # Definisce i percorsi dei nuovi grafici.
    file_vif = (
        cartella
        / "confronto_vif_centratura.png"
    )

    file_condizionamento = (
        cartella
        / "condizionamento_feature_centrate.png"
    )

    file_prestazioni = (
        cartella
        / "prestazioni_feature_centrate.png"
    )

    file_tempi = (
        cartella
        / "tempi_feature_centrate.png"
    )

    # Genera i grafici diagnostici.
    crea_grafico_vif(
        diagnostica,
        file_vif
    )

    crea_grafico_condizionamento(
        diagnostica,
        file_condizionamento
    )

    # Genera i grafici predittivi.
    crea_grafico_prestazioni(
        riepilogo,
        file_prestazioni
    )

    crea_grafico_tempi(
        riepilogo,
        file_tempi
    )


    # -----------------------------------------------------
    # 19. CONFERMA DEL COMPLETAMENTO
    # -----------------------------------------------------

    print("\nGrafici salvati in:")

    print(file_vif)
    print(file_condizionamento)
    print(file_prestazioni)
    print(file_tempi)

    print(
        "\nNuovi modelli predittivi addestrati:",
        len(NUOVE_STRATEGIE) * NUMERO_FOLD
    )

    print(
        "Regressioni ausiliarie per il VIF:",
        len(STRATEGIE) * NUMERO_NUMERICHE
    )

    print(
        f"Tempo analisi diagnostica: "
        f"{tempo_diagnostica:.2f} secondi"
    )

    print(
        f"Tempo effettivo cross-validation: "
        f"{tempo_validazione:.2f} secondi"
    )

    print(
        "La strategia W non e' stata "
        "nuovamente addestrata."
    )

    print(
        "Nessuna caratteristica eliminata."
    )

    print(
        "La matrice categorica e' rimasta sparsa."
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
from time import perf_counter

import numpy as np
import matplotlib.pyplot as plt

from matplotlib.ticker import FuncFormatter
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupKFold

# Riutilizza i parametri, le metriche e la formattazione
# numerica degli esperimenti precedenti.
from gestione_percorrenze import (
    CARTELLA_PROGETTO,
    NUMERO_FOLD,
    calcola_metriche,
    formato_migliaia
)

# Riutilizza la preparazione del training set
# dell'esperimento sulle frequenze minime.
from ottimizzazione_soglia import prepara_training

# Riutilizza il preprocessore delle caratteristiche
# numeriche e categoriche già verificato.
from codifica_categoriche import crea_preprocessore


# ---------------------------------------------------------
# 1. PARAMETRI DELL'ESPERIMENTO
# ---------------------------------------------------------

# Mantiene la configurazione categorica completa.
STRATEGIA = "V"

# Mantiene la frequenza minima selezionata
# durante il precedente esperimento.
SOGLIA = 5

# Definisce le nuove tolleranze da valutare.
#
# La tolleranza 1e-8 non viene nuovamente valutata,
# perché disponiamo già dei relativi risultati.
TOLLERANZE = [1e-6, 1e-4]

# Conserva i risultati della precedente esecuzione
# della strategia V con frequenza minima pari a 5.
RIFERIMENTO = {
    "tolleranza": 1e-8,
    "mae": 1891.50,
    "rmse": 3036.52,
    "r2": 0.9028,
    "deviazione_mae": 4.30,
    "negative": 11158,
    "feature_medie": 3554.20,
    "tempo_totale": 243.77
}

# MAE dei singoli fold del precedente esperimento.
#
# Questi valori permettono di confrontare le nuove
# tolleranze anche a livello di singolo fold.
MAE_FOLD_RIFERIMENTO = [
    1895.69,
    1884.01,
    1894.16,
    1894.21,
    1889.43
]


# ---------------------------------------------------------
# 2. INIZIALIZZAZIONE DEI RISULTATI
# ---------------------------------------------------------

def inizializza_risultati(numero_vendite):
    """Prepara le strutture per conservare i risultati."""

    risultati = {}

    # Crea una struttura indipendente
    # per ciascuna tolleranza.
    for tolleranza in TOLLERANZE:

        risultati[tolleranza] = {
            "previsioni_oof": np.full(
                numero_vendite,
                np.nan
            ),

            "conteggio_validazioni": np.zeros(
                numero_vendite,
                dtype=int
            ),

            "metriche_fold": [],

            "feature_fold": [],

            "tempo_preprocessing": 0.0,

            "tempo_addestramento": 0.0,

            "tempo_previsione": 0.0
        }

    return risultati


# ---------------------------------------------------------
# 3. VALUTAZIONE DELLE TOLLERANZE
# ---------------------------------------------------------

def valuta_tolleranze(X, y, vin, fold):
    """Confronta le tolleranze sugli stessi cinque fold."""

    # Inizializza le strutture dei risultati.
    risultati = inizializza_risultati(len(y))

    # Analizza separatamente ciascun fold.
    for numero_fold, (
        indici_train,
        indici_val
    ) in enumerate(fold, start=1):

        print("\n" + "=" * 95)
        print(f"FOLD {numero_fold} DI {NUMERO_FOLD}")
        print("=" * 95)

        # Verifica l'assenza di VIN condivisi
        # tra addestramento e validazione.
        assert not set(
            vin[indici_train]
        ).intersection(
            set(vin[indici_val])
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
        # 3.1 PREPROCESSING CONDIVISO
        # -------------------------------------------------

        print("\nPreparazione delle caratteristiche...")

        # Avvia la misurazione del preprocessing.
        inizio_preprocessing = perf_counter()

        # Crea un preprocessore indipendente
        # per il fold corrente.
        preprocessore = crea_preprocessore(
            STRATEGIA,
            SOGLIA
        )

        # Apprende imputazione, trasformazioni,
        # standardizzazione e codifica categorica
        # esclusivamente dal training del fold.
        X_train = preprocessore.fit_transform(
            X[indici_train]
        )

        # Trasforma la validazione utilizzando
        # soltanto le informazioni già apprese.
        X_val = preprocessore.transform(
            X[indici_val]
        )

        # Calcola il tempo del preprocessing.
        durata_preprocessing = (
            perf_counter() - inizio_preprocessing
        )

        # Verifica che le matrici siano sparse.
        assert hasattr(X_train, "nnz")
        assert hasattr(X_val, "nnz")

        # Verifica che tutte le feature siano finite.
        assert np.isfinite(X_train.data).all()
        assert np.isfinite(X_val.data).all()

        # Verifica che training e validazione
        # abbiano lo stesso numero di colonne.
        assert X_train.shape[1] == X_val.shape[1]

        numero_feature = X_train.shape[1]

        # Calcola la densità della matrice.
        densita = (
            X_train.nnz
            / (X_train.shape[0] * X_train.shape[1])
            * 100
        )

        print(f"Feature ottenute: {numero_feature}")

        print(
            f"Densita' della matrice: "
            f"{densita:.4f}%"
        )

        print(
            f"Tempo preprocessing: "
            f"{durata_preprocessing:.2f} secondi"
        )


        # -------------------------------------------------
        # 3.2 ADDESTRAMENTO DELLE REGRESSIONI
        # -------------------------------------------------

        # Riutilizza le stesse matrici trasformate
        # per entrambe le tolleranze.
        for tolleranza in TOLLERANZE:

            print(
                f"\nADDESTRAMENTO CON TOLLERANZA "
                f"{tolleranza:.0e}"
            )

            print("-" * 75)

            # Costruisce la regressione lineare
            # modificando esclusivamente la tolleranza.
            modello = LinearRegression(
                tol=tolleranza
            )

            # Misura separatamente il tempo
            # necessario per addestrare il modello.
            inizio_addestramento = perf_counter()

            modello.fit(
                X_train,
                y[indici_train]
            )

            durata_addestramento = (
                perf_counter()
                - inizio_addestramento
            )

            # Misura separatamente il tempo
            # necessario per produrre le previsioni.
            inizio_previsione = perf_counter()

            previsioni = modello.predict(X_val)

            durata_previsione = (
                perf_counter()
                - inizio_previsione
            )

            # Verifica la validità delle previsioni.
            assert np.isfinite(previsioni).all()

            # Calcola MAE, RMSE e R2 del fold.
            metriche = calcola_metriche(
                y[indici_val],
                previsioni
            )

            # Recupera la struttura corrispondente
            # alla tolleranza corrente.
            risultato = risultati[tolleranza]

            # Conserva le previsioni nelle posizioni
            # originali delle osservazioni.
            risultato["previsioni_oof"][
                indici_val
            ] = previsioni

            # Registra il numero di validazioni.
            risultato["conteggio_validazioni"][
                indici_val
            ] += 1

            # Conserva le metriche del fold.
            risultato["metriche_fold"].append(
                metriche
            )

            # Conserva la dimensionalità della matrice.
            risultato["feature_fold"].append(
                numero_feature
            )

            # Registra il tempo del preprocessing.
            #
            # Il tempo viene attribuito a entrambe
            # le configurazioni per stimare il costo
            # di una loro eventuale esecuzione autonoma.
            risultato["tempo_preprocessing"] += (
                durata_preprocessing
            )

            # Registra i tempi specifici del modello.
            risultato["tempo_addestramento"] += (
                durata_addestramento
            )

            risultato["tempo_previsione"] += (
                durata_previsione
            )

            # Conta le previsioni negative.
            numero_negative = int(
                (previsioni < 0).sum()
            )

            # Confronta il MAE con il risultato
            # precedente dello stesso fold.
            differenza_mae = (
                metriche["mae"]
                - MAE_FOLD_RIFERIMENTO[
                    numero_fold - 1
                ]
            )

            # Mostra i risultati immediatamente.
            print(
                f"MAE: "
                f"{metriche['mae']:.2f} USD"
            )

            print(
                f"RMSE: "
                f"{metriche['rmse']:.2f} USD"
            )

            print(f"R2: {metriche['r2']:.4f}")

            print(
                f"Differenza MAE rispetto "
                f"al riferimento: "
                f"{differenza_mae:+.2f} USD"
            )

            print(
                f"Previsioni negative: "
                f"{numero_negative}"
            )

            print(
                f"Tempo addestramento: "
                f"{durata_addestramento:.2f} secondi"
            )

            print(
                f"Tempo previsione: "
                f"{durata_previsione:.2f} secondi"
            )

            # Libera il modello prima di passare
            # alla tolleranza successiva.
            del modello

        # Libera le matrici trasformate
        # soltanto dopo aver valutato entrambe
        # le tolleranze.
        del X_train
        del X_val
        del preprocessore

    return risultati


# ---------------------------------------------------------
# 4. CALCOLO DELLE METRICHE COMPLESSIVE
# ---------------------------------------------------------

def calcola_risultati_complessivi(risultati, y):
    """Calcola le metriche aggregate out-of-fold."""

    # Inserisce il riferimento già disponibile,
    # evitando di ripetere cinque addestramenti.
    riepilogo = [RIFERIMENTO.copy()]

    # Analizza i risultati delle nuove tolleranze.
    for tolleranza in TOLLERANZE:

        risultato = risultati[tolleranza]

        # Recupera tutte le previsioni out-of-fold.
        previsioni = risultato["previsioni_oof"]

        # Verifica che ciascuna osservazione sia
        # stata validata esattamente una volta.
        assert (
            risultato["conteggio_validazioni"] == 1
        ).all()

        assert np.isfinite(previsioni).all()

        # Calcola le metriche complessive.
        metriche = calcola_metriche(
            y,
            previsioni
        )

        # Calcola la variabilità del MAE tra i fold.
        deviazione_mae = np.std([
            valori["mae"]
            for valori in risultato["metriche_fold"]
        ])

        # Calcola il numero medio di caratteristiche.
        feature_medie = np.mean(
            risultato["feature_fold"]
        )

        # Verifica che la dimensionalità corrisponda
        # al precedente esperimento con soglia 5.
        assert np.isclose(
            feature_medie,
            RIFERIMENTO["feature_medie"]
        )

        # Conta le previsioni negative complessive.
        numero_negative = int(
            (previsioni < 0).sum()
        )

        # Stima il tempo necessario per valutare
        # autonomamente questa configurazione.
        #
        # Il preprocessing condiviso viene incluso
        # per rendere il confronto più significativo.
        tempo_totale = (
            risultato["tempo_preprocessing"]
            + risultato["tempo_addestramento"]
            + risultato["tempo_previsione"]
        )

        # Conserva tutte le informazioni necessarie
        # per il confronto conclusivo.
        dati = {
            "tolleranza": tolleranza,
            "mae": metriche["mae"],
            "rmse": metriche["rmse"],
            "r2": metriche["r2"],
            "deviazione_mae": deviazione_mae,
            "negative": numero_negative,
            "feature_medie": feature_medie,
            "tempo_totale": tempo_totale,

            "tempo_preprocessing":
                risultato["tempo_preprocessing"],

            "tempo_addestramento":
                risultato["tempo_addestramento"],

            "tempo_previsione":
                risultato["tempo_previsione"],

            "minimo_previsto": previsioni.min(),

            "massimo_previsto": previsioni.max()
        }

        riepilogo.append(dati)

    return riepilogo


# ---------------------------------------------------------
# 5. CONFRONTO FINALE
# ---------------------------------------------------------

def confronta_risultati(riepilogo):
    """Confronta accuratezza e costo computazionale."""

    print("\nCONFRONTO FINALE DELLE TOLLERANZE")
    print("-" * 125)

    print(
        f"{'Tolleranza':<15}"
        f"{'MAE OOF':>15}"
        f"{'RMSE OOF':>15}"
        f"{'R2 OOF':>12}"
        f"{'Dev. MAE':>14}"
        f"{'Negative':>12}"
        f"{'Tempo (s)':>15}"
    )

    # Mostra le prestazioni di tutte le configurazioni.
    for risultato in riepilogo:

        print(
            f"{risultato['tolleranza']:<15.0e}"
            f"{risultato['mae']:>15.2f}"
            f"{risultato['rmse']:>15.2f}"
            f"{risultato['r2']:>12.4f}"
            f"{risultato['deviazione_mae']:>14.2f}"
            f"{risultato['negative']:>12}"
            f"{risultato['tempo_totale']:>15.2f}"
        )

    print("\nCONFRONTO RISPETTO A 1e-8")
    print("-" * 110)

    print(
        f"{'Tolleranza':<15}"
        f"{'Aumento MAE':>20}"
        f"{'Aumento MAE (%)':>22}"
        f"{'Risparmio tempo (%)':>24}"
    )

    # Confronta ogni configurazione
    # con il riferimento precedente.
    for risultato in riepilogo:

        # Un valore positivo indica un peggioramento.
        aumento_mae = (
            risultato["mae"]
            - RIFERIMENTO["mae"]
        )

        aumento_percentuale = (
            aumento_mae
            / RIFERIMENTO["mae"]
            * 100
        )

        # Un valore positivo indica una riduzione
        # del tempo rispetto al riferimento.
        risparmio_tempo = (
            1
            - risultato["tempo_totale"]
            / RIFERIMENTO["tempo_totale"]
        ) * 100

        print(
            f"{risultato['tolleranza']:<15.0e}"
            f"{aumento_mae:>20.2f}"
            f"{aumento_percentuale:>22.4f}"
            f"{risparmio_tempo:>24.2f}"
        )

    print("\nDETTAGLIO DEI TEMPI DELLE NUOVE CONFIGURAZIONI")
    print("-" * 100)

    # Mostra separatamente i tempi delle operazioni.
    for risultato in riepilogo[1:]:

        print(
            f"\nTolleranza: "
            f"{risultato['tolleranza']:.0e}"
        )

        print(
            f"Preprocessing: "
            f"{risultato['tempo_preprocessing']:.2f} s"
        )

        print(
            f"Addestramento: "
            f"{risultato['tempo_addestramento']:.2f} s"
        )

        print(
            f"Previsione: "
            f"{risultato['tempo_previsione']:.2f} s"
        )

        print(
            f"Prezzo minimo previsto: "
            f"{risultato['minimo_previsto']:.2f} USD"
        )

        print(
            f"Prezzo massimo previsto: "
            f"{risultato['massimo_previsto']:.2f} USD"
        )

    # Individua la configurazione più accurata.
    migliore_mae = min(
        riepilogo,
        key=lambda risultato: risultato["mae"]
    )

    # Individua la configurazione più veloce.
    migliore_tempo = min(
        riepilogo,
        key=lambda risultato: risultato["tempo_totale"]
    )

    print(
        f"\nTolleranza con MAE minimo: "
        f"{migliore_mae['tolleranza']:.0e}"
    )

    print(
        f"Tolleranza con tempo minimo: "
        f"{migliore_tempo['tolleranza']:.0e}"
    )

    # La scelta definitiva verrà effettuata
    # considerando insieme accuratezza,
    # stabilità e costo computazionale.


# ---------------------------------------------------------
# 6. GRAFICO DELLE PRESTAZIONI
# ---------------------------------------------------------

def crea_grafico_errori(riepilogo, percorso):
    """Confronta MAE e RMSE delle tre tolleranze."""

    # Recupera le metriche delle configurazioni.
    mae = [
        risultato["mae"]
        for risultato in riepilogo
    ]

    rmse = [
        risultato["rmse"]
        for risultato in riepilogo
    ]

    etichette = [
        f"{risultato['tolleranza']:.0e}"
        for risultato in riepilogo
    ]

    # Definisce la posizione delle barre.
    posizioni = np.arange(len(riepilogo))

    larghezza = 0.35

    fig, ax = plt.subplots(figsize=(12, 7))

    # Rappresenta MAE e RMSE con barre affiancate.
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

    # Inserisce i valori numerici sopra le barre.
    for barre in [barre_mae, barre_rmse]:

        ax.bar_label(
            barre,
            fmt="%.2f",
            padding=4
        )

    # Inserisce le tolleranze sull'asse orizzontale.
    ax.set_xticks(
        posizioni,
        labels=etichette
    )

    ax.set_title(
        "Effetto della tolleranza numerica "
        "sulle prestazioni della regressione lineare",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_xlabel("Tolleranza del risolutore")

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

    # Specifica la configurazione sperimentale.
    fig.text(
        0.5,
        0.025,
        "Strategia V - Frequenza minima 5 - "
        "GroupKFold a 5 fold. "
        "Riferimento 1e-8 da precedente esecuzione.",
        ha="center",
        fontsize=10
    )

    # Organizza e salva il grafico.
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
# 7. GRAFICO DEI TEMPI DI CALCOLO
# ---------------------------------------------------------

def crea_grafico_tempi(riepilogo, percorso):
    """Confronta i tempi delle tre configurazioni."""

    # Recupera le tolleranze e i tempi.
    etichette = [
        f"{risultato['tolleranza']:.0e}"
        for risultato in riepilogo
    ]

    tempi = [
        risultato["tempo_totale"]
        for risultato in riepilogo
    ]

    fig, ax = plt.subplots(figsize=(12, 7))

    # Rappresenta il tempo mediante barre verticali.
    barre = ax.bar(
        etichette,
        tempi,
        color=[
            "#E0A052",
            "#487EAF",
            "#487EAF"
        ]
    )

    # Inserisce i tempi osservati sopra le barre.
    ax.bar_label(
        barre,
        fmt="%.2f s",
        padding=4
    )

    ax.set_title(
        "Confronto del costo computazionale "
        "delle tolleranze numeriche",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_xlabel("Tolleranza del risolutore")

    ax.set_ylabel("Tempo per cinque fold (secondi)")

    ax.set_ylim(
        0,
        max(tempi) * 1.20
    )

    ax.grid(axis="y", alpha=0.25)

    ax.set_axisbelow(True)

    # Specifica la diversa provenienza dei tempi.
    fig.text(
        0.5,
        0.045,
        "Il riferimento 1e-8 proviene "
        "dall'esperimento precedente.",
        ha="center",
        fontsize=10
    )

    fig.text(
        0.5,
        0.02,
        "Per le nuove tolleranze il tempo include "
        "il preprocessing condiviso, "
        "l'addestramento e la previsione.",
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
# 8. FUNZIONE PRINCIPALE
# ---------------------------------------------------------

def main():

    print("\nFEATURE ENGINEERING")
    print("VERIFICA DELLA STABILITA' NUMERICA")
    print("-" * 95)

    # Recupera lo stesso training set
    # dell'esperimento precedente.
    X_train, y_train, vin_train = (
        prepara_training()
    )

    # Verifica la numerosità delle osservazioni.
    assert len(X_train) == 447030

    assert len(X_train) == len(y_train)

    assert len(X_train) == len(vin_train)

    print(f"\nStrategia: {STRATEGIA}")

    print(f"Frequenza minima: {SOGLIA}")

    print(f"Nuove tolleranze: {TOLLERANZE}")

    # Costruisce la stessa cross-validation
    # utilizzata negli esperimenti precedenti.
    validazione = GroupKFold(
        n_splits=NUMERO_FOLD
    )

    # Materializza le suddivisioni una sola volta.
    fold = list(
        validazione.split(
            X_train,
            y_train,
            groups=vin_train
        )
    )

    assert len(fold) == NUMERO_FOLD


    # -----------------------------------------------------
    # 9. ESECUZIONE DELL'ESPERIMENTO
    # -----------------------------------------------------

    # Misura il tempo effettivo dell'esperimento
    # con preprocessing condiviso.
    inizio = perf_counter()

    risultati = valuta_tolleranze(
        X_train,
        y_train,
        vin_train,
        fold
    )

    durata_effettiva = (
        perf_counter() - inizio
    )

    # Calcola i risultati complessivi OOF.
    riepilogo = calcola_risultati_complessivi(
        risultati,
        y_train
    )

    # Confronta tutte le configurazioni.
    confronta_risultati(riepilogo)


    # -----------------------------------------------------
    # 10. CREAZIONE DEI GRAFICI
    # -----------------------------------------------------

    # Definisce la cartella dei risultati.
    cartella_risultati = (
        CARTELLA_PROGETTO
        / "risultati"
    )

    cartella_risultati.mkdir(exist_ok=True)

    # Definisce i percorsi dei nuovi grafici.
    file_errori = (
        cartella_risultati
        / "confronto_tolleranze_numeriche.png"
    )

    file_tempi = (
        cartella_risultati
        / "tempi_tolleranze_numeriche.png"
    )

    # Genera il confronto delle prestazioni.
    crea_grafico_errori(
        riepilogo,
        file_errori
    )

    # Genera il confronto dei tempi.
    crea_grafico_tempi(
        riepilogo,
        file_tempi
    )


    # -----------------------------------------------------
    # 11. CONFERMA DEL COMPLETAMENTO
    # -----------------------------------------------------

    print("\nGrafici salvati in:")

    print(file_errori)
    print(file_tempi)

    print(
        "\nNuovi modelli addestrati:",
        len(TOLLERANZE) * NUMERO_FOLD
    )

    print(
        "Operazioni complete di preprocessing:",
        NUMERO_FOLD
    )

    print(
        f"Tempo effettivo delle nuove valutazioni: "
        f"{durata_effettiva:.2f} secondi"
    )

    # Conferma il rispetto della procedura sperimentale.
    print(
        "Il riferimento 1e-8 non e' stato "
        "nuovamente addestrato."
    )

    print(
        "Il dataset filtrato non e' stato modificato."
    )

    print(
        "Il test set non e' stato utilizzato "
        "per confrontare le tolleranze."
    )


# Esegue la funzione principale soltanto quando
# lo script viene avviato direttamente.
if __name__ == "__main__":
    main()
from time import perf_counter

import numpy as np
import matplotlib.pyplot as plt

from matplotlib.ticker import FuncFormatter
from sklearn.model_selection import GroupKFold

# Riutilizza la lettura del dataset, la suddivisione
# per VIN e la formattazione dei valori numerici.
from gestione_percorrenze import (
    CARTELLA_PROGETTO,
    NUMERO_FOLD,
    leggi_dataset,
    seleziona_training,
    formato_migliaia
)

# Riutilizza l'estrazione dell'anno di vendita.
from verifica_nuove_feature import leggi_anni_vendita

# Riutilizza la lettura delle variabili categoriche
# e la costruzione delle categorie composte.
from verifica_categoriche import (
    leggi_categoriche,
    costruisci_categorie_composte
)

# Riutilizza la preparazione della matrice
# e la procedura di valutazione già verificata.
from codifica_categoriche import (
    prepara_matrice,
    valuta_strategia
)


# ---------------------------------------------------------
# 1. PARAMETRI DELL'ESPERIMENTO
# ---------------------------------------------------------

# Definisce le frequenze minime da confrontare.
#
# La soglia 1 mantiene tutte le categorie osservate
# durante l'addestramento del rispettivo fold.
SOGLIE = [1, 5, 10, 20, 50, 100]

# Mantiene invariata la configurazione delle feature.
#
# V contiene tutte le caratteristiche numeriche
# e tutte le variabili categoriche considerate.
STRATEGIA = "V"

# Definisce la soglia dell'esperimento precedente.
SOGLIA_RIFERIMENTO = 20

# Conserva il MAE precedentemente ottenuto
# per verificare la riproducibilità.
MAE_RIFERIMENTO = 1958.40


# ---------------------------------------------------------
# 2. PREPARAZIONE DEL TRAINING SET
# ---------------------------------------------------------

def prepara_training():
    """Riproduce la matrice del precedente esperimento."""

    # Definisce il percorso del dataset filtrato.
    percorso_csv = (
        CARTELLA_PROGETTO
        / "dati"
        / "vendite_filtrate.csv"
    )

    # Legge caratteristiche numeriche, target e VIN.
    X_numerico, y, vin = leggi_dataset(
        percorso_csv
    )

    # Estrae gli anni effettivi di vendita.
    anni_vendita = leggi_anni_vendita(
        percorso_csv,
        vin
    )

    # Legge le caratteristiche categoriche normalizzate.
    dati_categorici = leggi_categoriche(
        percorso_csv,
        vin
    )

    # Verifica la corrispondenza delle dimensioni.
    assert len(X_numerico) == len(y) == len(vin)
    assert len(anni_vendita) == len(vin)
    assert len(vin) == 558799

    # Aggiunge l'anno di vendita alle informazioni
    # numeriche necessarie per costruire la strategia N.
    X_numerico = np.column_stack([
        X_numerico,
        anni_vendita
    ])

    # Costruisce gli indici originali delle osservazioni.
    indici_originali = np.arange(
        len(vin)
    ).reshape(-1, 1)

    # Recupera esattamente lo stesso training set
    # utilizzato negli esperimenti precedenti.
    indici_train, y_train, vin_train = (
        seleziona_training(
            indici_originali,
            y,
            vin
        )
    )

    # Converte gli indici in un array unidimensionale.
    indici_train = indici_train.ravel()

    # Verifica la numerosità del training set.
    assert len(indici_train) == 447030

    # Verifica la corrispondenza dei VIN e dei prezzi.
    assert np.array_equal(
        vin[indici_train],
        vin_train
    )

    assert np.array_equal(
        y[indici_train],
        y_train
    )

    # Seleziona esclusivamente le informazioni
    # numeriche appartenenti al training set.
    X_numerico_train = X_numerico[indici_train]

    # Seleziona le informazioni categoriche
    # delle medesime osservazioni.
    dati_train = {
        nome: valori[indici_train]
        for nome, valori in dati_categorici.items()
    }

    # Libera i riferimenti alle strutture complete
    # prima di costruire la matrice di training.
    del X_numerico
    del dati_categorici
    del anni_vendita

    # Costruisce le combinazioni marca-modello
    # e marca-modello-allestimento.
    dati_train = costruisci_categorie_composte(
        dati_train
    )

    # Costruisce la stessa matrice di ingresso
    # utilizzata per le strategie O-V.
    X_train = prepara_matrice(
        X_numerico_train,
        dati_train
    )

    # Verifica dimensioni e allineamento.
    assert len(X_train) == len(y_train)
    assert len(X_train) == len(vin_train)
    assert X_train.shape[1] == 12

    return X_train, y_train, vin_train


# ---------------------------------------------------------
# 3. VALUTAZIONE DELLA SOGLIA
# ---------------------------------------------------------

def valuta_soglia(X, y, vin, fold, soglia):
    """Valuta la strategia V con una determinata soglia."""

    print("\n" + "=" * 100)

    print(
        f"VALUTAZIONE FREQUENZA MINIMA: {soglia}"
    )

    print("=" * 100)

    # Avvia la misurazione del tempo.
    #
    # Il tempo comprende il preprocessing,
    # l'addestramento e la validazione dei cinque fold.
    inizio = perf_counter()

    # Riutilizza la procedura già verificata.
    #
    # L'encoder apprende le frequenze esclusivamente
    # dalle osservazioni di addestramento del fold.
    risultato = valuta_strategia(
        X,
        y,
        vin,
        fold,
        STRATEGIA,
        soglia
    )

    # Calcola il tempo complessivo dell'esperimento.
    durata = perf_counter() - inizio

    # Aggiunge la soglia e il tempo ai risultati.
    risultato["soglia"] = soglia
    risultato["tempo"] = durata

    print(
        f"\nTempo complessivo: {durata:.2f} secondi"
    )

    return risultato


# ---------------------------------------------------------
# 4. CONTROLLO DI RIPRODUCIBILITA'
# ---------------------------------------------------------

def verifica_riferimento(risultato):
    """Verifica il risultato ottenuto con soglia 20."""

    # Calcola la differenza rispetto
    # al precedente MAE arrotondato.
    differenza = abs(
        risultato["mae"] - MAE_RIFERIMENTO
    )

    print("\nCONTROLLO DI RIPRODUCIBILITA'")
    print("-" * 85)

    print(
        f"MAE precedente: "
        f"{MAE_RIFERIMENTO:.2f} USD"
    )

    print(
        f"MAE attuale: "
        f"{risultato['mae']:.2f} USD"
    )

    print(
        f"Differenza assoluta: "
        f"{differenza:.4f} USD"
    )

    # Interrompe l'esperimento se la soglia 20
    # non riproduce il risultato precedente.
    assert differenza <= 0.02, (
        "La soglia 20 non riproduce "
        "il precedente esperimento."
    )

    # Verifica anche la dimensionalità osservata.
    assert risultato["feature_min"] == 2371

    assert risultato["feature_max"] == 2378

    assert np.isclose(
        risultato["feature_medie"],
        2373.60
    )

    print(
        "Controllo di riproducibilita' superato."
    )


# ---------------------------------------------------------
# 5. CONFRONTO FINALE DELLE SOGLIE
# ---------------------------------------------------------

def confronta_soglie(risultati):
    """Confronta accuratezza e dimensionalità."""

    # Recupera il risultato relativo alla soglia 20.
    riferimento = next(
        risultato
        for risultato in risultati
        if risultato["soglia"] == SOGLIA_RIFERIMENTO
    )

    print("\nCONFRONTO FINALE DELLE SOGLIE")
    print("-" * 150)

    print(
        f"{'Soglia':<8}"
        f"{'Feature medie':>15}"
        f"{'MAE OOF':>14}"
        f"{'RMSE OOF':>14}"
        f"{'R2':>10}"
        f"{'Dev. MAE':>12}"
        f"{'Densita (%)':>14}"
        f"{'Negative':>12}"
        f"{'Tempo (s)':>14}"
    )

    # Mostra i risultati di tutte le configurazioni.
    for risultato in risultati:

        print(
            f"{risultato['soglia']:<8}"
            f"{risultato['feature_medie']:>15.2f}"
            f"{risultato['mae']:>14.2f}"
            f"{risultato['rmse']:>14.2f}"
            f"{risultato['r2']:>10.4f}"
            f"{risultato['deviazione_mae']:>12.2f}"
            f"{risultato['densita'] * 100:>14.4f}"
            f"{risultato['negative']:>12}"
            f"{risultato['tempo']:>14.2f}"
        )

    print("\nCONFRONTO RISPETTO ALLA SOGLIA 20")
    print("-" * 110)

    print(
        f"{'Soglia':<10}"
        f"{'Riduzione MAE':>20}"
        f"{'Riduzione MAE (%)':>22}"
        f"{'Riduzione feature (%)':>25}"
    )

    # Confronta tutte le soglie con il riferimento.
    for risultato in risultati:

        # Un valore positivo indica
        # una diminuzione dell'errore.
        riduzione_mae = (
            riferimento["mae"]
            - risultato["mae"]
        )

        riduzione_mae_percentuale = (
            riduzione_mae
            / riferimento["mae"]
            * 100
        )

        # Un valore positivo indica
        # una diminuzione della dimensionalità.
        riduzione_feature = (
            1
            - risultato["feature_medie"]
            / riferimento["feature_medie"]
        ) * 100

        print(
            f"{risultato['soglia']:<10}"
            f"{riduzione_mae:>20.2f}"
            f"{riduzione_mae_percentuale:>22.4f}"
            f"{riduzione_feature:>25.4f}"
        )

    # Individua la configurazione con MAE minimo.
    migliore = min(
        risultati,
        key=lambda risultato: risultato["mae"]
    )

    print(
        f"\nSoglia con MAE OOF minimo: "
        f"{migliore['soglia']}"
    )

    print(
        f"MAE minimo: "
        f"{migliore['mae']:.2f} USD"
    )

    print(
        f"Feature medie: "
        f"{migliore['feature_medie']:.2f}"
    )

    # La scelta definitiva considererà anche
    # dimensionalità, stabilità e tempi di calcolo.
    return migliore


# ---------------------------------------------------------
# 6. GRAFICO DELLE PRESTAZIONI PREDITTIVE
# ---------------------------------------------------------

def crea_grafico_errori(risultati, percorso):
    """Confronta MAE e RMSE per frequenza minima."""

    # Recupera le soglie e le metriche.
    soglie = [
        risultato["soglia"]
        for risultato in risultati
    ]

    mae = [
        risultato["mae"]
        for risultato in risultati
    ]

    rmse = [
        risultato["rmse"]
        for risultato in risultati
    ]

    # Definisce le posizioni delle barre.
    posizioni = np.arange(len(soglie))
    larghezza = 0.35

    # Crea la figura.
    fig, ax = plt.subplots(figsize=(13, 7))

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

    # Mostra i valori numerici sopra le barre.
    for barre in [barre_mae, barre_rmse]:

        ax.bar_label(
            barre,
            fmt="%.2f",
            padding=4,
            fontsize=10
        )

    # Inserisce le soglie sull'asse orizzontale.
    ax.set_xticks(
        posizioni,
        labels=[str(soglia) for soglia in soglie]
    )

    # Inserisce un titolo descrittivo.
    ax.set_title(
        "Prestazioni predittive in funzione "
        "della frequenza minima delle categorie",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_xlabel(
        "Frequenza minima delle categorie"
    )

    ax.set_ylabel(
        "Errore di previsione (USD)"
    )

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

    # Specifica la procedura di valutazione.
    fig.text(
        0.5,
        0.025,
        "Strategia V - GroupKFold a 5 fold. "
        "Metriche out-of-fold sul training set.",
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
# 7. GRAFICO DELLA VARIAZIONE DEL MAE
# ---------------------------------------------------------

def crea_grafico_variazioni(risultati, percorso):
    """Mostra le differenze rispetto alla soglia 20."""

    # Recupera il risultato di riferimento.
    riferimento = next(
        risultato
        for risultato in risultati
        if risultato["soglia"] == SOGLIA_RIFERIMENTO
    )

    # Calcola la riduzione del MAE.
    #
    # I valori positivi rappresentano miglioramenti,
    # mentre quelli negativi indicano peggioramenti.
    variazioni = [
        riferimento["mae"] - risultato["mae"]
        for risultato in risultati
    ]

    etichette = [
        str(risultato["soglia"])
        for risultato in risultati
    ]

    # Distingue miglioramenti, peggioramenti
    # e configurazione di riferimento.
    colori = [
        "#487EAF" if valore == 0
        else "#269B72" if valore > 0
        else "#C75B52"
        for valore in variazioni
    ]

    fig, ax = plt.subplots(figsize=(12, 7))

    # Rappresenta le variazioni mediante barre.
    barre = ax.barh(
        etichette,
        variazioni,
        color=colori
    )

    # Inserisce le variazioni numeriche.
    ax.bar_label(
        barre,
        fmt="%+.2f",
        padding=5,
        fontsize=10
    )

    # Evidenzia la linea del riferimento.
    ax.axvline(
        0,
        color="#555555",
        linewidth=1
    )

    ax.invert_yaxis()

    # Lascia spazio alle etichette numeriche.
    ax.margins(x=0.20)

    ax.set_title(
        "Effetto della frequenza minima "
        "sulla riduzione del MAE",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_ylabel(
        "Frequenza minima delle categorie"
    )

    ax.set_xlabel(
        "Riduzione del MAE rispetto alla soglia 20 (USD)"
    )

    ax.grid(axis="x", alpha=0.25)

    ax.set_axisbelow(True)

    # Spiega il significato delle variazioni.
    fig.text(
        0.5,
        0.045,
        f"MAE del riferimento: "
        f"{riferimento['mae']:.2f} USD.",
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
# 8. GRAFICO DEL COMPROMESSO ACCURATEZZA-COMPLESSITA'
# ---------------------------------------------------------

def crea_grafico_compromesso(risultati, percorso):
    """Confronta errore e dimensionalità delle soglie."""

    # Recupera il numero medio di feature
    # e il MAE complessivo di ciascuna configurazione.
    colonne = [
        risultato["feature_medie"]
        for risultato in risultati
    ]

    errori = [
        risultato["mae"]
        for risultato in risultati
    ]

    fig, ax = plt.subplots(figsize=(12, 7))

    # Rappresenta ciascuna soglia mediante un punto.
    #
    # Le configurazioni più interessanti tendono
    # a trovarsi nella zona inferiore sinistra:
    # errore contenuto e numero ridotto di feature.
    ax.scatter(
        colonne,
        errori,
        color="#174A7E",
        s=90,
        zorder=3
    )

    # Evidenzia la configurazione con soglia 20.
    riferimento = next(
        risultato
        for risultato in risultati
        if risultato["soglia"] == SOGLIA_RIFERIMENTO
    )

    ax.scatter(
        riferimento["feature_medie"],
        riferimento["mae"],
        color="#E0A052",
        s=120,
        label="Soglia di riferimento: 20",
        zorder=4
    )

    # Aggiunge la soglia accanto a ogni punto.
    for risultato in risultati:

        ax.annotate(
            f"Soglia {risultato['soglia']}",
            (
                risultato["feature_medie"],
                risultato["mae"]
            ),
            xytext=(7, 8),
            textcoords="offset points",
            fontsize=10
        )

    ax.set_title(
        "Compromesso tra accuratezza predittiva "
        "e dimensionalità della codifica",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_xlabel(
        "Numero medio di caratteristiche"
    )

    ax.set_ylabel(
        "MAE out-of-fold (USD)"
    )

    # Formatta gli assi numerici.
    ax.xaxis.set_major_formatter(
        FuncFormatter(formato_migliaia)
    )

    ax.yaxis.set_major_formatter(
        FuncFormatter(formato_migliaia)
    )

    # Lascia spazio alle annotazioni dei punti.
    ax.margins(x=0.15, y=0.20)

    ax.grid(alpha=0.25)

    ax.set_axisbelow(True)

    ax.legend()

    # Specifica che la scala verticale
    # viene adattata ai valori osservati.
    fig.text(
        0.5,
        0.045,
        "Strategia V - Metriche out-of-fold "
        "sul training set.",
        ha="center",
        fontsize=10
    )

    fig.text(
        0.5,
        0.02,
        "Scala verticale adattata per evidenziare "
        "le differenze tra le configurazioni.",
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
# 9. GRAFICO DEI TEMPI DI CALCOLO
# ---------------------------------------------------------

def crea_grafico_tempi(risultati, percorso):
    """Confronta i tempi di valutazione delle soglie."""

    # Recupera le soglie e i tempi complessivi.
    etichette = [
        str(risultato["soglia"])
        for risultato in risultati
    ]

    tempi = [
        risultato["tempo"]
        for risultato in risultati
    ]

    fig, ax = plt.subplots(figsize=(12, 7))

    # Rappresenta i tempi mediante barre verticali.
    barre = ax.bar(
        etichette,
        tempi,
        color="#487EAF"
    )

    # Inserisce i tempi osservati sopra le barre.
    ax.bar_label(
        barre,
        fmt="%.1f s",
        padding=4,
        fontsize=10
    )

    ax.set_title(
        "Costo computazionale della valutazione "
        "per frequenza minima delle categorie",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_xlabel(
        "Frequenza minima delle categorie"
    )

    ax.set_ylabel(
        "Tempo complessivo (secondi)"
    )

    ax.set_ylim(
        0,
        max(tempi) * 1.20
    )

    ax.grid(axis="y", alpha=0.25)

    ax.set_axisbelow(True)

    # Specifica che i tempi dipendono
    # dall'hardware e dalle condizioni di esecuzione.
    fig.text(
        0.5,
        0.045,
        "Tempi osservati durante una singola esecuzione "
        "dei cinque fold per ciascuna soglia.",
        ha="center",
        fontsize=10
    )

    fig.text(
        0.5,
        0.02,
        "I tempi dipendono dall'ambiente hardware "
        "e dalle condizioni di esecuzione.",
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
# 10. FUNZIONE PRINCIPALE
# ---------------------------------------------------------

def main():

    print("\nFEATURE ENGINEERING")

    print(
        "OTTIMIZZAZIONE DELLA FREQUENZA "
        "MINIMA DELLE CATEGORIE"
    )

    print("-" * 100)

    # Prepara il training set.
    X_train, y_train, vin_train = (
        prepara_training()
    )

    # Definisce e crea la cartella dei risultati.
    cartella_risultati = (
        CARTELLA_PROGETTO
        / "risultati"
    )

    cartella_risultati.mkdir(exist_ok=True)

    # Mostra i parametri dell'esperimento.
    print(f"\nVendite training: {len(X_train)}")

    print(f"Strategia: {STRATEGIA}")

    print(f"Soglie da confrontare: {SOGLIE}")

    # -----------------------------------------------------
    # 11. PREPARAZIONE DELLA CROSS-VALIDATION
    # -----------------------------------------------------

    # Costruisce la stessa validazione per gruppi
    # di VIN utilizzata negli esperimenti precedenti.
    validazione = GroupKFold(
        n_splits=NUMERO_FOLD
    )

    # Materializza le suddivisioni una sola volta.
    #
    # Tutte le soglie vengono valutate utilizzando
    # esattamente le stesse osservazioni.
    fold = list(
        validazione.split(
            X_train,
            y_train,
            groups=vin_train
        )
    )

    assert len(fold) == NUMERO_FOLD

    # -----------------------------------------------------
    # 12. VALUTAZIONE DEL RIFERIMENTO
    # -----------------------------------------------------

    # Valuta prima la soglia 20 per controllare
    # la riproducibilità del precedente esperimento.
    riferimento = valuta_soglia(
        X_train,
        y_train,
        vin_train,
        fold,
        SOGLIA_RIFERIMENTO
    )

    verifica_riferimento(riferimento)

    risultati = [riferimento]

    # -----------------------------------------------------
    # 13. VALUTAZIONE DELLE SOGLIE ALTERNATIVE
    # -----------------------------------------------------

    for soglia in SOGLIE:

        # Evita di valutare nuovamente
        # la configurazione di riferimento.
        if soglia == SOGLIA_RIFERIMENTO:
            continue

        # Valuta la nuova frequenza minima.
        risultato = valuta_soglia(
            X_train,
            y_train,
            vin_train,
            fold,
            soglia
        )

        risultati.append(risultato)

    # Ordina i risultati per frequenza minima,
    # indipendentemente dall'ordine di esecuzione.
    risultati.sort(
        key=lambda risultato: risultato["soglia"]
    )

    # Verifica che tutte le soglie
    # siano state valutate una sola volta.
    assert [
        risultato["soglia"]
        for risultato in risultati
    ] == SOGLIE

    # -----------------------------------------------------
    # 14. CONFRONTO FINALE
    # -----------------------------------------------------

    confronta_soglie(risultati)

    # -----------------------------------------------------
    # 15. CREAZIONE DEI GRAFICI
    # -----------------------------------------------------

    # Definisce i percorsi dei quattro grafici.
    file_errori = (
        cartella_risultati
        / "confronto_soglie_categoriche.png"
    )

    file_variazioni = (
        cartella_risultati
        / "miglioramento_soglie_categoriche.png"
    )

    file_compromesso = (
        cartella_risultati
        / "compromesso_soglie_categoriche.png"
    )

    file_tempi = (
        cartella_risultati
        / "tempi_soglie_categoriche.png"
    )

    # Genera i grafici delle prestazioni.
    crea_grafico_errori(
        risultati,
        file_errori
    )

    crea_grafico_variazioni(
        risultati,
        file_variazioni
    )

    # Genera il grafico del compromesso
    # tra accuratezza e complessità.
    crea_grafico_compromesso(
        risultati,
        file_compromesso
    )

    # Genera il confronto dei tempi di calcolo.
    crea_grafico_tempi(
        risultati,
        file_tempi
    )

    # -----------------------------------------------------
    # 16. CONFERMA DEL COMPLETAMENTO
    # -----------------------------------------------------

    print("\nGrafici salvati in:")

    print(file_errori)
    print(file_variazioni)
    print(file_compromesso)
    print(file_tempi)

    print(
        "\nModelli complessivamente addestrati:",
        len(SOGLIE) * NUMERO_FOLD
    )

    # Calcola il tempo totale delle valutazioni.
    tempo_totale = sum(
        risultato["tempo"]
        for risultato in risultati
    )

    print(
        f"Tempo totale delle valutazioni: "
        f"{tempo_totale:.2f} secondi"
    )

    print(
        "Il dataset filtrato non è stato modificato."
    )

    print(
        "Il test set non è stato utilizzato "
        "per selezionare la soglia."
    )


# Esegue la funzione principale soltanto quando
# lo script viene avviato direttamente.
if __name__ == "__main__":
    main()
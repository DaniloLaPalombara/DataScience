import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.cluster import KMeans
from sklearn.impute import SimpleImputer
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from regressione_lineare import numero_o_nan, punteggio_condition


def leggi_vendite(percorso_csv):
    """Legge le tre caratteristiche del clustering e conserva i prezzi a parte."""
    caratteristiche = []
    prezzi = []

    with percorso_csv.open(encoding="utf-8-sig", newline="") as file:
        for vendita in csv.DictReader(file):
            caratteristiche.append([
                numero_o_nan(vendita["year"]),
                numero_o_nan(vendita["odometer"]),
                punteggio_condition(vendita["condition"]),
            ])
            prezzi.append(float(vendita["sellingprice"]))

    return np.asarray(caratteristiche, dtype=float), np.asarray(prezzi, dtype=float)


def prepara_caratteristiche(X):
    """Sostituisce i valori mancanti e standardizza le tre colonne."""
    print("Vendite lette:", len(X))
    for indice, nome in enumerate(("year", "odometer", "condition_score")):
        mancanti = np.isnan(X[:, indice]).sum()
        print(f"Valori mancanti in {nome}: {mancanti}")

    # Ogni colonna usa la propria mediana. La matrice originale X rimane
    # disponibile per descrivere i gruppi nelle unità del dataset.
    X_completa = SimpleImputer(strategy="median").fit_transform(X)

    # La standardizzazione rende confrontabili anno, percorrenza e condizione.
    X_standardizzata = StandardScaler().fit_transform(X_completa)

    print("Vendite pronte per il clustering:", len(X_standardizzata))
    print("Caratteristiche per vendita:", X_standardizzata.shape[1])
    print("Valori mancanti dopo la preparazione:", np.isnan(X_standardizzata).sum())

    return X_standardizzata


def confronta_soluzioni(X_standardizzata):
    """Confronta da 2 a 5 cluster e restituisce i gruppi scelti per la tesina."""
    # Estraiamo il campione una sola volta: ogni silhouette viene calcolata
    # sulle stesse vendite, mentre K-means utilizza l'intero dataset.
    generatore = np.random.default_rng(42)
    indici_campione = generatore.choice(
        len(X_standardizzata), size=3000, replace=False
    )
    X_campione = X_standardizzata[indici_campione]

    for k in range(2, 6):
        modello = KMeans(n_clusters=k, n_init=10, random_state=42)
        gruppi = modello.fit_predict(X_standardizzata)

        punteggio = silhouette_score(X_campione, gruppi[indici_campione])
        dimensioni = np.bincount(gruppi, minlength=k)

        print(f"\nNumero di gruppi: {k}")
        print(f"Silhouette sul campione: {punteggio:.3f}")
        print("Vendite per gruppo:", dimensioni.tolist())

        # Conserviamo le assegnazioni della soluzione a due gruppi:
        # sono quelle usate per i profili e per la Figura 3.
        if k == 2:
            gruppi_scelti = gruppi

    return gruppi_scelti


def descrivi_gruppi(X, prezzi, gruppi):
    """Stampa i profili e restituisce i prezzi dal gruppo più datato al più recente."""
    # K-means assegna etichette numeriche arbitrarie. Per la presentazione
    # ordiniamo i due gruppi in base all'anno mediano del modello.
    anni_mediani = [
        np.nanmedian(X[gruppi == gruppo, 0])
        for gruppo in range(2)
    ]
    ordine_gruppi = np.argsort(anni_mediani)
    prezzi_ordinati = []

    for numero, gruppo in enumerate(ordine_gruppi, start=1):
        selezione = gruppi == gruppo
        prezzi_gruppo = prezzi[selezione]
        prezzi_ordinati.append(prezzi_gruppo)

        # Le mediane descrittive usano i valori originali osservati.
        # nanmedian ignora le celle mancanti della singola caratteristica.
        anno, percorrenza, condizione = np.nanmedian(X[selezione], axis=0)
        numero_vendite = len(prezzi_gruppo)

        print(f"\nProfilo del gruppo {numero}")
        print(f"Vendite: {numero_vendite} ({numero_vendite / len(X):.1%})")
        print(f"Anno mediano del modello: {anno:g}")
        print(f"Lettura mediana del contachilometri: {percorrenza:g}")
        print(f"Condizione mediana (scala 1–5): {condizione:.1f}")
        print(f"Prezzo mediano di vendita: {np.median(prezzi_gruppo):.2f} USD")

    return prezzi_ordinati


def salva_grafico(prezzi_ordinati, percorso_grafico):
    """Salva la Figura 3 con le percentuali di vendita per fascia di prezzo."""
    limiti = [0, 5000, 10000, 15000, 20000, np.inf]
    fasce = [
        "Meno di\n5.000",
        "Da 5.000\na <10.000",
        "Da 10.000\na <15.000",
        "Da 15.000\na <20.000",
        "Da 20.000\nin su",
    ]
    nomi_gruppi = ["Auto più datate", "Auto più recenti"]
    colori = ["#35748c", "#ca773c"]

    figura, asse = plt.subplots(figsize=(10, 5.2))
    posizioni = np.arange(len(fasce))
    larghezza = 0.36

    for indice, prezzi_gruppo in enumerate(prezzi_ordinati):
        conteggi, _ = np.histogram(prezzi_gruppo, bins=limiti)

        # Il denominatore è il totale delle vendite di questo gruppo.
        percentuali = 100 * conteggi / len(prezzi_gruppo)
        spostamento = (indice - 0.5) * larghezza
        mediana = f"{np.median(prezzi_gruppo):,.0f}".replace(",", ".")

        barre = asse.bar(
            posizioni + spostamento,
            percentuali,
            width=larghezza,
            color=colori[indice],
            label=f"{nomi_gruppi[indice]} · mediana {mediana} USD",
        )
        asse.bar_label(
            barre,
            labels=[f"{p:.1f}%".replace(".", ",") for p in percentuali],
            padding=3,
            fontsize=9,
        )

    asse.set_title(
        "In quali fasce di prezzo vengono vendute le auto dei due gruppi?",
        loc="left",
        fontweight="bold",
        pad=42,
    )
    asse.legend(
        loc="lower left",
        bbox_to_anchor=(0, 1.01),
        ncol=2,
        frameon=False,
        borderaxespad=0,
    )
    asse.set_xticks(posizioni, labels=fasce)
    asse.set_xlabel("Prezzo di vendita (USD)")
    asse.set_ylabel("Percentuale delle vendite del gruppo")
    asse.yaxis.set_major_formatter(lambda valore, _: f"{valore:.0f}%")
    asse.margins(y=0.15)
    asse.set_axisbelow(True)
    asse.grid(axis="y", alpha=0.2)
    asse.spines[["top", "right"]].set_visible(False)
    figura.tight_layout()

    percorso_grafico.parent.mkdir(exist_ok=True)
    figura.savefig(percorso_grafico, dpi=180)
    plt.close(figura)
    print("Grafico salvato in:", percorso_grafico)


def main():
    cartella_progetto = Path(__file__).resolve().parents[1]
    percorso_csv = cartella_progetto / "dati" / "vendite_filtrate.csv"
    percorso_grafico = cartella_progetto / "risultati" / "prezzi_cluster.png"

    X, prezzi = leggi_vendite(percorso_csv)
    X_standardizzata = prepara_caratteristiche(X)
    gruppi = confronta_soluzioni(X_standardizzata)
    prezzi_ordinati = descrivi_gruppi(X, prezzi, gruppi)
    salva_grafico(prezzi_ordinati, percorso_grafico)


if __name__ == "__main__":
    main()
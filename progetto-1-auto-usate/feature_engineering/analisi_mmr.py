
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import spearmanr
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)
from sklearn.model_selection import train_test_split


# ============================================================
# 1. CONFIGURAZIONE DELL'ANALISI
# ============================================================

# Individua la cartella principale del progetto.
CARTELLA_PROGETTO = Path(__file__).resolve().parents[1]

# Definisce il percorso del dataset filtrato.
PERCORSO_DATI = CARTELLA_PROGETTO / "dati" / "vendite_filtrate.csv"

# Definisce la cartella destinata ai grafici.
CARTELLA_RISULTATI = CARTELLA_PROGETTO / "risultati"

# Mantiene i parametri della suddivisione per VIN.
RANDOM_STATE = 42
TEST_SIZE = 0.20

# Imposta la dimensione massima del campione grafico.
DIMENSIONE_CAMPIONE = 20000


# ============================================================
# 2. LETTURA DEL DATASET
# ============================================================

def leggi_dataset():
    """Legge VIN, prezzo di vendita e valutazione MMR."""

    vin = []
    prezzi = []
    mmr = []

    with PERCORSO_DATI.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        lettore = csv.DictReader(file)

        for riga in lettore:

            # Conserva il VIN per la suddivisione dei veicoli.
            vin.append(riga["vin"].strip())

            # Converte il prezzo effettivo in formato numerico.
            prezzi.append(float(riga["sellingprice"]))

            # Conserva i valori MMR mancanti come NaN.
            valore = riga["mmr"].strip()

            mmr.append(
                float(valore) if valore else np.nan
            )

    # Converte le liste in array NumPy.
    return (
        np.array(vin),
        np.array(prezzi, dtype=float),
        np.array(mmr, dtype=float),
    )


# ============================================================
# 3. SUDDIVISIONE PER VIN
# ============================================================

def seleziona_training(vin, prezzi, mmr):
    """Riproduce la suddivisione utilizzata nel progetto."""

    # Ordina i VIN distinti per garantire la riproducibilità.
    vin_unici = np.unique(vin)

    # Suddivide i veicoli, evitando che lo stesso VIN
    # sia presente contemporaneamente nel training e nel test.
    vin_training, vin_test = train_test_split(
        vin_unici,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
    )

    # Verifica l'assenza di VIN condivisi.
    assert len(
        np.intersect1d(vin_training, vin_test)
    ) == 0

    # Individua le vendite appartenenti al training set.
    maschera_training = np.isin(vin, vin_training)

    # Controlla la riproduzione della suddivisione precedente.
    assert len(vin_training) == 440227
    assert len(vin_test) == 110057
    assert maschera_training.sum() == 447030

    print("\nSUDDIVISIONE PER VIN")
    print("-" * 75)

    print(f"VIN complessivi: {len(vin_unici)}")
    print(f"VIN training: {len(vin_training)}")
    print(f"VIN test: {len(vin_test)}")
    print(f"Vendite training: {maschera_training.sum()}")
    print(f"Vendite test: {(~maschera_training).sum()}")
    print("VIN condivisi: 0")

    # Restituisce esclusivamente le osservazioni del training.
    return (
        prezzi[maschera_training],
        mmr[maschera_training],
    )


# ============================================================
# 4. STATISTICHE DESCRITTIVE
# ============================================================

def stampa_statistiche(nome, valori):
    """Stampa le principali statistiche di una variabile."""

    percentili = np.percentile(
        valori,
        [25, 50, 75, 95, 99]
    )

    print(f"\n{nome}")
    print("-" * 75)

    print(f"Osservazioni: {len(valori)}")
    print(f"Minimo: {np.min(valori):.2f}")
    print(f"Massimo: {np.max(valori):.2f}")
    print(f"Media: {np.mean(valori):.2f}")
    print(f"Deviazione standard: {np.std(valori):.2f}")
    print(f"Primo quartile: {percentili[0]:.2f}")
    print(f"Mediana: {percentili[1]:.2f}")
    print(f"Terzo quartile: {percentili[2]:.2f}")
    print(f"Percentile 95: {percentili[3]:.2f}")
    print(f"Percentile 99: {percentili[4]:.2f}")


# ============================================================
# 5. ANALISI DELLA QUALITA' DEL MMR
# ============================================================

def analizza_qualita(prezzi, mmr):
    """Individua valori mancanti e valutazioni sospette."""

    # Distingue i valori mancanti da quelli numericamente validi.
    mancanti = np.isnan(mmr)
    non_finiti = ~np.isfinite(mmr) & ~mancanti

    # Individua eventuali valutazioni nulle o negative.
    nulli = np.isfinite(mmr) & (mmr == 0)
    negativi = np.isfinite(mmr) & (mmr < 0)

    # Una valutazione positiva e finita viene considerata
    # utilizzabile per il confronto diretto con il prezzo.
    validi = np.isfinite(mmr) & (mmr > 0)

    print("\nQUALITA' DELLA VARIABILE MMR")
    print("-" * 75)

    print(f"Vendite complessive: {len(mmr)}")
    print(f"MMR mancanti: {mancanti.sum()}")
    print(f"MMR non finiti: {non_finiti.sum()}")
    print(f"MMR pari a zero: {nulli.sum()}")
    print(f"MMR negativi: {negativi.sum()}")
    print(f"MMR positivi e finiti: {validi.sum()}")

    print(
        f"Percentuale MMR utilizzabili: "
        f"{validi.mean() * 100:.4f}%"
    )

    # Confronta il prezzo mediano in base alla disponibilità
    # della valutazione MMR.
    print(
        f"Prezzo mediano con MMR valido: "
        f"{np.median(prezzi[validi]):.2f} USD"
    )

    if (~validi).any():
        print(
            f"Prezzo mediano senza MMR valido: "
            f"{np.median(prezzi[~validi]):.2f} USD"
        )

    # Verifica la completezza dei conteggi.
    assert (
        mancanti.sum()
        + non_finiti.sum()
        + nulli.sum()
        + negativi.sum()
        + validi.sum()
        == len(mmr)
    )

    return validi


# ============================================================
# 6. CORRELAZIONE TRA MMR E PREZZO
# ============================================================

def analizza_correlazioni(prezzi, mmr):
    """Calcola le correlazioni di Pearson e Spearman."""

    # Pearson misura l'associazione lineare.
    pearson = np.corrcoef(mmr, prezzi)[0, 1]

    # Spearman misura l'associazione monotona mediante i ranghi.
    spearman = spearmanr(mmr, prezzi).statistic

    print("\nCORRELAZIONI CON IL PREZZO")
    print("-" * 75)

    print(f"Correlazione Pearson: {pearson:.6f}")
    print(f"Correlazione Spearman: {spearman:.6f}")


# ============================================================
# 7. VALUTAZIONE DEL MMR COME PREVISIONE DIRETTA
# ============================================================

def analizza_errori(prezzi, mmr):
    """Utilizza la valutazione MMR come previsione del prezzo."""

    # Un residuo positivo indica una sottostima del prezzo
    # effettivo da parte della valutazione MMR.
    residui = prezzi - mmr

    # Calcola le metriche utilizzate negli esperimenti precedenti.
    mae = mean_absolute_error(prezzi, mmr)
    rmse = np.sqrt(mean_squared_error(prezzi, mmr))
    r2 = r2_score(prezzi, mmr)

    # Individua le valutazioni inferiori, uguali o superiori
    # al prezzo effettivamente osservato.
    sottostime = residui > 0
    sovrastime = residui < 0
    coincidenze = residui == 0

    print("\nMMR COME PREVISIONE DIRETTA")
    print("-" * 75)

    print(f"MAE: {mae:.2f} USD")
    print(f"RMSE: {rmse:.2f} USD")
    print(f"R2: {r2:.6f}")

    print(f"\nErrore medio con segno: {residui.mean():.2f} USD")
    print(f"Errore mediano con segno: {np.median(residui):.2f} USD")

    print(f"\nSottostime: {sottostime.sum()}")
    print(f"Sovrastime: {sovrastime.sum()}")
    print(f"Prezzi coincidenti: {coincidenze.sum()}")

    print(f"Sottostime (%): {sottostime.mean() * 100:.4f}")
    print(f"Sovrastime (%): {sovrastime.mean() * 100:.4f}")
    print(f"Coincidenze (%): {coincidenze.mean() * 100:.4f}")

    # Misura la quota delle valutazioni comprese
    # entro differenti soglie di errore assoluto.
    errori_assoluti = np.abs(residui)

    print("\nDISTRIBUZIONE DEGLI ERRORI ASSOLUTI")
    print("-" * 75)

    for soglia in [500, 1000, 2000, 5000]:

        quota = np.mean(errori_assoluti <= soglia) * 100

        print(
            f"Errore non superiore a {soglia} USD: "
            f"{quota:.2f}%"
        )

    # Restituisce i residui per le analisi successive.
    return residui


# ============================================================
# 8. ANALISI DEGLI ERRORI PER FASCIA DI PREZZO
# ============================================================

def analizza_fasce(prezzi, mmr):
    """Valuta l'accuratezza del MMR per fascia di prezzo."""

    # Utilizza fasce definite sul prezzo effettivo.
    # Sono gruppi diagnostici, non caratteristiche predittive.
    fasce = [
        (0, 5000, "Meno di 5.000"),
        (5000, 10000, "5.000 - 9.999"),
        (10000, 20000, "10.000 - 19.999"),
        (20000, 30000, "20.000 - 29.999"),
        (30000, 50000, "30.000 - 49.999"),
        (50000, np.inf, "50.000 e oltre"),
    ]

    risultati = []

    print("\nERRORI PER FASCIA DI PREZZO EFFETTIVO")
    print("-" * 90)

    print(
        f"{'Fascia':<23}"
        f"{'Vendite':>12}"
        f"{'MAE':>14}"
        f"{'RMSE':>14}"
        f"{'MAE relativo':>17}"
    )

    for minimo, massimo, nome in fasce:

        # Seleziona le osservazioni appartenenti alla fascia.
        maschera = (
            (prezzi >= minimo)
            & (prezzi < massimo)
        )

        if not maschera.any():
            continue

        prezzi_gruppo = prezzi[maschera]
        mmr_gruppo = mmr[maschera]

        # Calcola le metriche del sottogruppo.
        mae = mean_absolute_error(
            prezzi_gruppo,
            mmr_gruppo
        )

        rmse = np.sqrt(
            mean_squared_error(
                prezzi_gruppo,
                mmr_gruppo
            )
        )

        # Normalizza il MAE rispetto al prezzo medio del gruppo.
        # Questa metrica non coincide con il MAPE.
        mae_relativo = (
            mae / prezzi_gruppo.mean() * 100
        )

        risultati.append(
            (nome, maschera.sum(), mae, rmse, mae_relativo)
        )

        print(
            f"{nome:<23}"
            f"{maschera.sum():>12}"
            f"{mae:>14.2f}"
            f"{rmse:>14.2f}"
            f"{mae_relativo:>16.2f}%"
        )

    # Verifica che tutte le osservazioni siano state raggruppate.
    assert sum(r[1] for r in risultati) == len(prezzi)

    return risultati


# ============================================================
# 9. GRAFICO MMR E PREZZO EFFETTIVO
# ============================================================

def crea_scatter(prezzi, mmr):
    """Rappresenta la relazione tra MMR e prezzo osservato."""

    # Seleziona un campione riproducibile esclusivamente
    # per migliorare la leggibilità del diagramma.
    generatore = np.random.default_rng(RANDOM_STATE)

    indici = generatore.choice(
        len(prezzi),
        size=min(DIMENSIONE_CAMPIONE, len(prezzi)),
        replace=False,
    )

    x = mmr[indici]
    y = prezzi[indici]

    # Definisce un limite esclusivamente grafico.
    limite = 60000

    fuori_limite = (
        (x > limite) | (y > limite)
    ).sum()

    fig, ax = plt.subplots(figsize=(11, 9))

    ax.scatter(
        x,
        y,
        s=8,
        alpha=0.15,
        color="#1F4E79",
        label="Vendite del campione",
    )

    # La diagonale rappresenta la previsione perfetta.
    ax.plot(
        [0, limite],
        [0, limite],
        color="#C45850",
        linestyle="--",
        linewidth=2,
        label="MMR uguale al prezzo effettivo",
    )

    ax.set_xlim(0, limite)
    ax.set_ylim(0, limite)

    ax.set_aspect("equal", adjustable="box")

    ax.set_title(
        "Relazione tra valutazione MMR e prezzo effettivo",
        fontweight="bold",
        fontsize=15,
    )

    ax.set_xlabel("Valutazione MMR (USD)")
    ax.set_ylabel("Prezzo effettivo di vendita (USD)")

    ax.grid(alpha=0.2)
    ax.legend()

    fig.text(
        0.5,
        0.02,
        f"Campione di {len(indici):,} vendite del training set. "
        f"Punti fuori dai limiti grafici: {fuori_limite}.",
        ha="center",
        fontsize=9,
    )

    fig.tight_layout(rect=[0, 0.05, 1, 1])

    fig.savefig(
        CARTELLA_RISULTATI / "scatter_mmr_prezzo.png",
        dpi=200,
        bbox_inches="tight",
    )

    plt.close(fig)


# ============================================================
# 10. DISTRIBUZIONE DEGLI ERRORI DEL MMR
# ============================================================

def crea_istogramma_errori(residui):
    """Rappresenta la distribuzione degli errori con segno."""

    # Limita esclusivamente la rappresentazione grafica,
    # mantenendo tutti i residui nelle statistiche.
    limite = 10000

    visibili = residui[
        (residui >= -limite)
        & (residui <= limite)
    ]

    esclusi_grafico = len(residui) - len(visibili)

    fig, ax = plt.subplots(figsize=(12, 7))

    ax.hist(
        visibili,
        bins=80,
        range=(-limite, limite),
        color="#477CA5",
        edgecolor="white",
        linewidth=0.4,
    )

    # Evidenzia l'assenza di errore.
    ax.axvline(
        0,
        color="#C45850",
        linestyle="--",
        linewidth=2,
        label="Errore nullo",
    )

    ax.set_title(
        "Distribuzione degli scostamenti tra prezzo e MMR",
        fontsize=15,
        fontweight="bold",
    )

    ax.set_xlabel("Prezzo effettivo - MMR (USD)")
    ax.set_ylabel("Numero di vendite")

    ax.grid(axis="y", alpha=0.2)
    ax.legend()

    fig.text(
        0.5,
        0.02,
        "Valori positivi: sottostima del MMR. "
        "Valori negativi: sovrastima.\n"
        f"Osservazioni fuori dai limiti grafici: "
        f"{esclusi_grafico:,}.",
        ha="center",
        fontsize=9,
    )

    fig.tight_layout(rect=[0, 0.07, 1, 1])

    fig.savefig(
        CARTELLA_RISULTATI / "distribuzione_errori_mmr.png",
        dpi=200,
        bbox_inches="tight",
    )

    plt.close(fig)


# ============================================================
# 11. GRAFICO DEGLI ERRORI PER FASCIA DI PREZZO
# ============================================================

def crea_grafico_fasce(risultati):
    """Confronta MAE e RMSE nelle differenti fasce."""

    nomi = [r[0] for r in risultati]
    mae = [r[2] for r in risultati]
    rmse = [r[3] for r in risultati]

    posizioni = np.arange(len(nomi))
    larghezza = 0.35

    fig, ax = plt.subplots(figsize=(14, 7))

    # Rappresenta le due metriche mediante barre affiancate.
    barre_mae = ax.bar(
        posizioni - larghezza / 2,
        mae,
        larghezza,
        label="MAE",
        color="#1F4E79",
    )

    barre_rmse = ax.bar(
        posizioni + larghezza / 2,
        rmse,
        larghezza,
        label="RMSE",
        color="#82B5D6",
    )

    ax.bar_label(
        barre_mae,
        fmt="%.0f",
        padding=4,
    )

    ax.bar_label(
        barre_rmse,
        fmt="%.0f",
        padding=4,
    )

    ax.set_xticks(posizioni)
    ax.set_xticklabels(nomi)

    ax.set_title(
        "Accuratezza della valutazione MMR per fascia di prezzo",
        fontsize=15,
        fontweight="bold",
    )

    ax.set_xlabel("Fascia del prezzo effettivo (USD)")
    ax.set_ylabel("Errore di previsione (USD)")

    ax.set_ylim(0, max(rmse) * 1.15)
    ax.grid(axis="y", alpha=0.2)
    ax.legend()

    fig.text(
        0.5,
        0.02,
        "Statistiche calcolate sul training set "
        "per le vendite con MMR positivo e finito.",
        ha="center",
        fontsize=9,
    )

    fig.tight_layout(rect=[0, 0.05, 1, 1])

    fig.savefig(
        CARTELLA_RISULTATI / "errore_mmr_per_fascia.png",
        dpi=200,
        bbox_inches="tight",
    )

    plt.close(fig)


# ============================================================
# 12. ESECUZIONE PRINCIPALE
# ============================================================

def main():

    print("\nFEATURE ENGINEERING")
    print("ANALISI PRELIMINARE DELLA VARIABILE MMR")
    print("=" * 75)

    # Crea la cartella dei risultati, se non esiste.
    CARTELLA_RISULTATI.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Legge il dataset filtrato.
    vin, prezzi, mmr = leggi_dataset()

    # Verifica la completezza delle informazioni.
    assert len(vin) == len(prezzi) == len(mmr)
    assert len(vin) == 558799
    assert np.isfinite(prezzi).all()
    assert (prezzi > 0).all()
    assert (vin != "").all()

    print(f"Vendite complessive: {len(vin)}")

    # Recupera esclusivamente le vendite del training set.
    prezzi, mmr = seleziona_training(
        vin,
        prezzi,
        mmr,
    )

    # Controlla la qualità delle valutazioni MMR.
    validi = analizza_qualita(prezzi, mmr)

    # Seleziona le stesse osservazioni per tutti i confronti.
    prezzi_validi = prezzi[validi]
    mmr_validi = mmr[validi]

    # Calcola le statistiche descrittive sulle coppie valide.
    stampa_statistiche(
        "STATISTICHE DEL MMR",
        mmr_validi,
    )

    stampa_statistiche(
        "STATISTICHE DEL PREZZO EFFETTIVO",
        prezzi_validi,
    )

    # Analizza la relazione tra MMR e prezzo.
    analizza_correlazioni(
        prezzi_validi,
        mmr_validi,
    )

    # Valuta il MMR come previsione diretta.
    residui = analizza_errori(
        prezzi_validi,
        mmr_validi,
    )

    # Approfondisce la distribuzione degli scostamenti.
    stampa_statistiche(
        "STATISTICHE DEGLI SCOSTAMENTI",
        residui,
    )

    # Analizza gli errori nelle diverse fasce di prezzo.
    risultati = analizza_fasce(
        prezzi_validi,
        mmr_validi,
    )

    # Genera e salva i grafici.
    crea_scatter(prezzi_validi, mmr_validi)
    crea_istogramma_errori(residui)
    crea_grafico_fasce(risultati)

    print("\nGRAFICI SALVATI")
    print("-" * 75)

    for nome in [
        "scatter_mmr_prezzo.png",
        "distribuzione_errori_mmr.png",
        "errore_mmr_per_fascia.png",
    ]:
        print(CARTELLA_RISULTATI / nome)

    print("\nAnalisi preliminare completata.")
    print("Nessun modello addestrato.")
    print("Nessuna imputazione effettuata.")
    print("Test set escluso dalle statistiche.")
    print("Dataset filtrato non modificato.")


# Avvia l'analisi soltanto quando lo script
# viene eseguito direttamente.
if __name__ == "__main__":
    main()

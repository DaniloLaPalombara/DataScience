import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import make_pipeline

from divisione_vin import dividi_vin


def numero_o_nan(valore):
    """Converte un campo numerico del CSV; una cella vuota diventa NaN."""
    valore = valore.strip()
    return float(valore) if valore else np.nan


def punteggio_condition(codice):
    """Applica la scala di condition verificata nell'analisi esplorativa."""
    codice = codice.strip()

    if codice == "":
        return np.nan

    if codice in ("1", "2", "3", "4", "5"):
        return float(codice)

    if len(codice) == 2 and codice[0] in "1234" and codice[1] in "123456789":
        return int(codice) / 10

    raise ValueError(f"Codice condition inatteso: {codice!r}")


def prepara_dati(percorso_csv):
    """Prepara caratteristiche e prezzi usando la suddivisione per VIN."""
    # Prima lettura: ogni VIN distinto partecipa al sorteggio una sola volta.
    with percorso_csv.open(encoding="utf-8", newline="") as file:
        vin_distinti = {
            vendita["vin"].strip().upper()
            for vendita in csv.DictReader(file)
        }

    vin_train, vin_test = dividi_vin(vin_distinti)

    X_train, y_train = [], []
    X_test, y_test = [], []

    # Seconda lettura: ogni vendita segue il gruppo assegnato al suo VIN.
    with percorso_csv.open(encoding="utf-8", newline="") as file:
        for vendita in csv.DictReader(file):
            vin = vendita["vin"].strip().upper()

            # L'ordine serve anche per confrontare i modelli:
            # le prime due colonne sono anno e percorrenza, la terza è la condizione.
            caratteristiche = [
                numero_o_nan(vendita["year"]),
                numero_o_nan(vendita["odometer"]),
                punteggio_condition(vendita["condition"]),
            ]
            prezzo = float(vendita["sellingprice"])

            if vin in vin_train:
                X_train.append(caratteristiche)
                y_train.append(prezzo)
            elif vin in vin_test:
                X_test.append(caratteristiche)
                y_test.append(prezzo)
            else:
                raise ValueError(f"VIN senza gruppo assegnato: {vin!r}")

    return (
        np.asarray(X_train, dtype=float),
        np.asarray(y_train, dtype=float),
        np.asarray(X_test, dtype=float),
        np.asarray(y_test, dtype=float),
    )


def dollari(valore):
    """Formatta gli importi della figura, arrotondati al dollaro."""
    return f"{valore:,.0f}".replace(",", ".") + " USD"


def salva_grafico(risultati, numero_vendite_test, percorso_grafico):
    """Salva la Figura 2 usando gli stessi MAE stampati nel terminale."""
    etichette = list(risultati.keys())
    errori = list(risultati.values())

    figura, asse = plt.subplots(figsize=(10, 4.6))
    barre = asse.barh(
        etichette,
        errori,
        color=["#aeb8bf", "#7dabbc", "#176080"],
        height=0.52,
    )
    asse.invert_yaxis()

    # Gli importi sono scritti accanto alle barre per facilitare il confronto.
    asse.bar_label(
        barre,
        labels=[dollari(errore) for errore in errori],
        padding=7,
        fontsize=11,
        fontweight="bold",
    )
    asse.set_xlim(0, max(errori) * 1.24)
    asse.set_title(
        "Di quanti dollari sbagliamo il prezzo di un’auto?",
        loc="left",
        fontweight="bold",
        pad=16,
    )
    asse.set_xlabel("Errore assoluto medio per vendita (USD)")
    asse.set_axisbelow(True)
    asse.grid(axis="x", alpha=0.18)
    asse.tick_params(axis="y", length=0)
    asse.spines[["top", "right", "left"]].set_visible(False)

    # La prima barra è la baseline, l'ultima è il modello con tre caratteristiche.
    riduzione_mae = errori[0] - errori[-1]
    numero_test = f"{numero_vendite_test:,}".replace(",", ".")
    figura.text(
        0.02, 0.035,
        f"Con tutte e tre le caratteristiche, l’errore scende di "
        f"{dollari(riduzione_mae)} per vendita.\n"
        f"Il confronto usa le stesse {numero_test} vendite di test.",
        fontsize=10,
        color="#234958",
    )
    figura.tight_layout(rect=(0, 0.14, 1, 1))

    percorso_grafico.parent.mkdir(exist_ok=True)
    figura.savefig(percorso_grafico, dpi=180)
    plt.close(figura)
    print("Grafico salvato in:", percorso_grafico)


def main():
    cartella_progetto = Path(__file__).resolve().parents[1]
    percorso_csv = cartella_progetto / "dati" / "vendite_filtrate.csv"
    percorso_grafico = cartella_progetto / "risultati" / "errore_modelli.png"

    X_train, y_train, X_test, y_test = prepara_dati(percorso_csv)

    print("Vendite in addestramento:", len(y_train))
    print("Vendite in test:", len(y_test))

    # Baseline: la previsione per ogni vendita è la mediana dei prezzi di train.
    prezzo_mediano = np.median(y_train)
    previsioni_baseline = np.full(len(y_test), prezzo_mediano)
    mae_baseline = mean_absolute_error(y_test, previsioni_baseline)

    print(f"Prezzo mediano di addestramento: {prezzo_mediano:.2f} USD")
    print(f"MAE baseline: {mae_baseline:.2f} USD")

    risultati = {"Stesso prezzo per tutte le auto": mae_baseline}

    # Per ogni regressione indichiamo il nome e quante colonne di X utilizzare.
    configurazioni = [
        ("anno e percorrenza", 2),
        ("anno, percorrenza e condizione", 3),
    ]

    for nome, numero_colonne in configurazioni:
        modello = make_pipeline(
            SimpleImputer(strategy="median"),
            LinearRegression(),
        )

        # fit calcola le mediane per i valori mancanti e i coefficienti
        # della regressione usando esclusivamente le vendite di addestramento.
        modello.fit(X_train[:, :numero_colonne], y_train)

        previsioni = modello.predict(X_test[:, :numero_colonne])
        mae = mean_absolute_error(y_test, previsioni)

        print(f"MAE regressione con {nome}: {mae:.2f} USD")
        print(f"Riduzione rispetto alla baseline: {mae_baseline - mae:.2f} USD")

        risultati[f"Stima con {nome}"] = mae

    salva_grafico(risultati, len(y_test), percorso_grafico)


if __name__ == "__main__":
    main()
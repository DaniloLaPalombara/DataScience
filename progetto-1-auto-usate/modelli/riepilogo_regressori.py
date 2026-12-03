"""Confronto iniziale dei regressori: legge i CSV, senza addestrare modelli."""

import csv
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# 1. Percorsi e impostazioni comuni.
CARTELLA = Path(__file__).resolve().parents[1] / "risultati"
MODELLI = {
    "Linear Regression": "regressione_riferimento",
    "Ridge Regression": "regressione_ridge",
    "Decision Tree": "regressione_albero",
    "Random Forest": "regressione_random_forest",
    "Gradient Boosting": "regressione_gradient_boosting",
}
ETICHETTE = ["Lineare", "Ridge", "Albero", "Foresta", "Boosting"]
CONFIG = ("AY", "BO")
COLORI = {"AY": "#174A7E", "BO": "#269B72"}
N = 447030
DIMENSIONI = {"AY": [3543, 3543, 3542, 3546, 3542],
              "BO": [3544, 3544, 3543, 3547, 3543]}


# 2. Lettura dei risultati originali a precisione completa.
def leggi(nome):
    with (CARTELLA / nome).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def salva_csv(nome, righe):
    with (CARTELLA / nome).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(righe[0]))
        w.writeheader()
        w.writerows(righe)


def vicino(a, b):
    # Tolleranza per i piccoli arrotondamenti numerici.
    assert np.isclose(a, b, atol=1e-7, rtol=1e-9), (a, b)


def carica():
    aggregati, fold = {}, {}
    for modello, suffisso in MODELLI.items():
        righe = leggi(f"risultati_{suffisso}.csv")
        dettagli = leggi(f"fold_{suffisso}.csv")
        assert len(righe) == 2 and len(dettagli) == 10
        assert {r["configurazione"] for r in righe} == set(CONFIG)
        assert all(r["modello"] == modello for r in righe + dettagli)
        for c in CONFIG:
            # Converte soltanto i campi numerici.
            a = next(r for r in righe if r["configurazione"] == c)
            a = {k: float(v) for k, v in a.items()
                 if k not in ("modello", "configurazione")}
            fs = sorted(
                [{k: float(v) for k, v in r.items()
                  if k not in ("modello", "configurazione")}
                 for r in dettagli if r["configurazione"] == c],
                key=lambda r: r["fold"],
            )
            # Controlla copertura, dimensioni e metriche ricostruibili.
            assert [r["fold"] for r in fs] == [1, 2, 3, 4, 5]
            assert [r["numero_feature"] for r in fs] == DIMENSIONI[c]
            assert all(r["numero_training"] == 357624 and
                       r["numero_validazione"] == 89406 for r in fs)
            assert sum(r["numero_validazione"] for r in fs) == N
            assert np.isfinite(list(a.values())).all()
            assert all(np.isfinite(list(r.values())).all() for r in fs)
            for k in ("mae", "errore_medio", "entro_500", "entro_1000",
                      "entro_2000", "entro_5000"):
                vicino(a[k], np.mean([r[k] for r in fs]))
            vicino(a["rmse"], np.sqrt(np.mean([r["rmse"]**2 for r in fs])))
            vicino(a["deviazione_mae"], np.std([r["mae"] for r in fs]))
            vicino(a["feature_medie"], np.mean(DIMENSIONI[c]))
            for k in ("negative", "tempo_preprocessing", "tempo_addestramento",
                      "tempo_previsione", "tempo_totale"):
                vicino(a[k], sum(r[k] for r in fs))
            aggregati[modello, c] = a
            fold[modello, c] = fs

    # BL e' un riferimento esterno, non un sesto regressore.
    bl = next(r for r in leggi("risultati_confronto_mmr.csv")
              if r["strategia"] == "BL")
    mmr = {k: float(bl[k]) for k in ("mae", "rmse", "r2", "negative",
                                    "entro_500", "entro_1000",
                                    "entro_2000", "entro_5000")}
    return aggregati, fold, mmr


# 3. Tabelle consolidate e confronti appaiati per fold.
def esporta(a, f, mmr):
    righe, dettagli, appaiati = [], [], []
    for c in CONFIG:
        ordine = sorted(MODELLI, key=lambda m: a[m, c]["mae"])
        for posizione, m in enumerate(ordine, 1):
            r = a[m, c]
            base = a["Linear Regression", c]
            righe.append({
                "modello": m, "configurazione": c, "posizione_mae": posizione,
                **r,
                "riduzione_mae_lineare_percentuale":
                    100 * (base["mae"] - r["mae"]) / base["mae"],
                "riduzione_mae_mmr_percentuale":
                    100 * (mmr["mae"] - r["mae"]) / mmr["mae"] if c == "BO" else "",
            })
            for x, riferimento in zip(f[m, c], f["Linear Regression", c]):
                dettagli.append({"modello": m, "configurazione": c, **x})
                appaiati.append({
                    "modello": m, "configurazione": c, "fold": int(x["fold"]),
                    "delta_mae_lineare": x["mae"] - riferimento["mae"],
                })
    salva_csv("risultati_confronto_regressori.csv", righe)
    salva_csv("fold_confronto_regressori.csv", dettagli)
    salva_csv("delta_fold_confronto_regressori.csv", appaiati)


# 4. Stile grafico condiviso e salvataggio.
def salva(fig, nome, nota):
    fig.text(0.5, 0.02, nota, ha="center", fontsize=9)
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    fig.savefig(CARTELLA / nome, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("Salvato:", nome)


def imposta(ax, c, ylabel):
    ax.set_title(f"{c} – {'Senza MMR' if c == 'AY' else 'Con MMR'}")
    ax.set_ylabel(ylabel)
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)


# 5. Confronti delle metriche aggregate.
def grafico_barre(a, mmr, metrica, titolo, ylabel, formato, nome):
    fig, assi = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle(titolo, fontsize=15, fontweight="bold")
    for ax, c in zip(assi, CONFIG):
        valori = [a[m, c][metrica] for m in MODELLI]
        barre = ax.bar(ETICHETTE, valori, color=COLORI[c])
        ax.bar_label(barre, fmt=formato, padding=3, fontsize=9)
        imposta(ax, c, ylabel)
        # MMR diretto confrontabile soltanto nel ramo assistito.
        if c == "BO" and metrica in ("mae", "rmse", "r2"):
            ax.axhline(mmr[metrica], color="#C75B52", linestyle="--",
                       label="MMR diretto (BL)")
            ax.legend()
        massimo = max(valori + ([mmr[metrica]] if c == "BO" and
                               metrica in ("mae", "rmse", "r2") else []))
        ax.set_ylim(min(0, min(valori)*1.15), max(1, massimo*1.20))
        ax.tick_params(axis="x", rotation=20)
    salva(fig, nome, "GroupKFold a 5 fold – metriche OOF sul training. Scale separate per AY e BO.")


# 6. Stabilita' sui fold e differenze rispetto alla lineare.
def grafico_fold(f, delta=False):
    fig, assi = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle("Differenze appaiate del MAE rispetto alla lineare" if delta
                 else "Stabilita' del MAE nei cinque fold",
                 fontsize=15, fontweight="bold")
    for ax, c in zip(assi, CONFIG):
        riferimento = np.array([r["mae"] for r in f["Linear Regression", c]])
        for m, etichetta in zip(MODELLI, ETICHETTE):
            valori = np.array([r["mae"] for r in f[m, c]])
            ax.plot(range(1, 6), valori-riferimento if delta else valori,
                    marker="o", label=etichetta)
        if delta:
            ax.axhline(0, color="black", linewidth=0.8)
        ax.set_xticks(range(1, 6))
        ax.set_xlabel("Fold")
        imposta(ax, c, "Delta MAE (USD)" if delta else "MAE (USD)")
        ax.legend(fontsize=9)
    salva(fig, "delta_mae_fold_regressori.png" if delta else "mae_fold_regressori.png",
          "Stessi gruppi VIN. Valori negativi = miglioramento rispetto alla lineare."
          if delta else "GroupKFold a 5 fold – ogni punto rappresenta un fold di validazione.")


# 7. Compromesso tra accuratezza e costo computazionale.
def grafico_compromesso(a):
    fig, assi = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle("Compromesso tra accuratezza e costo computazionale",
                 fontsize=15, fontweight="bold")
    for ax, c in zip(assi, CONFIG):
        for m, etichetta in zip(MODELLI, ETICHETTE):
            r = a[m, c]
            ax.scatter(r["tempo_totale"], r["mae"], s=70, label=etichetta)
        ax.set_xscale("log")
        ax.set_xlabel("Tempo equivalente (s, scala logaritmica)")
        imposta(ax, c, "MAE OOF (USD)")
        ax.legend(fontsize=9)
    salva(fig, "compromesso_regressori.png",
          "Tempi di singole esecuzioni; includono preprocessing, fit e previsione.")


# 8. Percentuali di errori entro soglie economiche.
def grafico_soglie(a, mmr):
    fig, assi = plt.subplots(1, 2, figsize=(14, 6), sharey=True)
    fig.suptitle("Percentuale di previsioni entro soglie di errore assoluto",
                 fontsize=15, fontweight="bold")
    soglie = [500, 1000, 2000, 5000]
    for ax, c in zip(assi, CONFIG):
        for m, etichetta in zip(MODELLI, ETICHETTE):
            ax.plot(range(4), [a[m, c][f"entro_{s}"] for s in soglie],
                    marker="o", label=etichetta)
        if c == "BO":
            ax.plot(range(4), [mmr[f"entro_{s}"] for s in soglie],
                    linestyle="--", color="#C75B52", label="MMR diretto")
        ax.set_xticks(range(4), [str(s) for s in soglie])
        ax.set_xlabel("Soglia di errore assoluto (USD)")
        ax.set_ylim(0, 105)
        imposta(ax, c, "Previsioni entro soglia (%)")
        ax.legend(fontsize=9)
    salva(fig, "soglie_errore_regressori.png",
          "Percentuali cumulative sulle previsioni OOF; non sono intervalli di confidenza.")


# 9. Esecuzione del confronto, senza nuovi addestramenti.
def main():
    a, f, mmr = carica()
    print("Controlli sui CSV superati: 10 configurazioni, 50 fold.")
    esporta(a, f, mmr)
    for metrica, titolo, ylabel, fmt, nome in [
        ("mae", "Confronto del MAE dei regressori", "MAE (USD)", "%.2f", "mae_confronto_regressori.png"),
        ("rmse", "Confronto del RMSE dei regressori", "RMSE (USD)", "%.2f", "rmse_confronto_regressori.png"),
        ("r2", "Coefficiente di determinazione dei regressori", "R²", "%.4f", "r2_confronto_regressori.png"),
        ("negative", "Prezzi previsti negativi", "Numero di previsioni", "%.0f", "negative_confronto_regressori.png"),
        ("tempo_totale", "Costo computazionale dei regressori", "Tempo equivalente (s)", "%.2f", "tempi_confronto_regressori.png"),
        ("deviazione_mae", "Variabilita' del MAE tra i fold", "Deviazione standard (USD)", "%.2f", "stabilita_confronto_regressori.png"),
    ]:
        grafico_barre(a, mmr, metrica, titolo, ylabel, fmt, nome)
    grafico_fold(f)
    grafico_fold(f, delta=True)
    grafico_compromesso(a)
    grafico_soglie(a, mmr)
    for c in CONFIG:
        print(f"\nClassifica {c} (MAE crescente)")
        for m in sorted(MODELLI, key=lambda m: a[m, c]["mae"]):
            print(f"{m:20} {a[m,c]['mae']:10.2f} USD")
    print("\n3 CSV e 10 grafici salvati. Nessun nuovo addestramento.")


if __name__ == "__main__":
    main()

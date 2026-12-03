"""Ricerca progressiva della profondita' del Decision Tree, con checkpoint."""

import csv
import hashlib
import json
from time import perf_counter

import matplotlib.pyplot as plt
import numpy as np
import scipy
import sklearn
from sklearn.model_selection import GroupKFold
from sklearn.tree import DecisionTreeRegressor

from preprocessing import (
    CARTELLA_PROGETTO, NUMERO_FOLD, carica_training, prepara_configurazioni
)
from valutazione import calcola_metriche, salva_csv

# =========================================================
# 1. CONFIGURAZIONE
# =========================================================
CONFIGURAZIONI = ("AY", "BO")
PROFONDITA = (10, 15, 20, 30, 40, None)
NUOVE = tuple(p for p in PROFONDITA if p != 20)
FOLD_SCREENING = 2
NUMERO_FINALISTI = 2
PARAMETRI = dict(criterion="squared_error", splitter="best",
                 min_samples_split=20, min_samples_leaf=10,
                 max_features=None, random_state=42)
RISULTATI = CARTELLA_PROGETTO / "risultati"
CHECKPOINT = RISULTATI / "checkpoint_profondita_albero"
CSV_STORICI = ("risultati_regressione_albero.csv", "fold_regressione_albero.csv")
METRICHE = ("mae", "rmse", "r2", "negative", "errore_medio", "errore_mediano",
            "entro_500", "entro_1000", "entro_2000", "entro_5000")
TEMPI = ("tempo_preprocessing", "tempo_addestramento", "tempo_previsione", "tempo_totale")
DIAGNOSTICA = ("mae_training", "gap_mae", "profondita_effettiva", "numero_nodi", "numero_foglie", "tempo_diagnostica")


def etichetta(p):
    return "None" if p is None else str(p)


def hash_file(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


# =========================================================
# 2. MANIFEST E CHECKPOINT
# =========================================================
def verifica_manifest():
    # Controlla soltanto il codice rilevante e i dati utilizzati.
    # Nuovi script indipendenti in modelli/ non invalidano questo esperimento.
    CHECKPOINT.mkdir(parents=True, exist_ok=True)
    file = [CARTELLA_PROGETTO / "dati" / "vendite_filtrate.csv",
            CARTELLA_PROGETTO / "modelli" / "preprocessing.py",
            CARTELLA_PROGETTO / "modelli" / "valutazione.py",
            CARTELLA_PROGETTO / "modelli" / "divisione_vin.py",
            CARTELLA_PROGETTO / "modelli" / "ottimizzazione_profondita_albero.py",
            *(RISULTATI / n for n in CSV_STORICI),
            *sorted((CARTELLA_PROGETTO / "feature_engineering").glob("*.py"))]
    manifest = dict(profondita=list(PROFONDITA), parametri=PARAMETRI,
                    configurazioni=list(CONFIGURAZIONI), fold=NUMERO_FOLD,
                    screening=FOLD_SCREENING, finalisti=NUMERO_FINALISTI,
                    numpy=np.__version__, scipy=scipy.__version__, sklearn=sklearn.__version__,
                    file={str(p.relative_to(CARTELLA_PROGETTO)): hash_file(p) for p in file})
    p = CHECKPOINT / "manifest.json"
    if p.exists():
        if json.loads(p.read_text(encoding="utf-8")) != manifest:
            raise RuntimeError("Manifest incompatibile: conservare la vecchia cartella checkpoint prima di ripartire.")
    else:
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        tmp.replace(p)


def percorso_checkpoint(c, p, f):
    return CHECKPOINT / f"{c}_depth_{etichetta(p)}_fold_{f}.npz"


def salva_checkpoint(path, dati):
    # La sostituzione avviene solo dopo la scrittura completa.
    tmp = path.with_suffix(".tmp")
    with tmp.open("wb") as file:
        np.savez_compressed(file, **dati)
    tmp.replace(path)


def leggi_checkpoint(path, indici):
    with np.load(path, allow_pickle=False) as file:
        dati = {k: file[k] for k in file.files}
    assert np.array_equal(dati["indici_val"], indici)
    assert dati["previsioni"].shape == indici.shape
    assert np.isfinite(dati["previsioni"]).all()
    return dati


# =========================================================
# 3. RISULTATI STORICI (PROFONDITA' 20)
# =========================================================
def leggi_csv(nome):
    with (RISULTATI / nome).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def carica_storici():
    aggregate, fold = (leggi_csv(n) for n in CSV_STORICI)
    assert len(aggregate) == 2 and len(fold) == 10
    riepilogo, righe = {}, {}
    for r in aggregate:
        assert r["modello"] == "Decision Tree"
        c = r["configurazione"]
        assert c in CONFIGURAZIONI and c not in riepilogo
        riepilogo[c] = {k: float(v) for k, v in r.items() if k not in ("modello", "configurazione")}
    for r in fold:
        assert r["modello"] == "Decision Tree"
        c, f = r["configurazione"], int(r["fold"])
        assert (c, f) not in righe
        valori = {k: float(v) for k, v in r.items() if k not in ("modello", "configurazione")}
        assert valori["numero_training"] == 357624 and valori["numero_validazione"] == 89406
        righe[c, f] = dict(configurazione=c, max_depth="20", **valori,
                           **dict.fromkeys(DIAGNOSTICA, ""), origine="storico")
    assert set(righe) == {(c, f) for c in CONFIGURAZIONI for f in range(1, NUMERO_FOLD + 1)}
    return riepilogo, righe


# =========================================================
# 4. ADDESTRAMENTO E DIAGNOSTICA
# =========================================================
def addestra(p, matrici, y_train, indici_val):
    modello = DecisionTreeRegressor(max_depth=p, **PARAMETRI)
    t = perf_counter()
    modello.fit(matrici["train"], y_train)
    fit = perf_counter() - t
    t = perf_counter()
    pred = modello.predict(matrici["val"])
    previsione = perf_counter() - t
    t = perf_counter()
    mae_train = float(np.mean(np.abs(y_train - modello.predict(matrici["train"]))))
    diagnostica = perf_counter() - t
    assert np.isfinite(pred).all() and (pred > 0).all()
    return dict(indici_val=indici_val, previsioni=pred,
                numero_feature=matrici["numero_feature"],
                tempo_preprocessing=matrici["tempo_preprocessing"],
                tempo_addestramento=fit, tempo_previsione=previsione,
                mae_training=mae_train, profondita_effettiva=modello.get_depth(),
                numero_nodi=modello.tree_.node_count, numero_foglie=modello.get_n_leaves(),
                tempo_diagnostica=diagnostica)


def valuta_fold(dati, split, f, candidati, archivio, contatore):
    X, y, mmr = dati["X"], dati["y"], dati["mmr"]
    train, val = split
    assert len(train) == 357624 and len(val) == 89406
    assert not set(dati["vin"][train]).intersection(dati["vin"][val])
    matrici = None
    if any(not percorso_checkpoint(c, p, f).exists() for c, p in candidati):
        matrici = prepara_configurazioni(X[train], X[val], mmr[train], mmr[val])
    for c, p in candidati:
        path = percorso_checkpoint(c, p, f)
        print(f"\n[{contatore[0]+1}/32] Fold {f} - {c} - profondita={etichetta(p)}", flush=True)
        if path.exists():
            res = leggi_checkpoint(path, val)
            origine = "checkpoint"
        else:
            res = addestra(p, matrici[c], y[train], val)
            salva_checkpoint(path, res)
            origine = "nuovo addestramento"
        metriche = calcola_metriche(y[val], res["previsioni"])
        row = dict(configurazione=c, max_depth=etichetta(p), fold=f,
                   numero_training=len(train), numero_validazione=len(val),
                   numero_feature=int(res["numero_feature"]), **metriche)
        for k in TEMPI[:-1]:
            row[k] = float(res[k])
        row["tempo_totale"] = sum(row[k] for k in TEMPI[:-1])
        row.update({k: float(res[k]) for k in DIAGNOSTICA if k != "gap_mae"})
        row["gap_mae"] = row["mae"] - row["mae_training"]
        row["origine"] = "ricerca profondita"
        archivio[c, p, f] = row
        contatore[0] += 1
        print(f"{origine}: MAE train={row['mae_training']:.2f}; MAE val={row['mae']:.2f}; "
              f"gap={row['gap_mae']:.2f}; profondita reale={row['profondita_effettiva']:.0f}; "
              f"foglie={row['numero_foglie']:.0f}; fit={row['tempo_addestramento']:.2f} s", flush=True)
    del matrici


# =========================================================
# 5. SCREENING SU DUE FOLD E COMPLETAMENTO DEI FINALISTI
# =========================================================
def ricerca(dati, storici_fold):
    X, y, vin = dati["X"], dati["y"], dati["vin"]
    splits = list(GroupKFold(n_splits=NUMERO_FOLD).split(X, y, groups=vin))
    assert len(y) == 447030 and len(splits) == 5
    archivio = {(c, 20, f): r for (c, f), r in storici_fold.items()}
    contatore = [0]
    candidati = [(c, p) for c in CONFIGURAZIONI for p in NUOVE]
    for f in range(1, FOLD_SCREENING + 1):
        valuta_fold(dati, splits[f-1], f, candidati, archivio, contatore)
    screening, finalisti = [], []
    print("\nSCREENING: confronto sui soli fold 1 e 2")
    for c in CONFIGURAZIONI:
        medie = {p: float(np.mean([archivio[c, p, f]["mae"] for f in (1, 2)])) for p in PROFONDITA}
        # Seleziona le due migliori NUOVE profondita'; 20 rimane sempre candidato.
        scelti = sorted(NUOVE, key=lambda p: medie[p])[:NUMERO_FINALISTI]
        finalisti.extend((c, p) for p in scelti)
        for p in PROFONDITA:
            passa = p == 20 or p in scelti
            screening.append(dict(configurazione=c, max_depth=etichetta(p),
                                  fold_valutati=2, mae_medio=medie[p],
                                  delta_vs_20=medie[p]-medie[20],
                                  finalista="si" if passa else "no"))
            print(f"{c} depth={etichetta(p):>4}: MAE={medie[p]:.4f} - {'finalista' if passa else 'scartato'}")
    salva_csv(RISULTATI / "screening_profondita_albero.csv", screening)
    for f in range(FOLD_SCREENING + 1, NUMERO_FOLD + 1):
        valuta_fold(dati, splits[f-1], f, finalisti, archivio, contatore)
    assert contatore[0] == 32 and len(archivio) == 42
    return splits, archivio, screening, finalisti


# =========================================================
# 6. METRICHE FINALI (SOLO CONFIGURAZIONI CON 5 FOLD)
# =========================================================
def aggrega(dati, splits, archivio, storici, finalisti):
    y = dati["y"]
    risultati = []
    for c in CONFIGURAZIONI:
        for p in PROFONDITA:
            if p != 20 and (c, p) not in finalisti:
                continue
            righe = [archivio[c, p, f] for f in range(1, NUMERO_FOLD + 1)]
            if p == 20:
                res = dict(storici[c])
                diag = dict.fromkeys(DIAGNOSTICA, "")
            else:
                # Ricostruisce le previsioni OOF dai checkpoint, non dalle medie dei fold.
                pred = np.full(len(y), np.nan)
                copertura = np.zeros(len(y), dtype=np.uint8)
                for f, (_, val) in enumerate(splits, 1):
                    assert (copertura[val] == 0).all()
                    ck = leggi_checkpoint(percorso_checkpoint(c, p, f), val)
                    pred[val] = ck["previsioni"]
                    copertura[val] += 1
                assert (copertura == 1).all() and np.isfinite(pred).all()
                res = calcola_metriche(y, pred)
                res.update(deviazione_mae=float(np.std([r["mae"] for r in righe])),
                           feature_medie=float(np.mean([r["numero_feature"] for r in righe])))
                res.update({k: sum(r[k] for r in righe) for k in TEMPI})
                diag = {k: float(np.mean([r[k] for r in righe])) for k in DIAGNOSTICA}
                diag["tempo_diagnostica"] = sum(r["tempo_diagnostica"] for r in righe)
            risultati.append(dict(configurazione=c, max_depth=etichetta(p), fold_valutati=5,
                                  **res, **diag, origine="storico" if p == 20 else "ricerca profondita"))
    assert len(risultati) == 6
    # Ordine delle colonne stabile, anche quando il riferimento storico e' la prima riga.
    colonne = list(risultati[0])
    risultati = [{k: r.get(k, "") for k in colonne} for r in risultati]
    salva_csv(RISULTATI / "risultati_profondita_albero.csv", risultati)
    righe_fold = list(archivio.values())
    colonne = list(righe_fold[0])
    salva_csv(RISULTATI / "fold_profondita_albero.csv", [{k: r.get(k, "") for k in colonne} for r in righe_fold])
    return risultati


# =========================================================
# 7. GRAFICI
# =========================================================
def salva_figura(fig, nome, nota):
    fig.tight_layout(rect=(0, .055, 1, .94))
    fig.text(.5, .015, nota, ha="center", fontsize=9)
    fig.savefig(RISULTATI / nome, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("Salvato:", nome)


def grafici(screening, finali):
    fig, assi = plt.subplots(1, 2, figsize=(13, 5))
    for ax, c in zip(assi, CONFIGURAZIONI):
        righe = [r for r in screening if r["configurazione"] == c]
        ax.plot(range(len(righe)), [r["mae_medio"] for r in righe], color="gray", alpha=.6)
        for i, r in enumerate(righe):
            ax.scatter(i, r["mae_medio"], color="#269B72" if r["finalista"] == "si" else "#477CA5", s=65)
        ax.set_xticks(range(len(righe)), [r["max_depth"] for r in righe])
        ax.set(title=c, xlabel="Profondita massima", ylabel="MAE medio (USD)")
        ax.grid(alpha=.25)
    fig.suptitle("Screening della profondita del Decision Tree", fontweight="bold")
    salva_figura(fig, "screening_profondita_albero.png", "Soltanto fold 1 e 2. Verde: finalisti (incluso riferimento 20). Scale separate.")
    for metrica, titolo, unita, nome in [
        ("mae", "MAE delle profondita finaliste", "MAE OOF (USD)", "mae_profondita_albero.png"),
        ("rmse", "RMSE delle profondita finaliste", "RMSE OOF (USD)", "rmse_profondita_albero.png"),
        ("tempo_totale", "Costo computazionale delle profondita finaliste", "Tempo equivalente (s)", "tempi_profondita_albero.png"),
        ("numero_foglie", "Numero medio di foglie delle profondita finaliste", "Foglie medie", "foglie_profondita_albero.png")]:
        fig, assi = plt.subplots(1, 2, figsize=(13, 5))
        for ax, c in zip(assi, CONFIGURAZIONI):
            righe = [r for r in finali if r["configurazione"] == c]
            for i, r in enumerate(righe):
                if r[metrica] != "":
                    ax.bar(i, r[metrica], color="#477CA5" if c == "AY" else "#269B72")
                else:
                    ax.text(i, .05, "N/D", transform=ax.get_xaxis_transform(), ha="center")
            ax.set_xticks(range(len(righe)), [r["max_depth"] for r in righe])
            ax.set(title=c, xlabel="Profondita massima", ylabel=unita)
            ax.grid(axis="y", alpha=.25)
        fig.suptitle(titolo, fontweight="bold")
        salva_figura(fig, nome, "GroupKFold per VIN, cinque fold. Scale separate; N/D: dato storico non registrato.")
    fig, assi = plt.subplots(1, 2, figsize=(13, 5))
    for ax, c in zip(assi, CONFIGURAZIONI):
        righe = [r for r in finali if r["configurazione"] == c]
        x = np.arange(len(righe))
        ax.bar(x+.18, [r["mae"] for r in righe], .36, label="Validazione", color="#477CA5")
        for i, r in enumerate(righe):
            if r["mae_training"] != "":
                ax.bar(i-.18, r["mae_training"], .36, color="#269B72", label="Training" if not any(t.get_label()=="Training" for t in ax.containers) else "_nolegend_")
            else:
                ax.text(i-.18, .05, "N/D", transform=ax.get_xaxis_transform(), ha="center")
        ax.set_xticks(x, [r["max_depth"] for r in righe])
        ax.set(title=c, xlabel="Profondita massima", ylabel="MAE (USD)")
        ax.legend(); ax.grid(axis="y", alpha=.25)
    fig.suptitle("Decision Tree: confronto tra training e validazione", fontweight="bold")
    salva_figura(fig, "gap_profondita_albero.png", "Medie sui cinque fold; training calcolato sui dati di fit, validazione OOF. Scale separate.")


# =========================================================
# 8. ESECUZIONE
# =========================================================
def main():
    t = perf_counter()
    verifica_manifest()
    storici, storici_fold = carica_storici()
    dati = carica_training(includi_mmr=True)
    splits, archivio, screening, finalisti = ricerca(dati, storici_fold)
    finali = aggrega(dati, splits, archivio, storici, finalisti)
    grafici(screening, finali)
    print("\nRISULTATI FINALI: CINQUE FOLD")
    for c in CONFIGURAZIONI:
        righe = [r for r in finali if r["configurazione"] == c]
        for r in righe:
            print(f"{c} depth={r['max_depth']:>4}: MAE={r['mae']:.4f}; RMSE={r['rmse']:.2f}; "
                  f"R2={r['r2']:.6f}; negative={r['negative']:.0f}; tempo={r['tempo_totale']:.2f} s; "
                  f"MAE training={r['mae_training']}; gap={r['gap_mae']}; foglie medie={r['numero_foglie']}")
        migliore = min(righe, key=lambda r: r["mae"])
        print(f"Migliore {c}: profondita={migliore['max_depth']}; MAE={migliore['mae']:.4f}")
    print("\n32 valutazioni nuove o recuperate da checkpoint; 10 fold storici.")
    print("6 configurazioni finaliste complete; 12 configurazioni nello screening.")
    print(f"Tempo effettivo: {perf_counter()-t:.2f} s")
    print("Test set non utilizzato per addestramento o selezione.")


if __name__ == "__main__":
    main()

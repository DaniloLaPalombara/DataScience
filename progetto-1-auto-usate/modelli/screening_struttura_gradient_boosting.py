"""Fase 2.3.4.a: screening della profondità del Gradient Boosting."""

import csv
from time import perf_counter

import matplotlib
matplotlib.use("Agg")
import numpy as np

import archivio
from cache_fold import impronta
from fold_vin import fold_vin
from metriche import calcola_metriche
from preprocessing import CARTELLA_PROGETTO, carica_training, prepara_fold_dati
from regressione_gradient_boosting import crea_modello
from utilita_esperimenti import (
    barre_prestazioni, barre_tempi, salva_grafico,
    fit_predict_cronometrati, verifica_vin_disgiunti,
)

# 1. Disegno sperimentale: varia esclusivamente la profondità.
GRIGLIA = {"AY": (4, 6, 8, 10), "BO": (4, 2, 6, 8)}
FOLD_SCREENING = (1, 2)
RIFERIMENTO = 4
RISULTATI = CARTELLA_PROGETTO / "risultati"
CHECKPOINT = RISULTATI / ".cache_blocco2" / "checkpoint_struttura_gradient_boosting"
STORICO = RISULTATI / "fold_regressione_gradient_boosting.csv"
# Impronte già verificate sul PC Windows durante il Blocco F.
SHA_CSV = "a9f66b29f89d6c9a949fa29faa0c386fbd6bb5ae00e8bebe65847e22a2e68cd2"
SHA_TRAIN = "8e29c3b75e4a34a1cadf962faade78b8508fd17cefb0fb9d360d96be4b77fd07"
SHA_FOLD = (
    "442ca2fcbdb1aab33245be345bf774d228467a86a4fa96959cba6b9eae304af1",
    "7b68cc5d6afbd3acd51fde2cd57475286cb54c00648c3278f5b0b9e12071b953",
    "4649483ba6dbc12022de191a6b33604b7dec56399d82ae7c48123a81feb7a8e2",
    "07206af316f33bfd541c8170cfbe64de70e7ac96350a41400519c428c9dd9b01",
    "9b9c1cffd321db9b05e8cabbcea117fa6e6633853e3dca6c55b31f1f6fefb1b4",
)
COLONNE_AY = (3543, 3543, 3542, 3546, 3542)
DIAGNOSTICA = (
    "mae_training", "foglie_medie_albero", "profondita_media_albero",
    "tempo_preprocessing", "tempo_addestramento", "tempo_previsione",
    "tempo_diagnostica",
)


# 2. Riutilizza la configurazione iniziale e verifica il riferimento storico.
def modello_profondita(profondita):
    return crea_modello().set_params(max_depth=profondita)


def leggi_storico():
    with STORICO.open(encoding="utf-8-sig", newline="") as file:
        righe = list(csv.DictReader(file))
    storico = {(r["configurazione"], int(r["fold"])): r for r in righe
               if r["modello"] == "Gradient Boosting"}
    if len(righe) != 10 or set(storico) != {(c, f) for c in GRIGLIA for f in range(1, 6)}:
        raise ValueError("CSV storico incompleto o incompatibile")
    return storico


def verifica_training(dati, folds):
    # Blocca l'esecuzione se dati o partizioni differiscono dagli esperimenti precedenti.
    if (dati["sha_csv"] != SHA_CSV or dati["sha_training"] != SHA_TRAIN
            or len(dati["y"]) != 447030 or len(folds) != 5):
        raise ValueError("Dataset o training diverso dal riferimento")
    for f, (tr, va) in enumerate(folds, 1):
        if (len(tr), len(va)) != (357624, 89406) or impronta(va) != SHA_FOLD[f - 1]:
            raise ValueError(f"Fold storico {f} incompatibile")
        verifica_vin_disgiunti(dati["vin"], tr, va)


# 3. Fit, previsione e diagnostica; nessuna correzione dei prezzi negativi.
def addestra(matrici, y_train, va, profondita):
    modello, pred, t_fit, t_pred = fit_predict_cronometrati(
        modello_profondita(profondita), matrici["train"], matrici["val"],
        lambda: y_train, perf_counter,
    )
    inizio = perf_counter()
    mae_train = float(np.mean(np.abs(y_train - modello.predict(matrici["train"]))))
    alberi = modello.estimators_.ravel()
    if len(alberi) != modello.n_estimators:
        raise ValueError("Numero di stadi diverso da quello richiesto")
    foglie = float(np.mean([a.get_n_leaves() for a in alberi]))
    profondita_media = float(np.mean([a.get_depth() for a in alberi]))
    if pred.shape != va.shape or not np.isfinite(pred).all():
        raise ValueError("Previsioni non valide")
    return dict(indici_val=va, previsioni=pred, numero_feature=matrici["numero_feature"],
                mae_training=mae_train, foglie_medie_albero=foglie,
                profondita_media_albero=profondita_media,
                tempo_preprocessing=matrici["tempo_preprocessing"],
                tempo_addestramento=t_fit, tempo_previsione=t_pred,
                tempo_diagnostica=perf_counter() - inizio)


def percorso_checkpoint(c, p, f):
    return CHECKPOINT / f"{c}_depth_{p}_fold_{f}.npz"


def verifica_record(record, colonne):
    # Controlla i campi scalari anche durante la ripresa da checkpoint.
    if int(record["numero_feature"]) != colonne:
        raise ValueError("Dimensionalità incompatibile")
    for k in DIAGNOSTICA:
        if np.asarray(record[k]).ndim != 0 or not np.isfinite(record[k]) or float(record[k]) < 0:
            raise ValueError(f"Diagnostica non valida: {k}")


def verifica_riferimento(riga, storico):
    # Confronto con il fold storico, non con la media dei cinque fold.
    for k in ("mae", "rmse", "r2", "negative"):
        if not np.isclose(riga[k], float(storico[k]), rtol=1e-8, atol=1e-6):
            raise ValueError(f"Riferimento storico diverso per {k}: {riga[k]} vs {storico[k]}")


# 4. Screening: matrici condivise, checkpoint indipendenti per candidato e fold.
def ricerca(dati, folds, storico, colonne_attese=COLONNE_AY):
    y = dati["y"]
    candidati = [(c, p) for c, valori in GRIGLIA.items() for p in valori]
    # Prima le due configurazioni di riferimento, per intercettare subito divergenze.
    candidati.sort(key=lambda cp: cp[1] != RIFERIMENTO)
    righe, previsioni = [], {}
    nuovi = 0
    totale = len(candidati) * len(FOLD_SCREENING)
    for f in FOLD_SCREENING:
        tr, va = folds[f - 1]
        matrici = None
        if any(not percorso_checkpoint(c, p, f).exists() for c, p in candidati):
            matrici = prepara_fold_dati(dati, tr, va)
        for c, p in candidati:
            path = percorso_checkpoint(c, p, f)
            colonne = colonne_attese[f - 1] + int(c == "BO")
            print(f"\n[{len(righe)+1}/{totale}] Fold {f} | {c} | max_depth={p}", flush=True)
            esistente = path.exists()
            record = (archivio.leggi_previsioni(path, va) if esistente
                      else addestra(matrici[c], y[tr], va, p))
            verifica_record(record, colonne)
            pred = record["previsioni"]
            r = dict(configurazione=c, max_depth=p, fold=f,
                     numero_training=len(tr), numero_validazione=len(va), numero_feature=colonne,
                     **calcola_metriche(y[va], pred))
            r.update({k: float(record[k]) for k in DIAGNOSTICA})
            r["gap_mae"] = r["mae"] - r["mae_training"]
            # Tempo equivalente: include il costo a freddo del preprocessing, non la diagnostica.
            r["tempo_totale"] = sum(r[k] for k in ("tempo_preprocessing", "tempo_addestramento", "tempo_previsione"))
            if p == RIFERIMENTO:
                verifica_riferimento(r, storico[c, f])
                print("Riferimento storico verificato.")
            if not esistente:
                archivio.salva_npz(path, **record)
                nuovi += 1
            righe.append(r)
            previsioni[c, p, f] = pred
            print(f"{'Checkpoint' if esistente else 'Nuovo fit'}: MAE={r['mae']:.2f} | "
                  f"RMSE={r['rmse']:.2f} | gap={r['gap_mae']:.2f} | fit={r['tempo_addestramento']:.2f}s", flush=True)
        del matrici
    return righe, previsioni, nuovi


# 5. Metriche aggregate sulle sole osservazioni dei due fold di screening.
def aggrega(righe, previsioni, folds, y):
    out, delta = [], []
    idx = np.concatenate([folds[f - 1][1] for f in FOLD_SCREENING])
    ordine = np.argsort(idx)
    if len(np.unique(idx)) != len(idx):
        raise ValueError("Osservazioni di validazione duplicate")
    for c, valori in GRIGLIA.items():
        riferimento = {r["fold"]: r["mae"] for r in righe if r["configurazione"] == c and r["max_depth"] == RIFERIMENTO}
        for p in valori:
            rr = [r for r in righe if r["configurazione"] == c and r["max_depth"] == p]
            if sorted(r["fold"] for r in rr) != list(FOLD_SCREENING):
                raise ValueError("Copertura incompleta dello screening")
            pred = np.concatenate([previsioni[c, p, f] for f in FOLD_SCREENING])
            z = dict(configurazione=c, max_depth=p, fold_valutati=len(FOLD_SCREENING),
                     vendite_validate=len(idx), **calcola_metriche(y[idx[ordine]], pred[ordine]))
            for k in ("mae_training", "foglie_medie_albero", "profondita_media_albero", "numero_feature"):
                z[k] = float(np.average([r[k] for r in rr], weights=[r["numero_training"] for r in rr]))
            z["gap_mae"] = z["mae"] - z["mae_training"]
            z["deviazione_mae"] = float(np.std([r["mae"] for r in rr]))
            for k in ("tempo_preprocessing", "tempo_addestramento", "tempo_previsione", "tempo_diagnostica", "tempo_totale"):
                z[k] = sum(r[k] for r in rr)
            z["delta_mae_R"] = z["mae"] - np.average(
                [riferimento[r["fold"]] for r in rr], weights=[r["numero_validazione"] for r in rr])
            out.append(z)
            for r in rr:
                base = riferimento[r["fold"]]
                delta.append(dict(configurazione=c, max_depth=p, fold=r["fold"], mae=r["mae"],
                                  mae_R=base, delta_mae=r["mae"] - base))
        migliori = sorted((z for z in out if z["configurazione"] == c), key=lambda z: z["mae"])[:2]
        for z in out:
            if z["configurazione"] == c:
                z["candidato"] = "si" if z in migliori else "no"
    return out, delta


# 6. Grafici con motori condivisi e pubblicazione atomica dei PNG.
def grafici(out):
    nota = "Screening sui fold 1 e 2 per VIN; 50 alberi. Non è una validazione completa."
    for c, valori in GRIGLIA.items():
        rr = {z["max_depth"]: z for z in out if z["configurazione"] == c}
        etichette = [f"D={p}" + (" (R)" if p == RIFERIMENTO else "") for p in valori]
        fig = barre_prestazioni(rr, valori, etichette, dimensioni=(10, 5), larghezza=.34,
                                 titolo=f"Gradient Boosting {c}: screening della profondità")
        with archivio.temporaneo(RISULTATI / f"prestazioni_struttura_gradient_boosting_{c}.png") as tmp:
            # Il file aperto permette di usare il formato PNG predefinito anche con suffisso .tmp.
            with tmp.open("wb") as file:
                salva_grafico(fig, file, nota)
        fig = barre_tempi(rr, valori, etichette, chiave_tempo="tempo_totale",
                          colori=["#269B72" if rr[p]["candidato"] == "si" else "#477CA5" for p in valori],
                          dimensioni=(10, 5), titolo=f"Gradient Boosting {c}: costo della profondità",
                          ylabel="Tempo equivalente per due fold (s)", limite_minimo=1)
        with archivio.temporaneo(RISULTATI / f"tempi_struttura_gradient_boosting_{c}.png") as tmp:
            with tmp.open("wb") as file:
                salva_grafico(fig, file, nota + " Verde: due candidati con MAE minore.")


# 7. Esecuzione riprendibile; non modifica risultati o checkpoint precedenti.
def main():
    inizio = perf_counter()
    with archivio.scrittore_unico(CHECKPOINT):
        parametri = dict(modello=crea_modello().get_params(), griglia=GRIGLIA, fold=FOLD_SCREENING)
        archivio.verifica_manifest(CHECKPOINT, __file__, [STORICO], parametri)
        storico = leggi_storico()
        dati = carica_training(includi_mmr=True)
        folds = list(fold_vin(dati["X"], dati["y"], dati["vin"]))
        verifica_training(dati, folds)
        righe, previsioni, nuovi = ricerca(dati, folds, storico)
        out, delta = aggrega(righe, previsioni, folds, dati["y"])
        for nome, record in (("fold", righe), ("screening", out), ("delta", delta)):
            archivio.salva_csv(RISULTATI / f"{nome}_struttura_gradient_boosting.csv", record)
        grafici(out)
        print("\nRIEPILOGO SCREENING DELLA PROFONDITÀ")
        for z in out:
            print(f"{z['configurazione']} D={z['max_depth']:2d} | MAE={z['mae']:.4f} | "
                  f"RMSE={z['rmse']:.2f} | gap={z['gap_mae']:.2f} | "
                  f"delta R={z['delta_mae_R']:+.2f} | candidato={z['candidato']}")
        print(f"Valutazioni: {len(righe)}; nuovi fit: {nuovi}; recuperati: {len(righe)-nuovi}")
        print(f"Tempo effettivo della sessione: {perf_counter()-inizio:.2f} s")
        print("SCREENING COMPLETATO. Solo due fold; test set non utilizzato per selezione.")


if __name__ == "__main__":
    main()

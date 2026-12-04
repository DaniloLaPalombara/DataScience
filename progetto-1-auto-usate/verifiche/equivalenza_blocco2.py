"""Confronto storico, cache fredda e cache calda. Nessun regressore viene addestrato."""
import argparse
import hashlib
from importlib.metadata import version
import platform
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CSV = "a9f66b29f89d6c9a949fa29faa0c386fbd6bb5ae00e8bebe65847e22a2e68cd2"
TRAIN = "8e29c3b75e4a34a1cadf962faade78b8508fd17cefb0fb9d360d96be4b77fd07"
FOLD = [
    "442ca2fcbdb1aab33245be345bf774d228467a86a4fa96959cba6b9eae304af1",
    "7b68cc5d6afbd3acd51fde2cd57475286cb54c00648c3278f5b0b9e12071b953",
    "4649483ba6dbc12022de191a6b33604b7dec56399d82ae7c48123a81feb7a8e2",
    "07206af316f33bfd541c8170cfbe64de70e7ac96350a41400519c428c9dd9b01",
    "9b9c1cffd321db9b05e8cabbcea117fa6e6633853e3dca6c55b31f1f6fefb1b4",
]
COLONNE = [3543, 3543, 3542, 3546, 3542]


def verifica(condizione, messaggio):
    if not condizione:
        raise ValueError(messaggio)


def firma(array):
    a = np.asarray(array)
    h = hashlib.sha256()
    if a.dtype.hasobject:
        for i in range(0, len(a), 1024):
            h.update(json.dumps(a[i:i+1024].tolist(), ensure_ascii=True).encode())
    else:
        h.update(a.tobytes(order="C"))
    return [a.dtype.str, list(a.shape), h.hexdigest()]


def matrici(config):
    out = {}
    for nome, valori in config.items():
        for parte in ("train", "val"):
            m = valori[parte]
            out[nome + parte] = [m.format, list(m.shape), firma(m.indptr), firma(m.indices), firma(m.data)]
        if nome == "BO":
            out["scaler"] = [firma(getattr(valori["scaler_mmr"], k)) for k in
                             ("mean_", "var_", "scale_", "n_samples_seen_", "n_features_in_")]
    return out


def misura(args):
    radice = args.radice
    sys.path.insert(0, str(radice / "modelli"))
    import preprocessing as p
    from sklearn.model_selection import GroupKFold

    d = p.carica_training()
    out = {k: firma(d[k]) for k in ("X", "vin", "y", "mmr")}
    if args.modalita == "nuovo":
        from fold_vin import fold_vin
        verifica(d["sha_training"] == TRAIN and d["sha_csv"] == CSV, "Training o CSV diverso")
        folds = fold_vin(d["X"], d["y"], d["vin"])
    else:
        folds = GroupKFold(n_splits=5).split(d["X"], d["y"], groups=d["vin"])
    for f, (tr, va) in enumerate(folds, 1):
        if f not in args.fold:
            continue
        impronta = firma(va.astype("<i8"))[-1]
        if not args.confronto_locale:
            verifica(impronta == FOLD[f-1], f"Fold storico {f} diverso: {impronta}")
        if args.checkpoint_storici and args.modalita == "nuovo":
            from archivio import leggi_previsioni
            from metriche import calcola_metriche
            for nome in ("AY", "BO"):
                path = args.checkpoint_storici / f"{nome}_fold_{f}.npz"
                record = leggi_previsioni(path, va, "indici")
                riga = json.loads(record["riga"].item())
                verifica(riga["fold"] == f and riga["configurazione"] == nome, str(path))
                for k, v in calcola_metriche(d["y"][va], record["previsioni"]).items():
                    verifica(np.isclose(v, riga[k], rtol=0, atol=1e-8), f"{path}: {k}")
        if args.modalita == "originale":
            config = p.prepara_configurazioni(d["X"][tr], d["X"][va], d["mmr"][tr], d["mmr"][va])
        else:
            config = p.prepara_fold_dati(d, tr, va)
        if not args.confronto_locale:
            for nome, incremento in (("AY", 0), ("BO", 1)):
                verifica(config[nome]["numero_feature"] == COLONNE[f-1]+incremento, f"Colonne {nome} fold {f}")
        firme = matrici(config)
        del config
        if args.modalita == "nuovo":
            with patch.object(p, "prepara_configurazioni", side_effect=RuntimeError("Cache miss")):
                verifica(matrici(p.prepara_fold_dati(d, tr, va)) == firme, f"Cache fold {f} diversa")
        out[str(f)] = [firma(tr), firma(va), firme]
        print(args.modalita, "fold", f, flush=True)
    (radice / "firme.json").write_text(json.dumps(out), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--originale", type=Path)
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--checkpoint-storici", type=Path, help="Cartella con AY_fold_1.npz ... BO_fold_5.npz")
    parser.add_argument("--fold", type=int, nargs="+", choices=range(1, 6), default=list(range(1, 6)))
    parser.add_argument("--confronto-locale", action="store_true", help="Solo diagnostica su ambiente diverso da Windows")
    parser.add_argument("--modalita", choices=["originale", "nuovo"], help=argparse.SUPPRESS)
    parser.add_argument("--radice", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.modalita:
        misura(args)
        return
    if not args.csv or not args.originale:
        parser.error("Servono --csv e --originale")
    if not args.confronto_locale:
        verifica(platform.system() == "Windows" and platform.python_version() == "3.12.10",
                 "Usare Python 3.12.10 su Windows per il confronto storico")
        attese = {"numpy":"2.5.5", "scipy":"1.18.1", "scikit-learn":"1.9.1", "joblib":"1.6.0",
                  "statsmodels":"0.15.0", "matplotlib":"3.11.2", "pyshp":"3.1.11"}
        for nome, attesa in attese.items():
            verifica(version(nome) == attesa, f"{nome}: attesa {attesa}, installata {version(nome)}")
    with args.csv.open("rb") as file:
        verifica(hashlib.file_digest(file, "sha256").hexdigest() == CSV, "SHA-256 del CSV diverso")
    with tempfile.TemporaryDirectory() as nome:
        tmp = Path(nome)
        risultati = []
        for modo in ("originale", "nuovo"):
            root = tmp / modo
            if modo == "originale":
                with ZipFile(args.originale) as z:
                    for percorso in z.namelist():
                        if percorso.endswith(".py"):
                            z.extract(percorso, root)
            else:
                for cartella in ("analisi", "feature_engineering", "modelli", "verifiche"):
                    shutil.copytree(ROOT / cartella, root / cartella, ignore=shutil.ignore_patterns("__pycache__"))
            (root / "dati").mkdir(parents=True, exist_ok=True)
            dest = root / "dati" / "vendite_filtrate.csv"
            try:
                os.link(args.csv, dest)
            except OSError:
                shutil.copyfile(args.csv, dest)
            cmd = [sys.executable, __file__, "--radice", str(root), "--modalita", modo,
                   "--fold", *map(str, args.fold)]
            if args.checkpoint_storici:
                cmd.extend(["--checkpoint-storici", str(args.checkpoint_storici.resolve())])
            if args.confronto_locale:
                cmd.append("--confronto-locale")
            subprocess.run(cmd, check=True)
            risultati.append(json.loads((root / "firme.json").read_text(encoding="utf-8")))
        for k, v in risultati[0].items():
            verifica(v == risultati[1][k], f"Differenza tra codice storico e nuovo: {k}")
    print("OK: dati, indici, CSR ordinate, scaler e cache.", flush=True)


if __name__ == "__main__":
    main()

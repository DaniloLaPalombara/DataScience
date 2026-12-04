"""Scritture atomiche, provenienza e controlli comuni dei checkpoint."""
import ast
import csv
import hashlib
import json
import os
import platform
from contextlib import contextmanager
from importlib.metadata import version
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def hash_file(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def ricetta(moduli):
    percorsi = {p.stem: p for d in ("analisi", "feature_engineering", "modelli")
                for p in (ROOT / d).glob("*.py")}
    codice = {}
    coda = list(moduli)
    while coda:
        nome = coda.pop()
        if nome in codice:
            continue
        p = percorsi[nome]
        codice[nome] = hash_file(p)
        for nodo in ast.walk(ast.parse(p.read_text(encoding="utf-8-sig"))):
            if isinstance(nodo, ast.ImportFrom) and nodo.module in percorsi:
                coda.append(nodo.module)
            elif isinstance(nodo, ast.Import):
                coda.extend(a.name for a in nodo.names if a.name in percorsi)
    return dict(codice=codice, python=platform.python_version(), sistema=platform.system(),
                macchina=platform.machine(), versioni={n: version(n) for n in
                ("numpy", "scipy", "scikit-learn", "joblib")})


@contextmanager
def temporaneo(destinazione):
    destinazione.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=destinazione.parent, suffix=".tmp", delete=False) as file:
        tmp = Path(file.name)
    try:
        yield tmp
        os.replace(tmp, destinazione)
    finally:
        tmp.unlink(missing_ok=True)


def salva_npz(path, **contenuto):
    with temporaneo(path) as tmp, tmp.open("wb") as file:
        np.savez_compressed(file, **contenuto)


def leggi_previsioni(path, indici, campo="indici_val"):
    with np.load(path, allow_pickle=False) as file:
        dati = {k: file[k] for k in file.files}
    if not np.array_equal(dati[campo], indici):
        raise ValueError(f"Indici diversi nel checkpoint {path}")
    pred = dati["previsioni"]
    if pred.shape != indici.shape or not np.isfinite(pred).all():
        raise ValueError(f"Previsioni non valide in {path}")
    return dati


def salva_csv(path, righe):
    if not righe:
        raise ValueError("Risultati vuoti")
    with temporaneo(path) as tmp, tmp.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(righe[0]))
        writer.writeheader()
        writer.writerows(righe)


def verifica_manifest(cartella, script, riferimenti, parametri):
    moduli = [Path(script).stem]
    if cartella.name == "checkpoint_affinamento_ridge":
        moduli.append("affinamento_ridge")
    files = [ROOT / "dati" / "vendite_filtrate.csv", *riferimenti]
    descrizione = dict(schema=2, ricetta=ricetta(moduli), parametri=parametri,
                       input={p.relative_to(ROOT).as_posix(): hash_file(p) for p in files})
    testo = json.dumps(descrizione, sort_keys=True, indent=2)
    path = cartella / "manifest.json"
    if path.exists():
        if json.loads(path.read_text(encoding="utf-8")) != json.loads(testo):
            raise ValueError(f"Manifest incompatibile: {path}")
    else:
        if cartella.exists() and any(cartella.glob("*.npz")):
            raise ValueError(f"Checkpoint senza manifest: {cartella}")
        if cartella.exists() and any(cartella.glob("*.joblib")):
            raise ValueError(f"Modelli senza manifest: {cartella}")
        with temporaneo(path) as tmp:
            tmp.write_text(testo, encoding="utf-8")


@contextmanager
def scrittore_unico(cartella):
    """Lock del sistema operativo, rilasciato anche se termina il processo."""
    cartella.mkdir(parents=True, exist_ok=True)
    with (cartella / "scrittore.lock").open("a+b") as lock:
        lock.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield

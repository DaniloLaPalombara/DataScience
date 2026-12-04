"""Benchmark Windows dei preprocessing AY/BO. Eseguire con la venv del Blocco 3."""
import argparse
from collections import defaultdict
from contextlib import ExitStack
import csv
import ctypes
from ctypes import wintypes
from datetime import datetime
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import shutil
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory, mkdtemp
from time import perf_counter
from unittest.mock import patch
from zipfile import ZipFile

VERSIONI = {"numpy": "2.5.5", "scipy": "1.18.1", "scikit-learn": "1.9.1",
            "joblib": "1.6.0", "matplotlib": "3.11.2", "statsmodels": "0.15.0",
            "pyshp": "3.1.11"}
SHA_CSV = "a9f66b29f89d6c9a949fa29faa0c386fbd6bb5ae00e8bebe65847e22a2e68cd2"
SCENARI = ("originale", "senza_cache", "con_cache")
MIB = 1024 ** 2


def picco_ram():
    """Massimo working set fisico del processo dall'avvio, fornito da Windows."""
    class Contatori(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + [
            (nome, ctypes.c_size_t) for nome in (
                "PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage",
                "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage",
                "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    corrente = kernel.GetCurrentProcess
    corrente.argtypes = []
    corrente.restype = wintypes.HANDLE
    misura = ctypes.WinDLL("psapi", use_last_error=True).GetProcessMemoryInfo
    misura.argtypes = [wintypes.HANDLE, ctypes.POINTER(Contatori), wintypes.DWORD]
    misura.restype = wintypes.BOOL
    c = Contatori()
    c.cb = ctypes.sizeof(c)
    if not misura(corrente(), ctypes.byref(c), c.cb):
        raise ctypes.WinError(ctypes.get_last_error())
    return c.PeakWorkingSetSize / MIB


def cronometra(stack, modulo, nome, tempi, chiamate):
    """Osserva una funzione reale senza sostituire i calcoli che esegue."""
    originale = getattr(modulo, nome)

    def osservata(*args, **kwargs):
        inizio = perf_counter()
        try:
            return originale(*args, **kwargs)
        finally:
            tempi[nome] += perf_counter() - inizio
            chiamate[nome] += 1
    stack.enter_context(patch.object(modulo, nome, osservata))


def esperimento(radice, modo, cache, destinazione):
    # Ogni invocazione parte da un interprete distinto. Tutti usano la stessa venv.
    sys.path.insert(0, str(radice / "modelli"))
    import preprocessing as p
    from sklearn.model_selection import GroupKFold

    tempi, chiamate = defaultdict(float), defaultdict(int)
    inizio = perf_counter()
    with ExitStack() as stack:
        if modo != "originale":
            cronometra(stack, p.archivio, "ricetta", tempi, chiamate)
            cronometra(stack, p.cache_fold, "impronta", tempi, chiamate)
        dati = p.carica_training(includi_mmr=True)
        caricamento = perf_counter() - inizio
    hash_train = tempi["impronta"]
    X, y, vin, mmr = (dati[k] for k in ("X", "y", "vin", "mmr"))
    t = perf_counter()
    if modo == "originale":
        fold = list(GroupKFold(n_splits=5).split(X, y, groups=vin))
    else:
        from fold_vin import fold_vin
        fold = list(fold_vin(X, y, vin))
    tempo_fold = perf_counter() - t

    righe = []
    for numero, (tr, va) in enumerate(fold, 1):
        fase, conti = defaultdict(float), defaultdict(int)
        with ExitStack() as stack:
            if modo in ("fredda", "calda"):
                for nome in ("chiave", "scrivi", "leggi"):
                    cronometra(stack, p.cache_fold, nome, fase, conti)
            if modo == "calda":
                # check_format è chiamato anche dal costruttore CSR. Misuriamo
                # tutti i suoi controlli durante il recupero, inclusi quelli completi.
                cronometra(stack, p.cache_fold.csr_matrix, "check_format", fase, conti)
            t = perf_counter()
            if modo == "originale":
                m = p.prepara_configurazioni(X[tr], X[va], mmr[tr], mmr[va])
            else:
                m = p.prepara_fold_dati(dati, tr, va, False if modo == "senza_cache" else cache)
            durata = perf_counter() - t
        # Questi controlli distinguono hit/miss senza rifare il test di equivalenza.
        if modo in ("fredda", "calda") and (
                conti["scrivi"] != int(modo == "fredda") or conti["leggi"] != int(modo == "calda")):
            raise RuntimeError(f"Accesso cache inatteso nel fold {numero}: {dict(conti)}")
        righe.append(dict(fold=numero, matrici_s=durata, chiave_fold_s=fase["chiave"],
                          salvataggio_s=fase["scrivi"], recupero_con_controlli_s=fase["leggi"],
                          controlli_formato_csr_s=fase["check_format"]))
        del m  # Simula il passaggio al fold successivo dopo aver consumato le matrici.

    totale = perf_counter() - inizio
    file_cache = list(cache.glob("*.npz")) if modo in ("fredda", "calda") else []
    if modo in ("fredda", "calda") and len(file_cache) != 5:
        raise RuntimeError("Numero di file della cache inatteso")
    misure = dict(caricamento_s=caricamento, generazione_fold_s=tempo_fold,
                  matrici_s=sum(r["matrici_s"] for r in righe), lavoro_s=totale,
                  picco_ram_MiB=picco_ram(), cache_byte=sum(p.stat().st_size for p in file_cache),
                  impronta_training_s=hash_train, provenienza_codice_versioni_s=tempi["ricetta"])
    destinazione.write_text(json.dumps([misure, righe]), encoding="utf-8")


def salva_csv(path, righe):
    # Separatore compatibile con Excel italiano, numeri decimali con punto.
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        w = csv.DictWriter(file, fieldnames=list(righe[0]), delimiter=";")
        w.writeheader()
        w.writerows(righe)


def prepara_sorgenti(tmp, originale, ottimizzato, csv_path):
    # Copie isolate dei soli sorgenti. Il CSV viene collegato oppure copiato una volta.
    cartelle = ("modelli", "analisi", "feature_engineering")
    storico, nuovo = tmp / "originale", tmp / "ottimizzato"
    with ZipFile(originale) as z:
        for nome in z.namelist():
            parti = nome.split("/")
            if len(parti) == 2 and parti[0] in cartelle and parti[1].endswith(".py"):
                z.extract(nome, storico)
    for cartella in cartelle:
        for p in (ottimizzato / cartella).glob("*.py"):
            dest = nuovo / cartella / p.name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, dest)
    for radice in (storico, nuovo):
        if not (radice / "modelli" / "preprocessing.py").is_file():
            raise FileNotFoundError(f"Modulo preprocessing assente in {radice}")
        dest = radice / "dati" / "vendite_filtrate.csv"
        dest.parent.mkdir()
        try:
            os.link(csv_path, dest)
        except OSError:
            shutil.copyfile(csv_path, dest)
    return storico, nuovo


def riepilogo(cartella, processi, sequenze):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # L'unità statistica è la replica. Prima si aggregano gli esperimenti ripetuti
    # nella stessa replica, così una replica non pesa più delle altre.
    gruppi = defaultdict(lambda: defaultdict(list))
    for r in processi:
        for k in ("caricamento_s", "generazione_fold_s", "matrici_s", "lavoro_s",
                  "processo_s", "picco_ram_MiB", "cache_byte", "impronta_training_s",
                  "provenienza_codice_versioni_s"):
            gruppi[r["modo"], k][r["replica"]].append(r[k])
    for r in sequenze:
        gruppi[r["scenario"], "sequenza_processi_s"][r["replica"]].append(r["sequenza_processi_s"])
    sintesi = []
    for (modo, metrica), repliche in gruppi.items():
        valori = [median(v) for v in repliche.values()]
        sintesi.append(dict(modo=modo, metrica=metrica, repliche=len(valori),
                            mediana=median(valori), minimo=min(valori), massimo=max(valori)))
    salva_csv(cartella / "riepilogo.csv", sintesi)
    valori = {(r["modo"], r["metrica"]): r["mediana"] for r in sintesi}
    grafici = [
        ("matrici_s", ["originale", "senza_cache", "fredda", "calda"],
         ["Originale", "Ottimizzato senza cache", "Costruzione e salvataggio", "Recupero dalla cache"],
         "Tempo per preparare le matrici dei cinque fold"),
        ("sequenza_processi_s", list(SCENARI),
         ["Originale", "Ottimizzato senza cache", "Ottimizzato con riuso della cache"],
         "Tempo complessivo degli esperimenti consecutivi")]
    for metrica, modi, etichette, titolo in grafici:
        fig, ax = plt.subplots(figsize=(9, 3.6), layout="constrained")
        vv = [valori[m, metrica] for m in modi]
        barre = ax.barh(etichette, vv, color="#35748c")
        ax.invert_yaxis()
        ax.bar_label(barre, labels=[f"{v:.2f} s" for v in vv], padding=4)
        ax.set_xlim(0, max(vv) * 1.25)
        ax.set_xlabel("Secondi · mediana delle repliche")
        ax.set_title(titolo)
        fig.savefig(cartella / (metrica + ".png"), dpi=150)
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--originale", required=True, type=Path, help="ZIP storico")
    parser.add_argument("--ottimizzato", required=True, type=Path, help="Cartella estratta del Blocco 2")
    parser.add_argument("--csv", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path, help="Cartella padre dei nuovi risultati")
    parser.add_argument("--repliche", type=int, default=3)
    parser.add_argument("--esperimenti", type=int, default=2)
    a = parser.parse_args()
    if min(a.repliche, a.esperimenti) < 2:
        parser.error("Servono almeno due repliche e due esperimenti consecutivi.")
    if sys.platform != "win32" or platform.python_version() != "3.12.10":
        parser.error("Usare la venv Windows con Python 3.12.10.")
    installate = {k: version(k) for k in VERSIONI}
    if installate != VERSIONI:
        parser.error(f"Versioni diverse dal riferimento: {installate}")

    a.output.mkdir(parents=True, exist_ok=True)
    out = Path(mkdtemp(prefix=datetime.now().strftime("blocco4_%Y%m%d_%H%M%S_"), dir=a.output)).resolve()
    print("Risultati:", out, flush=True)
    processi, dettagli, sequenze, scansioni = [], [], [], []
    risorse = {k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS",
               "MKL_NUM_THREADS", "BLIS_NUM_THREADS", "LOKY_MAX_CPU_COUNT")}
    ambiente = dict(python=sys.version, eseguibile=sys.executable, windows=platform.platform(),
                    cpu=platform.processor(), cpu_logiche=os.cpu_count(), variabili_thread=risorse,
                    versioni=installate, esperimenti=a.esperimenti, repliche=a.repliche)
    (out / "ambiente.json").write_text(json.dumps(ambiente, indent=2), encoding="utf-8")

    with TemporaryDirectory(dir=out) as nome:
        tmp = Path(nome)
        originale, nuovo = prepara_sorgenti(tmp, a.originale, a.ottimizzato, a.csv.resolve())
        for rep in range(1, a.repliche + 1):
            # Microbenchmark indipendente: lettura sequenziale + SHA-256 del CSV.
            # Il costo del solo update SHA intercalato al parsing non è separabile
            # senza strumentare ogni riga. Questa misura NON va sommata ai tempi.
            t = perf_counter()
            with a.csv.open("rb") as f:
                impronta = hashlib.file_digest(f, "sha256").hexdigest()
            scansioni.append(dict(replica=rep, lettura_e_sha_csv_s=perf_counter()-t, sha256=impronta))
            if impronta != SHA_CSV:
                raise ValueError("CSV diverso dal dataset del Blocco 1")
            salva_csv(out / "scansione_sha.csv", scansioni)
            cache = tmp / f"cache_{rep}"
            cache.mkdir()
            # Rotazione dei tre scenari; nessuna modifica a thread, affinità o priorità.
            for j in range(3):
                scenario = SCENARI[(rep - 1 + j) % 3]
                durate = []
                for n in range(1, a.esperimenti + 1):
                    modo = scenario if scenario != "con_cache" else ("fredda" if n == 1 else "calda")
                    radice = originale if scenario == "originale" else nuovo
                    risultato = tmp / f"{rep}_{modo}_{n}.json"
                    print(f"Replica {rep}/{a.repliche} · {scenario} · esperimento {n}: {modo}", flush=True)
                    cmd = [sys.executable, "-B", str(Path(__file__).resolve()), "_worker",
                           str(radice), modo, str(cache), str(risultato)]
                    t = perf_counter()
                    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
                    durata = perf_counter() - t
                    durate.append(durata)
                    misure, fold = json.loads(risultato.read_text(encoding="utf-8"))
                    identita = dict(replica=rep, scenario=scenario, esperimento=n, modo=modo)
                    processi.append(dict(**identita, processo_s=durata, **misure))
                    dettagli.extend(dict(**identita, **r) for r in fold)
                    salva_csv(out / "processi.csv", processi)
                    salva_csv(out / "fold.csv", dettagli)
                sequenze.append(dict(replica=rep, scenario=scenario, esperimenti=a.esperimenti,
                                     sequenza_processi_s=sum(durate)))
                salva_csv(out / "sequenze.csv", sequenze)
            shutil.rmtree(cache)
    riepilogo(out, processi, sequenze)
    print("Benchmark completato:", out)


if __name__ == "__main__":
    if sys.argv[1:2] == ["_worker"]:
        _, _, radice, modo, cache, risultato = sys.argv
        esperimento(Path(radice), modo, Path(cache), Path(risultato))
    else:
        main()

"""Confronta aggregazioni OOF e grafici del refactoring B/C, senza fit."""
import argparse
import copy
import hashlib
import importlib
import inspect
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile


# 1. Conserva tipi, ordine delle chiavi e rappresentazione numerica.
def firma(x):
    import numpy as np
    if isinstance(x, (np.ndarray, np.generic)):
        a = np.asarray(x)
        return [type(x).__name__, a.dtype.str, list(a.shape), a.tobytes().hex()]
    if isinstance(x, dict):
        return [[k, firma(v)] for k, v in x.items()]
    if isinstance(x, (list, tuple)):
        return [type(x).__name__, [firma(v) for v in x]]
    if isinstance(x, float):
        return ["float", x.hex()]
    return [type(x).__name__, x]


def verifica_rifiuto(f, *args):
    """I controlli storici devono continuare a rifiutare i dati invalidi."""
    try:
        f(*args)
    except AssertionError:
        return "AssertionError"
    raise AssertionError("Controllo storico non attivato")


# 2. Casi sintetici con tutte le strategie e cinque fold simulati.
def misura(radice, destinazione):
    for cartella in ("analisi", "feature_engineering", "modelli"):
        sys.path.insert(0, str(radice / cartella))
    import numpy as np
    import matplotlib.pyplot as plt

    moduli = ("riduzione_multicollinearita_numerica", "selezione_combinata",
              "selezione_feature_categoriche", "riduzione_multicollinearita_categorica",
              "confronto_mmr", "selezione_feature_numeriche")
    esiti = {}
    for nome in moduli:
        m = importlib.import_module(nome)
        f = m.calcola_riepilogo
        combinata = nome == "selezione_combinata"
        risultati_test = [str(inspect.signature(f))]
        for dtype in (np.float32, np.float64):
            # Include prezzi negativi previsti, errori nulli e soglie esatte.
            y = np.array([100, 500, 1000, 2000, 5000, 6000, 8000, 12000, 50, 900], dtype=dtype)
            pred = np.array([-100, 0, 1000, 1000, 3000, 1000, 8001, 12000, 500, 100], dtype=dtype)
            r = m.inizializza_risultati(len(y))
            for i, record in enumerate(r.values()):
                record["previsioni"] = pred + dtype(i * 3)
                record["validazioni"][:] = 1
                record["metriche_fold"] = [m.calcola_metriche(y[j:j+2], record["previsioni"][j:j+2])
                                             for j in range(0, len(y), 2)]
                # Riproduce le dimensionalità storiche senza creare matrici giganti.
                if nome == "riduzione_multicollinearita_numerica":
                    record["feature_fold"] = [3554, 3554, 3554, 3554, 3555]
                elif nome == "selezione_feature_categoriche":
                    record["feature_fold"] = [3544, 3544, 3544, 3544, 3545]
                    record["colonne_eliminate_fold"] = [1] * 5
                else:
                    record["feature_fold"] = [10, 11, 12, 13, 14]
                if "eliminate_fold" in record:
                    record["eliminate_fold"] = [1, 2, 3, 4, 5]
                    record["densita_fold"] = [0.1, 0.2, 0.3, 0.4, 0.5]
                for j, k in enumerate(k for k in record if k.startswith("tempo_")):
                    record[k] = (i + 1) * (j + 0.1)
            gruppi = {"bassi": y < 1000, "alti": y >= 1000, "tutti": y >= 0}
            extra = (gruppi,) if combinata else ()
            prima = firma([r, y, extra, getattr(m, "RIFERIMENTO", {})])
            riepilogo = f(r, y, *extra)
            if firma([r, y, extra, getattr(m, "RIFERIMENTO", {})]) != prima:
                raise AssertionError(f"Input modificati: {nome}")
            risultati_test.append(firma(riepilogo))
            # Verifica dei controlli sulla copertura, finitezza e dimensionalita'.
            for errore in ("copertura", "duplicata", "nan", "inf"):
                invalido = copy.deepcopy(r)
                primo = next(iter(invalido.values()))
                if errore in ("copertura", "duplicata"):
                    primo["validazioni"][0] = 0 if errore == "copertura" else 2
                else:
                    primo["previsioni"][0] = float(errore)
                risultati_test.append(verifica_rifiuto(f, invalido, y, *extra))
            if nome in ("riduzione_multicollinearita_numerica", "selezione_feature_categoriche"):
                invalido = copy.deepcopy(r)
                next(iter(invalido.values()))["feature_fold"][0] += 10
                risultati_test.append(verifica_rifiuto(f, invalido, y, *extra))
            if combinata:
                risultati_test.append(verifica_rifiuto(f, r, y, {"vuoto": y < 0}))
        esiti[f"{nome}.calcola_riepilogo"] = risultati_test

        # 3. Confronta le immagini generate, non soltanto i parametri grafici.
        for grafico in ("grafico_prestazioni", "grafico_tempi"):
            if not hasattr(m, grafico):
                continue
            funzione = getattr(m, grafico)
            with tempfile.TemporaryDirectory() as nome_tmp:
                tmp = Path(nome_tmp)
                arg = tmp if nome in ("confronto_mmr", "selezione_combinata") else tmp / "grafico.png"
                # Il riferimento MMR diretto ha costo computazionale zero.
                if nome == "confronto_mmr":
                    riepilogo["BL"]["tempo_equivalente"] = 0.0
                prima = firma(riepilogo)
                funzione(riepilogo, arg)
                immagini = list(tmp.glob("*.png"))
                if len(immagini) != 1 or plt.get_fignums() or firma(riepilogo) != prima:
                    raise AssertionError(f"Produzione grafica non valida: {nome}.{grafico}")
                esiti[f"{nome}.{grafico}"] = [str(inspect.signature(funzione)), immagini[0].name,
                    hashlib.sha256(immagini[0].read_bytes()).hexdigest()]
    destinazione.write_text(json.dumps(esiti, ensure_ascii=False), encoding="utf-8")


# 4. Esegue le versioni in due processi separati e copie temporanee.
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--riferimento", type=Path, help="ZIP del refactoring A-B")
    parser.add_argument("--radice", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--firme", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.radice is not None:
        misura(args.radice, args.firme)
        return
    if args.riferimento is None:
        parser.error("Serve --riferimento con lo ZIP A-B")
    if not __debug__:
        raise RuntimeError("Eseguire i test senza python -O")
    with tempfile.TemporaryDirectory() as nome:
        tmp = Path(nome)
        precedente = tmp / "precedente"
        precedente.mkdir()
        with ZipFile(args.riferimento) as z:
            for percorso in z.namelist():
                p = PurePosixPath(percorso)
                if p.suffix != ".py":
                    continue
                if p.is_absolute() or ".." in p.parts or "\\" in percorso or ":" in percorso:
                    raise ValueError(f"Percorso non valido nello ZIP: {percorso}")
                z.extract(percorso, precedente)
        candidato = tmp / "candidato"
        sorgente = Path(__file__).resolve().parents[1]
        for cartella in ("analisi", "feature_engineering", "modelli"):
            shutil.copytree(sorgente / cartella, candidato / cartella,
                            ignore=shutil.ignore_patterns("__pycache__"))
        firme = []
        env = dict(os.environ, MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1",
                   MPLCONFIGDIR=str(tmp / "matplotlib"))
        for i, root in enumerate((precedente, candidato)):
            path = tmp / f"firme_{i}.json"
            subprocess.run([sys.executable, __file__, "--radice", str(root), "--firme", str(path)],
                           check=True, env=env)
            firme.append(json.loads(path.read_text(encoding="utf-8")))
        if firme[0].keys() != firme[1].keys() or len(firme[0]) != 16:
            raise AssertionError("Numero o nomi delle funzioni confrontate diversi")
        for chiave in firme[0]:
            if firme[0][chiave] != firme[1][chiave]:
                raise AssertionError(f"Differenza: {chiave}")
            print(f"OK {chiave}", flush=True)
        print("OK: 6 riepiloghi OOF e 10 grafici equivalenti. Nessun fit.")


if __name__ == "__main__":
    main()

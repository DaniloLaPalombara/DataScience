"""Confronta dieci cicli sperimentali B-C/D su dati sintetici, con fit reali piccoli."""
import argparse
import contextlib
import hashlib
import importlib
import io
import itertools
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from test_refactoring_bc import firma


# 1. Dati sintetici: cinque fold reali, VIN ripetuti e categorie rare.
def dati_sintetici(codifica):
    import numpy as np
    n = 1000
    i = np.arange(n)
    k = i % 20
    numeriche = np.column_stack([
        2000 + i % 15, 20000. + (i * 137) % 100000,
        1. + (i % 41) / 10., np.full(n, 2015.)
    ])
    numeriche[k == 5, 1] = 1
    numeriche[k == 6, 1] = 999999
    numeriche[(k == 7) | (k == 9), 1] = np.nan
    numeriche[(k == 8) | (k == 9), 2] = np.nan
    categorie = {}
    for j, nome in enumerate(codifica.VARIABILI_CATEGORICHE):
        valori = np.empty(n, dtype=object)
        for h in range(n):
            # Due categorie frequenti, una rara per vendita e tre blocchi
            # con mancanti: AB elimina sei riferimenti e tre colonne nulle.
            valori[h] = (f"{nome}-raro-{h}" if k[h] == 2 else
                         None if k[h] == 3 and j < 3 else f"{nome}-{k[h] % 2}")
        categorie[nome] = valori
    X = codifica.prepara_matrice(numeriche, categorie)
    y = 1000. + i * 17 + 100 * (i % 7)
    vin = np.asarray([f"VIN{v:04d}" for v in i // 20])
    mmr = y + 200 * ((i % 5) - 2)
    return numeriche, X, y, vin, mmr


# 2. Traccia input, parametri, ordine e previsioni delle regressioni vere.
def firma_matrice(matrice):
    if hasattr(matrice, "indptr"):
        return [matrice.format, list(matrice.shape),
                [(nome, getattr(matrice, nome).dtype.str,
                  hashlib.sha256(getattr(matrice, nome).tobytes()).hexdigest())
                 for nome in ("indptr", "indices", "data")]]
    return firma(matrice)


class ModelloTracciato:
    """Delega al regressore originale; la traccia non modifica il modello."""
    def __init__(self, modello, traccia):
        self.modello = modello
        self.traccia = traccia

    def fit(self, X, y):
        stimatore = self.modello.steps[-1][1] if hasattr(self.modello, "steps") else self.modello
        self.traccia.append(["fit", type(stimatore).__name__, firma(stimatore.get_params(deep=False)),
                             firma_matrice(X), firma(y)])
        self.modello.fit(X, y)
        return self

    def predict(self, X):
        previsione = self.modello.predict(X)
        self.traccia.append(["predict", firma_matrice(X), firma(previsione)])
        return previsione

    def __getattr__(self, nome):
        return getattr(self.modello, nome)


def verifica_rifiuto(esegui, traccia):
    """La contaminazione per VIN deve essere bloccata prima di qualsiasi fit."""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            esegui()
    except AssertionError:
        if traccia:
            raise AssertionError("VIN condiviso: il fit è già stato chiamato")
        return "AssertionError"
    raise AssertionError("VIN condiviso non rifiutato")


# 3. Esegue tutte le strategie originali su ciascuno dei cinque fold sintetici.
def misura(radice, destinazione):
    for cartella in ("analisi", "feature_engineering", "modelli"):
        sys.path.insert(0, str(radice / cartella))
    import numpy as np
    nomi = ("gestione_percorrenze", "gestione_mancanti", "nuove_feature",
            "codifica_categoriche", "riduzione_multicollinearita_numerica",
            "riduzione_multicollinearita_categorica", "selezione_feature_numeriche",
            "selezione_feature_categoriche", "selezione_combinata", "confronto_mmr")
    moduli = {nome: importlib.import_module(nome) for nome in nomi}
    codifica = moduli["codifica_categoriche"]
    raw, X, y, vin, mmr = dati_sintetici(codifica)
    X_base = X[:, :6].astype(float)
    fold_vin = moduli["gestione_percorrenze"].fold_vin
    fold = list(fold_vin(X, y, vin))
    assert len(fold) == 5
    assert all(len(tr) == 800 and len(va) == 200 for tr, va in fold)
    assert all(not set(vin[tr]).intersection(vin[va]) for tr, va in fold)
    # Adatta esclusivamente i riferimenti dimensionali storici alla taglia del
    # dataset sintetico, senza modificare alcuna soglia/iperparametro del codice.
    for nome, dimensione in (("riduzione_multicollinearita_categorica", 32),
                             ("selezione_feature_numeriche", 23),
                             ("selezione_feature_categoriche", 23)):
        moduli[nome].RIFERIMENTO["feature_medie"] = dimensione
    esiti = {}
    # Controlla che l'intero input sia invariato dopo ogni esperimento.
    firma_input = lambda: (repr(X.tolist()), firma(raw), firma(X_base), firma(y), firma(vin), firma(mmr))
    prima = firma_input()
    for nome, m in moduli.items():
        # Cronometro deterministico: verifica il numero/ordine delle chiamate e
        # l'attribuzione dei tempi, NON misura le prestazioni del computer.
        contatore = itertools.count()
        for modulo in moduli.values():
            if hasattr(modulo, "perf_counter"):
                modulo.perf_counter = lambda: next(contatore) * 0.125
        traccia = []
        fabbrica = ("crea_modello" if nome in nomi[:2] else
                    "crea_pipeline" if nome == "nuove_feature" else "LinearRegression")
        originale = getattr(m, fabbrica)
        setattr(m, fabbrica, lambda *a, **k: ModelloTracciato(originale(*a, **k), traccia))
        # Conserva i veri costruttori del preprocessing e i veri split GroupKFold.
        if nome == "gestione_percorrenze":
            strategie = ("A", "B", "C")
            esegui = lambda f: [m.valuta_strategia(raw[:, :3], y, vin, f, s) for s in strategie]
        elif nome == "gestione_mancanti":
            strategie = m.STRATEGIE
            gruppi = m.individua_gruppi(raw[:, :3])
            esegui = lambda f: [m.valuta_strategia(raw[:, :3], y, vin, f, gruppi, s) for s in strategie]
        elif nome == "nuove_feature":
            strategie = m.STRATEGIE
            esegui = lambda f: [m.valuta_strategia(X_base, y, vin, f, s) for s in strategie]
        elif nome == "codifica_categoriche":
            strategie = m.STRATEGIE
            esegui = lambda f: [m.valuta_strategia(X, y, vin, f, s, 5) for s in strategie]
        else:
            strategie = (m.CONFIGURAZIONI if nome == "confronto_mmr" else
                         m.STRATEGIE if nome == "selezione_combinata" else m.NUOVE_STRATEGIE)
            # Il confronto MMR contiene anche il benchmark BL senza fit.
            esegui = lambda f: m.valuta_strategie(X, y, vin, mmr) if nome == "confronto_mmr" else m.valuta_strategie(X, y, vin)
        testo = io.StringIO()
        with contextlib.redirect_stdout(testo):
            risultato = esegui(fold)
        assert firma_input() == prima, f"Input modificati: {nome}"
        n_fit = sum(r[0] == "fit" for r in traccia)
        n_predict = sum(r[0] == "predict" for r in traccia)
        attesi = 5 * (len(strategie) - (nome == "confronto_mmr"))
        assert n_fit == n_predict == attesi, f"Numero fit/predict inatteso: {nome}"
        if nome not in nomi[:4]:
            record = risultato[0] if isinstance(risultato, tuple) else risultato
            assert all((r["validazioni"] == 1).all() for r in record.values())
            assert all(np.isfinite(r["previsioni"]).all() for r in record.values())
        esiti[nome] = {"risultato": firma(risultato), "traccia": traccia.copy(),
                       "terminale": testo.getvalue(), "clock": next(contatore), "fit": n_fit}
        # Introduce uno stesso VIN in train e validation; deve fallire prima del fit.
        traccia.clear()
        tr, va = fold[0]
        fold_errato = [(np.r_[tr, va[0]], va)]
        if nome in nomi[:4]:
            esiti[nome]["vin_errato"] = verifica_rifiuto(lambda: esegui(fold_errato), traccia)
        else:
            genera_originale = m.fold_vin
            m.fold_vin = lambda *a: iter(fold_errato)
            try:
                esiti[nome]["vin_errato"] = verifica_rifiuto(lambda: esegui(fold_errato), traccia)
            finally:
                m.fold_vin = genera_originale
        setattr(m, fabbrica, originale)
    destinazione.write_text(json.dumps(esiti, ensure_ascii=False), encoding="utf-8")


# 4. Avvia le due versioni in processi isolati, usando soltanto copie dei sorgenti.
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--riferimento", type=Path, help="ZIP B-C già verificato")
    parser.add_argument("--radice", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--firme", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Eseguire senza python -O")
    if args.radice is not None:
        misura(args.radice, args.firme)
        return
    if args.riferimento is None:
        parser.error("Serve --riferimento con lo ZIP B-C")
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
        # Un solo thread BLAS nei due processi di test per limitare differenze
        # numeriche non deterministiche. Non cambia la configurazione del progetto.
        env = dict(os.environ, MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1",
                   MPLCONFIGDIR=str(tmp / "matplotlib"), OMP_NUM_THREADS="1",
                   OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", BLIS_NUM_THREADS="1")
        firme = []
        for i, radice in enumerate((precedente, candidato)):
            path = tmp / f"firme_{i}.json"
            subprocess.run([sys.executable, __file__, "--radice", str(radice), "--firme", str(path)],
                           check=True, env=env)
            firme.append(json.loads(path.read_text(encoding="utf-8")))
        if firme[0].keys() != firme[1].keys() or len(firme[0]) != 10:
            raise AssertionError("Numero o nomi dei cicli confrontati diversi")
        fit = 0
        for nome, esito in firme[0].items():
            for campo, valore in esito.items():
                if valore != firme[1][nome][campo]:
                    raise AssertionError(f"Differenza: {nome}.{campo}")
            fit += esito["fit"]
            print(f"OK {nome}: {esito['fit']} fit/predict sintetici e controllo VIN", flush=True)
        print(f"OK: 10 cicli equivalenti, {fit} fit sintetici per versione. Nessun fit storico.")


if __name__ == "__main__":
    main()

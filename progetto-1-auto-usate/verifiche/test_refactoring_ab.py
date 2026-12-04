"""Confronto sintetico tra Blocco 2 e refactoring A/B, senza addestramenti."""
import argparse
import contextlib
import hashlib
import importlib
import inspect
import io
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import shutil
import sys
import tempfile
from zipfile import ZipFile


# 1. Impronte dei valori, comprese forma, dtype e ordine dei byte.
def firma_array(a):
    return [a.dtype.str, list(a.shape), hashlib.sha256(a.tobytes()).hexdigest()]


def firma_csr(m):
    return [m.format, list(m.shape), *[firma_array(getattr(m, k))
                                    for k in ("indptr", "indices", "data")]]


def firma_record(r):
    # La sequenza delle coppie conserva anche l'ordine dei campi del dizionario.
    return [[k, firma_array(v) if hasattr(v, "dtype") else v] for k, v in r.items()]


def esito(funzione, *args):
    try:
        return ["ok", funzione(*args)]
    except Exception as errore:
        return ["errore", type(errore).__name__, str(errore)]


# 2. Verifica delle funzioni effettivamente esposte dagli script.
def misura(radice, destinazione):
    for cartella in ("analisi", "feature_engineering", "modelli"):
        sys.path.insert(0, str(radice / cartella))
    import numpy as np
    from scipy.sparse import csr_matrix, csc_matrix
    import matplotlib.pyplot as plt

    esiti = {}

    def registra(modulo, nome, valori):
        f = getattr(importlib.import_module(modulo), nome)
        esiti[f"{modulo}.{nome}"] = [str(inspect.signature(f)), valori(f)]

    # analisi_anno è uno script storico con esecuzione al momento dell'import.
    # Si usa un CSV sintetico solo nella copia temporanea, non nel progetto.
    (radice / "dati").mkdir(exist_ok=True)
    (radice / "dati" / "vendite_filtrate.csv").write_text(
        "year,sellingprice\n2010,1000\n2012,1500\n2012,2000\n,400\n0,500\n",
        encoding="utf-8"
    )
    with contextlib.redirect_stdout(io.StringIO()) as buf:
        importlib.import_module("analisi_anno")
    esiti["analisi_anno.script"] = [
        buf.getvalue().replace(str(radice), "<RADICE>"),
        *[hashlib.sha256((radice / "risultati" / nome).read_bytes()).hexdigest()
          for nome in ("distribuzione_anni.png", "prezzo_mediano_per_anno.png")]
    ]

    # Formattazione: arrotondamento, segno, migliaia, zero e firma originale.
    moduli = ("analisi_anno", "analisi_carrozzerie", "analisi_condition",
              "analisi_correlazioni", "analisi_geografica", "analisi_marche",
              "analisi_multivariata", "analisi_trasmissione", "mappe_geografiche",
              "gestione_percorrenze")
    numeri = (0, 1000, -1234.5, 1234567.89, 2.5, 3.5, float("nan"), float("inf"))
    for modulo in moduli:
        registra(modulo, "formato_migliaia", lambda f: [
            [esito(f, n, None), esito(f, n)] for n in numeri])
    registra("analisi_prezzi", "intero_it", lambda f: [esito(f, n) for n in numeri])

    for modulo, nome in (("analisi_geografica", "normalizza_stato"),
                         ("analisi_marche", "normalizza_nome"),
                         ("analisi_carrozzerie", "normalizza_nome"),
                         ("analisi_trasmissione", "normalizza_nome")):
        registra(modulo, nome, lambda f: [f(s) for s in (
            "", "  ", "  New   York ", "SUV\t4WD", "ÉDITION\nSPÉCIALE", "CA")])
    for modulo in ("analisi_geografica", "analisi_trasmissione"):
        registra(modulo, "calcola_statistiche", lambda f: [esito(f, p) for p in (
            [100], [100, 200], [1, 4, 5, 9], [10, 10, 20, 100], [])])

    # Grafici: confronto byte per byte dei PNG sulla stessa macchina.
    with tempfile.TemporaryDirectory() as nome_tmp:
        tmp = Path(nome_tmp)
        def grafico_barre(f):
            path = tmp / "barre.png"
            f(["A", "B", "C"], [1500, 1000, 50], "Titolo", "Prezzo", "Nota", path)
            return [hashlib.sha256(path.read_bytes()).hexdigest(), plt.get_fignums()]
        for modulo, nome in (("analisi_marche", "crea_grafico"),
                             ("analisi_carrozzerie", "crea_grafico_barre")):
            registra(modulo, nome, grafico_barre)
        def grafico_esperimento(f):
            path = tmp / "esperimento.png"
            fig, ax = plt.subplots()
            ax.plot([1, 2, 3], [4, 3, 5])
            f(fig, path, "Nota metodologica")
            return [hashlib.sha256(path.read_bytes()).hexdigest(), plt.get_fignums()]
        for modulo in ("riduzione_multicollinearita_categorica", "selezione_feature_numeriche"):
            registra(modulo, "salva_grafico", grafico_esperimento)

    # Strutture OOF: chiavi, ordine, NaN, dtype dei contatori e indipendenza.
    moduli = ("riduzione_multicollinearita_numerica", "selezione_combinata",
              "selezione_feature_categoriche", "verifica_stabilita_numerica",
              "riduzione_multicollinearita_categorica", "confronto_mmr",
              "selezione_feature_numeriche")
    def inizializzazione(f):
        campioni = []
        for numero in (0, 4):
            r = f(numero)
            campioni.append([[k, firma_record(v)] for k, v in r.items()])
        r = f(4)
        ids = [id(v) for record in r.values() for v in record.values()
               if isinstance(v, (list, np.ndarray))]
        if len(set(ids)) != len(ids):
            raise AssertionError("Array o liste condivisi tra strategie")
        return campioni
    for modulo in moduli:
        registra(modulo, "inizializza_risultati", inizializzazione)

    # CSR: matrici sparse con zeri espliciti, colonne fuori ordine e slicing.
    numeriche = csr_matrix((np.array([0., 2., -3., 1., 5., 8.]),
                            [7, 0, 3, 2, 1, 6], [0, 2, 4, 6]), shape=(3, 8))
    categoriche = csr_matrix((np.array([1., 0., 1., 2., 3., 1.]),
                              [4, 0, 2, 4, 1, 3], [0, 2, 4, 6]), shape=(3, 5))
    selezioni = {
        "selezione_combinata": (([7, 0, 3], [4, 1, 0]), ([], []), ([0], [])),
        "selezione_feature_categoriche": (([4, 1, 0],), ([],)),
        "riduzione_multicollinearita_categorica": (([4, 1, 0],), ([],)),
        "selezione_feature_numeriche": ((0,), (7,), (3,)),
    }
    for modulo, casi in selezioni.items():
        def confronta_matrici(f):
            firme = []
            for n, c in ((numeriche, categoriche), (csc_matrix(numeriche), csc_matrix(categoriche)),
                         (numeriche.astype(np.float32), categoriche.astype(np.float32))):
                prima = [firma_array(n.data), firma_array(c.data)]
                for caso in casi:
                    firme.append(firma_csr(f(n, c, *caso)))
                if prima != [firma_array(n.data), firma_array(c.data)]:
                    raise AssertionError("Input modificato")
            return firme
        registra(modulo, "costruisci_matrice", confronta_matrici)

    # Tabelle MAE: gli script mantengono le rispettive strategie e i fold.
    for modulo in ("selezione_feature_numeriche", "selezione_feature_categoriche"):
        m = importlib.import_module(modulo)
        r = {s: {"metriche_fold": [{"mae": 10.1+i+j/100} for j in range(m.NUMERO_FOLD)]}
             for i, s in enumerate(m.NUOVE_STRATEGIE)}
        def tabella(f):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                f(r)
            return buf.getvalue()
        registra(modulo, "mostra_metriche_fold", tabella)
    destinazione.write_text(json.dumps(esiti, ensure_ascii=False), encoding="utf-8")


# 3. Confronto in processi distinti, per non confondere moduli e variabili globali.
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--riferimento", type=Path, help="ZIP originale del Blocco 2")
    parser.add_argument("--radice", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--firme", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.radice is not None:
        misura(args.radice, args.firme)
        return
    if args.riferimento is None:
        parser.error("Serve --riferimento con lo ZIP del Blocco 2")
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
        versioni = (precedente, candidato)
        firme = []
        for i, root in enumerate(versioni):
            path = tmp / f"firme_{i}.json"
            env = dict(os.environ, MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1",
                       MPLCONFIGDIR=str(tmp / "matplotlib"))
            subprocess.run([sys.executable, __file__, "--radice", str(root), "--firme", str(path)],
                           check=True, env=env)
            firme.append(json.loads(path.read_text(encoding="utf-8")))
        if firme[0].keys() != firme[1].keys():
            raise AssertionError("Funzioni confrontate diverse")
        # Il testo degli errori di firma include il nome interno della funzione:
        # gli alias di import lo possono cambiare, senza modificare il tipo di errore.
        for chiave in firme[0]:
            a, b = firme[0][chiave], firme[1][chiave]
            if ".formato_migliaia" in chiave:
                for valori in (a[1], b[1]):
                    for coppia in valori:
                        for esito_singolo in coppia:
                            if esito_singolo[0] == "errore" and esito_singolo[1] == "TypeError":
                                del esito_singolo[2:]
            if a != b:
                raise AssertionError(f"Differenza: {chiave}")
            print(f"OK {chiave}", flush=True)
        print(f"OK: {len(firme[0])-1} funzioni e uno script equivalenti sui casi sintetici. Nessun fit.")


if __name__ == "__main__":
    main()

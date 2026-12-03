
import csv
import hashlib
import json

from time import perf_counter

import matplotlib.pyplot as plt
import numpy as np
import sklearn
import scipy

from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold


# =========================================================
# 1. IMPORTAZIONE DEI MODULI CONDIVISI
# =========================================================

from preprocessing import (
    CARTELLA_PROGETTO,
    NUMERO_FOLD,
    carica_training,
    prepara_configurazioni
)

from valutazione import (
    calcola_metriche,
    salva_csv
)


# =========================================================
# 2. CONFIGURAZIONE DELL'ESPERIMENTO
# =========================================================

# Valori da confrontare su scala logaritmica.
ALPHA = [0.01, 0.1, 1.0, 10.0, 100.0, 1000.0]

# Mantiene le impostazioni del precedente esperimento.
SOLVER = "lsqr"
TOLLERANZA = 1e-6
MAX_ITER = 10000

CONFIGURAZIONI = ["AY", "BO"]

CARTELLA_RISULTATI = (
    CARTELLA_PROGETTO / "risultati"
)

# Conserva le previsioni intermedie per permettere
# la ripresa degli esperimenti interrotti.
CARTELLA_CHECKPOINT = (
    CARTELLA_RISULTATI
    / "checkpoint_ridge"
)

# Colori coerenti con i grafici precedenti.
COLORI = {
    "AY": "#2563EB",
    "BO": "#16A34A"
}


# =========================================================
# 3. IDENTIFICAZIONE DELL'ESPERIMENTO
# =========================================================

def calcola_hash_file(percorso):
    """Calcola un'impronta SHA-256 del file."""

    impronta = hashlib.sha256()

    with percorso.open("rb") as file:

        for blocco in iter(
            lambda: file.read(1024 * 1024),
            b""
        ):

            impronta.update(blocco)

    return impronta.hexdigest()


def verifica_manifest():
    """Impedisce il riutilizzo di checkpoint incompatibili."""

    CARTELLA_CHECKPOINT.mkdir(
        parents=True,
        exist_ok=True
    )

    # Identifica il dataset e la versione del codice
    # utilizzati durante gli addestramenti.
    file_da_verificare = [

        CARTELLA_PROGETTO
        / "dati"
        / "vendite_filtrate.csv",

        *sorted(
            (CARTELLA_PROGETTO / "modelli")
            .glob("*.py")
        ),

        *sorted(
            (CARTELLA_PROGETTO / "feature_engineering")
            .glob("*.py")
        )
    ]

    manifest = {

        "alpha": ALPHA,

        "solver": SOLVER,

        "tol": TOLLERANZA,

        "max_iter": MAX_ITER,

        "numero_fold": NUMERO_FOLD,

        "configurazioni": CONFIGURAZIONI,

        "numpy": np.__version__,

        "scipy": scipy.__version__,

        "sklearn": sklearn.__version__,

        "file": {
            str(p.relative_to(CARTELLA_PROGETTO)):
                calcola_hash_file(p)
            for p in file_da_verificare
        }
    }

    percorso = (
        CARTELLA_CHECKPOINT / "manifest.json"
    )

    if percorso.exists():

        precedente = json.loads(
            percorso.read_text(encoding="utf-8")
        )

        if precedente != manifest:

            raise RuntimeError(
                "Checkpoint incompatibili con i dati "
                "o con il codice attuale. Conservare "
                "la vecchia cartella checkpoint_ridge "
                "prima di iniziare un nuovo esperimento."
            )

    else:

        percorso.write_text(
            json.dumps(
                manifest,
                indent=4,
                ensure_ascii=False
            ),
            encoding="utf-8"
        )


# =========================================================
# 4. RECUPERO DEL RIFERIMENTO ALPHA = 1
# =========================================================

def leggi_csv(nome):
    """Legge un CSV generato negli esperimenti precedenti."""

    with (
        CARTELLA_RISULTATI / nome
    ).open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        return list(csv.DictReader(file))


def converti_metriche(riga):
    """Converte le metriche testuali in valori numerici."""

    risultato = {}

    for chiave, valore in riga.items():

        if chiave in (
            "modello",
            "configurazione"
        ):

            continue

        risultato[chiave] = float(valore)

    return risultato


def carica_riferimenti():
    """Recupera Ridge con alpha=1 senza riaddestrarla."""

    aggregate = leggi_csv(
        "risultati_regressione_ridge.csv"
    )

    fold = leggi_csv(
        "fold_regressione_ridge.csv"
    )

    assert len(aggregate) == 2

    assert len(fold) == 10

    riferimenti = {}
    riferimenti_fold = {}

    for riga in aggregate:

        assert riga["modello"] == "Ridge Regression"

        configurazione = riga["configurazione"]

        chiave = (configurazione, 1.0)

        assert chiave not in riferimenti

        riferimenti[chiave] = {
            "configurazione": configurazione,
            "alpha": 1.0,
            **converti_metriche(riga),
            "origine": "esperimento precedente"
        }

    for riga in fold:

        assert riga["modello"] == "Ridge Regression"

        chiave = (
            riga["configurazione"],
            int(riga["fold"])
        )

        assert chiave not in riferimenti_fold

        riferimenti_fold[chiave] = riga

    assert set(riferimenti) == {
        (c, 1.0)
        for c in CONFIGURAZIONI
    }

    assert set(riferimenti_fold) == {
        (c, f)
        for c in CONFIGURAZIONI
        for f in range(1, NUMERO_FOLD + 1)
    }

    return riferimenti, riferimenti_fold


# =========================================================
# 5. GESTIONE DEI CHECKPOINT
# =========================================================

def percorso_checkpoint(configurazione, alpha, fold):
    """Identifica un singolo addestramento."""

    return CARTELLA_CHECKPOINT / (
        f"{configurazione}_alpha_{alpha:g}"
        f"_fold_{fold}.npz"
    )


def salva_checkpoint(percorso, **contenuto):
    """Salva i risultati con sostituzione atomica."""

    # Scrive prima un file temporaneo.
    temporaneo = percorso.with_suffix(".tmp")

    with temporaneo.open("wb") as file:

        np.savez_compressed(
            file,
            **contenuto
        )

    # Sostituisce il checkpoint soltanto dopo
    # il completamento della scrittura.
    temporaneo.replace(percorso)


def leggi_checkpoint(percorso, indici_attesi):
    """Recupera e verifica un addestramento completato."""

    with np.load(
        percorso,
        allow_pickle=False
    ) as archivio:

        dati = {
            chiave: archivio[chiave]
            for chiave in archivio.files
        }

    # Verifica l'allineamento delle osservazioni.
    assert np.array_equal(
        dati["indici_val"],
        indici_attesi
    )

    assert len(dati["previsioni"]) == len(
        indici_attesi
    )

    assert np.isfinite(
        dati["previsioni"]
    ).all()

    return dati


# =========================================================
# 6. ADDESTRAMENTO DI RIDGE
# =========================================================

def addestra_ridge(
    alpha,
    matrici,
    y_train,
    indici_val
):
    """Addestra Ridge e restituisce il risultato del fold."""

    modello = Ridge(
        alpha=alpha,
        solver=SOLVER,
        fit_intercept=True,
        tol=TOLLERANZA,
        max_iter=MAX_ITER
    )

    inizio = perf_counter()

    modello.fit(
        matrici["train"],
        y_train
    )

    tempo_addestramento = (
        perf_counter() - inizio
    )

    inizio = perf_counter()

    previsioni = modello.predict(
        matrici["val"]
    )

    tempo_previsione = (
        perf_counter() - inizio
    )

    # Registra il numero effettivo di iterazioni
    # eseguite dal solutore LSQR.
    iterazioni = int(
        np.asarray(modello.n_iter_).max()
    )

    assert np.isfinite(previsioni).all()

    return {

        "indici_val": indici_val,

        "previsioni": previsioni,

        "numero_feature":
            matrici["numero_feature"],

        "tempo_preprocessing":
            matrici["tempo_preprocessing"],

        "tempo_addestramento":
            tempo_addestramento,

        "tempo_previsione":
            tempo_previsione,

        "iterazioni": iterazioni,

        # Registra la norma L2 dei coefficienti
        # per valutare l'effetto della penalizzazione.
        "norma_coefficienti": float(
            np.linalg.norm(modello.coef_)
        )
    }


# =========================================================
# 7. CROSS-VALIDATION CON CHECKPOINT
# =========================================================

def esegui_esperimento(dati):
    """Valuta i valori di alpha non ancora sperimentati."""

    X = dati["X"]
    y = dati["y"]
    vin = dati["vin"]
    mmr = dati["mmr"]

    validazione = GroupKFold(
        n_splits=NUMERO_FOLD
    )

    risultati = {}

    for configurazione in CONFIGURAZIONI:

        for alpha in ALPHA:

            # Alpha=1 viene recuperato dai CSV storici.
            if alpha == 1.0:
                continue

            risultati[(configurazione, alpha)] = {
                "previsioni": np.full(
                    len(y),
                    np.nan
                ),
                "copertura": np.zeros(
                    len(y),
                    dtype=np.uint8
                ),
                "fold": []
            }

    completati = 0

    totale = (
        len(risultati) * NUMERO_FOLD
    )

    for numero_fold, (
        indici_train,
        indici_val
    ) in enumerate(
        validazione.split(X, y, groups=vin),
        start=1
    ):

        print("\n" + "=" * 85)

        print(
            f"FOLD {numero_fold} DI {NUMERO_FOLD}"
        )

        print("=" * 85)

        assert not set(
            vin[indici_train]
        ).intersection(
            vin[indici_val]
        )

        assert len(indici_train) == 357624

        assert len(indici_val) == 89406

        # Verifica se esistono addestramenti mancanti.
        mancanti = [

            (configurazione, alpha)

            for configurazione, alpha in risultati

            if not percorso_checkpoint(
                configurazione,
                alpha,
                numero_fold
            ).exists()
        ]

        matrici = None

        # Evita di ripetere il preprocessing
        # quando tutto il fold e' gia' disponibile.
        if mancanti:

            matrici = prepara_configurazioni(
                X[indici_train],
                X[indici_val],
                mmr[indici_train],
                mmr[indici_val]
            )

        for configurazione, alpha in risultati:

            chiave = (
                configurazione,
                alpha
            )

            percorso = percorso_checkpoint(
                configurazione,
                alpha,
                numero_fold
            )

            if percorso.exists():

                risultato = leggi_checkpoint(
                    percorso,
                    indici_val
                )

                origine = "checkpoint"

            else:

                risultato = addestra_ridge(
                    alpha,
                    matrici[configurazione],
                    y[indici_train],
                    indici_val
                )

                # Salva immediatamente il modello
                # valutato, prima di passare al successivo.
                salva_checkpoint(
                    percorso,
                    **risultato
                )

                origine = "nuovo addestramento"

            previsioni = risultato["previsioni"]

            metriche = calcola_metriche(
                y[indici_val],
                previsioni
            )

            assert (
                risultati[chiave]["copertura"][
                    indici_val
                ] == 0
            ).all()

            risultati[chiave]["previsioni"][
                indici_val
            ] = previsioni

            risultati[chiave]["copertura"][
                indici_val
            ] += 1

            tempo_preprocessing = float(
                risultato["tempo_preprocessing"]
            )

            tempo_addestramento = float(
                risultato["tempo_addestramento"]
            )

            tempo_previsione = float(
                risultato["tempo_previsione"]
            )

            risultati[chiave]["fold"].append({

                "fold": numero_fold,

                "numero_training":
                    len(indici_train),

                "numero_validazione":
                    len(indici_val),

                "numero_feature": int(
                    risultato["numero_feature"]
                ),

                **metriche,

                "tempo_preprocessing":
                    tempo_preprocessing,

                "tempo_addestramento":
                    tempo_addestramento,

                "tempo_previsione":
                    tempo_previsione,

                "tempo_totale": (
                    tempo_preprocessing
                    + tempo_addestramento
                    + tempo_previsione
                ),

                "iterazioni": int(
                    risultato["iterazioni"]
                ),

                "norma_coefficienti": float(
                    risultato["norma_coefficienti"]
                )
            })

            completati += 1

            print(
                f"\n[{completati}/{totale}] "
                f"{configurazione} - "
                f"alpha={alpha:g}"
            )

            print(f"Origine: {origine}")

            print(
                f"MAE: {metriche['mae']:.2f} USD"
            )

            print(
                f"RMSE: {metriche['rmse']:.2f} USD"
            )

            print(
                f"Iterazioni: "
                f"{int(risultato['iterazioni'])}"
            )

            print(
                f"Tempo fit: "
                f"{tempo_addestramento:.2f} s"
            )

            print("Checkpoint disponibile.")

        del matrici

    return risultati


# =========================================================
# 8. CALCOLO DELLE METRICHE AGGREGATE
# =========================================================

def aggrega_risultati(
    risultati,
    y,
    riferimenti
):
    """Calcola le metriche OOF complessive."""

    riepilogo = dict(riferimenti)

    for (
        configurazione,
        alpha
    ), risultato in risultati.items():

        assert (
            risultato["copertura"] == 1
        ).all()

        assert len(
            risultato["fold"]
        ) == NUMERO_FOLD

        metriche = calcola_metriche(
            y,
            risultato["previsioni"]
        )

        fold = risultato["fold"]

        riepilogo[(configurazione, alpha)] = {

            "configurazione": configurazione,

            "alpha": alpha,

            **metriche,

            "deviazione_mae": float(
                np.std([
                    r["mae"] for r in fold
                ])
            ),

            "feature_medie": float(
                np.mean([
                    r["numero_feature"]
                    for r in fold
                ])
            ),

            **{
                nome: sum(
                    r[nome] for r in fold
                )

                for nome in [
                    "tempo_preprocessing",
                    "tempo_addestramento",
                    "tempo_previsione",
                    "tempo_totale"
                ]
            },

            "origine": "nuovo esperimento"
        }

    assert len(riepilogo) == 12

    return riepilogo


# =========================================================
# 9. SALVATAGGIO DEI CSV
# =========================================================

def salva_risultati(
    riepilogo,
    risultati,
    riferimenti_fold
):
    """Salva le metriche aggregate e i singoli fold."""

    righe = []

    for configurazione in CONFIGURAZIONI:

        for alpha in ALPHA:

            riga = dict(
                riepilogo[(configurazione, alpha)]
            )

            righe.append(riga)

    # Ordina le colonne in modo uniforme.
    colonne = list(righe[0])

    righe = [
        {
            c: riga.get(c, "")
            for c in colonne
        }
        for riga in righe
    ]

    salva_csv(
        CARTELLA_RISULTATI
        / "risultati_ottimizzazione_ridge.csv",
        righe
    )

    righe_fold = []

    for configurazione in CONFIGURAZIONI:

        for alpha in ALPHA:

            if alpha == 1.0:

                # Le iterazioni e le norme dei
                # coefficienti non erano state salvate.
                # Mantiene questi campi vuoti.
                for numero_fold in range(
                    1,
                    NUMERO_FOLD + 1
                ):

                    storico = riferimenti_fold[
                        (configurazione, numero_fold)
                    ]

                    righe_fold.append({

                        "configurazione":
                            configurazione,

                        "alpha": alpha,

                        **converti_metriche(storico),

                        "iterazioni": "",

                        "norma_coefficienti": "",

                        "origine":
                            "esperimento precedente"
                    })

            else:

                for riga in risultati[
                    (configurazione, alpha)
                ]["fold"]:

                    righe_fold.append({

                        "configurazione":
                            configurazione,

                        "alpha": alpha,

                        **riga,

                        "origine": "nuovo esperimento"
                    })

    assert len(righe_fold) == 60

    colonne = list(righe_fold[0])

    righe_fold = [
        {
            c: riga.get(c, "")
            for c in colonne
        }
        for riga in righe_fold
    ]

    salva_csv(
        CARTELLA_RISULTATI
        / "fold_ottimizzazione_ridge.csv",
        righe_fold
    )


# =========================================================
# 10. GENERAZIONE DEI GRAFICI
# =========================================================

def crea_grafico(
    riepilogo,
    metrica,
    titolo,
    etichetta,
    nome_file
):
    """Confronta l'effetto della regolarizzazione."""

    fig, assi = plt.subplots(
        1, 2,
        figsize=(13, 5)
    )

    for ax, configurazione in zip(
        assi,
        CONFIGURAZIONI
    ):

        valori = [

            riepilogo[
                (configurazione, alpha)
            ][metrica]

            for alpha in ALPHA
        ]

        ax.plot(
            ALPHA,
            valori,
            marker="o",
            linewidth=2,
            color=COLORI[configurazione]
        )

        # Evidenzia la configurazione storica.
        ax.axvline(
            1.0,
            linestyle="--",
            color="gray",
            label="Alpha = 1"
        )

        ax.set_xscale("log")

        ax.set_xticks(
            ALPHA,
            [f"{a:g}" for a in ALPHA]
        )

        ax.set_title(
            "AY - Senza MMR"
            if configurazione == "AY"
            else "BO - Con MMR"
        )

        ax.set_xlabel(
            "Parametro alpha (scala logaritmica)"
        )

        ax.set_ylabel(etichetta)

        ax.grid(
            alpha=0.25
        )

        ax.legend()

    fig.suptitle(
        titolo,
        fontweight="bold"
    )

    fig.tight_layout(
        rect=[0, 0.05, 1, 0.94]
    )

    fig.text(
        0.5,
        0.015,
        "GroupKFold per VIN, 5 fold. "
        "Alpha = 1 recuperato dall'esperimento precedente.",
        ha="center",
        fontsize=9
    )

    fig.savefig(
        CARTELLA_RISULTATI / nome_file,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)

    print(f"Salvato: {nome_file}")


def crea_grafici(riepilogo):

    grafici = [

        (
            "mae",
            "Effetto della regolarizzazione Ridge sul MAE",
            "MAE OOF (USD)",
            "mae_ottimizzazione_ridge.png"
        ),

        (
            "rmse",
            "Effetto della regolarizzazione Ridge sul RMSE",
            "RMSE OOF (USD)",
            "rmse_ottimizzazione_ridge.png"
        ),

        (
            "negative",
            "Effetto di alpha sulle previsioni negative",
            "Numero di previsioni negative",
            "negative_ottimizzazione_ridge.png"
        ),

        (
            "deviazione_mae",
            "Stabilita' di Ridge nei cinque fold",
            "Deviazione standard MAE (USD)",
            "stabilita_ottimizzazione_ridge.png"
        ),

        (
            "tempo_totale",
            "Costo computazionale al variare di alpha",
            "Tempo equivalente (secondi)",
            "tempi_ottimizzazione_ridge.png"
        )
    ]

    for parametri in grafici:

        crea_grafico(
            riepilogo,
            *parametri
        )


# =========================================================
# 11. IDENTIFICAZIONE DEI MIGLIORI VALORI DI ALPHA
# =========================================================

def mostra_risultati(riepilogo):
    """Mostra le metriche e individua il minimo MAE."""

    for configurazione in CONFIGURAZIONI:

        print("\n" + "=" * 95)

        print(
            f"CONFIGURAZIONE {configurazione}"
        )

        print("=" * 95)

        print(
            f"{'Alpha':>10}"
            f"{'MAE':>14}"
            f"{'RMSE':>14}"
            f"{'R2':>12}"
            f"{'Negative':>12}"
            f"{'Dev. MAE':>12}"
            f"{'Tempo':>12}"
        )

        for alpha in ALPHA:

            r = riepilogo[
                (configurazione, alpha)
            ]

            print(
                f"{alpha:>10g}"
                f"{r['mae']:>14.2f}"
                f"{r['rmse']:>14.2f}"
                f"{r['r2']:>12.6f}"
                f"{int(r['negative']):>12}"
                f"{r['deviazione_mae']:>12.2f}"
                f"{r['tempo_totale']:>12.2f}"
            )

        migliore = min(
            ALPHA,
            key=lambda a: riepilogo[
                (configurazione, a)
            ]["mae"]
        )

        riferimento = riepilogo[
            (configurazione, 1.0)
        ]

        risultato = riepilogo[
            (configurazione, migliore)
        ]

        riduzione = (
            riferimento["mae"]
            - risultato["mae"]
        )

        print(
            f"\nMigliore alpha della griglia: "
            f"{migliore:g}"
        )

        print(
            f"MAE migliore: "
            f"{risultato['mae']:.2f} USD"
        )

        print(
            f"Riduzione MAE rispetto ad alpha=1: "
            f"{riduzione:.2f} USD"
        )

        print(
            f"Riduzione percentuale: "
            f"{riduzione / riferimento['mae'] * 100:.4f}%"
        )

        # Se il minimo cade ai limiti della griglia,
        # segnala l'opportunita' di estendere la ricerca.
        if migliore in (min(ALPHA), max(ALPHA)):

            print(
                "Attenzione: minimo al limite "
                "della griglia esplorata."
            )


# =========================================================
# 12. FUNZIONE PRINCIPALE
# =========================================================

def main():

    print("\nMACHINE LEARNING")

    print("OTTIMIZZAZIONE RIDGE REGRESSION")

    print("=" * 95)

    inizio = perf_counter()

    verifica_manifest()

    riferimenti, riferimenti_fold = (
        carica_riferimenti()
    )

    dati = carica_training(
        includi_mmr=True
    )

    risultati = esegui_esperimento(
        dati
    )

    riepilogo = aggrega_risultati(
        risultati,
        dati["y"],
        riferimenti
    )

    salva_risultati(
        riepilogo,
        risultati,
        riferimenti_fold
    )

    crea_grafici(riepilogo)

    mostra_risultati(riepilogo)

    print("\nRIEPILOGO FINALE")

    print("=" * 95)

    print("Valori alpha:", len(ALPHA))

    print("Configurazioni complessive:", len(riepilogo))

    print("Fold complessivi:", 60)

    print("Addestramenti recuperati da alpha=1:", 10)

    print("Checkpoint attesi:", 50)

    print(
        f"Tempo effettivo di questa esecuzione: "
        f"{perf_counter() - inizio:.2f} s"
    )

    print(
        "Il test set non e' stato utilizzato."
    )

    print(
        "Il dataset originale non e' stato modificato."
    )


if __name__ == "__main__":
    main()

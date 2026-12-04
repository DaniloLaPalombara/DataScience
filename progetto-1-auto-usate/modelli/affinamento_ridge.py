
import archivio
import csv
from time import perf_counter

import matplotlib.pyplot as plt
import numpy as np

# =========================================================
# 1. IMPORTAZIONE DEI MODULI CONDIVISI
# =========================================================

import ottimizzazione_ridge as ridge

from preprocessing import (
    carica_training,
    CARTELLA_PROGETTO,
    NUMERO_FOLD
)

from valutazione import (
    calcola_metriche,
    salva_csv
)


# =========================================================
# 2. CONFIGURAZIONE DELL'ESPERIMENTO
# =========================================================

# Nuovi valori da valutare.
NUOVI_ALPHA = [
    20.0,
    50.0,
    200.0,
    500.0
]

# Valori gia' valutati nella prima ricerca.
ALPHA_PRECEDENTI = [
    0.01,
    0.1,
    1.0,
    10.0,
    100.0,
    1000.0
]

# Griglia complessiva ordinata.
ALPHA_COMPLESSIVI = sorted(
    ALPHA_PRECEDENTI + NUOVI_ALPHA
)

CONFIGURAZIONE = "BO"

CARTELLA_RISULTATI = (
    CARTELLA_PROGETTO / "risultati"
)

# Utilizza una cartella separata per non sovrascrivere
# i checkpoint della prima ottimizzazione.
CARTELLA_CHECKPOINT = (
    CARTELLA_RISULTATI
    / ".cache_blocco2" / "checkpoint_affinamento_ridge"
)


# =========================================================
# 3. CONFIGURAZIONE DEL MODULO PRECEDENTE
# =========================================================

def configura_modulo():
    """Imposta la nuova ricerca senza modificare il file originale."""

    ridge.ALPHA = NUOVI_ALPHA

    ridge.CONFIGURAZIONI = [
        CONFIGURAZIONE
    ]

    ridge.CARTELLA_CHECKPOINT = (
        CARTELLA_CHECKPOINT
    )


# =========================================================
# 4. RECUPERO DEI RISULTATI PRECEDENTI
# =========================================================

def leggi_csv(nome):
    """Legge un CSV prodotto durante la prima ricerca."""

    percorso = CARTELLA_RISULTATI / nome

    with percorso.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        return list(
            csv.DictReader(file)
        )


def carica_risultati_precedenti():
    """Recupera le metriche BO gia' disponibili."""

    aggregate = leggi_csv(
        "risultati_ottimizzazione_ridge.csv"
    )

    fold = leggi_csv(
        "fold_ottimizzazione_ridge.csv"
    )

    riepilogo = {}

    righe_fold = []

    for riga in aggregate:

        if riga["configurazione"] != CONFIGURAZIONE:
            continue

        alpha = float(riga["alpha"])

        assert alpha not in riepilogo

        risultato = {}

        for chiave, valore in riga.items():

            if chiave in (
                "configurazione",
                "origine"
            ):

                risultato[chiave] = valore

            else:

                risultato[chiave] = float(valore)

        risultato["origine"] = "prima ricerca"

        riepilogo[alpha] = risultato

    for riga in fold:

        if riga["configurazione"] != CONFIGURAZIONE:
            continue

        risultato = dict(riga)

        risultato["origine"] = "prima ricerca"

        righe_fold.append(risultato)

    # Verifica la completezza dei risultati storici.
    assert set(riepilogo) == set(
        ALPHA_PRECEDENTI
    )

    assert len(righe_fold) == 30

    chiavi_fold = {
        (
            float(r["alpha"]),
            int(float(r["fold"]))
        )
        for r in righe_fold
    }

    assert chiavi_fold == {
        (alpha, numero_fold)
        for alpha in ALPHA_PRECEDENTI
        for numero_fold in range(
            1,
            NUMERO_FOLD + 1
        )
    }

    print("\nRISULTATI PRECEDENTI RECUPERATI")

    print("-" * 75)

    print(
        "Configurazioni recuperate:",
        len(riepilogo)
    )

    print(
        "Fold recuperati:",
        len(righe_fold)
    )

    return riepilogo, righe_fold


# =========================================================
# 5. AGGREGAZIONE DEI NUOVI RISULTATI
# =========================================================

def aggrega_nuovi_risultati(
    risultati,
    y,
    riepilogo,
    righe_fold
):
    """Unisce la prima ricerca con i nuovi esperimenti."""

    for (
        configurazione,
        alpha
    ), risultato in risultati.items():

        assert configurazione == CONFIGURAZIONE

        assert alpha not in riepilogo

        # Ogni vendita deve ricevere una sola
        # previsione out-of-fold.
        assert (
            risultato["copertura"] == 1
        ).all()

        assert np.isfinite(
            risultato["previsioni"]
        ).all()

        fold = risultato["fold"]

        assert len(fold) == NUMERO_FOLD

        # Calcola le metriche sulle previsioni OOF
        # complessive del training set.
        metriche = calcola_metriche(
            y,
            risultato["previsioni"]
        )

        riepilogo[alpha] = {

            "configurazione": configurazione,

            "alpha": alpha,

            **metriche,

            "deviazione_mae": float(
                np.std([
                    r["mae"]
                    for r in fold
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
                    r[nome]
                    for r in fold
                )

                for nome in [
                    "tempo_preprocessing",
                    "tempo_addestramento",
                    "tempo_previsione",
                    "tempo_totale"
                ]
            },

            "origine": "affinamento"
        }

        # Conserva anche le metriche dei singoli fold.
        for riga in fold:

            righe_fold.append({

                "configurazione":
                    configurazione,

                "alpha": alpha,

                **riga,

                "origine": "affinamento"
            })

    assert len(riepilogo) == 10

    assert len(righe_fold) == 50

    return riepilogo, righe_fold


# =========================================================
# 6. SALVATAGGIO DEI RISULTATI
# =========================================================

def salva_risultati(
    riepilogo,
    righe_fold
):
    """Salva i risultati storici e nuovi in due CSV."""

    righe = [
        riepilogo[alpha]
        for alpha in ALPHA_COMPLESSIVI
    ]

    # Garantisce lo stesso ordine delle colonne.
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
        / "risultati_affinamento_ridge.csv",
        righe
    )

    righe_fold.sort(
        key=lambda r: (
            float(r["alpha"]),
            int(float(r["fold"]))
        )
    )

    colonne_fold = list(
        righe_fold[0]
    )

    righe_fold = [
        {
            c: riga.get(c, "")
            for c in colonne_fold
        }
        for riga in righe_fold
    ]

    salva_csv(
        CARTELLA_RISULTATI
        / "fold_affinamento_ridge.csv",
        righe_fold
    )


# =========================================================
# 7. ANALISI DELLE DIFFERENZE RISPETTO AD ALPHA = 100
# =========================================================

def calcola_delta_fold(righe_fold):
    """Confronta ogni alpha con il precedente minimo."""

    riferimento = {

        int(float(r["fold"])): float(r["mae"])

        for r in righe_fold

        if float(r["alpha"]) == 100.0
    }

    assert len(riferimento) == NUMERO_FOLD

    risultati = []

    for riga in righe_fold:

        alpha = float(riga["alpha"])

        numero_fold = int(
            float(riga["fold"])
        )

        mae = float(riga["mae"])

        mae_riferimento = riferimento[
            numero_fold
        ]

        risultati.append({

            "alpha": alpha,

            "fold": numero_fold,

            "mae": mae,

            "mae_alpha_100":
                mae_riferimento,

            "delta_mae": (
                mae - mae_riferimento
            )
        })

    salva_csv(
        CARTELLA_RISULTATI
        / "delta_fold_affinamento_ridge.csv",
        risultati
    )

    return risultati


# =========================================================
# 8. GENERAZIONE DEI GRAFICI
# =========================================================

def crea_grafico(
    riepilogo,
    metrica,
    titolo,
    etichetta,
    nome_file
):
    """Confronta i valori nella regione di affinamento."""

    alpha_grafico = [
        10.0,
        20.0,
        50.0,
        100.0,
        200.0,
        500.0,
        1000.0
    ]

    fig, ax = plt.subplots(
        figsize=(11, 6)
    )

    valori = [

        riepilogo[alpha][metrica]

        for alpha in alpha_grafico
    ]

    ax.plot(
        alpha_grafico,
        valori,
        color="#9CA3AF",
        linewidth=1.5,
        zorder=1
    )

    # Distingue i valori storici dai nuovi valori.
    for gruppo, colore, nome in [

        (
            [10.0, 100.0, 1000.0],
            "#477CA5",
            "Prima ricerca"
        ),

        (
            NUOVI_ALPHA,
            "#269B72",
            "Affinamento"
        )
    ]:

        ax.scatter(
            gruppo,

            [
                riepilogo[a][metrica]
                for a in gruppo
            ],

            color=colore,
            s=65,
            label=nome,
            zorder=3
        )

    # Evidenzia il migliore alpha della griglia completa.
    migliore = min(
        ALPHA_COMPLESSIVI,
        key=lambda a: riepilogo[a]["mae"]
    )

    ax.axvline(
        migliore,
        linestyle="--",
        color="#374151",
        label=f"Minimo MAE: alpha={migliore:g}"
    )

    ax.set_xscale("log")

    ax.set_xticks(
        alpha_grafico,
        [f"{a:g}" for a in alpha_grafico]
    )

    ax.set_title(
        titolo,
        fontweight="bold"
    )

    ax.set_xlabel(
        "Parametro alpha (scala logaritmica)"
    )

    ax.set_ylabel(etichetta)

    ax.grid(alpha=0.25)

    ax.legend()

    fig.tight_layout(
        rect=[0, 0.06, 1, 1]
    )

    fig.text(
        0.5,
        0.02,
        "Configurazione BO - GroupKFold per VIN, "
        "5 fold, metriche OOF sul training.",
        ha="center",
        fontsize=9
    )

    fig.savefig(
        CARTELLA_RISULTATI / nome_file,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("Salvato:", nome_file)


def crea_grafici(riepilogo):
    """Genera i grafici dell'affinamento."""

    grafici = [

        (
            "mae",
            "Affinamento Ridge BO: confronto del MAE",
            "MAE OOF (USD)",
            "mae_affinamento_ridge.png"
        ),

        (
            "rmse",
            "Affinamento Ridge BO: confronto del RMSE",
            "RMSE OOF (USD)",
            "rmse_affinamento_ridge.png"
        ),

        (
            "negative",
            "Affinamento Ridge BO: previsioni negative",
            "Numero di previsioni negative",
            "negative_affinamento_ridge.png"
        ),

        (
            "deviazione_mae",
            "Affinamento Ridge BO: stabilita' nei fold",
            "Deviazione standard MAE (USD)",
            "stabilita_affinamento_ridge.png"
        ),

        (
            "tempo_totale",
            "Affinamento Ridge BO: costo computazionale",
            "Tempo equivalente (secondi)",
            "tempi_affinamento_ridge.png"
        )
    ]

    for parametri in grafici:

        crea_grafico(
            riepilogo,
            *parametri
        )


# =========================================================
# 9. CONFRONTO DEL MAE NEI SINGOLI FOLD
# =========================================================

def crea_grafico_delta(risultati):
    """Visualizza le differenze rispetto ad alpha=100."""

    fig, ax = plt.subplots(
        figsize=(11, 6)
    )

    for alpha in NUOVI_ALPHA:

        righe = sorted(

            [
                r
                for r in risultati
                if r["alpha"] == alpha
            ],

            key=lambda r: r["fold"]
        )

        ax.plot(

            [
                r["fold"]
                for r in righe
            ],

            [
                r["delta_mae"]
                for r in righe
            ],

            marker="o",
            linewidth=1.8,
            label=f"Alpha = {alpha:g}"
        )

    ax.axhline(
        0,
        linestyle="--",
        color="black",
        label="Riferimento alpha = 100"
    )

    ax.set_xticks(
        range(1, NUMERO_FOLD + 1)
    )

    ax.set_xlabel("Fold")

    ax.set_ylabel(
        "Differenza MAE rispetto ad alpha=100 (USD)"
    )

    ax.set_title(
        "Affinamento Ridge BO: confronto nei cinque fold",
        fontweight="bold"
    )

    ax.grid(alpha=0.25)

    ax.legend()

    fig.tight_layout(
        rect=[0, 0.06, 1, 1]
    )

    fig.text(
        0.5,
        0.02,
        "Valori negativi indicano un miglioramento "
        "rispetto ad alpha=100.",
        ha="center",
        fontsize=9
    )

    nome_file = (
        "delta_fold_affinamento_ridge.png"
    )

    fig.savefig(
        CARTELLA_RISULTATI / nome_file,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("Salvato:", nome_file)


# =========================================================
# 10. PRESENTAZIONE DEI RISULTATI
# =========================================================

def mostra_risultati(
    riepilogo,
    righe_fold,
    delta_fold
):
    """Mostra i risultati e identifica il migliore alpha."""

    print("\nRISULTATI COMPLESSIVI - RIDGE BO")

    print("=" * 105)

    print(

        f"{'Alpha':>10}"

        f"{'MAE':>13}"

        f"{'RMSE':>13}"

        f"{'R2':>12}"

        f"{'Negative':>12}"

        f"{'Dev. MAE':>12}"

        f"{'Tempo':>12}"

        f"{'Origine':>18}"
    )

    for alpha in ALPHA_COMPLESSIVI:

        r = riepilogo[alpha]

        print(

            f"{alpha:>10g}"

            f"{r['mae']:>13.2f}"

            f"{r['rmse']:>13.2f}"

            f"{r['r2']:>12.6f}"

            f"{int(r['negative']):>12}"

            f"{r['deviazione_mae']:>12.2f}"

            f"{r['tempo_totale']:>12.2f}"

            f"{r['origine']:>18}"
        )

    # Seleziona il minimo MAE senza utilizzare il test set.
    migliore = min(
        ALPHA_COMPLESSIVI,
        key=lambda a: riepilogo[a]["mae"]
    )

    riferimento = riepilogo[100.0]

    risultato = riepilogo[migliore]

    riduzione = (
        riferimento["mae"]
        - risultato["mae"]
    )

    print("\nMIGLIORE CONFIGURAZIONE DELLA GRIGLIA")

    print("-" * 75)

    print(
        f"Alpha migliore: {migliore:g}"
    )

    print(
        f"MAE migliore: "
        f"{risultato['mae']:.4f} USD"
    )

    print(
        f"Riduzione MAE rispetto ad alpha=100: "
        f"{riduzione:.4f} USD"
    )

    print(
        f"Riduzione percentuale: "
        f"{riduzione / riferimento['mae'] * 100:.4f}%"
    )

    # Verifica la frequenza dei miglioramenti nei fold.
    print("\nCONFRONTO CON ALPHA = 100")

    print("-" * 75)

    for alpha in NUOVI_ALPHA:

        differenze = [

            r["delta_mae"]

            for r in delta_fold

            if r["alpha"] == alpha
        ]

        miglioramenti = sum(
            d < 0 for d in differenze
        )

        print(

            f"Alpha {alpha:g}: "

            f"{miglioramenti}/{NUMERO_FOLD} "
            f"fold migliorati - "

            f"Delta medio: "
            f"{np.mean(differenze):.4f} USD"
        )

    # Analizza il comportamento numerico del solutore.
    print("\nITERAZIONI E NORMA DEI COEFFICIENTI")

    print("-" * 75)

    for alpha in ALPHA_COMPLESSIVI:

        righe = [

            r

            for r in righe_fold

            if float(r["alpha"]) == alpha

            and r["iterazioni"] != ""

            and r["norma_coefficienti"] != ""
        ]

        if not righe:

            print(
                f"Alpha {alpha:g}: "
                "informazioni non disponibili."
            )

            continue

        iterazioni = [

            float(r["iterazioni"])

            for r in righe
        ]

        norme = [

            float(r["norma_coefficienti"])

            for r in righe
        ]

        print(

            f"Alpha {alpha:g}: "

            f"iterazioni medie = "
            f"{np.mean(iterazioni):.2f}; "

            f"norma L2 media = "
            f"{np.mean(norme):.2f}"
        )


# =========================================================
# 11. FUNZIONE PRINCIPALE
# =========================================================

@archivio.scrittore_unico(CARTELLA_CHECKPOINT)
def main():

    inizio = perf_counter()

    print("\nMACHINE LEARNING")

    print("AFFINAMENTO RIDGE REGRESSION - BO")

    print("=" * 95)

    # Configura una nuova ricerca separata.
    configura_modulo()

    # Verifica la compatibilita' dei nuovi checkpoint.
    ridge.verifica_manifest()

    # Recupera le sei configurazioni gia' valutate.
    riepilogo, righe_fold = (
        carica_risultati_precedenti()
    )

    # Carica esclusivamente il training set.
    dati = carica_training(
        includi_mmr=True
    )

    # Esegue soltanto i 20 nuovi addestramenti.
    risultati = ridge.esegui_esperimento(
        dati
    )

    # Unisce i risultati vecchi e nuovi.
    riepilogo, righe_fold = (
        aggrega_nuovi_risultati(
            risultati,
            dati["y"],
            riepilogo,
            righe_fold
        )
    )

    salva_risultati(
        riepilogo,
        righe_fold
    )

    delta_fold = calcola_delta_fold(
        righe_fold
    )

    crea_grafici(riepilogo)

    crea_grafico_delta(delta_fold)

    mostra_risultati(
        riepilogo,
        righe_fold,
        delta_fold
    )

    print("\nRIEPILOGO FINALE")

    print("=" * 95)

    print(
        "Valori di alpha complessivi:",
        len(riepilogo)
    )

    print(
        "Fold complessivi:",
        len(righe_fold)
    )

    print(
        "Addestramenti recuperati:",
        30
    )

    print(
        "Nuovi checkpoint attesi:",
        20
    )

    print(
        f"Tempo effettivo di questa esecuzione: "
        f"{perf_counter() - inizio:.2f} s"
    )

    print(
        "Il test set non e' stato utilizzato."
    )

    print(
        "I risultati della prima ricerca "
        "non sono stati sovrascritti."
    )


if __name__ == "__main__":
    main()

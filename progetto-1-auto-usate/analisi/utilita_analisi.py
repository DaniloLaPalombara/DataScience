"""Utilità condivise delle analisi esplorative, senza modifiche ai calcoli."""
from statistics import mean, median, quantiles

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from stile_grafici import salva_grafico



# 1. Formattazione e normalizzazione testuale.
def intero_it(valore):
    """Arrotonda all'intero e usa il punto come separatore delle migliaia."""
    return f"{valore:,.0f}".replace(",", ".")


def formato_migliaia(valore, posizione=None):
    """Adattatore compatibile con FuncFormatter e con le chiamate dirette."""
    return intero_it(valore)


def formato_migliaia_obbligatoria(valore, posizione):
    """Mantiene la firma con due argomenti delle analisi storiche."""
    return intero_it(valore)


def normalizza_nome(valore):
    """Uniforma codici geografici, marche, carrozzerie e trasmissioni."""
    # Elimina spazi esterni e interni ripetuti; non modifica le categorie vuote.
    valore = " ".join(valore.split())
    # Evita categorie distinte per sole differenze di maiuscole/minuscole.
    return valore.lower()


# 2. Statistiche dei prezzi, con i quartili inclusivi originali.
def calcola_statistiche(prezzi):
    """Calcola le statistiche descrittive dei prezzi."""

    # Utilizza il metodo inclusivo per i quartili,
    # coerentemente con le precedenti analisi.
    if len(prezzi) >= 2:

        q1, q2, q3 = quantiles(
            prezzi,
            n=4,
            method="inclusive"
        )

    else:

        # Se il gruppo contiene una sola vendita,
        # tutti i quartili coincidono con il suo prezzo.
        q1 = q2 = q3 = prezzi[0]

    # Restituisce le statistiche descrittive.
    return {
        "vendite": len(prezzi),
        "media": mean(prezzi),
        "mediana": median(prezzi),
        "minimo": min(prezzi),
        "massimo": max(prezzi),
        "q1": q1,
        "q3": q3,
        "iqr": q3 - q1
    }


# 3. Diagrammi a barre orizzontali per marche, modelli e carrozzerie.
def crea_grafico_barre(
    etichette,
    valori,
    titolo,
    etichetta_asse,
    nota,
    percorso
):
    """Crea e salva un diagramma a barre orizzontali."""

    # Crea la figura con spazio sufficiente per
    # visualizzare i nomi delle categorie.
    fig, ax = plt.subplots(figsize=(13, 8))

    # Evidenzia la categoria con il valore più elevato.
    colori = [
        "#174A7E" if indice == 0 else "#83B5DB"
        for indice in range(len(valori))
    ]

    # Utilizza barre orizzontali per facilitare
    # la lettura dei nomi delle categorie.
    barre = ax.barh(
        etichette,
        valori,
        color=colori,
        edgecolor="white"
    )

    # Posiziona la categoria con il valore maggiore
    # nella parte superiore del grafico.
    ax.invert_yaxis()

    # Inserisce il titolo e il nome dell'asse numerico.
    ax.set_title(
        titolo,
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_xlabel(etichetta_asse)

    # Formatta i numeri secondo la convenzione italiana.
    ax.xaxis.set_major_formatter(
        FuncFormatter(formato_migliaia)
    )

    # Riporta il valore numerico accanto a ogni barra.
    ax.bar_label(
        barre,
        labels=[
            formato_migliaia(valore, None)
            for valore in valori
        ],
        padding=5,
        fontsize=10
    )

    # Lascia spazio per le etichette numeriche.
    ax.set_xlim(0, max(valori) * 1.20)

    # Inserisce una griglia verticale leggera.
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)

    # Aggiunge una nota esplicativa sotto il grafico.
    fig.text(
        0.5,
        0.02,
        nota,
        ha="center",
        fontsize=10,
        wrap=True
    )

    # Adatta la disposizione degli elementi.
    fig.tight_layout(rect=[0, 0.07, 1, 1])

    # Salva il grafico con una risoluzione di 200 DPI.
    salva_grafico(fig,
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    # Chiude la figura liberando la memoria.
    plt.close(fig)


# 4. Normalizzazione della condizione con convenzioni storiche distinte.
def normalizza_condition(codice, mancante, messaggio_errore):
    """Converte i codici interi e decimali, senza accettare codici nuovi."""
    codice = codice.strip()
    if not codice:
        return mancante
    if codice in ("1", "2", "3", "4", "5"):
        return float(codice)
    # La seconda cifra rappresenta i decimi (es. 19 diventa 1.9).
    if len(codice) == 2 and codice[0] in "1234" and codice[1] in "123456789":
        return int(codice) / 10
    raise ValueError(messaggio_errore.format(codice=codice))


# 5. Pubblicazione delle figure con lo stile condiviso.
def salva_figura(figura, percorso, **opzioni):
    """Applica lo stile comune, salva la figura e libera la memoria."""
    salva_grafico(figura, percorso, **opzioni)
    plt.close(figura)


# 6. Boxplot delle distribuzioni di prezzo per categorie ordinate.
def boxplot_prezzi_categorie(dati_boxplot, etichette_boxplot, titolo, nota_outlier, percorso):
    """Mantiene la rappresentazione originale e le note del singolo esperimento."""
    # Crea la figura per il confronto delle distribuzioni.
    fig, ax = plt.subplots(figsize=(13, 8))

    # Crea i boxplot orizzontali.
    # Gli outlier vengono nascosti soltanto nel grafico
    # per evitare che i prezzi estremi comprimano
    # la rappresentazione delle scatole.
    #
    # Tutte le vendite, compresi gli outlier,
    # rimangono utilizzate nel calcolo delle statistiche.
    ax.boxplot(
        dati_boxplot,
        orientation="horizontal",
        tick_labels=etichette_boxplot,
        patch_artist=True,
        showfliers=False,
        whis=1.5,
        boxprops={
            "facecolor": "#83B5DB",
            "edgecolor": "#487EAF"
        },
        medianprops={
            "color": "#174A7E",
            "linewidth": 2.5
        },
        whiskerprops={
            "color": "#555555"
        },
        capprops={
            "color": "#555555"
        }
    )

    # Posiziona in alto la categoria con mediana maggiore.
    ax.invert_yaxis()

    # Inserisce un titolo descrittivo.
    ax.set_title(
        titolo,
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    # Specifica l'unità dei prezzi.
    ax.set_xlabel("Prezzo di vendita (USD)")

    # Formatta i valori numerici.
    ax.xaxis.set_major_formatter(
        FuncFormatter(formato_migliaia)
    )

    # Inserisce una griglia verticale.
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)

    # Aggiunge una spiegazione degli elementi del boxplot.
    fig.text(
        0.5,
        0.045,
        "La scatola rappresenta il 50% centrale dei prezzi; "
        "la linea scura indica la mediana.",
        ha="center",
        fontsize=10
    )

    # Specifica che gli outlier sono nascosti
    # esclusivamente per migliorare la leggibilità.
    fig.text(
        0.5,
        0.02,
        nota_outlier,
        ha="center",
        fontsize=10
    )

    # Organizza gli elementi della figura.
    fig.tight_layout(rect=[0, 0.09, 1, 1])
    salva_figura(fig, percorso, dpi=200, bbox_inches="tight")

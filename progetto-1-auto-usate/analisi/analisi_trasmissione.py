import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median, quantiles

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


# ---------------------------------------------------------
# 1. PARAMETRI DELL'ANALISI
# ---------------------------------------------------------

# Numero minimo di vendite richiesto per ciascun tipo
# di cambio nel confronto dei prezzi per anno.
# Evita confronti basati su gruppi troppo piccoli.
MINIMO_VENDITE_ANNO = 100

# Definisce i colori utilizzati nei grafici.
COLORI = {
    "automatic": "#174A7E",
    "manual": "#83B5DB",
    "mancante": "#E0A052"
}

# Definisce le etichette italiane delle categorie principali.
ETICHETTE = {
    "automatic": "Automatico",
    "manual": "Manuale",
    "mancante": "Non disponibile"
}


# ---------------------------------------------------------
# 2. FUNZIONI DI SUPPORTO
# ---------------------------------------------------------

def normalizza_nome(valore):
    """Uniforma le denominazioni della trasmissione."""

    # Elimina gli spazi esterni e quelli interni ripetuti.
    valore = " ".join(valore.split())

    # Converte il testo in minuscolo.
    return valore.lower()


def formato_migliaia(valore, posizione):
    """Formatta i numeri con il punto delle migliaia."""

    return f"{valore:,.0f}".replace(",", ".")


def calcola_statistiche(prezzi):
    """Calcola le statistiche descrittive dei prezzi."""

    # Calcola i quartili utilizzando il metodo inclusivo,
    # già adottato nelle precedenti analisi.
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

    # Restituisce le statistiche del gruppo.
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


# ---------------------------------------------------------
# 3. FUNZIONE PRINCIPALE E PERCORSI
# ---------------------------------------------------------

def main():

    # Individua la cartella principale del progetto.
    cartella_progetto = Path(__file__).resolve().parents[1]

    # Definisce il percorso del dataset filtrato.
    percorso_csv = (
        cartella_progetto / "dati" / "vendite_filtrate.csv"
    )

    # Definisce e crea la cartella dei risultati.
    cartella_risultati = cartella_progetto / "risultati"
    cartella_risultati.mkdir(exist_ok=True)


    # -----------------------------------------------------
    # 4. INIZIALIZZAZIONE DELLE STRUTTURE DATI
    # -----------------------------------------------------

    # Conta le vendite per tipologia di trasmissione.
    frequenze = Counter()

    # Raggruppa i prezzi per tipologia di trasmissione.
    prezzi_per_trasmissione = defaultdict(list)

    # Conserva le denominazioni originali per verificare
    # eventuali differenze di scrittura.
    nomi_originali = defaultdict(set)

    # Raggruppa i prezzi per anno del modello e trasmissione.
    # Permette di confrontare cambi differenti a parità
    # di anno del modello.
    prezzi_per_anno = defaultdict(list)

    # Conserva separatamente i prezzi delle vendite
    # con trasmissione disponibile e mancante.
    prezzi_disponibili = []
    prezzi_mancanti = []

    # Inizializza il contatore complessivo.
    totale_vendite = 0


    # -----------------------------------------------------
    # 5. LETTURA DEL DATASET
    # -----------------------------------------------------

    with percorso_csv.open(
        encoding="utf-8-sig",
        newline=""
    ) as file:

        # Accede alle colonne utilizzando il loro nome.
        lettore = csv.DictReader(file)

        for vendita in lettore:

            # Incrementa il numero complessivo di vendite.
            totale_vendite += 1

            # Recupera il valore originale della trasmissione.
            trasmissione_originale = vendita["transmission"]

            # Uniforma maiuscole, minuscole e spazi.
            trasmissione = normalizza_nome(
                trasmissione_originale
            )

            # Recupera il prezzo effettivo di vendita.
            # La validità dei prezzi è già stata verificata.
            prezzo = float(vendita["sellingprice"])

            # Recupera l'anno del modello.
            # Tutti gli anni sono risultati interi e positivi
            # durante l'analisi precedente.
            anno = int(vendita["year"])

            # Gestisce separatamente i valori mancanti.
            if not trasmissione:

                # Una cella vuota non viene interpretata
                # come cambio automatico o manuale.
                trasmissione = "mancante"

                prezzi_mancanti.append(prezzo)

            else:

                # Conserva le denominazioni originali.
                nomi_originali[trasmissione].add(
                    trasmissione_originale
                )

                # Conserva il prezzo tra le vendite
                # con informazione disponibile.
                prezzi_disponibili.append(prezzo)

            # Conta la vendita nella rispettiva categoria.
            frequenze[trasmissione] += 1

            # Raggruppa il prezzo per trasmissione.
            prezzi_per_trasmissione[trasmissione].append(
                prezzo
            )

            # Per il confronto per anno consideriamo
            # soltanto cambi automatici e manuali.
            if trasmissione in ("automatic", "manual"):

                coppia = (anno, trasmissione)

                prezzi_per_anno[coppia].append(prezzo)


    # -----------------------------------------------------
    # 6. CONTROLLI DI COERENZA
    # -----------------------------------------------------

    # Calcola il numero di trasmissioni mancanti.
    vendite_mancanti = frequenze["mancante"]

    # Calcola il numero di trasmissioni disponibili.
    vendite_disponibili = (
        totale_vendite - vendite_mancanti
    )

    # Verifica che tutte le vendite siano state conteggiate.
    assert (
        sum(frequenze.values()) == totale_vendite
    ), "Errore nel conteggio delle vendite."

    # Verifica la completezza dei due gruppi.
    assert (
        len(prezzi_disponibili) + len(prezzi_mancanti)
        == totale_vendite
    ), "Errore nella gestione dei valori mancanti."

    # Verifica la corrispondenza tra le frequenze
    # e il numero di prezzi associati a ogni categoria.
    assert all(
        frequenze[categoria]
        == len(prezzi_per_trasmissione[categoria])
        for categoria in frequenze
    ), "Errore nel raggruppamento dei prezzi."


    # -----------------------------------------------------
    # 7. ANALISI DEI VALORI MANCANTI
    # -----------------------------------------------------

    print("\nANALISI DEL TIPO DI TRASMISSIONE")
    print("-" * 75)

    print(f"Vendite complessive: {totale_vendite}")

    print(
        f"Trasmissione disponibile: "
        f"{vendite_disponibili}"
    )

    print(
        f"Trasmissione mancante: "
        f"{vendite_mancanti}"
    )

    print(
        f"Percentuale di valori mancanti: "
        f"{vendite_mancanti / totale_vendite * 100:.2f}%"
    )


    # -----------------------------------------------------
    # 8. VERIFICA DELLE DENOMINAZIONI
    # -----------------------------------------------------

    print("\nDENOMINAZIONI ORIGINALI E NORMALIZZATE")
    print("-" * 75)

    # Calcola il numero delle categorie originali.
    numero_originali = sum(
        len(nomi)
        for nomi in nomi_originali.values()
    )

    print(f"Categorie originali: {numero_originali}")

    print(
        f"Categorie normalizzate disponibili: "
        f"{len(nomi_originali)}"
    )

    # Mostra le denominazioni associate
    # a ciascuna categoria normalizzata.
    for categoria, nomi in sorted(nomi_originali.items()):

        print(f"{categoria}: {sorted(nomi)}")

    # Individua eventuali categorie diverse
    # da automatico e manuale.
    categorie_inattese = [
        categoria
        for categoria in nomi_originali
        if categoria not in ("automatic", "manual")
    ]

    print(
        f"Categorie diverse da automatic e manual: "
        f"{categorie_inattese}"
    )


    # -----------------------------------------------------
    # 9. CALCOLO DELLE STATISTICHE DESCRITTIVE
    # -----------------------------------------------------

    # Calcola le statistiche dei prezzi per ogni categoria,
    # includendo separatamente i valori mancanti.
    statistiche = {
        categoria: calcola_statistiche(prezzi)
        for categoria, prezzi
        in prezzi_per_trasmissione.items()
    }

    print("\nSTATISTICHE DEI PREZZI PER TRASMISSIONE")
    print("-" * 115)

    print(
        f"{'Trasmissione':<20}"
        f"{'Vendite':>10}"
        f"{'Quota (%)':>12}"
        f"{'Media':>12}"
        f"{'Mediana':>12}"
        f"{'Q1':>12}"
        f"{'Q3':>12}"
        f"{'IQR':>12}"
    )

    # Ordina le categorie per numero di vendite.
    categorie_ordinate = [
        categoria
        for categoria, numero in frequenze.most_common()
    ]

    for categoria in categorie_ordinate:

        dati = statistiche[categoria]

        # Calcola la quota rispetto all'intero dataset.
        quota = dati["vendite"] / totale_vendite * 100

        print(
            f"{categoria:<20}"
            f"{dati['vendite']:>10}"
            f"{quota:>12.2f}"
            f"{dati['media']:>12.2f}"
            f"{dati['mediana']:>12.2f}"
            f"{dati['q1']:>12.2f}"
            f"{dati['q3']:>12.2f}"
            f"{dati['iqr']:>12.2f}"
        )


    # -----------------------------------------------------
    # 10. DISTRIBUZIONE DELLE TRASMISSIONI DISPONIBILI
    # -----------------------------------------------------

    print("\nDISTRIBUZIONE DELLE TRASMISSIONI DISPONIBILI")
    print("-" * 75)

    # Calcola le percentuali escludendo dal denominatore
    # le vendite prive della trasmissione.
    if vendite_disponibili > 0:

        for categoria, numero in frequenze.most_common():

            if categoria != "mancante":

                quota = numero / vendite_disponibili * 100

                print(
                    f"{categoria:<20}"
                    f"{numero:>10} vendite"
                    f"{quota:>12.2f}%"
                )


    # -----------------------------------------------------
    # 11. CONFRONTO AUTOMATICO E MANUALE
    # -----------------------------------------------------

    print("\nCONFRONTO TRA CAMBIO AUTOMATICO E MANUALE")
    print("-" * 75)

    # Effettua il confronto soltanto se entrambe
    # le categorie sono presenti nel dataset.
    if "automatic" in statistiche and "manual" in statistiche:

        mediana_automatico = (
            statistiche["automatic"]["mediana"]
        )

        mediana_manuale = (
            statistiche["manual"]["mediana"]
        )

        # Calcola la differenza assoluta tra le mediane.
        differenza = mediana_automatico - mediana_manuale

        # Calcola la differenza percentuale rispetto
        # al prezzo mediano dei veicoli manuali.
        differenza_percentuale = (
            differenza / mediana_manuale * 100
        )

        print(
            f"Prezzo mediano automatico: "
            f"{mediana_automatico:.2f} USD"
        )

        print(
            f"Prezzo mediano manuale: "
            f"{mediana_manuale:.2f} USD"
        )

        print(
            f"Differenza automatico - manuale: "
            f"{differenza:.2f} USD"
        )

        print(
            f"Differenza percentuale rispetto al manuale: "
            f"{differenza_percentuale:.2f}%"
        )


    # -----------------------------------------------------
    # 12. ANALISI DELLE TRASMISSIONI MANCANTI
    # -----------------------------------------------------

    print("\nTRASMISSIONE DISPONIBILE E MANCANTE")
    print("-" * 75)

    # Confronta i prezzi mediani dei due gruppi.
    if prezzi_disponibili and prezzi_mancanti:

        mediana_disponibili = median(prezzi_disponibili)
        mediana_mancanti = median(prezzi_mancanti)

        differenza = (
            mediana_disponibili - mediana_mancanti
        )

        differenza_percentuale = (
            differenza / mediana_disponibili * 100
        )

        print(
            f"Prezzo mediano con trasmissione disponibile: "
            f"{mediana_disponibili:.2f} USD"
        )

        print(
            f"Prezzo mediano con trasmissione mancante: "
            f"{mediana_mancanti:.2f} USD"
        )

        print(
            f"Differenza tra le mediane: "
            f"{differenza:.2f} USD"
        )

        print(
            f"Riduzione percentuale rispetto "
            f"alla trasmissione disponibile: "
            f"{differenza_percentuale:.2f}%"
        )


    # -----------------------------------------------------
    # 13. CONFRONTO PER ANNO DEL MODELLO
    # -----------------------------------------------------

    # Individua tutti gli anni presenti nei raggruppamenti.
    anni = sorted({
        anno
        for anno, trasmissione in prezzi_per_anno
    })

    # Inizializza le liste utilizzate nel grafico.
    anni_confrontabili = []
    mediane_automatico = []
    mediane_manuale = []

    print("\nCONFRONTO AUTOMATICO E MANUALE PER ANNO")
    print("-" * 100)

    print(
        f"Soglia minima per ciascun cambio: "
        f"{MINIMO_VENDITE_ANNO} vendite"
    )

    print(
        f"{'Anno':<8}"
        f"{'N automatico':>15}"
        f"{'N manuale':>15}"
        f"{'Med. automatico':>20}"
        f"{'Med. manuale':>20}"
        f"{'Differenza':>15}"
    )

    for anno in anni:

        # Recupera i prezzi dei due tipi di cambio.
        prezzi_automatico = prezzi_per_anno.get(
            (anno, "automatic"),
            []
        )

        prezzi_manuale = prezzi_per_anno.get(
            (anno, "manual"),
            []
        )

        # Esclude dal confronto gli anni nei quali
        # almeno uno dei gruppi è troppo piccolo.
        if (
            len(prezzi_automatico) < MINIMO_VENDITE_ANNO
            or len(prezzi_manuale) < MINIMO_VENDITE_ANNO
        ):
            continue

        # Calcola i prezzi mediani a parità
        # di anno del modello.
        mediana_auto = median(prezzi_automatico)
        mediana_man = median(prezzi_manuale)

        # Calcola la differenza tra le due mediane.
        differenza = mediana_auto - mediana_man

        # Conserva i risultati per il grafico.
        anni_confrontabili.append(anno)
        mediane_automatico.append(mediana_auto)
        mediane_manuale.append(mediana_man)

        print(
            f"{anno:<8}"
            f"{len(prezzi_automatico):>15}"
            f"{len(prezzi_manuale):>15}"
            f"{mediana_auto:>20.2f}"
            f"{mediana_man:>20.2f}"
            f"{differenza:>15.2f}"
        )

    print(
        f"\nAnni confrontabili: "
        f"{len(anni_confrontabili)} su {len(anni)}"
    )

    # Conta gli anni nei quali il prezzo mediano
    # dell'automatico supera quello del manuale.
    anni_automatico_superiore = sum(
        automatico > manuale
        for automatico, manuale
        in zip(mediane_automatico, mediane_manuale)
    )

    # Conta gli anni nei quali il manuale
    # presenta il prezzo mediano superiore.
    anni_manuale_superiore = sum(
        manuale > automatico
        for automatico, manuale
        in zip(mediane_automatico, mediane_manuale)
    )

    # Conta gli anni con mediane uguali.
    anni_parita = sum(
        automatico == manuale
        for automatico, manuale
        in zip(mediane_automatico, mediane_manuale)
    )

    print(
        f"Anni con mediana automatico superiore: "
        f"{anni_automatico_superiore}"
    )

    print(
        f"Anni con mediana manuale superiore: "
        f"{anni_manuale_superiore}"
    )

    print(f"Anni con mediane uguali: {anni_parita}")


    # -----------------------------------------------------
    # 14. GRAFICO DELLA DISTRIBUZIONE DELLE TRASMISSIONI
    # -----------------------------------------------------

    # Crea la figura dedicata alle frequenze.
    fig, ax = plt.subplots(figsize=(11, 6))

    # Costruisce le etichette delle categorie.
    etichette = [
        ETICHETTE.get(categoria, categoria.title())
        for categoria in categorie_ordinate
    ]

    # Recupera il numero di vendite delle categorie.
    conteggi = [
        frequenze[categoria]
        for categoria in categorie_ordinate
    ]

    # Associa un colore a ciascuna categoria.
    colori = [
        COLORI.get(categoria, "#999999")
        for categoria in categorie_ordinate
    ]

    # Crea il diagramma a barre.
    barre = ax.bar(
        etichette,
        conteggi,
        color=colori,
        edgecolor="white"
    )

    # Inserisce un titolo descrittivo.
    ax.set_title(
        "Distribuzione delle vendite di auto usate "
        "per tipo di trasmissione",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    # Specifica le variabili rappresentate.
    ax.set_xlabel("Tipo di trasmissione")
    ax.set_ylabel("Numero di vendite")

    # Formatta l'asse verticale.
    ax.yaxis.set_major_formatter(
        FuncFormatter(formato_migliaia)
    )

    # Riporta sopra ciascuna barra il numero
    # di vendite e la quota sul totale del dataset.
    ax.bar_label(
        barre,
        labels=[
            f"{formato_migliaia(numero, None)}\n"
            f"({numero / totale_vendite * 100:.2f}%)"
            for numero in conteggi
        ],
        padding=5,
        fontsize=10
    )

    # Lascia spazio per le etichette.
    ax.set_ylim(0, max(conteggi) * 1.20)

    # Inserisce una griglia orizzontale leggera.
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)

    # Specifica il denominatore delle percentuali.
    fig.text(
        0.5,
        0.02,
        "Le percentuali sono calcolate sul totale "
        "delle vendite, comprese quelle con dato mancante.",
        ha="center",
        fontsize=10
    )

    # Organizza gli elementi della figura.
    fig.tight_layout(rect=[0, 0.06, 1, 1])

    # Salva il primo grafico.
    file_distribuzione = (
        cartella_risultati
        / "distribuzione_trasmissione.png"
    )

    fig.savefig(
        file_distribuzione,
        dpi=200,
        bbox_inches="tight"
    )

    # Chiude la figura liberando la memoria.
    plt.close(fig)


    # -----------------------------------------------------
    # 15. BOXPLOT DEI PREZZI PER TRASMISSIONE
    # -----------------------------------------------------

    # Ordina le categorie per prezzo mediano decrescente.
    categorie_boxplot = sorted(
        statistiche,
        key=lambda categoria: statistiche[categoria]["mediana"],
        reverse=True
    )

    # Recupera tutti i prezzi di ciascuna categoria.
    dati_boxplot = [
        prezzi_per_trasmissione[categoria]
        for categoria in categorie_boxplot
    ]

    # Costruisce le etichette con la numerosità dei gruppi.
    etichette_boxplot = [
        f"{ETICHETTE.get(categoria, categoria.title())} "
        f"(n={formato_migliaia(frequenze[categoria], None)})"
        for categoria in categorie_boxplot
    ]

    # Crea la figura.
    fig, ax = plt.subplots(figsize=(12, 6))

    # Costruisce i boxplot secondo la regola di Tukey.
    # Gli outlier vengono nascosti soltanto nel grafico,
    # senza escluderli dal calcolo delle statistiche.
    boxplot = ax.boxplot(
        dati_boxplot,
        orientation="horizontal",
        tick_labels=etichette_boxplot,
        patch_artist=True,
        showfliers=False,
        whis=1.5,
        medianprops={
            "color": "#222222",
            "linewidth": 2.5
        }
    )

    # Colora le scatole in base alla categoria.
    for scatola, categoria in zip(
        boxplot["boxes"],
        categorie_boxplot
    ):

        scatola.set_facecolor(
            COLORI.get(categoria, "#999999")
        )

        scatola.set_alpha(0.75)

    # Posiziona in alto la categoria
    # con il prezzo mediano maggiore.
    ax.invert_yaxis()

    # Inserisce il titolo.
    ax.set_title(
        "Distribuzione dei prezzi di vendita "
        "per tipo di trasmissione",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    # Specifica l'unità dei prezzi.
    ax.set_xlabel("Prezzo di vendita (USD)")

    # Formatta l'asse orizzontale.
    ax.xaxis.set_major_formatter(
        FuncFormatter(formato_migliaia)
    )

    # Inserisce la griglia.
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)

    # Spiega la rappresentazione delle distribuzioni.
    fig.text(
        0.5,
        0.045,
        "Le scatole rappresentano il 50% centrale dei prezzi; "
        "la linea interna indica la mediana.",
        ha="center",
        fontsize=10
    )

    # Specifica il trattamento degli outlier.
    fig.text(
        0.5,
        0.02,
        "Gli outlier non sono visualizzati, ma rimangono "
        "inclusi nel calcolo delle statistiche.",
        ha="center",
        fontsize=10
    )

    # Organizza gli elementi della figura.
    fig.tight_layout(rect=[0, 0.09, 1, 1])

    # Salva il secondo grafico.
    file_boxplot = (
        cartella_risultati
        / "boxplot_prezzi_trasmissione.png"
    )

    fig.savefig(
        file_boxplot,
        dpi=200,
        bbox_inches="tight"
    )

    # Chiude la figura.
    plt.close(fig)


    # -----------------------------------------------------
    # 16. GRAFICO DEL CONFRONTO PER ANNO
    # -----------------------------------------------------

    # Genera il grafico soltanto se esistono anni
    # che soddisfano la soglia minima di vendite.
    file_confronto = None

    if anni_confrontabili:

        # Crea la figura.
        fig, ax = plt.subplots(figsize=(13, 6))

        # Rappresenta i prezzi mediani dei cambi automatici.
        ax.scatter(
            anni_confrontabili,
            mediane_automatico,
            color=COLORI["automatic"],
            marker="o",
            s=65,
            label="Cambio automatico"
        )

        # Rappresenta i prezzi mediani dei cambi manuali.
        ax.scatter(
            anni_confrontabili,
            mediane_manuale,
            color=COLORI["manual"],
            marker="s",
            s=65,
            label="Cambio manuale"
        )

        # I punti non vengono collegati da linee:
        # l'anno del modello non è la data della vendita.

        # Inserisce un titolo descrittivo.
        ax.set_title(
            "Confronto dei prezzi mediani tra cambio "
            "automatico e manuale per anno del modello",
            fontsize=14,
            fontweight="bold",
            pad=15
        )

        # Specifica le variabili rappresentate.
        ax.set_xlabel("Anno del modello del veicolo")
        ax.set_ylabel("Prezzo mediano di vendita (USD)")

        # Mostra gli anni inclusi nel confronto.
        ax.set_xticks(anni_confrontabili)
        ax.tick_params(axis="x", rotation=45)

        # Formatta l'asse verticale.
        ax.yaxis.set_major_formatter(
            FuncFormatter(formato_migliaia)
        )

        # Imposta l'origine dell'asse dei prezzi a zero.
        ax.set_ylim(bottom=0)

        # Inserisce la legenda e la griglia.
        ax.legend()
        ax.grid(alpha=0.25)
        ax.set_axisbelow(True)

        # Specifica il criterio di selezione degli anni.
        fig.text(
            0.5,
            0.02,
            f"Sono inclusi soltanto gli anni con almeno "
            f"{MINIMO_VENDITE_ANNO} vendite per ciascun tipo di cambio.",
            ha="center",
            fontsize=10
        )

        # Organizza gli elementi della figura.
        fig.tight_layout(rect=[0, 0.06, 1, 1])

        # Salva il terzo grafico.
        file_confronto = (
            cartella_risultati
            / "prezzo_trasmissione_per_anno.png"
        )

        fig.savefig(
            file_confronto,
            dpi=200,
            bbox_inches="tight"
        )

        # Chiude la figura.
        plt.close(fig)


    # -----------------------------------------------------
    # 17. CONFERMA DEL SALVATAGGIO
    # -----------------------------------------------------

    print("\nGrafici salvati in:")
    print(file_distribuzione)
    print(file_boxplot)

    # Mostra il percorso del terzo grafico
    # soltanto se è stato effettivamente generato.
    if file_confronto is not None:

        print(file_confronto)


# Esegue la funzione principale soltanto quando
# lo script viene avviato direttamente.
if __name__ == "__main__":
    main()
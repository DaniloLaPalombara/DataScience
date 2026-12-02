import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median, quantiles

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


# ---------------------------------------------------------
# 1. PARAMETRI DELL'ANALISI
# ---------------------------------------------------------

# Numero massimo di categorie rappresentate
# nei grafici delle frequenze e dei prezzi mediani.
NUMERO_CATEGORIE = 15

# Numero di categorie rappresentate nel boxplot.
# Limitiamo il numero per mantenere leggibile il grafico.
NUMERO_CATEGORIE_BOXPLOT = 10

# Numero minimo di vendite richiesto per includere
# una categoria nel confronto dei prezzi mediani.
MINIMO_VENDITE = 100


# ---------------------------------------------------------
# 2. FUNZIONI DI SUPPORTO
# ---------------------------------------------------------

def normalizza_nome(valore):
    """Uniforma le denominazioni delle carrozzerie."""

    # Elimina gli spazi esterni e quelli interni ripetuti.
    valore = " ".join(valore.split())

    # Converte il testo in minuscolo.
    # Ad esempio, "SUV" e "suv" diventano entrambi "suv".
    return valore.lower()


def formato_migliaia(valore, posizione):
    """Formatta i numeri con il punto delle migliaia."""

    return f"{valore:,.0f}".replace(",", ".")


def calcola_statistiche(prezzi):
    """Calcola le statistiche descrittive dei prezzi."""

    # Calcola i tre quartili utilizzando lo stesso metodo
    # adottato durante l'analisi generale dei prezzi.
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

    # Restituisce le statistiche in un dizionario.
    return {
        "vendite": len(prezzi),
        "minimo": min(prezzi),
        "massimo": max(prezzi),
        "media": mean(prezzi),
        "mediana": median(prezzi),
        "q1": q1,
        "q3": q3,
        "iqr": q3 - q1
    }


# ---------------------------------------------------------
# 3. FUNZIONE PER I DIAGRAMMI A BARRE
# ---------------------------------------------------------

def crea_grafico_barre(
    etichette,
    valori,
    titolo,
    etichetta_asse,
    nota,
    percorso
):
    """Crea e salva un diagramma a barre orizzontali."""

    # Crea la figura e gli assi del grafico.
    fig, ax = plt.subplots(figsize=(13, 8))

    # Evidenzia la categoria con il valore maggiore.
    colori = [
        "#174A7E" if indice == 0 else "#83B5DB"
        for indice in range(len(valori))
    ]

    # Crea le barre orizzontali.
    barre = ax.barh(
        etichette,
        valori,
        color=colori,
        edgecolor="white"
    )

    # Posiziona la categoria principale in alto.
    ax.invert_yaxis()

    # Inserisce il titolo descrittivo.
    ax.set_title(
        titolo,
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    # Specifica la variabile rappresentata sull'asse.
    ax.set_xlabel(etichetta_asse)

    # Formatta i valori numerici.
    ax.xaxis.set_major_formatter(
        FuncFormatter(formato_migliaia)
    )

    # Mostra il valore associato a ciascuna barra.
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

    # Inserisce una griglia leggera.
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)

    # Inserisce una nota esplicativa sotto il grafico.
    fig.text(
        0.5,
        0.02,
        nota,
        ha="center",
        fontsize=10,
        wrap=True
    )

    # Organizza gli elementi evitando sovrapposizioni.
    fig.tight_layout(rect=[0, 0.07, 1, 1])

    # Salva il grafico nella cartella dei risultati.
    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    # Chiude la figura liberando la memoria.
    plt.close(fig)


# ---------------------------------------------------------
# 4. FUNZIONE PRINCIPALE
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
    # 5. INIZIALIZZAZIONE DELLE STRUTTURE DATI
    # -----------------------------------------------------

    # Conta le vendite associate a ciascuna carrozzeria.
    frequenze_carrozzerie = Counter()

    # Raggruppa i prezzi di vendita per carrozzeria.
    prezzi_per_carrozzeria = defaultdict(list)

    # Conserva le denominazioni originali associate
    # a ciascuna categoria normalizzata.
    nomi_originali = defaultdict(set)

    # Conserva tutte le denominazioni originali distinte.
    categorie_originali = set()

    # Conserva separatamente i prezzi delle vendite
    # con carrozzeria disponibile e mancante.
    prezzi_disponibili = []
    prezzi_mancanti = []

    # Inizializza i contatori.
    totale_vendite = 0
    carrozzerie_mancanti = 0


    # -----------------------------------------------------
    # 6. LETTURA DEL DATASET
    # -----------------------------------------------------

    with percorso_csv.open(
        encoding="utf-8-sig",
        newline=""
    ) as file:

        # Permette di accedere ai campi tramite
        # il nome delle colonne del CSV.
        lettore = csv.DictReader(file)

        for vendita in lettore:

            # Incrementa il numero complessivo di vendite.
            totale_vendite += 1

            # Recupera la denominazione originale.
            carrozzeria_originale = vendita["body"]

            # Uniforma maiuscole, minuscole e spazi.
            carrozzeria = normalizza_nome(
                carrozzeria_originale
            )

            # Recupera il prezzo effettivo di vendita.
            # I prezzi sono già stati verificati
            # durante le analisi precedenti.
            prezzo = float(vendita["sellingprice"])

            # Gestisce separatamente le carrozzerie mancanti.
            if not carrozzeria:

                carrozzerie_mancanti += 1
                prezzi_mancanti.append(prezzo)

            else:

                # Conta la categoria normalizzata.
                frequenze_carrozzerie[carrozzeria] += 1

                # Raggruppa il prezzo per carrozzeria.
                prezzi_per_carrozzeria[carrozzeria].append(
                    prezzo
                )

                # Conserva la denominazione originale.
                categorie_originali.add(
                    carrozzeria_originale
                )

                nomi_originali[carrozzeria].add(
                    carrozzeria_originale
                )

                # Conserva il prezzo tra le vendite
                # con carrozzeria disponibile.
                prezzi_disponibili.append(prezzo)


    # -----------------------------------------------------
    # 7. CONTROLLI DI COERENZA
    # -----------------------------------------------------

    # Calcola il numero di vendite con carrozzeria disponibile.
    carrozzerie_disponibili = sum(
        frequenze_carrozzerie.values()
    )

    # Verifica che tutte le vendite siano state conteggiate.
    assert (
        carrozzerie_disponibili + carrozzerie_mancanti
        == totale_vendite
    ), "Errore nel conteggio delle carrozzerie."

    # Verifica che le frequenze corrispondano al numero
    # di prezzi conservati in ciascun gruppo.
    assert all(
        frequenze_carrozzerie[categoria]
        == len(prezzi_per_carrozzeria[categoria])
        for categoria in frequenze_carrozzerie
    ), "Errore nel raggruppamento dei prezzi."

    # Interrompe l'analisi se non sono presenti categorie.
    if not frequenze_carrozzerie:

        raise ValueError(
            "Nessuna carrozzeria disponibile nel dataset."
        )


    # -----------------------------------------------------
    # 8. VERIFICA DEI VALORI MANCANTI
    # -----------------------------------------------------

    print("\nANALISI DELLE TIPOLOGIE DI CARROZZERIA")
    print("-" * 75)

    print(f"Vendite complessive: {totale_vendite}")

    print(
        f"Vendite con carrozzeria disponibile: "
        f"{carrozzerie_disponibili}"
    )

    print(
        f"Vendite con carrozzeria mancante: "
        f"{carrozzerie_mancanti}"
    )

    print(
        f"Percentuale di valori mancanti: "
        f"{carrozzerie_mancanti / totale_vendite * 100:.2f}%"
    )

    print(
        f"Categorie originali distinte: "
        f"{len(categorie_originali)}"
    )

    print(
        f"Categorie normalizzate distinte: "
        f"{len(frequenze_carrozzerie)}"
    )


    # -----------------------------------------------------
    # 9. VERIFICA DELLE DENOMINAZIONI
    # -----------------------------------------------------

    # Individua le categorie con più forme di scrittura.
    varianti = {
        categoria: forme
        for categoria, forme in nomi_originali.items()
        if len(forme) > 1
    }

    print("\nVARIANTI DI SCRITTURA")
    print("-" * 75)

    print(
        f"Categorie con più forme di scrittura: "
        f"{len(varianti)}"
    )

    # Mostra le denominazioni ricondotte
    # alla stessa categoria normalizzata.
    for categoria, forme in sorted(varianti.items()):

        print(f"{categoria}: {sorted(forme)}")

    # Mostra tutte le categorie normalizzate
    # per individuare eventuali denominazioni alternative.
    print("\nELENCO COMPLETO DELLE CARROZZERIE")
    print("-" * 75)

    for categoria, numero in frequenze_carrozzerie.most_common():

        print(f"{categoria:<30} {numero:>12}")


    # -----------------------------------------------------
    # 10. CALCOLO DELLE STATISTICHE DESCRITTIVE
    # -----------------------------------------------------

    # Calcola le statistiche dei prezzi per ogni carrozzeria.
    statistiche = {
        categoria: calcola_statistiche(prezzi)
        for categoria, prezzi in prezzi_per_carrozzeria.items()
    }

    # Ordina le categorie per numero di vendite.
    carrozzerie_ordinate = frequenze_carrozzerie.most_common()

    print("\nSTATISTICHE DEI PREZZI PER CARROZZERIA")
    print("-" * 110)

    print(
        f"{'Carrozzeria':<24}"
        f"{'Vendite':>10}"
        f"{'Quota (%)':>12}"
        f"{'Media':>12}"
        f"{'Mediana':>12}"
        f"{'Q1':>12}"
        f"{'Q3':>12}"
        f"{'IQR':>12}"
    )

    # Mostra le statistiche di tutte le categorie.
    for categoria, numero in carrozzerie_ordinate:

        dati = statistiche[categoria]

        # Calcola la quota rispetto alle vendite
        # con carrozzeria disponibile.
        quota = numero / carrozzerie_disponibili * 100

        print(
            f"{categoria:<24}"
            f"{numero:>10}"
            f"{quota:>12.2f}"
            f"{dati['media']:>12.2f}"
            f"{dati['mediana']:>12.2f}"
            f"{dati['q1']:>12.2f}"
            f"{dati['q3']:>12.2f}"
            f"{dati['iqr']:>12.2f}"
        )


    # -----------------------------------------------------
    # 11. CARROZZERIE MAGGIORMENTE RAPPRESENTATE
    # -----------------------------------------------------

    # Seleziona le categorie più frequenti.
    carrozzerie_principali = carrozzerie_ordinate[
        :NUMERO_CATEGORIE
    ]

    # Calcola il numero complessivo delle vendite
    # appartenenti alle categorie selezionate.
    vendite_principali = sum(
        numero
        for categoria, numero in carrozzerie_principali
    )

    # Calcola la quota delle categorie selezionate.
    quota_principali = (
        vendite_principali
        / carrozzerie_disponibili
        * 100
    )

    print("\nCARROZZERIE MAGGIORMENTE RAPPRESENTATE")
    print("-" * 75)

    print(
        f"Vendite delle prime {len(carrozzerie_principali)} "
        f"categorie: {vendite_principali}"
    )

    print(
        f"Quota delle categorie principali: "
        f"{quota_principali:.2f}%"
    )


    # -----------------------------------------------------
    # 12. CONFRONTO DEI PREZZI MEDIANI
    # -----------------------------------------------------

    # Seleziona le categorie con almeno 100 vendite.
    categorie_ammesse = [
        categoria
        for categoria in statistiche
        if statistiche[categoria]["vendite"] >= MINIMO_VENDITE
    ]

    # Ordina le categorie per prezzo mediano decrescente.
    categorie_ammesse.sort(
        key=lambda categoria: statistiche[categoria]["mediana"],
        reverse=True
    )

    # Seleziona le categorie con i prezzi mediani più elevati.
    carrozzerie_piu_costose = categorie_ammesse[
        :NUMERO_CATEGORIE
    ]

    print("\nCARROZZERIE CON PREZZO MEDIANO PIU ELEVATO")
    print("-" * 75)

    print(f"Soglia minima di vendite: {MINIMO_VENDITE}")

    print(
        f"Categorie ammesse al confronto: "
        f"{len(categorie_ammesse)}"
    )

    print(
        f"Categorie escluse dal confronto: "
        f"{len(statistiche) - len(categorie_ammesse)}"
    )

    for categoria in carrozzerie_piu_costose:

        dati = statistiche[categoria]

        print(
            f"{categoria:<25}"
            f"{dati['vendite']:>12} vendite"
            f"{dati['mediana']:>15.2f} USD"
        )


    # -----------------------------------------------------
    # 13. CONFRONTO CON I VALORI MANCANTI
    # -----------------------------------------------------

    print("\nCARROZZERIA DISPONIBILE E MANCANTE")
    print("-" * 75)

    # Calcola il prezzo mediano delle vendite
    # con carrozzeria disponibile.
    mediana_disponibili = median(prezzi_disponibili)

    print(
        f"Prezzo mediano con carrozzeria disponibile: "
        f"{mediana_disponibili:.2f} USD"
    )

    # Calcola il prezzo mediano delle vendite
    # con carrozzeria mancante, se presenti.
    if prezzi_mancanti:

        mediana_mancanti = median(prezzi_mancanti)

        print(
            f"Prezzo mediano con carrozzeria mancante: "
            f"{mediana_mancanti:.2f} USD"
        )

        # Calcola la differenza tra le mediane.
        differenza = mediana_disponibili - mediana_mancanti

        print(
            f"Differenza tra le mediane: "
            f"{differenza:.2f} USD"
        )


    # -----------------------------------------------------
    # 14. GRAFICO DELLE CARROZZERIE PIU FREQUENTI
    # -----------------------------------------------------

    # Definisce il percorso del primo grafico.
    file_frequenze = (
        cartella_risultati
        / "carrozzerie_piu_vendute.png"
    )

    # Crea il diagramma delle frequenze.
    crea_grafico_barre(
        etichette=[
            categoria.title()
            for categoria, numero in carrozzerie_principali
        ],
        valori=[
            numero
            for categoria, numero in carrozzerie_principali
        ],
        titolo=(
            f"Le {len(carrozzerie_principali)} tipologie "
            "di carrozzeria maggiormente rappresentate"
        ),
        etichetta_asse="Numero di vendite",
        nota=(
            f"Le categorie rappresentate raccolgono "
            f"il {quota_principali:.2f}% delle vendite "
            "con carrozzeria disponibile."
        ),
        percorso=file_frequenze
    )


    # -----------------------------------------------------
    # 15. GRAFICO DEI PREZZI MEDIANI PER CARROZZERIA
    # -----------------------------------------------------

    # Definisce il percorso del secondo grafico.
    file_mediane = (
        cartella_risultati
        / "prezzo_mediano_per_carrozzeria.png"
    )

    # Genera il grafico soltanto se esistono categorie
    # che raggiungono la soglia minima di vendite.
    if carrozzerie_piu_costose:

        crea_grafico_barre(
            etichette=[
                categoria.title()
                for categoria in carrozzerie_piu_costose
            ],
            valori=[
                statistiche[categoria]["mediana"]
                for categoria in carrozzerie_piu_costose
            ],
            titolo=(
                f"Le {len(carrozzerie_piu_costose)} "
                "carrozzerie con prezzo mediano "
                "di vendita più elevato"
            ),
            etichetta_asse="Prezzo mediano di vendita (USD)",
            nota=(
                f"Confronto limitato alle categorie "
                f"con almeno {MINIMO_VENDITE} vendite."
            ),
            percorso=file_mediane
        )


    # -----------------------------------------------------
    # 16. PREPARAZIONE DEI DATI PER IL BOXPLOT
    # -----------------------------------------------------

    # Seleziona le dieci carrozzerie più frequenti.
    categorie_boxplot = [
        categoria
        for categoria, numero in carrozzerie_ordinate[
            :NUMERO_CATEGORIE_BOXPLOT
        ]
    ]

    # Ordina le categorie selezionate
    # per prezzo mediano decrescente.
    categorie_boxplot.sort(
        key=lambda categoria: statistiche[categoria]["mediana"],
        reverse=True
    )

    # Costruisce una lista contenente tutti i prezzi
    # delle vendite appartenenti a ciascuna categoria.
    dati_boxplot = [
        prezzi_per_carrozzeria[categoria]
        for categoria in categorie_boxplot
    ]

    # Costruisce le etichette riportando anche
    # il numero di osservazioni di ciascuna categoria.
    etichette_boxplot = [
        f"{categoria.title()} "
        f"(n={formato_migliaia(statistiche[categoria]['vendite'], None)})"
        for categoria in categorie_boxplot
    ]


    # -----------------------------------------------------
    # 17. ANALISI DEGLI OUTLIER
    # -----------------------------------------------------

    print("\nANALISI DEGLI OUTLIER PER CARROZZERIA")
    print("-" * 85)

    print(
        f"{'Carrozzeria':<25}"
        f"{'Vendite':>12}"
        f"{'Outlier':>12}"
        f"{'Quota (%)':>14}"
    )

    for categoria in categorie_boxplot:

        dati = statistiche[categoria]

        # Calcola i limiti secondo la regola di Tukey:
        # Q1 - 1.5 * IQR e Q3 + 1.5 * IQR.
        limite_inferiore = (
            dati["q1"] - 1.5 * dati["iqr"]
        )

        limite_superiore = (
            dati["q3"] + 1.5 * dati["iqr"]
        )

        # Conta i prezzi che si trovano oltre i limiti.
        numero_outlier = sum(
            prezzo < limite_inferiore
            or prezzo > limite_superiore
            for prezzo in prezzi_per_carrozzeria[categoria]
        )

        # Calcola la percentuale di outlier nel gruppo.
        quota_outlier = (
            numero_outlier / dati["vendite"] * 100
        )

        print(
            f"{categoria:<25}"
            f"{dati['vendite']:>12}"
            f"{numero_outlier:>12}"
            f"{quota_outlier:>14.2f}"
        )


    # -----------------------------------------------------
    # 18. CREAZIONE DEL BOXPLOT
    # -----------------------------------------------------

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
        "Distribuzione dei prezzi di vendita "
        "nelle carrozzerie più rappresentate",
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
        "Gli outlier non sono visualizzati, ma nessuna "
        "vendita è stata esclusa dal calcolo delle statistiche.",
        ha="center",
        fontsize=10
    )

    # Organizza gli elementi della figura.
    fig.tight_layout(rect=[0, 0.09, 1, 1])

    # Definisce il percorso del boxplot.
    file_boxplot = (
        cartella_risultati
        / "boxplot_prezzi_carrozzerie.png"
    )

    # Salva il grafico con una risoluzione di 200 DPI.
    fig.savefig(
        file_boxplot,
        dpi=200,
        bbox_inches="tight"
    )

    # Chiude la figura liberando la memoria.
    plt.close(fig)


    # -----------------------------------------------------
    # 19. CONFERMA DEL SALVATAGGIO
    # -----------------------------------------------------

    print("\nGrafici salvati in:")
    print(file_frequenze)

    if carrozzerie_piu_costose:
        print(file_mediane)

    print(file_boxplot)


# Esegue la funzione principale soltanto quando
# lo script viene avviato direttamente.
if __name__ == "__main__":
    main()
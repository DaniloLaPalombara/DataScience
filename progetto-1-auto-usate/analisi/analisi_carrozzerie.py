import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median, quantiles

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

if __package__:
    from .utilita_analisi import boxplot_prezzi_categorie, calcola_statistiche as statistiche_condivise, salva_figura
else:
    from utilita_analisi import boxplot_prezzi_categorie, calcola_statistiche as statistiche_condivise, salva_figura

if __package__:
    from .utilita_analisi import (
        crea_grafico_barre,
        formato_migliaia_obbligatoria as formato_migliaia,
        normalizza_nome,
    )
else:
    from utilita_analisi import (
        crea_grafico_barre,
        formato_migliaia_obbligatoria as formato_migliaia,
        normalizza_nome,
    )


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

def calcola_statistiche(prezzi):
    """Mantiene l’ordine storico dei campi delle carrozzerie."""
    statistiche = statistiche_condivise(prezzi)
    return {k: statistiche[k] for k in (
        "vendite", "minimo", "massimo", "media", "mediana", "q1", "q3", "iqr"
    )}


# ---------------------------------------------------------
# 3. FUNZIONE PER I DIAGRAMMI A BARRE
# ---------------------------------------------------------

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

    # Salva il boxplot senza escludere osservazioni dalle statistiche.
    file_boxplot = cartella_risultati / "boxplot_prezzi_carrozzerie.png"
    boxplot_prezzi_categorie(
        dati_boxplot, etichette_boxplot,
        "Distribuzione dei prezzi di vendita "
        "nelle carrozzerie più rappresentate",
        "Gli outlier non sono visualizzati, ma nessuna "
        "vendita è stata esclusa dal calcolo delle statistiche.",
        file_boxplot
    )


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

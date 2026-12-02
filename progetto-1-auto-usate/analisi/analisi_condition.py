import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


# ---------------------------------------------------------
# 1. CONVERSIONE DEI CODICI DI CONDITION
# ---------------------------------------------------------

def converti_condition(codice):
    """Converte un codice originale di condition nel punteggio adottato."""

    # Elimina eventuali spazi esterni al codice.
    codice = codice.strip()

    # Una cella vuota rappresenta un punteggio mancante.
    if codice == "":
        return None

    # I codici da "1" a "5" rappresentano punteggi interi.
    if codice in ("1", "2", "3", "4", "5"):
        return float(codice)

    # Nei codici osservati a due cifre, la seconda cifra
    # rappresenta i decimi del punteggio.
    # Per esempio, "11" diventa 1.1 e "49" diventa 4.9.
    if (
        len(codice) == 2
        and codice[0] in "1234"
        and codice[1] in "123456789"
    ):
        return int(codice) / 10

    # Interrompe l'esecuzione se viene individuato
    # un codice non previsto dalla convenzione adottata.
    raise ValueError(f"Codice condition inatteso: {codice!r}")


# ---------------------------------------------------------
# 2. FORMATTAZIONE DEI VALORI NEI GRAFICI
# ---------------------------------------------------------

def formato_migliaia(valore, posizione):
    """Formatta i numeri usando il punto per le migliaia."""

    return f"{valore:,.0f}".replace(",", ".")


def formato_punteggio(valore, posizione):
    """Formatta i punteggi usando la virgola decimale."""

    return f"{valore:.1f}".replace(".", ",")


# ---------------------------------------------------------
# 3. FUNZIONE PRINCIPALE
# ---------------------------------------------------------

def main():

    # Individua la cartella principale del progetto.
    cartella_progetto = Path(__file__).resolve().parents[1]

    # Definisce il percorso del dataset filtrato.
    percorso_csv = (
        cartella_progetto / "dati" / "vendite_filtrate.csv"
    )

    # Definisce la cartella in cui salvare i grafici.
    cartella_risultati = cartella_progetto / "risultati"

    # Crea la cartella dei risultati se non esiste.
    cartella_risultati.mkdir(exist_ok=True)


    # -----------------------------------------------------
    # 4. INIZIALIZZAZIONE DELLE STRUTTURE DATI
    # -----------------------------------------------------

    # Conta le occorrenze dei codici originali di condition.
    frequenze_codici = Counter()

    # Associa a ogni punteggio la lista dei prezzi
    # delle vendite che presentano quel punteggio.
    prezzi_per_punteggio = defaultdict(list)

    # Conserva separatamente i prezzi delle vendite
    # per le quali lo stato di conservazione è mancante.
    prezzi_condizione_mancante = []

    # Conserva i prezzi delle vendite con punteggio disponibile.
    prezzi_condizione_disponibile = []

    # Inizializza i contatori delle vendite.
    celle_vuote = 0
    totale_vendite = 0


    # -----------------------------------------------------
    # 5. LETTURA DEL DATASET
    # -----------------------------------------------------

    with percorso_csv.open(
        encoding="utf-8-sig",
        newline=""
    ) as file:

        # DictReader permette di accedere alle colonne
        # utilizzando direttamente il loro nome.
        lettore = csv.DictReader(file)

        for vendita in lettore:

            # Incrementa il numero complessivo di vendite.
            totale_vendite += 1

            # Recupera il codice originale di condition.
            codice = vendita["condition"].strip()

            # Recupera il prezzo effettivo di vendita.
            # La validità dei prezzi è già stata verificata
            # durante le precedenti analisi.
            prezzo = float(vendita["sellingprice"])

            # Converte il codice nel punteggio adottato.
            punteggio = converti_condition(codice)

            # Gestisce separatamente i valori mancanti.
            if punteggio is None:

                celle_vuote += 1

                prezzi_condizione_mancante.append(prezzo)

            else:

                # Conta il codice nella sua forma originale.
                frequenze_codici[codice] += 1

                # Raggruppa i prezzi per punteggio.
                prezzi_per_punteggio[punteggio].append(prezzo)

                # Conserva il prezzo tra quelli delle vendite
                # con stato di conservazione disponibile.
                prezzi_condizione_disponibile.append(prezzo)


    # -----------------------------------------------------
    # 6. VERIFICA DELLA SCALA DI CONDITION
    # -----------------------------------------------------

    # Converte le frequenze dei codici originali
    # nelle frequenze dei rispettivi punteggi.
    frequenze_punteggi = Counter()

    for codice, numero_vendite in frequenze_codici.items():

        punteggio = converti_condition(codice)

        frequenze_punteggi[punteggio] += numero_vendite

    # Costruisce i 41 livelli attesi, da 1.0 a 5.0,
    # con incrementi pari a 0.1.
    livelli_attesi = [
        decimi / 10
        for decimi in range(10, 51)
    ]

    # Verifica che tutti i livelli attesi siano presenti.
    scala_completa = (
        sorted(frequenze_punteggi) == livelli_attesi
    )

    # Calcola il numero di vendite con punteggio disponibile.
    vendite_valide = sum(frequenze_punteggi.values())

    # Controlla che tutte le vendite siano state conteggiate.
    assert (
        vendite_valide + celle_vuote == totale_vendite
    ), "Errore nel conteggio delle vendite."

    # Controlla la corrispondenza tra le frequenze
    # dei punteggi e i prezzi raggruppati.
    assert all(
        frequenze_punteggi[punteggio]
        == len(prezzi_per_punteggio[punteggio])
        for punteggio in frequenze_punteggi
    ), "Errore nel raggruppamento dei prezzi."

    # Interrompe l'analisi se non esistono punteggi validi.
    if vendite_valide == 0:
        raise ValueError("Nessun punteggio condition disponibile.")


    # -----------------------------------------------------
    # 7. RISULTATI DEI CONTROLLI ORIGINALI
    # -----------------------------------------------------

    print("\nVERIFICA DELLA VARIABILE CONDITION")
    print("-" * 70)

    print("Vendite complessive:", totale_vendite)
    print("Valori presenti:", sum(frequenze_codici.values()))
    print("Celle vuote:", celle_vuote)
    print("Valori distinti:", len(frequenze_codici))

    print("\nValore originale | Numero di vendite")

    # Mostra i codici originali in ordine di frequenza.
    for codice, numero_vendite in frequenze_codici.most_common():

        print(f"{codice!r} | {numero_vendite}")

    print()
    print("Scala completa da 1,0 a 5,0:", scala_completa)
    print("Vendite con punteggio convertito:", vendite_valide)
    print("Vendite con punteggio mancante:", celle_vuote)

    print(
        f"Percentuale di valori mancanti: "
        f"{celle_vuote / totale_vendite * 100:.2f}%"
    )


    # -----------------------------------------------------
    # 8. STATISTICHE DESCRITTIVE DEI PUNTEGGI
    # -----------------------------------------------------

    # Ordina i punteggi dal più basso al più alto.
    punteggi = sorted(frequenze_punteggi)

    # Calcola il numero di vendite per ciascun punteggio.
    conteggi = [
        frequenze_punteggi[punteggio]
        for punteggio in punteggi
    ]

    # Calcola il prezzo mediano di vendita per ogni punteggio.
    # La mediana limita l'influenza dei prezzi estremi.
    prezzi_mediani = [
        median(prezzi_per_punteggio[punteggio])
        for punteggio in punteggi
    ]

    # Calcola il punteggio medio ponderando ciascun
    # livello per il numero di vendite che lo presentano.
    punteggio_medio = sum(
        punteggio * frequenze_punteggi[punteggio]
        for punteggio in punteggi
    ) / vendite_valide

    # Ricostruisce l'elenco dei punteggi osservati
    # per calcolare la mediana della distribuzione.
    punteggi_osservati = list(
        frequenze_punteggi.elements()
    )

    punteggio_mediano = median(punteggi_osservati)

    # Individua il punteggio maggiormente rappresentato.
    punteggio_piu_frequente = max(
        punteggi,
        key=lambda punteggio: frequenze_punteggi[punteggio]
    )

    numero_piu_frequente = (
        frequenze_punteggi[punteggio_piu_frequente]
    )

    print("\nSTATISTICHE DELLO STATO DI CONSERVAZIONE")
    print("-" * 70)

    print(f"Punteggio minimo: {min(punteggi):.1f}")
    print(f"Punteggio massimo: {max(punteggi):.1f}")
    print(f"Punteggio medio: {punteggio_medio:.2f}")
    print(f"Punteggio mediano: {punteggio_mediano:.2f}")

    print(
        f"Punteggio più frequente: "
        f"{punteggio_piu_frequente:.1f}"
    )

    print(
        f"Vendite del punteggio più frequente: "
        f"{numero_piu_frequente}"
    )

    print(
        f"Quota del punteggio più frequente: "
        f"{numero_piu_frequente / vendite_valide * 100:.2f}%"
    )


    # -----------------------------------------------------
    # 9. RELAZIONE TRA CONDIZIONE E PREZZO
    # -----------------------------------------------------

    print("\nPREZZO MEDIANO PER PUNTEGGIO DI CONSERVAZIONE")
    print("-" * 70)

    print(
        f"{'Punteggio':<12}"
        f"{'Vendite':>12}"
        f"{'Quota (%)':>14}"
        f"{'Prezzo mediano (USD)':>24}"
    )

    # Mostra il numero di vendite, la quota percentuale
    # e il prezzo mediano associato a ciascun punteggio.
    for punteggio, conteggio, prezzo_mediano in zip(
        punteggi,
        conteggi,
        prezzi_mediani
    ):

        # La percentuale è riferita alle sole vendite
        # con stato di conservazione disponibile.
        quota = conteggio / vendite_valide * 100

        print(
            f"{punteggio:<12.1f}"
            f"{conteggio:>12}"
            f"{quota:>14.2f}"
            f"{prezzo_mediano:>24.2f}"
        )

    print("-" * 70)
    print(f"Totale vendite rappresentate: {sum(conteggi)}")


    # -----------------------------------------------------
    # 10. CONFRONTO DEI PUNTEGGI INTERI
    # -----------------------------------------------------

    # Evidenzia i cinque livelli interi della scala,
    # senza includere i punteggi decimali adiacenti.
    print("\nCONFRONTO DEI PUNTEGGI INTERI")
    print("-" * 70)

    for livello in range(1, 6):

        # Verifica che il livello sia presente.
        if livello in prezzi_per_punteggio:

            numero_vendite = len(
                prezzi_per_punteggio[livello]
            )

            prezzo_mediano = median(
                prezzi_per_punteggio[livello]
            )

            print(
                f"Condizione {livello}: "
                f"{numero_vendite} vendite, "
                f"prezzo mediano {prezzo_mediano:.2f} USD"
            )


    # -----------------------------------------------------
    # 11. ANALISI DELLE CONDIZIONI MANCANTI
    # -----------------------------------------------------

    # Calcola il prezzo mediano delle vendite
    # con stato di conservazione disponibile.
    mediana_disponibile = median(
        prezzi_condizione_disponibile
    )

    print("\nCONFRONTO CONDIZIONE DISPONIBILE E MANCANTE")
    print("-" * 70)

    print(
        f"Condizione disponibile: "
        f"{vendite_valide} vendite"
    )

    print(
        f"Prezzo mediano con condizione disponibile: "
        f"{mediana_disponibile:.2f} USD"
    )

    # Calcola il prezzo mediano delle vendite
    # prive dello stato di conservazione.
    if prezzi_condizione_mancante:

        mediana_mancante = median(
            prezzi_condizione_mancante
        )

        print(
            f"Condizione mancante: "
            f"{celle_vuote} vendite"
        )

        print(
            f"Prezzo mediano con condizione mancante: "
            f"{mediana_mancante:.2f} USD"
        )

        # La differenza permette di individuare
        # eventuali diversità tra i due gruppi.
        differenza_mediane = (
            mediana_disponibile - mediana_mancante
        )

        print(
            f"Differenza tra le mediane: "
            f"{differenza_mediane:.2f} USD"
        )


    # -----------------------------------------------------
    # 12. GRAFICO DELLA DISTRIBUZIONE DEI PUNTEGGI
    # -----------------------------------------------------

    # Crea una figura dedicata alla distribuzione
    # dello stato di conservazione.
    fig, ax = plt.subplots(figsize=(13, 6))

    # Evidenzia con un colore più scuro
    # il punteggio maggiormente rappresentato.
    colori = [
        "#174A7E"
        if punteggio == punteggio_piu_frequente
        else "#83B5DB"
        for punteggio in punteggi
    ]

    # Utilizza un diagramma a barre perché i punteggi
    # assumono 41 livelli discreti.
    ax.bar(
        punteggi,
        conteggi,
        width=0.085,
        color=colori,
        edgecolor="white"
    )

    # Inserisce un titolo descrittivo.
    ax.set_title(
        "Distribuzione dello stato di conservazione "
        "dei veicoli usati",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    # Specifica il significato dei due assi.
    ax.set_xlabel(
        "Punteggio di conservazione del veicolo (1-5)"
    )

    ax.set_ylabel("Numero di vendite")

    # Mostra un'etichetta ogni mezzo punto.
    ax.set_xticks([
        decimi / 10
        for decimi in range(10, 51, 5)
    ])

    # Applica la formattazione italiana dei numeri.
    ax.xaxis.set_major_formatter(
        FuncFormatter(formato_punteggio)
    )

    ax.yaxis.set_major_formatter(
        FuncFormatter(formato_migliaia)
    )

    # Inserisce una griglia orizzontale leggera
    # per facilitare il confronto tra le barre.
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)

    # Aggiunge spazio sopra la barra più alta.
    ax.set_ylim(0, max(conteggi) * 1.18)

    # Riporta il numero di vendite associato
    # al punteggio più frequente.
    ax.annotate(
        f"Punteggio "
        f"{formato_punteggio(punteggio_piu_frequente, None)}"
        f": {formato_migliaia(numero_piu_frequente, None)}"
        f" vendite",
        xy=(
            punteggio_piu_frequente,
            numero_piu_frequente
        ),
        xytext=(0, 10),
        textcoords="offset points",
        ha="center",
        fontweight="bold",
        color="#174A7E"
    )

    # Specifica quante vendite sono incluse nel grafico
    # e quante sono escluse perché prive del punteggio.
    fig.text(
        0.5,
        0.02,
        f"Vendite rappresentate: "
        f"{formato_migliaia(vendite_valide, None)}. "
        f"Condizione mancante: "
        f"{formato_migliaia(celle_vuote, None)} vendite.",
        ha="center",
        fontsize=10
    )

    # Adatta gli elementi della figura evitando sovrapposizioni.
    fig.tight_layout(rect=[0, 0.06, 1, 1])

    # Definisce il percorso del primo grafico.
    file_distribuzione = (
        cartella_risultati / "distribuzione_condition.png"
    )

    # Salva il grafico con una risoluzione di 200 DPI.
    fig.savefig(
        file_distribuzione,
        dpi=200,
        bbox_inches="tight"
    )

    # Chiude la figura liberando la memoria.
    plt.close(fig)


    # -----------------------------------------------------
    # 13. GRAFICO DEL PREZZO MEDIANO PER CONDIZIONE
    # -----------------------------------------------------

    # Crea una seconda figura dedicata alla relazione
    # tra condizione del veicolo e prezzo di vendita.
    fig, ax = plt.subplots(figsize=(13, 6))

    # La dimensione dei punti dipende dalla frequenza
    # del punteggio. I gruppi più numerosi sono quindi
    # immediatamente distinguibili da quelli meno numerosi.
    dimensioni = [
        20 + 150 * conteggio / max(conteggi)
        for conteggio in conteggi
    ]

    # Rappresenta il prezzo mediano di ogni punteggio
    # mediante un diagramma a dispersione.
    ax.scatter(
        punteggi,
        prezzi_mediani,
        s=dimensioni,
        color="#174A7E",
        alpha=0.80,
        edgecolors="white"
    )

    # Inserisce un titolo che chiarisce la relazione studiata.
    ax.set_title(
        "Prezzo mediano di vendita delle auto usate "
        "in base allo stato di conservazione",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    # Specifica le variabili e le rispettive unità.
    ax.set_xlabel(
        "Punteggio di conservazione del veicolo (1-5)"
    )

    ax.set_ylabel("Prezzo mediano di vendita (USD)")

    # Mostra i principali livelli della scala.
    ax.set_xticks([
        decimi / 10
        for decimi in range(10, 51, 5)
    ])

    # Formatta i valori degli assi.
    ax.xaxis.set_major_formatter(
        FuncFormatter(formato_punteggio)
    )

    ax.yaxis.set_major_formatter(
        FuncFormatter(formato_migliaia)
    )

    # Imposta i limiti dell'asse orizzontale
    # lasciando spazio ai punti estremi.
    ax.set_xlim(0.9, 5.1)

    # L'asse verticale parte da zero.
    ax.set_ylim(
        0,
        max(prezzi_mediani) * 1.15
    )

    # Inserisce una griglia per facilitare la lettura.
    ax.grid(alpha=0.25)
    ax.set_axisbelow(True)

    # Spiega il significato della dimensione dei punti.
    fig.text(
        0.5,
        0.02,
        "Ogni punto rappresenta il prezzo mediano di un "
        "punteggio. I punti più grandi indicano gruppi "
        "con più vendite.",
        ha="center",
        fontsize=10
    )

    # Adatta la disposizione degli elementi.
    fig.tight_layout(rect=[0, 0.06, 1, 1])

    # Definisce il percorso del secondo grafico.
    file_prezzi = (
        cartella_risultati
        / "prezzo_mediano_per_condition.png"
    )

    # Salva il grafico nella cartella dei risultati.
    fig.savefig(
        file_prezzi,
        dpi=200,
        bbox_inches="tight"
    )

    # Chiude la figura.
    plt.close(fig)


    # -----------------------------------------------------
    # 14. CONFERMA DEL SALVATAGGIO
    # -----------------------------------------------------

    print("\nGrafici salvati in:")
    print(file_distribuzione)
    print(file_prezzi)


# Esegue la funzione principale soltanto quando
# il file viene avviato direttamente.
if __name__ == "__main__":
    main()
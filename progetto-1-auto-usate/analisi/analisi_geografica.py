import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median, quantiles

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


# ---------------------------------------------------------
# 1. PARAMETRI DELL'ANALISI
# ---------------------------------------------------------

# Numero massimo di stati rappresentati nei diagrammi a barre.
NUMERO_STATI = 15

# Numero di stati rappresentati nel boxplot.
NUMERO_STATI_BOXPLOT = 10

# Numero minimo di vendite richiesto per includere
# uno stato nella classifica dei prezzi mediani.
MINIMO_VENDITE = 100


# ---------------------------------------------------------
# 2. DIZIONARIO DEI CODICI GEOGRAFICI
# ---------------------------------------------------------

# Associa i codici postali dei 50 stati americani
# ai rispettivi nomi estesi.
# Include anche il Distretto di Columbia.
#
# Eventuali codici differenti verranno segnalati,
# ma non saranno eliminati automaticamente.

NOMI_STATI = {
    "al": "Alabama",
    "ak": "Alaska",
    "az": "Arizona",
    "ar": "Arkansas",
    "ca": "California",
    "co": "Colorado",
    "ct": "Connecticut",
    "de": "Delaware",
    "dc": "District of Columbia",
    "fl": "Florida",
    "ga": "Georgia",
    "hi": "Hawaii",
    "id": "Idaho",
    "il": "Illinois",
    "in": "Indiana",
    "ia": "Iowa",
    "ks": "Kansas",
    "ky": "Kentucky",
    "la": "Louisiana",
    "me": "Maine",
    "md": "Maryland",
    "ma": "Massachusetts",
    "mi": "Michigan",
    "mn": "Minnesota",
    "ms": "Mississippi",
    "mo": "Missouri",
    "mt": "Montana",
    "ne": "Nebraska",
    "nv": "Nevada",
    "nh": "New Hampshire",
    "nj": "New Jersey",
    "nm": "New Mexico",
    "ny": "New York",
    "nc": "North Carolina",
    "nd": "North Dakota",
    "oh": "Ohio",
    "ok": "Oklahoma",
    "or": "Oregon",
    "pa": "Pennsylvania",
    "ri": "Rhode Island",
    "sc": "South Carolina",
    "sd": "South Dakota",
    "tn": "Tennessee",
    "tx": "Texas",
    "ut": "Utah",
    "vt": "Vermont",
    "va": "Virginia",
    "wa": "Washington",
    "wv": "West Virginia",
    "wi": "Wisconsin",
    "wy": "Wyoming"
}


# ---------------------------------------------------------
# 3. FUNZIONI DI SUPPORTO
# ---------------------------------------------------------

def normalizza_stato(valore):
    """Uniforma la scrittura dei codici geografici."""

    # Elimina gli spazi esterni e interni ripetuti.
    valore = " ".join(valore.split())

    # Converte il codice in minuscolo.
    return valore.lower()


def nome_stato(codice):
    """Restituisce il nome esteso dello stato."""

    # Se il codice non appartiene al dizionario,
    # restituisce il codice stesso in maiuscolo.
    return NOMI_STATI.get(codice, codice.upper())


def formato_migliaia(valore, posizione=None):
    """Formatta i numeri con il punto delle migliaia."""

    return f"{valore:,.0f}".replace(",", ".")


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


def mediana_o_mancante(valori):
    """Calcola la mediana se sono presenti osservazioni."""

    # Restituisce None quando la lista è vuota,
    # evitando di calcolare la mediana di un gruppo vuoto.
    return median(valori) if valori else None


def formatta_valore(valore):
    """Formatta i valori numerici mostrati nel terminale."""

    if valore is None:
        return "N/D"

    return f"{valore:.2f}"


# ---------------------------------------------------------
# 4. FUNZIONE PER I DIAGRAMMI A BARRE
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

    # Crea la figura.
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

    # Specifica la variabile rappresentata.
    ax.set_xlabel(etichetta_asse)

    # Formatta i valori dell'asse orizzontale.
    ax.xaxis.set_major_formatter(
        FuncFormatter(formato_migliaia)
    )

    # Riporta il valore numerico accanto a ogni barra.
    ax.bar_label(
        barre,
        labels=[
            formato_migliaia(valore)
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

    # Inserisce una nota esplicativa.
    fig.text(
        0.5,
        0.02,
        nota,
        ha="center",
        fontsize=10,
        wrap=True
    )

    # Organizza gli elementi della figura.
    fig.tight_layout(rect=[0, 0.07, 1, 1])

    # Salva il grafico con una risoluzione di 200 DPI.
    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    # Chiude la figura liberando la memoria.
    plt.close(fig)


# ---------------------------------------------------------
# 5. FUNZIONE PRINCIPALE E PERCORSI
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
    # 6. INIZIALIZZAZIONE DELLE STRUTTURE DATI
    # -----------------------------------------------------

    # Conta il numero di vendite per codice geografico.
    frequenze_stati = Counter()

    # Raggruppa i prezzi di vendita per stato.
    prezzi_per_stato = defaultdict(list)

    # Raggruppa gli anni dei modelli per stato.
    anni_per_stato = defaultdict(list)

    # Raggruppa le letture del contachilometri per stato.
    percorrenze_per_stato = defaultdict(list)

    # Conserva le denominazioni originali.
    nomi_originali = defaultdict(set)

    # Conta i codici che non appartengono
    # al dizionario degli stati americani.
    codici_non_riconosciuti = Counter()

    # Inizializza i contatori complessivi.
    totale_vendite = 0
    stati_mancanti = 0


    # -----------------------------------------------------
    # 7. LETTURA DEL DATASET
    # -----------------------------------------------------

    with percorso_csv.open(
        encoding="utf-8-sig",
        newline=""
    ) as file:

        # Permette di accedere ai campi tramite
        # il nome delle colonne del dataset.
        lettore = csv.DictReader(file)

        for vendita in lettore:

            # Incrementa il numero complessivo di vendite.
            totale_vendite += 1

            # Recupera il codice geografico originale.
            stato_originale = vendita["state"]

            # Uniforma la scrittura del codice.
            stato = normalizza_stato(stato_originale)

            # Conta separatamente le celle vuote.
            if not stato:

                stati_mancanti += 1
                continue

            # Conta la vendita associata allo stato.
            frequenze_stati[stato] += 1

            # Conserva la denominazione originale.
            nomi_originali[stato].add(stato_originale)

            # Verifica se il codice appartiene
            # agli stati americani conosciuti.
            #
            # I codici non riconosciuti vengono segnalati,
            # ma rimangono nelle statistiche del terminale.
            if stato not in NOMI_STATI:

                codici_non_riconosciuti[stato] += 1

            # Recupera il prezzo di vendita.
            # Tutti i prezzi sono già stati verificati.
            prezzo = float(vendita["sellingprice"])

            prezzi_per_stato[stato].append(prezzo)

            # Recupera l'anno del modello.
            # L'analisi precedente ha confermato
            # che tutti gli anni sono interi e positivi.
            anno = int(vendita["year"])

            anni_per_stato[stato].append(anno)

            # Recupera la lettura del contachilometri.
            valore_odometer = vendita["odometer"].strip()

            # Conserva soltanto le letture disponibili.
            # Non imputiamo valori durante questa analisi.
            if valore_odometer:

                percorrenza = float(valore_odometer)

                percorrenze_per_stato[stato].append(
                    percorrenza
                )


    # -----------------------------------------------------
    # 8. CONTROLLI DI COERENZA
    # -----------------------------------------------------

    # Calcola il numero di vendite con codice disponibile.
    stati_disponibili = sum(frequenze_stati.values())

    # Verifica che tutte le vendite siano state conteggiate.
    assert (
        stati_disponibili + stati_mancanti
        == totale_vendite
    ), "Errore nel conteggio geografico."

    # Verifica la corrispondenza tra le frequenze
    # e il numero di prezzi di ciascun gruppo.
    assert all(
        frequenze_stati[stato]
        == len(prezzi_per_stato[stato])
        for stato in frequenze_stati
    ), "Errore nel raggruppamento dei prezzi."

    # Individua i codici geografici riconosciuti.
    stati_riconosciuti = [
        stato
        for stato in frequenze_stati
        if stato in NOMI_STATI
    ]

    # Calcola il numero di vendite associate
    # a codici geografici riconosciuti.
    vendite_stati_riconosciuti = sum(
        frequenze_stati[stato]
        for stato in stati_riconosciuti
    )

    # Calcola il numero di vendite associate
    # a codici non presenti nel dizionario.
    vendite_non_riconosciute = sum(
        codici_non_riconosciuti.values()
    )

    # Verifica la suddivisione dei codici disponibili.
    assert (
        vendite_stati_riconosciuti + vendite_non_riconosciute
        == stati_disponibili
    ), "Errore nella verifica dei codici geografici."


    # -----------------------------------------------------
    # 9. VERIFICA DELLA QUALITA' DEI DATI
    # -----------------------------------------------------

    print("\nANALISI GEOGRAFICA DELLE VENDITE")
    print("-" * 80)

    print(f"Vendite complessive: {totale_vendite}")

    print(f"Codice geografico disponibile: {stati_disponibili}")
    print(f"Codice geografico mancante: {stati_mancanti}")

    print(
        f"Percentuale di valori mancanti: "
        f"{stati_mancanti / totale_vendite * 100:.2f}%"
    )

    print(
        f"Codici originali distinti: "
        f"{sum(len(nomi) for nomi in nomi_originali.values())}"
    )

    print(
        f"Codici normalizzati distinti: "
        f"{len(frequenze_stati)}"
    )

    print(
        f"Codici USA riconosciuti: "
        f"{len(stati_riconosciuti)}"
    )

    print(
        f"Vendite con codice USA riconosciuto: "
        f"{vendite_stati_riconosciuti}"
    )

    print(
        f"Vendite con codice non riconosciuto: "
        f"{vendite_non_riconosciute}"
    )


    # -----------------------------------------------------
    # 10. CONTROLLO DEI CODICI NON RICONOSCIUTI
    # -----------------------------------------------------

    print("\nCODICI NON RICONOSCIUTI")
    print("-" * 80)

    # Mostra eventuali codici che non appartengono
    # al dizionario geografico utilizzato.
    if codici_non_riconosciuti:

        for codice, numero in (
            codici_non_riconosciuti.most_common()
        ):

            print(
                f"{codice!r}: "
                f"{numero} vendite"
            )

    else:

        print("Tutti i codici disponibili sono riconosciuti.")

    # Mostra eventuali differenze di scrittura.
    print("\nVARIANTI DI SCRITTURA")
    print("-" * 80)

    varianti = {
        stato: nomi
        for stato, nomi in nomi_originali.items()
        if len(nomi) > 1
    }

    print(f"Codici con più forme di scrittura: {len(varianti)}")

    for stato, nomi in sorted(varianti.items()):

        print(f"{stato}: {sorted(nomi)}")


    # -----------------------------------------------------
    # 11. CALCOLO DELLE STATISTICHE PER STATO
    # -----------------------------------------------------

    # Calcola le statistiche dei prezzi per ogni codice.
    statistiche = {
        stato: calcola_statistiche(prezzi)
        for stato, prezzi in prezzi_per_stato.items()
    }

    print("\nSTATISTICHE GEOGRAFICHE DELLE VENDITE")
    print("-" * 135)

    print(
        f"{'Codice':<8}"
        f"{'Stato':<25}"
        f"{'Vendite':>10}"
        f"{'Quota (%)':>12}"
        f"{'Media USD':>14}"
        f"{'Mediana USD':>14}"
        f"{'Q1':>12}"
        f"{'Q3':>12}"
        f"{'IQR':>12}"
    )

    # Mostra tutti i codici disponibili,
    # compresi quelli non riconosciuti.
    for stato, numero in frequenze_stati.most_common():

        dati = statistiche[stato]

        # Calcola la quota rispetto alle vendite
        # con codice geografico disponibile.
        quota = numero / stati_disponibili * 100

        print(
            f"{stato.upper():<8}"
            f"{nome_stato(stato):<25}"
            f"{numero:>10}"
            f"{quota:>12.2f}"
            f"{dati['media']:>14.2f}"
            f"{dati['mediana']:>14.2f}"
            f"{dati['q1']:>12.2f}"
            f"{dati['q3']:>12.2f}"
            f"{dati['iqr']:>12.2f}"
        )


    # -----------------------------------------------------
    # 12. STATI MAGGIORMENTE RAPPRESENTATI
    # -----------------------------------------------------

    # Ordina gli stati USA riconosciuti
    # per numero di vendite decrescente.
    stati_ordinati = sorted(
        stati_riconosciuti,
        key=lambda stato: frequenze_stati[stato],
        reverse=True
    )

    # Interrompe l'analisi grafica se non sono presenti
    # codici geografici riconosciuti.
    if not stati_ordinati:

        print("Nessuno stato USA riconosciuto.")
        return

    # Seleziona i primi 15 stati.
    stati_principali = stati_ordinati[:NUMERO_STATI]

    # Calcola le vendite complessive degli stati selezionati.
    vendite_principali = sum(
        frequenze_stati[stato]
        for stato in stati_principali
    )

    # Calcola la quota rispetto alle vendite
    # con codice USA riconosciuto.
    quota_principali = (
        vendite_principali
        / vendite_stati_riconosciuti
        * 100
    )

    print("\nSTATI MAGGIORMENTE RAPPRESENTATI")
    print("-" * 80)

    for stato in stati_principali:

        print(
            f"{nome_stato(stato):<25}"
            f"{frequenze_stati[stato]:>12}"
        )

    print(
        f"\nVendite dei primi {len(stati_principali)} stati: "
        f"{vendite_principali}"
    )

    print(
        f"Quota sul totale delle vendite con codice USA: "
        f"{quota_principali:.2f}%"
    )


    # -----------------------------------------------------
    # 13. CONFRONTO DEI PREZZI MEDIANI PER STATO
    # -----------------------------------------------------

    # Seleziona gli stati con almeno 100 vendite.
    stati_ammessi = [
        stato
        for stato in stati_riconosciuti
        if frequenze_stati[stato] >= MINIMO_VENDITE
    ]

    # Ordina gli stati per prezzo mediano decrescente.
    stati_ammessi.sort(
        key=lambda stato: statistiche[stato]["mediana"],
        reverse=True
    )

    # Seleziona gli stati con prezzo mediano più elevato.
    stati_piu_costosi = stati_ammessi[:NUMERO_STATI]

    print("\nSTATI CON PREZZO MEDIANO PIU ELEVATO")
    print("-" * 80)

    print(f"Soglia minima di vendite: {MINIMO_VENDITE}")
    print(f"Stati ammessi: {len(stati_ammessi)}")

    print(
        f"Stati esclusi per numerosita insufficiente: "
        f"{len(stati_riconosciuti) - len(stati_ammessi)}"
    )

    for stato in stati_piu_costosi:

        print(
            f"{nome_stato(stato):<25}"
            f"{frequenze_stati[stato]:>12} vendite"
            f"{statistiche[stato]['mediana']:>15.2f} USD"
        )

    # Mostra anche gli stati con prezzo mediano più basso.
    print("\nSTATI CON PREZZO MEDIANO PIU BASSO")
    print("-" * 80)

    stati_meno_costosi = sorted(
        stati_ammessi,
        key=lambda stato: statistiche[stato]["mediana"]
    )[:5]

    for stato in stati_meno_costosi:

        print(
            f"{nome_stato(stato):<25}"
            f"{frequenze_stati[stato]:>12} vendite"
            f"{statistiche[stato]['mediana']:>15.2f} USD"
        )


    # -----------------------------------------------------
    # 14. CONFRONTO DELLE CARATTERISTICHE DEI VEICOLI
    # -----------------------------------------------------

    # Studia anno, percorrenza e prezzo nei 15 stati
    # maggiormente rappresentati.
    #
    # Questo confronto aiuta a interpretare le differenze
    # geografiche osservate nei prezzi di vendita.

    print("\nCARATTERISTICHE DEI VEICOLI PER STATO")
    print("-" * 120)

    print(
        f"{'Stato':<25}"
        f"{'Vendite':>12}"
        f"{'Anno mediano':>16}"
        f"{'Odometer N':>14}"
        f"{'Odometer mediano':>20}"
        f"{'Prezzo mediano':>20}"
    )

    for stato in stati_principali:

        # Calcola l'anno mediano del modello.
        anno_mediano = mediana_o_mancante(
            anni_per_stato[stato]
        )

        # Calcola la percorrenza mediana utilizzando
        # soltanto le letture effettivamente disponibili.
        percorrenza_mediana = mediana_o_mancante(
            percorrenze_per_stato[stato]
        )

        numero_percorrenze = len(
            percorrenze_per_stato[stato]
        )

        prezzo_mediano = statistiche[stato]["mediana"]

        print(
            f"{nome_stato(stato):<25}"
            f"{frequenze_stati[stato]:>12}"
            f"{formatta_valore(anno_mediano):>16}"
            f"{numero_percorrenze:>14}"
            f"{formatta_valore(percorrenza_mediana):>20}"
            f"{prezzo_mediano:>20.2f}"
        )


    # -----------------------------------------------------
    # 15. GRAFICO DELLE VENDITE PER STATO
    # -----------------------------------------------------

    # Definisce il percorso del primo grafico.
    file_frequenze = (
        cartella_risultati
        / "vendite_per_stato.png"
    )

    # Crea il diagramma delle frequenze geografiche.
    crea_grafico_barre(
        etichette=[
            nome_stato(stato)
            for stato in stati_principali
        ],
        valori=[
            frequenze_stati[stato]
            for stato in stati_principali
        ],
        titolo=(
            f"I {len(stati_principali)} stati americani "
            "con il maggior numero di vendite nel dataset"
        ),
        etichetta_asse="Numero di vendite",
        nota=(
            f"Gli stati rappresentati raccolgono "
            f"il {quota_principali:.2f}% delle vendite "
            "con codice geografico USA riconosciuto."
        ),
        percorso=file_frequenze
    )


    # -----------------------------------------------------
    # 16. GRAFICO DEI PREZZI MEDIANI PER STATO
    # -----------------------------------------------------

    # Definisce il percorso del secondo grafico.
    file_prezzi = (
        cartella_risultati
        / "prezzo_mediano_per_stato.png"
    )

    # Genera il grafico se sono presenti stati
    # che soddisfano la soglia minima.
    if stati_piu_costosi:

        crea_grafico_barre(
            etichette=[
                nome_stato(stato)
                for stato in stati_piu_costosi
            ],
            valori=[
                statistiche[stato]["mediana"]
                for stato in stati_piu_costosi
            ],
            titolo=(
                f"I {len(stati_piu_costosi)} stati americani "
                "con il prezzo mediano di vendita più elevato"
            ),
            etichetta_asse="Prezzo mediano di vendita (USD)",
            nota=(
                f"Confronto limitato agli stati "
                f"con almeno {MINIMO_VENDITE} vendite."
            ),
            percorso=file_prezzi
        )


    # -----------------------------------------------------
    # 17. PREPARAZIONE DEL BOXPLOT
    # -----------------------------------------------------

    # Seleziona i dieci stati più rappresentati.
    stati_boxplot = stati_ordinati[
        :NUMERO_STATI_BOXPLOT
    ]

    # Ordina gli stati per prezzo mediano decrescente.
    stati_boxplot.sort(
        key=lambda stato: statistiche[stato]["mediana"],
        reverse=True
    )

    # Recupera tutti i prezzi di ciascuno stato.
    dati_boxplot = [
        prezzi_per_stato[stato]
        for stato in stati_boxplot
    ]

    # Costruisce le etichette mostrando anche
    # il numero di vendite dello stato.
    etichette_boxplot = [
        f"{nome_stato(stato)} "
        f"(n={formato_migliaia(frequenze_stati[stato])})"
        for stato in stati_boxplot
    ]


    # -----------------------------------------------------
    # 18. CREAZIONE DEL BOXPLOT GEOGRAFICO
    # -----------------------------------------------------

    # Crea la figura.
    fig, ax = plt.subplots(figsize=(13, 8))

    # Costruisce i boxplot utilizzando tutti i prezzi.
    # Gli outlier vengono nascosti soltanto nel grafico.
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

    # Posiziona in alto lo stato con mediana maggiore.
    ax.invert_yaxis()

    # Inserisce un titolo descrittivo.
    ax.set_title(
        "Distribuzione dei prezzi di vendita "
        "negli stati americani più rappresentati",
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

    # Inserisce una griglia verticale.
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)

    # Spiega il significato delle scatole.
    fig.text(
        0.5,
        0.045,
        "La scatola rappresenta il 50% centrale dei prezzi; "
        "la linea scura indica la mediana.",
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

    # Definisce il percorso del terzo grafico.
    file_boxplot = (
        cartella_risultati
        / "boxplot_prezzi_per_stato.png"
    )

    # Salva il grafico con una risoluzione di 200 DPI.
    fig.savefig(
        file_boxplot,
        dpi=200,
        bbox_inches="tight"
    )

    # Chiude la figura.
    plt.close(fig)


    # -----------------------------------------------------
    # 19. CONFERMA DEL SALVATAGGIO
    # -----------------------------------------------------

    print("\nGrafici salvati in:")
    print(file_frequenze)

    if stati_piu_costosi:

        print(file_prezzi)

    print(file_boxplot)


# Esegue la funzione principale soltanto quando
# lo script viene avviato direttamente.
if __name__ == "__main__":
    main()
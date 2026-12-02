import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.cm import ScalarMappable
from matplotlib.patches import Polygon, Patch
from matplotlib.ticker import FuncFormatter

import shapefile


# ---------------------------------------------------------
# 1. PARAMETRI DELL'ANALISI
# ---------------------------------------------------------

# Numero minimo di vendite richiesto per rappresentare
# il prezzo mediano di uno stato.
# Manteniamo la stessa soglia dell'analisi geografica.
MINIMO_VENDITE = 100

# Definisce i codici dei 50 stati americani.
# Include anche il Distretto di Columbia.
CODICI_USA = set(
    """
    AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN
    IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH
    NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT
    VT VA WA WV WI WY
    """.split()
)

# Colore degli stati senza osservazioni nel dataset.
COLORE_SENZA_DATI = "#E5E7EB"

# Colore degli stati con osservazioni insufficienti
# per rappresentare il prezzo mediano.
COLORE_INSUFFICIENTE = "#D6B77A"


# ---------------------------------------------------------
# 2. FUNZIONI DI SUPPORTO
# ---------------------------------------------------------

def formato_migliaia(valore, posizione=None):
    """Formatta i numeri con il punto delle migliaia."""

    return f"{valore:,.0f}".replace(",", ".")


def normalizza_stato(valore):
    """Uniforma i codici geografici in maiuscolo."""

    return " ".join(valore.split()).upper()


# ---------------------------------------------------------
# 3. LETTURA DELLE GEOMETRIE GEOGRAFICHE
# ---------------------------------------------------------

def leggi_geometrie(percorso_shapefile):
    """Legge i poligoni geografici degli stati americani."""

    # Crea un dizionario che associa a ogni codice
    # dello stato i rispettivi poligoni geografici.
    geometrie = defaultdict(list)

    # Apre il file geografico utilizzando PyShp.
    with shapefile.Reader(str(percorso_shapefile)) as lettore:

        # Scorre i record geografici e le loro geometrie.
        for elemento in lettore.iterShapeRecords():

            # STUSPS è il campo contenente
            # l'abbreviazione postale dello stato.
            codice = elemento.record.as_dict()["STUSPS"]

            # Mantiene soltanto i 50 stati americani
            # e il Distretto di Columbia.
            if codice not in CODICI_USA:

                continue

            # Recupera la geometria dello stato.
            forma = elemento.shape

            # Uno stato può essere costituito
            # da più poligoni, ad esempio in presenza
            # di isole o territori separati.
            punti = forma.points

            # Individua gli indici iniziali
            # delle diverse parti della geometria.
            parti = list(forma.parts) + [len(punti)]

            # Estrae separatamente ciascun poligono.
            for inizio, fine in zip(parti, parti[1:]):

                poligono = punti[inizio:fine]

                # Conserva soltanto geometrie
                # con un numero sufficiente di punti.
                if len(poligono) >= 3:

                    geometrie[codice].append(poligono)

    # Restituisce le geometrie associate agli stati.
    return geometrie


# ---------------------------------------------------------
# 4. FUNZIONE PER DISEGNARE GLI STATI
# ---------------------------------------------------------

def disegna_stati(
    ax,
    geometrie,
    valori,
    frequenze,
    scala_colori,
    normalizzazione,
    modalita,
    codici
):
    """Disegna i poligoni utilizzando i colori dei dati."""

    # Scorre gli stati richiesti.
    for codice in codici:

        # Verifica la disponibilità della geometria.
        if codice not in geometrie:

            continue

        # Gli stati senza osservazioni
        # vengono rappresentati in grigio.
        if frequenze.get(codice, 0) == 0:

            colore = COLORE_SENZA_DATI

        # Nella mappa dei prezzi distinguiamo gli stati
        # con meno di 100 vendite.
        elif (
            modalita == "prezzi"
            and frequenze[codice] < MINIMO_VENDITE
        ):

            colore = COLORE_INSUFFICIENTE

        else:

            # Associa il valore numerico
            # alla corrispondente intensità del colore.
            colore = scala_colori(
                normalizzazione(valori[codice])
            )

        # Disegna ciascuna parte dello stato.
        for punti in geometrie[codice]:

            poligono = Polygon(
                punti,
                closed=True,
                facecolor=colore,
                edgecolor="white",
                linewidth=0.7
            )

            ax.add_patch(poligono)

    # Rimuove gli assi cartesiani:
    # in una mappa tematica non sono necessari.
    ax.set_axis_off()


# ---------------------------------------------------------
# 5. FUNZIONE PER CREARE UNA MAPPA TEMATICA
# ---------------------------------------------------------

def crea_mappa(
    geometrie,
    valori,
    frequenze,
    titolo,
    etichetta_colore,
    nome_file,
    cartella_risultati,
    modalita
):
    """Crea e salva una mappa tematica degli Stati Uniti."""

    # Seleziona i valori utilizzabili
    # per costruire la scala cromatica.
    if modalita == "prezzi":

        valori_validi = [
            valore
            for codice, valore in valori.items()
            if frequenze[codice] >= MINIMO_VENDITE
        ]

        # Utilizza una scala cromatica verde
        # per rappresentare i prezzi mediani.
        scala_colori = plt.get_cmap("Greens")

    else:

        valori_validi = list(valori.values())

        # Utilizza una porzione della scala cromatica blu,
        # escludendo le tonalità troppo vicine al bianco.
        # In questo modo anche gli stati con poche vendite
        # rimangono distinguibili dallo sfondo.
        scala_originale = plt.get_cmap("Blues")

        scala_colori = mcolors.LinearSegmentedColormap.from_list(
            "Blues_personalizzata",
            scala_originale(
                [0.25, 0.40, 0.55, 0.70, 0.85, 1.0]
            )
        )

    # Interrompe la funzione se non esistono dati.
    if not valori_validi:

        raise ValueError(
            "Nessun valore disponibile per la mappa."
        )

    # Costruisce una scala lineare da zero
    # al massimo valore osservato.
    normalizzazione = mcolors.Normalize(
        vmin=0,
        vmax=max(valori_validi)
    )

    # Crea la figura complessiva.
    fig = plt.figure(figsize=(15, 9))

    # Inserisce il titolo principale.
    fig.suptitle(
        titolo,
        fontsize=18,
        fontweight="bold",
        y=0.96
    )


    # -----------------------------------------------------
    # 5.1 MAPPA DEGLI STATI CONTIGUI
    # -----------------------------------------------------

    # Definisce l'area principale della figura.
    ax = fig.add_axes([0.04, 0.23, 0.92, 0.65])

    # Separa Alaska e Hawaii dagli stati contigui,
    # perché la loro posizione geografica renderebbe
    # poco leggibile una rappresentazione unica.
    stati_contigui = sorted(
        CODICI_USA - {"AK", "HI"}
    )

    # Disegna gli stati contigui.
    disegna_stati(
        ax,
        geometrie,
        valori,
        frequenze,
        scala_colori,
        normalizzazione,
        modalita,
        stati_contigui
    )

    # Definisce l'estensione geografica della mappa.
    ax.set_xlim(-126, -66)
    ax.set_ylim(24, 50)

    # Applica una correzione approssimata
    # delle proporzioni longitudinali e latitudinali.
    ax.set_aspect(1.3)


    # -----------------------------------------------------
    # 5.2 RIQUADRO DELL'ALASKA
    # -----------------------------------------------------

    # Crea un riquadro separato per l'Alaska.
    ax_alaska = fig.add_axes([0.06, 0.12, 0.22, 0.18])

    disegna_stati(
        ax_alaska,
        geometrie,
        valori,
        frequenze,
        scala_colori,
        normalizzazione,
        modalita,
        ["AK"]
    )

    # Imposta i limiti geografici del riquadro.
    # La porzione oltre l'antimeridiano non è mostrata.
    ax_alaska.set_xlim(-180, -129)
    ax_alaska.set_ylim(50, 72)
    ax_alaska.set_aspect(2.0)

    ax_alaska.set_title(
        "Alaska",
        fontsize=10
    )


    # -----------------------------------------------------
    # 5.3 RIQUADRO DELLE HAWAII
    # -----------------------------------------------------

    # Crea un riquadro separato per le Hawaii.
    ax_hawaii = fig.add_axes([0.30, 0.12, 0.16, 0.15])

    disegna_stati(
        ax_hawaii,
        geometrie,
        valori,
        frequenze,
        scala_colori,
        normalizzazione,
        modalita,
        ["HI"]
    )

    # Imposta i limiti geografici delle isole principali.
    ax_hawaii.set_xlim(-161, -154)
    ax_hawaii.set_ylim(18, 23)
    ax_hawaii.set_aspect(1.1)

    ax_hawaii.set_title(
        "Hawaii",
        fontsize=10
    )


    # -----------------------------------------------------
    # 5.4 SCALA CROMATICA
    # -----------------------------------------------------

    # Crea l'oggetto che collega i valori numerici
    # ai colori utilizzati nella mappa.
    mappatura = ScalarMappable(
        norm=normalizzazione,
        cmap=scala_colori
    )

    mappatura.set_array([])

    # Definisce lo spazio dedicato alla scala cromatica.
    ax_colori = fig.add_axes(
        [0.52, 0.19, 0.39, 0.025]
    )

    # Aggiunge una barra cromatica orizzontale.
    barra_colori = fig.colorbar(
        mappatura,
        cax=ax_colori,
        orientation="horizontal",
        format=FuncFormatter(formato_migliaia)
    )

    # Specifica la variabile rappresentata dai colori.
    barra_colori.set_label(
        etichetta_colore,
        fontsize=11
    )


    # -----------------------------------------------------
    # 5.5 LEGENDA E RIFERIMENTI
    # -----------------------------------------------------

    # Crea la legenda per gli stati senza osservazioni.
    elementi_legenda = [
        Patch(
            facecolor=COLORE_SENZA_DATI,
            edgecolor="#AAAAAA",
            label="Nessuna vendita nel dataset"
        )
    ]

    # Nella mappa dei prezzi aggiunge
    # gli stati con osservazioni insufficienti.
    if modalita == "prezzi":

        elementi_legenda.append(
            Patch(
                facecolor=COLORE_INSUFFICIENTE,
                edgecolor="#AAAAAA",
                label=f"Meno di {MINIMO_VENDITE} vendite"
            )
        )

    # Inserisce la legenda sotto la scala cromatica.
    fig.legend(
        handles=elementi_legenda,
        loc="lower center",
        bbox_to_anchor=(0.72, 0.08),
        frameon=False,
        fontsize=10
    )

    # Specifica che Alaska e Hawaii
    # sono rappresentate con scale differenti.
    fig.text(
        0.25,
        0.085,
        "Riquadri geografici non in scala",
        ha="center",
        fontsize=9
    )

    # Riporta le fonti utilizzate.
    fig.text(
        0.5,
        0.045,
        "Dati: Vehicle Sales Data - dataset filtrato. "
        "Confini: US Census Bureau, 2024, scala 1:20.000.000.",
        ha="center",
        fontsize=10
    )

    # Specifica l'ambito geografico dell'analisi.
    fig.text(
        0.5,
        0.022,
        "Canada e Porto Rico non rappresentati. "
        "Le frequenze descrivono esclusivamente il dataset.",
        ha="center",
        fontsize=9
    )


    # -----------------------------------------------------
    # 5.6 SALVATAGGIO DELLA MAPPA
    # -----------------------------------------------------

    # Definisce il percorso del file finale.
    percorso = cartella_risultati / nome_file

    # Salva la figura con una risoluzione di 200 DPI.
    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight",
        facecolor="white"
    )

    # Chiude la figura liberando la memoria.
    plt.close(fig)

    # Restituisce il percorso del file generato.
    return percorso


# ---------------------------------------------------------
# 6. FUNZIONE PRINCIPALE
# ---------------------------------------------------------

def main():

    # Individua la cartella principale del progetto.
    cartella_progetto = Path(__file__).resolve().parents[1]

    # Definisce il percorso del dataset filtrato.
    percorso_csv = (
        cartella_progetto
        / "dati"
        / "vendite_filtrate.csv"
    )

    # Definisce il percorso dei confini geografici.
    percorso_shapefile = (
        cartella_progetto
        / "dati"
        / "geografia"
        / "cb_2024_us_state_20m.shp"
    )

    # Definisce e crea la cartella dei risultati.
    cartella_risultati = (
        cartella_progetto / "risultati"
    )

    cartella_risultati.mkdir(exist_ok=True)

    # Verifica la disponibilità del file geografico.
    if not percorso_shapefile.exists():

        raise FileNotFoundError(
            f"File geografico non trovato: "
            f"{percorso_shapefile}"
        )


    # -----------------------------------------------------
    # 7. LETTURA DEL DATASET DELLE VENDITE
    # -----------------------------------------------------

    # Conta le vendite per stato.
    frequenze = Counter()

    # Raggruppa i prezzi di vendita per stato.
    prezzi_per_stato = defaultdict(list)

    # Conta separatamente le vendite non rappresentate.
    vendite_escluse = Counter()

    # Inizializza il contatore complessivo.
    totale_vendite = 0

    with percorso_csv.open(
        encoding="utf-8-sig",
        newline=""
    ) as file:

        # Accede alle colonne attraverso il loro nome.
        lettore = csv.DictReader(file)

        for vendita in lettore:

            totale_vendite += 1

            # Recupera e uniforma il codice geografico.
            stato = normalizza_stato(vendita["state"])

            # Esclude dalla rappresentazione geografica
            # i codici non appartenenti agli stati USA.
            #
            # Le vendite non vengono eliminate dal CSV.
            if stato not in CODICI_USA:

                vendite_escluse[stato or "MANCANTE"] += 1

                continue

            # Recupera il prezzo effettivo di vendita.
            prezzo = float(vendita["sellingprice"])

            # Aggiorna il conteggio dello stato.
            frequenze[stato] += 1

            # Conserva il prezzo nel rispettivo gruppo.
            prezzi_per_stato[stato].append(prezzo)


    # -----------------------------------------------------
    # 8. CALCOLO DEI PREZZI MEDIANI
    # -----------------------------------------------------

    # Calcola il prezzo mediano di ciascuno stato.
    prezzi_mediani = {
        stato: median(prezzi)
        for stato, prezzi in prezzi_per_stato.items()
    }

    # Calcola il numero di vendite rappresentate.
    vendite_rappresentate = sum(frequenze.values())

    # Calcola il numero di vendite escluse dalle mappe.
    totale_escluse = sum(vendite_escluse.values())

    # Verifica che tutte le vendite siano state conteggiate.
    assert (
        vendite_rappresentate + totale_escluse
        == totale_vendite
    ), "Errore nel conteggio delle vendite."


    # -----------------------------------------------------
    # 9. VERIFICA DELLE GEOMETRIE GEOGRAFICHE
    # -----------------------------------------------------

    # Legge i confini geografici ufficiali.
    geometrie = leggi_geometrie(
        percorso_shapefile
    )

    # Individua eventuali stati presenti nel dataset
    # ma privi di geometria geografica.
    stati_senza_geometria = (
        set(frequenze) - set(geometrie)
    )

    # Interrompe l'esecuzione se non è possibile
    # rappresentare uno stato presente nei dati.
    assert not stati_senza_geometria, (
        f"Geometrie mancanti: {stati_senza_geometria}"
    )

    # Individua gli stati senza vendite nel dataset.
    stati_senza_vendite = sorted(
        CODICI_USA - set(frequenze)
    )

    # Individua gli stati con meno di 100 vendite.
    stati_insufficienti = sorted(
        stato
        for stato, numero in frequenze.items()
        if numero < MINIMO_VENDITE
    )


    # -----------------------------------------------------
    # 10. RISULTATI DEI CONTROLLI
    # -----------------------------------------------------

    print("\nVERIFICA DELLE MAPPE GEOGRAFICHE")
    print("-" * 75)

    print(f"Vendite complessive: {totale_vendite}")

    print(
        f"Vendite rappresentate nella mappa "
        f"delle frequenze: {vendite_rappresentate}"
    )

    print(
        f"Vendite escluse per area geografica: "
        f"{totale_escluse}"
    )

    print(
        f"Percentuale di vendite rappresentate: "
        f"{vendite_rappresentate / totale_vendite * 100:.2f}%"
    )

    print(
        f"Stati con geometria geografica: "
        f"{len(geometrie)}"
    )

    print(
        f"Stati con almeno una vendita: "
        f"{len(frequenze)}"
    )

    print(
        f"Stati senza vendite, incluso DC: "
        f"{len(stati_senza_vendite)}"
    )

    print(
        f"Codici senza vendite: "
        f"{stati_senza_vendite}"
    )

    print(
        f"Stati con almeno {MINIMO_VENDITE} vendite: "
        f"{len(frequenze) - len(stati_insufficienti)}"
    )

    print(
        f"Stati con meno di {MINIMO_VENDITE} vendite: "
        f"{stati_insufficienti}"
    )

    # Mostra i codici esclusi dalle mappe.
    print("\nAREE GEOGRAFICHE NON RAPPRESENTATE")
    print("-" * 75)

    for codice, numero in vendite_escluse.most_common():

        print(f"{codice}: {numero} vendite")


    # -----------------------------------------------------
    # 11. MAPPA DEL NUMERO DI VENDITE
    # -----------------------------------------------------

    file_vendite = crea_mappa(
        geometrie=geometrie,
        valori=frequenze,
        frequenze=frequenze,
        titolo=(
            "Distribuzione geografica delle vendite "
            "di auto usate negli Stati Uniti"
        ),
        etichetta_colore="Numero di vendite",
        nome_file="mappa_vendite_usa.png",
        cartella_risultati=cartella_risultati,
        modalita="vendite"
    )


    # -----------------------------------------------------
    # 12. MAPPA DEI PREZZI MEDIANI
    # -----------------------------------------------------

    file_prezzi = crea_mappa(
        geometrie=geometrie,
        valori=prezzi_mediani,
        frequenze=frequenze,
        titolo=(
            "Distribuzione geografica dei prezzi mediani "
            "delle auto usate negli Stati Uniti"
        ),
        etichetta_colore="Prezzo mediano di vendita (USD)",
        nome_file="mappa_prezzi_mediani_usa.png",
        cartella_risultati=cartella_risultati,
        modalita="prezzi"
    )


    # -----------------------------------------------------
    # 13. CONFERMA DEL SALVATAGGIO
    # -----------------------------------------------------

    print("\nMappe salvate in:")
    print(file_vendite)
    print(file_prezzi)


# Esegue la funzione principale soltanto quando
# lo script viene avviato direttamente.
if __name__ == "__main__":
    main()
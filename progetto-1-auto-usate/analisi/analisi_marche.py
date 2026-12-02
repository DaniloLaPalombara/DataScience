import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


# ---------------------------------------------------------
# 1. PARAMETRI DELL'ANALISI
# ---------------------------------------------------------

# Numero di marche e modelli da rappresentare nei grafici.
NUMERO_CATEGORIE = 15

# Numero minimo di vendite richiesto per includere una marca
# nella classifica dei prezzi mediani.
# Questa soglia evita di confrontare marche rappresentate
# da pochissime osservazioni.
MINIMO_VENDITE = 100


# ---------------------------------------------------------
# 2. FUNZIONI DI SUPPORTO
# ---------------------------------------------------------

def normalizza_nome(valore):
    """Uniforma la scrittura delle categorie testuali."""

    # Elimina gli spazi esterni e quelli interni ripetuti.
    valore = " ".join(valore.split())

    # Converte il testo in minuscolo per evitare che
    # differenze tra maiuscole e minuscole creino
    # categorie separate.
    return valore.lower()


def formato_migliaia(valore, posizione):
    """Utilizza il punto come separatore delle migliaia."""

    return f"{valore:,.0f}".replace(",", ".")


def mostra_varianti(nomi_originali, nome_variabile):
    """Mostra le categorie con più denominazioni originali."""

    # Seleziona le categorie che presentano almeno
    # due diverse forme di scrittura.
    varianti = {
        nome: forme
        for nome, forme in nomi_originali.items()
        if len(forme) > 1
    }

    print(f"\nVARIANTI DI SCRITTURA: {nome_variabile}")
    print("-" * 70)

    print(
        f"Categorie con più forme di scrittura: "
        f"{len(varianti)}"
    )

    # Ordina le categorie in base al numero di varianti.
    varianti_ordinate = sorted(
        varianti.items(),
        key=lambda elemento: len(elemento[1]),
        reverse=True
    )

    # Mostra al massimo 15 esempi per mantenere
    # leggibile l'output del terminale.
    for nome, forme in varianti_ordinate[:15]:

        print(f"{nome}: {sorted(forme)}")


# ---------------------------------------------------------
# 3. FUNZIONE PER LA CREAZIONE DEI GRAFICI
# ---------------------------------------------------------

def crea_grafico(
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
    # la lettura dei nomi delle marche e dei modelli.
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

    # Definisce la cartella dei risultati.
    cartella_risultati = cartella_progetto / "risultati"
    cartella_risultati.mkdir(exist_ok=True)


    # -----------------------------------------------------
    # 5. INIZIALIZZAZIONE DELLE STRUTTURE DATI
    # -----------------------------------------------------

    # Conta il numero di vendite per marca.
    frequenze_marche = Counter()

    # Conta il numero di vendite per coppia marca-modello.
    frequenze_modelli = Counter()

    # Raggruppa i prezzi di vendita per marca.
    prezzi_per_marca = defaultdict(list)

    # Raggruppa i prezzi per coppia marca-modello.
    prezzi_per_modello = defaultdict(list)

    # Conserva le denominazioni originali per individuare
    # differenze nella scrittura della stessa categoria.
    nomi_originali_marche = defaultdict(set)
    nomi_originali_modelli = defaultdict(set)

    # Conserva tutte le denominazioni originali distinte.
    marche_originali = set()
    modelli_originali = set()

    # Inizializza i contatori dei valori mancanti.
    totale_vendite = 0
    marche_mancanti = 0
    modelli_mancanti = 0
    entrambi_mancanti = 0
    coppie_complete = 0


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

            totale_vendite += 1

            # Recupera le denominazioni originali.
            marca_originale = vendita["make"]
            modello_originale = vendita["model"]

            # Uniforma maiuscole, minuscole e spazi.
            marca = normalizza_nome(marca_originale)
            modello = normalizza_nome(modello_originale)

            # Recupera il prezzo, già verificato
            # durante le precedenti analisi.
            prezzo = float(vendita["sellingprice"])

            # Controlla la disponibilità della marca.
            if not marca:

                marche_mancanti += 1

            else:

                # Conta la vendita associata alla marca.
                frequenze_marche[marca] += 1

                # Conserva il prezzo nel gruppo della marca.
                prezzi_per_marca[marca].append(prezzo)

                # Registra le denominazioni originali.
                marche_originali.add(marca_originale)

                nomi_originali_marche[marca].add(
                    marca_originale
                )

            # Controlla la disponibilità del modello.
            if not modello:

                modelli_mancanti += 1

            else:

                modelli_originali.add(modello_originale)

                nomi_originali_modelli[modello].add(
                    modello_originale
                )

            # Conta separatamente le righe in cui
            # mancano entrambe le informazioni.
            if not marca and not modello:

                entrambi_mancanti += 1

            # Per identificare correttamente un modello
            # utilizziamo la coppia marca-modello.
            # Due marche potrebbero infatti utilizzare
            # lo stesso nome per veicoli differenti.
            if marca and modello:

                coppia = (marca, modello)

                frequenze_modelli[coppia] += 1

                prezzi_per_modello[coppia].append(prezzo)

                coppie_complete += 1


    # -----------------------------------------------------
    # 7. CONTROLLI DI COERENZA
    # -----------------------------------------------------

    # Calcola il numero di vendite con marca disponibile.
    marche_disponibili = sum(frequenze_marche.values())

    # Calcola il numero di vendite con modello disponibile.
    modelli_disponibili = (
        totale_vendite - modelli_mancanti
    )

    # Calcola quante vendite non hanno una coppia completa.
    # Sottrae i casi in cui mancano entrambi i campi
    # per evitare di conteggiarli due volte.
    coppie_incomplete = (
        marche_mancanti
        + modelli_mancanti
        - entrambi_mancanti
    )

    # Verifica che tutte le vendite siano state conteggiate.
    assert (
        marche_disponibili + marche_mancanti
        == totale_vendite
    ), "Errore nel conteggio delle marche."

    assert (
        coppie_complete + coppie_incomplete
        == totale_vendite
    ), "Errore nel conteggio delle coppie marca-modello."

    # Verifica che il conteggio delle coppie coincida
    # con la somma delle frequenze dei modelli.
    assert (
        sum(frequenze_modelli.values()) == coppie_complete
    ), "Errore nelle frequenze dei modelli."


    # -----------------------------------------------------
    # 8. ANALISI DEI VALORI MANCANTI E DELLE CATEGORIE
    # -----------------------------------------------------

    print("\nANALISI DELLE MARCHE E DEI MODELLI")
    print("-" * 70)

    print(f"Vendite complessive: {totale_vendite}")

    print(f"Vendite con marca disponibile: {marche_disponibili}")
    print(f"Vendite con marca mancante: {marche_mancanti}")

    print(
        f"Percentuale marche mancanti: "
        f"{marche_mancanti / totale_vendite * 100:.2f}%"
    )

    print(f"Vendite con modello disponibile: {modelli_disponibili}")
    print(f"Vendite con modello mancante: {modelli_mancanti}")

    print(
        f"Percentuale modelli mancanti: "
        f"{modelli_mancanti / totale_vendite * 100:.2f}%"
    )

    print(f"Marca e modello entrambi mancanti: {entrambi_mancanti}")
    print(f"Coppie marca-modello complete: {coppie_complete}")
    print(f"Coppie marca-modello incomplete: {coppie_incomplete}")

    print("\nCATEGORIE DISTINTE")
    print("-" * 70)

    print(f"Marche originali distinte: {len(marche_originali)}")

    print(
        f"Marche distinte dopo la normalizzazione: "
        f"{len(frequenze_marche)}"
    )

    print(f"Modelli originali distinti: {len(modelli_originali)}")

    print(
        f"Nomi dei modelli dopo la normalizzazione: "
        f"{len(nomi_originali_modelli)}"
    )

    print(
        f"Coppie marca-modello distinte: "
        f"{len(frequenze_modelli)}"
    )


    # -----------------------------------------------------
    # 9. VERIFICA DELLE DENOMINAZIONI ORIGINALI
    # -----------------------------------------------------

    # Individua le categorie che differiscono
    # soltanto per maiuscole, minuscole o spazi.
    mostra_varianti(
        nomi_originali_marche,
        "MARCHE"
    )

    mostra_varianti(
        nomi_originali_modelli,
        "MODELLI"
    )


    # -----------------------------------------------------
    # 10. MARCHE MAGGIORMENTE RAPPRESENTATE
    # -----------------------------------------------------

    # Seleziona le 15 marche con più vendite.
    marche_principali = frequenze_marche.most_common(
        NUMERO_CATEGORIE
    )

    print("\nMARCHE MAGGIORMENTE RAPPRESENTATE")
    print("-" * 70)

    print(
        f"{'Marca':<22}"
        f"{'Vendite':>12}"
        f"{'Quota (%)':>12}"
        f"{'Prezzo mediano (USD)':>24}"
    )

    for marca, numero_vendite in marche_principali:

        # Calcola la quota sul totale delle vendite
        # con marca disponibile.
        quota = (
            numero_vendite / marche_disponibili * 100
        )

        # Calcola il prezzo mediano della marca.
        prezzo_mediano = median(
            prezzi_per_marca[marca]
        )

        print(
            f"{marca:<22}"
            f"{numero_vendite:>12}"
            f"{quota:>12.2f}"
            f"{prezzo_mediano:>24.2f}"
        )

    # Calcola la quota complessiva delle prime 15 marche.
    vendite_marche_principali = sum(
        numero
        for marca, numero in marche_principali
    )

    quota_marche_principali = (
        vendite_marche_principali
        / marche_disponibili
        * 100
    )

    print(
        f"\nVendite delle prime {NUMERO_CATEGORIE} marche: "
        f"{vendite_marche_principali}"
    )

    print(
        f"Quota delle prime {NUMERO_CATEGORIE} marche: "
        f"{quota_marche_principali:.2f}%"
    )


    # -----------------------------------------------------
    # 11. CONFRONTO DEI PREZZI MEDIANI PER MARCA
    # -----------------------------------------------------

    # Conserva soltanto le marche che raggiungono
    # la soglia minima di vendite.
    statistiche_marche = []

    for marca, prezzi in prezzi_per_marca.items():

        if len(prezzi) >= MINIMO_VENDITE:

            statistiche_marche.append(
                (
                    marca,
                    len(prezzi),
                    median(prezzi)
                )
            )

    # Ordina le marche per prezzo mediano decrescente.
    statistiche_marche.sort(
        key=lambda elemento: elemento[2],
        reverse=True
    )

    # Seleziona le marche con prezzo mediano più elevato.
    marche_piu_costose = statistiche_marche[
        :NUMERO_CATEGORIE
    ]

    print("\nMARCHE CON PREZZO MEDIANO PIU ELEVATO")
    print("-" * 70)

    print(f"Soglia minima di vendite: {MINIMO_VENDITE}")

    print(
        f"Marche che raggiungono la soglia: "
        f"{len(statistiche_marche)}"
    )

    print(
        f"Marche escluse dal confronto: "
        f"{len(frequenze_marche) - len(statistiche_marche)}"
    )

    print(
        f"{'Marca':<25}"
        f"{'Vendite':>15}"
        f"{'Prezzo mediano (USD)':>25}"
    )

    for marca, numero_vendite, prezzo_mediano in marche_piu_costose:

        print(
            f"{marca:<25}"
            f"{numero_vendite:>15}"
            f"{prezzo_mediano:>25.2f}"
        )


    # -----------------------------------------------------
    # 12. MODELLI MAGGIORMENTE RAPPRESENTATI
    # -----------------------------------------------------

    # Seleziona le 15 coppie marca-modello
    # con il maggior numero di vendite.
    modelli_principali = frequenze_modelli.most_common(
        NUMERO_CATEGORIE
    )

    print("\nMODELLI MAGGIORMENTE RAPPRESENTATI")
    print("-" * 85)

    print(
        f"{'Marca e modello':<35}"
        f"{'Vendite':>12}"
        f"{'Quota (%)':>12}"
        f"{'Prezzo mediano (USD)':>24}"
    )

    for coppia, numero_vendite in modelli_principali:

        marca, modello = coppia

        # Costruisce un'etichetta comprendente
        # sia la marca sia il modello.
        nome_completo = f"{marca} {modello}"

        # Calcola la quota rispetto alle vendite
        # con coppia marca-modello completa.
        quota = numero_vendite / coppie_complete * 100

        # Calcola il prezzo mediano della coppia.
        prezzo_mediano = median(
            prezzi_per_modello[coppia]
        )

        print(
            f"{nome_completo:<35}"
            f"{numero_vendite:>12}"
            f"{quota:>12.2f}"
            f"{prezzo_mediano:>24.2f}"
        )


    # -----------------------------------------------------
    # 13. GRAFICO DELLE MARCHE PIU FREQUENTI
    # -----------------------------------------------------

    # Definisce il percorso del primo grafico.
    file_marche = (
        cartella_risultati
        / "marche_piu_vendute.png"
    )

    # Rappresenta le marche ordinate per numero di vendite.
    crea_grafico(
        etichette=[
            marca.title()
            for marca, numero in marche_principali
        ],
        valori=[
            numero
            for marca, numero in marche_principali
        ],
        titolo=(
            "Le 15 marche maggiormente rappresentate "
            "nelle vendite di auto usate"
        ),
        etichetta_asse="Numero di vendite",
        nota=(
            f"Le 15 marche rappresentano il "
            f"{quota_marche_principali:.2f}% delle vendite "
            "con marca disponibile."
        ),
        percorso=file_marche
    )


    # -----------------------------------------------------
    # 14. GRAFICO DEI PREZZI MEDIANI PER MARCA
    # -----------------------------------------------------

    # Definisce il percorso del secondo grafico.
    file_prezzi_marche = (
        cartella_risultati
        / "prezzo_mediano_per_marca.png"
    )

    # Genera il grafico soltanto se esistono marche
    # che raggiungono la soglia minima di vendite.
    if marche_piu_costose:

        crea_grafico(
            etichette=[
                marca.title()
                for marca, numero, prezzo in marche_piu_costose
            ],
            valori=[
                prezzo
                for marca, numero, prezzo in marche_piu_costose
            ],
            titolo=(
                "Le 15 marche con il prezzo mediano "
                "di vendita più elevato"
            ),
            etichetta_asse="Prezzo mediano di vendita (USD)",
            nota=(
                f"Confronto limitato alle marche con almeno "
                f"{MINIMO_VENDITE} vendite nel dataset."
            ),
            percorso=file_prezzi_marche
        )


    # -----------------------------------------------------
    # 15. GRAFICO DEI MODELLI PIU FREQUENTI
    # -----------------------------------------------------

    # Definisce il percorso del terzo grafico.
    file_modelli = (
        cartella_risultati
        / "modelli_piu_venduti.png"
    )

    # Rappresenta le coppie marca-modello
    # con il maggior numero di vendite.
    crea_grafico(
        etichette=[
            f"{marca.title()} {modello.title()}"
            for (marca, modello), numero
            in modelli_principali
        ],
        valori=[
            numero
            for coppia, numero in modelli_principali
        ],
        titolo=(
            "I 15 modelli di auto usate "
            "maggiormente rappresentati nelle vendite"
        ),
        etichetta_asse="Numero di vendite",
        nota=(
            "Sono considerate soltanto le vendite "
            "con marca e modello disponibili."
        ),
        percorso=file_modelli
    )


    # -----------------------------------------------------
    # 16. CONFERMA DEL SALVATAGGIO
    # -----------------------------------------------------

    print("\nGrafici salvati in:")
    print(file_marche)

    if marche_piu_costose:
        print(file_prezzi_marche)

    print(file_modelli)


# Esegue la funzione principale soltanto quando
# lo script viene avviato direttamente.
if __name__ == "__main__":
    main()
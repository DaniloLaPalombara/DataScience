import csv
from collections import Counter

import numpy as np

from sklearn.model_selection import GroupKFold

# Riutilizza le funzioni già sviluppate e verificate
# durante le precedenti fasi di feature engineering.
from gestione_percorrenze import (
    CARTELLA_PROGETTO,
    NUMERO_FOLD,
    leggi_dataset,
    seleziona_training
)


# ---------------------------------------------------------
# 1. PARAMETRI DELLA VERIFICA
# ---------------------------------------------------------

# Definisce le variabili categoriche originali
# che saranno valutate nei successivi esperimenti.
COLONNE_CATEGORICHE = [
    "make",
    "model",
    "body",
    "transmission",
    "state",
    "trim"
]

# Definisce le soglie di frequenza da confrontare.
#
# Una categoria viene considerata rara, a scopo
# diagnostico, se compare meno volte della soglia.
SOGLIE_FREQUENZA = [
    5,
    10,
    20,
    50,
    100
]

# Numero di categorie più frequenti da mostrare.
NUMERO_CATEGORIE = 10


# ---------------------------------------------------------
# 2. NORMALIZZAZIONE DELLE CATEGORIE
# ---------------------------------------------------------

def normalizza_categoria(valore):
    """Normalizza una denominazione categorica."""

    # Rimuove gli spazi iniziali e finali.
    valore = valore.strip()

    # Rappresenta le celle vuote mediante None.
    #
    # I valori mancanti verranno gestiti separatamente
    # dalle categorie effettivamente osservate.
    if valore == "":
        return None

    # Uniforma maiuscole e minuscole.
    #
    # Ad esempio, BMW e bmw vengono considerate
    # la stessa categoria.
    return valore.casefold()


# ---------------------------------------------------------
# 3. LETTURA DELLE VARIABILI CATEGORICHE
# ---------------------------------------------------------

def leggi_categoriche(percorso_csv, vin_originali):
    """Legge e normalizza le variabili categoriche."""

    # Inizializza un dizionario contenente
    # una lista per ciascuna caratteristica.
    dati = {
        nome: []
        for nome in COLONNE_CATEGORICHE
    }

    # Conserva i VIN per verificare
    # l'ordine delle osservazioni.
    vin_letti = []

    # Apre il dataset filtrato senza modificarlo.
    with percorso_csv.open(
        encoding="utf-8-sig",
        newline=""
    ) as file:

        lettore = csv.DictReader(file)

        # Legge tutte le vendite.
        for vendita in lettore:

            # Normalizza ciascuna caratteristica.
            for nome in COLONNE_CATEGORICHE:

                valore = normalizza_categoria(
                    vendita[nome]
                )

                dati[nome].append(valore)

            # Uniforma il VIN secondo la convenzione
            # adottata negli esperimenti precedenti.
            vin_letti.append(
                vendita["vin"].strip().upper()
            )

    # Verifica la corrispondenza dell'ordine dei VIN.
    assert np.array_equal(
        np.asarray(vin_letti, dtype=str),
        vin_originali
    ), "Ordine dei VIN non coerente."

    # Converte le liste in array NumPy.
    #
    # Il tipo object consente di conservare
    # sia le stringhe sia i valori None.
    for nome in COLONNE_CATEGORICHE:

        dati[nome] = np.asarray(
            dati[nome],
            dtype=object
        )

        # Verifica che tutte le colonne abbiano
        # lo stesso numero di osservazioni.
        assert len(dati[nome]) == len(vin_originali)

    return dati


# ---------------------------------------------------------
# 4. COSTRUZIONE DELLE CATEGORIE COMPOSTE
# ---------------------------------------------------------

def costruisci_categorie_composte(dati):
    """Costruisce categorie basate su più variabili."""

    # Inizializza gli array delle categorie composte.
    marca_modello = np.empty(
        len(dati["make"]),
        dtype=object
    )

    marca_modello_trim = np.empty(
        len(dati["make"]),
        dtype=object
    )

    # Analizza congiuntamente marca, modello
    # e allestimento di ciascun veicolo.
    for indice, (
        marca,
        modello,
        trim
    ) in enumerate(
        zip(
            dati["make"],
            dati["model"],
            dati["trim"]
        )
    ):

        # Costruisce la coppia marca-modello.
        #
        # Il modello viene associato alla marca
        # per evitare di confondere eventuali
        # denominazioni condivise da produttori diversi.
        if marca is None or modello is None:

            marca_modello[indice] = None

        else:

            marca_modello[indice] = (
                marca,
                modello
            )

        # Costruisce la combinazione completa
        # di marca, modello e allestimento.
        #
        # L'allestimento viene contestualizzato
        # rispetto allo specifico modello.
        if (
            marca is None
            or modello is None
            or trim is None
        ):

            marca_modello_trim[indice] = None

        else:

            marca_modello_trim[indice] = (
                marca,
                modello,
                trim
            )

    # Aggiunge le nuove categorie al dizionario.
    dati["marca_modello"] = marca_modello

    dati["marca_modello_trim"] = marca_modello_trim

    return dati


# ---------------------------------------------------------
# 5. ANALISI DELLA CARDINALITA'
# ---------------------------------------------------------

def analizza_cardinalita(dati):
    """Analizza la numerosità delle categorie."""

    print("\nCARDINALITA' DELLE VARIABILI CATEGORICHE")
    print("-" * 100)

    print(
        f"{'Variabile':<25}"
        f"{'Disponibili':>15}"
        f"{'Mancanti':>15}"
        f"{'Mancanti (%)':>18}"
        f"{'Categorie':>15}"
    )

    # Conserva i conteggi delle categorie
    # per riutilizzarli nelle verifiche successive.
    frequenze = {}

    for nome, valori in dati.items():

        # Conta soltanto le categorie disponibili.
        conteggi = Counter(
            valore
            for valore in valori
            if valore is not None
        )

        # Calcola le osservazioni disponibili
        # e quelle con informazione mancante.
        disponibili = sum(conteggi.values())

        mancanti = len(valori) - disponibili

        quota_mancanti = (
            mancanti / len(valori) * 100
        )

        # La cardinalità corrisponde al numero
        # di categorie distinte osservate.
        cardinalita = len(conteggi)

        print(
            f"{nome:<25}"
            f"{disponibili:>15}"
            f"{mancanti:>15}"
            f"{quota_mancanti:>18.4f}"
            f"{cardinalita:>15}"
        )

        frequenze[nome] = conteggi

        # Verifica la completezza del conteggio.
        assert disponibili + mancanti == len(valori)

    return frequenze


# ---------------------------------------------------------
# 6. ANALISI DELLE CATEGORIE PIU' FREQUENTI
# ---------------------------------------------------------

def analizza_categorie_frequenti(frequenze):
    """Mostra le categorie maggiormente rappresentate."""

    print("\nCATEGORIE MAGGIORMENTE RAPPRESENTATE")
    print("-" * 100)

    for nome, conteggi in frequenze.items():

        print(f"\nVARIABILE: {nome}")

        print(
            f"{'Categoria':<60}"
            f"{'Vendite':>12}"
            f"{'Quota (%)':>15}"
        )

        # Calcola il numero di osservazioni disponibili
        # per la variabile considerata.
        totale = sum(conteggi.values())

        # Seleziona le categorie più frequenti.
        for categoria, numero in conteggi.most_common(
            NUMERO_CATEGORIE
        ):

            # Rende leggibili le categorie composte.
            if isinstance(categoria, tuple):

                etichetta = " / ".join(categoria)

            else:

                etichetta = str(categoria)

            # Calcola la quota rispetto alle sole
            # osservazioni con categoria disponibile.
            quota = numero / totale * 100

            print(
                f"{etichetta:<60}"
                f"{numero:>12}"
                f"{quota:>15.4f}"
            )


# ---------------------------------------------------------
# 7. ANALISI DELLE CATEGORIE RARE
# ---------------------------------------------------------

def analizza_categorie_rare(frequenze):
    """Confronta differenti soglie di frequenza."""

    print("\nANALISI DELLE CATEGORIE RARE")
    print("-" * 110)

    for nome, conteggi in frequenze.items():

        print(f"\nVARIABILE: {nome}")

        print(
            f"{'Soglia':<10}"
            f"{'Categorie rare':>18}"
            f"{'Vendite rare':>18}"
            f"{'Quota (%)':>15}"
            f"{'Categorie frequenti':>23}"
        )

        # Calcola il numero di osservazioni
        # con categoria disponibile.
        totale = sum(conteggi.values())

        # Confronta tutte le soglie diagnostiche.
        for soglia in SOGLIE_FREQUENZA:

            # Individua le categorie presenti
            # meno volte della soglia considerata.
            categorie_rare = {
                categoria: numero
                for categoria, numero
                in conteggi.items()
                if numero < soglia
            }

            # Conta quante categorie verrebbero
            # eventualmente raggruppate.
            numero_categorie_rare = len(
                categorie_rare
            )

            # Conta quante vendite sarebbero interessate.
            numero_vendite_rare = sum(
                categorie_rare.values()
            )

            # Calcola la quota rispetto alle sole
            # osservazioni con categoria disponibile.
            quota = (
                numero_vendite_rare / totale * 100
                if totale > 0
                else 0
            )

            # Calcola il numero di categorie
            # che raggiungono la soglia.
            categorie_frequenti = (
                len(conteggi)
                - numero_categorie_rare
            )

            print(
                f"{soglia:<10}"
                f"{numero_categorie_rare:>18}"
                f"{numero_vendite_rare:>18}"
                f"{quota:>15.4f}"
                f"{categorie_frequenti:>23}"
            )

    # Le soglie sono esclusivamente diagnostiche.
    # In questa fase nessuna categoria viene modificata.


# ---------------------------------------------------------
# 8. CATEGORIE SCONOSCIUTE NEI FOLD
# ---------------------------------------------------------

def analizza_categorie_sconosciute(
    dati,
    vin_train
):
    """Verifica le categorie non osservate nei fold."""

    # Costruisce la stessa cross-validation
    # utilizzata negli esperimenti precedenti.
    validazione = GroupKFold(
        n_splits=NUMERO_FOLD
    )

    # Utilizza un array fittizio come ingresso,
    # perché per costruire le suddivisioni
    # sono sufficienti i gruppi di VIN.
    X_fittizio = np.zeros(
        (len(vin_train), 1)
    )

    # Materializza le suddivisioni una sola volta.
    fold = list(
        validazione.split(
            X_fittizio,
            groups=vin_train
        )
    )

    print("\nCATEGORIE SCONOSCIUTE IN VALIDAZIONE")
    print("-" * 110)

    print(
        f"{'Variabile':<25}"
        f"{'Somma cat. sconosc.':>22}"
        f"{'Vendite sconosc.':>20}"
        f"{'Quota (%)':>15}"
        f"{'Max vendite/fold':>20}"
    )

    # Analizza ciascuna caratteristica categorica.
    for nome, valori in dati.items():

        # Inizializza i conteggi complessivi.
        totale_categorie_sconosciute = 0

        totale_vendite_sconosciute = 0

        totale_disponibili_val = 0

        vendite_sconosciute_fold = []

        # Analizza i cinque fold separatamente.
        for indici_train, indici_val in fold:

            # Verifica l'assenza di VIN condivisi.
            assert not set(
                vin_train[indici_train]
            ).intersection(
                set(vin_train[indici_val])
            )

            # Individua le categorie disponibili
            # osservate durante l'addestramento.
            categorie_train = {
                valore
                for valore in valori[indici_train]
                if valore is not None
            }

            # Recupera le categorie di validazione
            # escludendo i valori mancanti.
            valori_val = [
                valore
                for valore in valori[indici_val]
                if valore is not None
            ]

            # Individua le osservazioni che presentano
            # categorie mai viste nell'addestramento.
            sconosciute = [
                valore
                for valore in valori_val
                if valore not in categorie_train
            ]

            # Conta le categorie sconosciute distinte
            # all'interno del singolo fold.
            totale_categorie_sconosciute += len(
                set(sconosciute)
            )

            # Conta le vendite interessate.
            numero_sconosciute = len(sconosciute)

            totale_vendite_sconosciute += (
                numero_sconosciute
            )

            totale_disponibili_val += len(
                valori_val
            )

            vendite_sconosciute_fold.append(
                numero_sconosciute
            )

        # Calcola la quota delle osservazioni
        # con categorie sconosciute nelle validazioni.
        quota = (
            totale_vendite_sconosciute
            / totale_disponibili_val
            * 100
            if totale_disponibili_val > 0
            else 0
        )

        print(
            f"{nome:<25}"
            f"{totale_categorie_sconosciute:>22}"
            f"{totale_vendite_sconosciute:>20}"
            f"{quota:>15.4f}"
            f"{max(vendite_sconosciute_fold):>20}"
        )

    # La somma delle categorie sconosciute
    # può conteggiare una stessa categoria
    # in più fold.
    #
    # Le vendite, invece, vengono validate
    # una sola volta ciascuna.


# ---------------------------------------------------------
# 9. STIMA DELLA DIMENSIONALITA'
# ---------------------------------------------------------

def stima_dimensionalita(
    frequenze,
    numero_vendite
):
    """Stima il costo delle matrici dense e sparse."""

    # Definisce una possibile configurazione completa.
    #
    # Marca, modello e allestimento vengono
    # rappresentati attraverso categorie contestualizzate.
    variabili = [
        "make",
        "marca_modello",
        "body",
        "transmission",
        "state",
        "marca_modello_trim"
    ]

    print("\nSTIMA DELLA DIMENSIONALITA'")
    print("-" * 100)

    print(
        f"{'Soglia':<12}"
        f"{'Colonne categoriche':>23}"
        f"{'Colonne totali':>20}"
        f"{'Memoria densa (GiB)':>24}"
    )

    # Considera anche la configurazione senza
    # raggruppamento delle categorie rare.
    soglie = [1] + SOGLIE_FREQUENZA

    for soglia in soglie:

        numero_colonne = 0

        for nome in variabili:

            conteggi = frequenze[nome]

            # Conta le categorie che raggiungono
            # la soglia di frequenza.
            frequenti = sum(
                numero >= soglia
                for numero in conteggi.values()
            )

            # Verifica se esistono categorie rare
            # da rappresentare con una colonna comune.
            presenza_rare = any(
                numero < soglia
                for numero in conteggi.values()
            )

            # Riserva inoltre una colonna
            # per rappresentare i valori mancanti.
            numero_colonne += (
                frequenti
                + int(presenza_rare)
                + 1
            )

        # Aggiunge le otto feature numeriche
        # della strategia N.
        colonne_totali = numero_colonne + 8

        # Stima la memoria necessaria
        # per una matrice densa in formato float64.
        memoria_byte = (
            numero_vendite
            * colonne_totali
            * 8
        )

        memoria_gib = (
            memoria_byte / 1024 ** 3
        )

        print(
            f"{soglia:<12}"
            f"{numero_colonne:>23}"
            f"{colonne_totali:>20}"
            f"{memoria_gib:>24.4f}"
        )

    # Stima un limite superiore per il numero
    # di valori non nulli in una matrice sparsa.
    #
    # Ogni variabile categorica contribuisce
    # al massimo con un elemento attivo per riga.
    # Le otto feature numeriche possono invece
    # contribuire con otto elementi non nulli.
    massimo_non_nulli = (
        numero_vendite
        * (len(variabili) + 8)
    )

    # Stima la memoria di una matrice CSR:
    #
    # 8 byte per ciascun valore float64;
    # 4 byte per ciascun indice di colonna;
    # 4 byte per ciascun puntatore di riga.
    #
    # La stima presuppone indici a 32 bit.
    memoria_csr_byte = (
        massimo_non_nulli * (8 + 4)
        + (numero_vendite + 1) * 4
    )

    memoria_csr_mib = (
        memoria_csr_byte / 1024 ** 2
    )

    print(
        "\nNumero massimo stimato "
        "di elementi non nulli:",
        massimo_non_nulli
    )

    print(
        f"Memoria matrice sparsa CSR stimata: "
        f"{memoria_csr_mib:.2f} MiB"
    )

    # Si tratta della sola memoria della matrice,
    # non del consumo complessivo del programma.
    print(
        "Le stime non comprendono la memoria "
        "necessaria per addestrare i modelli."
    )


# ---------------------------------------------------------
# 10. FUNZIONE PRINCIPALE
# ---------------------------------------------------------

def main():

    # Definisce il percorso del dataset filtrato.
    percorso_csv = (
        CARTELLA_PROGETTO
        / "dati"
        / "vendite_filtrate.csv"
    )

    # Riutilizza la lettura delle caratteristiche
    # numeriche, dei prezzi e dei VIN.
    X, y, vin = leggi_dataset(
        percorso_csv
    )

    # Legge le caratteristiche categoriche.
    dati = leggi_categoriche(
        percorso_csv,
        vin
    )

    # Verifica le dimensioni del dataset.
    assert len(X) == len(y) == len(vin)
    assert len(vin) == 558799

    print("\nFEATURE ENGINEERING")
    print("VERIFICA DELLE VARIABILI CATEGORICHE")
    print("-" * 100)


    # -----------------------------------------------------
    # 11. SELEZIONE DEL TRAINING SET
    # -----------------------------------------------------

    # Costruisce un array contenente
    # gli indici originali delle osservazioni.
    indici_originali = np.arange(
        len(vin)
    ).reshape(-1, 1)

    # Riutilizza la suddivisione per VIN,
    # passando gli indici come matrice di ingresso.
    #
    # In questo modo recuperiamo esattamente
    # le righe appartenenti al training set.
    indici_train, y_train, vin_train = (
        seleziona_training(
            indici_originali,
            y,
            vin
        )
    )

    # Converte gli indici in un array unidimensionale.
    indici_train = indici_train.ravel()

    # Seleziona esclusivamente le categorie
    # appartenenti alle osservazioni di training.
    dati_train = {
        nome: valori[indici_train]
        for nome, valori in dati.items()
    }

    # Verifica la numerosità del training set.
    assert len(indici_train) == 447030

    assert len(y_train) == len(vin_train)

    assert len(vin_train) == len(indici_train)

    # Verifica l'ordine degli identificativi.
    assert np.array_equal(
        vin[indici_train],
        vin_train
    )

    # Verifica la corrispondenza delle dimensioni
    # di tutte le variabili categoriche.
    for valori in dati_train.values():

        assert len(valori) == 447030


    # -----------------------------------------------------
    # 12. COSTRUZIONE DELLE CATEGORIE COMPOSTE
    # -----------------------------------------------------

    # Costruisce le combinazioni contestualizzate
    # di marca, modello e allestimento.
    dati_train = costruisci_categorie_composte(
        dati_train
    )


    # -----------------------------------------------------
    # 13. ESECUZIONE DELLE VERIFICHE
    # -----------------------------------------------------

    # Analizza cardinalità e valori mancanti.
    frequenze = analizza_cardinalita(
        dati_train
    )

    # Mostra le categorie più frequenti.
    analizza_categorie_frequenti(
        frequenze
    )

    # Confronta differenti soglie di rarità.
    analizza_categorie_rare(
        frequenze
    )

    # Verifica le categorie non osservate
    # durante l'addestramento dei singoli fold.
    analizza_categorie_sconosciute(
        dati_train,
        vin_train
    )

    # Stima il numero di colonne
    # e il costo delle matrici.
    stima_dimensionalita(
        frequenze,
        len(vin_train)
    )


    # -----------------------------------------------------
    # 14. CONFERMA DEL COMPLETAMENTO
    # -----------------------------------------------------

    print("\nVerifica preliminare completata.")

    print(
        "Statistiche calcolate esclusivamente "
        "sul training set."
    )

    print(
        "Nessuna categoria raggruppata."
    )

    print(
        "Nessuna codifica One-Hot effettuata."
    )

    print(
        "Nessun modello addestrato."
    )

    print(
        "Il dataset filtrato non è stato modificato."
    )

    print(
        "Il test set non è stato utilizzato "
        "per le statistiche categoriche."
    )


# Esegue la funzione principale soltanto quando
# lo script viene avviato direttamente.
if __name__ == "__main__":
    main()
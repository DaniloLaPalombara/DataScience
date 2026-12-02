import csv
import re
from collections import Counter
from datetime import datetime

import numpy as np

# Riutilizza le funzioni già sviluppate
# negli esperimenti precedenti.
from gestione_percorrenze import (
    CARTELLA_PROGETTO,
    leggi_dataset,
    seleziona_training,
    individua_percorrenze_sospette
)


# ---------------------------------------------------------
# 1. ESTRAZIONE DELL'ANNO DI VENDITA
# ---------------------------------------------------------

def estrai_anno_vendita(data):
    """Estrae l'anno dalla data originale di vendita."""

    # Rimuove eventuali spazi iniziali e finali.
    data = data.strip()

    # Gestisce il formato ISO, ad esempio:
    # 2015-01-15 oppure 2015-01-15T12:30:00.
    risultato = re.match(
        r"^(\d{4}-\d{2}-\d{2})(?:$|[T ])",
        data
    )

    if risultato:

        # Verifica che la data sia effettivamente valida.
        data_convertita = datetime.strptime(
            risultato.group(1),
            "%Y-%m-%d"
        )

        return data_convertita.year

    # Gestisce il formato testuale inglese, ad esempio:
    # Tue Dec 16 2014 12:30:00 GMT-0800 (PST).
    risultato = re.match(
        r"^[A-Za-z]{3}\s+"
        r"([A-Za-z]{3})\s+"
        r"(\d{1,2})\s+"
        r"(\d{4})(?:\s|$)",
        data
    )

    if risultato:

        # Associa i nomi inglesi dei mesi
        # ai rispettivi valori numerici.
        mesi = {
            "jan": 1,
            "feb": 2,
            "mar": 3,
            "apr": 4,
            "may": 5,
            "jun": 6,
            "jul": 7,
            "aug": 8,
            "sep": 9,
            "oct": 10,
            "nov": 11,
            "dec": 12
        }

        mese_testuale = risultato.group(1).lower()

        # Verifica che il mese sia riconosciuto.
        if mese_testuale not in mesi:

            raise ValueError(
                f"Mese non riconosciuto: {data}"
            )

        # Recupera giorno, mese e anno.
        giorno = int(risultato.group(2))
        mese = mesi[mese_testuale]
        anno = int(risultato.group(3))

        # Verifica la validità della data.
        data_convertita = datetime(
            anno,
            mese,
            giorno
        )

        return data_convertita.year

    # Segnala eventuali formati non riconosciuti,
    # evitando interpretazioni arbitrarie.
    raise ValueError(
        f"Formato della data non riconosciuto: {data}"
    )


# ---------------------------------------------------------
# 2. LETTURA DELLE DATE DI VENDITA
# ---------------------------------------------------------

def leggi_anni_vendita(percorso_csv, vin_originali):
    """Legge gli anni di vendita dal dataset filtrato."""

    # Inizializza le liste degli anni e dei VIN.
    anni_vendita = []
    vin_date = []

    # Conserva alcuni esempi delle date originali.
    esempi_date = []

    with percorso_csv.open(
        encoding="utf-8-sig",
        newline=""
    ) as file:

        # Accede alle colonne attraverso il loro nome.
        lettore = csv.DictReader(file)

        for vendita in lettore:

            # Recupera la data originale.
            data = vendita["saledate"]

            # Conserva i primi cinque esempi
            # per verificare il formato utilizzato.
            if len(esempi_date) < 5:

                esempi_date.append(data)

            # Estrae l'anno della vendita.
            anno = estrai_anno_vendita(data)

            anni_vendita.append(anno)

            # Normalizza il VIN come negli altri script.
            vin_date.append(
                vendita["vin"].strip().upper()
            )

    # Converte le liste in array NumPy.
    anni_vendita = np.asarray(
        anni_vendita,
        dtype=float
    )

    vin_date = np.asarray(
        vin_date,
        dtype=str
    )

    # Verifica che le due letture del dataset
    # abbiano mantenuto lo stesso ordine delle righe.
    assert np.array_equal(
        vin_date,
        vin_originali
    ), "Ordine dei VIN non coerente."

    # Mostra alcuni esempi del formato originale.
    print("\nESEMPI DELLE DATE DI VENDITA")
    print("-" * 75)

    for data in esempi_date:

        print(data)

    return anni_vendita


# ---------------------------------------------------------
# 3. ANALISI DELLE DATE DI VENDITA
# ---------------------------------------------------------

def analizza_anni_vendita(anni_vendita):
    """Mostra la distribuzione degli anni di vendita."""

    print("\nDISTRIBUZIONE DEGLI ANNI DI VENDITA")
    print("-" * 75)

    # Conta le osservazioni associate a ciascun anno.
    frequenze = Counter(
        anni_vendita.astype(int)
    )

    # Mostra gli anni in ordine crescente.
    for anno, numero in sorted(frequenze.items()):

        print(
            f"{anno}: {numero} vendite"
        )

    # Verifica la completezza del conteggio.
    assert sum(frequenze.values()) == len(anni_vendita)

    # Mostra l'intervallo temporale osservato.
    print(
        f"\nPrimo anno di vendita: "
        f"{int(anni_vendita.min())}"
    )

    print(
        f"Ultimo anno di vendita: "
        f"{int(anni_vendita.max())}"
    )


# ---------------------------------------------------------
# 4. ANALISI DELL'ETA' DEI VEICOLI
# ---------------------------------------------------------

def analizza_eta(eta, prezzi):
    """Analizza la distribuzione dell'età dei veicoli."""

    print("\nANALISI DELL'ETA' DEI VEICOLI")
    print("-" * 75)

    # Calcola le principali statistiche descrittive.
    print(f"Eta' minima: {eta.min():.0f}")
    print(f"Eta' massima: {eta.max():.0f}")
    print(f"Eta' media: {eta.mean():.2f}")
    print(f"Eta' mediana: {np.median(eta):.2f}")

    # Calcola il primo e il terzo quartile.
    q1, q3 = np.percentile(
        eta,
        [25, 75]
    )

    print(f"Primo quartile: {q1:.2f}")
    print(f"Terzo quartile: {q3:.2f}")

    # Individua le tre possibili situazioni.
    gruppi = {
        "Eta' negativa": eta < 0,
        "Eta' pari a zero": eta == 0,
        "Eta' positiva": eta > 0
    }

    print("\nDISTRIBUZIONE PER TIPO DI ETA'")
    print("-" * 85)

    print(
        f"{'Gruppo':<25}"
        f"{'Vendite':>12}"
        f"{'Quota (%)':>15}"
        f"{'Prezzo mediano':>20}"
    )

    # Calcola numerosità e prezzo mediano
    # per ciascun gruppo.
    for nome, maschera in gruppi.items():

        numero = int(maschera.sum())

        quota = numero / len(eta) * 100

        prezzo_mediano = (
            np.median(prezzi[maschera])
            if numero > 0
            else np.nan
        )

        print(
            f"{nome:<25}"
            f"{numero:>12}"
            f"{quota:>15.4f}"
            f"{prezzo_mediano:>20.2f}"
        )

    # Verifica che i gruppi comprendano
    # tutte le osservazioni.
    assert sum(
        maschera.sum()
        for maschera in gruppi.values()
    ) == len(eta)


# ---------------------------------------------------------
# 5. DISTRIBUZIONE DELLE VENDITE PER ETA'
# ---------------------------------------------------------

def analizza_distribuzione_eta(eta, prezzi):
    """Calcola frequenze e prezzi mediani per età."""

    print("\nDISTRIBUZIONE DELLE VENDITE PER ETA'")
    print("-" * 75)

    print(
        f"{'Eta':<15}"
        f"{'Vendite':>15}"
        f"{'Prezzo mediano (USD)':>25}"
    )

    # Analizza separatamente ogni età osservata.
    for valore in np.unique(eta):

        # Individua le vendite con l'età considerata.
        maschera = eta == valore

        numero = int(maschera.sum())

        mediana = np.median(
            prezzi[maschera]
        )

        print(
            f"{int(valore):<15}"
            f"{numero:>15}"
            f"{mediana:>25.2f}"
        )


# ---------------------------------------------------------
# 6. ANALISI DELLE ETA' NEGATIVE
# ---------------------------------------------------------

def analizza_eta_negative(
    anni_modello,
    anni_vendita,
    eta
):
    """Approfondisce i veicoli con età negativa."""

    print("\nAPPROFONDIMENTO DELLE ETA' NEGATIVE")
    print("-" * 75)

    # Seleziona le osservazioni con età negativa.
    maschera = eta < 0

    numero = int(maschera.sum())

    print(f"Vendite con eta' negativa: {numero}")

    # Conta le combinazioni di anno modello
    # e anno di vendita che generano età negative.
    combinazioni = Counter(
        zip(
            anni_modello[maschera].astype(int),
            anni_vendita[maschera].astype(int)
        )
    )

    print(
        f"\n{'Anno modello':<20}"
        f"{'Anno vendita':>20}"
        f"{'Vendite':>15}"
    )

    # Mostra le combinazioni osservate.
    for (
        anno_modello,
        anno_vendita
    ), conteggio in sorted(combinazioni.items()):

        print(
            f"{anno_modello:<20}"
            f"{anno_vendita:>20}"
            f"{conteggio:>15}"
        )

    # Verifica che tutte le età negative
    # siano state considerate.
    assert sum(combinazioni.values()) == numero


# ---------------------------------------------------------
# 7. VERIFICA DELLA PERCORRENZA ANNUA
# ---------------------------------------------------------

def analizza_percorrenza_annua(X, eta):
    """Valuta preliminarmente la percorrenza annua."""

    # Recupera le percorrenze originali.
    percorrenze = X[:, 1].copy()

    # Individua le letture sospette secondo
    # la strategia selezionata in precedenza.
    maschera_sospette = (
        individua_percorrenze_sospette(percorrenze)
    )

    # Individua le percorrenze originariamente mancanti.
    maschera_mancanti = np.isnan(percorrenze)

    # Rappresenta le letture sospette come NaN.
    # Non vengono ancora effettuate imputazioni.
    percorrenze[maschera_sospette] = np.nan

    print("\nVERIFICA DELLA PERCORRENZA ANNUA")
    print("-" * 85)

    print(
        f"Percorrenze sospette: "
        f"{int(maschera_sospette.sum())}"
    )

    print(
        f"Percorrenze originariamente mancanti: "
        f"{int(maschera_mancanti.sum())}"
    )

    print(
        f"Percorrenze complessivamente da imputare: "
        f"{int(np.isnan(percorrenze).sum())}"
    )

    # Individua i veicoli con età non positiva
    # e percorrenza disponibile e non sospetta.
    maschera_eta_non_positiva = (
        (eta <= 0)
        & np.isfinite(percorrenze)
    )

    print(
        f"Eta' non positiva con percorrenza valida: "
        f"{int(maschera_eta_non_positiva.sum())}"
    )

    # Costruisce una prima versione della feature
    # utilizzando un denominatore minimo pari a 1.
    #
    # Questa scelta evita divisioni per zero
    # e valori negativi della percorrenza annua.
    denominatore = np.maximum(eta, 1)

    percorrenza_annua = (
        percorrenze / denominatore
    )

    # Seleziona soltanto i valori disponibili.
    valori_validi = percorrenza_annua[
        np.isfinite(percorrenza_annua)
    ]

    # Verifica che non siano presenti valori infiniti.
    assert not np.isinf(percorrenza_annua).any()

    # Verifica che le percorrenze annue
    # disponibili non siano negative.
    assert (valori_validi >= 0).all()

    # Calcola le principali statistiche descrittive.
    percentili = np.percentile(
        valori_validi,
        [25, 50, 75, 95, 99]
    )

    print("\nSTATISTICHE DELLA PERCORRENZA ANNUA")

    print(f"Valori disponibili: {len(valori_validi)}")

    print(
        f"Valori mancanti: "
        f"{int(np.isnan(percorrenza_annua).sum())}"
    )

    print(f"Minimo: {valori_validi.min():.2f}")
    print(f"Massimo: {valori_validi.max():.2f}")
    print(f"Media: {valori_validi.mean():.2f}")

    # Mostra i percentili calcolati.
    for percentile, valore in zip(
        [25, 50, 75, 95, 99],
        percentili
    ):

        print(
            f"Percentile {percentile}: "
            f"{valore:.2f}"
        )

    # Conta le percorrenze annue particolarmente elevate.
    #
    # Le soglie hanno uno scopo esclusivamente
    # diagnostico e non comportano esclusioni.
    print("\nPERCORRENZE ANNUE ELEVATE")

    for soglia in [50000, 100000, 200000]:

        numero = int(
            (valori_validi > soglia).sum()
        )

        print(
            f"Superiori a {soglia}: "
            f"{numero}"
        )


# ---------------------------------------------------------
# 8. VERIFICA DELLA TRASFORMAZIONE LOGARITMICA
# ---------------------------------------------------------

def analizza_logaritmo(X):
    """Verifica la trasformazione della percorrenza."""

    # Recupera una copia delle percorrenze originali.
    percorrenze = X[:, 1].copy()

    # Applica il trattamento delle letture sospette.
    maschera_sospette = (
        individua_percorrenze_sospette(percorrenze)
    )

    percorrenze[maschera_sospette] = np.nan

    # Verifica che i valori disponibili
    # non siano negativi.
    assert (
        percorrenze[np.isfinite(percorrenze)] >= 0
    ).all()

    # Calcola log(1 + odometer).
    #
    # L'aggiunta di 1 rende la trasformazione
    # definita anche per eventuali percorrenze nulle.
    log_odometer = np.log1p(percorrenze)

    # Seleziona i valori trasformati disponibili.
    valori_validi = log_odometer[
        np.isfinite(log_odometer)
    ]

    # Verifica l'assenza di valori infiniti.
    assert not np.isinf(log_odometer).any()

    print("\nVERIFICA DELLA TRASFORMAZIONE LOGARITMICA")
    print("-" * 85)

    print(f"Valori disponibili: {len(valori_validi)}")

    print(
        f"Valori mancanti: "
        f"{int(np.isnan(log_odometer).sum())}"
    )

    print(
        f"Minimo trasformato: "
        f"{valori_validi.min():.4f}"
    )

    print(
        f"Massimo trasformato: "
        f"{valori_validi.max():.4f}"
    )

    print(
        f"Mediana trasformata: "
        f"{np.median(valori_validi):.4f}"
    )


# ---------------------------------------------------------
# 9. FUNZIONE PRINCIPALE
# ---------------------------------------------------------

def main():

    # Definisce il percorso del dataset filtrato.
    percorso_csv = (
        CARTELLA_PROGETTO
        / "dati"
        / "vendite_filtrate.csv"
    )

    # Riutilizza la funzione di lettura già verificata.
    X, y, vin = leggi_dataset(percorso_csv)

    # Recupera gli anni effettivi di vendita.
    anni_vendita = leggi_anni_vendita(
        percorso_csv,
        vin
    )

    # Verifica la corrispondenza delle dimensioni.
    assert len(X) == len(y) == len(vin)
    assert len(X) == len(anni_vendita)
    assert len(X) == 558799

    # Aggiunge temporaneamente l'anno di vendita
    # alle caratteristiche originali.
    #
    # Questa operazione consente di riutilizzare
    # la precedente suddivisione per VIN.
    X_esteso = np.column_stack([
        X,
        anni_vendita
    ])

    print("\nFEATURE ENGINEERING")
    print("VERIFICA PRELIMINARE DELLE NUOVE FEATURE")
    print("-" * 85)

    # Seleziona esclusivamente il training set.
    X_train, y_train, vin_train = seleziona_training(
        X_esteso,
        y,
        vin
    )

    # Recupera anno del modello e anno di vendita.
    anni_modello_train = X_train[:, 0]
    anni_vendita_train = X_train[:, 3]

    # Calcola l'età come differenza tra gli anni.
    eta = (
        anni_vendita_train
        - anni_modello_train
    )

    # Verifica che tutte le età siano disponibili.
    assert np.isfinite(eta).all()

    # Verifica che le età siano numeri interi.
    assert (eta == np.floor(eta)).all()


    # -----------------------------------------------------
    # 10. ESECUZIONE DELLE VERIFICHE
    # -----------------------------------------------------

    # Analizza gli anni di vendita.
    analizza_anni_vendita(
        anni_vendita_train
    )

    # Analizza le statistiche dell'età.
    analizza_eta(
        eta,
        y_train
    )

    # Analizza frequenze e prezzi per età.
    analizza_distribuzione_eta(
        eta,
        y_train
    )

    # Approfondisce le età negative.
    analizza_eta_negative(
        anni_modello_train,
        anni_vendita_train,
        eta
    )

    # Verifica la costruzione della percorrenza annua.
    analizza_percorrenza_annua(
        X_train,
        eta
    )

    # Verifica la trasformazione logaritmica.
    analizza_logaritmo(X_train)


    # -----------------------------------------------------
    # 11. CONFERMA DEL COMPLETAMENTO
    # -----------------------------------------------------

    print("\nVerifica preliminare completata.")

    print(
        "Le statistiche delle nuove feature "
        "sono state calcolate sul training set."
    )

    print(
        "Nessuna vendita eliminata "
        "dal dataset filtrato."
    )

    print(
        "Nessuna imputazione effettuata."
    )

    print(
        "Nessun modello addestrato."
    )


# Esegue la funzione principale soltanto
# quando lo script viene avviato direttamente.
if __name__ == "__main__":
    main()
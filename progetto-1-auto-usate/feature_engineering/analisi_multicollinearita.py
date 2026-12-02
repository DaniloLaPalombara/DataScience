from collections import defaultdict

import numpy as np
import matplotlib.pyplot as plt

# Riutilizza il percorso principale del progetto.
from gestione_percorrenze import CARTELLA_PROGETTO

# Riutilizza la preparazione del training set
# utilizzata nell'ottimizzazione delle categorie.
from ottimizzazione_soglia import prepara_training

# Riutilizza il preprocessore e i nomi
# delle variabili categoriche della strategia V.
from codifica_categoriche import (
    crea_preprocessore,
    VARIABILI_CATEGORICHE
)

# Recupera i nomi delle caratteristiche numeriche
# direttamente dall'esperimento precedente.
from nuove_feature import NOMI_FEATURE


# ---------------------------------------------------------
# 1. PARAMETRI DELL'ANALISI
# ---------------------------------------------------------

# Mantiene la configurazione selezionata
# durante la codifica delle variabili categoriche.
STRATEGIA = "V"

SOGLIA_FREQUENZA = 5

STRATEGIA_NUMERICA = "N"

# Definisce una soglia diagnostica per individuare
# correlazioni lineari particolarmente elevate.
SOGLIA_CORRELAZIONE = 0.80

# Definisce le soglie interpretative del VIF.
SOGLIA_VIF_ELEVATO = 5

SOGLIA_VIF_CRITICO = 10

# Definisce la tolleranza utilizzata per riconoscere
# dipendenze lineari numericamente esatte.
TOLLERANZA_R2 = 1e-12


# ---------------------------------------------------------
# 2. PREPARAZIONE DELLE CARATTERISTICHE
# ---------------------------------------------------------

def prepara_caratteristiche(X):
    """Costruisce le feature della strategia selezionata."""

    print("\nPREPARAZIONE DELLE CARATTERISTICHE")
    print("-" * 90)

    # Costruisce lo stesso preprocessore
    # degli esperimenti predittivi precedenti.
    preprocessore = crea_preprocessore(
        STRATEGIA,
        SOGLIA_FREQUENZA
    )

    # Apprende imputazione, trasformazioni,
    # standardizzazione e codifica categorica
    # utilizzando esclusivamente il training set.
    #
    # In questa fase il preprocessing viene effettuato
    # sul training completo perché l'obiettivo
    # è esclusivamente diagnostico.
    X_trasformato = preprocessore.fit_transform(X)

    # Verifica che la matrice complessiva sia sparsa.
    assert hasattr(X_trasformato, "nnz"), (
        "La matrice trasformata non è sparsa."
    )

    # Recupera i nomi delle feature numeriche
    # della strategia N.
    nomi_numerici = list(
        NOMI_FEATURE[STRATEGIA_NUMERICA]
    )

    numero_numeriche = len(nomi_numerici)

    assert numero_numeriche == 8

    # Converte in formato denso soltanto
    # il piccolo blocco delle feature numeriche.
    #
    # Le migliaia di colonne categoriche
    # rimangono in formato sparso.
    X_numerico = (
        X_trasformato[:, :numero_numeriche]
        .toarray()
    )

    # Verifica che le caratteristiche numeriche
    # non contengano valori mancanti o infiniti.
    assert np.isfinite(X_numerico).all()

    # Calcola il numero complessivo delle feature.
    numero_totale = X_trasformato.shape[1]

    numero_categoriche = (
        numero_totale - numero_numeriche
    )

    # Calcola la densità della matrice complessiva.
    densita = (
        X_trasformato.nnz
        / (
            X_trasformato.shape[0]
            * X_trasformato.shape[1]
        )
        * 100
    )

    print(f"Vendite analizzate: {len(X)}")

    print(
        f"Feature numeriche: {numero_numeriche}"
    )

    print(
        f"Feature categoriche codificate: "
        f"{numero_categoriche}"
    )

    print(
        f"Feature complessive: {numero_totale}"
    )

    print(
        f"Densita' della matrice: {densita:.4f}%"
    )

    # Mostra i nomi delle caratteristiche numeriche.
    print("\nCARATTERISTICHE NUMERICHE")

    for indice, nome in enumerate(
        nomi_numerici,
        start=1
    ):

        print(f"{indice}. {nome}")

    return (
        X_trasformato,
        X_numerico,
        nomi_numerici,
        preprocessore
    )


# ---------------------------------------------------------
# 3. MATRICE DI CORRELAZIONE NUMERICA
# ---------------------------------------------------------

def analizza_correlazioni(X, nomi):
    """Calcola le correlazioni tra feature numeriche."""

    # Verifica l'assenza di caratteristiche costanti.
    #
    # Una caratteristica con varianza nulla
    # non possiede una correlazione definita.
    deviazioni = np.std(X, axis=0)

    assert (deviazioni > 0).all(), (
        "Sono presenti feature numeriche costanti."
    )

    # Calcola la matrice di correlazione di Pearson.
    #
    # rowvar=False indica che le variabili
    # sono rappresentate dalle colonne.
    correlazioni = np.corrcoef(
        X,
        rowvar=False
    )

    # Verifica la struttura della matrice.
    assert correlazioni.shape == (
        len(nomi),
        len(nomi)
    )

    # Verifica la simmetria della matrice.
    assert np.allclose(
        correlazioni,
        correlazioni.T
    )

    # Verifica che la diagonale sia unitaria.
    assert np.allclose(
        np.diag(correlazioni),
        1.0
    )

    print("\nMATRICE DI CORRELAZIONE DI PEARSON")
    print("-" * 100)

    # Utilizza identificativi sintetici
    # per rendere leggibile la tabella nel terminale.
    identificativi = [
        f"F{i + 1}"
        for i in range(len(nomi))
    ]

    print(
        f"{'Feature':<10}"
        + "".join(
            f"{nome:>10}"
            for nome in identificativi
        )
    )

    # Stampa ciascuna riga della matrice.
    for indice, riga in enumerate(correlazioni):

        print(
            f"{identificativi[indice]:<10}"
            + "".join(
                f"{valore:>10.3f}"
                for valore in riga
            )
        )

    print("\nLEGENDA")

    for identificativo, nome in zip(
        identificativi,
        nomi
    ):

        print(f"{identificativo}: {nome}")

    return correlazioni


# ---------------------------------------------------------
# 4. INDIVIDUAZIONE DELLE CORRELAZIONI ELEVATE
# ---------------------------------------------------------

def analizza_correlazioni_elevate(
    correlazioni,
    nomi
):
    """Individua le coppie maggiormente correlate."""

    coppie = []

    # Analizza soltanto la parte superiore
    # della matrice, escludendo la diagonale.
    #
    # In questo modo ogni coppia viene
    # considerata una sola volta.
    for i in range(len(nomi)):

        for j in range(i + 1, len(nomi)):

            valore = correlazioni[i, j]

            coppie.append((
                nomi[i],
                nomi[j],
                valore
            ))

    # Ordina le coppie per valore assoluto
    # decrescente della correlazione.
    coppie.sort(
        key=lambda elemento: abs(elemento[2]),
        reverse=True
    )

    print("\nCORRELAZIONI TRA CARATTERISTICHE")
    print("-" * 110)

    print(
        f"{'Prima feature':<32}"
        f"{'Seconda feature':<32}"
        f"{'Pearson':>12}"
        f"{'Elevata':>12}"
    )

    numero_elevate = 0

    # Mostra tutte le coppie analizzate.
    for prima, seconda, valore in coppie:

        elevata = (
            abs(valore) >= SOGLIA_CORRELAZIONE
        )

        if elevata:
            numero_elevate += 1

        print(
            f"{prima:<32}"
            f"{seconda:<32}"
            f"{valore:>12.4f}"
            f"{'SI' if elevata else 'NO':>12}"
        )

    print(
        f"\nSoglia di correlazione assoluta: "
        f"{SOGLIA_CORRELAZIONE}"
    )

    print(
        f"Coppie analizzate: {len(coppie)}"
    )

    print(
        f"Coppie con correlazione elevata: "
        f"{numero_elevate}"
    )

    return coppie


# ---------------------------------------------------------
# 5. CALCOLO DEL VARIANCE INFLATION FACTOR
# ---------------------------------------------------------

def calcola_vif(X, nomi):
    """Calcola il VIF di ogni caratteristica numerica."""

    risultati = []

    print("\nVARIANCE INFLATION FACTOR")
    print("-" * 105)

    print(
        f"{'Feature':<35}"
        f"{'R2 ausiliario':>18}"
        f"{'VIF':>15}"
        f"{'Interpretazione':>25}"
    )

    # Utilizza a turno ciascuna caratteristica
    # come variabile dipendente.
    for indice, nome in enumerate(nomi):

        # Seleziona la caratteristica da analizzare.
        y_ausiliario = X[:, indice]

        # Seleziona tutte le altre feature numeriche
        # come variabili indipendenti.
        X_ausiliario = np.delete(
            X,
            indice,
            axis=1
        )

        # Aggiunge una colonna di uno
        # per rappresentare l'intercetta.
        X_ausiliario = np.column_stack([
            np.ones(len(X)),
            X_ausiliario
        ])

        # Risolve il problema ai minimi quadrati
        # senza invertire esplicitamente la matrice.
        #
        # Questa formulazione è preferibile
        # in presenza di dipendenze numeriche.
        coefficienti = np.linalg.lstsq(
            X_ausiliario,
            y_ausiliario,
            rcond=None
        )[0]

        # Ricostruisce i valori previsti
        # della caratteristica analizzata.
        previsioni = (
            X_ausiliario @ coefficienti
        )

        # Calcola la somma dei quadrati
        # dei residui della regressione ausiliaria.
        ss_residua = np.sum(
            (y_ausiliario - previsioni) ** 2
        )

        # Calcola la variabilità complessiva
        # della caratteristica analizzata.
        ss_totale = np.sum(
            (
                y_ausiliario
                - y_ausiliario.mean()
            ) ** 2
        )

        assert ss_totale > 0

        # Calcola la quota di variabilità residua.
        quota_residua = (
            ss_residua / ss_totale
        )

        # Calcola il coefficiente di determinazione.
        r2 = 1 - quota_residua

        # Il VIF è il reciproco della quota residua.
        #
        # Una quota praticamente nulla indica
        # una dipendenza lineare numericamente esatta.
        if quota_residua <= TOLLERANZA_R2:

            vif = np.inf

            interpretazione = "Dipendenza esatta"

        else:

            vif = 1 / quota_residua

            # Classifica il VIF secondo
            # le soglie diagnostiche definite.
            if vif >= SOGLIA_VIF_CRITICO:

                interpretazione = "Critico"

            elif vif >= SOGLIA_VIF_ELEVATO:

                interpretazione = "Elevato"

            else:

                interpretazione = "Contenuto"

        risultati.append({
            "nome": nome,
            "r2": r2,
            "vif": vif,
            "interpretazione": interpretazione
        })

        # Gestisce la stampa del VIF infinito.
        testo_vif = (
            "INF"
            if np.isinf(vif)
            else f"{vif:.4f}"
        )

        print(
            f"{nome:<35}"
            f"{r2:>18.6f}"
            f"{testo_vif:>15}"
            f"{interpretazione:>25}"
        )

    # Ordina i risultati dal VIF maggiore al minore.
    risultati.sort(
        key=lambda risultato: risultato["vif"],
        reverse=True
    )

    print("\nRIEPILOGO VIF")

    print(
        f"Feature analizzate: {len(risultati)}"
    )

    print(
        "Feature con VIF almeno pari a 5:",
        sum(
            risultato["vif"] >= 5
            for risultato in risultati
        )
    )

    print(
        "Feature con VIF almeno pari a 10:",
        sum(
            risultato["vif"] >= 10
            for risultato in risultati
        )
    )

    print(
        "Feature con VIF infinito:",
        sum(
            np.isinf(risultato["vif"])
            for risultato in risultati
        )
    )

    return risultati


# ---------------------------------------------------------
# 6. RANGO E CONDIZIONAMENTO NUMERICO
# ---------------------------------------------------------

def analizza_condizionamento(X):
    """Analizza la stabilità del blocco numerico."""

    # Aggiunge l'intercetta alla matrice numerica.
    X_intercetta = np.column_stack([
        np.ones(len(X)),
        X
    ])

    # Calcola i valori singolari della matrice.
    #
    # compute_uv=False evita di costruire
    # le matrici dei vettori singolari.
    valori_singolari = np.linalg.svd(
        X_intercetta,
        compute_uv=False
    )

    # Determina la tolleranza numerica
    # utilizzata per stimare il rango.
    tolleranza = (
        valori_singolari[0]
        * max(X_intercetta.shape)
        * np.finfo(float).eps
    )

    # Conta i valori singolari superiori
    # alla tolleranza numerica.
    rango = int(
        (valori_singolari > tolleranza).sum()
    )

    # Calcola il numero di condizionamento.
    #
    # Una matrice priva di rango pieno
    # viene considerata numericamente singolare.
    if rango < X_intercetta.shape[1]:

        condizionamento = np.inf

    else:

        condizionamento = (
            valori_singolari[0]
            / valori_singolari[-1]
        )

    print("\nCONDIZIONAMENTO DELLE FEATURE NUMERICHE")
    print("-" * 90)

    print(
        "Colonne numeriche, inclusa intercetta:",
        X_intercetta.shape[1]
    )

    print(f"Rango numerico: {rango}")

    print(
        f"Valore singolare massimo: "
        f"{valori_singolari[0]:.6f}"
    )

    print(
        f"Valore singolare minimo: "
        f"{valori_singolari[-1]:.6f}"
    )

    print(
        f"Numero di condizionamento: "
        f"{condizionamento:.6f}"
    )

    print("\nVALORI SINGOLARI")

    for indice, valore in enumerate(
        valori_singolari,
        start=1
    ):

        print(f"{indice}: {valore:.6f}")

    return condizionamento


# ---------------------------------------------------------
# 7. ANALISI DELLE VARIABILI CATEGORICHE
# ---------------------------------------------------------

def analizza_blocchi_categorici(
    X_trasformato,
    preprocessore,
    numero_numeriche
):
    """Verifica la struttura dei blocchi One-Hot."""

    # Recupera l'encoder categorico addestrato
    # all'interno del ColumnTransformer.
    encoder = (
        preprocessore
        .named_transformers_["categoriche"]
    )

    # Recupera le categorie effettivamente
    # rappresentate dalle colonne dell'encoder.
    categorie = encoder.encoder_.categories_

    # Seleziona esclusivamente il blocco categorico.
    #
    # La matrice rimane in formato sparso.
    X_categorico = X_trasformato[
        :,
        numero_numeriche:
    ].tocsc()

    print("\nANALISI DEI BLOCCHI ONE-HOT")
    print("-" * 110)

    print(
        f"{'Variabile':<28}"
        f"{'Colonne':>12}"
        f"{'Colonne attive':>18}"
        f"{'Colonne nulle':>18}"
        f"{'Somma unitaria':>20}"
    )

    # Utilizza un indice progressivo per individuare
    # le colonne appartenenti a ciascuna variabile.
    inizio = 0

    totale_colonne_nulle = 0

    numero_blocchi_unitari = 0

    risultati = []

    # Analizza separatamente ciascun blocco One-Hot.
    for nome, elenco_categorie in zip(
        VARIABILI_CATEGORICHE,
        categorie
    ):

        numero_colonne = len(elenco_categorie)

        fine = inizio + numero_colonne

        # Estrae il blocco senza convertirlo
        # in una matrice densa.
        blocco = X_categorico[:, inizio:fine]

        # Calcola le frequenze delle categorie
        # sommando gli elementi di ogni colonna.
        frequenze = np.asarray(
            blocco.sum(axis=0)
        ).ravel()

        # Individua le colonne completamente nulle.
        colonne_nulle = int(
            (frequenze == 0).sum()
        )

        colonne_attive = (
            numero_colonne - colonne_nulle
        )

        # Verifica che ciascuna osservazione
        # abbia esattamente una categoria attiva.
        somme_righe = np.asarray(
            blocco.sum(axis=1)
        ).ravel()

        somma_unitaria = np.allclose(
            somme_righe,
            1.0
        )

        # Registra le dipendenze dovute
        # alla somma delle colonne del blocco.
        if somma_unitaria:

            numero_blocchi_unitari += 1

        totale_colonne_nulle += colonne_nulle

        print(
            f"{nome:<28}"
            f"{numero_colonne:>12}"
            f"{colonne_attive:>18}"
            f"{colonne_nulle:>18}"
            f"{'SI' if somma_unitaria else 'NO':>20}"
        )

        # Mostra le categorie associate
        # alle colonne completamente nulle.
        for categoria, frequenza in zip(
            elenco_categorie,
            frequenze
        ):

            if frequenza == 0:

                print(
                    f"  Colonna nulla: {categoria}"
                )

        risultati.append({
            "nome": nome,
            "colonne": numero_colonne,
            "attive": colonne_attive,
            "nulle": colonne_nulle
        })

        # Aggiorna il punto di partenza
        # del blocco successivo.
        inizio = fine

    # Verifica che tutte le colonne categoriche
    # siano state analizzate.
    assert inizio == X_categorico.shape[1]

    # Le colonne nulle e le relazioni unitarie
    # dei blocchi disgiunti forniscono un limite
    # inferiore alle dipendenze lineari note
    # della matrice comprendente l'intercetta.
    dipendenze_minime = (
        totale_colonne_nulle
        + numero_blocchi_unitari
    )

    print("\nRIEPILOGO DELLE DIPENDENZE ONE-HOT")

    print(
        f"Colonne categoriche: "
        f"{X_categorico.shape[1]}"
    )

    print(
        f"Colonne completamente nulle: "
        f"{totale_colonne_nulle}"
    )

    print(
        f"Blocchi con somma unitaria: "
        f"{numero_blocchi_unitari}"
    )

    print(
        "Numero minimo di dipendenze lineari note:",
        dipendenze_minime
    )

    print(
        "Il conteggio non rappresenta "
        "il rango esatto della matrice complessiva."
    )

    return risultati


# ---------------------------------------------------------
# 8. DIPENDENZE GERARCHICHE TRA CATEGORIE
# ---------------------------------------------------------

def verifica_dipendenza_gerarchica(
    valori,
    nome_dettaglio,
    nome_generale
):
    """Verifica se il dettaglio determina la categoria generale."""

    # Recupera gli indici delle due variabili.
    indice_dettaglio = (
        VARIABILI_CATEGORICHE.index(
            nome_dettaglio
        )
    )

    indice_generale = (
        VARIABILI_CATEGORICHE.index(
            nome_generale
        )
    )

    # Associa a ciascuna categoria dettagliata
    # tutte le categorie generali osservate.
    associazioni = defaultdict(set)

    # Conserva il numero di vendite
    # relative alle categorie dettagliate.
    frequenze = defaultdict(int)

    for dettaglio, generale in zip(
        valori[:, indice_dettaglio],
        valori[:, indice_generale]
    ):

        associazioni[dettaglio].add(generale)

        frequenze[dettaglio] += 1

    # Una categoria dettagliata determina
    # univocamente quella generale quando
    # è associata a una sola denominazione.
    univoche = {
        categoria
        for categoria, generali
        in associazioni.items()
        if len(generali) == 1
    }

    # Individua le categorie dettagliate
    # associate a più categorie generali.
    ambigue = {
        categoria
        for categoria, generali
        in associazioni.items()
        if len(generali) > 1
    }

    # Conta le vendite interessate dalle
    # associazioni non univoche.
    vendite_ambigue = sum(
        frequenze[categoria]
        for categoria in ambigue
    )

    totale_vendite = len(valori)

    quota_ambigue = (
        vendite_ambigue
        / totale_vendite
        * 100
    )

    quota_univoche = (
        100 - quota_ambigue
    )

    # Verifica la completezza dei conteggi.
    assert len(univoche) + len(ambigue) == len(
        associazioni
    )

    print(
        f"\n{nome_dettaglio} -> {nome_generale}"
    )

    print("-" * 90)

    print(
        f"Categorie dettagliate osservate: "
        f"{len(associazioni)}"
    )

    print(
        f"Categorie con associazione univoca: "
        f"{len(univoche)}"
    )

    print(
        f"Categorie con associazione ambigua: "
        f"{len(ambigue)}"
    )

    print(
        f"Vendite appartenenti a categorie ambigue: "
        f"{vendite_ambigue}"
    )

    print(
        f"Quota vendite in categorie ambigue: "
        f"{quota_ambigue:.4f}%"
    )

    print(
        f"Quota vendite in categorie univoche: "
        f"{quota_univoche:.4f}%"
    )

    # Verifica se esiste una dipendenza funzionale
    # esatta sull'intero insieme analizzato.
    dipendenza_esatta = (
        len(ambigue) == 0
    )

    print(
        "Dipendenza funzionale esatta:",
        "SI" if dipendenza_esatta else "NO"
    )

    # Mostra le categorie ambigue maggiormente
    # rappresentate per approfondire il risultato.
    categorie_ordinate = sorted(
        ambigue,
        key=lambda categoria: frequenze[categoria],
        reverse=True
    )

    print("\nPrincipali categorie ambigue:")

    for categoria in categorie_ordinate[:10]:

        print(
            f"  {categoria}: "
            f"{frequenze[categoria]} vendite, "
            f"{len(associazioni[categoria])} "
            f"categorie generali"
        )

    return {
        "dettaglio": nome_dettaglio,
        "generale": nome_generale,
        "quota_univoche": quota_univoche,
        "quota_ambigue": quota_ambigue,
        "esatta": dipendenza_esatta
    }


# ---------------------------------------------------------
# 9. VERIFICA DELLA GERARCHIA CATEGORICA
# ---------------------------------------------------------

def analizza_gerarchie(X, preprocessore):
    """Analizza le dipendenze dopo il raggruppamento."""

    # Recupera l'encoder addestrato.
    encoder = (
        preprocessore
        .named_transformers_["categoriche"]
    )

    # Estrae le sei variabili categoriche
    # dalla matrice originale di ingresso.
    X_categorico = X[:, 6:]

    assert X_categorico.shape[1] == len(
        VARIABILI_CATEGORICHE
    )

    # Applica le regole di raggruppamento
    # già apprese sul training set.
    #
    # L'analisi riguarda quindi le categorie
    # effettivamente utilizzate dal modello,
    # non soltanto le denominazioni originali.
    valori_raggruppati = encoder.raggruppa(
        X_categorico
    )

    print("\nDIPENDENZE GERARCHICHE CATEGORICHE")
    print("-" * 90)

    # Definisce le tre relazioni gerarchiche
    # da verificare.
    confronti = [
        ("marca_modello", "make"),

        ("marca_modello_trim", "marca_modello"),

        ("marca_modello_trim", "make")
    ]

    risultati = []

    for dettaglio, generale in confronti:

        risultato = verifica_dipendenza_gerarchica(
            valori_raggruppati,
            dettaglio,
            generale
        )

        risultati.append(risultato)

    return risultati


# ---------------------------------------------------------
# 10. GRAFICO DELLA MATRICE DI CORRELAZIONE
# ---------------------------------------------------------

def crea_grafico_correlazioni(
    correlazioni,
    nomi,
    percorso
):
    """Rappresenta le correlazioni numeriche."""

    # Crea la figura.
    fig, ax = plt.subplots(figsize=(12, 10))

    # Utilizza una scala cromatica centrata in zero.
    immagine = ax.imshow(
        correlazioni,
        cmap="RdBu_r",
        vmin=-1,
        vmax=1
    )

    # Inserisce il valore della correlazione
    # all'interno di ciascuna cella.
    for i in range(len(nomi)):

        for j in range(len(nomi)):

            valore = correlazioni[i, j]

            colore = (
                "white"
                if abs(valore) >= 0.65
                else "black"
            )

            ax.text(
                j,
                i,
                f"{valore:.3f}",
                ha="center",
                va="center",
                color=colore,
                fontsize=10,
                fontweight="bold"
            )

    # Rende più leggibili i nomi delle feature.
    etichette = [
        nome.replace("_", " ")
        for nome in nomi
    ]

    ax.set_xticks(
        np.arange(len(nomi)),
        labels=etichette,
        rotation=35,
        ha="right"
    )

    ax.set_yticks(
        np.arange(len(nomi)),
        labels=etichette
    )

    ax.set_title(
        "Matrice di correlazione delle "
        "caratteristiche numeriche del modello",
        fontsize=15,
        fontweight="bold",
        pad=18
    )

    # Aggiunge la legenda cromatica.
    barra = fig.colorbar(
        immagine,
        ax=ax,
        fraction=0.046,
        pad=0.04
    )

    barra.set_label(
        "Coefficiente di correlazione di Pearson"
    )

    # Specifica la configurazione analizzata.
    fig.text(
        0.5,
        0.025,
        "Strategia N - Feature trasformate e "
        "standardizzate sul training set.",
        ha="center",
        fontsize=10
    )

    fig.tight_layout(
        rect=[0, 0.07, 1, 1]
    )

    # Salva il grafico.
    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ---------------------------------------------------------
# 11. GRAFICO DEL VARIANCE INFLATION FACTOR
# ---------------------------------------------------------

def crea_grafico_vif(risultati, percorso):
    """Rappresenta il VIF delle feature numeriche."""

    nomi = [
        risultato["nome"].replace("_", " ")
        for risultato in risultati
    ]

    valori = [
        risultato["vif"]
        for risultato in risultati
    ]

    # Determina un limite grafico per rappresentare
    # eventuali VIF infiniti.
    valori_finiti = [
        valore
        for valore in valori
        if np.isfinite(valore)
    ]

    limite = max(
        valori_finiti + [10]
    ) * 1.25

    # I valori infiniti vengono rappresentati
    # con una barra di lunghezza convenzionale.
    valori_grafici = [
        limite if np.isinf(valore)
        else valore
        for valore in valori
    ]

    # Assegna i colori in base alle soglie VIF.
    colori = []

    for valore in valori:

        if valore >= SOGLIA_VIF_CRITICO:

            colori.append("#C75B52")

        elif valore >= SOGLIA_VIF_ELEVATO:

            colori.append("#E0A052")

        else:

            colori.append("#487EAF")

    fig, ax = plt.subplots(figsize=(13, 8))

    # Costruisce il grafico a barre orizzontali.
    barre = ax.barh(
        nomi,
        valori_grafici,
        color=colori
    )

    # Costruisce le etichette numeriche.
    etichette = [
        "Infinito"
        if np.isinf(valore)
        else f"{valore:.2f}"
        for valore in valori
    ]

    ax.bar_label(
        barre,
        labels=etichette,
        padding=5,
        fontsize=10
    )

    # Evidenzia le soglie diagnostiche.
    ax.axvline(
        SOGLIA_VIF_ELEVATO,
        color="#E0A052",
        linestyle="--",
        label="VIF = 5"
    )

    ax.axvline(
        SOGLIA_VIF_CRITICO,
        color="#C75B52",
        linestyle="--",
        label="VIF = 10"
    )

    ax.invert_yaxis()

    # Se sono presenti VIF molto elevati,
    # utilizza una scala logaritmica per rendere
    # distinguibili anche i valori più piccoli.
    scala_logaritmica = (
        max(valori_grafici) > 100
    )

    if scala_logaritmica:

        ax.set_xscale("log")

        ax.set_xlim(
            0.8,
            max(valori_grafici) * 2
        )

    else:

        ax.set_xlim(
            0,
            max(valori_grafici + [10]) * 1.25
        )

    ax.set_title(
        "Analisi della multicollinearità "
        "mediante Variance Inflation Factor",
        fontsize=15,
        fontweight="bold",
        pad=15
    )

    ax.set_xlabel(
        "Variance Inflation Factor (VIF)"
        + (
            " - scala logaritmica"
            if scala_logaritmica
            else ""
        )
    )

    ax.legend()

    ax.grid(
        axis="x",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    # Specifica il significato delle soglie
    # e dell'eventuale rappresentazione di infinito.
    nota = (
        "VIF calcolato sulle otto feature numeriche "
        "del training set. Soglie indicative."
    )

    if any(np.isinf(valore) for valore in valori):

        nota += (
            "\nLe barre dei VIF infiniti hanno "
            "lunghezza convenzionale."
        )

    fig.text(
        0.5,
        0.025,
        nota,
        ha="center",
        fontsize=10
    )

    fig.tight_layout(
        rect=[0, 0.09, 1, 1]
    )

    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ---------------------------------------------------------
# 12. GRAFICO DELLA RIDONDANZA CATEGORICA
# ---------------------------------------------------------

def crea_grafico_gerarchie(
    risultati,
    percorso
):
    """Rappresenta le associazioni categoriche."""

    # Definisce etichette descrittive.
    etichette = [
        "Marca-modello / Marca",

        "Marca-modello-allestimento / Marca-modello",

        "Marca-modello-allestimento / Marca"
    ]

    # Recupera le percentuali delle vendite
    # appartenenti alle categorie univoche.
    univoche = np.array([
        risultato["quota_univoche"]
        for risultato in risultati
    ])

    # Recupera le percentuali delle vendite
    # appartenenti alle categorie ambigue.
    ambigue = np.array([
        risultato["quota_ambigue"]
        for risultato in risultati
    ])

    # Verifica che le percentuali sommino a 100.
    assert np.allclose(
        univoche + ambigue,
        100
    )

    fig, ax = plt.subplots(figsize=(14, 7))

    # Rappresenta le due percentuali
    # mediante barre orizzontali sovrapposte.
    ax.barh(
        etichette,
        univoche,
        color="#487EAF",
        label="Categorie con associazione univoca"
    )

    ax.barh(
        etichette,
        ambigue,
        left=univoche,
        color="#E0A052",
        label="Categorie con associazione ambigua"
    )

    # Mostra le percentuali per ciascun confronto.
    for indice in range(len(risultati)):

        ax.text(
            50,
            indice,
            f"Univoche: {univoche[indice]:.2f}%",
            ha="center",
            va="center",
            color="white",
            fontweight="bold",
            fontsize=10
        )

        ax.text(
            101,
            indice,
            f"Ambigue: {ambigue[indice]:.2f}%",
            ha="left",
            va="center",
            fontsize=10
        )

    ax.invert_yaxis()

    # Lascia spazio alle etichette esterne.
    ax.set_xlim(0, 122)

    ax.set_xticks(
        np.arange(0, 101, 20)
    )

    ax.set_title(
        "Analisi delle dipendenze gerarchiche "
        "tra marca, modello e allestimento",
        fontsize=15,
        fontweight="bold",
        pad=18
    )

    ax.set_xlabel(
        "Percentuale delle vendite (%)"
    )

    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, -0.23),
        ncol=2
    )

    ax.grid(
        axis="x",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    # Specifica che l'analisi viene effettuata
    # dopo il raggruppamento delle categorie rare.
    fig.text(
        0.5,
        0.025,
        "Training set - Frequenza minima 5. "
        "Analisi delle categorie dopo il raggruppamento.",
        ha="center",
        fontsize=10
    )

    fig.tight_layout(
        rect=[0, 0.13, 1, 1]
    )

    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ---------------------------------------------------------
# 13. FUNZIONE PRINCIPALE
# ---------------------------------------------------------

def main():

    print("\nFEATURE ENGINEERING")
    print("ANALISI DELLA MULTICOLLINEARITA'")
    print("-" * 100)

    # Recupera il training set già utilizzato
    # negli esperimenti precedenti.
    X_train, y_train, vin_train = (
        prepara_training()
    )

    # Verifica le dimensioni delle strutture.
    assert len(X_train) == 447030

    assert len(X_train) == len(y_train)

    assert len(X_train) == len(vin_train)

    assert X_train.shape[1] == 12

    print(f"\nStrategia: {STRATEGIA}")

    print(
        f"Frequenza minima: {SOGLIA_FREQUENZA}"
    )

    # Prepara le caratteristiche trasformate.
    (
        X_trasformato,
        X_numerico,
        nomi_numerici,
        preprocessore
    ) = prepara_caratteristiche(X_train)


    # -----------------------------------------------------
    # 14. ANALISI DELLE FEATURE NUMERICHE
    # -----------------------------------------------------

    correlazioni = analizza_correlazioni(
        X_numerico,
        nomi_numerici
    )

    analizza_correlazioni_elevate(
        correlazioni,
        nomi_numerici
    )

    risultati_vif = calcola_vif(
        X_numerico,
        nomi_numerici
    )

    analizza_condizionamento(
        X_numerico
    )


    # -----------------------------------------------------
    # 15. ANALISI DELLE FEATURE CATEGORICHE
    # -----------------------------------------------------

    analizza_blocchi_categorici(
        X_trasformato,
        preprocessore,
        len(nomi_numerici)
    )

    risultati_gerarchie = analizza_gerarchie(
        X_train,
        preprocessore
    )


    # -----------------------------------------------------
    # 16. CREAZIONE DEI GRAFICI
    # -----------------------------------------------------

    # Definisce la cartella dei risultati.
    cartella_risultati = (
        CARTELLA_PROGETTO / "risultati"
    )

    cartella_risultati.mkdir(exist_ok=True)

    # Definisce i percorsi dei nuovi grafici.
    file_correlazioni = (
        cartella_risultati
        / "correlazione_feature_numeriche.png"
    )

    file_vif = (
        cartella_risultati
        / "vif_feature_numeriche.png"
    )

    file_gerarchie = (
        cartella_risultati
        / "dipendenze_gerarchiche_categoriche.png"
    )

    # Genera la matrice di correlazione.
    crea_grafico_correlazioni(
        correlazioni,
        nomi_numerici,
        file_correlazioni
    )

    # Genera il grafico dei VIF.
    crea_grafico_vif(
        risultati_vif,
        file_vif
    )

    # Genera il grafico delle dipendenze categoriche.
    crea_grafico_gerarchie(
        risultati_gerarchie,
        file_gerarchie
    )


    # -----------------------------------------------------
    # 17. CONFERMA DEL COMPLETAMENTO
    # -----------------------------------------------------

    print("\nGrafici salvati in:")

    print(file_correlazioni)

    print(file_vif)

    print(file_gerarchie)

    print("\nAnalisi della multicollinearita' completata.")

    print(
        "Statistiche calcolate esclusivamente "
        "sul training set."
    )

    print(
        "La matrice categorica non e' stata "
        "convertita in formato denso."
    )

    print(
        "Regressioni ausiliarie per il VIF:",
        len(nomi_numerici)
    )

    print(
        "Nessun nuovo modello predittivo "
        "del prezzo addestrato."
    )

    print(
        "Nessuna caratteristica eliminata."
    )

    print(
        "Il dataset filtrato non e' stato modificato."
    )


# Esegue la funzione principale soltanto quando
# lo script viene avviato direttamente.
if __name__ == "__main__":
    main()
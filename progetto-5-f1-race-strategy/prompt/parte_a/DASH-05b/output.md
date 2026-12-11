# **DASH-05b – Rifiniture grafiche finali**

Ho completato le modifiche al codice utilizzando esclusivamente i tre moduli contenuti in `DASH-05b_base.zip`.

Gli interventi riguardano la disposizione del nome e del logo delle scuderie, la rimozione della descrizione superflua e la formattazione dei tooltip. La logica analitica e la gestione dell'interfaccia precedentemente validate sono rimaste invariate.

## **1. Download dell'aggiornamento**

## **DASH-05b.zip**

3 moduli Python completi · Codice commentato in italiano

Scarica DASH-05b.zip⁠

L'archivio contiene esclusivamente i seguenti file:

| File                    | Modifica                                                         |
| ----------------------- | ---------------------------------------------------------------- |
| `app.py`                | Regole CSS per l'allineamento nome-logo-monoposto                |
| `dashboard_piloti.py`   | Struttura HTML del profilo e formattazione dei tooltip condivisi |
| `dashboard_scuderie.py` | Formattazione del tooltip dei contributi individuali             |

Non ho rigenerato l'intero progetto.

## **2. Allineamento del nome e del logo**

Ho modificato la funzione `squadra()` e le relative regole CSS, creando un contenitore dedicato al nome e al logo della scuderia.

Prima — DASH-05

**Red Bull**

Dopo — DASH-05b

**Red Bull**

Schema illustrativo dell'allineamento, non screenshot dell'applicazione né nuovi assets.

Il nome e il logo condividono ora lo stesso asse verticale e sono centrati rispetto alla monoposto. Lo spazio precedentemente occupato dal nome sopra la vettura è stato eliminato.

Le principali regole CSS interessate sono:

```
.f1-team > .f1-team-brand {
    flex: 0 1 110px;
    min-width: 0;
    max-width: 100%;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 5px;
    text-align: center;
}

.f1-team > .f1-car {
    flex: 1 1 220px;
    min-width: 0;
}
```

Sono state conservate le dimensioni delle immagini già approvate, la proprietà `object-fit: contain`, gli angoli arrotondati e il comportamento adattivo dei profili multi-scuderia.

### **Eliminazione della descrizione**

La scritta «Scuderie rappresentate nel periodo · Monoposto 2024» è stata completamente rimossa dalla funzione `mostra()` della dashboard piloti, senza introdurre un testo sostitutivo.

Nome del pilota, bandiera e nazionalità rimangono invariati.

## **3. Formattazione dei tooltip Plotly**

Il grafico dei contributi individuali mostra ora il nome del pilota, i punti apportati senza decimali e la percentuale con due cifre decimali e separatore italiano.

**Punti apportati alla scuderia — McLaren**

Lando Norris374Oscar Piastri292

**Lando Norris**

Punti: 374

Percentuale: 56,16%

Anteprima interattiva del tooltip: seleziona una delle due barre.

Ho introdotto la funzione `formato_percentuale()`:

```
def formato_percentuale(v):    """Formatta solo il testo visualizzato."""    return 'N/D' if pd.isna(v) else (        f'{v:.2f}'.replace('.', ',') + '%'    )
```

La percentuale formattata viene aggiunta a una copia destinata esclusivamente al grafico e utilizzata attraverso `custom_data` e `hovertemplate`.

**Nessun arrotondamento viene applicato ai valori utilizzati nei calcoli.**

Se il totale della scuderia è zero, il tooltip mostra `Percentuale: N/D`.

### **Altri grafici controllati**

| Grafico                          | Formato numerico dei tooltip        |
| -------------------------------- | ----------------------------------- |
| Classifica per punti             | Interi                              |
| Confronto punti                  | Interi                              |
| Confronto vittorie e podi        | Interi                              |
| Confronto pole position e ritiri | Interi                              |
| Posizione media GP               | Due decimali                        |
| Andamento cumulativo             | Interi                              |
| Distribuzione GP e Sprint        | Interi                              |
| Partenza e arrivo                | Interi                              |
| Contributi individuali           | Interi e percentuali a due decimali |

Nella funzione condivisa `grafico()` ho inoltre impostato:

```
separators=',.'
```

Questo configura il separatore decimale italiano in Plotly. I colori, i dati, le tipologie e la struttura dei grafici sono stati conservati.

## **4. Logo originale della Scuderia Ferrari**

Reperimento non completato

Ho individuato riferimenti ufficiali allo stemma a colori richiesto, ma non sono riuscito a scaricare un'immagine originale verificabile da convertire nel PNG definitivo.

Le fonti individuate sono:

| Fonte                                                                                                                                                                       | Contenuto                                                |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- |
| [Ferrari – Annual Report 2023](https://cdn.ferrari.com/cms/network/media/pdf/Ferrari%20NV%20Annual%20Report%202023%20%28AFM%20Filing%29.pdf?utm_source=chatgpt.com#page=74) | Stemma giallo, cavallino nero, tricolore e lettere S e F |
| [Ferrari – Annual Report 2024](https://www.sec.gov/Archives/edgar/data/1648416/000164841625000027/race-20241231.htm?utm_source=chatgpt.com)                                 | Documentazione ufficiale del marchio figurativo          |
| [SportsDataverse – SDV Assets](https://github.com/sportsdataverse/sdv-assets?utm_source=chatgpt.com)                                                                        | Archivio dei loghi sportivi                              |

Il documento ufficiale Ferrari identifica lo scudetto da competizione tra i marchi tutelati dell'azienda.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://cdn.ferrari.com&sz=32)

cdn.ferrari.com+1

Non ho verificato una licenza che autorizzi liberamente la redistribuzione dello stemma. Considerando che il progetto è pubblicato su GitHub, suggerisco di verificare questo aspetto prima di includere pubblicamente il nuovo asset.

**Non fornisco quindi un file&#x20;**`ferrari.png`**&#x20;di provenienza incerta.** Non ho generato artificialmente lo stemma né ricolorato quello esistente.

Quando sarà disponibile un'immagine conforme, sarà sufficiente salvarla in:

```
assets/constructors/ferrari.png
```

La funzione `asset()` non è stata modificata. Il nuovo logo sarà quindi utilizzato automaticamente in tutti i profili pertinenti, senza ulteriori modifiche al codice.

## **5. Verifiche effettivamente eseguite**

Moduli compilati

# **3/3**

Grafici serializzati

# **28**

Larghezze testate in Chromium

# **5**

### **Verifiche grafiche e strutturali**

| Verifica                                                        | Esito    |
| --------------------------------------------------------------- | -------- |
| Compilazione dei tre moduli Python                              | Superata |
| Nome della scuderia sopra il logo                               | Superata |
| Centratura orizzontale nome-logo                                | Superata |
| Centratura verticale rispetto alla monoposto, quando affiancati | Superata |
| Rimozione della scritta descrittiva                             | Superata |
| Conservazione dei riquadri multi-scuderia                       | Superata |
| Assenza di overflow orizzontale dei riquadri testati            | Superata |
| Formattazione delle percentuali                                 | Superata |
| Percentuali non disponibili come N/D                            | Superata |
| Serializzazione dei grafici Plotly                              | Superata |
| Integrità dello ZIP                                             | Superata |

Ho verificato il markup HTML e il CSS direttamente in Chromium alle seguenti larghezze:

320 px

480 px

750 px

1100 px

1600 px

Test del layout HTML/CSS isolato, con due riquadri scuderia e segnaposto per gli assets mancanti.

### **Verifiche numeriche di regressione**

Lo ZIP appena allegato contiene soltanto i tre moduli dell'interfaccia. Per i controlli numerici ho quindi utilizzato il modulo `gestione_dati.py` e i CSV già disponibili nel progetto, senza modificarli.

| Indicatore              | Atteso | Ottenuto |
| ----------------------- | ------ | -------- |
| Punti complessivi       | 2.659  | 2.659    |
| Verstappen — Punti      | 437    | 437      |
| Verstappen — Vittorie   | 9      | 9        |
| Verstappen — Podi       | 14     | 14       |
| Verstappen — Pole       | 8      | 8        |
| McLaren — Punti         | 666    | 666      |
| McLaren — Vittorie      | 6      | 6        |
| McLaren — Podi          | 21     | 21       |
| McLaren — Pole          | 8      | 8        |
| Norris — Punti McLaren  | 374    | 374      |
| Norris — Contributo     | 56,16% | 56,16%   |
| Piastri — Punti McLaren | 292    | 292      |
| Piastri — Contributo    | 43,84% | 43,84%   |
| Bearman — Punti Ferrari | 6      | 6        |
| Bearman — Punti Haas    | 1      | 1        |

Tutti i valori verificati coincidono con quelli attesi.

Ho inoltre confrontato il DataFrame analitico prima e dopo l'esecuzione delle funzioni grafiche, confermando che i valori originali sono rimasti invariati.

## **6. Controllo delle modifiche al codice**

Attraverso un confronto dell'albero sintattico Python (AST) con i moduli originali ho verificato quali funzioni sono state effettivamente modificate.

| Modulo                  | Funzioni interessate                                                  |
| ----------------------- | --------------------------------------------------------------------- |
| `app.py`                | Nessuna funzione modificata. Solo CSS                                 |
| `dashboard_piloti.py`   | `squadra()`, `grafico()`, `panoramica()`, `confronti()`, `mostra()`   |
| `dashboard_scuderie.py` | `scheda_pilota()`, `mostra()`, nuova funzione `formato_percentuale()` |

Sono rimaste strutturalmente invariate le funzioni dedicate a:

- Filtri globali e barra laterale.
- Navigazione e stato persistente dei widget.
- Inclusione automatica del soggetto nei confronti.
- Classifiche e selezioni.
- Formattazione delle tabelle e valori mancanti.
- Traduzione dei motivi di ritiro.
- Visualizzazione delle pole position.
- Caricamento degli assets e delle bandiere.
- Griglia adattiva dei KPI.

Nessuna nuova dipendenza è stata introdotta.

## **7. Limitazioni delle verifiche**

| Tecnologia | Ambiente richiesto | Ambiente di verifica |
| ---------- | ------------------ | -------------------- |
| Python     | 3.12.10            | 3.13.5               |
| Pandas     | 3.1.2              | 2.2.3                |
| Streamlit  | 1.68.0             | Non installato       |
| Plotly     | 7.2.0              | 6.5.2                |

Le verifiche HTML e CSS sono state realmente eseguite in Chromium. I test delle funzioni delle dashboard sono stati effettuati con un sostituto minimale di Streamlit.

Non ho invece eseguito l'applicazione Streamlit completa nel browser, verificato visivamente i tooltip durante il passaggio del mouse o controllato la resa con i tuoi 64 assets reali.

Inoltre, non essendo stato reperito il nuovo logo Ferrari, non è stato possibile verificarne dimensioni, trasparenza e proporzioni.

## **8. Installazione e collaudo locale**

Estrai DASH-05b.zip⁠ e sostituisci i tre file nella directory `parte_a_dashboard/`.

Conserva tutti gli altri file del progetto e avvia normalmente:

```
python -m streamlit run parte_a_dashboard/app.py
```

### **Checklist di collaudo DASH-05b**

## **0 / 14 verifiche**

Collaudo locale dell'aggiornamento

# **0%**

Avvio dell'applicazione senza errori

Nome Red Bull centrato sopra il logo

Nome e logo centrati rispetto alla monoposto

Assenza della scritta descrittiva

Profilo Bearman con Ferrari e Haas

Layout corretto ridimensionando la finestra

Tooltip Norris: 374 punti e 56,16%

Tooltip Piastri: 292 punti e 43,84%

Tooltip N/D per scuderie a zero punti

Posizione media con massimo due decimali

Valori interi negli altri tooltip

Conservazione dei KPI e delle classifiche

Conservazione dei filtri e della navigazione

Conservazione di tutte le funzionalità DASH-05

&#x20;Copia esiti

Azzera

## **9. Risultato dell'esperimento**

| Intervento richiesto                 | Stato                          |
| ------------------------------------ | ------------------------------ |
| Allineamento nome-logo-monoposto     | Implementato                   |
| Eliminazione della descrizione       | Implementato                   |
| Formattazione dei tooltip            | Implementato                   |
| Sostituzione del logo Ferrari        | Non completato                 |
| Conservazione della logica analitica | Verificata nei test effettuati |
| Collaudo definitivo in Streamlit     | Da effettuare localmente       |

DASH-05b costituisce un intervento circoscritto alla presentazione grafica, coerente con l'obiettivo sperimentale di Prompt Engineering. Le tre modifiche al software sono complete; rimangono il reperimento dello stemma Ferrari e il collaudo finale sul tuo computer.

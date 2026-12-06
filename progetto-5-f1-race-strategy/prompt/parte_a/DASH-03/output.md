# **FORMULA 1 ANALYTICS — Versione 3.0**

Ho realizzato la terza versione dell'applicazione, concentrandomi sui problemi grafici e organizzativi emersi dagli screenshot della versione 2.0.

**Il modulo&#x20;**`gestione_dati.py`**&#x20;è rimasto identico byte per byte alla versione precedente.** Non ho modificato le formule dei KPI, lo schema E-R, i CSV o le dipendenze.

## **1. Download del progetto**

## **Formula1_Analytics_2024_v3.zip**

Versione 3.0 completa · 4 moduli Python · 4 CSV · Configurazione · Documentazione · Directory assets

Scarica il progetto completo⁠

Sono disponibili separatamente anche i singoli file.

| File                    | Download |
| ----------------------- | -------- |
| `app.py`                | Scarica⁠ |
| `gestione_dati.py`      | Scarica⁠ |
| `dashboard_piloti.py`   | Scarica⁠ |
| `dashboard_scuderie.py` | Scarica⁠ |
| `config.toml`           | Scarica⁠ |
| `requirements.txt`      | Scarica⁠ |
| `README.md`             | Scarica⁠ |
| `BANDIERE.md`           | Scarica⁠ |

## **2. Miglioramenti rispetto alla versione 2.0**

Analizzando gli screenshot che hai allegato, ho individuato principalmente problemi di organizzazione dello spazio, eccessivo scorrimento verticale e scarsa integrazione tra i profili e le relative statistiche.

| Aspetto               | Versione 2.0              | Versione 3.0                |
| --------------------- | ------------------------- | --------------------------- |
| Intestazione          | F1 Performance Analytics  | FORMULA 1 ANALYTICS         |
| KPI generali          | Assenti                   | Quattro indicatori dinamici |
| Larghezza             | Limitata a 1500 px        | Fluida                      |
| Navigazione           | Pagina verticale unica    | Tre schede per dashboard    |
| Profili               | Immagini separate         | Schede integrate            |
| Accenti KPI           | Sempre rossi              | Colori delle scuderie       |
| Nazionalità           | Inglese                   | Italiano                    |
| Bandiere              | Assenti                   | PNG locali                  |
| Contributi dei piloti | Separati dalle fotografie | Integrati nei profili       |
| Altezza dei grafici   | Poco proporzionata        | Adattata ai contenuti       |
| Selettori             | Disposti verticalmente    | Affiancati                  |
| Elaborazione dei dati | Validata                  | Invariata                   |
| Dipendenze            | Tre librerie              | Invariate                   |

## **3. Nuova organizzazione grafica**

Le seguenti rappresentazioni illustrano l'organizzazione implementata nel codice. Non sono screenshot di un'esecuzione reale della versione 3.0.

### **Intestazione generale**

DATA SCIENCE / STAGIONE 2024

# **FORMULA 1 ANALYTICS**

ANALISI DELLE PRESTAZIONI · PILOTI E SCUDERIE

Weekend

# **24**

Piloti

# **24**

Scuderie

# **10**

Punti assegnati

# **2.659**

Round 1–24 · Entrambe le sessioni · 30 sessioni · 599 risultati

I valori riportati nell'esempio sono stati effettivamente calcolati sui CSV.

Tutti e quattro gli indicatori si aggiornano con i filtri globali. Il numero di weekend è distinto dal numero di sessioni.

| Filtro sull'intera stagione | Weekend | Sessioni |
| --------------------------- | ------- | -------- |
| GP e Sprint                 | 24      | 30       |
| Solo GP                     | 24      | 24       |
| Solo Sprint                 | 6       | 6        |

### **Navigazione delle dashboard**

La modifica organizzativa più importante è la suddivisione di entrambe le dashboard in tre schede.

Profilo individualeClassifica generaleConfronti multipli

**Profilo individuale**

Informazioni anagrafiche, immagini e prestazioni

Punti

## **—**

Vittorie

## **—**

Podi

## **—**

Pole position

## **—**

Indicatore specifico

## **—**

Ritiri

## **—**

&#x20;Risultati dettagliati

Anteprima interattiva dell'organizzazione delle sezioni.

In questo modo, per consultare il profilo di un pilota non bisogna più scorrere oltre tutta la classifica e il relativo grafico.

## **4. Dashboard piloti**

Il profilo individuale è ora la prima scheda visualizzata.

Ho integrato fotografia, nome, nazionalità, scuderia, logo e monoposto in un unico blocco grafico.

Profilo individuale

Max Verstappen

Confronto multiplo

Verstappen, Norris, Leclerc

Fotografia

PROFILO PILOTA

# **Max Verstappen**

Paesi Bassi

Logo

**Red Bull**

Monoposto 2024

Punti totali

# **437**

Vittorie GP

# **9**

Podi GP

# **14**

Pole position GP

# **8**

Posizione media GP

# **2,96**

Ritiri GP

# **1**

Risultati dettagliati e stati di gara

### **Colorazione dinamica dei KPI**

Il colore delle schede dipende dalla scuderia rappresentata nel periodo selezionato.

Ferrari

## **KPI**

Red Bull

## **KPI**

McLaren

## **KPI**

Mercedes

## **KPI**

Aston Martin

## **KPI**

Alpine

## **KPI**

Williams

## **KPI**

RB

## **KPI**

Haas

## **KPI**

Kick Sauber

## **KPI**

### **Gestione dei piloti multi-scuderia**

Per Oliver Bearman, ad esempio, il profilo mostra entrambe le scuderie quando sono pertinenti ai filtri applicati.

# **Oliver Bearman**

Regno Unito

2 scuderie rappresentate

**Ferrari**

Monoposto 2024

6 punti apportati

**Haas**

Monoposto 2024

1 punti apportati

Punti totali

# **7**

Vittorie GP

# **0**

Podi GP

# **0**

Pole position GP

# **0**

Posizione media GP

# **9,67**

Ritiri GP

# **0**

Le schede KPI utilizzano il grigio neutro, evitando di attribuire arbitrariamente il pilota a una delle due scuderie.

## **5. Dashboard scuderie**

Ho modificato soprattutto la disposizione dei contributi individuali.

Nella versione precedente le fotografie dei piloti, la tabella delle percentuali e il grafico dei contributi erano elementi separati. Ora fotografia e contributo sono integrati nella stessa scheda.

Logo

PROFILO SCUDERIA

# **McLaren**

Regno Unito

Monoposto 2024

Punti totali

# **666**

Posizione per punti

# **1**

Vittorie GP

# **6**

Podi GP

# **21**

Pole position GP

# **8**

Ritiri GP

# **0**

### **Piloti e contributi individuali**

**Lando Norris**

Regno Unito

# **374 pt**

Contributo

56,16%

**Oscar Piastri**

Australia

# **292 pt**

Contributo

43,84%

| **Pilota**    | **Punti** | **Percentuale** |
| ------------- | --------- | --------------- |
| Lando Norris  | 374       | 56,16%          |
| Oscar Piastri | 292       | 43,84%          |

La barra percentuale è una rappresentazione grafica del valore già calcolato dal modulo dati, non una nuova formula.

Se una scuderia ha zero punti, viene mostrata la percentuale **N/D** senza una barra che potrebbe risultare fuorviante. Se sono presenti tre o più piloti, vengono create automaticamente altre schede.

## **6. Bandiere nazionali**

Dall'unione degli attributi `nationalityCountryId` e `countryId` ho ricavato:

Paesi dei piloti

# **17**

Paesi delle scuderie

# **7**

Bandiere distinte

# **20**

Quattro paesi sono in comune tra piloti e scuderie.

### **Checklist per l'acquisizione delle bandiere**

Puoi utilizzare questa checklist per tenere traccia delle immagini raccolte.

## **0 / 20 bandiere**

Cartella: assets/flags/

## **0%**

Argentina

argentina.png

Australia

australia.png

Austria

austria.png

Canada

canada.png

Cina

china.png

Danimarca

denmark.png

Finlandia

finland.png

Francia

france.png

Germania

germany.png

Italia

italy.png

Giappone

japan.png

Messico

mexico.png

Monaco

monaco.png

Paesi Bassi

netherlands.png

Nuova Zelanda

new-zealand.png

Spagna

spain.png

Svizzera

switzerland.png

Thailandia

thailand.png

Regno Unito

united-kingdom.png

Stati Uniti

united-states-of-america.png

&#x20;Copia nomi file

Azzera

L'elenco è disponibile anche nel file BANDIERE.md⁠, con l'indicazione di quali paesi appartengono ai piloti, alle scuderie o a entrambi.

Non vengono utilizzate emoji per rappresentare le bandiere.

## **7. Gestione complessiva delle immagini**

Con l'aggiunta delle bandiere, il progetto prevede complessivamente **64 immagini locali**.

# **24**

**Fotografie piloti**

assets/drivers/

# **10**

**Loghi scuderie**

assets/constructors/

# **10**

**Monoposto 2024**

assets/cars/

# **20**

**Bandiere nazionali**

assets/flags/

Ho utilizzato la proprietà CSS `object-fit: contain` per mantenere le proporzioni originali delle immagini ed evitare ritagli.

| Tipologia                          | Dimensioni del riquadro |
| ---------------------------------- | ----------------------- |
| Fotografia principale              | Altezza 155 px          |
| Fotografia nella scheda contributi | Altezza 105 px          |
| Logo                               | Altezza 65 px           |
| Monoposto                          | Altezza 100 px          |
| Bandiera                           | 28 × 18 px              |

Le immagini sono caricate direttamente dai file PNG locali. Non ho scaricato immagini, generato immagini artificiali o inserito URL esterni.

Le cartelle sono già presenti nello ZIP e l'applicazione è predisposta per funzionare anche quando sono tutte vuote.

## **8. Miglioramento dei grafici**

Sono stati conservati tutti i grafici interattivi Plotly della versione precedente.

Le modifiche riguardano soprattutto:

- Altezza dei grafici a barre proporzionale al numero di elementi.
- Valori dei punti posizionati all'esterno delle barre.
- Ordinamento decrescente dall'alto verso il basso.
- Titoli, assi e descrizioni prevalentemente in italiano.
- Tratteggi differenti nelle linee cumulative, utili per distinguere piloti appartenenti alla stessa scuderia.
- Grafico dei contributi individuali affiancato alla relativa tabella.
- Riduzione delle etichette sovrapposte sull'asse temporale.

Ad esempio, il grafico dei contributi di una scuderia con due piloti non occupa più inutilmente un'intera schermata.

**Punti apportati alla scuderia — McLaren**

Lando Norris

374

Oscar Piastri

292

Punti apportati nel periodo selezionato

## **9. Struttura definitiva del progetto**

```
progetto-5-f1-race-strategy/
│
├── parte_a_dashboard/
│   ├── app.py
│   ├── gestione_dati.py
│   ├── dashboard_piloti.py
│   └── dashboard_scuderie.py
│
├── dati/
│   └── elaborati/
│       ├── gare.csv
│       ├── piloti.csv
│       ├── scuderie.csv
│       └── risultati.csv
│
├── assets/
│   ├── drivers/
│   ├── constructors/
│   ├── cars/
│   └── flags/
│
├── .streamlit/
│   └── config.toml
│
├── requirements.txt
├── BANDIERE.md
└── README.md
```

Ho mantenuto esattamente quattro moduli Python, senza introdurre nuovi framework o ulteriori livelli di astrazione.

### **Principali funzioni aggiunte o modificate**

| Funzione          | Responsabilità                                        |
| ----------------- | ----------------------------------------------------- |
| `asset()`         | Caricamento dei PNG locali                            |
| `immagine()`      | Creazione di riquadri con proporzioni controllate     |
| `paese()`         | Traduzione del paese e visualizzazione della bandiera |
| `squadra()`       | Integrazione di logo e monoposto                      |
| `schede()`        | KPI uniformi con colore dinamico                      |
| `scheda_pilota()` | Fotografia, punti e percentuale del contributo        |
| `grafico()`       | Configurazione grafica Plotly condivisa               |
| `selezioni()`     | Selettori individuali e multipli affiancati           |
| `mostra()`        | Organizzazione delle dashboard in tre schede          |

Le funzioni di elaborazione `indicatori()`, `classifica()`, `cumulata()`, `contributi()` e tutte le altre contenute in `gestione_dati.py` sono rimaste invariate.

## **10. Verifiche di regressione effettivamente eseguite**

Combinazioni di regressione

# **42**

Grafici Plotly serializzati

# **85**

CSV modificati

# **0**

Ho confrontato i risultati della versione 2.0 e della versione 3.0 utilizzando sette intervalli temporali, tre modalità di selezione delle sessioni e due tipologie di entità.

\\[ 7 \times 3 \times 2 = 42 \\]

Identità byte per byte del modulo gestione_dati.py

Identità byte per byte dei quattro CSV

Conservazione dei 599 risultati

Calcolo dei punti totali

Vittorie GP

Podi GP

Pole position GP

Posizione media GP

Ritiri GP

Classifiche competitive

Filtri temporali

Filtri GP e Sprint

Conservazione dei 311 valori mancanti dei punti

Conservazione dei 120 pit stop mancanti delle Sprint

Contributi individuali su 21 combinazioni di filtri

Percentuali N/D con denominatore zero

Andamenti cumulativi

Cumulata iniziale uguale a zero

Gestione di Bearman come pilota multi-scuderia

Colorazione neutra per i piloti multi-scuderia

Corrispondenza delle 20 bandiere con gli identificativi CSV

Compilazione dei quattro moduli Python

Integrità dell'archivio ZIP

### **Simulazione delle dashboard**

Ho inoltre utilizzato un sostituto minimale delle funzioni Streamlit per eseguire il codice delle dashboard senza avviare realmente l'interfaccia.

La simulazione ha permesso di verificare la costruzione dei grafici, la generazione dei profili, le selezioni multiple vuote, le dieci scuderie, il profilo multi-scuderia di Bearman e il caso di una scuderia con zero punti nelle Sprint.

Sono stati serializzati correttamente 85 grafici Plotly durante queste prove.

Questa verifica è più approfondita di una semplice compilazione del codice, ma non equivale a un test reale dell'interfaccia Streamlit.

## **11. Come aggiornare l'applicazione sul tuo computer**

Dato che la versione 2.0 è già funzionante, **non è necessario ricreare l'ambiente virtuale o reinstallare le librerie**.

### **Passaggio 1 — Scarica ed estrai lo ZIP**

Scarica Formula1_Analytics_2024_v3.zip⁠.

Estrailo in una cartella temporanea.

### **Passaggio 2 — Aggiorna i file**

Sostituisci i quattro moduli Python presenti nella tua cartella `parte_a_dashboard/` con quelli della versione 3.0.

Aggiorna anche il README e aggiungi `BANDIERE.md` e la directory `assets/flags/`.

Conserva i tuoi CSV, l'ambiente virtuale, gli eventuali assets già raccolti e gli script indipendenti di verifica.

### **Passaggio 3 — Avvia l'applicazione**

Apri il terminale di VS Code nella directory principale.

```
.\.venv\Scripts\Activate.ps1
```

Successivamente:

```
python -m streamlit run parte_a_dashboard/app.py
```

L'applicazione sarà normalmente disponibile all'indirizzo:

[http://localhost:8501](http://localhost:8501?utm_source=chatgpt.com)

## **12. Limitazioni e decisioni progettuali**

L'ambiente nel quale ho effettuato le verifiche è il seguente:

| Tecnologia | Versione richiesta | Ambiente di verifica |
| ---------- | ------------------ | -------------------- |
| Python     | 3.12.10            | 3.13.5               |
| Pandas     | 3.1.2              | 2.2.3                |
| Streamlit  | 1.68.0             | Non installato       |
| Plotly     | 7.2.0              | 6.5.2                |

Le versioni richieste sono state mantenute nel file `requirements.txt`.

Non ho potuto verificare direttamente il rendering dell'interfaccia Streamlit, il comportamento effettivo dei widget nel browser, la resa delle immagini reali, il layout su differenti risoluzioni e la compatibilità con le versioni esatte del tuo ambiente.

Le principali decisioni grafiche che ho assunto autonomamente sono la navigazione in tre schede, l'apertura predefinita del profilo individuale, l'utilizzo di griglie CSS adattive, l'integrazione dei contributi nelle schede pilota e la riduzione delle dimensioni dei grafici.

Ho scelto di non introdurre ulteriori funzionalità analitiche: l'obiettivo della versione 3.0 è migliorare l'esperienza utente senza compromettere la correttezza della versione già validata.

**La versione 3.0 è completa nel codice e ha superato i controlli di regressione effettuati. Rimane necessaria la prova visiva finale sul tuo computer, prima di considerarla definitivamente pronta per la consegna universitaria.**

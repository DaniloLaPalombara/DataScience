# F1 Race Strategy & Performance Analyzer

## Progetto 5 – Prompt Engineering

Università Politecnica delle Marche — Corso di Data Science

**Relazione di progetto — Parte A completata; Parte B da integrare**

## 1. Introduzione

La Formula 1 costituisce un contesto particolarmente interessante per l'analisi dei dati: le prestazioni dipendono da numerosi fattori e possono essere studiate attraverso risultati individuali, classifiche e confronti tra scuderie. Il progetto F1 Race Strategy & Performance Analyzer utilizza questo dominio per esplorare le possibilità offerte dalla Generative AI nella progettazione di modelli dati, nello sviluppo di applicazioni e nella produzione di contenuti grafici.

Il tema centrale non è la sola realizzazione di un software, ma il processo mediante il quale le istruzioni rivolte ai modelli generativi vengono definite, valutate e progressivamente raffinate. L'applicazione ottenuta rappresenta il risultato concreto di tale percorso. La correttezza dei dati e dei calcoli non viene affidata alla sola risposta del modello, ma a controlli espliciti e alla supervisione umana.

Il progetto si articola in due parti: la Parte A riguarda lo schema Entità-Relazione e due dashboard di analisi della stagione 2024; la Parte B riguarda un simulatore di strategie di gara. La presente versione documenta integralmente il percorso della Parte A, lasciando le sezioni della Parte B al relativo responsabile.

## 2. Obiettivi del progetto

Gli obiettivi della Parte A sono la preparazione di un dataset coerente, la progettazione assistita dello schema E-R, la generazione di due dashboard interattive e la valutazione qualitativa degli output ottenuti mediante richieste progressivamente più specifiche. Si intende inoltre esplorare la generazione di immagini, distinguendo gli elementi illustrativi dalle informazioni utilizzate nei calcoli.

Le dashboard devono consentire di analizzare le prestazioni dei piloti e delle scuderie, filtrare i risultati per periodo e tipologia di sessione, confrontare più soggetti e ricostruire il contributo individuale ai punti di ciascuna scuderia. La soluzione deve essere semplice da eseguire, leggibile e riproducibile a partire dai dati elaborati.

L'obiettivo comune alle due parti è studiare il Prompt Engineering come strumento di supporto allo sviluppo, documentando non soltanto le risposte corrette ma anche gli errori, le successive correzioni e i limiti delle verifiche. Gli obiettivi specifici del simulatore saranno approfonditi nel capitolo 5.

## 3. Fondamenti teorici

### 3.1 Generative AI

La Generative AI comprende sistemi capaci di produrre nuovi contenuti sulla base di pattern appresi dai dati, tra cui testi, immagini e codice. Le slide del corso illustrano il collegamento con il Natural Language Processing e il ruolo dei modelli Transformer nella generazione di contenuti linguistici coerenti e contestualizzati [1, pp. 2–4]. Presentano inoltre le fasi generali di apprendimento, generazione e rifinitura [1, pp. 11–13].

A differenza di un'attività tradizionale di classificazione o regressione, in questo progetto il modello generativo viene utilizzato per produrre artefatti: uno schema E-R, moduli Python, documentazione e immagini. Non viene addestrato un nuovo modello sui dati F1DB. Le aggregazioni numeriche della dashboard sono invece eseguite da codice deterministico sui CSV.

### 3.2 Large Language Models

I Large Language Models (LLM) sono modelli linguistici addestrati su grandi quantità di dati, capaci di elaborare e generare linguaggio. Il materiale didattico ne descrive le caratteristiche, i componenti, l'apprendimento e gli utilizzi [1, pp. 32–45]. Nel progetto la generazione del codice e degli schemi è stata effettuata mediante ChatGPT, con configurazione GPT-6 Medium negli esperimenti testuali documentati.

Un output formalmente convincente non è necessariamente corretto. La mancanza di contesto, le risposte generiche e le allucinazioni possono produrre informazioni non aderenti ai dati o ai requisiti [1, pp. 46–50]. Ad esempio, uno schema concettualmente plausibile può contenere attributi inesistenti nel dataset. Per questo motivo i risultati sono stati verificati con controlli sui dati e sull'applicazione.

### 3.3 Prompt Engineering

Il Prompt Engineering consiste nella progettazione di istruzioni efficaci per orientare gli output dei modelli generativi. Il corso sottolinea l'importanza della chiarezza, del contesto, del formato richiesto e del raffinamento iterativo [1, pp. 91–96].

Nel progetto sono stati adottati tre approcci principali:

- **Zero-shot prompting:** richiesta diretta iniziale, senza esempi di soluzione; utilizzata in ER-01 e DASH-01 per osservare la risposta spontanea del modello.
- **Prompting contestualizzato:** introduzione della struttura effettiva dei dati, dei vincoli applicativi, delle definizioni dei KPI e del formato desiderato. È l'approccio adottato in ER-02 e DASH-02.
- **Feedback iterativo:** utilizzo delle criticità osservate in una risposta precedente per formulare una richiesta correttiva, come in ER-03, DASH-03, DASH-03b, DASH-04, DASH-05 e DASH-05b. Gli ultimi due esperimenti utilizzano il feedback emerso dall’uso effettivo dell’applicazione già validata.

Le slide distinguono il prompting zero-shot da one-shot, few-shot e multi-shot, che prevedono esempi di coppie input-output [1, p. 97]. La sola fornitura dei CSV non costituisce un esperimento few-shot. Per le immagini è stato invece utilizzato un riferimento stilistico approvato, seguito da richieste correttive; tale pratica è descritta come generazione guidata da esempi visivi, non come una prova controllata di few-shot prompting.

Le strategie di definizione degli obiettivi, contestualizzazione, precisione e sperimentazione descritte nelle slide [1, pp. 103–107] trovano applicazione nella progressione dei prompt. Non sono stati svolti esperimenti formali di fine-tuning, RAG o Chain of Thought.

### 3.4 Valutazione degli output generativi

Il corso presenta il Prompt Engineering e i sistemi human-in-the-loop tra le strategie per migliorare la qualità e l'affidabilità dei risultati [1, pp. 51–54]. Nel progetto il controllo umano consiste nella formulazione dei requisiti, nell'ispezione degli output, nell'esecuzione di test e nella selezione delle correzioni.

Sono state adottate rubriche qualitative con tre livelli: soddisfatto (S), parzialmente soddisfatto (P) e non soddisfatto (N). I criteri sono definiti in relazione agli obiettivi del progetto, non alle prestazioni generali del modello. Le prove sono sequenziali e condividono progressivamente informazioni e risultati; pertanto non sono indipendenti e non consentono di stimare un effetto causale isolato di ciascuna tecnica. La supervisione adottata non equivale a un nuovo addestramento tramite RLHF.

## 4. Parte A – Schema E-R e dashboard

### 4.1 Acquisizione e preparazione del dataset

Per la Parte A è stato selezionato F1DB (Open Source Formula 1 Database) [2], una fonte strutturata relativa alla storia della Formula 1, distribuita con licenza CC BY 4.0 secondo la documentazione della fonte. L'analisi è stata circoscritta alla stagione 2024, in modo da utilizzare un campionato completo e contenere la complessità del progetto.

L'archivio acquisito il 6 dicembre 2026 contiene 47 CSV. Sono stati esaminati in particolare i dati dei piloti, dei costruttori, delle gare, dei risultati GP e Sprint, delle classifiche stagionali e dei Gran Premi. L'archivio è stato identificato tramite SHA-256, registrato in `dati/FONTE_DATI.md`; la versione esatta della release non è stata accertata.

| Elemento della stagione 2024 | Quantità |
|---|---:|
| Piloti | 24 |
| Scuderie | 10 |
| Weekend | 24 |
| Gran Premi | 24 |
| Sprint | 6 |
| Risultati GP | 479 |
| Risultati Sprint | 120 |
| Risultati complessivi | 599 |

I risultati delle due tipologie di sessione sono stati integrati tramite `sessionType`, con valori `GP` e `SPRINT`. Sono stati prodotti quattro CSV utilizzati dall'applicazione (`piloti.csv`, `scuderie.csv`, `gare.csv`, `risultati.csv`) e due CSV di riferimento per le classifiche. I controlli sono stati effettuati con `verifica_dati.py`, verificando unicità delle chiavi, integrità referenziale e coerenza dei risultati.

Particolare attenzione è stata dedicata ai valori mancanti. Una posizione finale non numerica può corrispondere a un ritiro (DNF), una mancata partenza (DNS) o una squalifica (DSQ). Non è quindi corretto sostituire indiscriminatamente i valori mancanti con zero.

| Attributo | Mancanti GP | Mancanti Sprint |
|---|---:|---:|
| positionNumber | 48 | 3 |
| gridPositionNumber | 16 | 8 |
| points | 239 | 72 |
| laps | 2 | 0 |
| pitStops | 0 | 120 |

I punti mancanti sono interpretati come zero durante le aggregazioni e, in DASH-05, nella visualizzazione dei risultati individuali; i CSV mantengono i valori originali. Le medie delle posizioni escludono le posizioni non numeriche. I pit stop mancanti delle Sprint non vengono interpretati come assenza di soste. Nei GP si rilevano 43 DNF, 3 DNS e 2 DSQ.

Le aggregazioni dei punti sono state confrontate con le classifiche stagionali presenti nella stessa fonte: 24 corrispondenze su 24 per i piloti e 10 su 10 per le scuderie. Tale confronto verifica la coerenza interna con F1DB, non costituisce una certificazione indipendente dei dati FIA.

### 4.2 Progettazione dello schema E-R

La progettazione è stata affrontata mediante tre esperimenti sequenziali, allo scopo di valutare l'aderenza degli schemi generati ai dati e ai requisiti applicativi.

**ER-01 – Zero-shot.** Il modello ha proposto cinque entità (PILOTA, SCUDERIA, STAGIONE, GRAN PREMIO, RISULTATO), individuando i principali concetti del dominio. Tuttavia, non distingueva GP e Sprint nella chiave del risultato e introduceva attributi ipotetici non presenti nei CSV.

**ER-02 – Contestualizzazione.** Il prompt è stato arricchito con la struttura dei quattro CSV, la stagione analizzata e i requisiti relativi alle sessioni e ai cambi di scuderia. Il modello ha eliminato l'entità STAGIONE e individuato autonomamente la chiave composta necessaria a distinguere i risultati GP da quelli Sprint. Sono rimaste imprecisioni sulla codifica delle sessioni, sul significato di `GARA.laps` e sulla gestione dei punti mancanti.

**ER-03 – Feedback correttivo.** Sono state comunicate le criticità rilevate confrontando lo schema con i dati effettivi. La soluzione finale utilizza i valori `GP` e `SPRINT`, distingue i valori mancanti dagli zeri, interpreta `GARA.laps` come numero effettivo di giri della gara e circoscrive ai GP gli indicatori pertinenti.

Il modello definitivo comprende tre entità fondamentali (PILOTA, SCUDERIA, GARA) e un'entità associativa (RISULTATO). Ogni risultato rappresenta la prestazione di un pilota per una determinata scuderia durante una specifica sessione del weekend. Le relazioni sono tre associazioni binarie uno-a-molti: ogni risultato è collegato a un solo pilota, una sola scuderia e una sola gara; ciascuna entità fondamentale può essere associata a zero o più risultati.

| Entità | Chiave primaria | Attributi |
|---|---|---|
| PILOTA | id | id, name, abbreviation, nationalityCountryId |
| SCUDERIA | id | id, name, countryId |
| GARA | id | id, year, round, date, grandPrixName, circuitId, laps, sprintRaceDate |
| RISULTATO | raceId, driverId, sessionType | raceId, driverId, constructorId, sessionType, positionNumber, positionText, gridPositionNumber, gridPositionText, points, laps, positionsGained, reasonRetired, pitStops, polePosition, fastestLap |

RISULTATO contiene le chiavi esterne `raceId`, `driverId` e `constructorId`. La chiave primaria composta permette di rappresentare sia un GP sia la relativa Sprint senza duplicazioni. L'associazione della scuderia al singolo risultato, anziché direttamente al pilota per l'intera stagione, permette di gestire le sostituzioni e i cambi di squadra, come nel caso di Oliver Bearman.

![Schema E-R concettuale](risultati/schema_er/schema_concettuale.png)

*Figura 1 – Schema concettuale definitivo.*

![Schema relazionale](risultati/schema_er/schema_relazionale.png)

*Figura 2 – Schema relazionale definitivo.*

Lo schema è stato verificato rispetto ai dati disponibili: nessuna duplicazione della chiave composta, nessuna violazione delle chiavi esterne controllate, nessun valore mancante negli attributi obbligatori individuati e corrispondenza tra i sei weekend Sprint e i risultati Sprint.

La valutazione qualitativa considera otto criteri: pertinenza delle entità, attributi e identificativi, relazioni, cardinalità, gestione GP/Sprint, cambi di scuderia, coerenza con il dataset e semplicità.

| Esperimento | Soddisfatti | Parziali | Non soddisfatti |
|---|---:|---:|---:|
| ER-01 | 4 | 3 | 1 |
| ER-02 | 6 | 2 | 0 |
| ER-03 | 8 | 0 | 0 |

Il miglioramento osservato è coerente con l'introduzione progressiva del contesto e del feedback. La valutazione non rappresenta una misura statistica generale dell'accuratezza del modello.

### 4.3 Definizione dei requisiti e dei KPI

Prima della generazione del codice sono stati definiti i requisiti funzionali e grafici delle due dashboard. Sono state selezionate Pandas per l'elaborazione dei dati, Streamlit per l'interfaccia e Plotly per le visualizzazioni interattive. È stato inoltre predisposto uno script indipendente (`verifica_kpi.py`), basato sulla libreria standard Python, per ottenere riferimenti numerici senza riutilizzare le funzioni di aggregazione generate per la dashboard.

Le due dashboard condividono i filtri per intervallo di round e sessioni GP, Sprint o entrambe. Il profilo individuale e il confronto multiplo sono selezionabili separatamente; nella versione definitiva il soggetto del profilo è incluso automaticamente nei confronti. Le classifiche generali dipendono dai filtri temporali e di sessione, non dai soggetti selezionati per il confronto.

| KPI piloti | Definizione |
|---|---|
| Punti totali | Somma dei punti nelle sessioni selezionate |
| Vittorie GP | Conteggio delle prime posizioni nei GP |
| Podi GP | Conteggio delle posizioni 1, 2 e 3 nei GP |
| Pole position GP | Conteggio dell'attributo polePosition nei GP |
| Posizione media GP | Media delle sole posizioni numeriche nei GP |
| Ritiri GP | Conteggio dei risultati con positionText = DNF nei GP |

| KPI scuderie | Definizione |
|---|---|
| Punti totali | Somma dei punti apportati da tutti i piloti della scuderia |
| Posizione per punti | Posizione competitiva nella classifica filtrata |
| Vittorie GP | Somma delle vittorie individuali nei GP |
| Podi GP | Somma dei podi individuali nei GP |
| Pole position GP | Somma delle pole individuali nei GP |
| Ritiri GP | Somma dei DNF individuali nei GP |

La classifica competitiva attribuisce la stessa posizione a soggetti con uguale punteggio e salta le posizioni successive (esempio: 1, 2, 2, 4). Non riproduce gli spareggi ufficiali FIA. Quando sono selezionate soltanto le Sprint, i KPI specifici dei GP sono non disponibili (N/D), non pari a zero.

I grafici cumulativi sommano progressivamente i punti delle sessioni in ordine cronologico, ripartendo da zero nel periodo selezionato. Il contributo percentuale di un pilota è calcolato come 100 × punti apportati alla scuderia / punti complessivi della scuderia nel periodo. Se il denominatore è zero, la percentuale è N/D. L'attribuzione utilizza la scuderia rappresentata in ciascuna sessione.

### 4.4 Generazione sperimentale delle dashboard

Sono stati condotti sette esperimenti di generazione e revisione del codice, mantenendo GPT-6 Medium per le richieste testuali. I prompt originali, le risposte e le valutazioni sono archiviati in `prompt/parte_a/`.

**DASH-01 – Zero-shot.** Una richiesta generale ha prodotto un'applicazione eseguibile, con classifiche e aggregazioni principali corrette. Mancavano però filtri per tipologia di sessione, alcuni KPI, la gestione completa delle parità e alcuni grafici richiesti. La soluzione iniziale è stata utilizzata come riferimento per individuare le informazioni da specificare.

**DASH-02 – Contestualizzazione.** Sono stati forniti i CSV e requisiti espliciti su schema, formule, sessioni, valori mancanti, filtri, grafici, dipendenze e struttura del codice. Il modello ha prodotto quattro moduli e una soluzione più completa, predisposta per gli assets locali. I test nel browser hanno confermato il funzionamento generale; la disposizione grafica necessitava ancora di miglioramenti.

**DASH-03 – Feedback iterativo.** Gli screenshot della versione precedente hanno consentito di formulare richieste più precise sulla disposizione dei contenuti. Sono state introdotte tre schede per dashboard, quattro indicatori generali dinamici, profili integrati, nazionalità in italiano, bandiere e colori dinamici. Sono emerse due criticità di usabilità: il soggetto del profilo non era incluso automaticamente nei confronti e il colore GP si confondeva con quello Ferrari.

**DASH-03b – Correzione mirata.** Il prompt ha richiesto la sola correzione di questi due aspetti, conservando il resto del programma. Il modello ha dichiarato di aver modificato due funzioni condivise in `dashboard_piloti.py`. La verifica locale ha confermato il comportamento corretto. La nuova palette distingue GP (viola `#A78BFA`) e Sprint (ambra `#FBBF24`). Il codice intermedio non è stato conservato come versione autonoma.

**DASH-04 – Ottimizzazione grafica.** Dopo l'inserimento dei 64 assets, gli screenshot hanno evidenziato riquadri delle immagini troppo piccoli e una disposizione sbilanciata dei sei KPI. Il prompt ha richiesto ritratti, loghi e monoposto più visibili e una griglia adattiva, senza modificare le funzionalità analitiche. La versione è stata verificata localmente, archiviata in DASH-04 e integrata nella cartella principale come prima versione completa. DASH-03 era stata inizialmente sovrascritta durante le revisioni; il recupero della versione originale è stato effettuato a partire dallo ZIP conservato.

**DASH-05 – Feedback basato sull’utilizzo e ottimizzazione dell’usabilità.** L’utilizzo di DASH-04 ha evidenziato valori mancanti visualizzati come `None`, decimali superflui, motivi di ritiro in inglese, caselle booleane per le pole position e controlli mostrati anche nelle sezioni in cui non erano necessari. Una prima prototipazione è stata svolta nella chat di progetto; successivamente è stato formulato un prompt ufficiale nella chat sperimentale, con GPT-6 Medium, allegando la base DASH-04 e gli screenshot. La richiesta specificava i 19 motivi di ritiro e le relative traduzioni, i formati numerici, la rappresentazione delle pole con la scritta POLE in viola, la navigazione mediante pulsanti, i menu dei round con il nome del Gran Premio e il ripristino dei filtri. L’output comprende tre moduli Python aggiornati. La separazione delle chiavi permanenti dello stato dai widget consente di mantenere il soggetto di riferimento e le selezioni aggiuntive passando da una sezione all’altra. Il rendering condizionale sostituisce le precedenti schede e mostra soltanto i controlli pertinenti. Il collaudo locale è stato confermato dall’operatore; DASH-05 è stata archiviata separatamente e integrata nel progetto principale il 9 dicembre 2026. Non sono state introdotte nuove formule o dipendenze.

**DASH-05b – Rifiniture grafiche finali.** L'11 dicembre 2026 è stato formulato un ulteriore prompt correttivo, fornendo i tre moduli dell'interfaccia DASH-05 e gli screenshot delle criticità. I quattro requisiti riguardavano la centratura del nome della scuderia sopra il logo, l'eliminazione della descrizione ridondante, la formattazione dei tooltip e la sostituzione dello stemma monocromatico Ferrari. Il modello ha restituito tre moduli Python aggiornati, soddisfacendo i primi tre requisiti. Non è riuscito a reperire un file originale verificabile dello stemma Ferrari e ha dichiarato esplicitamente tale limite. Il quarto requisito è stato completato mediante ricerca assistita separata e conversione locale del logo reperito. Il collaudo dell'operatore ha confermato le correzioni; la versione è stata integrata nella cartella principale. Il confronto Git dei tre moduli principali evidenzia 33 righe aggiunte e 15 rimosse rispetto a DASH-05.

### 4.5 Valutazione delle tecniche di prompting

Per confrontare le dashboard sono stati stabiliti dieci criteri qualitativi.

| Codice | Criterio |
|---|---|
| V1 | Eseguibilità del codice |
| V2 | Compatibilità con i CSV |
| V3 | Correttezza e completezza dei KPI |
| V4 | Gestione GP e Sprint |
| V5 | Gestione dei valori mancanti |
| V6 | Funzionamento dei filtri |
| V7 | Completezza dei grafici |
| V8 | Chiarezza e usabilità |
| V9 | Leggibilità e commenti del codice |
| V10 | Semplicità della soluzione |

| Esperimento | Soddisfatti | Parziali | Non soddisfatti |
|---|---:|---:|---:|
| DASH-01 | 5 | 5 | 0 |
| DASH-02 | 9 | 1 | 0 |
| DASH-03 | 9 | 1 | 0 |
| DASH-03b | 9 | 1 | 0 |
| DASH-04 | 10 | 0 | 0 |
| DASH-05 | 10 | 0 | 0 |
| DASH-05b (versione integrata) | 10 | 0 | 0 |

L'incremento più evidente si osserva tra DASH-01 e DASH-02, quando la richiesta viene arricchita con informazioni specifiche sul dataset e sui risultati attesi. Le successive revisioni si concentrano principalmente sull'usabilità, criterio rimasto parzialmente soddisfatto fino a DASH-03b. DASH-04 raggiunge tutti i criteri e DASH-05 e DASH-05b mantengono la medesima valutazione nella versione integrata, introducendo ulteriori miglioramenti richiesti durante l’utilizzo. Il punteggio non distingue il grado di miglioramento tra due versioni che soddisfano entrambe tutti i criteri. La valutazione conclusiva di 10/10 indica che i dieci criteri definiti sono stati giudicati soddisfatti sulla base dei controlli e delle prove locali confermate dall'operatore; non equivale a una garanzia assoluta di correttezza né a una misura di accuratezza statistica.

Le risposte del modello comprendono anche verifiche dichiarate in ambienti diversi da quello locale. Ad esempio, DASH-03 dichiara 42 combinazioni di regressione e 85 grafici serializzati mediante simulazione di Streamlit, ma non un'esecuzione reale nel browser. Per DASH-05 il modello dichiara 88 passaggi simulati dell’interfaccia, 163 grafici Plotly serializzati e 19 traduzioni verificate. Anche in questo caso Streamlit non era installato nell’ambiente di generazione e le versioni di Python, Pandas e Plotly differivano da quelle locali. Tali dichiarazioni sono conservate negli output originali e distinte dai test effettuati sul computer dell'operatore. La valutazione finale di DASH-05 si basa anche sul collaudo locale confermato dall’operatore e sulla successiva esecuzione del verificatore indipendente.

Per DASH-05b è stata adottata anche una valutazione specifica dei quattro requisiti correttivi, distinta dalla rubrica generale V1–V10:

| Requisito | Output del modello | Versione integrata |
|---|---|---|
| Allineamento nome-logo-monoposto | S | S |
| Eliminazione della descrizione | S | S |
| Formattazione dei tooltip | S | S |
| Logo Ferrari a colori | N | S |

L'output soddisfa tre requisiti su quattro; la versione integrata ne soddisfa quattro grazie alla ricerca assistita e all'intervento dell'operatore. Questi conteggi qualitativi non costituiscono una misura statistica di accuratezza. Il modello dichiara inoltre la compilazione dei tre moduli, la serializzazione di 28 grafici Plotly e prove del layout HTML/CSS isolato in Chromium a cinque larghezze (320, 480, 750, 1100 e 1600 px). Non dichiara un collaudo completo di Streamlit nel browser: le prove dell'interfaccia reale sono state effettuate successivamente dall'operatore.

### 4.6 Generazione degli assets grafici

La versione locale completa integra 64 immagini: 20 bandiere, 10 loghi, 10 rappresentazioni delle monoposto e 24 ritratti. Le bandiere sono state scaricate da Flagpedia [3], mentre i loghi iniziali provengono dall'archivio SportsDataverse SDV Assets [4], che indica Formula1.com come fonte originale. Gli SVG dei loghi sono stati verificati tramite SHA-256 e convertiti in PNG quadrati trasparenti con resvg-py e Pillow.

In DASH-05b il logo monocromatico Ferrari è stato sostituito con lo scudetto a colori reperito da Brandlogos [8], identificato dalla fonte come variante 2018–2024. L'operatore ha utilizzato la procedura di conversione SVG-PNG con resvg-py e Pillow, prevista per ottenere un'immagine RGBA di 400 × 400 pixel con proporzioni conservate e sfondo trasparente. Il nuovo stemma è visibile nello screenshot del profilo di Leclerc. La provenienza non equivale a una licenza di redistribuzione né a una certificazione ufficiale del file. La sostituzione non aumenta il numero degli assets e non richiede modifiche al caricamento delle immagini.

Inizialmente sono state acquisite 34 immagini di piloti e monoposto dal repository `formula1-datasets` [5]. Il download è stato verificato tramite dimensione, hash Git Blob e validazione del formato PNG. L'analisi ha mostrato che gli originali erano opachi; immagini campione presentavano inoltre sfondi e scritte promozionali. È stato quindi deciso di sperimentare la generazione di immagini sintetiche per ottenere uno stile coordinato.

**IMG-01 – Monoposto.** La prima generazione ha fornito un esempio da valutare. Il feedback ha precisato la vista laterale, l'orientamento con retrotreno a sinistra e muso a destra, lo sfondo sfumato nei colori della livrea e l'assenza desiderata del numero del pilota. La generazione multipla ha inizialmente prodotto diverse varianti della Ferrari anziché le diverse scuderie. La soluzione adottata è stata una griglia di dieci vetture, separata in PNG individuali e rinominata con gli identificativi F1DB.

**IMG-02 – Piloti.** Il ritratto di Max Verstappen ha costituito un riferimento stilistico, seguito da quello di Charles Leclerc. Le generazioni multiple hanno prodotto ripetizioni, somiglianze non sempre convincenti e associazioni errate, tra cui una duplicazione di Colapinto segnalata dall'operatore. Il feedback ha richiesto la correzione dei soggetti e l'inserimento dei loghi sullo sfondo. La raccolta selezionata comprende 24 ritratti, mantenendo le versioni individuali approvate di Verstappen e Leclerc e separando gli altri dalla griglia. Per Bearman è stata prevista la tuta Ferrari, pur avendo gareggiato anche per Haas.

I ritratti e le rappresentazioni delle monoposto sono immagini illustrative generate dall'IA, non fotografie ufficiali; bandiere e loghi sono invece materiali acquisiti da fonti esterne. L'approvazione estetica non certifica la fedeltà dei volti, delle livree, dei numeri o degli sponsor. I ritagli hanno risoluzioni e proporzioni differenti. Gli assets non intervengono nei calcoli e l'applicazione dispone di segnaposto quando mancano. Inizialmente i loghi, le immagini sintetiche contenenti marchi e gli screenshot erano esclusi dal versionamento. L'11 dicembre 2026 si è deciso di includere i 64 assets finali e gli screenshot sperimentali nel repository per favorire la riproducibilità del progetto universitario. Gli originali utilizzati come riferimento non sono inclusi. I diritti di redistribuzione di alcuni materiali rimangono non accertati. Le fonti dei materiali acquisiti e le valutazioni delle generazioni sono documentate nelle rispettive cartelle.

### 4.7 Architettura e applicazione definitiva

L'ambiente locale utilizzato comprende Python 3.12.10, Pandas 3.1.2, Streamlit 1.68.0 e Plotly 7.2.0, con VS Code e Git. I quattro moduli definitivi sono:

| Modulo | Responsabilità |
|---|---|
| app.py | Avvio, navigazione, filtri globali e indicatori generali |
| gestione_dati.py | Caricamento, relazioni, filtri, aggregazioni e classifiche |
| dashboard_piloti.py | Profili, grafici e funzioni grafiche condivise |
| dashboard_scuderie.py | Profili delle scuderie, confronti e contributi individuali |

La versione attuale DASH-05b mantiene la struttura introdotta da DASH-05 e suddivide l’applicazione nelle sezioni Profilo individuale, Classifica generale e Confronti multipli, selezionabili mediante un controllo segmentato di Streamlit. Viene eseguito soltanto il codice della sezione attiva. Il selettore dei soggetti aggiuntivi compare esclusivamente nei confronti; la classifica non mostra selettori individuali. La barra laterale utilizza pulsanti per dashboard e sessioni, due menu per delimitare l’intervallo dei round e un comando di ripristino dei filtri. I quattro indicatori generali mostrano weekend, piloti, scuderie e punti del periodo filtrato. Il numero di weekend è distinto dal numero di sessioni. Le tabelle presentano interi senza decimali superflui, medie e percentuali a due decimali, trattini per i dati non disponibili e motivi di ritiro tradotti. Le trasformazioni sono limitate alle copie destinate alla visualizzazione.

La dashboard piloti presenta i sei KPI individuali, la classifica, i punti cumulativi, la distribuzione GP/Sprint e il confronto tra partenza e arrivo. La dashboard scuderie presenta i sei KPI collettivi, la classifica, le visualizzazioni comparative e il contributo dei singoli piloti. I profili integrano immagini, bandiere e colori delle scuderie; per un pilota multi-scuderia il colore può essere neutro.

DASH-05b dispone il nome e il logo di ogni scuderia in un unico blocco centrato rispetto alla monoposto, elimina la descrizione ridondante del profilo pilota e uniforma la formattazione dei tooltip Plotly. I punti sono mostrati come interi, le percentuali con due decimali e il simbolo %, e le percentuali non disponibili come N/D. La formattazione non modifica i valori analitici originali.

L'applicazione si avvia dalla cartella principale tramite:

```powershell
python -m streamlit run parte_a_dashboard/app.py
```

Gli screenshot finali sono da consultare nell’archivio `prompt/parte_a/DASH-05b/` (`dashboard_allineamento_scuderia.png`, `dashboard_contributi_piloti.png` e `dashboard_logo_ferrari.png`). Le schermate di DASH-05 (`dashboard_scuderie.png` e `dashboard_confronti_piloti.png`) documentano la precedente revisione della navigazione. Sono stati recuperati anche screenshot di DASH-02, DASH-03 e DASH-04; DASH-03b non dispone di schermate dedicate attribuibili con certezza. Gli screenshot sono disponibili nelle rispettive cartelle sperimentali del repository.

### 4.8 Validazione numerica e funzionale

La verifica indipendente è stata eseguita tramite `verifica_kpi.py`, utilizzando una diversa implementazione rispetto al codice delle dashboard. Il riferimento completo è conservato in `risultati/kpi_riferimento.txt`.

| Indicatore | Risultato |
|---|---:|
| Punti GP | 2443 |
| Punti Sprint | 216 |
| Punti totali | 2659 |
| Vittorie GP | 24 |
| Podi GP | 72 |
| Pole position GP | 24 |
| DNF GP | 43 |

| Pilota | Punti | Vittorie GP | Podi GP | Pole GP | Posizione media GP | DNF GP |
|---|---:|---:|---:|---:|---:|---:|
| Max Verstappen | 437 | 9 | 14 | 8 | 2,9565 | 1 |
| Lando Norris | 374 | 4 | 13 | 8 | 4,2917 | 0 |
| Charles Leclerc | 356 | 3 | 13 | 3 | 3,9130 | 1 |
| Carlos Sainz Jr. | 290 | 2 | 9 | 1 | 4,7143 | 2 |

| Scuderia | Punti | Vittorie GP | Podi GP | Pole GP | DNF GP |
|---|---:|---:|---:|---:|---:|
| McLaren | 666 | 6 | 21 | 8 | 0 |
| Ferrari | 652 | 5 | 22 | 4 | 3 |
| Red Bull | 589 | 9 | 18 | 8 | 5 |

Per McLaren, i 374 punti di Norris e i 292 di Piastri corrispondono rispettivamente al 56,16% e al 43,84% del totale. Il caso Bearman verifica la corretta attribuzione alla scuderia rappresentata: 6 punti Ferrari e 1 Haas, per 7 punti complessivi.

| Filtro | Record | Punti |
|---|---:|---:|
| Round 1 | 20 | 102 |
| Round 1–6 | 159 | 683 |
| Solo Sprint | 120 | 216 |

La verifica locale ha incluso il comportamento dei filtri, i confronti multipli, la gestione dei soggetti multi-scuderia, le percentuali non disponibili e la resa grafica. L'operatore ha confermato il superamento dei test finali. Dopo l'integrazione nel progetto principale, il confronto SHA-256 ha restituito quattro corrispondenze su quattro tra i moduli copiati e la versione DASH-04. Sono stati verificati anche la presenza dei 64 assets, la compilazione dei moduli, la compatibilità delle dipendenze tramite `pip check`, l'esecuzione dello script indipendente e l'avvio di Streamlit. I quattro hash confrontati attestano l'identità delle copie, non da soli l'assenza di regressioni rispetto alle versioni precedenti.

Per DASH-05 è stato effettuato un ulteriore collaudo locale delle tabelle, della navigazione, della persistenza delle selezioni e dei filtri. Dopo l’integrazione dei tre moduli aggiornati nella cartella principale, il 9 dicembre 2026 la compilazione non ha restituito errori, `pip check` ha riportato l’assenza di dipendenze incompatibili e `verifica_kpi.py` ha restituito gli stessi valori di riferimento per i 24 piloti, le 10 scuderie, i contributi e i tre casi di filtro. Questo ultimo script verifica i dati e i risultati attesi in modo indipendente, non direttamente l’interfaccia: per quest’ultima si fa riferimento al collaudo locale e agli screenshot. Il confronto degli hash relativo a DASH-04 non viene attribuito a DASH-05.

Dopo l'integrazione di DASH-05b, l'11 dicembre 2026 sono stati ripetuti la compilazione Python, `pip check` e `verifica_kpi.py`. Il controllo delle dipendenze non ha rilevato incompatibilità e il verificatore ha restituito gli stessi risultati di riferimento dei 24 piloti e delle 10 scuderie, inclusi i contributi e i tre casi di filtro. L'operatore ha confermato il collaudo delle correzioni grafiche e dei tooltip. Gli screenshot mostrano il nuovo allineamento, le barre dei contributi e lo stemma Ferrari a colori; il tooltip aperto non è visibile negli screenshot ricevuti. La sua corretta formattazione si basa pertanto sulla conferma dell'operatore, non sulla sola evidenza fotografica.

### 4.9 Supervisione umana e limitazioni

Gli esperimenti hanno evidenziato la necessità di distinguere una risposta plausibile da un risultato verificato. Gli attributi ipotetici dello schema iniziale, la mancata distinzione GP/Sprint, le funzionalità omesse e le immagini duplicate sono esempi concreti di output non pienamente aderenti alle richieste. Non tutti questi casi costituiscono allucinazioni in senso stretto: alcuni sono omissioni o problemi di usabilità.

L'operatore ha svolto un ruolo human-in-the-loop, controllando le risposte rispetto ai CSV, definendo i criteri di valutazione, eseguendo le applicazioni e indicando le correzioni. Il reperimento separato dello stemma Ferrari in DASH-05b rappresenta un ulteriore esempio di supervisione: il requisito non soddisfatto dall'output sperimentale è stato completato senza attribuirne il successo al prompt originale. Non è stato modificato l'addestramento del modello. Gli esperimenti sono stati svolti con richieste sequenziali, senza ripetizioni sistematiche o gruppi di controllo, e la valutazione dipende dalle rubriche progettuali adottate.

La riproducibilità numerica è favorita dai CSV elaborati, dagli script di controllo, dalle dipendenze dichiarate e dai prompt conservati. La riproduzione esatta degli output generativi non è garantita, e non è disponibile una copia autonoma del codice intermedio DASH-03b. I dati sono limitati alla stagione 2024 e la verifica delle classifiche usa la stessa fonte F1DB. Le immagini restano illustrative, con diritti di redistribuzione non definitivamente accertati. In DASH-05 alcune colonne numeriche contenenti valori mancanti sono convertite in testo nella copia di visualizzazione per mostrare i trattini; l’ordinamento interattivo di tali colonne può quindi essere lessicografico. Non sono state misurate quantitativamente le prestazioni dell’interfaccia dopo il passaggio al rendering condizionale.

### 4.10 Considerazioni conclusive della Parte A

La Parte A ha prodotto uno schema coerente con i dati e un'applicazione interattiva per l'analisi delle prestazioni di piloti e scuderie. I tre esperimenti E-R e i sette esperimenti sulle dashboard documentano un progressivo miglioramento dell'aderenza ai requisiti, accompagnato da due percorsi di generazione grafica. Complessivamente si distinguono dieci esperimenti testuali e due percorsi grafici, questi ultimi comprendenti più iterazioni. DASH-05 e DASH-05b evidenziano inoltre che il feedback dell’utente può migliorare la fruibilità di una soluzione già giudicata adeguata ai requisiti analitici. La distinzione tra i tre requisiti soddisfatti dal prompt DASH-05b e i quattro soddisfatti dopo l’intervento successivo rende esplicito il contributo della supervisione umana.

Il risultato principale è la dimostrazione, nel contesto specifico del progetto, dell'utilità di combinare istruzioni contestualizzate, feedback e controlli indipendenti. La Generative AI ha supportato la produzione degli artefatti; la loro accettazione è dipesa dalle verifiche condotte dall'operatore. La qualità del prodotto non viene quindi attribuita esclusivamente al modello, ma al processo di interazione e validazione.

## 5. Parte B – Simulatore di strategie di gara

*Sezione riservata alla Persona B, da completare con gli esperimenti, il codice e i risultati effettivi del simulatore.*

### 5.1 Requisiti del software

### 5.2 Modello matematico

### 5.3 Generazione del codice

### 5.4 Interfaccia grafica

### 5.5 Evoluzione dei prompt

### 5.6 Test e validazione

### 5.7 Risultati delle simulazioni

## 6. Limiti del progetto

Per la Parte A valgono i limiti metodologici, informativi e grafici descritti nella sezione 4.9. La valutazione qualitativa non misura la prestazione generale del modello e non consente di isolare causalmente le singole tecniche di prompting. Le classifiche sono calcolate secondo le convenzioni definite per l'applicazione, senza replicare tutti i criteri FIA. Il repository include i 64 assets finali. La gestione dei segnaposto rimane disponibile in caso di immagini mancanti.

*Da integrare con i limiti del simulatore dopo il completamento della Parte B.*

## 7. Conclusioni

La Parte A mostra come la Generative AI possa assistere la progettazione e lo sviluppo di un'applicazione di Data Science, a condizione di accompagnare la generazione con requisiti espliciti, verifiche e supervisione umana. L'evoluzione dei prompt e le criticità documentate costituiscono il nucleo dell'esperienza sperimentale.

*Le conclusioni complessive del progetto saranno formulate dopo l'integrazione della Parte B.*

## 8. Bibliografia e sitografia

1. Università Politecnica delle Marche, Corso di Data Science, **Parte 17 – La Generative AI**, materiale didattico del corso. Riferimenti alle pagine del PDF riportati nel testo.
2. F1DB, Open Source Formula 1 Database, https://github.com/f1db/f1db — archivio acquisito il 6 dicembre 2026; informazioni di provenienza in `dati/FONTE_DATI.md`.
3. Flagpedia, https://flagpedia.net/download — fonte delle bandiere.
4. SportsDataverse SDV Assets, https://github.com/sportsdataverse/sdv-assets — archivio dei loghi; fonti originali e hash in `assets/FONTI_LOGHI.md`.
5. toUpperCase78, Formula 1 Datasets, https://github.com/toUpperCase78/formula1-datasets — immagini originali esaminate prima della generazione sintetica.
6. Pandas, https://pandas.pydata.org/; Streamlit, https://streamlit.io/; Plotly, https://plotly.com/python/ — librerie utilizzate per la Parte A.
7. Registro sperimentale interno: `prompt/REGISTRO_PROMPT_A.md`, prompt, output e valutazioni in `prompt/parte_a/`; documentazione tecnica in `DOCUMENTAZIONE.md`.

8. Brandlogos, Scuderia Ferrari Logo (2018–2024), https://brandlogos.net/scuderia-ferrari-logo-105500.html — fonte di acquisizione dello stemma a colori utilizzato in DASH-05b; diritti di redistribuzione non accertati.

*Da integrare con i riferimenti della Parte B.*

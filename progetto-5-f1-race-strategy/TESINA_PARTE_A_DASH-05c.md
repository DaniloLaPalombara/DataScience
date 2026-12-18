# F1 Race Strategy & Performance Analyzer

**Progetto 5 – Prompt Engineering | Relazione di Persona A**

Università Politecnica delle Marche — Corso di Data Science

Progettazione del modello dati e dashboard interattive della stagione 2024

Revisione del 11 dicembre 2026 — versione DASH-05c

**Indice**

- 1. Introduzione
- 2. Generative AI e metodologia
- 3. Requisiti e preparazione dei dati
- 4. Progettazione del modello dati
- 5. Definizione degli indicatori
- 6. Sviluppo della dashboard mediante Prompt Engineering
- 7. Risultati, utilizzo e validazione
- 8. Valutazione critica e conclusioni
- 9. Bibliografia e sitografia

**Elenco delle figure**

- Figura 4.1 – Modello concettuale E-R (revisione accademica).
- Figura 4.2 – Schema relazionale con chiavi primarie ed esterne.
- Figura 4.3 – Esiti qualitativi degli otto criteri E-R.
- Figura 6.1 – Prima versione della dashboard, DASH-01.
- Figura 7.1 – Profilo Verstappen e filtri globali (DASH-05b, ritaglio).
- Figura 7.2 – Profilo di Oliver Bearman, Ferrari e Haas (DASH-05b).
- Figura 7.3 – Profilo McLaren e contributi individuali (DASH-05b).
- Figura 7.4 – Classifica generale delle scuderie (DASH-05b).
- Figura 7.5 – Confronto piloti, cumulata e ripartizione GP/Sprint (DASH-05c).
- Figura 7.6 – Distribuzione delle sessioni e partenza-arrivo Red Bull (DASH-05c).
- Figura 7.7 – Confronto tra McLaren, Ferrari e Red Bull (DASH-05c).
- Figura 8.1 – Valutazione qualitativa delle dashboard fino a DASH-05b.

## 1. Introduzione

### 1.1 Contesto e obiettivi

La Formula 1 offre un dominio in cui risultati sportivi, calendario, partecipanti e classifiche devono essere interpretati insieme. Una singola prestazione non è sufficiente per valutare l'andamento di un pilota o di una scuderia; occorre collegare correttamente ciascun risultato alla gara, alla sessione e alla squadra rappresentata. Il progetto F1 Race Strategy & Performance Analyzer nasce da questa esigenza, utilizzando la stagione 2024 come caso di studio per l'applicazione della Generative AI allo sviluppo di strumenti di Data Science.

La finalità principale non è l'analisi sportiva in sé, ma la progettazione consapevole delle richieste a un modello generativo e la valutazione dei risultati ottenuti. Una dashboard funzionante costituisce una prova concreta del percorso, non una dimostrazione automatica dell'affidabilità del modello. Per questo motivo i requisiti, la struttura dei dati e i criteri di verifica sono stati definiti prima di accettare gli output generati. Le risposte sono state esaminate, corrette e collaudate attraverso iterazioni successive.

### 1.2 Responsabilità e perimetro

La Parte A comprende la selezione e preparazione dei dati, la progettazione concettuale e logica del modello relazionale, la realizzazione di due dashboard interattive e la valutazione del processo di Prompt Engineering. La Parte B, assegnata al secondo componente del gruppo, riguarda il simulatore di strategie di gara. Questa relazione descrive esclusivamente la Parte A: non attribuisce al suo autore algoritmi, prove o risultati del simulatore e potrà essere integrata nella relazione comune.

La consegna generale del corso [1] identifica il quinto progetto come attività di Prompt Engineering e richiede, in linea di massima, descrizione dei dati e svolgimento dei task pertinenti. L'annuncio Learn contenente le specifiche dettagliate non è disponibile tra i materiali consultati; pertanto la corrispondenza puntuale a tale annuncio rimane da verificare prima della consegna. L'impaginazione prende come riferimento il Progetto 1 del gruppo (commit 1be58a8), senza trasferirne artificialmente la struttura scientifica.

### 1.3 Risultati attesi

Si intende ottenere un'applicazione locale che consenta di scegliere piloti e scuderie, filtrare i risultati per round e tipologia di sessione, consultare indicatori e confrontare prestazioni. Il sistema deve utilizzare dati verificabili, mantenere separate le responsabilità del codice e non richiedere servizi di IA durante l'esecuzione. Il percorso documentato comprende undici esperimenti testuali (tre sul modello E-R e otto sulle dashboard) e due percorsi di generazione grafica, ciascuno dei quali può comprendere più iterazioni. Il risultato finale della revisione è DASH-05c.

## 2. Generative AI e metodologia

### 2.1 Generazione di contenuti

La Generative AI comprende sistemi capaci di produrre nuovi contenuti sulla base di pattern appresi dai dati, tra cui testi, immagini e codice. Le slide del corso illustrano il collegamento con il Natural Language Processing e il ruolo dei modelli Transformer nella generazione di contenuti linguistici coerenti e contestualizzati [2, pp. 2–4]. Presentano inoltre le fasi generali di apprendimento, generazione e rifinitura [2, pp. 11–13].

A differenza di un'attività tradizionale di classificazione o regressione, in questo progetto il modello generativo viene utilizzato per produrre artefatti: uno schema E-R, moduli Python, documentazione e immagini. Non viene addestrato un nuovo modello sui dati F1DB. Le aggregazioni numeriche della dashboard sono invece eseguite da codice deterministico sui CSV.

### 2.2 Modelli linguistici e affidabilità

I Large Language Models (LLM) sono modelli linguistici addestrati su grandi quantità di dati, capaci di elaborare e generare linguaggio. Il materiale didattico ne descrive le caratteristiche, i componenti, l'apprendimento e gli utilizzi [2, pp. 32–45]. Nel progetto la generazione del codice e degli schemi è stata effettuata mediante ChatGPT, con configurazione GPT-6 Medium negli esperimenti testuali fino a DASH-05b; la configurazione dell’ultimo esperimento DASH-05c non è stata verificata separatamente.

Un output formalmente convincente non è necessariamente corretto. La mancanza di contesto, le risposte generiche e le allucinazioni possono produrre informazioni non aderenti ai dati o ai requisiti [2, pp. 46–50]. Ad esempio, uno schema concettualmente plausibile può contenere attributi inesistenti nel dataset. Per questo motivo i risultati sono stati verificati con controlli sui dati e sull'applicazione.

### 2.3 Tecniche di prompting effettivamente adottate

Il Prompt Engineering consiste nella progettazione di istruzioni efficaci per orientare gli output dei modelli generativi. Il corso sottolinea l'importanza della chiarezza, del contesto, del formato richiesto e del raffinamento iterativo [2, pp. 91–96].

Nel progetto sono stati adottati tre approcci principali:

- **Zero-shot prompting:** richiesta diretta iniziale, senza esempi di soluzione; utilizzata in ER-01; DASH-01 è una richiesta senza esempi di soluzione ma con i quattro CSV allegati, quindi non è zero-shot in senso strettamente privo di contesto.
- **Prompting contestualizzato:** introduzione della struttura effettiva dei dati, dei vincoli applicativi, delle definizioni dei KPI e del formato desiderato. È l'approccio adottato in ER-02 e DASH-02.
- **Feedback iterativo:** utilizzo delle criticità osservate in una risposta precedente per formulare una richiesta correttiva, come in ER-03, DASH-03, DASH-03b, DASH-04, DASH-05, DASH-05b e DASH-05c. Gli ultimi tre esperimenti utilizzano il feedback emerso dall’uso effettivo dell’applicazione già validata.

Le slide distinguono il prompting zero-shot da one-shot, few-shot e multi-shot, che prevedono esempi di coppie input-output [2, p. 97]. La sola fornitura dei CSV non costituisce un esperimento few-shot. Per le immagini è stato invece utilizzato un riferimento stilistico approvato, seguito da richieste correttive; tale pratica è descritta come generazione guidata da esempi visivi, non come una prova controllata di few-shot prompting.

Le strategie di definizione degli obiettivi, contestualizzazione, precisione e sperimentazione descritte nelle slide [2, pp. 103–107] trovano applicazione nella progressione dei prompt. Non sono stati svolti esperimenti formali di fine-tuning, RAG o Chain of Thought.

### 2.4 Metodo di valutazione e supervisione

Il corso presenta il Prompt Engineering e i sistemi human-in-the-loop tra le strategie per migliorare la qualità e l'affidabilità dei risultati [2, pp. 51–54]. Nel progetto il controllo umano consiste nella formulazione dei requisiti, nell'ispezione degli output, nell'esecuzione di test e nella selezione delle correzioni.

Sono state adottate rubriche qualitative con tre livelli: soddisfatto (S), parzialmente soddisfatto (P) e non soddisfatto (N). I criteri sono definiti in relazione agli obiettivi del progetto, non alle prestazioni generali del modello. Le prove sono sequenziali e condividono progressivamente informazioni e risultati; pertanto non sono indipendenti e non consentono di stimare un effetto causale isolato di ciascuna tecnica. La supervisione adottata non equivale a un nuovo addestramento tramite RLHF.

Il processo operativo segue un ciclo: definizione del problema e dei vincoli, formulazione del prompt, generazione, confronto con i requisiti, feedback correttivo e verifica. Si tratta di una scomposizione per fasi progettuali, non della dimostrazione di una tecnica automatica di ragionamento. Quando l'output non è adeguato si conserva la versione iniziale, si identifica il requisito violato e si formula una richiesta mirata. Quando è adeguato, l'accettazione avviene solo dopo controlli proporzionati al tipo di artefatto. Per un diagramma si controllano chiavi e cardinalità; per il codice si controllano sintassi, esecuzione e risultati; per le immagini si controllano la corrispondenza dei soggetti e la leggibilità.

La documentazione separa i prompt originali, le risposte del modello, le valutazioni e gli output verificati. La verifica indipendente significa che le aggregazioni di riferimento sono ottenute con una diversa implementazione, non che il dataset provenga da una fonte indipendente. Le scelte di ambito, i vincoli, la decisione di conservare i valori mancanti, i controlli e l'accettazione della soluzione rimangono responsabilità del gruppo.

## 3. Requisiti e preparazione dei dati

### 3.1 Requisiti funzionali e tecnici

Il dominio è limitato a un campionato completo. Questo vincolo rende possibile seguire l'intero calendario e confrontare i totali con le classifiche della fonte, riducendo il costo di preparazione. Le dashboard devono condividere filtri e regole di calcolo; in particolare il punteggio totale deve comprendere GP e Sprint quando entrambe le sessioni sono selezionate. La squadra associata a un pilota deve essere quella del singolo risultato, non una proprietà fissa della sua anagrafica.

*Tabella 3.1 – Requisiti funzionali e tecnici.*

| Ambito | Requisito verificabile |
|---|---|
| Dati | Un risultato per gara, pilota e sessione; chiavi valide |
| Interfaccia | Profili, classifiche e confronti per piloti e scuderie |
| Filtri | Intervallo di round e sessioni GP/Sprint |
| Indicatori | Definizioni esplicite e gestione dei valori mancanti |
| Grafici | Punti, cumulata, ripartizione delle sessioni e confronti |
| Riproducibilità | CSV locali, dipendenze dichiarate, script di controllo |

È stato scelto Streamlit perché permette di costruire un'interfaccia locale senza sviluppare un frontend separato. Pandas gestisce la lettura, i join e le aggregazioni; Plotly realizza grafici interattivi. La progettazione non richiede un database server, un'API in tempo reale o un modello predittivo. La separazione delle funzioni analitiche da quelle grafiche consente di verificare i risultati senza avviare il browser.

### 3.2 Scelta e acquisizione di F1DB

Sono state considerate fonti alternative, tra cui Jolpica e FastF1. F1DB è stata preferita per la disponibilità di tabelle CSV già strutturate e per la possibilità di confrontare le aggregazioni con classifiche stagionali presenti nella stessa distribuzione. FastF1 è orientata anche a dati di sessione e telemetria, non necessari per gli obiettivi della Parte A. La scelta non implica una valutazione generale della qualità delle fonti alternative.

Per la Parte A è stato selezionato F1DB (Open Source Formula 1 Database) [3], una fonte strutturata relativa alla storia della Formula 1, distribuita con licenza CC BY 4.0 secondo la documentazione della fonte. L'analisi è stata circoscritta alla stagione 2024, in modo da utilizzare un campionato completo e contenere la complessità del progetto.

L'archivio acquisito il 6 dicembre 2026 contiene 47 CSV. Sono stati esaminati in particolare i dati dei piloti, dei costruttori, delle gare, dei risultati GP e Sprint, delle classifiche stagionali e dei Gran Premi. L'archivio è stato identificato tramite SHA-256, registrato in `dati/FONTE_DATI.md`; la versione esatta della release non è stata accertata.

*Tabella 3.2 – Numerosità del dataset 2024.*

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

*Tabella 3.3 – Valori mancanti per sessione.*

| Attributo | Mancanti GP | Mancanti Sprint |
|---|---:|---:|
| positionNumber | 48 | 3 |
| gridPositionNumber | 16 | 8 |
| points | 239 | 72 |
| laps | 2 | 0 |
| pitStops | 0 | 120 |

I punti mancanti sono interpretati come zero durante le aggregazioni e, in DASH-05, nella visualizzazione dei risultati individuali; i CSV mantengono i valori originali. Le medie delle posizioni escludono le posizioni non numeriche. I pit stop mancanti delle Sprint non vengono interpretati come assenza di soste. Nei GP si rilevano 43 DNF, 3 DNS e 2 DSQ.

Le aggregazioni dei punti sono state confrontate con le classifiche stagionali presenti nella stessa fonte: 24 corrispondenze su 24 per i piloti e 10 su 10 per le scuderie. Tale confronto verifica la coerenza interna con F1DB, non costituisce una certificazione indipendente dei dati FIA.

### 3.3 Tracciabilità della trasformazione

Il file originale `f1db-csv.zip` è identificato dal digest SHA-256 riportato in `dati/FONTE_DATI.md`. La procedura `verifica_dati.py` produce i quattro CSV operativi e due file di classifica di riferimento; non modifica gli originali. Nel repository sono presenti i dati elaborati, mentre l'archivio originale è conservato separatamente. La mancata identificazione della release rende l'hash particolarmente importante: un download successivo dalla pagina releases non garantisce di ottenere gli stessi byte.

La revisione ha confrontato direttamente i quattro CSV principali con le sei copie storiche presenti per ciascun file nell'archivio di audit: tutte le 24 copie corrispondono byte per byte. Questo controllo documenta la conservazione dei dati durante le iterazioni. Non sostituisce la verifica della qualità o della completezza della fonte.

## 4. Progettazione del modello dati

### 4.1 Evoluzione dei prompt

La progettazione è stata affrontata mediante tre esperimenti sequenziali, allo scopo di valutare l'aderenza degli schemi generati ai dati e ai requisiti applicativi.

**ER-01 – Zero-shot.** Il modello ha proposto cinque entità (PILOTA, SCUDERIA, STAGIONE, GRAN PREMIO, RISULTATO), individuando i principali concetti del dominio. Tuttavia, non distingueva GP e Sprint nella chiave del risultato e introduceva attributi ipotetici non presenti nei CSV.

**ER-02 – Contestualizzazione.** Il prompt è stato arricchito con la struttura dei quattro CSV, la stagione analizzata e i requisiti relativi alle sessioni e ai cambi di scuderia. Il modello ha eliminato l'entità STAGIONE e individuato autonomamente la chiave composta necessaria a distinguere i risultati GP da quelli Sprint. Sono rimaste imprecisioni sulla codifica delle sessioni, sul significato di `GARA.laps` e sulla gestione dei punti mancanti.

**ER-03 – Feedback correttivo.** Sono state comunicate le criticità rilevate confrontando lo schema con i dati effettivi. La soluzione finale utilizza i valori `GP` e `SPRINT`, distingue i valori mancanti dagli zeri, interpreta `GARA.laps` come numero effettivo di giri della gara e circoscrive ai GP gli indicatori pertinenti.

Il modello definitivo comprende tre entità fondamentali (PILOTA, SCUDERIA, GARA) e un'entità associativa (RISULTATO). Ogni risultato rappresenta la prestazione di un pilota per una determinata scuderia durante una specifica sessione del weekend. Le relazioni sono tre associazioni binarie uno-a-molti: ogni risultato è collegato a un solo pilota, una sola scuderia e una sola gara; ciascuna entità fondamentale può essere associata a zero o più risultati.

*Tabella 4.1 – Entità, chiavi e attributi.*

| Entità | Chiave primaria | Attributi |
|---|---|---|
| PILOTA | id | id, name, abbreviation, nationalityCountryId |
| SCUDERIA | id | id, name, countryId |
| GARA | id | id, year, round, date, grandPrixName, circuitId, laps, sprintRaceDate |
| RISULTATO | raceId, driverId, sessionType | 15 attributi (elencati integralmente nella figura 4.2) |

RISULTATO contiene le chiavi esterne `raceId`, `driverId` e `constructorId`. La chiave primaria composta permette di rappresentare sia un GP sia la relativa Sprint senza duplicazioni. L'associazione della scuderia al singolo risultato, anziché direttamente al pilota per l'intera stagione, permette di gestire le sostituzioni e i cambi di squadra, come nel caso di Oliver Bearman.

**Estratto originale ER-01:**

> Progetta uno schema Entità-Relazione semplice per un progetto universitario di Data Science sulla Formula 1, finalizzato alla realizzazione di dashboard per l'analisi delle prestazioni dei piloti e delle scuderie.

La richiesta lascia libertà al modello di scegliere le entità e gli attributi. La risposta evidenzia un limite concreto: una chiave basata sulla sola coppia gara-pilota non distingue le due sessioni nello stesso weekend. In ER-02 la struttura dei quattro CSV è resa esplicita, ma la chiave composta non viene suggerita direttamente.

**Estratto originale ER-02 (requisiti 2–4):**

> 2. Considera che uno stesso pilota può disputare sia il Gran Premio sia la Sprint durante lo stesso weekend.

> 3. Ogni risultato deve essere identificato univocamente.

> 4. Un pilota può gareggiare per scuderie differenti durante la stessa stagione.

 La sua individuazione è quindi un risultato utile del prompting contestualizzato. Il controllo dei valori effettivi rivela tuttavia ulteriori discrepanze.

**Estratto originale ER-03:**

> 1. I valori effettivi di sessionType sono GP e SPRINT, non RACE e SPRINT_RACE.

In questo caso il feedback contiene un dato osservato, non una preferenza estetica. Il prompt ER-03 distingue i controlli già svolti dagli esempi illustrativi richiesti al modello. La scelta di mantenere tre entità fondamentali risponde al perimetro di una sola stagione; una futura analisi multi-stagione potrebbe richiedere un modello diverso, ma non è stata implementata.

### 4.2 Schema concettuale e relazionale


![Figura 4.1 – Modello concettuale E-R (revisione accademica).](risultati/schema_er/schema_concettuale_accademico.png)

*Figura 4.1 – Modello concettuale E-R (revisione accademica).*

Le cardinalità (0,N) consentono la presenza di anagrafiche senza risultati associati; ciascun RISULTATO deve invece riferirsi esattamente a un PILOTA, una GARA e una SCUDERIA. Il modello non vincola una scuderia all’anagrafica del pilota, evitando di perdere le informazioni sulle sostituzioni.

![Figura 4.2 – Schema relazionale con chiavi primarie ed esterne.](risultati/schema_er/schema_relazionale_accademico.png)

*Figura 4.2 – Schema relazionale con chiavi primarie ed esterne.*

Le chiavi esterne permettono di collegare ogni riga dei risultati alle tre anagrafiche. La sessione fa parte della chiave primaria composta; constructorId non ne fa parte perché un pilota ha un solo risultato per quella sessione. I campi di nazionalità e circuito sono descrittivi nel perimetro scelto e non rappresentano chiavi esterne verso tabelle non implementate. I diagrammi sono stati ridisegnati per la relazione senza cambiare attributi o cardinalità.

La soluzione è implementata tramite CSV e join Pandas, non tramite un DBMS SQL. `carica_dati()` verifica l'unicità degli identificativi, l'assenza di nulli nella chiave composta e la validità dei riferimenti, poi usa join con `validate='many_to_one'`. La verifica della cardinalità del join evita che un'anagrafica duplicata moltiplichi le righe dei risultati. Le date e i booleani sono convertiti esplicitamente; usare direttamente `bool("false")` in Python produrrebbe infatti un valore vero. Il controllo successivo del numero di righe assicura che i join non abbiano eliminato o moltiplicato record. In sede di progettazione sono stati individuati come obbligatori gli identificativi e i nomi delle anagrafiche, anno, round, data e nome del GP per GARA, e i tre riferimenti più il tipo di sessione per RISULTATO. Tali campi sono stati verificati sui CSV 2024; non si tratta di dichiarazioni NOT NULL applicate da un server SQL. Le coppie (year, round) sono univoche e i sei weekend con sprintRaceDate valorizzata coincidono con quelli dei risultati Sprint.

### 4.3 Validazione e confronto degli esperimenti

Lo schema è stato verificato rispetto ai dati disponibili: nessuna duplicazione della chiave composta, nessuna violazione delle chiavi esterne controllate, nessun valore mancante negli attributi obbligatori individuati e corrispondenza tra i sei weekend Sprint e i risultati Sprint.

La valutazione qualitativa considera otto criteri: pertinenza delle entità, attributi e identificativi, relazioni, cardinalità, gestione GP/Sprint, cambi di scuderia, coerenza con il dataset e semplicità.

*Tabella 4.2 – Rubrica qualitativa E-R.*

| Esperimento | Soddisfatti | Parziali | Non soddisfatti |
|---|---:|---:|---:|
| ER-01 | 4 | 3 | 1 |
| ER-02 | 6 | 2 | 0 |
| ER-03 | 8 | 0 | 0 |

Il miglioramento osservato è coerente con l'introduzione progressiva del contesto e del feedback. La valutazione non rappresenta una misura statistica generale dell'accuratezza del modello.
![Figura 4.3 – Esiti qualitativi degli otto criteri E-R.](relazione/figure/valutazione_er.png)

*Figura 4.3 – Esiti qualitativi degli otto criteri E-R.*

La figura sintetizza la rubrica già adottata. ER-01 soddisfa quattro criteri, ER-02 sei ed ER-03 otto. Il progresso osservato coincide con l’aggiunta di informazioni sui dati e con il feedback specifico; poiché le prove sono sequenziali, non è possibile separare causalmente i contributi delle singole istruzioni.

## 5. Definizione degli indicatori

### 5.1 Indicatori e regole di calcolo

Prima della generazione del codice sono stati definiti i requisiti funzionali e grafici delle due dashboard. Sono state selezionate Pandas per l'elaborazione dei dati, Streamlit per l'interfaccia e Plotly per le visualizzazioni interattive. È stato inoltre predisposto uno script indipendente (`verifica_kpi.py`), basato sulla libreria standard Python, per ottenere riferimenti numerici senza riutilizzare le funzioni di aggregazione generate per la dashboard.

Le due dashboard condividono i filtri per intervallo di round e sessioni GP, Sprint o entrambe. Il profilo individuale e il confronto multiplo sono selezionabili separatamente; nella versione definitiva il soggetto del profilo è incluso automaticamente nei confronti. Le classifiche generali dipendono dai filtri temporali e di sessione, non dai soggetti selezionati per il confronto.

*Tabella 5.1 – Indicatori dei piloti.*

| KPI piloti | Definizione |
|---|---|
| Punti totali | Somma dei punti nelle sessioni selezionate |
| Vittorie GP | Conteggio delle prime posizioni nei GP |
| Podi GP | Conteggio delle posizioni 1, 2 e 3 nei GP |
| Pole position GP | Conteggio dell'attributo polePosition nei GP |
| Posizione media GP | Media delle sole posizioni numeriche nei GP |
| Ritiri GP | Conteggio dei risultati con positionText = DNF nei GP |

*Tabella 5.2 – Indicatori delle scuderie.*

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

### 5.2 Interpretazione delle formule

Sia R l'insieme dei risultati del soggetto nel periodo e nelle sessioni selezionate, e G il sottoinsieme dei risultati GP. Il punteggio è P = Σ p(r), con p(r) uguale a zero quando il punto è mancante. Il numero di vittorie è la somma degli indicatori della condizione positionNumber = 1 su G; il numero di podi è la somma delle condizioni 1 ≤ positionNumber ≤ 3. La pole è il conteggio dei valori booleani veri e il ritiro il conteggio dello stato DNF. Questi conteggi non identificano le ragioni sportive delle prestazioni, ma sintetizzano gli eventi registrati.

La posizione media è M = Σ pos(r) / n, dove n conta soltanto i risultati GP con posizione numerica. Una media più bassa indica un piazzamento medio migliore, ma non considera direttamente la frequenza dei ritiri; per questo è interpretata insieme al KPI DNF. Una scuderia può ottenere due podi nello stesso GP: il conteggio riguarda i risultati individuali e non il numero di weekend con almeno un podio. La posizione in classifica è 1 più il numero di soggetti con punti strettamente superiori. La classifica è pertanto competitiva e non implementa gli spareggi FIA.

Il contributo di un pilota a una scuderia è C = 100 × P(pilota, scuderia) / P(scuderia). Il denominatore comprende soltanto i punti della squadra nel periodo selezionato. Se è zero, il rapporto non è definito. Per esempio, Norris apporta 374 dei 666 punti McLaren, pari al 56,16%, mentre Piastri apporta 292 punti, pari al 43,84%. La somma dei contributi torna al totale della squadra. I sette punti di Bearman sono invece distribuiti tra Ferrari (6) e Haas (1).

La cumulata C(t) = Σ P(s), estesa alle sessioni s fino a t, riparte da zero nel periodo selezionato e ordina la Sprint prima del GP nello stesso round. Il codice costruisce una griglia soggetti × sessioni, attribuendo zero punti aggiunti quando un soggetto non partecipa. Questo zero ha significato contabile e non introduce un risultato sportivo inesistente. La distribuzione GP/Sprint separa le somme per tipologia di sessione; un confronto tra valori assoluti non misura la prestazione media per evento, perché i GP sono più numerosi delle Sprint.

### 5.3 Verifica preventiva

Il verificatore `verifica_kpi.py` è basato sulla libreria standard Python e calcola i riferimenti senza usare il modulo Pandas della dashboard. Le classifiche stagionali F1DB costituiscono un secondo controllo di coerenza interna. Le definizioni sono state poi comunicate al modello prima di richiedere le correzioni della dashboard; la correttezza degli indicatori non viene dedotta dalla loro semplice visualizzazione.

## 6. Sviluppo della dashboard mediante Prompt Engineering

### 6.1 Architettura e responsabilità dei moduli

L'ambiente locale utilizzato comprende Python 3.12.10, Pandas 3.1.2, Streamlit 1.68.0 e Plotly 7.2.0, con VS Code e Git. I quattro moduli definitivi sono:

*Tabella 6.1 – Moduli applicativi.*

| Modulo | Responsabilità |
|---|---|
| app.py | Avvio, navigazione, filtri globali e indicatori generali |
| gestione_dati.py | Caricamento, relazioni, filtri, aggregazioni e classifiche |
| dashboard_piloti.py | Profili, grafici e funzioni grafiche condivise |
| dashboard_scuderie.py | Profili delle scuderie, confronti e contributi individuali |

La versione attuale DASH-05c mantiene la struttura introdotta da DASH-05 e suddivide l’applicazione nelle sezioni Profilo individuale, Classifica generale e Confronti multipli, selezionabili mediante un controllo segmentato di Streamlit. Viene eseguito soltanto il codice della sezione attiva. Il selettore dei soggetti aggiuntivi compare esclusivamente nei confronti; la classifica non mostra selettori individuali. La barra laterale utilizza pulsanti per dashboard e sessioni, due menu per delimitare l’intervallo dei round e un comando di ripristino dei filtri. I quattro indicatori generali mostrano weekend, piloti, scuderie e punti del periodo filtrato. Il numero di weekend è distinto dal numero di sessioni. Le tabelle presentano interi senza decimali superflui, medie e percentuali a due decimali, trattini per i dati non disponibili e motivi di ritiro tradotti. Le trasformazioni sono limitate alle copie destinate alla visualizzazione.

La dashboard piloti presenta i sei KPI individuali, la classifica, i punti cumulativi, la distribuzione GP/Sprint e il confronto tra partenza e arrivo. La dashboard scuderie presenta i sei KPI collettivi, la classifica, le visualizzazioni comparative e il contributo dei singoli piloti. I profili integrano immagini, bandiere e colori delle scuderie; per un pilota multi-scuderia il colore può essere neutro.

DASH-05b dispone il nome e il logo di ogni scuderia in un unico blocco centrato rispetto alla monoposto, elimina la descrizione ridondante del profilo pilota e uniforma la formattazione dei tooltip Plotly. I punti sono mostrati come interi, le percentuali con due decimali e il simbolo %, e le percentuali non disponibili come N/D. La formattazione non modifica i valori analitici originali.

L'applicazione si avvia dalla cartella principale tramite:

```powershell
python -m streamlit run parte_a_dashboard/app.py
```



### 6.2 Iterazioni sperimentali

Sono stati condotti otto esperimenti di generazione e revisione del codice, utilizzando GPT-6 Medium per le richieste testuali fino a DASH-05b (configurazione di DASH-05c non verificata separatamente). I prompt originali, le risposte e le valutazioni sono archiviati in `prompt/parte_a/`.

**DASH-01 – Richiesta iniziale senza esempi di soluzione.** Una richiesta generale ha prodotto un'applicazione eseguibile, con classifiche e aggregazioni principali corrette. Mancavano però filtri per tipologia di sessione, alcuni KPI, la gestione completa delle parità e alcuni grafici richiesti. La soluzione iniziale è stata utilizzata come riferimento per individuare le informazioni da specificare.

**DASH-02 – Contestualizzazione.** Sono stati forniti i CSV e requisiti espliciti su schema, formule, sessioni, valori mancanti, filtri, grafici, dipendenze e struttura del codice. Il modello ha prodotto quattro moduli e una soluzione più completa, predisposta per gli assets locali. I test nel browser hanno confermato il funzionamento generale; la disposizione grafica necessitava ancora di miglioramenti.

**DASH-03 – Feedback iterativo.** Gli screenshot della versione precedente hanno consentito di formulare richieste più precise sulla disposizione dei contenuti. Sono state introdotte tre schede per dashboard, quattro indicatori generali dinamici, profili integrati, nazionalità in italiano, bandiere e colori dinamici. Sono emerse due criticità di usabilità: il soggetto del profilo non era incluso automaticamente nei confronti e il colore GP si confondeva con quello Ferrari.

**DASH-03b – Correzione mirata.** Il prompt ha richiesto la sola correzione di questi due aspetti, conservando il resto del programma. Il modello ha dichiarato di aver modificato due funzioni condivise in `dashboard_piloti.py`. La verifica locale ha confermato il comportamento corretto. La nuova palette distingue GP (viola `#A78BFA`) e Sprint (ambra `#FBBF24`). Il codice intermedio non è stato conservato come versione autonoma.

**DASH-04 – Ottimizzazione grafica.** Dopo l'inserimento dei 64 assets, gli screenshot hanno evidenziato riquadri delle immagini troppo piccoli e una disposizione sbilanciata dei sei KPI. Il prompt ha richiesto ritratti, loghi e monoposto più visibili e una griglia adattiva, senza modificare le funzionalità analitiche. La versione è stata verificata localmente, archiviata in DASH-04 e integrata nella cartella principale come prima versione completa. DASH-03 era stata inizialmente sovrascritta durante le revisioni; il recupero della versione originale è stato effettuato a partire dallo ZIP conservato.

**DASH-05 – Feedback basato sull’utilizzo e ottimizzazione dell’usabilità.** L’utilizzo di DASH-04 ha evidenziato valori mancanti visualizzati come `None`, decimali superflui, motivi di ritiro in inglese, caselle booleane per le pole position e controlli mostrati anche nelle sezioni in cui non erano necessari. Una prima prototipazione è stata svolta nella chat di progetto; successivamente è stato formulato un prompt ufficiale nella chat sperimentale, con GPT-6 Medium, allegando la base DASH-04 e gli screenshot. La richiesta specificava i 19 motivi di ritiro e le relative traduzioni, i formati numerici, la rappresentazione delle pole con la scritta POLE in viola, la navigazione mediante pulsanti, i menu dei round con il nome del Gran Premio e il ripristino dei filtri. L’output comprende tre moduli Python aggiornati. La separazione delle chiavi permanenti dello stato dai widget consente di mantenere il soggetto di riferimento e le selezioni aggiuntive passando da una sezione all’altra. Il rendering condizionale sostituisce le precedenti schede e mostra soltanto i controlli pertinenti. Il collaudo locale è stato confermato dall’operatore; DASH-05 è stata archiviata separatamente e integrata nel progetto principale il 9 dicembre 2026. Non sono state introdotte nuove formule o dipendenze.

**DASH-05b – Rifiniture grafiche finali.** L'11 dicembre 2026 è stato formulato un ulteriore prompt correttivo, fornendo i tre moduli dell'interfaccia DASH-05 e gli screenshot delle criticità. I quattro requisiti riguardavano la centratura del nome della scuderia sopra il logo, l'eliminazione della descrizione ridondante, la formattazione dei tooltip e la sostituzione dello stemma monocromatico Ferrari. Il modello ha restituito tre moduli Python aggiornati, soddisfacendo i primi tre requisiti. Non è riuscito a reperire un file originale verificabile dello stemma Ferrari e ha dichiarato esplicitamente tale limite. Il quarto requisito è stato completato mediante ricerca assistita separata e conversione locale del logo reperito. Il collaudo dell'operatore ha confermato le correzioni; la versione è stata integrata nella cartella principale. Il confronto Git dei tre moduli principali evidenzia 33 righe aggiunte e 15 rimosse rispetto a DASH-05.

**DASH-05c – Revisione grafica incrementale.** Durante la revisione accademica sono state osservate etichette numeriche assenti nelle barre dei confronti e della distribuzione GP/Sprint, e marcatori difficili da distinguere quando due piloti condividono il colore della scuderia. Il prompt ha richiesto tre interventi circoscritti: valori sulle barre dei confronti, valori sulle barre delle sessioni e simboli distintivi nel grafico partenza-arrivo. Il modello ha restituito un unico modulo, `dashboard_piloti.py`, intervenendo sulla funzione `confronti()` condivisa con le scuderie. Le etichette utilizzano `texttemplate`, `textposition='outside'` e `cliponaxis=False`; la posizione media usa due decimali. Sono stati definiti 24 simboli di marker, assegnati alle tracce presenti. Il collaudo ha mostrato cerchi e quadrati per Verstappen e Pérez, entrambi blu. Non è stato necessario modificare il modulo analitico o le dipendenze. I tre requisiti specifici sono soddisfatti nelle schermate esaminate.

![Figura 6.1 – Prima versione della dashboard, DASH-01.](prompt/parte_a/DASH-01/dashboard_piloti.png)

*Figura 6.1 – Prima versione della dashboard, DASH-01.*

La schermata storica mostra il primo risultato eseguibile: un unico cursore temporale, le due sezioni, una classifica a barre e il selettore dei piloti. Non mostra ancora un filtro per tipologia di sessione né il profilo grafico sviluppato in seguito. Il confronto con la figura 7.1 chiarisce la differenza tra la generazione iniziale e le successive richieste orientate alla fruibilità. La figura è un reperto dell’esperimento, non la versione consegnata.

### 6.3 Analisi delle istruzioni rappresentative

**Estratto originale DASH-02:**

> Agisci come uno sviluppatore Python esperto di Data Science e visualizzazione interattiva dei dati.

Il ruolo è accompagnato da un obiettivo esplicito, un ambiente software e vincoli di semplicità. Il prompt specifica le regole di calcolo, la struttura dei file, gli indicatori, i filtri e i grafici. La risposta precedente aveva già dimostrato che una richiesta generica poteva produrre codice eseguibile; il nuovo prompt riduce l’ambiguità sulle funzionalità mancanti. La definizione del ruolo non viene considerata isolatamente responsabile del miglioramento, poiché nello stesso esperimento sono stati aggiunti numerosi requisiti. La sezione «Regole di elaborazione» del prompt precisa anche:

> I punti mancanti devono essere considerati zero esclusivamente durante le aggregazioni.

> Non sostituire indiscriminatamente gli altri valori mancanti con zero.

Queste due istruzioni traducono direttamente un esito dell’analisi esplorativa in un requisito del codice. Il formato di output richiesto e i file da produrre sono specificati nel prompt integrale.

**Estratto originale DASH-03:**

> Gli screenshot allegati mostrano l'interfaccia realmente ottenuta.

L’uso delle schermate reali rende concreto il feedback: non si chiede semplicemente un’interfaccia più bella, ma una disposizione che risponda ai problemi osservati. DASH-03b circoscrive ulteriormente la correzione alla selezione automatica e ai colori. In DASH-05 il problema è invece l’usabilità durante la navigazione: le istruzioni sui controlli contestuali e la gestione dello stato portano a modifiche della presentazione, non delle formule.

**Estratto originale DASH-05b:**

> L'obiettivo è perfezionare la presentazione grafica dell'applicazione senza alterare le funzionalità analitiche precedentemente validate.

La richiesta stabilisce un vincolo negativo fondamentale: non alterare le funzionalità già validate. Il fallimento del recupero dello stemma Ferrari dimostra che un requisito chiaro non garantisce la disponibilità di una risorsa esterna. Il risultato viene registrato separatamente dal completamento umano. Per DASH-05c il prompt inviato e l’output sono stati salvati dal gruppo nel worktree; il pacchetto di audit precede l’esperimento, quindi la presente relazione riassume la richiesta sulla base della conversazione e del codice effettivamente ricevuto, senza presentare il riepilogo come una trascrizione del file locale.

### 6.4 Generazione e selezione delle immagini

La versione completa integra 64 immagini: 20 bandiere, 10 loghi, 10 rappresentazioni delle monoposto e 24 ritratti. Le bandiere sono state scaricate da Flagpedia [4], mentre i loghi iniziali provengono dall'archivio SportsDataverse SDV Assets [5], che indica Formula1.com come fonte originale. Gli SVG dei loghi sono stati verificati tramite SHA-256 e convertiti in PNG quadrati trasparenti con resvg-py e Pillow.

In DASH-05b il logo monocromatico Ferrari è stato sostituito con lo scudetto a colori reperito da Brandlogos [9], identificato dalla fonte come variante 2018–2024. L'operatore ha utilizzato la procedura di conversione SVG-PNG con resvg-py e Pillow, prevista per ottenere un'immagine RGBA di 400 × 400 pixel con proporzioni conservate e sfondo trasparente. Il nuovo stemma è documentato nello screenshot del profilo di Leclerc conservato in DASH-05b ed è visibile anche nel profilo Bearman (figura 7.2). La provenienza non equivale a una licenza di redistribuzione né a una certificazione ufficiale del file. La sostituzione non aumenta il numero degli assets e non richiede modifiche al caricamento delle immagini.

Inizialmente sono state acquisite 34 immagini di piloti e monoposto dal repository `formula1-datasets` [6]. Il download è stato verificato tramite dimensione, hash Git Blob e validazione del formato PNG. L'analisi ha mostrato che gli originali erano opachi; immagini campione presentavano inoltre sfondi e scritte promozionali. È stato quindi deciso di sperimentare la generazione di immagini sintetiche per ottenere uno stile coordinato.

**IMG-01 – Monoposto.** La prima generazione ha fornito un esempio da valutare. Il feedback ha precisato la vista laterale, l'orientamento con retrotreno a sinistra e muso a destra, lo sfondo sfumato nei colori della livrea e l'assenza desiderata del numero del pilota. La generazione multipla ha inizialmente prodotto diverse varianti della Ferrari anziché le diverse scuderie. La soluzione adottata è stata una griglia di dieci vetture, separata in PNG individuali e rinominata con gli identificativi F1DB.

**IMG-02 – Piloti.** Il ritratto di Max Verstappen ha costituito un riferimento stilistico, seguito da quello di Charles Leclerc. Le generazioni multiple hanno prodotto ripetizioni, somiglianze non sempre convincenti e associazioni errate, tra cui una duplicazione di Colapinto segnalata dall'operatore. Il feedback ha richiesto la correzione dei soggetti e l'inserimento dei loghi sullo sfondo. La raccolta selezionata comprende 24 ritratti, mantenendo le versioni individuali approvate di Verstappen e Leclerc e separando gli altri dalla griglia. Per Bearman è stata prevista la tuta Ferrari, pur avendo gareggiato anche per Haas.

I ritratti e le rappresentazioni delle monoposto sono immagini illustrative generate dall'IA, non fotografie ufficiali; bandiere e loghi sono invece materiali acquisiti da fonti esterne. L'approvazione estetica non certifica la fedeltà dei volti, delle livree, dei numeri o degli sponsor. I ritagli hanno risoluzioni e proporzioni differenti. Gli assets non intervengono nei calcoli e l'applicazione dispone di segnaposto quando mancano. Inizialmente i loghi, le immagini sintetiche contenenti marchi e gli screenshot erano esclusi dal versionamento. L'11 dicembre 2026 si è deciso di includere i 64 assets finali e gli screenshot sperimentali nel repository per favorire la riproducibilità del progetto universitario. Gli originali utilizzati come riferimento non sono inclusi. I diritti di redistribuzione di alcuni materiali rimangono non accertati. Le fonti dei materiali acquisiti e le valutazioni delle generazioni sono documentate nelle rispettive cartelle.

## 7. Risultati, utilizzo e validazione

### 7.1 Analisi individuale e multisoggetto

La barra laterale controlla l'intervallo dei round e il tipo di sessione. La parte superiore riporta quattro indicatori generali (weekend, piloti, scuderie e punti). La selezione del profilo non altera la classifica generale; il confronto multiplo consente invece di selezionare un soggetto di riferimento e aggiungere altri soggetti. Le schermate di profilo e classifica provengono dal collaudo DASH-05b; queste funzioni non sono state modificate da DASH-05c. Le visualizzazioni dei confronti sono invece documentate con schermate effettive DASH-05c.

![Figura 7.1 – Profilo Verstappen e filtri globali (DASH-05b, ritaglio).](relazione/figure/profilo_verstappen_ritaglio.png)

*Figura 7.1 – Profilo Verstappen e filtri globali (DASH-05b, ritaglio).*

Con tutti i 24 round e le due sessioni selezionate, il profilo mostra 437 punti, 9 vittorie, 14 podi, 8 pole, 2,96 di posizione media e un DNF. Il totale dei punti include entrambe le sessioni, mentre gli altri indicatori si riferiscono ai GP. La barra laterale esplicita l’intervallo e permette di ripristinare i filtri.

![Figura 7.2 – Profilo di Oliver Bearman, Ferrari e Haas (DASH-05b).](risultati/screenshot_revisione/02_profilo_bearman.png)

*Figura 7.2 – Profilo di Oliver Bearman, Ferrari e Haas (DASH-05b).*

Il profilo visualizza entrambe le scuderie rappresentate nella stagione. I 7 punti non sono attribuiti arbitrariamente a una sola squadra: la chiave esterna constructorId del singolo risultato consente di ricostruire 6 punti Ferrari e 1 Haas. È una verifica applicativa della scelta concettuale illustrata nel capitolo 4.

![Figura 7.3 – Profilo McLaren e contributi individuali (DASH-05b).](risultati/screenshot_revisione/06_profilo_mclaren.png)

*Figura 7.3 – Profilo McLaren e contributi individuali (DASH-05b).*

La McLaren totalizza 666 punti, 6 vittorie GP, 21 podi individuali, 8 pole e nessun DNF. Le due schede dei piloti mostrano l’incidenza relativa sul totale: Norris 56,16% e Piastri 43,84%. La tabella e il grafico permettono di leggere sia il valore assoluto sia il contributo relativo.

![Figura 7.4 – Classifica generale delle scuderie (DASH-05b).](risultati/screenshot_revisione/07_classifica_scuderie.png)

*Figura 7.4 – Classifica generale delle scuderie (DASH-05b).*

McLaren precede Ferrari di 14 punti e Red Bull di 77. Il grafico a barre orizzontali rende evidente la graduatoria per punti, mentre la tabella permette di confrontare vittorie, podi, pole e ritiri. Ferrari ha più podi individuali di McLaren (22 contro 21) pur totalizzando meno punti: i due indicatori descrivono aspetti differenti.

### 7.2 Confronti multipli e andamento delle prestazioni


![Figura 7.5 – Confronto piloti, cumulata e ripartizione GP/Sprint (DASH-05c).](prompt/parte_a/DASH-05c/01_confronto_piloti.png)

*Figura 7.5 – Confronto piloti, cumulata e ripartizione GP/Sprint (DASH-05c).*

Le barre mostrano 437, 374 e 356 punti per Verstappen, Norris e Leclerc. La cumulata consente di leggere la progressione nel calendario; le linee sono distinte anche dal tratteggio. La distribuzione per sessione rende visibile il contributo GP (399, 344 e 327 punti) e Sprint (38, 30 e 29 punti). I colori viola e ambra identificano le sessioni, non le scuderie. Le etichette introdotte nell’ultima iterazione permettono la lettura dei dati senza tooltip.

![Figura 7.6 – Distribuzione delle sessioni e partenza-arrivo Red Bull (DASH-05c).](prompt/parte_a/DASH-05c/02_marcatori_red_bull.png)

*Figura 7.6 – Distribuzione delle sessioni e partenza-arrivo Red Bull (DASH-05c).*

Nel grafico a dispersione ciascun punto rappresenta un risultato GP con partenza e arrivo numerici. La diagonale indica posizione invariata; con l’asse verticale invertito, un punto sopra la diagonale corrisponde a un miglioramento del piazzamento. I marcatori circolari e quadrati distinguono Verstappen e Pérez, che condividono lo stesso colore. Le coincidenze di coordinate possono comunque generare sovrapposizioni e non consentono di ricavare direttamente il numero di eventi dalla sola immagine.

![Figura 7.7 – Confronto tra McLaren, Ferrari e Red Bull (DASH-05c).](prompt/parte_a/DASH-05c/04_grafici_scuderie.png)

*Figura 7.7 – Confronto tra McLaren, Ferrari e Red Bull (DASH-05c).*

La McLaren e la Ferrari terminano relativamente vicine: entrambe ottengono 57 punti Sprint, mentre la differenza di 14 punti deriva dai GP (609 contro 595). Red Bull ottiene 537 punti GP e 52 Sprint. La cumulata consente di osservare l’evoluzione dei distacchi, senza attribuirne automaticamente la causa a specifiche scelte strategiche.

### 7.3 Verifica dei risultati

La verifica indipendente è stata eseguita tramite `verifica_kpi.py`, utilizzando una diversa implementazione rispetto al codice delle dashboard. Il riferimento completo è conservato in `risultati/kpi_riferimento.txt`.

*Tabella 7.1 – Totali di controllo.*

| Indicatore | Risultato |
|---|---:|
| Punti GP | 2443 |
| Punti Sprint | 216 |
| Punti totali | 2659 |
| Vittorie GP | 24 |
| Podi GP | 72 |
| Pole position GP | 24 |
| DNF GP | 43 |

*Tabella 7.2 – Risultati di alcuni piloti.*

| Pilota | Punti | Vittorie GP | Podi GP | Pole GP | Posizione media GP | DNF GP |
|---|---:|---:|---:|---:|---:|---:|
| Max Verstappen | 437 | 9 | 14 | 8 | 2,9565 | 1 |
| Lando Norris | 374 | 4 | 13 | 8 | 4,2917 | 0 |
| Charles Leclerc | 356 | 3 | 13 | 3 | 3,9130 | 1 |
| Carlos Sainz Jr. | 290 | 2 | 9 | 1 | 4,7143 | 2 |

*Tabella 7.3 – Risultati delle prime tre scuderie.*

| Scuderia | Punti | Vittorie GP | Podi GP | Pole GP | DNF GP |
|---|---:|---:|---:|---:|---:|
| McLaren | 666 | 6 | 21 | 8 | 0 |
| Ferrari | 652 | 5 | 22 | 4 | 3 |
| Red Bull | 589 | 9 | 18 | 8 | 5 |

Per McLaren, i 374 punti di Norris e i 292 di Piastri corrispondono rispettivamente al 56,16% e al 43,84% del totale. Il caso Bearman verifica la corretta attribuzione alla scuderia rappresentata: 6 punti Ferrari e 1 Haas, per 7 punti complessivi.

La verifica locale ha incluso il comportamento dei filtri, i confronti multipli, la gestione dei soggetti multi-scuderia, le percentuali non disponibili e la resa grafica. L'operatore ha confermato il superamento dei test finali. Dopo l'integrazione nel progetto principale, il confronto SHA-256 ha restituito quattro corrispondenze su quattro tra i moduli copiati e la versione DASH-04. Sono stati verificati anche la presenza dei 64 assets, la compilazione dei moduli, la compatibilità delle dipendenze tramite `pip check`, l'esecuzione dello script indipendente e l'avvio di Streamlit. I quattro hash confrontati attestano l'identità delle copie, non da soli l'assenza di regressioni rispetto alle versioni precedenti.

Per DASH-05 è stato effettuato un ulteriore collaudo locale delle tabelle, della navigazione, della persistenza delle selezioni e dei filtri. Dopo l’integrazione dei tre moduli aggiornati nella cartella principale, il 9 dicembre 2026 la compilazione non ha restituito errori, `pip check` ha riportato l’assenza di dipendenze incompatibili e `verifica_kpi.py` ha restituito gli stessi valori di riferimento per i 24 piloti, le 10 scuderie, i contributi e i tre casi di filtro. Questo ultimo script verifica i dati e i risultati attesi in modo indipendente, non direttamente l’interfaccia: per quest’ultima si fa riferimento al collaudo locale e agli screenshot. Il confronto degli hash relativo a DASH-04 non viene attribuito a DASH-05.

Dopo l'integrazione di DASH-05b, l'11 dicembre 2026 sono stati ripetuti la compilazione Python, `pip check` e `verifica_kpi.py`. Il controllo delle dipendenze non ha rilevato incompatibilità e il verificatore ha restituito gli stessi risultati di riferimento dei 24 piloti e delle 10 scuderie, inclusi i contributi e i tre casi di filtro. L'operatore ha confermato il collaudo delle correzioni grafiche e dei tooltip. Gli screenshot mostrano il nuovo allineamento, le barre dei contributi e lo stemma Ferrari a colori; il tooltip aperto non è visibile negli screenshot ricevuti. La sua corretta formattazione si basa pertanto sulla conferma dell'operatore, non sulla sola evidenza fotografica.

Durante la revisione l'archivio del commit 8d5ccad è stato estratto e verificato; il modulo analitico restituisce 599 record e 2.659 punti. Sono stati ripetuti i controlli dei sei scenari riportati nella tabella seguente. Nell’ambiente di audit (Pandas 2.2.3) sono stati confrontati direttamente i sei indicatori di 162 gruppi pilota/scuderia con un ricalcolo separato sui CSV mediante la libreria standard: tutti i 972 confronti sono risultati coerenti, includendo i valori non disponibili. I quattro CSV operativi coincidono con le 24 copie storiche confrontate. Dopo l'integrazione di DASH-05c, il terminale del gruppo mostra compilazione senza errori, `pip check` positivo e valori del verificatore indipendente invariati. Il diff rispetto a 8d5ccad non mostra modifiche nei dati, in `gestione_dati.py` o in `requirements.txt`; il diff del codice riguarda soltanto `confronti()`.

*Tabella 7.4 – Scenari di verifica della revisione.*

| Scenario | Record | Punti |
|---|---:|---:|
| Intera stagione | 599 | 2659 |
| Round 1 | 20 | 102 |
| Round 1–6 | 159 | 683 |
| Solo GP | 479 | 2443 |
| Solo Sprint | 120 | 216 |
| Solo Sprint, round 3 | 0 | 0 |

Il modello ha dichiarato 72 grafici verificati e serializzati per DASH-05c con Pandas 2.2.3, Plotly 6.5.2 e una simulazione di Streamlit. Questi controlli dichiarati non equivalgono a test indipendenti in browser. Le quattro schermate del collaudo locale attestano il rendering nei casi osservati; non dimostrano l'assenza di sovrapposizioni delle etichette in tutte le configurazioni, né la resa della posizione media in tutti i casi. La funzionalità dei filtri si fonda sui controlli precedenti, sui test numerici e sul collaudo confermato dall'operatore.

## 8. Valutazione critica e conclusioni

### 8.1 Rubrica delle dashboard

Per confrontare le dashboard sono stati stabiliti dieci criteri qualitativi.

*Tabella 8.1 – Criteri V1–V10.*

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

*Tabella 8.2 – Esiti della rubrica generale.*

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

*Tabella 8.3 – Requisiti specifici DASH-05b.*

| Requisito | Output del modello | Versione integrata |
|---|---|---|
| Allineamento nome-logo-monoposto | S | S |
| Eliminazione della descrizione | S | S |
| Formattazione dei tooltip | S | S |
| Logo Ferrari a colori | N | S |

L'output soddisfa tre requisiti su quattro; la versione integrata ne soddisfa quattro grazie alla ricerca assistita e all'intervento dell'operatore. Questi conteggi qualitativi non costituiscono una misura statistica di accuratezza. Il modello dichiara inoltre la compilazione dei tre moduli, la serializzazione di 28 grafici Plotly e prove del layout HTML/CSS isolato in Chromium a cinque larghezze (320, 480, 750, 1100 e 1600 px). Non dichiara un collaudo completo di Streamlit nel browser: le prove dell'interfaccia reale sono state effettuate successivamente dall'operatore.
![Figura 8.1 – Valutazione qualitativa delle dashboard fino a DASH-05b.](relazione/figure/valutazione_dashboard.png)

*Figura 8.1 – Valutazione qualitativa delle dashboard fino a DASH-05b.*

La serie rappresenta il numero di criteri generali giudicati soddisfatti, parziali o non soddisfatti. L’asterisco indica DASH-05b dopo l’intervento umano. DASH-05c non è incluso nella serie perché è stato valutato con tre requisiti grafici specifici e non con una nuova applicazione integrale della rubrica V1–V10. I tre requisiti risultano soddisfatti nei casi osservati.

*Tabella 8.4 – Esiti dei raffinamenti mirati.*

| Esperimento correttivo | Requisiti specifici | Output generativo | Esito dopo supervisione |
|---|---:|---:|---:|
| DASH-05b | 4 | 3 | 4 |
| DASH-05c | 3 | 3 | 3 |

La tabella non confronta percentuali di accuratezza. I requisiti sono diversi e la versione DASH-05c parte da una soluzione già funzionante. La correzione grafica è stata approvata sulla base delle schermate effettivamente esaminate.

### 8.2 Limiti, decisioni e riproducibilità

Gli esperimenti hanno evidenziato la necessità di distinguere una risposta plausibile da un risultato verificato. Gli attributi ipotetici dello schema iniziale, la mancata distinzione GP/Sprint, le funzionalità omesse e le immagini duplicate sono esempi concreti di output non pienamente aderenti alle richieste. Non tutti questi casi costituiscono allucinazioni in senso stretto: alcuni sono omissioni o problemi di usabilità.

L'operatore ha svolto un ruolo human-in-the-loop, controllando le risposte rispetto ai CSV, definendo i criteri di valutazione, eseguendo le applicazioni e indicando le correzioni. Il reperimento separato dello stemma Ferrari in DASH-05b rappresenta un ulteriore esempio di supervisione: il requisito non soddisfatto dall'output sperimentale è stato completato senza attribuirne il successo al prompt originale. Non è stato modificato l'addestramento del modello. Gli esperimenti sono stati svolti con richieste sequenziali, senza ripetizioni sistematiche o gruppi di controllo, e la valutazione dipende dalle rubriche progettuali adottate.

La riproducibilità numerica è favorita dai CSV elaborati, dagli script di controllo, dalle dipendenze dichiarate e dai prompt conservati. La riproduzione esatta degli output generativi non è garantita, e non è disponibile una copia autonoma del codice intermedio DASH-03b. I dati sono limitati alla stagione 2024 e la verifica delle classifiche usa la stessa fonte F1DB. Le immagini restano illustrative, con diritti di redistribuzione non definitivamente accertati. In DASH-05 alcune colonne numeriche contenenti valori mancanti sono convertite in testo nella copia di visualizzazione per mostrare i trattini; l’ordinamento interattivo di tali colonne può quindi essere lessicografico. Non sono state misurate quantitativamente le prestazioni dell’interfaccia dopo il passaggio al rendering condizionale.

La revisione accademica conserva le versioni sperimentali, comprese le copie dei CSV e degli assets, perché documentano l'evoluzione dei risultati. I nuovi diagrammi sono conservati accanto agli originali. La revisione avviene in un worktree separato per non interferire con le modifiche degli altri progetti e con la Parte B. Non si presume che la duplicazione dei file all'interno degli snapshot sia inutile: ogni versione può servire alla ricostruzione dell'esperimento. L'esatto contenuto dei file locali non versionati non è stato ancora inventariato.

### 8.3 Conclusioni

Il lavoro ha prodotto un modello dati coerente con i quattro CSV operativi e due dashboard interattive, sviluppate attraverso undici esperimenti testuali e due percorsi di generazione grafica. I dati e le formule sono rimasti invariati durante la revisione finale; le ultime modifiche riguardano la leggibilità delle visualizzazioni. La generazione iniziale ha fornito una base di implementazione, ma ha richiesto correzioni quando mancavano informazioni sul dominio, quando i requisiti erano incompleti o quando l'interfaccia non rispondeva alle esigenze dell'utente. Non sono state effettuate misure sistematiche del risparmio di tempo o della prestazione del modello.

Il contributo umano è essenziale in tutte le fasi: scelta del dataset, delimitazione del problema, definizione delle formule, verifica delle chiavi, controllo degli output, formulazione del feedback e collaudo. Il caso dello stemma Ferrari mostra concretamente come un requisito non soddisfatto possa essere completato senza attribuire al prompt un successo che non ha prodotto. Il risultato finale costituisce una dimostrazione circoscritta dell'utilità della Generative AI nello sviluppo assistito, non una prova generale della superiorità di una tecnica di prompting. La Parte A è pronta per la successiva integrazione con il simulatore, subordinatamente al controllo della consegna dettagliata del docente e all'integrazione comune.

## 9. Bibliografia e sitografia

[1] Università Politecnica delle Marche, Corso di Data Science, `Consegna-progetti.txt`, istruzioni generali per l'esame. Annuncio Learn specifico non consultato.

[2] Università Politecnica delle Marche, Corso di Data Science, Parte 17 – La Generative AI, materiale didattico, pp. 2–4, 11–13, 32–54, 91–107 (numerazione delle pagine PDF).

[3] F1DB, Open Source Formula 1 Database, https://github.com/f1db/f1db — acquisizione del 6 dicembre 2026, provenienza e hash in `dati/FONTE_DATI.md`.

[4] Flagpedia, https://flagpedia.net/download — bandiere.

[5] SportsDataverse SDV Assets, https://github.com/sportsdataverse/sdv-assets — loghi iniziali e riferimenti originali in `assets/FONTI_LOGHI.md`.

[6] toUpperCase78, Formula 1 Datasets, https://github.com/toUpperCase78/formula1-datasets — immagini originali esaminate prima della generazione sintetica.

[7] Pandas, https://pandas.pydata.org/; Streamlit, https://streamlit.io/; Plotly, https://plotly.com/python/ — librerie del progetto.

[8] Registro sperimentale interno, `prompt/REGISTRO_PROMPT_A.md`, `prompt/parte_a/`, `DOCUMENTAZIONE.md`; archivio di audit del commit `8d5ccad` e collaudo locale DASH-05c dell'11 dicembre 2026. Riferimento tipografico: relazione Progetto 1 al commit `1be58a8`.

[9] Brandlogos, Scuderia Ferrari Logo (2018–2024), https://brandlogos.net/scuderia-ferrari-logo-105500.html — stemma a colori, diritti di redistribuzione non accertati.

### 9.1 Riferimenti agli artefatti sperimentali

I prompt integrali e le risposte sono archiviati in `prompt/parte_a/ER-01`, `ER-02`, `ER-03`, `DASH-01`, `DASH-02`, `DASH-03`, `DASH-03b`, `DASH-04`, `DASH-05`, `DASH-05b`, `DASH-05c`. I file `valutazione.md` disponibili documentano i criteri e i collaudi; per la generazione delle immagini sono conservati i riepiloghi `IMG-01_MONOPOSTO/valutazione.md` e `IMG-02_PILOTI/valutazione.md`, non tutte le richieste integrali. Gli schemi originali restano in `risultati/schema_er/`; gli schemi accademici hanno suffisso `_accademico`. I nuovi screenshot sono conservati in `risultati/screenshot_revisione/` e `prompt/parte_a/DASH-05c/`. Il materiale storico non deve essere sostituito retroattivamente.

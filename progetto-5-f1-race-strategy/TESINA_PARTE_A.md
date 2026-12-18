# F1 Race Strategy & Performance Analyzer

**Progetto 5 – Prompt Engineering | Relazione di Persona A**

Università Politecnica delle Marche — Corso di Data Science

**Generazione diretta di dashboard della Formula 1, stagione 2024**  
Revisione del 18 dicembre 2026

## 1. Introduzione e obiettivi

La Formula 1 costituisce un dominio adatto alla rappresentazione di prestazioni sportive, classifiche, partecipanti e calendario. Il progetto applica il Prompt Engineering a due casi d'uso: la generazione di dashboard per la Parte A e lo sviluppo di un software con interfaccia grafica per la Parte B. La presente relazione riguarda esclusivamente la Parte A.

L'annuncio specifico del Dott. Christopher Buratti su Learn [1, 10] richiede immagini di dashboard a partire da un diagramma E-R semplice con attributi e chiavi, una dashboard per ogni entità, e una valutazione iterativa di punti di forza e debolezze. Di conseguenza il risultato principale di questa revisione è costituito da quattro immagini statiche per PILOTA, SCUDERIA, GARA e RISULTATO. Il codice non è necessario per produrre tale output. Nella cronologia del progetto erano già state sviluppate due dashboard interattive in Streamlit (DASH-05c) e asset illustrativi tramite IA. Questi risultati sono conservati come approfondimento complementare, non come sostituti del requisito relativo alle immagini. Il simulatore appartiene alla Parte B separata.

L'obiettivo è valutare criticamente in che misura richieste progressivamente più contestualizzate guidino il modello verso rappresentazioni visive coerenti con il dominio, con lo schema dei dati e con gli indicatori verificabili.

## 2. Generative AI e metodologia

### 2.1 Inquadramento

I modelli di Generative AI producono testo, codice e immagini a partire da istruzioni e contesto. I modelli linguistici possono interpretare strutture e generare rappresentazioni plausibili, senza garantire che queste siano affidabili [2, pp. 32–54]. Il progetto non addestra un nuovo modello su F1DB. Le tecniche di formulazione del prompt, contestualizzazione e raffinamento iterativo sono coerenti con il materiale didattico [2, pp. 91–107]; il controllo umano distingue la plausibilità grafica dalla consistenza dei dati.

### 2.2 Disegno sperimentale

Il percorso E-R (ER-01, ER-02, ER-03) ha preceduto lo sviluppo complementare. Dopo il chiarimento della consegna è stato aggiunto il percorso DASH-IMG, condotto il 18 dicembre 2026 in una chat sperimentale separata da quella di valutazione, esterna al progetto Data Science. ChatGPT in modalità Instant è stata la modalità concordata; la configurazione esatta dell'esecuzione e il backend di image generation non sono stati verificati indipendentemente. I precedenti esperimenti testuali fino a DASH-05b erano documentati come GPT-6 Medium; la configurazione di DASH-05c non era stata verificata separatamente.

Le nove richieste del percorso DASH-IMG producono sedici file immagine: quattro in IMG-01, quattro in IMG-02, due in IMG-03 (un profilo e un collage), una ciascuna da IMG-04a a IMG-04d e una per ciascuna delle due rifiniture. La chat di valutazione ha conservato i testi dei prompt disponibili, gli output condivisi in formato WebP, il testo delle risposte quando disponibile e le valutazioni, con manifest di provenienza e hash [8]. Non si tratta di un export integrale della conversazione sperimentale; l'identità byte per byte con eventuali PNG nativi non è attestata.

Tecniche: richiesta senza esempi di soluzione (zero-shot in senso ampio), contestualizzata mediante i diagrammi, feedback correttivo, introduzione dei CSV, scomposizione del compito (task decomposition) associata alla fornitura di valori verificati, feedback mirato di pertinenza informativa e usabilità. La presenza dei CSV o di un riferimento grafico non costituisce da sola un esperimento few-shot. Nessun addestramento o fine-tuning è stato eseguito.

### 2.3 Criteri di valutazione

Per le immagini si utilizzano otto criteri qualitativi (S soddisfatto, P parzialmente soddisfatto, N non soddisfatto):

*Tabella 2.1 – Criteri qualitativi delle dashboard generate.*

| Codice | Criterio |
|---|---|
| I1 | Coerenza con schema E-R e attributi disponibili |
| I2 | Copertura delle quattro entità |
| I3 | Pertinenza dei KPI |
| I4 | Correttezza delle informazioni rispetto ai CSV |
| I5 | Adeguatezza dei grafici (assi, valori, proporzioni, unità) |
| I6 | Leggibilità |
| I7 | Qualità e coerenza grafica |
| I8 | Rispetto del formato delle quattro immagini separate |

Le valutazioni si riferiscono ai casi osservati, non a una misura statistica generale della qualità del modello. Le richieste sono sequenziali, condividono contesto e non isolano gli effetti causali delle singole modifiche. I criteri per gli schemi E-R e per il software precedente (C1–C8, V1–V10 e verifiche specifiche DASH-05c) restano distinti.

## 3. Dominio, fonte e preparazione dei dati

Il dominio è limitato alla stagione 2024. F1DB [3] è stato acquisito il 6 dicembre 2026; la distribuzione documentata conteneva 47 CSV, con provenienza e hash dell'archivio in `dati/FONTE_DATI.md`. La release precisa non è stata accertata; l’archivio originale è conservato in `dati/originali/f1db-csv.zip` (4.517.704 byte). Sono stati prodotti quattro CSV elaborati e due CSV di classifica di riferimento.

*Tabella 3.1 – Dimensioni del dataset elaborato.*

| Entità o sessione | Quantità |
|---|---:|
| PILOTA | 24 |
| SCUDERIA | 10 |
| GARA (weekend) | 24 |
| Sessioni GP | 24 |
| Sessioni SPRINT | 6 |
| RISULTATO – record GP | 479 |
| RISULTATO – record SPRINT | 120 |
| RISULTATO – record complessivi | 599 |

La chiave composta è univoca; i riferimenti alle anagrafiche sono validi. I record GP e Sprint sono distinti mediante `sessionType`. I punti stagionali coincidono con le classifiche della fonte per 24 piloti su 24 e 10 scuderie su 10, secondo la verifica precedente; non costituisce una certificazione FIA indipendente. Le aggregazioni di riferimento per le immagini sono state calcolate nuovamente sui CSV elaborati. Dei 599 record, 311 hanno `points` mancante (239 GP e 72 SPRINT); 288 lo hanno valorizzato. Non si interpreta automaticamente il dato mancante come errore della fonte o come assenza di un risultato. Nella presente verifica delle immagini si sommano i valori disponibili senza riscrivere i record. L'applicazione complementare adottava, per il punteggio aggregato, la convenzione di trattare i vuoti come zero, preservandoli nei CSV: per i gruppi non vuoti la somma coincide numericamente.

I risultati di una gara sono distinti dalle sessioni: ciascun record identifica la prestazione del pilota nella sessione, mentre una gara può avere GP e Sprint. `fastestLap` è un flag booleano; non permette di ottenere tempi sul giro. Le informazioni non derivabili dallo schema non devono essere presentate come dati effettivi. I ritratti, le livree, le foto del circuito e i loghi nelle immagini generate sono elementi illustrativi, non fotografie o vettoriali validati. La loro accuratezza e i diritti di eventuale redistribuzione non sono stati accertati.

### 3.1 Verifica della riproducibilità

Il 18 dicembre 2026 è stato recuperato l'archivio F1DB originale, verificandone la corrispondenza tramite SHA-256. L'archivio è stato incluso nel repository.

La procedura di preparazione è stata rieseguita in una directory temporanea mediante `verifica_dati.py`. Tutti e sei i CSV rigenerati sono risultati identici byte per byte ai file elaborati conservati nel progetto. Sono stati inoltre confermati l'integrità referenziale, l'unicità delle chiavi e la corrispondenza delle classifiche di tutti i 24 piloti e delle 10 scuderie.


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


## 5. Generazione diretta — evoluzione dei prompt

### 5.1 DASH-IMG-01: prima generazione

Al modello vengono allegati entrambi i diagrammi accademici: il concettuale rappresenta entità, relazioni e cardinalità, il relazionale espone attributi e chiavi. Il prompt richiede quattro immagini distinte senza codice, lasciando ampia autonomia sui KPI e sullo stile. Si ottengono quattro dashboard graficamente convincenti, ma con errori rilevanti: relazione diretta PILOTA–SCUDERIA assente nello schema originale, data di nascita del pilota non disponibile, identificativi inventati, tempi del giro più veloce non previsti, mancanza di distinzione fra GP e Sprint. Per esempio, nella dashboard PILOTA Verstappen risulta secondo in Australia con 18 punti anziché DNF con punti mancanti; nella dashboard RISULTATO Red Bull ha 860 punti anziché 589.

**Estratto del prompt:**

> Genera quattro immagini distinte delle dashboard, senza sviluppare codice o applicazioni.

**Valutazione:** il modello realizza quattro immagini distinte e una gerarchia grafica efficace, ma la correttezza semantica e numerica è insufficiente. La richiesta successiva introduce vincoli sullo schema.

![DASH-IMG-01, esempio PILOTA: profilo e relazione diretta inesistente.](prompt/parte_a/DASH-IMG-01/dashboard_pilota.webp)

*Figura 5.1 – Primo prototipo PILOTA; relazione e dati non affidabili.*

### 5.2 DASH-IMG-02: feedback strutturale

Il prompt chiede di rispettare l'associazione tramite RISULTATO, la chiave composta, le cardinalità, i flag booleani e i valori delle sessioni, non inventando dati. Le quattro immagini migliorano alcuni aspetti strutturali: chiave composta esplicita, filtri GP/SPRINT, giri nella dashboard GARA e fastestLap booleano. Rimangono cardinalità incompleta in RISULTATO, riferimento ai tempi in GARA e incoerenze quantitative. La sostituzione di numerose etichette con N/D riduce l'informatività senza eliminare le forme di grafici illustrativi. Il grafico SCUDERIA arriva a un'etichetta 4000 su un asse che arriva a 900.

**Estratto del prompt:**

> PILOTA e SCUDERIA non hanno una relazione diretta. Sono collegate esclusivamente attraverso l'entità associativa RISULTATO.

**Valutazione:** migliora la rappresentazione delle sessioni e delle chiavi; restano grafici incoerenti e numerosi segnaposto. Per il passo successivo vengono introdotti i CSV.

![DASH-IMG-02, esempio SCUDERIA: numeri illustrativi e asse incoerente.](prompt/parte_a/DASH-IMG-02/dashboard_scuderia.webp)

*Figura 5.2 – Seconda iterazione: migliore distinzione delle sessioni, ma incoerenza dei valori.*

### 5.3 DASH-IMG-03: introduzione dei dati reali

Si allegano `piloti.csv`, `scuderie.csv`, `gare.csv` e `risultati.csv`. Il modello riferisce correttamente i conteggi e le statistiche principali e riconosce l'assenza di Sprint a Monza. La prima immagine PILOTA riporta correttamente dieci valori controllati, comprese le 8 pole GP e i 3 fastestLap GP. La seconda immagine accorpa invece quattro dashboard in un collage, contro la richiesta di immagini distinte. Introduce anche valori incoerenti: 390 e 47 punti di Verstappen anziché 399 e 38; 7 e 2 vittorie anziché 9 e 4; una Sprint e un podio Sprint inesistenti a Monza. Si distingue il successo dell'analisi testuale dal fallimento di parte dell'output visivo.

**Estratto del prompt:**

> Analizza i dataset prima di generare le immagini e realizza quattro dashboard utilizzando esclusivamente informazioni effettivamente presenti o calcolabili dai dati forniti.

**Valutazione:** lettura dei dati e prima immagine soddisfacenti nei casi controllati; il collage successivo viola il formato e contraddice i dati. Si decide quindi di scomporre il compito e fornire i KPI espliciti.

![DASH-IMG-03, prima immagine PILOTA, dati verificati.](prompt/parte_a/DASH-IMG-03/01_pilota.webp)

*Figura 5.3 – PILOTA: prima immagine numericamente accurata nei confronti eseguiti.*

![DASH-IMG-03, collage generato erroneamente in un solo file.](prompt/parte_a/DASH-IMG-03/02_collage.webp)

*Figura 5.4 – Secondo output: accorpamento non richiesto, errori numerici e Sprint inesistente.*

### 5.4 DASH-IMG-04: scomposizione e valori espliciti

Il compito viene suddiviso in quattro richieste: una dashboard per volta, con i valori verificati forniti esplicitamente. La strategia riduce la complessità delle istruzioni e rende il controllo puntuale più semplice. I valori sono calcolati a partire dai record disponibili (vedi [riferimenti](prompt/parte_a/DASH-IMG_RIFERIMENTI.md)). Si distinguono partecipazioni/record e sessioni distinte. I dati sono riferiti allo stesso perimetro di GP e SPRINT.

*Tabella 5.1 – Indicatori di riferimento calcolati sui CSV.*

| Indicatore | Verstappen GP / Sprint / totale | Red Bull GP / Sprint / totale | Stagione GP / Sprint / totale |
|---|---|---|---|
| Punti | 399 / 38 / 437 | 537 / 52 / 589 | 2443 / 216 / 2659 |
| Vittorie | 9 / 4 / 13 | 9 / 4 / 13 | 24 / 6 / 30 |
| Podi | 14 / 4 / 18 | 18 / 6 / 24 | 72 / 18 / 90 |
| Record | 24 / 6 / 30 | 48 / 12 / 60 | 479 / 120 / 599 |
| Giri più veloci | 3 / 0 / 3 | 4 / 0 / 4 | 24 / 0 / 24 |

Per Monza si forniscono ID 1117, round 16, data 1 settembre 2024, 53 giri, 20 record, 102 punti, podio e classifica Top 10. Si specifica esplicitamente che è stato disputato solo il GP e che fastestLap individua Norris senza riportarne il tempo.

**DASH-IMG-04a – PILOTA.** Il prompt riduce il compito a un’immagine, indicando 437 punti, 13 vittorie, 18 podi, 30 partecipazioni e 3 giri più veloci, distinguendo GP e Sprint.

> Rappresenta graficamente il confronto tra GP e Sprint utilizzando esclusivamente i valori forniti.

**Valutazione:** 15/15 valori quantitativi richiesti corretti; profilo e grafici leggibili. Rimane una numerazione anomala nell’icona del podio e il dettaglio dei singoli round non è più presente, coerentemente con la richiesta più circoscritta. Si mantiene la stessa strategia per la scuderia.

**DASH-IMG-04b – SCUDERIA.** La richiesta impone i valori verificati della Red Bull e il contributo dei due piloti.

> Non confondere i 60 record di RISULTATO con il numero di sessioni disputate.

**Valutazione:** 17/17 valori numerici richiesti corretti (15 aggregati e 2 contributi); la distinzione tra risultati individuali e sessioni è rispettata. L’icona del podio mantiene una piccola anomalia. L’immagine viene accettata.

**DASH-IMG-04c – GARA.** La richiesta specifica il circuito, il numero di giri, il podio e la classifica di Monza.

> ATTENZIONE: a Monza nel 2024 non è stata disputata alcuna Sprint.

**Valutazione:** i dieci piazzamenti e punti, il vincitore e il flag del giro più veloce coincidono con il dataset; non è mostrata una Sprint inesistente. Foto, ritratti e tracciato sono illustrativi e non validati. L’immagine viene accettata.

**DASH-IMG-04d – RISULTATO.** La richiesta contiene i sei KPI stagionali tripartiti e tre record verificati.

> Non confondere il numero di sessioni con il numero di risultati registrati.

**Valutazione:** 18/18 valori dei KPI richiesti corretti, con i tre record e le percentuali arrotondate coerenti. La chiave primaria è rappresentata correttamente, ma il riquadro tecnico è poco utile all’utente; il grafico confronta record e punti sul medesimo asse. Si decide di migliorare l’usabilità senza modificare i valori.

I risultati numerici non dimostrano che il modello di generazione delle immagini abbia calcolato autonomamente gli indicatori: i valori erano già presenti nei prompt.

### 5.5 Due rifiniture di RISULTATO

**DASH-IMG-04d.1.** La versione precedente mostra un riquadro tecnico relativo alla chiave primaria composta. Il feedback dell'operatore richiede di rimuoverlo. Con DASH-IMG-04d.1 il riquadro è sostituito da un indicatore sulla disponibilità dei punti: 288 disponibili (48,1%) e 311 mancanti (51,9%) su 599. Il nuovo riquadro migliora la pertinenza informativa: le percentuali e i conteggi sono corretti; permane il limite del grafico su un asse comune.

> Sostituiscilo con un riquadro intitolato "Disponibilità dei dati — Punti"

**DASH-IMG-04d.2.** Nella seconda rifinitura, gli identificativi tecnici della tabella sono sostituiti con denominazioni leggibili (Gran Premio, Pilota, Scuderia, Sessione, Pos., Punti); il nome di gara e di scuderia sono ottenibili dalle chiavi esterne di RISULTATO. La chiave composta resta documentata nello schema e non è necessario esporla all'utente.

![DASH-IMG-04d, riquadro tecnico per la chiave primaria.](prompt/parte_a/DASH-IMG-04d/dashboard_risultato.webp)

*Figura 5.5 – Versione precedente alla rifinitura.*

![DASH-IMG-04d.1, riquadro qualità informativa.](prompt/parte_a/DASH-IMG-04d.1/dashboard_risultato.webp)

*Figura 5.6 – Sostituzione del riquadro tecnico con informazioni sui valori disponibili.*

**Estratto del prompt finale:**

> Sostituisci gli identificativi tecnici e i nomi delle colonne dei CSV con denominazioni leggibili dall'utente.

**Valutazione:** i tre record rimangono corretti, il linguaggio è più comprensibile e il riquadro sulla disponibilità dei punti viene mantenuto. Resta il limite quantitativo del grafico con asse comune. La modifica richiesta è stata osservata nei casi controllati senza variazioni rilevate dei dati principali; non si afferma identità pixel per pixel delle aree non modificate.

## 6. Risultati finali e valutazione

### 6.1 Le quattro dashboard finali

![PILOTA – Max Verstappen.](prompt/parte_a/DASH-IMG-04a/dashboard_pilota.webp)

*Figura 6.1 – PILOTA, versione DASH-IMG-04a. Profilo e confronto GP/Sprint.*

![SCUDERIA – Red Bull Racing.](prompt/parte_a/DASH-IMG-04b/dashboard_scuderia.webp)

*Figura 6.2 – SCUDERIA, versione DASH-IMG-04b. Contributi dei piloti e distribuzione dei risultati.*

![GARA – Gran Premio d'Italia.](prompt/parte_a/DASH-IMG-04c/dashboard_gara.webp)

*Figura 6.3 – GARA, versione DASH-IMG-04c. Podio e classifica, sola sessione GP.*

![RISULTATO – Stagione 2024.](prompt/parte_a/DASH-IMG-04d.2/dashboard_risultato.webp)

*Figura 6.4 – RISULTATO, versione DASH-IMG-04d.2. Aggregati, distribuzione per sessione e disponibilità del campo points.*

### 6.2 Confronto della rubrica

*Tabella 6.1 – Confronto delle generazioni secondo la rubrica I1–I8.*

| Criterio | IMG-01 | IMG-02 | IMG-03 | IMG-04 finale |
|---|---|---|---|---|
| I1 Coerenza E-R | P | P | P | S |
| I2 Copertura entità | S | S | S | S |
| I3 Pertinenza KPI | P | P | P | S |
| I4 Correttezza dati | N | N | N | S |
| I5 Adeguatezza grafici | P | P | P | P |
| I6 Leggibilità | S | S | P | S |
| I7 Qualità grafica | S | S | S | S |
| I8 Formato | S | S | N | S |
| Totali S/P/N | 4/3/1 | 4/3/1 | 2/4/2 | 7/1/0 |

La tabella si riferisce ai gruppi di output, con IMG-03 e IMG-04 valutati retrospettivamente sui risultati ricevuti; la quarta colonna rappresenta l'insieme finale delle quattro immagini, non una singola richiesta. La copertura delle entità non implica rispetto del formato: IMG-03 comprende tutte le entità nel collage ma non quattro immagini distinte. Per IMG-04 la correttezza riguarda i dati verificati esplicitamente, non ogni dettaglio decorativo. I5 rimane parziale: il grafico RISULTATO confronta record e punti sul medesimo asse, grandezze di unità diverse; le immagini PILOTA e SCUDERIA presentano una piccola anomalia nel simbolo decorativo del podio. Il circuito, i ritratti e i loghi sono illustrativi.

I confronti mostrano che un'analisi testuale corretta non assicura una rappresentazione visiva corretta. La maggiore affidabilità osservata nella fase finale coincide con l'introduzione congiunta di una richiesta individuale e dei valori espliciti; non si può attribuire causalmente il miglioramento a una sola tecnica. L'immagine finale non ricalcola i dati e non è interattiva; un aggiornamento della stagione richiederebbe una nuova generazione e una nuova verifica.

## 7. Approfondimento complementare: dashboard Streamlit e asset generati

Prima del chiarimento della consegna sono stati documentati otto esperimenti di generazione di codice (DASH-01, 02, 03, 03b, 04, 05, 05b, 05c), con l'obiettivo di sviluppare due dashboard interattive di piloti e scuderie. L'app usa Pandas per join e aggregazioni, Plotly per i grafici e Streamlit per l'interfaccia; è eseguibile localmente senza servizi IA a runtime. Il codice non è stato modificato durante la generazione diretta delle immagini.

*Tabella 7.1 – Sintesi del percorso software complementare.*

| Fase software precedente | Risultato storico |
|---|---|
| DASH-01 | Prima applicazione eseguibile, 5/10 criteri soddisfatti |
| DASH-02, DASH-03, DASH-03b | Filtri, sessioni, profili e confronti; 9/10 criteri soddisfatti |
| DASH-04, DASH-05 | Affinamento grafico e funzionale, 10/10 criteri |
| DASH-05b | Tre requisiti specifici su quattro risolti dal modello; logo Ferrari completato con intervento umano |
| DASH-05c | Tre requisiti correttivi grafici soddisfatti nei casi osservati, senza riclassificare V1–V10 |

Sono state inoltre generate dieci rappresentazioni sintetiche di monoposto e 24 ritratti. Tali asset non partecipano ai calcoli e non sono immagini di dashboard complete. Non tutti i prompt integrali relativi agli asset sono stati conservati e il codice intermedio DASH-03b non è disponibile come snapshot autonomo: i limiti già dichiarati restano validi.

![Screenshot storico dell'applicazione interattiva: profilo di Max Verstappen.](relazione/figure/profilo_verstappen_ritaglio.png)

*Figura 7.1 – Applicazione Streamlit complementare, screenshot storico DASH-05b.*

*Tabella 7.2 – Confronto qualitativo tra i due percorsi della Parte A.*

| Aspetto | Generazione diretta di immagini | Dashboard con codice |
|---|---|---|
| Output del modello | Immagine | Codice eseguibile |
| Interazione | Assente | Selezioni e filtri operativi |
| Verifica | Ispezione visiva contro CSV | Test del codice, confronto KPI, test UI |
| Aggiornamento | Nuova generazione/controllo | Ricalcolo sui dati |
| Principale rischio osservato | Dati e grafici plausibili ma errati | Errori implementativi e di interfaccia |

Il confronto è qualitativo: i due percorsi non sono un esperimento controllato equivalente perché differiscono per richieste, strumenti e periodo. L’applicazione è stata inoltre copiata in un repository personale indipendente, [F1-Performance-Analyzer](https://github.com/NicoloIanni/F1-Performance-Analyzer), mantenendo invariato il progetto universitario. Tutti gli elementi tecnici, screenshot, verifiche e riferimenti sono conservati nella [relazione storica DASH-05c](TESINA_PARTE_A_DASH-05c.md), nella documentazione e nel registro. Le precedenti versioni della relazione, anteriori alla generazione diretta delle immagini, sono da considerare storiche.

## 8. Conclusioni

Il lavoro risponde al caso d'uso indicato dal docente tramite quattro immagini generate direttamente dal modello, coerenti con le quattro entità dello schema del dominio. Gli errori iniziali di struttura, contenuto, numeri e formato sono stati documentati; il feedback è stato trasformato in istruzioni correttive, poi in un compito più circoscritto con valori espliciti. La valutazione resta qualitativa e limitata agli output disponibili: non dimostra l'affidabilità generale del modello né esclude errori futuri. L'esperienza evidenzia il ruolo della supervisione umana, delle verifiche sui dati e della distinzione tra schema interno e fruibilità dell'interfaccia. Lo sviluppo software complementare rimane utile per l'analisi riproducibile e interattiva, ma non sostituisce le quattro immagini richieste.

## 9. Bibliografia e sitografia

[1] Università Politecnica delle Marche, Corso di Data Science, `Consegna-progetti.txt`, istruzioni generali per l'esame.

[2] Università Politecnica delle Marche, Parte 17 – La Generative AI, pp. 32–54 (LLM, limitazioni e mitigazione), 91–107 (Prompt Engineering, tipologie e strategie); numerazione del PDF didattico.

[3] F1DB – Open Source Formula 1 Database, https://github.com/f1db/f1db; acquisizione del 6 dicembre 2026; provenienza e hash in `dati/FONTE_DATI.md`.

[4] Flagpedia, archivio delle bandiere, https://flagpedia.net/download.

[5] SportsDataverse, SDV Assets, https://github.com/sportsdataverse/sdv-assets; riferimenti dei loghi in `assets/FONTI_LOGHI.md`.

[6] toUpperCase78, Formula 1 Datasets, https://github.com/toUpperCase78/formula1-datasets; immagini originali esaminate prima della generazione sintetica.

[7] Pandas, Streamlit, Plotly: https://pandas.pydata.org/, https://streamlit.io/, https://plotly.com/python/; fonti e procedure dell'applicazione complementare.

[8] Registro interno [REGISTRO_PROMPT_A.md](prompt/REGISTRO_PROMPT_A.md), [documentazione](DOCUMENTAZIONE.md), nove cartelle DASH-IMG e hash nel [manifest](prompt/parte_a/DASH-IMG_MANIFEST.tsv).

[9] Brandlogos, Scuderia Ferrari Logo (2018–2024), https://brandlogos.net/scuderia-ferrari-logo-105500.html; fonte storica dello stemma, diritti di redistribuzione non accertati.

[10] Christopher Buratti, annuncio Learn «Quinto progetto (Generative AI)», 16 dicembre 2025 (data riferita); testo fornito dall'operatore il 18 dicembre 2026, [trascrizione](prompt/CONSEGNA_GENERATIVE_AI.md). La trascrizione è conservata nel repository; accesso diretto alla piattaforma non verificato indipendentemente.


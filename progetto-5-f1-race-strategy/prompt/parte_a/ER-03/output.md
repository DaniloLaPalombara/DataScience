# **ER-03 – Schema Entità-Relazione definitivo**

*Formula 1 Performance Analytics – Stagione 2024*

## **1. Obiettivo e struttura del modello**

Lo schema Entità-Relazione è progettato per organizzare i dati della stagione 2024 di Formula 1, provenienti da F1DB, al fine di realizzare due dashboard dedicate rispettivamente all'analisi delle prestazioni dei piloti e delle scuderie.

La versione ER-03 mantiene la struttura della versione ER-02, correggendo le imprecisioni emerse durante le verifiche effettuate dal gruppo sul dataset elaborato.

# **24**

**PILOTA**

Entità fondamentale

# **10**

**SCUDERIA**

Entità fondamentale

# **24**

**GARA**

Entità fondamentale

# **599**

**RISULTATO**

Entità associativa

**Distribuzione dei risultati**

# **479**

Gran Premi

# **120**

Sprint

79,97%20,03%

L'entità associativa RISULTATO costituisce il centro del modello e rappresenta la prestazione di un pilota, per una determinata scuderia, durante una specifica sessione di un weekend di gara.

## **2. Entità, attributi e identificativi**

Vengono mantenuti esclusivamente i 30 attributi effettivamente presenti nei quattro CSV, conservandone la denominazione originale.

### **2.1 PILOTA**

File di riferimento: `piloti.csv`

| Attributo            | Tipo    | Descrizione                             |
| -------------------- | ------- | --------------------------------------- |
| **id (PK)**          | Stringa | Identificativo univoco del pilota       |
| name                 | Stringa | Nome completo del pilota                |
| abbreviation         | Stringa | Abbreviazione del nome                  |
| nationalityCountryId | Stringa | Identificativo del paese di nazionalità |

**Identificativo:** `id`

Non viene associata direttamente una scuderia al pilota, poiché quest'ultimo può gareggiare per squadre differenti durante la stagione.

### **2.2 SCUDERIA**

File di riferimento: `scuderie.csv`

| Attributo   | Tipo    | Descrizione                             |
| ----------- | ------- | --------------------------------------- |
| **id (PK)** | Stringa | Identificativo univoco della scuderia   |
| name        | Stringa | Nome della scuderia                     |
| countryId   | Stringa | Identificativo del paese della scuderia |

**Identificativo:** `id`

Non vengono memorizzate statistiche aggregate, come punti totali, vittorie e podi.

### **2.3 GARA**

File di riferimento: `gare.csv`

Rappresenta un appuntamento del calendario di Formula 1, comprendente il Gran Premio ed eventualmente una Sprint.

| Attributo      | Tipo    | Descrizione                              |
| -------------- | ------- | ---------------------------------------- |
| **id (PK)**    | Intero  | Identificativo univoco della gara        |
| year           | Intero  | Anno della stagione, pari a 2024         |
| round          | Intero  | Numero progressivo nel calendario        |
| date           | Data    | Data del Gran Premio                     |
| grandPrixName  | Stringa | Nome del Gran Premio                     |
| circuitId      | Stringa | Identificativo del circuito              |
| laps           | Intero  | Numero di giri effettivi del Gran Premio |
| sprintRaceDate | Data    | Data dell'eventuale Sprint               |

**Identificativo:** `id`

L'attributo `laps` rappresenta il numero di giri effettivi e non quello programmato.

Un esempio concreto, comunicato dal gruppo durante le verifiche, è il Gran Premio di San Paolo 2024:

**San Paolo 2024**

Giri programmati

# **71**

scheduledLaps

Giri effettivi

# **69**

laps

L'attributo `scheduledLaps` non viene aggiunto allo schema, poiché non è presente nei quattro CSV elaborati.

### **2.4 RISULTATO**

File di riferimento: `risultati.csv`

Rappresenta la prestazione di un pilota in una specifica sessione, associandola alla scuderia per cui ha gareggiato.

| Attributo              | Tipo     | Descrizione                                           |
| ---------------------- | -------- | ----------------------------------------------------- |
| **raceId (PK, FK)**    | Intero   | Identificativo della gara                             |
| **driverId (PK, FK)**  | Stringa  | Identificativo del pilota                             |
| **constructorId (FK)** | Stringa  | Identificativo della scuderia                         |
| **sessionType (PK)**   | Stringa  | Tipologia di sessione: GP o SPRINT                    |
| positionNumber         | Intero   | Posizione finale numerica                             |
| positionText           | Stringa  | Rappresentazione testuale del risultato               |
| gridPositionNumber     | Intero   | Posizione numerica di partenza                        |
| gridPositionText       | Stringa  | Rappresentazione testuale della posizione di partenza |
| points                 | Decimale | Punti ottenuti                                        |
| laps                   | Intero   | Numero di giri completati dal pilota                  |
| positionsGained        | Intero   | Posizioni guadagnate o perse                          |
| reasonRetired          | Stringa  | Eventuale motivo del ritiro                           |
| pitStops               | Intero   | Numero di soste ai box, utilizzabile per i GP         |
| polePosition           | Booleano | Indicatore della pole position, utilizzabile per i GP |
| fastestLap             | Booleano | Indicatore del giro più veloce, utilizzabile per i GP |

**Identificativo composto:**

\\[ PK=(raceId,\ driverId,\ sessionType) \\]

L'unicità di questa combinazione è stata verificata dal gruppo sul dataset elaborato.

L'attributo `constructorId` non appartiene alla chiave primaria, ma costituisce una chiave esterna obbligatoria. La scuderia è infatti associata alla singola prestazione del pilota.

## **3. Schema E-R concettuale**

Il modello concettuale è costituito da tre entità fondamentali, un'entità associativa e tre relazioni binarie.

### **ER-03 – Modello concettuale**

Entità fondamentali

Entità associativa

## **4. Relazioni e cardinalità**

| Relazione                          | Cardinalità prima entità | Cardinalità RISULTATO | Tipo |
| ---------------------------------- | ------------------------ | --------------------- | ---- |
| PILOTA – Ottiene – RISULTATO       | (0,N)                    | (1,1)                 | 1:N  |
| SCUDERIA – Rappresenta – RISULTATO | (0,N)                    | (1,1)                 | 1:N  |
| GARA – Riguarda – RISULTATO        | (0,N)                    | (1,1)                 | 1:N  |

**PILOTA – RISULTATO:** un pilota può ottenere zero o più risultati, mentre ogni risultato appartiene esattamente a un pilota.

**SCUDERIA – RISULTATO:** una scuderia può essere rappresentata in zero o più risultati, mentre ogni risultato è associato esattamente a una scuderia.

**GARA – RISULTATO:** una gara può comprendere zero o più risultati, relativi al Gran Premio o alla Sprint, mentre ogni risultato riguarda esattamente una gara.

### **Motivazione delle cardinalità**

Viene mantenuta la cardinalità minima pari a zero per le entità fondamentali, consentendo il caricamento delle anagrafiche prima dei risultati.

Si tratta di una scelta progettuale, non di un'affermazione secondo cui nel dataset elaborato siano presenti piloti, scuderie o gare privi di risultati.

Per l'entità RISULTATO la partecipazione alle tre relazioni è invece obbligatoria, con cardinalità (1,1).

## **5. Diagramma Crow's Foot completo**

\#chatgpt-mermaid-\_r_2vv\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_2vv\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_2vv\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_2vv\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_2vv\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_2vv\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_2vv\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_2vv\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_2vv\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_2vv\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_2vv\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_2vv\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_2vv\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_2vv\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_2vv\_ p{margin:0;}#chatgpt-mermaid-\_r_2vv\_ .entityBox{fill:rgb(19, 33, 54);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_2vv\_ .relationshipLabelBox{fill:rgb(48, 48, 48);opacity:0.7;background-color:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_2vv\_ .relationshipLabelBox rect{opacity:0.5;}#chatgpt-mermaid-\_r_2vv\_ .labelBkg{background-color:rgba(48, 48, 48, 0.5);}#chatgpt-mermaid-\_r_2vv\_ .edgeLabel{background-color:rgb(14, 14, 14);}#chatgpt-mermaid-\_r_2vv\_ .edgeLabel .label rect{fill:rgb(14, 14, 14);}#chatgpt-mermaid-\_r_2vv\_ .edgeLabel .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_2vv\_ .edgeLabel .label{fill:rgb(31, 78, 148);font-size:14px;}#chatgpt-mermaid-\_r_2vv\_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_2vv\_ .edge-pattern-dashed{stroke-dasharray:8,8;}#chatgpt-mermaid-\_r_2vv\_ .node rect,#chatgpt-mermaid-\_r_2vv\_ .node circle,#chatgpt-mermaid-\_r_2vv\_ .node ellipse,#chatgpt-mermaid-\_r_2vv\_ .node polygon{fill:rgb(19, 33, 54);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-\_r_2vv\_ .relationshipLine{stroke:rgb(175, 175, 175);stroke-width:1px;fill:none;}#chatgpt-mermaid-\_r_2vv\_ .marker{fill:none!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_2vv\_ [data-look=neo].labelBkg{background-color:rgba(48, 48, 48, 0.5);}#chatgpt-mermaid-\_r_2vv\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_2vv\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_2vv\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_2vv\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_2vv\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_2vv\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_2vv\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_2vv\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_2vv\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_2vv\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_2vv\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_2vv\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_2vv\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_2vv\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_2vv\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_2vv\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_2vv\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_2vv\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}PILOTAstringidPKstringnamestringabbreviationstringnationalityCountryIdRISULTATOintraceIdPK,FKstringdriverIdPK,FKstringconstructorIdFKstringsessionTypePKGP oppure SPRINTintpositionNumberstringpositionTextintgridPositionNumberstringgridPositionTextdecimalpointsintlapsintpositionsGainedstringreasonRetiredintpitStopsbooleanpolePositionbooleanfastestLapSCUDERIAstringidPKstringnamestringcountryIdGARAintidPKintyearintrounddatedatestringgrandPrixNamestringcircuitIdintlapsdatesprintRaceDateottienerappresentata_incomprende

PK = chiave primaria. FK = chiave esterna. I tre attributi PK di RISULTATO costituiscono un'unica chiave primaria composta.

## **6. Schema relazionale**

La traduzione del modello concettuale produce quattro tabelle, corrispondenti ai quattro CSV disponibili.

### **PILOTA**

(id, name, abbreviation, nationalityCountryId)

### **SCUDERIA**

(id, name, countryId)

### **GARA**

(id, year, round, date, grandPrixName, circuitId, laps, sprintRaceDate)

### **RISULTATO**

(raceId, driverId, constructorId, sessionType, positionNumber, positionText, gridPositionNumber, gridPositionText, points, laps, positionsGained, reasonRetired, pitStops, polePosition, fastestLap)

Gli attributi sottolineati costituiscono le chiavi primarie.

### **6.1 Chiavi primarie**

| Tabella   | Chiave primaria                 |
| --------- | ------------------------------- |
| PILOTA    | id                              |
| SCUDERIA  | id                              |
| GARA      | id                              |
| RISULTATO | (raceId, driverId, sessionType) |

### **6.2 Chiavi esterne**

| Chiave esterna          | Riferimento |
| ----------------------- | ----------- |
| RISULTATO.raceId        | GARA.id     |
| RISULTATO.driverId      | PILOTA.id   |
| RISULTATO.constructorId | SCUDERIA.id |

Gli attributi `nationalityCountryId`, `countryId` e `circuitId` vengono conservati come attributi descrittivi. Non costituiscono chiavi esterne del modello progettato, poiché non sono previste entità separate per paesi e circuiti.

### **6.3 Attributi obbligatori – NOT NULL**

I seguenti attributi devono necessariamente assumere un valore per garantire l'identificazione delle entità e la correttezza delle relazioni.

| Tabella   | Attributi obbligatori                        |
| --------- | -------------------------------------------- |
| PILOTA    | id                                           |
| SCUDERIA  | id                                           |
| GARA      | id                                           |
| RISULTATO | raceId, driverId, constructorId, sessionType |

Per garantire il funzionamento delle dashboard si stabiliscono inoltre i seguenti attributi descrittivi obbligatori:

| Tabella  | Attributi obbligatori aggiuntivi |
| -------- | -------------------------------- |
| PILOTA   | name                             |
| SCUDERIA | name                             |
| GARA     | year, round, date, grandPrixName |

Questi ultimi rappresentano vincoli progettuali proposti per assicurare la disponibilità delle informazioni necessarie alla visualizzazione e all'ordinamento cronologico. La loro effettiva assenza di valori NULL non è stata specificata nel feedback del gruppo.

### **6.4 Vincoli di dominio e integrità**

| Vincolo                      | Condizione                                                             |
| ---------------------------- | ---------------------------------------------------------------------- |
| Unicità degli identificativi | Rispetto delle chiavi primarie                                         |
| Integrità referenziale       | Rispetto delle tre chiavi esterne                                      |
| Dominio sessionType          | GP oppure SPRINT                                                       |
| Dominio year                 | 2024                                                                   |
| Coerenza Sprint              | Un risultato SPRINT deve riferirsi a un weekend che prevede una Sprint |
| Unicità del round            | Coppia (year, round) univoca                                           |

Gli ultimi due sono vincoli progettuali coerenti con il modello; non vengono presentati come verifiche aggiuntive già effettuate.

## **7. Gestione dei valori mancanti**

Tutti gli attributi prestazionali di RISULTATO possono ammettere valori NULL.

| Attributo          | NULL ammesso |
| ------------------ | ------------ |
| raceId             |              |
| driverId           |              |
| constructorId      |              |
| sessionType        |              |
| positionNumber     |              |
| positionText       |              |
| gridPositionNumber |              |
| gridPositionText   |              |
| points             |              |
| laps               |              |
| positionsGained    |              |
| reasonRetired      |              |
| pitStops           |              |
| polePosition       |              |
| fastestLap         |              |

Anche `sprintRaceDate` dell'entità GARA ammette valori NULL, poiché non tutti i weekend prevedono una Sprint.

### **7.1 Gestione specifica dei punti**

L'attributo `points` richiede un trattamento distinto dagli altri attributi prestazionali.

**CSV originale ed elaborato**

# **NULL**

Il valore mancante viene conservato

**Memorizzazione dei dati**

# **NULL**

Nessuna sostituzione permanente

**Aggregazione per le dashboard**

# **0 punti**

Interpretazione del valore mancante durante il calcolo

Nel calcolo dei punti totali viene applicata la seguente regola:

\\[ P_i = \begin{cases} points_i & \text{se presente}\\\ 0 & \text{se mancante} \end{cases} \\]

\\[ P\_{\text{totale}}=\sum\_{i=1}^{n}P_i \\]

Questa scelta è supportata dal confronto effettuato dal gruppo con le classifiche finali F1DB.

Classifica piloti

# **24/24**

100% di corrispondenza

Classifica scuderie

# **10/10**

100% di corrispondenza

La sostituzione con zero è quindi limitata all'aggregazione dei punti e non viene estesa indiscriminatamente agli altri attributi.

### **7.2 Gestione degli attributi relativi alle Sprint**

Le verifiche comunicate dal gruppo hanno evidenziato le seguenti caratteristiche.

| Attributo    | Gran Premio (GP)                | Sprint (SPRINT) |
| ------------ | ------------------------------- | --------------- |
| polePosition | Utilizzabile per le statistiche | Sempre false    |
| fastestLap   | Utilizzabile per le statistiche | Sempre false    |
| pitStops     | Utilizzabile per le statistiche | Sempre mancante |

Di conseguenza, le statistiche relative a pole position, giri veloci e soste ai box devono essere calcolate esclusivamente sui risultati con `sessionType = GP`.

I valori false e NULL presenti nelle Sprint vengono conservati secondo la struttura originale del dataset.

**Non devono essere interpretati come prova dell'assenza di pole position, giri veloci o pit stop nelle Sprint**, ma come una limitazione informativa del dataset utilizzato.

## **8. Capacità rappresentativa dello schema**

I seguenti esempi sono puramente illustrativi. Non rappresentano record reali estratti dal dataset e non costituiscono nuove verifiche empiriche.

### **8.1 Gran Premio e Sprint nello stesso weekend**

Si ipotizzi che un pilota partecipi a entrambe le sessioni dello stesso appuntamento.

| raceId | driverId | constructorId | sessionType | points |
| ------ | -------- | ------------- | ----------- | ------ |
| 101    | pilota-a | scuderia-a    | SPRINT      | 8      |
| 101    | pilota-a | scuderia-a    | GP          | 25     |

**GARA 101**

Stesso weekend, stesso pilota

**SPRINT**

# **8 punti**

Risultato 1

**GP**

# **25 punti**

Risultato 2

**Punti complessivi**

# **33**

Le chiavi primarie dei due risultati sono differenti:

- `(101, pilota-a, SPRINT)`
- `(101, pilota-a, GP)`

La presenza di `sessionType` consente di memorizzare entrambi i risultati senza violare il vincolo di unicità.

### **8.2 Cambio di scuderia**

Si ipotizzi che lo stesso pilota gareggi per due scuderie differenti durante la stagione.

| raceId | driverId | constructorId | sessionType | points |
| ------ | -------- | ------------- | ----------- | ------ |
| 101    | pilota-a | scuderia-a    | GP          | 10     |
| 102    | pilota-a | scuderia-b    | GP          | 15     |

**Punti complessivi del pilota**

## **25**

Il modello permette di attribuire 10 punti alla prima scuderia e 15 alla seconda, mantenendo invariato l'identificativo del pilota.

Non è necessario duplicare l'anagrafica del pilota né modificare i suoi risultati precedenti.

## **9. Regole di aggregazione per le dashboard**

Gli indicatori vengono calcolati dinamicamente a partire dall'entità RISULTATO, senza introdurre attributi aggregati aggiuntivi.

| Indicatore           | Sessioni considerate | Regola di calcolo                               |
| -------------------- | -------------------- | ----------------------------------------------- |
| Punti complessivi    | GP + SPRINT          | Somma dei punti, interpretando NULL come zero   |
| Punti GP             | GP                   | Somma dei punti                                 |
| Punti Sprint         | SPRINT               | Somma dei punti                                 |
| Vittorie GP          | GP                   | Conteggio delle prime posizioni                 |
| Vittorie Sprint      | SPRINT               | Conteggio delle prime posizioni                 |
| Podi GP              | GP                   | Conteggio delle posizioni da 1 a 3              |
| Pole position        | GP                   | Conteggio dei valori true                       |
| Giri veloci          | GP                   | Conteggio dei valori true                       |
| Pit stop             | GP                   | Somma dei valori disponibili                    |
| Posizione media      | Sessione selezionata | Media delle posizioni numeriche disponibili     |
| Posizioni guadagnate | Sessione selezionata | Somma o media dei valori disponibili            |
| Ritiri               | Sessione selezionata | Interpretazione di positionText e reasonRetired |

Per i punti GP e Sprint si applica la stessa regola di interpretazione dei valori mancanti prevista per i punti complessivi.

Le aggregazioni vengono effettuate raggruppando per `driverId` nella dashboard piloti e per `constructorId` nella dashboard scuderie.

Per gli attributi diversi da `points`, l'assenza totale di dati in un raggruppamento deve essere segnalata come informazione non disponibile, anziché essere automaticamente rappresentata con zero.

## **10. Verifiche effettuate sul dataset**

La seguente tabella riassume esclusivamente le verifiche effettivamente comunicate dal gruppo.

**Unicità della chiave primaria composta**

raceId, driverId, sessionType

**Integrità referenziale**

Collegamenti tra risultati, piloti, scuderie e gare

**Numerosità delle entità**

24 piloti, 10 scuderie, 24 Gran Premi

**Numerosità dei risultati**

599 risultati: 479 GP e 120 SPRINT

**Dominio di sessionType**

GP e SPRINT

**Corrispondenza punti piloti**

24 corrispondenze su 24 con F1DB

**Corrispondenza punti scuderie**

10 corrispondenze su 10 con F1DB

**Significato di GARA.laps**

Numero di giri effettivi del Gran Premio

**Attributi prestazionali Sprint**

polePosition e fastestLap sempre false; pitStops sempre mancante

Queste verifiche costituiscono la base empirica della revisione ER-03. Sono riportate sulla base del feedback del gruppo, senza dichiarare di aver effettuato una nuova ispezione indipendente dei CSV.

## **11. Modifiche rispetto alla versione ER-02**

| Aspetto                        | ER-02                           | ER-03                                  |
| ------------------------------ | ------------------------------- | -------------------------------------- |
| Entità fondamentali            | 3                               | Invariate                              |
| Entità associativa             | RISULTATO                       | Invariata                              |
| Attributi complessivi          | 30                              | Invariati                              |
| Chiave primaria composta       | Proposta                        | Verificata dal gruppo                  |
| sessionType                    | RACE e SPRINT_RACE negli esempi | **GP e SPRINT**                        |
| Punti mancanti                 | Conservati come NULL            | NULL nei dati, zero nelle aggregazioni |
| GARA.laps                      | Giri programmati                | Giri effettivi                         |
| Statistiche pole position      | Sessioni pertinenti             | Esclusivamente GP                      |
| Statistiche giri veloci        | Non esplicitamente limitate     | Esclusivamente GP                      |
| Statistiche pit stop           | Non esplicitamente limitate     | Esclusivamente GP                      |
| Valori mancanti                | Gestione generale               | Gestione distinta per attributo        |
| Integrità del dataset          | Da verificare                   | Verifiche comunicate dal gruppo        |
| Confronto con classifiche F1DB | Non documentato                 | Corrispondenza del 100% dei punti      |

La revisione non modifica la struttura del modello, ma ne migliora la correttezza semantica e la corrispondenza con i dati effettivamente disponibili.

## **12. Limiti del modello**

Lo schema è adeguato agli obiettivi delle due dashboard, pur presentando alcuni limiti legati al dataset:

- L'analisi è circoscritta alla stagione 2024.
- Le statistiche sulle pole position, sui giri veloci e sui pit stop delle Sprint non sono ricavabili in modo attendibile.
- I cambi di scuderia possono essere ricostruiti attraverso i risultati, ma non attraverso informazioni contrattuali.
- I valori mancanti possono ridurre la completezza di alcuni indicatori prestazionali.
- Non sono disponibili informazioni sufficienti per analisi dettagliate giro per giro, di telemetria o della durata dei pit stop.

Questi limiti non richiedono l'introduzione di ulteriori entità, considerando gli obiettivi stabiliti.

## **13. Riepilogo definitivo ER-03**

Entità fondamentali

# **3**

Entità associative

# **1**

Relazioni 1:N

# **3**

Attributi complessivi

# **30**

Chiavi primarie

# **4**

Chiavi esterne

# **3**

Identificativo dell'entità RISULTATO

**(raceId, driverId, sessionType)**

Dominio di sessionType

**GP**

**SPRINT**

La versione definitiva **ER-03** mantiene una corrispondenza diretta con i quattro CSV elaborati, garantisce la distinzione tra Gran Premi e Sprint, consente la rappresentazione dei cambi di scuderia e recepisce le verifiche effettuate dal gruppo.

Non vengono introdotte ulteriori entità, attributi non disponibili o statistiche aggregate ridondanti. Il modello risulta pertanto adeguato alla rappresentazione dei dati e alla realizzazione delle due dashboard previste dal progetto universitario.
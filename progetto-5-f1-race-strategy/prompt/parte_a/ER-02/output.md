# **Progettazione dello schema E-R – Formula 1 Performance Analytics 2024**

## **1. Obiettivo e struttura generale**

Considerando la struttura effettiva del dataset F1DB e l'obiettivo di realizzare due dashboard dedicate alle prestazioni dei piloti e delle scuderie, la soluzione più appropriata consiste nell'utilizzare **tre entità fondamentali e un'entità associativa**.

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

L'entità RISULTATO rappresenta la prestazione di un determinato pilota, per una determinata scuderia, in una specifica sessione di gara.

**Composizione dei risultati**

# **479**

Gran Premi

# **120**

Sprint

79,97%20,03%

Non è necessario introdurre un'entità STAGIONE, poiché il dataset è circoscritto al 2024 e l'anno è già presente tra gli attributi delle gare.

Non è neppure necessario introdurre un'entità SESSIONE: è sufficiente utilizzare l'attributo `sessionType` per distinguere Gran Premi e Sprint.

## **2. Entità, attributi e identificativi**

Per mantenere la corrispondenza con il dataset originale, vengono conservati i nomi degli attributi presenti nei CSV.

### **2.1 Entità PILOTA**

Rappresenta ciascun pilota presente nel dataset.

| Attributo            | Tipo    | Descrizione                             |
| -------------------- | ------- | --------------------------------------- |
| **id (PK)**          | Stringa | Identificativo univoco del pilota       |
| name                 | Stringa | Nome completo                           |
| abbreviation         | Stringa | Abbreviazione del nome                  |
| nationalityCountryId | Stringa | Identificativo del paese di nazionalità |

**Identificativo:** `id`

Non viene inserito un riferimento diretto alla scuderia, perché un pilota può gareggiare per squadre differenti durante la stessa stagione.

### **2.2 Entità SCUDERIA**

Rappresenta ciascuna scuderia presente nel dataset.

| Attributo   | Tipo    | Descrizione                             |
| ----------- | ------- | --------------------------------------- |
| **id (PK)** | Stringa | Identificativo univoco della scuderia   |
| name        | Stringa | Nome della scuderia                     |
| countryId   | Stringa | Identificativo del paese della scuderia |

**Identificativo:** `id`

Non vengono memorizzati punti totali, vittorie, podi o posizioni in classifica, poiché queste informazioni possono essere ricavate dai risultati.

### **2.3 Entità GARA**

Rappresenta un appuntamento del calendario di Formula 1, comprendente il Gran Premio ed eventualmente la Sprint.

| Attributo      | Tipo    | Descrizione                       |
| -------------- | ------- | --------------------------------- |
| **id (PK)**    | Intero  | Identificativo univoco della gara |
| year           | Intero  | Anno della stagione               |
| round          | Intero  | Numero progressivo nel calendario |
| date           | Data    | Data del Gran Premio              |
| grandPrixName  | Stringa | Denominazione del Gran Premio     |
| circuitId      | Stringa | Identificativo del circuito       |
| laps           | Intero  | Numero di giri previsto per il GP |
| sprintRaceDate | Data    | Data dell'eventuale Sprint        |

**Identificativo:** `id`

L'attributo `sprintRaceDate` può assumere valore NULL quando il weekend non prevede una Sprint.

### **2.4 Entità associativa RISULTATO**

Rappresenta il collegamento tra pilota, scuderia e gara, memorizzando le prestazioni ottenute nella singola sessione.

| Attributo             | Tipo     | Descrizione                                           |
| --------------------- | -------- | ----------------------------------------------------- |
| **raceId (PK, FK)**   | Intero   | Identificativo della gara                             |
| **driverId (PK, FK)** | Stringa  | Identificativo del pilota                             |
| constructorId (FK)    | Stringa  | Identificativo della scuderia                         |
| **sessionType (PK)**  | Stringa  | Tipologia di sessione: GP o Sprint                    |
| positionNumber        | Intero   | Posizione finale numerica                             |
| positionText          | Stringa  | Rappresentazione testuale del risultato               |
| gridPositionNumber    | Intero   | Posizione numerica di partenza                        |
| gridPositionText      | Stringa  | Rappresentazione testuale della posizione di partenza |
| points                | Decimale | Punti ottenuti                                        |
| laps                  | Intero   | Giri completati dal pilota                            |
| positionsGained       | Intero   | Posizioni guadagnate o perse                          |
| reasonRetired         | Stringa  | Eventuale motivo del ritiro                           |
| pitStops              | Intero   | Numero di soste ai box                                |
| polePosition          | Booleano | Indicatore della pole position                        |
| fastestLap            | Booleano | Indicatore del giro più veloce                        |

**Identificativo composto:**

\\[ PK=(raceId,\ driverId,\ sessionType) \\]

La presenza di `sessionType` nella chiave primaria è fondamentale per distinguere i due risultati che uno stesso pilota può ottenere durante un weekend.

`constructorId` non deve essere incluso nella chiave primaria, perché si assume che un pilota possa rappresentare una sola scuderia all'interno della medesima sessione.

I tipi indicati sono quelli proposti per l'implementazione del database; la codifica concreta dei valori dovrà essere verificata durante l'importazione dei CSV.

## **3. Schema E-R concettuale**

Il modello concettuale prevede quattro entità collegate attraverso tre relazioni binarie:

- **OTTiene:** collega PILOTA a RISULTATO.
- **RAPPRESENTA:** collega RISULTATO a SCUDERIA.
- **RIGUARDA:** collega RISULTATO a GARA.

L'entità associativa RISULTATO permette di rappresentare contemporaneamente chi ha gareggiato, per quale scuderia, in quale appuntamento e in quale sessione.

### **Schema concettuale E-R**

Entità fondamentali

Entità associativa

## **4. Relazioni e cardinalità minime e massime**

| Relazione   | Prima entità   | Seconda entità  | Tipo |
| ----------- | -------------- | --------------- | ---- |
| Ottiene     | PILOTA (0,N)   | RISULTATO (1,1) | 1:N  |
| Rappresenta | SCUDERIA (0,N) | RISULTATO (1,1) | 1:N  |
| Riguarda    | GARA (0,N)     | RISULTATO (1,1) | 1:N  |

**PILOTA – RISULTATO**

Un pilota può ottenere zero o più risultati. Ogni risultato deve essere associato a uno e un solo pilota.

**SCUDERIA – RISULTATO**

Una scuderia può essere associata a zero o più risultati, ottenuti anche da piloti differenti. Ogni risultato deve essere associato a una e una sola scuderia.

**GARA – RISULTATO**

Una gara può essere associata a zero o più risultati, appartenenti sia al Gran Premio sia alla Sprint. Ogni risultato deve riguardare una e una sola gara.

### **Motivazione delle cardinalità minime**

È stata scelta una cardinalità minima pari a zero per le tre entità fondamentali, in modo da consentire l'inserimento delle informazioni anagrafiche prima del caricamento dei risultati.

Se si volesse rappresentare esclusivamente un dataset storico completo, imponendo che tutte le entità fondamentali abbiano almeno un risultato, sarebbe possibile adottare cardinalità (1,N).

Le cardinalità minime dell'entità RISULTATO sono invece obbligatoriamente pari a uno: un risultato non può esistere senza pilota, scuderia e gara.

## **5. Rappresentazione grafica completa con attributi**

Il seguente diagramma utilizza la notazione Crow's Foot e comprende tutti gli attributi disponibili nei quattro CSV, evidenziando chiavi primarie ed esterne.

\#chatgpt-mermaid-\_r_2sv\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_2sv\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_2sv\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_2sv\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_2sv\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_2sv\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_2sv\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_2sv\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_2sv\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_2sv\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_2sv\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_2sv\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_2sv\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_2sv\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_2sv\_ p{margin:0;}#chatgpt-mermaid-\_r_2sv\_ .entityBox{fill:rgb(19, 33, 54);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_2sv\_ .relationshipLabelBox{fill:rgb(48, 48, 48);opacity:0.7;background-color:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_2sv\_ .relationshipLabelBox rect{opacity:0.5;}#chatgpt-mermaid-\_r_2sv\_ .labelBkg{background-color:rgba(48, 48, 48, 0.5);}#chatgpt-mermaid-\_r_2sv\_ .edgeLabel{background-color:rgb(14, 14, 14);}#chatgpt-mermaid-\_r_2sv\_ .edgeLabel .label rect{fill:rgb(14, 14, 14);}#chatgpt-mermaid-\_r_2sv\_ .edgeLabel .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_2sv\_ .edgeLabel .label{fill:rgb(31, 78, 148);font-size:14px;}#chatgpt-mermaid-\_r_2sv\_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_2sv\_ .edge-pattern-dashed{stroke-dasharray:8,8;}#chatgpt-mermaid-\_r_2sv\_ .node rect,#chatgpt-mermaid-\_r_2sv\_ .node circle,#chatgpt-mermaid-\_r_2sv\_ .node ellipse,#chatgpt-mermaid-\_r_2sv\_ .node polygon{fill:rgb(19, 33, 54);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-\_r_2sv\_ .relationshipLine{stroke:rgb(175, 175, 175);stroke-width:1px;fill:none;}#chatgpt-mermaid-\_r_2sv\_ .marker{fill:none!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_2sv\_ [data-look=neo].labelBkg{background-color:rgba(48, 48, 48, 0.5);}#chatgpt-mermaid-\_r_2sv\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_2sv\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_2sv\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_2sv\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_2sv\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_2sv\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_2sv\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_2sv\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_2sv\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_2sv\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_2sv\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_2sv\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_2sv\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_2sv\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_2sv\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_2sv\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_2sv\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_2sv\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}PILOTAstringidPKstringnamestringabbreviationstringnationalityCountryIdRISULTATOintraceIdPK,FKstringdriverIdPK,FKstringconstructorIdFKstringsessionTypePKintpositionNumberstringpositionTextintgridPositionNumberstringgridPositionTextdecimalpointsintlapsintpositionsGainedstringreasonRetiredintpitStopsbooleanpolePositionbooleanfastestLapSCUDERIAstringidPKstringnamestringcountryIdGARAintidPKintyearintrounddatedatestringgrandPrixNamestringcircuitIdintlapsdatesprintRaceDateottienerappresentata_incomprende

PK = Primary Key (chiave primaria). FK = Foreign Key (chiave esterna). I tre attributi contrassegnati come PK in RISULTATO costituiscono un'unica chiave primaria composta.

## **6. Schema relazionale**

La traduzione dello schema E-R nel modello relazionale produce quattro tabelle, in corrispondenza diretta con i quattro file CSV disponibili.

### **PILOTA**

(id, name, abbreviation, nationalityCountryId)

### **SCUDERIA**

(id, name, countryId)

### **GARA**

(id, year, round, date, grandPrixName, circuitId, laps, sprintRaceDate)

### **RISULTATO**

(raceId, driverId, constructorId, sessionType, positionNumber, positionText, gridPositionNumber, gridPositionText, points, laps, positionsGained, reasonRetired, pitStops, polePosition, fastestLap)

Gli attributi sottolineati costituiscono le chiavi primarie delle rispettive tabelle.

### **6.1 Vincoli di integrità referenziale**

| Chiave esterna          | Riferimento |
| ----------------------- | ----------- |
| RISULTATO.raceId        | GARA.id     |
| RISULTATO.driverId      | PILOTA.id   |
| RISULTATO.constructorId | SCUDERIA.id |

### **6.2 Vincoli di integrità aggiuntivi**

| Vincolo              | Descrizione                                                                         |
| -------------------- | ----------------------------------------------------------------------------------- |
| PRIMARY KEY          | Unicità degli identificativi                                                        |
| FOREIGN KEY          | Esistenza del pilota, della scuderia e della gara associati                         |
| NOT NULL             | Obbligatorio per i quattro attributi di collegamento e identificazione di RISULTATO |
| CHECK su year        | Valore pari a 2024                                                                  |
| CHECK su sessionType | Soltanto i due valori effettivi che identificano GP e Sprint nel CSV                |
| UNIQUE (year, round) | Unicità del round all'interno della stagione                                        |
| Coerenza Sprint      | Un risultato Sprint deve riferirsi a una gara che prevede tale sessione             |

L'ultimo vincolo richiede un controllo tra tabelle, realizzabile durante l'importazione oppure attraverso un trigger nel database.

### **6.3 Gestione dei valori mancanti**

Gli attributi prestazionali non devono essere obbligatori quando il dato non è disponibile o non è applicabile.

| Attributo          | Valore NULL ammesso |
| ------------------ | ------------------- |
| raceId             |                     |
| driverId           |                     |
| constructorId      |                     |
| sessionType        |                     |
| positionNumber     |                     |
| positionText       |                     |
| gridPositionNumber |                     |
| gridPositionText   |                     |
| points             |                     |
| laps               |                     |
| positionsGained    |                     |
| reasonRetired      |                     |
| pitStops           |                     |
| polePosition       |                     |
| fastestLap         |                     |

È importante non sostituire automaticamente i valori mancanti con zero, poiché uno zero può avere un significato prestazionale effettivo.

Ad esempio, un pilota con zero punti ha partecipato senza ottenere punti, mentre un valore NULL indica che l'informazione non è disponibile.

Analogamente, un ritiro non implica necessariamente l'assenza di una posizione numerica: occorre conservare quanto riportato dal dataset.

## **7. Verifica del funzionamento dello schema**

Per verificare la correttezza concettuale del modello, vengono considerati quattro casi rappresentativi. Gli esempi seguenti utilizzano identificativi e valori illustrativi, non record estratti dai CSV.

### **Caso 1 – Gran Premio senza Sprint**

Un pilota disputa un Gran Premio durante un weekend tradizionale.

| raceId | driverId | constructorId | sessionType | points |
| ------ | -------- | ------------- | ----------- | ------ |
| 101    | pilota-a | scuderia-a    | RACE        | 25     |

**Verifica superata**

Il risultato viene identificato univocamente dalla chiave `(101, pilota-a, RACE)`.

### **Caso 2 – Gran Premio e Sprint nello stesso weekend**

Un pilota disputa entrambe le sessioni.

**Gara 102**

Weekend con Sprint

SPRINT_RACE

# **8 punti**

Pilota A

Scuderia A

RACE

# **25 punti**

Pilota A

Scuderia A

**Totale weekend**

# **33 punti**

| raceId | driverId | sessionType |
| ------ | -------- | ----------- |
| 102    | pilota-a | SPRINT_RACE |
| 102    | pilota-a | RACE        |

**Verifica superata**

I due risultati hanno lo stesso identificativo della gara e del pilota, ma un diverso `sessionType`. Pertanto, non si verifica alcuna violazione della chiave primaria.

La precedente chiave composta da soli `raceId` e `driverId` non sarebbe stata sufficiente.

### **Caso 3 – Cambio di scuderia durante la stagione**

Un pilota disputa alcune gare con una scuderia e successivamente cambia squadra.

| raceId | driverId | constructorId | points |
| ------ | -------- | ------------- | ------ |
| 101    | pilota-a | scuderia-a    | 10     |
| 103    | pilota-a | scuderia-b    | 15     |

**Verifica superata**

Il riferimento alla scuderia è memorizzato nel singolo risultato. Di conseguenza, i punti vengono attribuiti correttamente alla squadra per cui il pilota gareggiava in quella specifica sessione.

Il pilota mantiene lo stesso identificativo e non è necessario modificare i risultati precedenti né duplicare la sua anagrafica.

### **Caso 4 – Ritiro o dato prestazionale mancante**

Un pilota si ritira per un problema tecnico e il dataset non riporta una posizione finale numerica.

| Attributo      | Valore di esempio |
| -------------- | ----------------- |
| raceId         | 104               |
| driverId       | pilota-a          |
| constructorId  | scuderia-a        |
| sessionType    | RACE              |
| positionNumber | NULL              |
| positionText   | DNF               |
| points         | 0                 |
| reasonRetired  | Engine            |
| laps           | 32                |

**Verifica superata**

Il risultato rimane valido anche in assenza della posizione finale numerica, poiché tale attributo non appartiene alla chiave primaria e può assumere valore NULL.

## **8. Modifiche rispetto alla versione precedente**

| Elemento                | Versione precedente  | Nuova versione                     |
| ----------------------- | -------------------- | ---------------------------------- |
| Numero di entità        | 5                    | **4**                              |
| Entità STAGIONE         | Presente             | Eliminata                          |
| Entità GRAN_PREMIO      | Solo GP              | GARA, comprendente anche la Sprint |
| Chiave di RISULTATO     | Gara + Pilota        | Gara + Pilota + Sessione           |
| ID pilota               | Intero               | Stringa                            |
| ID scuderia             | Intero               | Stringa                            |
| ID gara                 | Intero               | Intero                             |
| Gestione Sprint         | Non prevista         | Prevista                           |
| Cambi di scuderia       | Previsti             | Confermati                         |
| Attributi anagrafici    | Generici             | Corrispondenti ai CSV              |
| Attributi prestazionali | Limitati             | Tutti quelli disponibili           |
| Valori mancanti         | Parzialmente gestiti | Gestiti esplicitamente             |
| Statistiche aggregate   | Calcolate            | Calcolate                          |

La modifica più significativa riguarda l'introduzione di `sessionType` nella chiave primaria. Senza questa modifica, i risultati delle Sprint entrerebbero in conflitto con quelli dei Gran Premi.

Vengono inoltre eliminati gli attributi precedentemente ipotizzati ma non disponibili nel dataset, come la data di nascita del pilota, e non vengono introdotte entità separate per circuiti, nazioni o sessioni.

## **9. Utilizzo dello schema per le due dashboard**

Lo schema proposto consente di ricavare gli indicatori prestazionali mediante operazioni di aggregazione, filtraggio e raggruppamento.

### **Dashboard piloti**

Raggruppamento per driverId

- Punti totali
- Vittorie
- Podi
- Pole position
- Giri veloci
- Posizione media di arrivo
- Posizioni guadagnate
- Numero di ritiri
- Numero di pit stop
- Andamento dei punti
- Prestazioni GP e Sprint

### **Dashboard scuderie**

Raggruppamento per constructorId

- Punti totali
- Classifica per punti
- Vittorie
- Podi
- Pole position
- Giri veloci
- Confronto tra piloti
- Numero di ritiri
- Numero di pit stop
- Andamento dei punti
- Prestazioni GP e Sprint

### **Calcolo degli indicatori**

| Indicatore           | Operazione                                                            |
| -------------------- | --------------------------------------------------------------------- |
| Punti totali         | Somma di `points`                                                     |
| Vittorie GP          | Conteggio di `positionNumber = 1` nei GP                              |
| Podi GP              | Conteggio delle posizioni da 1 a 3 nei GP                             |
| Vittorie Sprint      | Conteggio di `positionNumber = 1` nelle Sprint                        |
| Pole position        | Conteggio dei valori veri di `polePosition` nelle sessioni pertinenti |
| Giri veloci          | Conteggio dei valori veri di `fastestLap`                             |
| Posizione media      | Media di `positionNumber` sui valori disponibili                      |
| Posizioni guadagnate | Somma o media di `positionsGained`                                    |
| Pit stop             | Somma di `pitStops`                                                   |
| Ritiri               | Conteggio secondo lo stato e il motivo del ritiro                     |
| Andamento temporale  | Aggregazione e somma cumulativa dei punti in ordine cronologico       |

Per costruire correttamente l'andamento temporale, è possibile utilizzare `date` per i Gran Premi e `sprintRaceDate` per le Sprint.

**Nessuno di questi indicatori aggregati deve essere memorizzato nelle tabelle**, poiché può essere calcolato dinamicamente in funzione dei filtri selezionati dall'utente.

## **10. Limiti dello schema proposto**

La semplicità del modello comporta alcune limitazioni, accettabili considerando l'obiettivo del progetto.

| Limite                                    | Conseguenza                                                                            |
| ----------------------------------------- | -------------------------------------------------------------------------------------- |
| Dataset limitato al 2024                  | Non permette confronti tra stagioni senza nuovi dati                                   |
| Assenza dell'entità CIRCUITO              | Non consente analisi sulle caratteristiche tecniche dei circuiti                       |
| Assenza di dati giro per giro             | Non permette di studiare nel dettaglio il passo gara                                   |
| Assenza di telemetria                     | Non permette analisi di velocità, frenata e accelerazione                              |
| Assenza di dati dettagliati sui pit stop  | Permette di analizzare il numero di soste, ma non la loro durata                       |
| Assenza dello storico dei contratti       | I cambi di scuderia sono rilevabili dai risultati, non dalle date contrattuali         |
| Assenza di classifiche ufficiali separate | Eventuali rettifiche esterne ai punti delle singole sessioni non sono rappresentate    |
| Presenza di valori mancanti               | Alcuni indicatori devono essere calcolati escludendo o segnalando dati non disponibili |

### **Verifica effettiva dei dati ancora necessaria**

La struttura proposta soddisfa concettualmente i requisiti, ma non avendo ispezionato direttamente i quattro CSV, non è possibile certificare l'integrità dei 599 record.

Prima dell'implementazione occorre verificare:

- Assenza di duplicati nella chiave `(raceId, driverId, sessionType)`.
- Assenza di valori mancanti nelle chiavi primarie ed esterne.
- Corrispondenza delle chiavi esterne con le rispettive anagrafiche.
- Codifica effettiva dei valori di `sessionType`.
- Coerenza tra risultati Sprint e `sprintRaceDate`.
- Corretta interpretazione dei valori booleani.
- Identificazione dei valori mancanti negli attributi prestazionali.
- Corrispondenza dei conteggi con i 599 risultati dichiarati.

## **11. Conclusioni**

Lo schema E-R definitivo è costituito da:

Entità fondamentali

# **3**

Entità associative

# **1**

Relazioni 1:N

# **3**

Attributi complessivi

# **30**

Chiave primaria dell'entità associativa RISULTATO

**(raceId, driverId, sessionType)**

La soluzione mantiene una corrispondenza diretta tra il modello progettato e i quattro CSV, evitando ridondanze e strutture non necessarie.

La scelta di utilizzare RISULTATO come entità associativa centrale permette di rappresentare correttamente sia le prestazioni individuali sia quelle delle scuderie, distinguendo Gran Premi e Sprint e preservando lo storico delle squadre rappresentate da ciascun pilota.

**Non ritengo necessario introdurre ulteriori entità per le finalità delle due dashboard.** Le quattro entità individuate costituiscono un modello semplice, coerente ed estendibile, adeguato ai requisiti del progetto universitario.
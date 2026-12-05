# Used Car Market Analysis

_Progetto 1 – Data Science | Analisi del mercato delle auto usate_

## Introduzione e obiettivi

Il progetto studia il mercato delle auto usate attraverso tre attività complementari: la stima del prezzo delle singole vendite mediante regressione, l’individuazione di gruppi di veicoli mediante clustering e l’analisi dell’andamento temporale dei prezzi tramite l’indice mensile FRED `CUUR0000SETA02`. Le prime due attività utilizzano il dataset _Vehicle Sales Data_; la terza utilizza una serie aggregata dei prezzi al consumo di auto e camion usati negli Stati Uniti. I due dataset descrivono fenomeni a livelli di aggregazione diversi e non vengono uniti.

L’analisi esplorativa, il feature engineering e il confronto iniziale dei cinque regressori sono completati. Restano da approfondire l’ottimizzazione, la valutazione finale della regressione, il clustering e la previsione temporale.

## Analisi preliminare dei dati di vendita

Per studiare il prezzo di vendita dei veicoli usati abbiamo utilizzato il dataset _Vehicle Sales Data_, che contiene 558.837 record e 16 colonne. Ogni riga rappresenta una vendita. La variabile che vogliamo stimare mediante regressione è `sellingprice`, il prezzo di vendita espresso in dollari statunitensi (USD).

Tutti i record presentano il numero di campi previsto. Un controllo sul contenuto delle colonne ha tuttavia individuato 26 vendite in cui la data è composta soltanto da cifre e la colonna `state` contiene un codice compatibile con un identificativo del veicolo (VIN). In 22 di queste righe la colonna `vin` contiene un tipo di cambio (`automatic` o `manual`), mentre nelle altre quattro è vuota. Questi indizi di disallineamento rendono incerta anche l’interpretazione del prezzo. Altri 12 record sono privi sia del prezzo sia della data di vendita.

Abbiamo escluso i 26 record con indizi di disallineamento e le 12 vendite prive di prezzo. Dopo questi due filtri, il dataset utilizzato per l’analisi esplorativa, la regressione e il clustering contiene **558.799 vendite**.

### Distribuzione dei prezzi di vendita

![Distribuzione dei prezzi di vendita dei veicoli usati](risultati/distribuzione_prezzi.png)

_Figura 1. Distribuzione delle vendite sotto i 50.000 USD, in fasce di 2.000 USD. La barra più scura evidenzia la fascia più frequente. La nota sotto il grafico riporta quante vendite ricadono oltre la soglia visualizzata._

La fascia più frequente comprende i prezzi da 10.000 a meno di 12.000 USD e raccoglie **60.752 vendite**. La distribuzione presenta una lunga coda verso i prezzi elevati. La media, pari a 13.611,36 USD, supera la mediana di 12.100 USD, coerentemente con l’asimmetria osservata. La metà centrale delle vendite si colloca tra 6.900 e 18.200 USD, con uno scarto interquartile di 11.300 USD.

### Relazione tra lettura del contachilometri e prezzo di vendita

Abbiamo raggruppato le 558.705 vendite con `odometer` disponibile in quattro fasce di percorrenza e calcolato il prezzo mediano in ciascuna fascia. Le 94 vendite prive della lettura del contachilometri sono state escluse da questo confronto. Le soglie sono espresse nell’unità originale del dataset, la cui corrispondenza con miglia o chilometri resta da confermare.

| Lettura del contachilometri (`odometer`) | Numero di vendite | Prezzo mediano (USD) |
| ---------------------------------------- | ----------------: | -------------------: |
| Meno di 25.000                           |           118.461 |               18.400 |
| Da 25.000 a meno di 50.000               |           151.646 |               15.500 |
| Da 50.000 a meno di 100.000              |           151.329 |               10.400 |
| Da 100.000 in su                         |           137.269 |                3.900 |

Il prezzo mediano diminuisce a ogni passaggio alla fascia di percorrenza successiva, da 18.400 USD nella prima fascia a 3.900 USD nell’ultima. Per verificare quanto incidano le letture estreme, abbiamo ripetuto il confronto escludendo i valori 1 e 999.999. La mediana della prima fascia passa da 18.400 a 18.500 USD e le mediane delle altre tre fasce restano invariate. L’associazione osservata tra percorrenza e prezzo può riflettere anche differenze di anno, marca e modello tra i gruppi.

### Stato di conservazione del veicolo

Per rappresentare lo stato di conservazione del veicolo abbiamo ricavato il punteggio `condition_score` dai codici originali di `condition`. Abbiamo mantenuto i valori interi da 1 a 5 e diviso per dieci i codici a due cifre. Ad esempio, il codice `4` corrisponde a un punteggio di 4,0 e il codice `45` a un punteggio di 4,5.

Questa ricodifica è una convenzione inferita dalla distribuzione dei codici. La verifica sulle 547.005 vendite con `condition` disponibile ha restituito tutti i 41 livelli da 1,0 a 5,0, con incrementi di 0,1. Nel dataset filtrato abbiamo conservato le 11.794 celle vuote come valori mancanti.

#### Distribuzione dei punteggi di conservazione

Per approfondire le caratteristiche dello stato di conservazione abbiamo analizzato la distribuzione dei 547.005 punteggi disponibili. Le 11.794 vendite prive di questa informazione rappresentano il 2,11% del dataset filtrato.

| Statistica | Punteggio |
| ---------- | --------: |
| Minimo     |       1,0 |
| Massimo    |       5,0 |
| Media      |      3,42 |
| Mediana    |      3,60 |
| Moda       |      1,90 |

![Distribuzione dello stato di conservazione dei veicoli usati](risultati/distribuzione_condition.png)

_Figura 2. Distribuzione delle vendite nei 41 livelli dello stato di conservazione. La barra più scura evidenzia il punteggio maggiormente rappresentato._

Il punteggio medio è pari a 3,42, mentre la mediana è 3,60. Il punteggio più frequente è 1,9, con 42.276 vendite, corrispondenti al 7,73% delle osservazioni con condizione disponibile.

La distribuzione presenta un incremento particolarmente evidente in corrispondenza del punteggio 1,9, mentre i livelli compresi tra 1,1 e 1,8 sono scarsamente rappresentati. Non disponiamo di informazioni sufficienti sulle modalità di assegnazione dei punteggi per spiegare questa differenza. Abbiamo quindi mantenuto tutti i valori osservati.

#### Relazione tra stato di conservazione e prezzo di vendita

Abbiamo raggruppato le vendite per punteggio di conservazione e calcolato il prezzo mediano di ciascun gruppo, utilizzando tutti i 41 livelli disponibili.

![Prezzo mediano di vendita delle auto usate in base allo stato di conservazione](risultati/prezzo_mediano_per_condition.png)

_Figura 3. Prezzo mediano di vendita associato a ciascun punteggio di conservazione. La dimensione dei punti aumenta con il numero di vendite appartenenti al gruppo._

La seguente tabella riporta i risultati relativi ai cinque punteggi interi della scala.

| Punteggio | Numero di vendite | Prezzo mediano (USD) |
| --------: | ----------------: | -------------------: |
|       1,0 |             7.364 |                1.700 |
|       2,0 |            20.790 |                3.700 |
|       3,0 |            10.802 |               11.700 |
|       4,0 |            19.922 |               16.500 |
|       5,0 |            11.222 |               22.100 |

La tabella considera esclusivamente le vendite con punteggio esattamente uguale ai livelli interi indicati, senza includere i punteggi decimali adiacenti.

Il confronto evidenzia un’associazione generalmente positiva tra stato di conservazione e prezzo mediano di vendita. Il prezzo mediano passa da 1.700 USD per il punteggio 1,0 a 22.100 USD per il punteggio 5,0, con una differenza complessiva di 20.400 USD.

La relazione non è perfettamente crescente in tutti i livelli intermedi. Inoltre, le differenze osservate possono dipendere anche da altre caratteristiche dei veicoli, come anno, percorrenza, marca e modello.

I risultati sostengono comunque la scelta di includere lo stato di conservazione tra le variabili utilizzate per la previsione del prezzo.

#### Analisi delle vendite con stato di conservazione mancante

Abbiamo confrontato i prezzi delle vendite con punteggio disponibile e quelli delle vendite prive di tale informazione.

| Disponibilità della condizione | Vendite | Prezzo mediano (USD) |
| ------------------------------ | ------: | -------------------: |
| Disponibile                    | 547.005 |               12.300 |
| Mancante                       |  11.794 |                4.300 |

Le vendite con stato di conservazione mancante presentano un prezzo mediano inferiore di 8.000 USD, pari a circa il 65,04% in meno rispetto alle vendite con punteggio disponibile.

Questa differenza suggerisce che la disponibilità stessa dell'informazione potrebbe essere associata al valore del veicolo.

Il risultato motiva una successiva valutazione di una caratteristica binaria che distingua i punteggi osservati da quelli mancanti, oltre alla sostituzione dei valori mancanti mediante la mediana.

Non è tuttavia possibile determinare, sulla base di questo solo confronto, il meccanismo che ha generato i valori mancanti.

### Distribuzione dei veicoli per anno del modello

Abbiamo analizzato la variabile `year`, che identifica l’anno del modello del veicolo. Tutte le 558.799 vendite presentano un anno numerico, intero e positivo. Gli anni osservati sono 34 e comprendono il periodo dal 1982 al 2015.

![Distribuzione delle vendite di auto usate per anno del modello](risultati/distribuzione_anni.png)

_Figura 4. Distribuzione delle vendite per anno del modello del veicolo. La barra più scura evidenzia l’anno maggiormente rappresentato nel dataset._

L’anno più rappresentato è il 2012, con 102.313 vendite, pari al 18,31% del totale. Complessivamente, i veicoli con anno del modello compreso tra il 2012 e il 2014 rappresentano 281.541 vendite, corrispondenti al 50,38% del dataset.

La distribuzione mostra quindi una forte concentrazione delle osservazioni negli anni più recenti tra quelli disponibili. Questo aspetto è rilevante per la successiva regressione, poiché i modelli dispongono di un numero differente di esempi per ciascun anno.

### Relazione tra anno del modello e prezzo di vendita

Per studiare l’associazione tra anno del modello e prezzo abbiamo raggruppato le vendite per anno e calcolato il prezzo mediano di ciascun gruppo.

Abbiamo utilizzato la mediana per limitare l’influenza dei prezzi estremi e mantenere la coerenza con le precedenti analisi descrittive.

![Prezzo mediano di vendita delle auto usate per anno del modello](risultati/prezzo_mediano_per_anno.png)

_Figura 5. Prezzo mediano di vendita in USD per ciascun anno del modello. Ogni punto rappresenta la mediana dei prezzi delle vendite appartenenti allo stesso anno._

| Anno del modello | Numero di vendite | Prezzo mediano (USD) |
| ---------------: | ----------------: | -------------------: |
|             1990 |                49 |                  500 |
|             1995 |               711 |                  550 |
|             2000 |             5.227 |                1.300 |
|             2005 |            21.394 |                4.000 |
|             2010 |            26.485 |               10.500 |
|             2015 |             9.411 |               21.500 |

Il confronto evidenzia un’associazione generalmente positiva tra l’anno del modello e il prezzo mediano di vendita. I veicoli più recenti tendono a presentare prezzi mediani superiori rispetto a quelli più datati.

La relazione osservata non appare perfettamente lineare. Questo risultato motiva il successivo confronto tra la regressione lineare e algoritmi capaci di rappresentare relazioni non lineari.

Per gli anni meno rappresentati è necessario interpretare con cautela il prezzo mediano. Ad esempio, il 1982 presenta un prezzo mediano di 12.750 USD, calcolato però su solamente due vendite.

L’associazione osservata non misura direttamente il deprezzamento nel tempo dello stesso veicolo, poiché vengono confrontati veicoli differenti, che possono appartenere a marche, modelli e condizioni di conservazione diverse.

### Analisi delle marche e dei modelli

Abbiamo analizzato le variabili categoriche `make` e `model`, che identificano rispettivamente la marca e il modello del veicolo.

Queste caratteristiche permettono di approfondire la composizione del dataset e individuare eventuali differenze nei prezzi di vendita associate alle diverse categorie di veicoli.

#### Disponibilità e normalizzazione delle denominazioni

Prima di effettuare i raggruppamenti abbiamo verificato la presenza di valori mancanti e uniformato le denominazioni delle marche e dei modelli.

La normalizzazione consiste nella conversione dei nomi in minuscolo e nell’eliminazione degli spazi esterni e degli spazi interni ripetuti.

Ad esempio, le denominazioni `Ford` e `ford` vengono ricondotte alla stessa categoria.

| Controllo                         | Numero di vendite |
| --------------------------------- | ----------------: |
| Vendite complessive               |           558.799 |
| Marca disponibile                 |           548.498 |
| Marca mancante                    |            10.301 |
| Modello disponibile               |           548.400 |
| Modello mancante                  |            10.399 |
| Marca e modello entrambi mancanti |            10.301 |
| Coppie marca-modello complete     |           548.400 |
| Coppie marca-modello incomplete   |            10.399 |

La marca risulta mancante nell’1,84% delle vendite, mentre il modello risulta mancante nell’1,86%.

| Variabile        | Categorie originali | Categorie normalizzate |
| ---------------- | ------------------: | ---------------------: |
| Marca            |                  96 |                     66 |
| Nome del modello |                 973 |                    851 |

La normalizzazione riduce il numero di categorie delle marche del 31,25% e quello dei nomi dei modelli di circa il 12,54%.

Per identificare i singoli modelli abbiamo utilizzato la coppia marca-modello, evitando di confondere veicoli di marche differenti che potrebbero presentare la stessa denominazione.

Dopo la normalizzazione risultano 893 coppie marca-modello distinte.

Le denominazioni alternative che differiscono per caratteri diversi da maiuscole, minuscole e spazi non vengono automaticamente accorpate.

#### Marche maggiormente rappresentate

![Marche maggiormente rappresentate nelle vendite di auto usate](risultati/marche_piu_vendute.png)

_Figura 6. Le 15 marche con il maggior numero di vendite nel dataset. La barra più scura evidenzia la marca maggiormente rappresentata._

| Marca         | Vendite | Quota (%) | Prezzo mediano (USD) |
| ------------- | ------: | --------: | -------------------: |
| Ford          |  93.996 |     17,14 |               13.500 |
| Chevrolet     |  60.587 |     11,05 |               10.500 |
| Nissan        |  54.017 |      9,85 |               12.000 |
| Toyota        |  39.966 |      7,29 |               12.100 |
| Dodge         |  30.953 |      5,64 |               10.500 |
| Honda         |  27.351 |      4,99 |               11.000 |
| Hyundai       |  21.831 |      3,98 |               11.300 |
| BMW           |  20.793 |      3,79 |               20.100 |
| Kia           |  18.082 |      3,30 |               12.200 |
| Chrysler      |  17.483 |      3,19 |               10.200 |
| Mercedes-Benz |  17.141 |      3,13 |               21.000 |
| Jeep          |  15.483 |      2,82 |               13.800 |
| Infiniti      |  15.305 |      2,79 |               20.600 |
| Volkswagen    |  12.579 |      2,29 |                9.750 |
| Lexus         |  11.980 |      2,18 |               20.600 |

Le quote percentuali sono calcolate rispetto alle 548.498 vendite con marca disponibile.

Ford è la marca maggiormente rappresentata, con 93.996 vendite, pari al 17,14% delle osservazioni con marca disponibile.

Le prime 15 marche raccolgono complessivamente 457.547 vendite, corrispondenti all’83,42% delle osservazioni con marca disponibile.

La distribuzione evidenzia quindi una forte concentrazione delle vendite in un numero limitato di categorie.

Questo aspetto è rilevante per la successiva regressione, poiché i modelli potrebbero disporre di un numero di esempi molto differente per ciascuna marca.

Le frequenze osservate descrivono la composizione del dataset e non rappresentano necessariamente le quote dell’intero mercato automobilistico.

#### Confronto dei prezzi mediani per marca

Per approfondire la relazione tra marca e prezzo abbiamo calcolato il prezzo mediano delle vendite associate a ciascuna marca.

Per evitare confronti basati su pochissime osservazioni abbiamo considerato, nella classifica dei prezzi, soltanto le marche rappresentate da almeno 100 vendite.

Delle 66 marche individuate, 43 soddisfano questo criterio, mentre le altre 23 sono escluse soltanto da questo specifico confronto.

![Marche con il prezzo mediano di vendita più elevato](risultati/prezzo_mediano_per_marca.png)

_Figura 7. Le 15 marche con il prezzo mediano di vendita più elevato tra quelle rappresentate da almeno 100 vendite._

| Marca         | Numero di vendite | Prezzo mediano (USD) |
| ------------- | ----------------: | -------------------: |
| Bentley       |               116 |               62.250 |
| Maserati      |               136 |               44.550 |
| Porsche       |             1.402 |               41.000 |
| Land Rover    |             1.864 |               32.000 |
| RAM           |             4.574 |               24.400 |
| Mercedes-Benz |            17.141 |               21.000 |
| Lexus         |            11.980 |               20.600 |
| Infiniti      |            15.305 |               20.600 |
| BMW           |            20.793 |               20.100 |
| Audi          |             5.877 |               18.500 |
| Lincoln       |             5.786 |               17.100 |
| GMC           |            10.638 |               16.500 |
| Subaru        |             5.103 |               16.400 |
| Jaguar        |             1.420 |               15.900 |
| Acura         |             5.926 |               14.800 |

Bentley presenta il prezzo mediano più elevato, pari a 62.250 USD, seguita da Maserati e Porsche.

Il confronto evidenzia differenze considerevoli tra le marche presenti nel dataset.

Tali differenze non possono tuttavia essere attribuite esclusivamente alla marca, poiché possono dipendere anche dalla composizione dei gruppi in termini di modello, anno, percorrenza e stato di conservazione.

I risultati motivano la successiva introduzione della marca tra le caratteristiche utilizzate per la previsione del prezzo.

#### Modelli maggiormente rappresentati

Abbiamo ripetuto l’analisi delle frequenze utilizzando le coppie marca-modello.

Il confronto considera le 548.400 vendite per le quali entrambe le informazioni sono disponibili.

![Modelli di auto usate maggiormente rappresentati nelle vendite](risultati/modelli_piu_venduti.png)

_Figura 8. Le 15 coppie marca-modello con il maggior numero di vendite nel dataset._

| Marca e modello     | Vendite | Quota (%) | Prezzo mediano (USD) |
| ------------------- | ------: | --------: | -------------------: |
| Nissan Altima       |  19.349 |      3,53 |               12.100 |
| Ford F-150          |  14.479 |      2,64 |               19.000 |
| Ford Fusion         |  12.945 |      2,36 |               12.700 |
| Toyota Camry        |  12.549 |      2,29 |               12.700 |
| Ford Escape         |  11.893 |      2,17 |               14.900 |
| Ford Focus          |  10.399 |      1,90 |               10.100 |
| Honda Accord        |   9.155 |      1,67 |               10.800 |
| BMW 3 Series        |   8.204 |      1,50 |               17.000 |
| Chevrolet Impala    |   7.957 |      1,45 |                7.500 |
| Dodge Grand Caravan |   7.941 |      1,45 |               11.400 |
| Ford Explorer       |   7.779 |      1,42 |               22.100 |
| Honda Civic         |   7.440 |      1,36 |                9.900 |
| Infiniti G Sedan    |   7.417 |      1,35 |               20.000 |
| Toyota Corolla      |   7.360 |      1,34 |                9.900 |
| Chevrolet Malibu    |   7.146 |      1,30 |                9.500 |

Il modello maggiormente rappresentato è la Nissan Altima, con 19.349 vendite, pari al 3,53% delle osservazioni con coppia marca-modello completa.

Ford compare con cinque modelli tra i primi quindici.

Anche all’interno della stessa marca si osservano differenze rilevanti nei prezzi mediani. Ad esempio, il prezzo mediano della Ford Explorer è pari a 22.100 USD, mentre quello della Ford Focus è pari a 10.100 USD.

La differenza tra questi due modelli è di 12.000 USD.

Questi risultati suggeriscono che la sola conoscenza della marca potrebbe non essere sufficiente a rappresentare la variabilità dei prezzi.

Nella successiva fase di regressione valuteremo quindi il contributo predittivo delle variabili categoriche relative alla marca e al modello, tenendo conto dell’elevato numero di categorie e della presenza di valori mancanti.

### Analisi delle tipologie di carrozzeria

Abbiamo analizzato la variabile categorica `body`, che descrive la tipologia di carrozzeria del veicolo.

L’obiettivo è studiare la composizione del dataset e confrontare le distribuzioni dei prezzi di vendita associate alle differenti categorie.

#### Disponibilità e normalizzazione delle categorie

Come per le variabili relative a marca e modello, abbiamo uniformato le denominazioni delle carrozzerie convertendole in minuscolo ed eliminando gli spazi esterni e quelli interni ripetuti.

| Controllo                       | Risultato |
| ------------------------------- | --------: |
| Vendite complessive             |   558.799 |
| Carrozzeria disponibile         |   545.604 |
| Carrozzeria mancante            |    13.195 |
| Percentuale di valori mancanti  |     2,36% |
| Categorie originali distinte    |        86 |
| Categorie normalizzate distinte |        45 |

La normalizzazione riduce il numero di categorie del 47,67%, senza eliminare alcuna vendita.

L’analisi delle denominazioni evidenzia differenti livelli di dettaglio nella classificazione delle carrozzerie.

Ad esempio, oltre alla categoria generica `sedan`, sono presenti denominazioni specifiche come `g sedan`. Analogamente, sono presenti diverse denominazioni relative alle configurazioni della cabina dei pick-up, come `crew cab`, `double cab` e `supercrew`.

Per questa fase esplorativa abbiamo mantenuto separate le categorie normalizzate.

La presenza di denominazioni con significato simile motiva una successiva valutazione della possibilità di costruire macro-categorie omogenee durante la preparazione delle caratteristiche predittive.

#### Distribuzione delle vendite per carrozzeria

![Tipologie di carrozzeria maggiormente rappresentate](risultati/carrozzerie_piu_vendute.png)

_Figura 9. Le 15 categorie di carrozzeria con il maggior numero di vendite nel dataset. La barra più scura evidenzia la categoria maggiormente rappresentata._

| Carrozzeria  | Vendite | Quota (%) |
| ------------ | ------: | --------: |
| Sedan        | 241.332 |     44,23 |
| SUV          | 143.844 |     26,36 |
| Hatchback    |  26.237 |      4,81 |
| Minivan      |  25.529 |      4,68 |
| Coupe        |  17.752 |      3,25 |
| Crew Cab     |  16.394 |      3,00 |
| Wagon        |  16.128 |      2,96 |
| Convertible  |  10.476 |      1,92 |
| SuperCrew    |   9.033 |      1,66 |
| G Sedan      |   7.417 |      1,36 |
| SuperCab     |   5.311 |      0,97 |
| Regular Cab  |   4.850 |      0,89 |
| Van          |   4.528 |      0,83 |
| Extended Cab |   4.507 |      0,83 |
| Quad Cab     |   4.095 |      0,75 |

Le percentuali sono calcolate rispetto alle 545.604 vendite con carrozzeria disponibile.

Le categorie `sedan` e `suv` rappresentano complessivamente 385.176 vendite, pari a circa il 70,60% delle osservazioni con carrozzeria disponibile.

Le prime 15 categorie raccolgono invece 537.433 vendite, corrispondenti al 98,50%.

La distribuzione mostra quindi una forte concentrazione delle osservazioni in un numero limitato di categorie.

#### Confronto dei prezzi mediani

Per confrontare i prezzi delle diverse carrozzerie abbiamo calcolato il prezzo mediano di vendita di ciascuna categoria.

Come nell’analisi delle marche, abbiamo limitato la classifica dei prezzi mediani alle categorie con almeno 100 vendite.

Delle 45 categorie normalizzate, 28 soddisfano questo criterio.

![Carrozzerie con il prezzo mediano di vendita più elevato](risultati/prezzo_mediano_per_carrozzeria.png)

_Figura 10. Le 15 categorie con il prezzo mediano di vendita più elevato tra quelle rappresentate da almeno 100 vendite._

| Carrozzeria   | Vendite | Prezzo mediano (USD) |
| ------------- | ------: | -------------------: |
| Mega Cab      |     111 |               28.600 |
| CrewMax Cab   |     565 |               26.400 |
| G Convertible |     323 |               25.800 |
| Double Cab    |   1.601 |               24.100 |
| SuperCrew     |   9.033 |               23.300 |
| CTS Coupe     |     158 |               22.550 |
| G Coupe       |   1.593 |               22.400 |
| Crew Cab      |  16.394 |               21.200 |
| G Sedan       |   7.417 |               20.000 |
| E-Series Van  |   1.823 |               20.000 |
| Van           |   4.528 |               16.200 |
| Genesis Coupe |     294 |               15.400 |
| SUV           | 143.844 |               15.100 |
| Quad Cab      |   4.095 |               14.000 |
| Convertible   |  10.476 |               13.900 |

La categoria `mega cab` presenta il prezzo mediano più elevato, pari a 28.600 USD.

Questo risultato deve essere interpretato considerando la numerosità relativamente ridotta del gruppo, costituito da 111 vendite.

Le differenze osservate tra le categorie possono dipendere anche da altre caratteristiche dei veicoli, come marca, modello, anno, percorrenza e stato di conservazione.

#### Analisi della distribuzione dei prezzi mediante boxplot

Per approfondire il confronto tra le carrozzerie non ci siamo limitati al prezzo mediano, ma abbiamo analizzato anche la dispersione dei prezzi.

Abbiamo utilizzato il boxplot, una rappresentazione grafica che permette di confrontare la posizione e la dispersione di più distribuzioni.

La scatola del boxplot è delimitata dal primo quartile (Q1) e dal terzo quartile (Q3) e contiene il 50% centrale delle osservazioni.

La linea interna rappresenta la mediana.

La differenza tra il terzo e il primo quartile definisce lo scarto interquartile:

IQR = Q3 - Q1

Un valore più elevato dell’IQR indica una maggiore dispersione della parte centrale della distribuzione.

![Distribuzione dei prezzi di vendita nelle carrozzerie più rappresentate](risultati/boxplot_prezzi_carrozzerie.png)

_Figura 11. Boxplot dei prezzi di vendita nelle dieci categorie di carrozzeria più frequenti, ordinate per prezzo mediano decrescente. Gli outlier non sono visualizzati per migliorare la leggibilità, ma rimangono inclusi nelle statistiche._

| Carrozzeria | Q1 (USD) | Mediana (USD) | Q3 (USD) | IQR (USD) |
| ----------- | -------: | ------------: | -------: | --------: |
| SuperCrew   |   15.700 |        23.300 |   27.900 |    12.200 |
| Crew Cab    |   13.400 |        21.200 |   28.300 |    14.900 |
| G Sedan     |   18.100 |        20.000 |   21.800 |     3.700 |
| SUV         |    8.100 |        15.100 |   22.000 |    13.900 |
| Convertible |    6.600 |        13.900 |   23.750 |    17.150 |
| Coupe       |    5.400 |        13.700 |   21.400 |    16.000 |
| Minivan     |    5.200 |        11.400 |   17.500 |    12.300 |
| Sedan       |    6.600 |        11.000 |   14.600 |     8.000 |
| Hatchback   |    6.700 |         9.900 |   12.600 |     5.900 |
| Wagon       |    3.700 |         8.800 |   14.300 |    10.600 |

Tra le dieci categorie analizzate, `convertible` presenta lo scarto interquartile maggiore, pari a 17.150 USD.

La categoria `g sedan` presenta invece lo scarto interquartile minore, pari a 3.700 USD.

Una possibile interpretazione è che le categorie più specifiche possano comprendere veicoli maggiormente omogenei rispetto alle categorie generiche, che includono marche e modelli differenti.

Il confronto tra `sedan` e `suv` evidenzia una differenza sia nel prezzo mediano sia nella dispersione dei prezzi.

I SUV presentano un prezzo mediano di 15.100 USD e uno scarto interquartile di 13.900 USD, mentre le berline presentano un prezzo mediano di 11.000 USD e uno scarto interquartile di 8.000 USD.

#### Individuazione degli outlier

Per individuare i prezzi anomali rispetto alla distribuzione di ciascuna categoria abbiamo utilizzato la regola di Tukey.

Sono considerati outlier statistici i valori esterni all’intervallo delimitato da:

- limite inferiore: Q1 - 1,5 × IQR;
- limite superiore: Q3 + 1,5 × IQR.

| Carrozzeria | Vendite | Outlier | Quota (%) |
| ----------- | ------: | ------: | --------: |
| SuperCrew   |   9.033 |      76 |      0,84 |
| Crew Cab    |  16.394 |      53 |      0,32 |
| G Sedan     |   7.417 |      22 |      0,30 |
| SUV         | 143.844 |   2.319 |      1,61 |
| Convertible |  10.476 |     488 |      4,66 |
| Coupe       |  17.752 |     715 |      4,03 |
| Minivan     |  25.529 |       5 |      0,02 |
| Sedan       | 241.332 |  10.769 |      4,46 |
| Hatchback   |  26.237 |     686 |      2,61 |
| Wagon       |  16.128 |     182 |      1,13 |

La categoria `convertible` presenta la percentuale più elevata di outlier, pari al 4,66%.

Abbiamo mantenuto tutte le osservazioni, poiché la presenza di un valore estremo non rappresenta necessariamente un errore di registrazione.

#### Analisi delle carrozzerie mancanti

Abbiamo confrontato i prezzi delle vendite con carrozzeria disponibile e mancante.

| Disponibilità della carrozzeria | Vendite | Prezzo mediano (USD) |
| ------------------------------- | ------: | -------------------: |
| Disponibile                     | 545.604 |               12.250 |
| Mancante                        |  13.195 |                5.500 |

Le vendite con carrozzeria mancante presentano un prezzo mediano inferiore di 6.750 USD, corrispondente a circa il 55,10% in meno.

Analogamente a quanto osservato per lo stato di conservazione, anche la disponibilità della carrozzeria sembra essere associata al valore dei veicoli.

Questo risultato motiva il mantenimento dell’informazione relativa ai valori mancanti durante la preparazione delle variabili predittive.

Il confronto non consente tuttavia di stabilire il meccanismo che ha generato i dati mancanti.

### Analisi del tipo di trasmissione

Abbiamo analizzato la variabile categorica `transmission`, che identifica il tipo di cambio del veicolo.

L’obiettivo è studiare la distribuzione delle trasmissioni, confrontare i prezzi delle auto automatiche e manuali e verificare se le differenze osservate persistono considerando separatamente gli anni dei modelli.

#### Disponibilità e qualità dei dati

Come per le precedenti variabili categoriche, abbiamo uniformato le denominazioni convertendole in minuscolo ed eliminando gli spazi esterni e quelli interni ripetuti.

A differenza delle marche e delle carrozzerie, la variabile `transmission` presenta soltanto due categorie, denominate `automatic` e `manual`, già uniformi nel dataset originale.

| Controllo                      | Risultato |
| ------------------------------ | --------: |
| Vendite complessive            |   558.799 |
| Trasmissione disponibile       |   493.448 |
| Trasmissione mancante          |    65.351 |
| Percentuale di valori mancanti |    11,69% |
| Categorie originali            |         2 |
| Categorie normalizzate         |         2 |
| Categorie inattese             |         0 |

#### Distribuzione delle vendite per trasmissione

![Distribuzione delle vendite di auto usate per tipo di trasmissione](risultati/distribuzione_trasmissione.png)

_Figura 12. Distribuzione delle vendite per tipo di trasmissione, comprendendo separatamente le osservazioni con informazione mancante._

| Trasmissione | Vendite | Quota sul totale (%) |
| ------------ | ------: | -------------------: |
| Automatico   | 475.904 |                85,17 |
| Manuale      |  17.544 |                 3,14 |
| Mancante     |  65.351 |                11,69 |
| Totale       | 558.799 |               100,00 |

Considerando soltanto le 493.448 vendite con trasmissione disponibile, il cambio automatico rappresenta il 96,44% delle osservazioni, mentre il cambio manuale rappresenta il restante 3,56%.

La distribuzione evidenzia un forte squilibrio nella numerosità delle due categorie.

Questo aspetto è rilevante per la successiva regressione, poiché i modelli disporranno di molti più esempi relativi ai veicoli automatici rispetto a quelli manuali.

#### Confronto delle distribuzioni dei prezzi

Per confrontare i prezzi associati alle differenti trasmissioni abbiamo calcolato media, mediana, quartili e scarto interquartile.

| Trasmissione | Media (USD) | Mediana (USD) | Q1 (USD) | Q3 (USD) | IQR (USD) |
| ------------ | ----------: | ------------: | -------: | -------: | --------: |
| Automatico   |   13.540,41 |        12.100 |    6.900 |   18.000 |    11.100 |
| Manuale      |   11.211,45 |         8.600 |    3.800 |   15.500 |    11.700 |
| Mancante     |   14.772,30 |        13.500 |    8.000 |   19.800 |    11.800 |

![Distribuzione dei prezzi di vendita per tipo di trasmissione](risultati/boxplot_prezzi_trasmissione.png)

_Figura 13. Boxplot dei prezzi di vendita per tipo di trasmissione. Le categorie sono ordinate per prezzo mediano decrescente. Gli outlier non sono visualizzati, ma rimangono inclusi nelle statistiche descrittive._

Il prezzo mediano delle auto automatiche è pari a 12.100 USD, mentre quello delle auto manuali è pari a 8.600 USD.

La differenza tra le mediane è di 3.500 USD, corrispondente a un prezzo mediano superiore del 40,70% rispetto alle auto manuali.

Gli scarti interquartili risultano invece relativamente simili tra le tre categorie, indicando una dispersione comparabile della parte centrale delle distribuzioni.

#### Confronto tra automatico e manuale per anno del modello

Le differenze osservate nel confronto complessivo potrebbero dipendere non soltanto dalla trasmissione, ma anche da altre caratteristiche dei veicoli.

Per approfondire questo aspetto abbiamo confrontato i prezzi mediani dei veicoli automatici e manuali appartenenti allo stesso anno del modello.

Abbiamo incluso soltanto gli anni rappresentati da almeno 100 vendite per ciascun tipo di cambio.

Questa scelta permette di limitare i confronti basati su gruppi scarsamente rappresentati.

Dei 34 anni presenti nel dataset, 19 soddisfano il criterio adottato.

![Confronto dei prezzi mediani tra cambio automatico e manuale per anno del modello](risultati/prezzo_trasmissione_per_anno.png)

_Figura 14. Confronto dei prezzi mediani delle auto automatiche e manuali per anno del modello, considerando soltanto gli anni con almeno 100 vendite per ciascun tipo di trasmissione._

| Anno | Vendite automatico | Vendite manuale | Mediana automatico (USD) | Mediana manuale (USD) | Differenza (USD) |
| ---: | -----------------: | --------------: | -----------------------: | --------------------: | ---------------: |
| 1997 |              1.189 |             151 |                      800 |                 1.000 |             -200 |
| 1998 |              1.713 |             158 |                      900 |                 1.100 |             -200 |
| 1999 |              2.623 |             237 |                    1.000 |                 1.300 |             -300 |
| 2000 |              4.162 |             371 |                    1.300 |                 1.450 |             -150 |
| 2001 |              5.184 |             456 |                    1.550 |                 1.700 |             -150 |
| 2002 |              7.908 |             567 |                    2.000 |                 2.100 |             -100 |
| 2003 |             10.933 |             774 |                    2.700 |                 2.700 |                0 |
| 2004 |             14.464 |             961 |                    3.500 |                 3.600 |             -100 |
| 2005 |             18.436 |             959 |                    4.000 |                 4.000 |                0 |
| 2006 |             23.155 |           1.216 |                    5.200 |                 5.100 |              100 |
| 2007 |             26.533 |           1.282 |                    6.700 |                 6.000 |              700 |
| 2008 |             26.981 |           1.347 |                    8.000 |                 7.600 |              400 |
| 2009 |             17.687 |             857 |                    8.700 |                 7.600 |            1.100 |
| 2010 |             22.540 |             986 |                   10.250 |                10.800 |             -550 |
| 2011 |             40.835 |           1.308 |                   14.500 |                13.100 |            1.400 |
| 2012 |             86.583 |           2.164 |                   14.100 |                12.750 |            1.350 |
| 2013 |             85.935 |           2.009 |                   14.500 |                15.400 |             -900 |
| 2014 |             69.040 |           1.369 |                   17.355 |                18.000 |             -645 |
| 2015 |              8.108 |             141 |                   21.600 |                26.900 |           -5.300 |

La differenza riportata nella tabella è ottenuta sottraendo il prezzo mediano delle auto manuali da quello delle auto automatiche.

| Risultato del confronto      | Numero di anni |
| ---------------------------- | -------------: |
| Mediana automatico superiore |              6 |
| Mediana manuale superiore    |             11 |
| Mediane uguali               |              2 |
| Totale anni confrontabili    |             19 |

Il confronto per anno evidenzia un risultato differente rispetto all’analisi complessiva.

Nonostante le auto automatiche presentino un prezzo mediano complessivo superiore, le auto manuali risultano associate a prezzi mediani più elevati in 11 dei 19 anni confrontabili.

Questo risultato mostra come l’aggregazione delle osservazioni possa influenzare l’interpretazione della relazione tra trasmissione e prezzo.

L’anno del modello rappresenta quindi una caratteristica da considerare congiuntamente al tipo di trasmissione.

Il confronto non permette comunque di isolare l’effetto della trasmissione sul prezzo, poiché all’interno dello stesso anno possono essere presenti differenze di marca, modello, percorrenza e stato di conservazione.

#### Analisi delle trasmissioni mancanti

Abbiamo confrontato i prezzi delle vendite con trasmissione disponibile e quelli delle vendite prive di tale informazione.

| Disponibilità della trasmissione | Vendite | Prezzo mediano (USD) |
| -------------------------------- | ------: | -------------------: |
| Disponibile                      | 493.448 |               12.000 |
| Mancante                         |  65.351 |               13.500 |

Le vendite con trasmissione mancante presentano un prezzo mediano superiore di 1.500 USD, pari al 12,50% rispetto alle vendite con trasmissione disponibile.

Questo risultato è differente rispetto a quanto osservato per lo stato di conservazione e la carrozzeria, per i quali l’assenza del dato era associata a prezzi mediani inferiori.

L’analisi suggerisce quindi l’importanza di valutare separatamente i valori mancanti delle diverse caratteristiche.

Durante la preparazione delle feature verrà valutato il mantenimento di una categoria specifica per le trasmissioni mancanti, anziché attribuire automaticamente a tali vendite il tipo di cambio più frequente.

Non è possibile determinare il meccanismo che ha generato i dati mancanti sulla base del solo confronto dei prezzi.

### Analisi geografica delle vendite

Abbiamo analizzato la variabile categorica `state`, che identifica il codice geografico associato alla vendita del veicolo.

L’obiettivo è studiare la distribuzione geografica delle osservazioni e confrontare i prezzi e le caratteristiche dei veicoli nelle differenti aree.

#### Disponibilità e identificazione dei codici geografici

Tutte le 558.799 vendite presentano un codice geografico disponibile.

Abbiamo uniformato la scrittura dei codici convertendoli in minuscolo ed eliminando eventuali spazi superflui.

| Controllo                     | Risultato |
| ----------------------------- | --------: |
| Vendite complessive           |   558.799 |
| Codice geografico disponibile |   558.799 |
| Codice geografico mancante    |         0 |
| Codici originali distinti     |        38 |
| Codici normalizzati distinti  |        38 |
| Varianti di scrittura         |         0 |

Il confronto con un dizionario contenente i codici dei 50 stati americani e del Distretto di Columbia ha permesso di riconoscere 33 codici.

I cinque codici rimanenti corrispondono alle denominazioni standard di quattro province canadesi e di Porto Rico.

| Codice | Area geografica | Vendite |
| ------ | --------------- | ------: |
| ON     | Ontario         |   3.442 |
| PR     | Porto Rico      |   2.725 |
| QC     | Québec          |   1.245 |
| AB     | Alberta         |     928 |
| NS     | Nuova Scozia    |      61 |
| Totale |                 |   8.401 |

La presenza di questi codici indica che il dataset non è limitato ai soli stati americani.

| Area geografica   | Vendite |
| ----------------- | ------: |
| Stati USA         | 550.398 |
| Province canadesi |   5.676 |
| Porto Rico        |   2.725 |
| Totale            | 558.799 |

Non abbiamo eliminato le vendite associate ai codici esterni al dizionario iniziale.

Per garantire l’omogeneità del confronto tra stati americani, i grafici successivi considerano soltanto le vendite associate ai codici riconosciuti dal dizionario statunitense.

#### Distribuzione delle vendite per stato

![Stati americani con il maggior numero di vendite](risultati/vendite_per_stato.png)

_Figura 15. I 15 stati americani con il maggior numero di vendite nel dataset. La barra più scura evidenzia lo stato maggiormente rappresentato._

| Stato          | Numero di vendite |
| -------------- | ----------------: |
| Florida        |            82.945 |
| California     |            73.148 |
| Pennsylvania   |            53.907 |
| Texas          |            45.913 |
| Georgia        |            34.750 |
| New Jersey     |            27.784 |
| Illinois       |            23.478 |
| North Carolina |            21.845 |
| Ohio           |            21.575 |
| Tennessee      |            20.895 |
| Missouri       |            16.013 |
| Michigan       |            15.511 |
| Nevada         |            12.685 |
| Virginia       |            12.025 |
| Maryland       |            11.157 |

La Florida è lo stato maggiormente rappresentato, con 82.945 vendite, seguita dalla California con 73.148 vendite.

I primi 15 stati raccolgono complessivamente 473.631 vendite, pari all’86,05% delle osservazioni associate ai codici degli stati USA.

La distribuzione evidenzia quindi una forte concentrazione geografica delle osservazioni.

Le frequenze ottenute descrivono la composizione del dataset e non rappresentano necessariamente le quote effettive del mercato automobilistico.

#### Confronto dei prezzi mediani per stato

Per approfondire le differenze geografiche abbiamo calcolato il prezzo mediano delle vendite associate a ciascuno stato.

Abbiamo limitato il confronto agli stati rappresentati da almeno 100 vendite.

Dei 33 stati riconosciuti, 31 soddisfano questo criterio. Oklahoma e Alabama risultano esclusi soltanto da questo specifico confronto.

![Stati americani con il prezzo mediano di vendita più elevato](risultati/prezzo_mediano_per_stato.png)

_Figura 16. I 15 stati americani con il prezzo mediano più elevato tra quelli rappresentati da almeno 100 vendite._

| Stato        | Vendite | Prezzo mediano (USD) |
| ------------ | ------: | -------------------: |
| Tennessee    |  20.895 |               16.000 |
| Colorado     |   7.775 |               14.500 |
| Pennsylvania |  53.907 |               14.200 |
| Michigan     |  15.511 |               13.900 |
| Illinois     |  23.478 |               13.900 |
| Nevada       |  12.685 |               13.500 |
| Missouri     |  16.013 |               13.200 |
| Washington   |   7.416 |               13.100 |
| Minnesota    |   9.429 |               12.500 |
| Florida      |  82.945 |               12.500 |
| Ohio         |  21.575 |               12.500 |
| Wisconsin    |   9.851 |               12.300 |
| California   |  73.148 |               12.200 |
| New Jersey   |  27.784 |               12.200 |
| Hawaii       |   1.237 |               11.750 |

Il Tennessee presenta il prezzo mediano più elevato, pari a 16.000 USD.

Gli stati con prezzo mediano inferiore sono riportati nella seguente tabella.

| Stato          | Vendite | Prezzo mediano (USD) |
| -------------- | ------: | -------------------: |
| New Mexico     |     171 |                3.100 |
| Massachusetts  |   6.729 |                5.200 |
| Maryland       |  11.157 |                5.900 |
| Virginia       |  12.025 |                6.800 |
| North Carolina |  21.845 |                7.300 |

La differenza tra il prezzo mediano del Tennessee e quello del New Mexico è pari a 12.900 USD.

Questo confronto deve essere interpretato considerando anche le differenti numerosità e caratteristiche dei veicoli presenti nei gruppi.

#### Distribuzione dei prezzi mediante boxplot

Abbiamo utilizzato i boxplot per confrontare le distribuzioni dei prezzi nei dieci stati con il maggior numero di vendite.

![Distribuzione dei prezzi negli stati americani maggiormente rappresentati](risultati/boxplot_prezzi_per_stato.png)

_Figura 17. Boxplot dei prezzi nei dieci stati maggiormente rappresentati, ordinati per prezzo mediano decrescente. Gli outlier non sono visualizzati, ma rimangono inclusi nelle statistiche._

| Stato          | Q1 (USD) | Mediana (USD) | Q3 (USD) | IQR (USD) |
| -------------- | -------: | ------------: | -------: | --------: |
| Tennessee      |   10.800 |        16.000 |   22.600 |    11.800 |
| Pennsylvania   |   10.200 |        14.200 |   20.000 |     9.800 |
| Illinois       |   10.000 |        13.900 |   19.000 |     9.000 |
| Florida        |    7.100 |        12.500 |   18.500 |    11.400 |
| Ohio           |    6.700 |        12.500 |   19.000 |    12.300 |
| California     |    6.900 |        12.200 |   19.250 |    12.350 |
| New Jersey     |    7.500 |        12.200 |   17.800 |    10.300 |
| Texas          |    6.600 |        11.700 |   17.700 |    11.100 |
| Georgia        |    6.200 |        11.400 |   17.100 |    10.900 |
| North Carolina |    3.500 |         7.300 |   12.100 |     8.600 |

Tra i dieci stati analizzati, la California presenta lo scarto interquartile maggiore, pari a 12.350 USD.

Il North Carolina presenta invece lo scarto interquartile minore, pari a 8.600 USD.

Il confronto evidenzia differenze sia nella posizione sia nella dispersione delle distribuzioni.

#### Confronto delle caratteristiche dei veicoli per stato

Per approfondire l’interpretazione delle differenze geografiche abbiamo confrontato anche l’anno mediano del modello e la lettura mediana del contachilometri.

| Stato          | Anno mediano | Odometer mediano | Prezzo mediano (USD) |
| -------------- | -----------: | ---------------: | -------------------: |
| Florida        |         2012 |           45.925 |               12.500 |
| California     |         2012 |           53.435 |               12.200 |
| Pennsylvania   |         2012 |           40.658 |               14.200 |
| Texas          |         2011 |           59.942 |               11.700 |
| Georgia        |         2011 |           60.140 |               11.400 |
| New Jersey     |         2012 |           44.707 |               12.200 |
| Illinois       |         2012 |         34.824,5 |               13.900 |
| North Carolina |         2008 |           99.036 |                7.300 |
| Ohio           |         2012 |           48.559 |               12.500 |
| Tennessee      |         2012 |           37.754 |               16.000 |
| Missouri       |         2012 |           42.313 |               13.200 |
| Michigan       |         2012 |         51.181,5 |               13.900 |
| Nevada         |         2012 |           48.264 |               13.500 |
| Virginia       |         2008 |           96.996 |                6.800 |
| Maryland       |         2007 |           98.416 |                5.900 |

La mediana della percorrenza viene calcolata utilizzando soltanto le letture disponibili, senza effettuare imputazioni.

Gli stati caratterizzati da prezzi mediani inferiori, come Maryland, Virginia e North Carolina, presentano anche anni mediani del modello meno recenti e letture mediane del contachilometri più elevate.

Il Tennessee, che presenta il prezzo mediano maggiore tra gli stati ammessi al confronto, è caratterizzato da un anno mediano pari al 2012 e da una lettura mediana del contachilometri pari a 37.754.

Questi risultati suggeriscono che le differenze geografiche dei prezzi possano essere associate anche alla diversa composizione dei veicoli presenti nei singoli stati.

Non è quindi possibile attribuire direttamente alla localizzazione le differenze osservate.

Durante la successiva regressione verrà valutato il contributo predittivo della variabile `state` congiuntamente alle altre caratteristiche dei veicoli.

#### Rappresentazione geografica mediante mappe tematiche

Per approfondire la distribuzione geografica delle vendite abbiamo realizzato due mappe tematiche degli Stati Uniti, denominate mappe coropletiche.

Questa tecnica di visualizzazione permette di associare a ciascuna area geografica un colore la cui intensità dipende dal valore della variabile rappresentata.

Per ottenere i confini geografici degli stati abbiamo utilizzato i Cartographic Boundary Files del 2024, in scala 1:20.000.000, messi a disposizione dallo United States Census Bureau.

I confini geografici vengono utilizzati esclusivamente come supporto cartografico. Le informazioni relative alle vendite e ai prezzi provengono invece dal dataset Vehicle Sales Data.

Il collegamento tra i dati delle vendite e le geometrie geografiche viene effettuato attraverso i codici identificativi degli stati.

##### Copertura geografica

| Controllo                                                 | Risultato |
| --------------------------------------------------------- | --------: |
| Vendite complessive                                       |   558.799 |
| Vendite rappresentate nella mappa delle frequenze         |   550.398 |
| Vendite escluse per area geografica                       |     8.401 |
| Percentuale di vendite rappresentate                      |    98,50% |
| Geometrie disponibili, incluso il Distretto di Columbia   |        51 |
| Stati con almeno una vendita                              |        33 |
| Aree senza osservazioni, incluso il Distretto di Columbia |        18 |
| Stati con almeno 100 vendite                              |        31 |
| Stati con meno di 100 vendite                             |         2 |

Le mappe rappresentano esclusivamente i 50 stati americani e il Distretto di Columbia.

Le vendite associate alle province canadesi e a Porto Rico non vengono rappresentate, ma rimangono incluse nel dataset filtrato.

##### Mappa geografica delle frequenze di vendita

![Distribuzione geografica delle vendite di auto usate negli Stati Uniti](risultati/mappa_vendite_usa.png)

_Figura 18. Mappa tematica del numero di vendite di auto usate per stato americano. L’intensità della colorazione blu aumenta all’aumentare del numero di osservazioni._

La mappa utilizza una scala cromatica lineare che associa i colori più intensi agli stati con il maggior numero di vendite.

Gli stati privi di osservazioni sono rappresentati in grigio, distinguendoli dagli stati con un numero ridotto di vendite.

La Florida, con 82.945 vendite, rappresenta lo stato maggiormente presente nel dataset, seguita dalla California con 73.148 vendite.

La rappresentazione geografica permette di individuare la concentrazione delle osservazioni in specifiche aree degli Stati Uniti.

Tale concentrazione descrive la composizione del dataset e non necessariamente la distribuzione effettiva dell’intero mercato americano delle auto usate.

##### Mappa geografica dei prezzi mediani

![Distribuzione geografica dei prezzi mediani delle auto usate negli Stati Uniti](risultati/mappa_prezzi_mediani_usa.png)

_Figura 19. Mappa tematica dei prezzi mediani di vendita per stato americano. L’intensità della colorazione verde aumenta all’aumentare del prezzo mediano._

La seconda mappa rappresenta il prezzo mediano delle vendite associate a ciascuno stato.

Coerentemente con l’analisi geografica precedente, sono rappresentati mediante la scala cromatica soltanto gli stati con almeno 100 vendite.

Gli stati con un numero di osservazioni inferiore alla soglia adottata vengono rappresentati con un colore separato.

| Stato    | Numero di vendite |
| -------- | ----------------: |
| Alabama  |                26 |
| Oklahoma |                72 |

Gli stati privi di osservazioni vengono invece rappresentati in grigio.

Tra i 31 stati ammessi al confronto, il Tennessee presenta il prezzo mediano più elevato, pari a 16.000 USD.

Il New Mexico presenta invece il prezzo mediano più basso, pari a 3.100 USD.

La rappresentazione cartografica integra i diagrammi a barre e i boxplot precedentemente realizzati, fornendo una visione spaziale delle differenze osservate.

Tali differenze possono dipendere anche dalla diversa composizione dei veicoli venduti nei singoli stati.

Non è quindi possibile attribuire direttamente alla posizione geografica le differenze nei prezzi mediani.

##### Limiti della rappresentazione cartografica

Le mappe utilizzano coordinate geografiche con una correzione approssimata delle proporzioni tra longitudine e latitudine.

Alaska e Hawaii sono rappresentate in riquadri separati, con scale differenti rispetto agli stati contigui.

La rappresentazione è finalizzata esclusivamente all’analisi descrittiva e non è destinata alla misurazione di distanze o superfici.

I confini geografici del 2024 costituiscono un supporto grafico e non rappresentano il periodo temporale delle vendite analizzate.

### Analisi multivariata delle caratteristiche dei veicoli

Dopo aver analizzato individualmente le principali caratteristiche dei veicoli, abbiamo approfondito le relazioni tra più variabili contemporaneamente.

L’analisi multivariata costituisce un collegamento tra l’analisi esplorativa dei dati e la successiva costruzione dei modelli predittivi.

Le variabili considerate sono:

- `year`: anno del modello del veicolo;
- `odometer`: lettura del contachilometri;
- `condition_score`: punteggio di conservazione normalizzato;
- `sellingprice`: prezzo effettivo di vendita.

La variabile `mmr` non viene considerata in questa fase, poiché il contributo predittivo della stima di mercato verrà valutato separatamente.

#### Disponibilità delle variabili numeriche

| Variabile         | Valori disponibili | Valori mancanti |
| ----------------- | -----------------: | --------------: |
| `year`            |            558.799 |               0 |
| `odometer`        |            558.705 |              94 |
| `condition_score` |            547.005 |          11.794 |
| `sellingprice`    |            558.799 |               0 |

Delle 558.799 vendite complessive, 546.976 presentano tutte e quattro le variabili disponibili, mentre 11.823 presentano almeno un valore mancante.

In particolare, 65 vendite presentano contemporaneamente la percorrenza e lo stato di conservazione mancanti.

Durante questa fase non abbiamo effettuato imputazioni dei valori mancanti.

Per ciascuna analisi sono state utilizzate le osservazioni che presentano tutte le variabili richieste dal relativo confronto.

#### Relazione tra anno del modello e percorrenza

Per studiare la relazione tra anno del modello e percorrenza abbiamo utilizzato un diagramma a dispersione, denominato scatter plot.

Questa rappresentazione permette di osservare la distribuzione congiunta di due variabili numeriche e individuare eventuali relazioni, concentrazioni di osservazioni e valori estremi.

![Relazione tra anno del modello e percorrenza](risultati/scatter_anno_percorrenza.png)

_Figura 20. Diagramma a dispersione dell’anno del modello e della lettura del contachilometri._

Per migliorare la leggibilità dei diagrammi a dispersione abbiamo limitato graficamente la rappresentazione della percorrenza a 300.000.

Questa scelta permette di osservare più chiaramente la distribuzione principale dei veicoli, evitando che pochi valori estremi comprimano la rappresentazione.

Nessuna osservazione è stata eliminata dal dataset.

Delle 558.705 osservazioni con entrambe le variabili disponibili, abbiamo selezionato un campione casuale di 20.000 vendite senza reinserimento.

Il campionamento è stato effettuato utilizzando un seme casuale fisso, pari a 42, per garantire la riproducibilità della rappresentazione.

La selezione del campione riguarda esclusivamente la visualizzazione grafica e non comporta modifiche al dataset.

La relazione negativa osservata viene quantificata nella successiva sezione dedicata alle correlazioni.

#### Relazione tra anno e stato di conservazione

Per approfondire la relazione tra anno del modello e stato di conservazione abbiamo suddiviso i veicoli in cinque fasce temporali.

Per ciascuna fascia sono stati calcolati i quartili e la mediana dei punteggi di conservazione disponibili.

![Distribuzione dello stato di conservazione per anno del modello](risultati/boxplot_condizione_per_anno.png)

_Figura 21. Boxplot dei punteggi di conservazione nelle cinque fasce dell’anno del modello._

| Fascia di anno | Vendite |   Q1 | Mediana |   Q3 |  IQR |
| -------------- | ------: | ---: | ------: | ---: | ---: |
| Prima del 2000 |   8.714 | 1,90 |    2,00 | 2,30 | 0,40 |
| 2000-2004      |  48.218 | 1,90 |    2,30 | 2,90 | 1,00 |
| 2005-2009      | 126.272 | 2,10 |    2,80 | 3,50 | 1,40 |
| 2010-2012      | 175.917 | 3,00 |    3,70 | 4,20 | 1,20 |
| 2013-2015      | 187.884 | 3,50 |    4,10 | 4,50 | 1,00 |

Il punteggio mediano di conservazione aumenta progressivamente passando dalle fasce degli anni meno recenti a quelle più recenti.

In particolare, i veicoli precedenti al 2000 presentano un punteggio mediano pari a 2,00, mentre i veicoli appartenenti alla fascia 2013-2015 presentano una mediana pari a 4,10.

Il risultato suggerisce una relazione positiva tra anno del modello e stato di conservazione.

La fascia 2005-2009 presenta lo scarto interquartile maggiore, pari a 1,40.

La relazione tra le due variabili dovrà essere considerata durante la costruzione dei modelli di regressione, valutando anche eventuali problemi di multicollinearità.

#### Relazione tra percorrenza e stato di conservazione

Abbiamo utilizzato un secondo diagramma a dispersione per approfondire la relazione tra lettura del contachilometri e punteggio di conservazione.

![Relazione tra percorrenza e stato di conservazione](risultati/scatter_percorrenza_condizione.png)

_Figura 22. Diagramma a dispersione della lettura del contachilometri e del punteggio di conservazione._

Le osservazioni con entrambe le variabili disponibili sono 546.976.

Anche in questo caso abbiamo utilizzato un campione casuale riproducibile di 20.000 vendite per limitare la sovrapposizione dei punti nella rappresentazione grafica.

Le bande orizzontali riflettono i livelli discreti del punteggio. La relazione negativa viene quantificata nella successiva analisi delle correlazioni.

#### Analisi congiunta del prezzo, dell’anno e della percorrenza

Per studiare simultaneamente tre variabili abbiamo utilizzato una heatmap.

La heatmap rappresenta una matrice nella quale l’intensità del colore di ciascuna cella dipende dal valore numerico associato.

In questo caso, le righe rappresentano le fasce dell’anno del modello, le colonne rappresentano le fasce di percorrenza e il colore rappresenta il prezzo mediano delle vendite appartenenti alla combinazione delle due categorie.

Ciascuna cella riporta anche il numero di osservazioni utilizzate.

Per limitare i confronti basati su gruppi scarsamente rappresentati abbiamo adottato una soglia minima di 100 vendite per cella.

![Prezzo mediano per anno del modello e percorrenza](risultati/heatmap_prezzo_anno_percorrenza.png)

_Figura 23. Heatmap dei prezzi mediani per fascia dell’anno del modello e percorrenza._

L’analisi utilizza 558.705 osservazioni valide.

Tutte le 20 combinazioni delle fasce raggiungono la soglia minima stabilita.

| Anno del modello | 0-24.999 | 25.000-49.999 | 50.000-99.999 | 100.000 e oltre |
| ---------------- | -------: | ------------: | ------------: | --------------: |
| Prima del 2000   |      425 |         3.100 |         1.400 |             800 |
| 2000-2004        |    1.000 |         7.100 |         4.100 |           2.200 |
| 2005-2009        |   10.350 |        13.000 |         8.600 |           4.900 |
| 2010-2012        |   16.700 |        15.900 |        11.400 |           8.300 |
| 2013-2015        |   19.000 |        15.375 |        12.100 |          10.600 |

I valori riportati nella tabella rappresentano i prezzi mediani di vendita espressi in USD.

All’interno di ciascuna fascia di percorrenza il prezzo mediano aumenta passando dalle fasce degli anni meno recenti a quelle più recenti.

Per le fasce 2010-2012 e 2013-2015 si osserva inoltre una riduzione progressiva del prezzo mediano all’aumentare della percorrenza.

Per le prime tre fasce di anno emerge invece un comportamento differente.

I veicoli con una lettura del contachilometri inferiore a 25.000 presentano un prezzo mediano inferiore rispetto ai veicoli appartenenti alla fascia immediatamente successiva.

Una possibile spiegazione riguarda la presenza di letture anomale del contachilometri, già individuate durante le precedenti analisi.

Tale ipotesi richiede tuttavia una verifica specifica e non può essere confermata sulla base della sola heatmap.

#### Analisi congiunta del prezzo, della percorrenza e dello stato di conservazione

Abbiamo realizzato una seconda heatmap per studiare il prezzo mediano in funzione della percorrenza e dello stato di conservazione.

I punteggi di conservazione sono stati suddivisi in quattro fasce.

![Prezzo mediano per condizione e percorrenza](risultati/heatmap_prezzo_condizione_percorrenza.png)

_Figura 24. Heatmap dei prezzi mediani per fascia di conservazione e percorrenza._

L’analisi considera 546.976 osservazioni valide.

Tutte le 16 combinazioni delle fasce raggiungono la soglia minima di 100 vendite.

| Condizione | 0-24.999 | 25.000-49.999 | 50.000-99.999 | 100.000 e oltre |
| ---------- | -------: | ------------: | ------------: | --------------: |
| 1,0-1,9    |    9.600 |        10.100 |         5.800 |           2.200 |
| 2,0-2,9    |   13.800 |        12.700 |         8.600 |           3.700 |
| 3,0-3,9    |   17.100 |        14.600 |        11.000 |           6.000 |
| 4,0-5,0    |   19.700 |        17.600 |        13.500 |           8.500 |

I valori rappresentano i prezzi mediani di vendita espressi in USD.

In tutte le fasce di percorrenza, il prezzo mediano aumenta progressivamente al migliorare dello stato di conservazione.

Ad esempio, nella fascia di percorrenza pari o superiore a 100.000, il prezzo mediano passa da 2.200 USD per la fascia di condizione peggiore a 8.500 USD per quella migliore.

La differenza è pari a 6.300 USD.

Questo risultato suggerisce che lo stato di conservazione possa fornire informazioni utili alla previsione del prezzo anche quando viene considerata la percorrenza.

L’analisi non consente tuttavia di isolare l’effetto causale delle singole caratteristiche, poiché possono essere presenti ulteriori differenze tra i veicoli appartenenti alle diverse combinazioni.

#### Considerazioni conclusive dell’analisi multivariata

L’analisi congiunta evidenzia l’importanza di considerare simultaneamente anno del modello, percorrenza e stato di conservazione.

Le rappresentazioni grafiche mostrano relazioni non sempre uniformi tra le caratteristiche dei veicoli e i prezzi di vendita.

Questi risultati motivano la successiva valutazione di modelli predittivi in grado di rappresentare anche relazioni non lineari e interazioni tra le variabili.

I diagrammi a dispersione evidenziano una relazione prevalentemente negativa tra anno del modello e percorrenza e tra percorrenza e stato di conservazione.

Per migliorare la leggibilità delle rappresentazioni abbiamo limitato graficamente la percorrenza a 300.000.

Questa scelta consente di mantenere visibile oltre il 99,8% delle osservazioni dei campioni utilizzati nei due grafici.

La presenza di bande orizzontali nel diagramma relativo alla condizione è dovuta alla natura discreta del punteggio di conservazione.

La sezione successiva quantifica la forza e la direzione di queste relazioni mediante i coefficienti di Pearson e Spearman.

### Analisi delle correlazioni

Per completare l’analisi esplorativa abbiamo calcolato i coefficienti di correlazione di Pearson e Spearman tra le quattro principali variabili numeriche.

Il coefficiente di Pearson misura la forza e la direzione della relazione lineare tra due variabili.

Il coefficiente di Spearman misura invece la relazione monotona attraverso i ranghi delle osservazioni.

Entrambi assumono valori compresi tra -1 e +1.

Un coefficiente positivo indica una relazione positiva, mentre un coefficiente negativo indica una relazione negativa.

Un coefficiente prossimo a zero non implica necessariamente l’indipendenza delle variabili.

#### Selezione delle osservazioni

Per garantire la confrontabilità dei risultati abbiamo utilizzato lo stesso insieme di osservazioni per entrambe le matrici.

| Controllo                            | Risultato |
| ------------------------------------ | --------: |
| Vendite complessive                  |   558.799 |
| Vendite complete                     |   546.976 |
| Vendite incomplete                   |    11.823 |
| Percentuale di osservazioni complete |    97,88% |

Sono state considerate soltanto le vendite con anno del modello, percorrenza, stato di conservazione e prezzo disponibili.

Non sono state effettuate imputazioni o operazioni di campionamento.

#### Matrice di correlazione di Pearson

![Matrice di correlazione di Pearson](risultati/correlazione_pearson.png)

_Figura 25. Matrice di correlazione di Pearson calcolata sulle 546.976 osservazioni complete._

| Variabile   |    Anno | Percorrenza | Condizione |  Prezzo |
| ----------- | ------: | ----------: | ---------: | ------: |
| Anno        |  1,0000 |     -0,7723 |     0,5513 |  0,5799 |
| Percorrenza | -0,7723 |      1,0000 |    -0,5389 | -0,5782 |
| Condizione  |  0,5513 |     -0,5389 |     1,0000 |  0,5388 |
| Prezzo      |  0,5799 |     -0,5782 |     0,5388 |  1,0000 |

L’anno del modello e lo stato di conservazione presentano correlazioni positive con il prezzo.

La percorrenza presenta invece una correlazione negativa con il prezzo di vendita.

La relazione lineare più intensa tra le caratteristiche dei veicoli è quella tra anno del modello e percorrenza, con un coefficiente pari a -0,7723.

Questo risultato è coerente con quanto osservato nei diagrammi a dispersione.

#### Matrice di correlazione di Spearman

![Matrice di correlazione di Spearman](risultati/correlazione_spearman.png)

_Figura 26. Matrice di correlazione di Spearman calcolata sullo stesso insieme di osservazioni utilizzato per Pearson._

| Variabile   |    Anno | Percorrenza | Condizione |  Prezzo |
| ----------- | ------: | ----------: | ---------: | ------: |
| Anno        |  1,0000 |     -0,8138 |     0,5454 |  0,6695 |
| Percorrenza | -0,8138 |      1,0000 |    -0,5648 | -0,6988 |
| Condizione  |  0,5454 |     -0,5648 |     1,0000 |  0,6167 |
| Prezzo      |  0,6695 |     -0,6988 |     0,6167 |  1,0000 |

Le correlazioni di Spearman confermano la direzione delle relazioni individuate mediante Pearson.

La relazione monotona più intensa è quella tra anno del modello e percorrenza, con un coefficiente pari a -0,8138.

#### Confronto delle correlazioni con il prezzo

![Confronto delle correlazioni delle caratteristiche con il prezzo](risultati/correlazioni_con_prezzo.png)

_Figura 27. Confronto dei coefficienti di Pearson e Spearman delle tre caratteristiche numeriche rispetto al prezzo di vendita._

| Variabile   | Pearson | Spearman |
| ----------- | ------: | -------: |
| Anno        |  0,5799 |   0,6695 |
| Percorrenza | -0,5782 |  -0,6988 |
| Condizione  |  0,5388 |   0,6167 |

Per tutte le caratteristiche considerate, Spearman restituisce coefficienti maggiori in valore assoluto rispetto a Pearson.

Le differenze osservate sono compatibili con la presenza di relazioni monotone non perfettamente lineari e con una diversa sensibilità ai valori estremi.

Questi risultati motivano la successiva valutazione di modelli predittivi non lineari, oltre alla regressione lineare.

La correlazione relativamente elevata tra anno e percorrenza suggerisce inoltre la necessità di approfondire il problema della multicollinearità.

La presenza di una correlazione elevata non comporta automaticamente l’eliminazione di una delle caratteristiche.

La loro utilità verrà valutata attraverso le prestazioni dei modelli predittivi.

#### Approfondimento delle letture estreme del contachilometri

Durante le precedenti analisi abbiamo individuato due letture particolarmente sospette del contachilometri: 1 e 999.999.

Abbiamo quindi approfondito le caratteristiche delle vendite associate a tali valori.

| Caratteristica                      | Odometer = 1 | Odometer = 999.999 |
| ----------------------------------- | -----------: | -----------------: |
| Vendite                             |        1.315 |                 72 |
| Quota sulle percorrenze disponibili |      0,2354% |            0,0129% |
| Anno mediano                        |         2004 |               2006 |
| Prezzo mediano (USD)                |        1.100 |              1.250 |
| Condizioni disponibili              |        1.212 |                 71 |
| Condizione mediana                  |         2,00 |               1,90 |

Complessivamente sono presenti 1.387 vendite associate alle due letture estreme.

Entrambi i gruppi presentano prezzi mediani particolarmente bassi e punteggi mediani di conservazione inferiori alla mediana complessiva della variabile.

Abbiamo inoltre analizzato la distribuzione delle letture estreme per fascia dell’anno del modello.

| Fascia di anno | Odometer = 1 | Odometer = 999.999 |
| -------------- | -----------: | -----------------: |
| Prima del 2000 |          201 |                  6 |
| 2000-2004      |          558 |                 18 |
| 2005-2009      |          383 |                 31 |
| 2010-2012      |           91 |                  7 |
| 2013-2015      |           82 |                 10 |
| Totale         |        1.315 |                 72 |

L’86,84% delle letture pari a 1 appartiene a veicoli precedenti al 2010.

Questa concentrazione, insieme ai prezzi e ai punteggi di conservazione osservati, suggerisce la possibilità che tali letture rappresentino valori utilizzati per indicare informazioni non correttamente registrate.

Non è tuttavia possibile confermare questa interpretazione senza ulteriori informazioni sul processo di raccolta dei dati.

#### Verifica delle anomalie nelle percorrenze basse

Nell’analisi multivariata avevamo osservato che, per le prime tre fasce dell’anno del modello, i veicoli con percorrenza inferiore a 25.000 presentavano prezzi mediani inferiori a quelli della fascia di percorrenza immediatamente successiva.

Abbiamo quindi verificato se tale comportamento potesse essere associato alla presenza delle letture pari a 1.

| Fascia di anno | Vendite sotto 25.000 | Odometer = 1 | Quota (%) |
| -------------- | -------------------: | -----------: | --------: |
| Prima del 2000 |                  232 |          201 |     86,64 |
| 2000-2004      |                  688 |          558 |     81,10 |
| 2005-2009      |                1.052 |          383 |     36,41 |
| 2010-2012      |               22.431 |           91 |      0,41 |
| 2013-2015      |               94.058 |           82 |      0,09 |

Le letture pari a 1 rappresentano una quota particolarmente elevata delle percorrenze basse nei veicoli meno recenti.

Per approfondire il fenomeno abbiamo ricalcolato i prezzi mediani escludendo temporaneamente tali letture.

![Effetto delle letture pari a 1 sui prezzi mediani](risultati/verifica_percorrenze_basse.png)

_Figura 28. Confronto dei prezzi mediani della prima fascia di percorrenza prima e dopo l’esclusione temporanea delle letture pari a 1, rispetto alla seconda fascia di percorrenza._

| Fascia di anno | Mediana originale | Mediana senza 1 | Mediana 25.000-49.999 |
| -------------- | ----------------: | --------------: | --------------------: |
| Prima del 2000 |               425 |             600 |                 3.100 |
| 2000-2004      |             1.000 |          10.150 |                 7.100 |
| 2005-2009      |            10.350 |          17.800 |                13.000 |
| 2010-2012      |            16.700 |          16.750 |                15.900 |
| 2013-2015      |            19.000 |          19.000 |                15.375 |

Tutti i prezzi sono espressi in USD.

Per la fascia 2000-2004, l’esclusione temporanea delle letture pari a 1 determina un aumento del prezzo mediano da 1.000 a 10.150 USD.

Per la fascia 2005-2009, il prezzo mediano passa invece da 10.350 a 17.800 USD.

In entrambe le fasce viene meno il comportamento anomalo osservato nella heatmap originale.

Per i veicoli precedenti al 2000, l’anomalia permane anche dopo l’esclusione.

In questo caso rimangono soltanto 31 vendite, un numero inferiore alla soglia minima di 100 osservazioni utilizzata nelle heatmap.

Il confronto deve quindi essere interpretato con particolare cautela.

L’analisi conferma che le letture pari a 1 contribuiscono in misura rilevante alle anomalie descrittive osservate in alcuni gruppi.

Non dimostra tuttavia che tali letture siano necessariamente errate.

#### Analisi di sensibilità delle correlazioni

Per valutare quanto le correlazioni dipendano dalle letture estreme del contachilometri abbiamo ricalcolato entrambe le matrici escludendo temporaneamente i valori pari a 1 e 999.999.

| Controllo                            | Risultato |
| ------------------------------------ | --------: |
| Osservazioni complete originali      |   546.976 |
| Osservazioni temporaneamente escluse |     1.283 |
| Osservazioni complete alternative    |   545.693 |

![Sensibilità delle correlazioni della percorrenza alle letture estreme](risultati/sensibilita_correlazioni_odometer.png)

_Figura 29. Confronto delle correlazioni della percorrenza con anno, condizione e prezzo prima e dopo l’esclusione temporanea delle letture estreme._

| Coppia                 | Pearson originale | Pearson alternativo | Spearman originale | Spearman alternativo |
| ---------------------- | ----------------: | ------------------: | -----------------: | -------------------: |
| Percorrenza-Anno       |           -0,7723 |             -0,7955 |            -0,8138 |              -0,8228 |
| Percorrenza-Condizione |           -0,5389 |             -0,5531 |            -0,5648 |              -0,5727 |
| Percorrenza-Prezzo     |           -0,5782 |             -0,5929 |            -0,6988 |              -0,7084 |

Dopo l’esclusione temporanea delle letture estreme, tutte le correlazioni della percorrenza aumentano in valore assoluto.

Le variazioni risultano maggiori per Pearson rispetto a Spearman.

Questo comportamento è coerente con la maggiore sensibilità di Pearson ai valori estremi osservata nel dataset.

Le variazioni complessive rimangono comunque contenute e non modificano le conclusioni generali dell’analisi delle correlazioni.

Nessuna vendita è stata eliminata definitivamente dal dataset.

La strategia di trattamento delle letture sospette verrà valutata durante la fase di feature engineering e attraverso il confronto delle prestazioni predittive.

### Considerazioni conclusive dell’analisi esplorativa

L’analisi esplorativa ha permesso di approfondire la qualità, la distribuzione e le relazioni tra le principali caratteristiche dei veicoli.

Sono state analizzate sia variabili numeriche sia variabili categoriche, utilizzando statistiche descrittive, diagrammi a barre, boxplot, scatter plot, mappe tematiche, heatmap e matrici di correlazione.

I risultati evidenziano l’importanza dell’anno del modello, della percorrenza e dello stato di conservazione nella spiegazione della variabilità osservata dei prezzi.

Le analisi categoriche suggeriscono inoltre l’utilità di valutare marca, modello, carrozzeria, trasmissione e localizzazione geografica nei successivi modelli predittivi.

Particolare attenzione è stata dedicata alla presenza dei valori mancanti e delle letture estreme del contachilometri.

Le relazioni osservate non risultano sempre perfettamente lineari.

Questa evidenza motiva il confronto tra differenti algoritmi di regressione e differenti strategie di preparazione delle caratteristiche.

L’analisi esplorativa costituisce quindi la base per la successiva fase di feature engineering e machine learning.

## Feature engineering

L’analisi esplorativa ha evidenziato la necessità
di approfondire la preparazione delle caratteristiche
utilizzate dai modelli predittivi.

L’obiettivo del feature engineering è migliorare
la qualità delle informazioni fornite ai modelli,
attraverso il trattamento dei valori mancanti,
la gestione delle anomalie, la trasformazione
delle variabili e la creazione di nuove caratteristiche.

### Gestione delle percorrenze sospette

Durante l’analisi esplorativa abbiamo individuato
1.315 vendite con lettura del contachilometri
pari a 1 e 72 vendite con lettura pari a 999.999.

Le analisi precedenti hanno evidenziato
che queste letture possono alterare
le relazioni statistiche tra percorrenza
e prezzo di vendita.

Non disponendo di informazioni sufficienti
per confermare che si tratti effettivamente
di errori di registrazione, abbiamo confrontato
differenti strategie di trattamento.

#### Strategie considerate

| Strategia | Descrizione                                                                          | Numero di feature |
| --------- | ------------------------------------------------------------------------------------ | ----------------: |
| A         | Mantenimento delle percorrenze originali                                             |                 3 |
| B         | Conversione delle letture sospette in valori mancanti e imputazione mediante mediana |                 3 |
| C         | Imputazione mediante mediana e aggiunta di un indicatore binario                     |                 4 |

La strategia A rappresenta il riferimento
rispetto al quale valutare i miglioramenti.

Nella strategia C viene introdotta la
variabile `odometer_sospetto`, che assume
valore 1 quando la lettura originale
del contachilometri è pari a 1 oppure
999.999 e valore 0 negli altri casi.

Questa caratteristica permette di conservare
l’informazione relativa alla presenza
di una lettura sospetta anche dopo
la sostituzione del valore originale.

#### Procedura di validazione

Per confrontare le tre strategie abbiamo
utilizzato lo stesso algoritmo di regressione
lineare e la precedente suddivisione
delle osservazioni per VIN.

| Insieme      | VIN distinti | Vendite |
| ------------ | -----------: | ------: |
| Training set |      440.227 | 447.030 |
| Test set     |      110.057 | 111.769 |

Il confronto è stato effettuato esclusivamente
sul training set mediante una cross-validation
a cinque fold.

Abbiamo utilizzato `GroupKFold` per garantire
che tutte le vendite associate allo stesso VIN
appartenessero al medesimo gruppo durante
ciascuna suddivisione.

| Controllo                         | Risultato |
| --------------------------------- | --------: |
| Numero di fold                    |         5 |
| Vendite di addestramento per fold |   357.624 |
| Vendite di validazione per fold   |    89.406 |
| Strategie considerate             |         3 |
| Modelli addestrati                |        15 |

Le tre strategie utilizzano esattamente
le stesse suddivisioni, in modo da garantire
la confrontabilità dei risultati.

L’imputazione viene effettuata mediante
una pipeline contenente `SimpleImputer`
e `LinearRegression`.

La mediana utilizzata per sostituire
i valori mancanti viene calcolata
esclusivamente sulle osservazioni
di addestramento del rispettivo fold.

Questa procedura evita il trasferimento
di informazioni dal gruppo di validazione
alla fase di addestramento.

Il test set non viene utilizzato per
la selezione delle strategie.

#### Previsioni out-of-fold

Per ciascuna strategia abbiamo costruito
un insieme di previsioni out-of-fold.

Ogni osservazione del training set riceve
una previsione da un modello che non ha
utilizzato tale osservazione, né altre
vendite associate allo stesso VIN,
durante l’addestramento.

Le previsioni ottenute nei cinque fold
vengono successivamente riunite per
calcolare le metriche complessive.

#### Metriche di valutazione

Per valutare le prestazioni dei modelli
abbiamo utilizzato tre metriche:

- MAE (Mean Absolute Error): misura
  l’errore assoluto medio delle previsioni;
- RMSE (Root Mean Squared Error): penalizza
  maggiormente gli errori di previsione elevati;
- R²: coefficiente di determinazione,
  utilizzato per valutare la capacità
  predittiva rispetto alla variabilità del target.

MAE e RMSE sono espressi in USD.

Il MAE rappresenta la metrica principale
utilizzata per confrontare le strategie.

#### Distribuzione delle percorrenze sospette

| Tipologia                            | Dataset completo | Training set |
| ------------------------------------ | ---------------: | -----------: |
| Odometer = 1                         |            1.315 |        1.050 |
| Odometer = 999.999                   |               72 |           55 |
| Totale letture sospette              |            1.387 |        1.105 |
| Percorrenze originariamente mancanti |               94 |           75 |

Nelle strategie B e C vengono quindi
imputate complessivamente 1.180 percorrenze
appartenenti al training set, ciascuna
utilizzando le statistiche apprese
nel rispettivo fold di addestramento.

#### Confronto delle prestazioni complessive

![Confronto delle strategie di gestione delle percorrenze sospette](risultati/confronto_strategie_percorrenza.png)

_Figura da numerare. Confronto delle metriche
MAE e RMSE ottenute mediante cross-validation
per le tre strategie considerate._

| Strategia | MAE OOF (USD) | RMSE OOF (USD) | R² OOF |
| --------- | ------------: | -------------: | -----: |
| A         |      4.999,91 |       7.319,99 | 0,4349 |
| B         |      4.995,63 |       7.301,92 | 0,4377 |
| C         |      4.995,61 |       7.301,90 | 0,4377 |

La strategia C presenta il MAE complessivo
più basso, pari a 4.995,61 USD.

Rispetto alla strategia A, la riduzione
del MAE è pari a 4,30 USD, corrispondente
allo 0,0860%.

Il miglioramento complessivo risulta
quindi contenuto.

Anche la differenza tra le strategie B
e C risulta trascurabile, essendo pari
a circa 0,02 USD.

#### Stabilità delle prestazioni

| Strategia | MAE medio | Deviazione standard MAE |
| --------- | --------: | ----------------------: |
| A         |  4.999,91 |                    3,36 |
| B         |  4.995,63 |                    3,56 |
| C         |  4.995,61 |                    3,56 |

Le deviazioni standard descrivono
la variabilità delle metriche nei cinque fold.

Tutte le strategie presentano prestazioni
relativamente stabili rispetto alle
suddivisioni utilizzate.

#### Analisi degli errori per tipo di percorrenza

Poiché le letture sospette rappresentano
una quota ridotta del dataset, il solo
MAE complessivo potrebbe non evidenziare
adeguatamente i miglioramenti ottenuti
su queste osservazioni.

Abbiamo quindi calcolato separatamente
gli errori relativi alle letture pari a 1,
alle letture pari a 999.999 e alle altre
osservazioni.

![Errore di previsione per tipo di lettura del contachilometri](risultati/errore_percorrenze_sospette.png)

_Figura da numerare. Confronto degli errori
assoluti medi delle tre strategie nei
differenti gruppi di percorrenza._

| Gruppo                    | Strategia A | Strategia B | Strategia C |
| ------------------------- | ----------: | ----------: | ----------: |
| Odometer = 1              |    7.225,68 |    5.500,37 |    5.489,24 |
| Odometer = 999.999        |   37.746,33 |    5.508,27 |    5.495,82 |
| Tutte le letture sospette |    8.744,81 |    5.500,76 |    5.489,56 |
| Altre osservazioni        |    4.990,63 |    4.994,38 |    4.994,39 |

Tutti gli errori sono espressi in USD.

La categoria delle altre osservazioni
comprende anche le percorrenze
originariamente mancanti.

L’introduzione della strategia C determina
una riduzione del MAE delle letture sospette
da 8.744,81 a 5.489,56 USD, pari
a circa il 37,23%.

Il miglioramento più rilevante riguarda
le letture pari a 999.999, per le quali
l’errore assoluto medio si riduce
di circa l’85,44%.

Per le altre osservazioni si registra
invece un lieve aumento del MAE.

Il miglioramento complessivo contenuto
è quindi riconducibile alla ridotta
numerosità delle osservazioni sospette
e al lieve peggioramento delle prestazioni
sulle altre vendite.

#### Scelta preliminare della strategia

I risultati suggeriscono l’utilità
di trattare le letture sospette
separatamente dalle percorrenze originali.

Abbiamo scelto provvisoriamente
la strategia C, che permette di conservare
l’informazione relativa alla presenza
delle letture sospette attraverso
una caratteristica binaria.

Il vantaggio rispetto alla strategia B
risulta tuttavia trascurabile per
la regressione lineare.

La scelta verrà quindi riesaminata
durante il confronto con i successivi
modelli predittivi.

Nessuna vendita è stata eliminata
dal dataset filtrato.

L’esperimento non dimostra che le
letture sospette siano necessariamente
errori di registrazione, ma evidenzia
i vantaggi predittivi ottenuti mediante
un loro trattamento alternativo.

### Gestione dei valori mancanti

L'analisi esplorativa ha evidenziato differenze
rilevanti tra i prezzi mediani dei veicoli
con informazioni disponibili e quelli
con informazioni mancanti.

La semplice imputazione mediante mediana
non permette al modello di distinguere
un valore osservato da un valore imputato.

Abbiamo quindi valutato l'introduzione
di due caratteristiche binarie:

- `condition_mancante`: assume valore 1
  quando il punteggio di conservazione
  è originariamente mancante e 0 altrimenti;
- `odometer_mancante`: assume valore 1
  quando la percorrenza è originariamente
  mancante e 0 altrimenti.

L'indicatore `odometer_mancante` viene
costruito prima del trattamento delle
percorrenze sospette, in modo da mantenere
distinte le due tipologie di informazione.

#### Strategie considerate

Tutte le strategie mantengono le quattro
caratteristiche della strategia C,
selezionata durante il precedente esperimento.

| Strategia | Condizione mancante | Percorrenza mancante | Feature |
| --------- | ------------------- | -------------------- | ------: |
| D         | No                  | No                   |       4 |
| E         | Sì                  | No                   |       5 |
| F         | No                  | Sì                   |       5 |
| G         | Sì                  | Sì                   |       6 |

La strategia D coincide con la strategia C
del precedente esperimento e costituisce
il riferimento per il confronto.

#### Procedura sperimentale

Abbiamo mantenuto invariata la suddivisione
per VIN e utilizzato esclusivamente
le 447.030 vendite del training set.

Il confronto è stato effettuato mediante
GroupKFold a cinque fold, utilizzando
le stesse suddivisioni per tutte le strategie.

L'imputazione mediante mediana viene
appresa esclusivamente sui dati
di addestramento di ciascun fold.

Sono state addestrate complessivamente
20 regressioni lineari.

Il test set non è stato utilizzato
per confrontare le strategie.

#### Distribuzione dei valori mancanti

| Gruppo                    | Vendite training | Quota (%) | Prezzo mediano (USD) |
| ------------------------- | ---------------: | --------: | -------------------: |
| Entrambi disponibili      |          437.534 |   97,8758 |               12.300 |
| Solo condizione mancante  |            9.421 |    2,1075 |                4.400 |
| Solo percorrenza mancante |               22 |    0,0049 |                3.100 |
| Entrambi mancanti         |               53 |    0,0119 |                1.000 |

Complessivamente, 9.474 osservazioni
presentano la condizione mancante
e 75 presentano la percorrenza
originariamente mancante.

Le osservazioni con almeno una
delle due caratteristiche mancanti
sono complessivamente 9.496.

La distribuzione dei prezzi mediani
conferma quanto osservato durante
l'analisi esplorativa.

I gruppi con informazioni mancanti
presentano prezzi mediani inferiori
rispetto al gruppo con entrambe
le caratteristiche disponibili.

Questa associazione suggerisce
che la disponibilità delle informazioni
possa rappresentare una caratteristica
utile alla previsione del prezzo.

#### Controllo di riproducibilità

La strategia D restituisce un MAE OOF
pari a 4.995,61 USD, coincidente,
alla precisione riportata, con quello
della precedente strategia C.

Il risultato conferma la coerenza
numerica tra i due esperimenti.

#### Confronto delle prestazioni complessive

![Confronto delle strategie di gestione dei valori mancanti](risultati/confronto_strategie_mancanti.png)

_Figura da numerare. Confronto di MAE e RMSE
delle quattro strategie di gestione
dei valori mancanti._

| Strategia | Feature | MAE OOF (USD) | RMSE OOF (USD) | R² OOF |
| --------- | ------: | ------------: | -------------: | -----: |
| D         |       4 |      4.995,61 |       7.301,90 | 0,4377 |
| E         |       5 |      4.979,06 |       7.292,23 | 0,4392 |
| F         |       5 |      4.995,61 |       7.301,90 | 0,4377 |
| G         |       6 |      4.979,06 |       7.292,23 | 0,4392 |

Le strategie E e G presentano
un miglioramento delle prestazioni
rispetto alla strategia D.

La riduzione del MAE è pari
a circa 16,55 USD, corrispondente
allo 0,3314%.

Il miglioramento viene osservato
in tutti e cinque i fold.

La strategia F non produce invece
miglioramenti apprezzabili.

L'introduzione dell'indicatore relativo
alla condizione mancante risulta quindi
utile per la regressione lineare.

#### Stabilità delle prestazioni

| Strategia | Deviazione standard MAE (USD) |
| --------- | ----------------------------: |
| D         |                          3,56 |
| E         |                          3,63 |
| F         |                          3,56 |
| G         |                          3,63 |

La variabilità del MAE tra i fold
rimane contenuta per tutte le strategie.

#### Analisi degli errori nei sottogruppi

![Errore di previsione in funzione della disponibilità delle caratteristiche](risultati/errore_valori_mancanti.png)

_Figura da numerare. Confronto del MAE
nei quattro gruppi definiti dalla
disponibilità originaria delle caratteristiche._

| Gruppo                    |    MAE D |    MAE E |    MAE F |    MAE G |
| ------------------------- | -------: | -------: | -------: | -------: |
| Entrambi disponibili      | 5.008,09 | 5.012,92 | 5.008,09 | 5.012,92 |
| Solo condizione mancante  | 4.396,51 | 3.399,45 | 4.396,51 | 3.399,43 |
| Solo percorrenza mancante | 4.934,87 | 4.970,81 | 4.934,89 | 4.961,37 |
| Entrambi mancanti         | 8.535,19 | 6.268,63 | 8.535,21 | 6.255,71 |

Tutti gli errori sono espressi in USD.

La strategia E riduce il MAE
delle osservazioni con la sola
condizione mancante di circa il 22,68%.

Per le osservazioni con entrambe
le caratteristiche mancanti,
il MAE diminuisce da 8.535,19
a 6.268,63 USD.

Considerando tutte le 9.474 vendite
con condizione mancante, il MAE
passa da 4.419,66 a 3.415,50 USD.

La riduzione è pari a circa il 22,72%.

Si osserva invece un lieve aumento
dell'errore nel gruppo con entrambe
le caratteristiche disponibili.

Il miglioramento complessivo risulta
contenuto a causa della ridotta
incidenza delle osservazioni mancanti
sul totale delle vendite.

I risultati dei gruppi con sola
percorrenza mancante ed entrambe
le caratteristiche mancanti devono
essere interpretati con cautela,
considerando le numerosità
rispettivamente pari a 22 e 53.

#### Selezione della strategia

La strategia G restituisce il MAE
minimo prima dell'arrotondamento.

Tuttavia, le prestazioni delle
strategie E e G risultano
praticamente equivalenti.

Abbiamo quindi scelto provvisoriamente
la strategia E, applicando
il principio di parsimonia.

Il modello mantiene le seguenti
cinque caratteristiche:

- `year`;
- `odometer`, trattato mediante la strategia C;
- `condition_score`;
- `odometer_sospetto`;
- `condition_mancante`.

L'indicatore `odometer_mancante`
non viene selezionato in questa fase,
poiché non determina miglioramenti
apprezzabili delle prestazioni.

La scelta potrà essere riesaminata
durante la valutazione dei modelli
predittivi non lineari.

#### Evoluzione delle prestazioni

| Modello                                             | MAE OOF (USD) |
| --------------------------------------------------- | ------------: |
| Strategia A: caratteristiche originali              |      4.999,91 |
| Strategia C: trattamento delle percorrenze sospette |      4.995,61 |
| Strategia E: indicatore della condizione mancante   |      4.979,06 |

Rispetto alla strategia A, il MAE
complessivo si riduce di 20,85 USD,
pari a circa lo 0,417%.

Il principale beneficio delle
trasformazioni introdotte riguarda
la gestione delle osservazioni
anomale e incomplete.

Nessuna vendita è stata eliminata
e il dataset filtrato non è stato modificato.

### Creazione di nuove caratteristiche numeriche

Dopo aver approfondito la gestione delle percorrenze
sospette e dei valori mancanti, abbiamo valutato
la costruzione di nuove caratteristiche numeriche
a partire dalle informazioni disponibili nel dataset.

L'obiettivo è rappresentare relazioni più complesse
tra le caratteristiche dei veicoli e il prezzo,
mantenendo invariato l'algoritmo di regressione lineare.

#### Verifica preliminare delle date di vendita

L'estrazione dell'anno di vendita dalla variabile
`saledate` ha permesso di determinare l'età
approssimativa dei veicoli al momento della vendita.

Le statistiche sono state calcolate esclusivamente
sulle 447.030 vendite del training set.

| Anno di vendita | Vendite | Quota (%) |
| --------------- | ------: | --------: |
| 2014            |  43.062 |      9,63 |
| 2015            | 403.968 |     90,37 |

L'età del veicolo viene definita come la differenza
tra l'anno di vendita e l'anno del modello:

$$
eta = anno\_vendita - anno\_modello
$$

Non disponendo della data esatta di produzione
o immatricolazione, questa caratteristica rappresenta
un'approssimazione dell'età effettiva del veicolo.

#### Statistiche descrittive dell'età

| Statistica     | Valore |
| -------------- | -----: |
| Minimo         |     -1 |
| Primo quartile |      2 |
| Mediana        |      3 |
| Media          |   4,87 |
| Terzo quartile |      7 |
| Massimo        |     33 |

| Tipologia    | Vendite | Quota (%) | Prezzo mediano (USD) |
| ------------ | ------: | --------: | -------------------: |
| Età negativa |     161 |    0,0360 |               21.250 |
| Età nulla    |  11.542 |    2,5819 |               20.400 |
| Età positiva | 435.327 |   97,3821 |               12.000 |

Tutte le età negative sono associate a veicoli
con anno del modello pari a 2015 e anno
di vendita pari a 2014.

Questo comportamento è compatibile con
la commercializzazione anticipata dei veicoli
appartenenti al model year successivo.

Abbiamo quindi deciso di mantenere tali osservazioni,
senza correggere automaticamente l'età negativa.

#### Relazione tra età e prezzo di vendita

![Relazione tra età e prezzo mediano di vendita](risultati/prezzo_mediano_per_eta.png)

_Figura da numerare. Prezzo mediano per età
del veicolo nel training set. Sono rappresentate
soltanto le età con almeno 100 osservazioni._

| Età | Vendite | Prezzo mediano (USD) |
| --- | ------: | -------------------: |
| -1  |     161 |               21.250 |
| 0   |  11.542 |               20.400 |
| 1   |  66.261 |               17.400 |
| 2   |  79.089 |               14.500 |
| 3   |  79.908 |               14.300 |
| 4   |  36.801 |               14.400 |
| 5   |  20.838 |               10.400 |
| 10  |  16.771 |                3.900 |
| 15  |   3.962 |                1.300 |
| 20  |     496 |                  550 |
| 22  |     156 |                  500 |

La relazione tra età e prezzo mediano risulta
generalmente decrescente, ma non perfettamente lineare.

La riduzione dei prezzi mediani non avviene
in modo uniforme tra le differenti età.

Per alcuni veicoli particolarmente datati
si osservano prezzi mediani più elevati.

Tali risultati sono tuttavia associati a gruppi
con numerosità molto ridotte e non permettono
di formulare conclusioni affidabili sull'eventuale
rivalutazione economica dei veicoli storici.

Il confronto è di natura trasversale e non rappresenta
l'evoluzione nel tempo del prezzo dello stesso veicolo.

#### Costruzione della percorrenza annua

Per rappresentare l'intensità di utilizzo
dei veicoli abbiamo definito la caratteristica:

$$
percorrenza\_annua =
\frac{odometer}{\max(1,eta)}
$$

Il denominatore minimo pari a 1 permette di evitare
divisioni per zero e valori negativi nei casi
in cui l'età risulti nulla o negativa.

La percorrenza annua costituisce quindi
una stima approssimativa dell'intensità di utilizzo,
non una misura annuale direttamente osservata.

Durante la verifica preliminare, le percorrenze
sospette sono state rappresentate come valori mancanti,
senza effettuare imputazioni.

| Statistica         |     Valore |
| ------------------ | ---------: |
| Valori disponibili |    445.850 |
| Valori mancanti    |      1.180 |
| Minimo             |       0,12 |
| Primo quartile     |  10.240,00 |
| Mediana            |  14.036,50 |
| Terzo quartile     |  19.809,32 |
| Media              |  16.122,73 |
| Percentile 95      |  33.338,00 |
| Percentile 99      |  45.457,34 |
| Massimo            | 223.459,00 |

Sono inoltre presenti 2.856 osservazioni
con percorrenza annua superiore a 50.000,
57 superiori a 100.000 e 3 superiori a 200.000.

Tali soglie vengono utilizzate esclusivamente
a scopo diagnostico e non comportano
l'eliminazione delle osservazioni.

L'unità di misura della percorrenza rimane
quella originale del dataset.

#### Trasformazione logaritmica della percorrenza

Abbiamo valutato la trasformazione:

$$
log\_odometer = \ln(1 + odometer)
$$

Questa trasformazione comprime le differenze
tra valori elevati della percorrenza e permette
di rappresentare una relazione non lineare
tra percorrenza originale e prezzo.

L'aggiunta di 1 rende la trasformazione definita
anche per eventuali percorrenze pari a zero.

| Statistica          |  Valore |
| ------------------- | ------: |
| Valori disponibili  | 445.850 |
| Valori mancanti     |   1.180 |
| Minimo trasformato  |  1,0986 |
| Mediana trasformata | 10,8677 |
| Massimo trasformato | 13,7954 |

Non sono stati rilevati valori infiniti.

#### Trasformazione quadratica e interazione

Per rappresentare ulteriori relazioni
non lineari abbiamo introdotto:

$$
eta\_quadrato = eta^2
$$

$$
eta\_condizione = eta \cdot condition\_score
$$

La trasformazione quadratica permette
di rappresentare una relazione curva
tra età e prezzo.

La caratteristica di interazione permette
invece di modellare un effetto dello stato
di conservazione che dipende dall'età
del veicolo, e viceversa.

#### Strategie considerate

| Strategia | Modifica rispetto alla configurazione E                     | Feature |
| --------- | ----------------------------------------------------------- | ------: |
| H         | Nessuna modifica                                            |       5 |
| I         | Sostituzione dell'anno con l'età                            |       5 |
| J         | Aggiunta della percorrenza annua                            |       6 |
| K         | Sostituzione della percorrenza con il logaritmo             |       5 |
| L         | Sostituzione dell'anno con età ed età quadratica            |       6 |
| M         | Sostituzione dell'anno con età e interazione età-condizione |       6 |
| N         | Combinazione delle trasformazioni                           |       8 |

Tutte le strategie mantengono gli indicatori
`odometer_sospetto` e `condition_mancante`.

La strategia N rappresenta una combinazione
prestabilita delle trasformazioni considerate.

#### Procedura sperimentale

Per garantire la confrontabilità dei risultati
abbiamo mantenuto la precedente suddivisione
per VIN e utilizzato GroupKFold a cinque fold.

Sono state addestrate complessivamente
35 regressioni lineari.

La pipeline comprende tre componenti:

1. SimpleImputer, per l'imputazione mediante mediana;
2. FunctionTransformer, per la costruzione delle feature;
3. LinearRegression, per la stima del prezzo.

Le mediane vengono apprese esclusivamente
sulle osservazioni di addestramento di ciascun fold.

Le trasformazioni vengono applicate dopo
l'imputazione, garantendo la coerenza matematica
tra le caratteristiche originali e quelle derivate.

Il test set non viene utilizzato
per confrontare le configurazioni.

#### Controllo di riproducibilità

La strategia H restituisce un MAE OOF
pari a 4.979,06 USD, coincidente alla precisione
riportata con quello della precedente strategia E.

La differenza rispetto al riferimento arrotondato
è pari a 0,0011 USD.

Il controllo di riproducibilità è stato superato.

#### Confronto delle prestazioni

![Confronto delle nuove caratteristiche numeriche](risultati/confronto_nuove_feature.png)

_Figura da numerare. Confronto delle metriche
MAE e RMSE delle sette strategie._

| Strategia | Feature | MAE OOF (USD) | RMSE OOF (USD) | R² OOF |
| --------- | ------: | ------------: | -------------: | -----: |
| H         |       5 |      4.979,06 |       7.292,23 | 0,4392 |
| I         |       5 |      4.981,33 |       7.294,52 | 0,4388 |
| J         |       6 |      4.938,23 |       7.254,28 | 0,4450 |
| K         |       5 |      4.878,61 |       7.230,61 | 0,4486 |
| L         |       6 |      4.948,14 |       7.273,90 | 0,4420 |
| M         |       6 |      4.920,28 |       7.256,54 | 0,4447 |
| N         |       8 |      4.814,02 |       7.189,78 | 0,4548 |

La semplice sostituzione dell'anno del modello
con l'età non determina un miglioramento.

Questo risultato può essere interpretato
considerando la concentrazione delle vendite
in un intervallo temporale molto ristretto.

La trasformazione logaritmica della percorrenza
rappresenta la modifica individuale più efficace,
riducendo il MAE senza aumentare il numero
delle caratteristiche utilizzate.

La strategia N presenta i risultati migliori
per tutte e tre le metriche considerate.

#### Contributo delle trasformazioni

![Contributo delle nuove feature alla riduzione del MAE](risultati/miglioramento_nuove_feature.png)

_Figura da numerare. Riduzione del MAE
rispetto alla strategia H._

| Strategia | Riduzione MAE (USD) | Riduzione (%) |
| --------- | ------------------: | ------------: |
| I         |               -2,27 |       -0,0456 |
| J         |               40,83 |        0,8201 |
| K         |              100,45 |        2,0175 |
| L         |               30,92 |        0,6210 |
| M         |               58,78 |        1,1806 |
| N         |              165,04 |        3,3146 |

La combinazione delle trasformazioni
determina una riduzione del MAE
pari a 165,04 USD rispetto alla strategia H.

Le strategie L e M modificano anche
la rappresentazione dell'anno del modello.

Per isolare meglio il contributo delle caratteristiche
aggiuntive è quindi opportuno confrontarle con I.

Rispetto a tale configurazione, l'età quadratica
riduce il MAE di 33,19 USD, mentre l'interazione
tra età e condizione lo riduce di 61,05 USD.

I contributi delle singole trasformazioni
non sono necessariamente additivi.

#### Stabilità delle prestazioni

| Strategia | Deviazione standard MAE (USD) |
| --------- | ----------------------------: |
| H         |                          3,63 |
| I         |                          3,83 |
| J         |                          4,58 |
| K         |                          5,90 |
| L         |                          2,89 |
| M         |                          3,79 |
| N         |                          5,91 |

La strategia N presenta un MAE inferiore
rispetto al riferimento in tutti e cinque i fold.

La variabilità delle prestazioni rimane
contenuta rispetto all'entità degli errori.

#### Analisi delle previsioni negative

La regressione lineare non impone vincoli
di positività alle previsioni.

Abbiamo quindi analizzato il numero
di prezzi negativi previsti da ciascuna strategia.

| Strategia | Previsioni negative | Quota (%) |
| --------- | ------------------: | --------: |
| H         |              13.707 |    3,0662 |
| I         |              13.702 |    3,0651 |
| J         |              13.676 |    3,0593 |
| K         |               7.605 |    1,7012 |
| L         |              10.270 |    2,2974 |
| M         |               9.329 |    2,0869 |
| N         |               4.186 |    0,9364 |

La strategia N riduce il numero
delle previsioni negative di 9.521 unità,
corrispondenti a circa il 69,46%.

Il problema non viene completamente eliminato,
ma risulta significativamente ridimensionato
in termini pratici.

Le previsioni negative non vengono corrette
durante questo esperimento, in modo da valutare
il comportamento originale delle regressioni.

#### Selezione della configurazione

Abbiamo scelto provvisoriamente la strategia N,
che presenta le migliori prestazioni complessive.

Le caratteristiche selezionate sono:

- eta_veicolo;
- log_odometer;
- condition_score;
- odometer_sospetto;
- condition_mancante;
- percorrenza_annua;
- eta_quadrato;
- eta_condizione.

La configurazione verrà utilizzata come riferimento
durante la successiva valutazione
delle caratteristiche categoriche.

La selezione definitiva dovrà considerare anche
la multicollinearità e il comportamento
dei successivi algoritmi di regressione.

#### Evoluzione complessiva delle prestazioni

| Strategia                               | MAE OOF (USD) |
| --------------------------------------- | ------------: |
| A - Caratteristiche originali           |      4.999,91 |
| C - Gestione delle percorrenze sospette |      4.995,61 |
| E - Gestione dei valori mancanti        |      4.979,06 |
| N - Nuove caratteristiche numeriche     |      4.814,02 |

Rispetto alla configurazione A, la riduzione
complessiva del MAE è pari a 185,89 USD,
corrispondente a circa il 3,718%.

I risultati mostrano come la preparazione
delle caratteristiche possa migliorare
le prestazioni predittive anche mantenendo
invariato l'algoritmo di regressione.

Le metriche OOF vengono utilizzate per selezionare
le configurazioni e non rappresentano una valutazione
finale indipendente del modello selezionato.

L'utilizzo dell'età presuppone che sia noto
il momento temporale per il quale viene stimato
il prezzo del veicolo.

Nessuna vendita è stata eliminata
e il dataset filtrato non è stato modificato.

### Codifica delle variabili categoriche

Le precedenti configurazioni della regressione lineare
utilizzavano esclusivamente caratteristiche numeriche.

Nonostante i miglioramenti ottenuti mediante
l'imputazione, la gestione delle anomalie
e la costruzione delle nuove feature,
il modello non disponeva di informazioni relative
alla marca, al modello e all'allestimento del veicolo.

Abbiamo quindi valutato l'introduzione
delle caratteristiche categoriche,
mantenendo come riferimento la strategia N.

#### Variabili categoriche considerate

| Variabile    | Significato              |
| ------------ | ------------------------ |
| make         | Marca del veicolo        |
| model        | Modello del veicolo      |
| body         | Tipologia di carrozzeria |
| transmission | Tipo di trasmissione     |
| state        | Area geografica          |
| trim         | Allestimento del veicolo |

Le denominazioni sono state normalizzate
rimuovendo gli spazi iniziali e finali
e uniformando maiuscole e minuscole.

Non sono state effettuate aggregazioni semantiche
tra denominazioni differenti.

#### Costruzione delle categorie composte

La denominazione del modello non identifica
necessariamente un veicolo in modo univoco.

Analogamente, uno stesso allestimento può essere
utilizzato da produttori differenti
o appartenere a modelli diversi.

Abbiamo quindi costruito due categorie composte:

- marca-modello;
- marca-modello-allestimento.

Questa rappresentazione permette di contestualizzare
le informazioni categoriche rispetto
allo specifico veicolo.

Quando almeno una delle componenti necessarie
è mancante, la categoria composta viene
considerata mancante.

#### Verifica preliminare della cardinalità

Le statistiche sono state calcolate
esclusivamente sulle 447.030 vendite
del training set.

| Variabile                  | Categorie distinte | Mancanti | Mancanti (%) |
| -------------------------- | -----------------: | -------: | -----------: |
| Marca                      |                 65 |    8.172 |         1,83 |
| Modello                    |                841 |    8.254 |         1,85 |
| Carrozzeria                |                 45 |   10.491 |         2,35 |
| Trasmissione               |                  2 |   52.250 |        11,69 |
| Area geografica            |                 38 |        0 |         0,00 |
| Allestimento               |              1.827 |    8.448 |         1,89 |
| Marca-modello              |                883 |    8.254 |         1,85 |
| Marca-modello-allestimento |              3.965 |    8.530 |         1,91 |

La combinazione marca-modello-allestimento
presenta la cardinalità più elevata.

La sua introduzione potrebbe migliorare
l'accuratezza del modello, ma comporta
un significativo aumento della dimensionalità.

#### Analisi delle categorie rare

Sono state confrontate differenti soglie
di frequenza minima per valutare
la possibilità di raggruppare le categorie
poco rappresentate.

| Soglia | Coppie marca-modello rare | Vendite interessate (%) | Combinazioni con allestimento rare | Vendite interessate (%) |
| ------ | ------------------------: | ----------------------: | ---------------------------------: | ----------------------: |
| 5      |                       159 |                  0,0711 |                              1.121 |                  0,5211 |
| 10     |                       230 |                  0,1789 |                              1.607 |                  1,2625 |
| 20     |                       297 |                  0,3952 |                              2.113 |                  2,8438 |
| 50     |                       417 |                  1,2881 |                              2.780 |                  7,6094 |
| 100    |                       500 |                  2,6098 |                              3.178 |                 14,0404 |

Le percentuali sono calcolate rispetto
alle osservazioni con categoria disponibile.

L'utilizzo di soglie elevate determina
un raggruppamento particolarmente rilevante
per le combinazioni comprendenti l'allestimento.

Tale raggruppamento può ridurre la complessità
del modello, ma può anche comportare
una perdita di informazione.

#### Gestione delle categorie sconosciute

Durante la cross-validation alcune categorie
presenti nelle osservazioni di validazione
non risultano presenti nell'addestramento
del rispettivo fold.

| Variabile                  | Vendite con categorie sconosciute | Quota sulle disponibili (%) |
| -------------------------- | --------------------------------: | --------------------------: |
| Marca                      |                                 8 |                      0,0018 |
| Modello                    |                                63 |                      0,0144 |
| Carrozzeria                |                                 2 |                      0,0005 |
| Trasmissione               |                                 0 |                      0,0000 |
| Area geografica            |                                 0 |                      0,0000 |
| Allestimento               |                               283 |                      0,0645 |
| Marca-modello              |                                84 |                      0,0191 |
| Marca-modello-allestimento |                               545 |                      0,1243 |

Sebbene il fenomeno sia limitato,
è necessario gestirlo per consentire
al modello di effettuare previsioni
anche in presenza di categorie mai osservate.

#### One-Hot Encoding

La regressione lineare richiede
una rappresentazione numerica delle feature.

L'assegnazione diretta di valori interi
alle categorie introdurrebbe un ordinamento
artificiale tra denominazioni nominali.

Abbiamo quindi utilizzato il One-Hot Encoding,
che rappresenta ciascuna categoria
mediante una caratteristica binaria.

Per ogni variabile vengono distinte
tre tipologie di informazione:

- categorie che raggiungono la frequenza minima;
- categorie rare o sconosciute;
- valori mancanti.

Le categorie rare e sconosciute vengono
raggruppate in una categoria comune.

I valori mancanti mantengono invece
una rappresentazione separata.

Le frequenze e le categorie vengono apprese
esclusivamente sulle osservazioni
di addestramento di ciascun fold.

#### Utilizzo delle matrici sparse

Il One-Hot Encoding può produrre
un numero elevato di caratteristiche.

Una rappresentazione densa memorizzerebbe
anche tutti gli elementi nulli,
comportando un significativo consumo di memoria.

Abbiamo quindi utilizzato matrici sparse,
che consentono una rappresentazione
più efficiente dei dati codificati.

| Frequenza minima | Colonne totali stimate | Memoria densa stimata (GiB) |
| ---------------- | ---------------------: | --------------------------: |
| 1                |                  5.012 |                       16,69 |
| 5                |                  3.722 |                       12,40 |
| 10               |                  3.162 |                       10,53 |
| 20               |                  2.578 |                        8,59 |
| 50               |                  1.781 |                        5,93 |
| 100              |                  1.294 |                        4,31 |

La memoria stimata per la rappresentazione
sparsa CSR è pari a circa 73,33 MiB,
considerando il numero massimo teorico
di elementi non nulli.

Le stime riguardano il training set completo
e non comprendono la memoria aggiuntiva
richiesta dall'addestramento.

#### Standardizzazione delle caratteristiche numeriche

Le caratteristiche numeriche della strategia N
presentano ordini di grandezza differenti.

Per migliorare il condizionamento numerico
del problema di regressione abbiamo introdotto
la standardizzazione mediante StandardScaler:

$$
z = \frac{x-\mu_{train}}{\sigma_{train}}
$$

La media e la deviazione standard vengono apprese
esclusivamente sul training del rispettivo fold.

La standardizzazione viene applicata
alle caratteristiche numeriche,
mentre le caratteristiche categoriche
mantengono la rappresentazione binaria.

#### Procedura di preprocessing

Il preprocessing viene realizzato mediante
ColumnTransformer, che permette di applicare
trattamenti differenti alle variabili
numeriche e categoriche.

Il ramo numerico comprende:

1. imputazione mediante mediana;
2. costruzione delle feature della strategia N;
3. standardizzazione.

Il ramo categorico comprende:

1. gestione dei valori mancanti;
2. raggruppamento delle categorie rare;
3. codifica One-Hot mediante matrici sparse.

Le caratteristiche trasformate vengono unite
e utilizzate dalla regressione lineare.

Tutte le operazioni che richiedono
l'apprendimento di parametri vengono effettuate
esclusivamente sui dati di addestramento
di ciascun fold.

#### Strategie sperimentali

| Strategia | Variabili categoriche aggiunte                                    |
| --------- | ----------------------------------------------------------------- |
| O         | Nessuna                                                           |
| P         | Marca                                                             |
| Q         | Marca e marca-modello                                             |
| R         | Carrozzeria                                                       |
| S         | Trasmissione                                                      |
| T         | Area geografica                                                   |
| U         | Marca, marca-modello, carrozzeria, trasmissione e area geografica |
| V         | Tutte le precedenti e marca-modello-allestimento                  |

Tutte le strategie mantengono
le otto caratteristiche numeriche
della configurazione N.

La frequenza minima delle categorie
è inizialmente fissata a 20 osservazioni.

Il confronto viene effettuato mediante
GroupKFold a cinque fold,
mantenendo invariata la suddivisione per VIN.

Sono state addestrate complessivamente
40 regressioni lineari.

#### Confronto delle prestazioni

![Confronto delle variabili categoriche](risultati/confronto_variabili_categoriche.png)

_Figura da numerare. Confronto delle metriche MAE
e RMSE delle strategie O-V._

| Strategia | Feature medie | MAE OOF (USD) | RMSE OOF (USD) | R² OOF |
| --------- | ------------: | ------------: | -------------: | -----: |
| O         |           8,0 |      4.814,02 |       7.189,78 | 0,4548 |
| P         |          55,0 |      4.071,55 |       5.975,57 | 0,6234 |
| Q         |         623,8 |      2.614,07 |       4.029,93 | 0,8287 |
| R         |          44,8 |      4.202,41 |       6.456,46 | 0,5604 |
| S         |          12,0 |      4.810,03 |       7.185,61 | 0,4555 |
| T         |          47,0 |      4.780,98 |       7.135,09 | 0,4631 |
| U         |         703,6 |      2.535,88 |       3.921,08 | 0,8378 |
| V         |       2.373,6 |      1.958,40 |       3.263,49 | 0,8877 |

La strategia O riproduce le prestazioni
della precedente configurazione N.

L'introduzione delle informazioni categoriche
determina un miglioramento particolarmente
rilevante delle prestazioni predittive.

La strategia V presenta i risultati migliori
per tutte le metriche considerate.

Rispetto al riferimento numerico,
il MAE diminuisce di 2.855,62 USD,
corrispondenti a circa il 59,32%.

#### Contributo delle variabili categoriche

![Contributo delle variabili categoriche](risultati/miglioramento_variabili_categoriche.png)

_Figura da numerare. Riduzione del MAE
rispetto alla strategia O._

| Strategia | Riduzione MAE (USD) |
| --------- | ------------------: |
| P         |              742,47 |
| Q         |            2.199,95 |
| R         |              611,61 |
| S         |                3,99 |
| T         |               33,05 |
| U         |            2.278,14 |
| V         |            2.855,62 |

La marca e il modello rappresentano
informazioni particolarmente rilevanti.

Il passaggio dalla strategia P alla Q
determina una riduzione aggiuntiva del MAE
pari a 1.457,48 USD.

L'introduzione dell'allestimento,
confrontando U e V, determina
un'ulteriore riduzione del MAE
pari a 577,48 USD, circa il 22,77%.

La trasmissione e l'area geografica presentano
un contributo individuale più contenuto.

La loro utilità congiunta con le altre feature
verrà verificata durante la successiva
fase di selezione delle caratteristiche.

I miglioramenti delle singole configurazioni
non devono essere interpretati come contributi
indipendenti o necessariamente additivi.

#### Dimensionalità delle configurazioni

![Dimensionalità dopo il One-Hot Encoding](risultati/dimensionalita_one_hot.png)

_Figura da numerare. Numero medio di caratteristiche
ottenute nei cinque fold._

La strategia V produce mediamente
2.373,6 caratteristiche, comprese
tra un minimo di 2.371 e un massimo di 2.378.

La densità media delle matrici è pari
a circa lo 0,5898%.

La rappresentazione sparsa permette quindi
di gestire efficientemente l'aumento
della dimensionalità.

#### Ottimizzazione della frequenza minima

Dopo aver selezionato la strategia V,
abbiamo confrontato sei differenti
frequenze minime delle categorie.

La configurazione del modello rimane invariata,
mentre viene modificata esclusivamente
la soglia di raggruppamento delle categorie rare.

Sono state addestrate 30 regressioni lineari
mediante GroupKFold a cinque fold.

![Prestazioni per frequenza minima](risultati/confronto_soglie_categoriche.png)

_Figura da numerare. Confronto delle prestazioni
predittive per frequenza minima delle categorie._

| Soglia | Feature medie | MAE OOF (USD) | RMSE OOF (USD) | R² OOF |
| ------ | ------------: | ------------: | -------------: | -----: |
| 1      |       4.900,8 |      1.876,43 |       2.970,23 | 0,9070 |
| 5      |       3.554,2 |      1.891,50 |       3.036,52 | 0,9028 |
| 10     |       2.974,6 |      1.911,95 |       3.114,38 | 0,8977 |
| 20     |       2.373,6 |      1.958,40 |       3.263,49 | 0,8877 |
| 50     |       1.623,4 |      2.057,74 |       3.482,88 | 0,8721 |
| 100    |       1.155,6 |      2.209,78 |       3.749,60 | 0,8517 |

Le prestazioni peggiorano progressivamente
all'aumentare della frequenza minima.

Questo risultato suggerisce che anche
le categorie meno rappresentate contengono
informazioni utili alla previsione del prezzo.

![Variazione del MAE per frequenza minima](risultati/miglioramento_soglie_categoriche.png)

_Figura da numerare. Riduzione del MAE
rispetto alla soglia 20._

La soglia 1 produce il MAE minimo,
ma comporta una dimensionalità maggiore.

#### Compromesso tra accuratezza e dimensionalità

![Compromesso tra accuratezza e dimensionalità](risultati/compromesso_soglie_categoriche.png)

_Figura da numerare. Relazione tra MAE OOF
e numero medio di caratteristiche._

Abbiamo confrontato le soglie rispetto
alla configurazione con MAE minimo.

| Soglia | Riduzione delle feature (%) | Aumento MAE (%) |
| ------ | --------------------------: | --------------: |
| 1      |                        0,00 |            0,00 |
| 5      |                       27,48 |            0,80 |
| 10     |                       39,30 |            1,89 |
| 20     |                       51,57 |            4,37 |
| 50     |                       66,87 |            9,66 |
| 100    |                       76,42 |           17,76 |

La soglia 5 comporta un aumento del MAE
di soli 15,07 USD rispetto alla soglia 1,
riducendo contemporaneamente
la dimensionalità del 27,48%.

Abbiamo quindi selezionato la soglia 5
come compromesso tra accuratezza
e complessità della rappresentazione.

Questa scelta non corrisponde
al minimo assoluto del MAE,
ma rappresenta una decisione metodologica
basata su più criteri.

#### Analisi del costo computazionale

![Costo computazionale per frequenza minima](risultati/tempi_soglie_categoriche.png)

_Figura da numerare. Tempi di valutazione
delle differenti frequenze minime._

| Soglia | Tempo complessivo dei cinque fold (s) |
| ------ | ------------------------------------: |
| 1      |                                269,29 |
| 5      |                                243,77 |
| 10     |                                208,32 |
| 20     |                                186,44 |
| 50     |                                122,07 |
| 100    |                                112,68 |

L'aumento della dimensionalità
è accompagnato da un aumento
dei tempi di elaborazione osservati.

Il costo computazionale dipende tuttavia
anche dal condizionamento numerico
della matrice e dal comportamento
del risolutore iterativo.

I tempi sono riferiti a singole esecuzioni
e dipendono dall'ambiente hardware.

#### Verifica della sensibilità alla tolleranza numerica

La regressione lineare su matrici sparse
utilizza un risolutore iterativo.

Negli esperimenti precedenti era stata impostata
una tolleranza numerica pari a 1e-8.

Per verificare la possibilità di ridurre
il costo computazionale abbiamo confrontato
le tolleranze 1e-8, 1e-6 e 1e-4.

La strategia V e la frequenza minima pari a 5
sono state mantenute invariate.

Il riferimento con tolleranza 1e-8
proviene dall'esperimento precedente.

Le due configurazioni alternative
sono state valutate mediante cinque fold,
addestrando complessivamente dieci nuovi modelli.

Per ridurre le elaborazioni ridondanti,
le matrici trasformate vengono costruite
una sola volta per ciascun fold
e riutilizzate per entrambe le tolleranze.

![Confronto delle tolleranze numeriche](risultati/confronto_tolleranze_numeriche.png)

_Figura da numerare. Effetto della tolleranza
numerica sulle prestazioni predittive._

| Tolleranza | MAE OOF (USD) | RMSE OOF (USD) | R² OOF |
| ---------- | ------------: | -------------: | -----: |
| 1e-8       |      1.891,50 |       3.036,52 | 0,9028 |
| 1e-6       |      1.891,51 |       3.036,52 | 0,9028 |
| 1e-4       |      1.897,86 |       3.052,68 | 0,9017 |

La tolleranza 1e-6 mantiene sostanzialmente
invariate le prestazioni predittive.

La differenza assoluta del MAE
è pari a circa 0,01 USD.

Anche nei singoli fold le differenze
risultano particolarmente contenute.

#### Confronto dei tempi per tolleranza numerica

![Tempi delle tolleranze numeriche](risultati/tempi_tolleranze_numeriche.png)

_Figura da numerare. Confronto dei tempi
di elaborazione per tolleranza numerica._

| Tolleranza | Tempo (s) | Aumento MAE (%) | Risparmio tempo (%) |
| ---------- | --------: | --------------: | ------------------: |
| 1e-8       |    243,77 |          0,0000 |                0,00 |
| 1e-6       |    107,06 |          0,0006 |               56,08 |
| 1e-4       |     25,96 |          0,3360 |               89,35 |

| Operazione    | Tolleranza 1e-6 (s) | Tolleranza 1e-4 (s) |
| ------------- | ------------------: | ------------------: |
| Preprocessing |                9,74 |                9,74 |
| Addestramento |               97,31 |               16,21 |
| Previsione    |                0,01 |                0,01 |

La maggior parte del costo computazionale
della configurazione con tolleranza 1e-6
è associata all'addestramento.

La tolleranza 1e-6 è stata quindi selezionata
per i successivi esperimenti di regressione lineare,
poiché mantiene sostanzialmente invariata
l'accuratezza con un tempo di calcolo inferiore.

Il confronto dei tempi rimane indicativo,
poiché il riferimento proviene
da una precedente esecuzione
e comprende alcune operazioni accessorie
non incluse nei nuovi tempi separati.

La verifica misura la sensibilità
delle prestazioni alla tolleranza numerica
e non costituisce una dimostrazione formale
della convergenza del risolutore.

#### Analisi delle previsioni negative

| Tolleranza | Previsioni negative |
| ---------- | ------------------: |
| 1e-8       |              11.158 |
| 1e-6       |              11.156 |
| 1e-4       |              11.233 |

La configurazione selezionata produce
11.156 previsioni negative,
pari a circa il 2,50% delle previsioni OOF.

Il problema rappresenta un limite
della regressione lineare ordinaria.

Non sono state applicate correzioni
alle previsioni durante gli esperimenti,
per mantenere confrontabili i risultati.

#### Configurazione categorica selezionata

| Parametro                         | Valore       |
| --------------------------------- | ------------ |
| Strategia                         | V            |
| Frequenza minima                  | 5            |
| Tolleranza numerica               | 1e-6         |
| Feature numeriche                 | 8            |
| Variabili categoriche di ingresso | 6            |
| Feature complessive medie         | 3.554,2      |
| MAE OOF                           | 1.891,51 USD |
| RMSE OOF                          | 3.036,52 USD |
| R² OOF                            | 0,9028       |

La configurazione viene adottata
come riferimento per le successive
analisi di multicollinearità
e selezione delle caratteristiche.

#### Evoluzione complessiva del feature engineering

| Configurazione                          | MAE OOF (USD) |
| --------------------------------------- | ------------: |
| A - Caratteristiche originali           |      4.999,91 |
| C - Gestione delle percorrenze sospette |      4.995,61 |
| E - Gestione dei valori mancanti        |      4.979,06 |
| N - Nuove caratteristiche numeriche     |      4.814,02 |
| V - Codifica categorica, soglia 20      |      1.958,40 |
| V - Soglia 5                            |      1.891,50 |
| V - Soglia 5 e tolleranza 1e-6          |      1.891,51 |

Rispetto alla configurazione originale,
la riduzione complessiva del MAE
è pari a 3.108,40 USD,
corrispondenti a circa il 62,17%.

Il coefficiente R² passa da 0,4349 a 0,9028.

Questi risultati evidenziano l'importanza
della rappresentazione delle caratteristiche,
anche mantenendo invariato
l'algoritmo di regressione.

#### Limiti della configurazione

La rappresentazione contemporanea di marca,
marca-modello e marca-modello-allestimento
può introdurre dipendenze lineari
e ridondanze tra le colonne.

Il One-Hot Encoding completo,
in presenza dell'intercetta,
introduce inoltre dipendenze lineari
tra le colonne delle singole variabili categoriche.

I coefficienti della regressione non vengono
quindi interpretati direttamente
prima dell'analisi della multicollinearità.

Le metriche OOF vengono utilizzate
per confrontare e selezionare le configurazioni.

Non costituiscono una valutazione finale
indipendente del modello selezionato.

Il test set non è stato utilizzato
nei presenti esperimenti,
sebbene fosse già stato consultato
nelle precedenti fasi del progetto.

Nessuna vendita è stata eliminata
e il dataset filtrato non è stato modificato.

### Analisi e riduzione della multicollinearità

La costruzione di nuove caratteristiche numeriche e la codifica delle variabili categoriche hanno determinato un significativo miglioramento delle prestazioni predittive della regressione lineare.

Tuttavia, l'introduzione di termini quadratici, interazioni e rappresentazioni gerarchiche delle categorie può generare dipendenze lineari tra le caratteristiche, dando origine al fenomeno della multicollinearità.

La multicollinearità può rendere meno stabile la stima dei coefficienti della regressione, complicarne l'interpretazione e influenzare il condizionamento numerico del problema.

L'obiettivo di questa fase consiste nell'individuare tali dipendenze e valutare rappresentazioni alternative delle caratteristiche, cercando di preservare la capacità predittiva del modello.

#### Analisi della correlazione delle caratteristiche numeriche

L'analisi è stata effettuata sulle 447.030 vendite del training set, utilizzando le otto caratteristiche numeriche della configurazione precedentemente selezionata.

Le caratteristiche considerate sono:

- Età del veicolo al momento della vendita.
- Logaritmo della percorrenza.
- Punteggio dello stato di conservazione.
- Indicatore delle percorrenze sospette.
- Indicatore dello stato di conservazione mancante.
- Percorrenza annua.
- Età quadratica.
- Interazione tra età e stato di conservazione.

La matrice di correlazione di Pearson evidenzia alcune associazioni particolarmente elevate.

| Coppia di caratteristiche                   | Correlazione |
| ------------------------------------------- | -----------: |
| Età ed età quadratica                       |        0,944 |
| Età e interazione età-condizione            |        0,874 |
| Età quadratica e interazione età-condizione |        0,778 |
| Età e logaritmo della percorrenza           |        0,710 |

Le correlazioni più elevate coinvolgono l'età del veicolo e le caratteristiche costruite a partire da essa.

![Matrice di correlazione delle caratteristiche numeriche](risultati/correlazione_feature_numeriche.png)

_Figura da numerare – Matrice di correlazione di Pearson delle caratteristiche numeriche del modello._

La presenza di correlazioni elevate non implica necessariamente che le caratteristiche siano inutili. I termini quadratici e le interazioni sono stati introdotti per rappresentare relazioni non lineari e hanno contribuito al miglioramento delle prestazioni predittive.

#### Analisi mediante Variance Inflation Factor

La correlazione tra coppie di variabili non consente di individuare tutte le possibili dipendenze lineari tra più caratteristiche.

Per approfondire l'analisi è stato utilizzato il Variance Inflation Factor (VIF), definito come:

$$
VIF_j = \frac{1}{1-R_j^2}
$$

dove $R_j^2$ rappresenta il coefficiente di determinazione ottenuto mediante una regressione ausiliaria della caratteristica $j$ sulle altre caratteristiche numeriche.

Un VIF elevato indica che una parte rilevante della variabilità della caratteristica può essere spiegata linearmente dalle altre variabili.

Sono state considerate le seguenti soglie diagnostiche indicative:

- VIF inferiore a 5: multicollinearità contenuta.
- VIF compreso tra 5 e 10, escluso 10: multicollinearità elevata.
- VIF maggiore o uguale a 10: multicollinearità particolarmente elevata.

| Caratteristica              |     VIF |
| --------------------------- | ------: |
| Età del veicolo             | 62,5505 |
| Età quadratica              | 19,7557 |
| Interazione età-condizione  | 12,1210 |
| Logaritmo della percorrenza |  7,3245 |
| Stato di conservazione      |  3,7107 |
| Percorrenza annua           |  3,2418 |
| Condizione mancante         |  1,0784 |
| Percorrenza sospetta        |  1,0165 |

![Analisi del VIF delle caratteristiche numeriche](risultati/vif_feature_numeriche.png)

_Figura da numerare – Analisi della multicollinearità mediante Variance Inflation Factor._

L'età del veicolo presenta il VIF maggiore, pari a 62,5505. Valori particolarmente elevati sono stati riscontrati anche per il termine quadratico e per l'interazione età-condizione.

Nonostante queste dipendenze, il blocco numerico standardizzato, comprendente l'intercetta, presenta rango pieno, pari a 9, e un numero di condizionamento pari a circa 17,94.

Non sono quindi state individuate dipendenze lineari esatte nel blocco numerico.

#### Analisi delle dipendenze categoriche

La rappresentazione categorica è stata analizzata utilizzando il preprocessore addestrato sull'intero training set, mantenendo la frequenza minima delle categorie pari a 5.

La rappresentazione comprendeva complessivamente 3.724 caratteristiche, di cui 8 numeriche e 3.716 categoriche.

| Variabile                  | Colonne | Colonne attive | Colonne nulle |
| -------------------------- | ------: | -------------: | ------------: |
| Marca                      |      56 |             56 |             0 |
| Marca-modello              |     726 |            726 |             0 |
| Carrozzeria                |      44 |             44 |             0 |
| Trasmissione               |       4 |              3 |             1 |
| Area geografica            |      40 |             38 |             2 |
| Marca-modello-allestimento |   2.846 |          2.846 |             0 |
| Totale                     |   3.716 |          3.713 |             3 |

Sono state individuate tre colonne completamente nulle.

Inoltre, mantenendo tutte le categorie di ciascun blocco One-Hot e introducendo un'intercetta, si generano dipendenze lineari esatte, poiché la somma degli indicatori appartenenti a ciascun blocco è pari a uno per le osservazioni di addestramento.

Considerando le tre colonne nulle e i sei blocchi categorici, sono state individuate almeno nove dipendenze lineari esatte nella matrice comprendente l'intercetta.

Il rango esatto della matrice complessiva non è stato calcolato.

Un ulteriore approfondimento ha riguardato le dipendenze gerarchiche tra marca, modello e allestimento.

| Relazione                                  | Vendite con associazione univoca | Vendite con associazione ambigua |
| ------------------------------------------ | -------------------------------: | -------------------------------: |
| Marca-modello → Marca                      |                           98,08% |                            1,92% |
| Marca-modello-allestimento → Marca-modello |                           97,58% |                            2,42% |
| Marca-modello-allestimento → Marca         |                           97,58% |                            2,42% |

![Dipendenze gerarchiche delle variabili categoriche](risultati/dipendenze_gerarchiche_categoriche.png)

_Figura da numerare – Analisi delle dipendenze gerarchiche tra marca, modello e allestimento._

La rappresentazione più dettagliata contiene generalmente anche le informazioni dei livelli gerarchici precedenti.

Tuttavia, il raggruppamento delle categorie rare e la gestione delle informazioni mancanti impediscono di considerare tali relazioni completamente ridondanti.

È stato quindi necessario verificare sperimentalmente gli effetti dell'eliminazione dei diversi blocchi categorici.

#### Riduzione della multicollinearità numerica mediante centratura

Per ridurre le dipendenze introdotte dalle trasformazioni numeriche è stata sperimentata la centratura delle caratteristiche prima della costruzione dei termini quadratici e delle interazioni.

Indicando con $a$ l'età del veicolo e con $c$ il punteggio dello stato di conservazione, sono state definite le variabili centrate:

$$
a_c = a-\bar{a}
$$

$$
c_c = c-\bar{c}
$$

Le nuove rappresentazioni del termine quadratico e dell'interazione sono:

$$
x_{quadratico}=a_c^2
$$

$$
x_{interazione}=a_c c_c
$$

La centratura permette di modificare la rappresentazione delle caratteristiche senza eliminare informazioni.

Infatti:

$$
(a-\bar{a})^2=a^2-2\bar{a}a+\bar{a}^2
$$

e:

$$
(a-\bar{a})(c-\bar{c})
=ac-\bar{c}a-\bar{a}c+\bar{a}\bar{c}
$$

Mantenendo i termini principali e l'intercetta, le rappresentazioni sono teoricamente equivalenti dal punto di vista dello spazio delle funzioni rappresentabili dalla regressione lineare ordinaria.

Sono state confrontate quattro configurazioni.

| Strategia | Rappresentazione                                              |
| --------- | ------------------------------------------------------------- |
| W         | Configurazione numerica originale                             |
| X         | Centratura dell'età prima del quadrato                        |
| Y         | Centratura dell'età e della condizione prima dell'interazione |
| Z         | Combinazione delle due trasformazioni                         |

La codifica categorica è stata mantenuta invariata.

Le medie utilizzate per la centratura sono state determinate esclusivamente sulle osservazioni di addestramento di ciascun fold.

#### Risultati della centratura numerica

| Caratteristica             |       W |       X |       Y |       Z |
| -------------------------- | ------: | ------: | ------: | ------: |
| Età del veicolo            | 62,5505 | 30,2090 | 34,7604 | 12,4665 |
| Logaritmo percorrenza      |  7,3245 |  7,3245 |  7,3245 |  7,3245 |
| Stato di conservazione     |  3,7107 |  3,7107 |  1,5193 |  1,5193 |
| Percorrenza sospetta       |  1,0165 |  1,0165 |  1,0165 |  1,0165 |
| Condizione mancante        |  1,0784 |  1,0784 |  1,0784 |  1,0784 |
| Percorrenza annua          |  3,2418 |  3,2418 |  3,2418 |  3,2418 |
| Età quadratica             | 19,7557 |  3,9913 | 19,7557 |  3,9913 |
| Interazione età-condizione | 12,1210 | 12,1210 |  1,8512 |  1,8512 |

![Confronto dei VIF dopo la centratura](risultati/confronto_vif_centratura.png)

_Figura da numerare – Effetto della centratura delle caratteristiche sulla multicollinearità numerica._

La strategia Z ha determinato una riduzione del VIF massimo da 62,5505 a 12,4665, corrispondente a circa l'80,07%.

Il VIF del termine quadratico è diminuito da 19,7557 a 3,9913, mentre quello dell'interazione età-condizione è diminuito da 12,1210 a 1,8512.

Anche il numero di condizionamento del blocco numerico ha evidenziato un miglioramento.

| Strategia | VIF massimo | VIF ≥ 5 | VIF ≥ 10 | Condizionamento |
| --------- | ----------: | ------: | -------: | --------------: |
| W         |     62,5505 |       4 |        3 |         17,9428 |
| X         |     30,2090 |       3 |        2 |         11,9297 |
| Y         |     34,7604 |       3 |        2 |         13,6327 |
| Z         |     12,4665 |       2 |        1 |          8,1271 |

![Condizionamento delle caratteristiche centrate](risultati/condizionamento_feature_centrate.png)

_Figura da numerare – Effetto della centratura sul condizionamento delle caratteristiche numeriche._

La strategia Z ha ridotto il numero di condizionamento di circa il 54,71%, mantenendo il rango pieno del blocco numerico.

Le prestazioni predittive sono state valutate mediante GroupKFold a cinque fold, utilizzando il VIN come variabile di raggruppamento.

| Strategia | MAE OOF (USD) | RMSE OOF (USD) | R² OOF | Tempo (s) |
| --------- | ------------: | -------------: | -----: | --------: |
| W         |      1.891,51 |       3.036,52 | 0,9028 |    107,06 |
| X         |      1.891,51 |       3.036,52 | 0,9028 |    110,35 |
| Y         |      1.891,51 |       3.036,52 | 0,9028 |    111,32 |
| Z         |      1.891,51 |       3.036,52 | 0,9028 |    109,96 |

![Prestazioni predittive delle caratteristiche centrate](risultati/prestazioni_feature_centrate.png)

_Figura da numerare – Prestazioni predittive dopo la riduzione della multicollinearità numerica._

Le prestazioni sono rimaste sostanzialmente invariate, confermando sperimentalmente l'equivalenza predittiva attesa.

![Tempi delle rappresentazioni numeriche alternative](risultati/tempi_feature_centrate.png)

_Figura da numerare – Costo computazionale delle rappresentazioni numeriche alternative._

Non è stata osservata una riduzione dei tempi di elaborazione. Il miglioramento del condizionamento del blocco numerico non implica necessariamente un'accelerazione dell'addestramento della matrice complessiva, che contiene anche migliaia di caratteristiche categoriche.

Il riferimento W proviene da una precedente esecuzione; il confronto temporale deve quindi essere considerato indicativo.

La strategia Z è stata selezionata come rappresentazione numerica per gli esperimenti successivi, poiché consente di ridurre significativamente la multicollinearità senza compromettere l'accuratezza del modello.

#### Riduzione delle ridondanze categoriche

Una volta selezionata la rappresentazione numerica Z, sono state valutate cinque configurazioni alternative delle caratteristiche categoriche.

| Strategia | Descrizione                                                                                          |
| --------- | ---------------------------------------------------------------------------------------------------- |
| AA        | Configurazione completa di riferimento                                                               |
| AB        | Eliminazione delle colonne nulle e di una categoria di riferimento per ciascun blocco                |
| AC        | Eliminazione del blocco marca                                                                        |
| AD        | Eliminazione dei blocchi marca e marca-modello                                                       |
| AE        | Eliminazione dei blocchi marca e marca-modello, delle colonne nulle e delle categorie di riferimento |

Nelle strategie AB e AE è stata scelta come categoria di riferimento quella maggiormente rappresentata nel training del singolo fold.

La presenza dell'intercetta permette di rappresentare implicitamente la categoria eliminata, conservando la capacità espressiva del singolo blocco One-Hot sulle categorie osservate durante l'addestramento.

Le colonne nulle e le categorie di riferimento sono state individuate esclusivamente sulle osservazioni di training.

La configurazione numerica, la frequenza minima pari a 5 e la tolleranza numerica pari a $10^{-6}$ sono state mantenute invariate.

#### Confronto delle prestazioni predittive

| Strategia | MAE OOF (USD) | RMSE OOF (USD) | R² OOF |
| --------- | ------------: | -------------: | -----: |
| AA        |      1.891,51 |       3.036,52 | 0,9028 |
| AB        |      1.891,52 |       3.036,56 | 0,9028 |
| AC        |      1.911,55 |       3.117,62 | 0,8975 |
| AD        |      1.949,22 |       3.276,86 | 0,8868 |
| AE        |      1.949,16 |       3.276,72 | 0,8868 |

![Prestazioni delle rappresentazioni categoriche alternative](risultati/prestazioni_riduzione_categoriche.png)

_Figura da numerare – Prestazioni predittive dopo la riduzione delle ridondanze categoriche._

La strategia AB conserva sostanzialmente le prestazioni della configurazione completa, con un incremento del MAE di circa 0,01 USD.

L'eliminazione della marca determina invece un incremento del MAE dell'1,06%, mentre l'eliminazione congiunta di marca e modello produce un peggioramento di circa il 3,05%.

Questi risultati evidenziano che le informazioni gerarchiche di marca e modello mantengono una propria utilità predittiva, nonostante la presenza della rappresentazione più dettagliata dell'allestimento.

#### Analisi della dimensionalità

| Strategia | Feature medie | Colonne eliminate | Riduzione (%) |
| --------- | ------------: | ----------------: | ------------: |
| AA        |       3.554,2 |                 0 |             0 |
| AB        |       3.545,2 |                 9 |        0,2532 |
| AC        |       3.498,2 |                56 |        1,5756 |
| AD        |       2.795,6 |             758,6 |       21,3438 |
| AE        |       2.788,6 |             765,6 |       21,5407 |

![Dimensionalità delle rappresentazioni categoriche alternative](risultati/dimensionalita_riduzione_categoriche.png)

_Figura da numerare – Riduzione della dimensionalità delle caratteristiche categoriche._

La strategia AB elimina nove colonne in ciascun fold, corrispondenti a tre colonne nulle e sei categorie di riferimento.

Le strategie AD e AE consentono una riduzione superiore al 21%, ma comportano una perdita di accuratezza.

![Compromesso tra accuratezza e dimensionalità](risultati/compromesso_riduzione_categoriche.png)

_Figura da numerare – Compromesso tra accuratezza predittiva e riduzione delle ridondanze categoriche._

#### Analisi del costo computazionale

| Strategia | Tempo per cinque fold (s) | Risparmio rispetto ad AA (%) |
| --------- | ------------------------: | ---------------------------: |
| AA        |                    109,96 |                            0 |
| AB        |                    111,52 |                        -1,41 |
| AC        |                     99,05 |                         9,92 |
| AD        |                     54,11 |                        50,79 |
| AE        |                     67,00 |                        39,07 |

![Costo computazionale delle rappresentazioni categoriche](risultati/tempi_riduzione_categoriche.png)

_Figura da numerare – Costo computazionale dopo la riduzione delle ridondanze categoriche._

La strategia AD consente di ridurre di circa la metà il tempo di valutazione rispetto al riferimento, al costo di un incremento del MAE di circa il 3,05%.

La strategia AB non produce invece una riduzione dei tempi, ma conserva pressoché integralmente l'accuratezza predittiva.

I tempi devono essere interpretati come misure indicative, poiché dipendono dall'ambiente di esecuzione e il riferimento AA proviene dall'esperimento precedente.

#### Analisi degli errori per supporto categorico

Per approfondire il comportamento delle rappresentazioni alternative, le osservazioni di validazione sono state suddivise in funzione della frequenza della categoria codificata di marca-modello-allestimento nel training del rispettivo fold.

| Supporto categorico     | Vendite |
| ----------------------- | ------: |
| Supporto nullo          |       0 |
| Supporto da 1 a 20      |  14.550 |
| Supporto superiore a 20 | 432.480 |
| Totale                  | 447.030 |

| Strategia | MAE supporto 1–20 (USD) | MAE supporto superiore a 20 (USD) |
| --------- | ----------------------: | --------------------------------: |
| AB        |                1.706,07 |                          1.897,76 |
| AC        |                1.731,16 |                          1.917,62 |
| AD        |                1.726,21 |                          1.956,72 |
| AE        |                1.725,86 |                          1.956,67 |

![Errori per supporto categorico](risultati/errore_supporto_categorico.png)

_Figura da numerare – Errore di previsione in funzione del supporto delle categorie di allestimento._

La strategia AB presenta il MAE più basso in entrambi i gruppi tra le quattro configurazioni valutate.

La configurazione AA non è stata inclusa nel confronto per supporto, poiché non erano disponibili le relative previsioni out-of-fold individuali.

Il supporto è stato calcolato dopo il raggruppamento delle categorie rare. L'assenza di categorie codificate con supporto nullo non implica quindi che tutte le denominazioni originali degli allestimenti fossero presenti nel training.

Inoltre, il MAE inferiore delle categorie con minore supporto non implica necessariamente una maggiore capacità predittiva, poiché i gruppi possono presentare distribuzioni dei prezzi differenti.

#### Selezione della rappresentazione dopo la riduzione della multicollinearità

Per valutare il compromesso tra accuratezza e complessità è stata adottata una soglia progettuale di incremento massimo del MAE pari allo 0,5% rispetto alla configurazione AA.

Tale soglia costituisce un criterio operativo di selezione e non un test di significatività statistica.

La strategia AB è risultata la configurazione con minore dimensionalità tra quelle che rispettano il criterio.

Sono pertanto state mantenute:

- Le otto caratteristiche numeriche della strategia Z.
- Tutte le sei rappresentazioni categoriche.
- La codifica One-Hot con eliminazione delle colonne nulle e delle categorie di riferimento.
- La frequenza minima delle categorie pari a 5.
- La tolleranza numerica pari a $10^{-6}$.

| Indicatore                         | Configurazione selezionata |
| ---------------------------------- | -------------------------: |
| MAE OOF                            |               1.891,52 USD |
| RMSE OOF                           |               3.036,56 USD |
| R² OOF                             |                     0,9028 |
| Numero medio di caratteristiche    |                    3.545,2 |
| Numero di condizionamento numerico |                     8,1271 |
| VIF massimo numerico               |                    12,4665 |
| Previsioni negative OOF            |                     11.157 |

Rispetto alla configurazione numerica iniziale, caratterizzata da un MAE OOF pari a 4.999,91 USD, gli esperimenti di feature engineering hanno consentito una riduzione dell'errore pari a 3.108,39 USD, corrispondente a circa il 62,17%.

La strategia AB rappresenta la configurazione di riferimento per i successivi esperimenti di selezione delle caratteristiche.

La multicollinearità non è stata completamente eliminata: rimangono dipendenze tra alcune caratteristiche numeriche e possibili dipendenze gerarchiche tra le rappresentazioni categoriche.

Inoltre, la presenza di previsioni negative evidenzia un limite della regressione lineare ordinaria che sarà approfondito nelle successive fasi di modellazione.

Tutte le decisioni di questa fase sono state effettuate sul training set mediante analisi diagnostica e validazione incrociata, senza utilizzare il test set per la selezione delle configurazioni.

### 2.1.6. Selezione delle caratteristiche (Feature Selection)

Dopo aver affrontato la generazione delle caratteristiche, la codifica delle variabili categoriche e la riduzione della multicollinearità, abbiamo analizzato il contributo predittivo delle singole feature.

L'obiettivo della selezione delle caratteristiche è individuare una rappresentazione dei dati che mantenga una buona capacità predittiva, evitando di introdurre informazioni ridondanti o scarsamente utili.

Come configurazione di riferimento abbiamo utilizzato la strategia AB, caratterizzata da:

- otto caratteristiche numeriche;
- sei blocchi di caratteristiche categoriche;
- centratura dei termini quadratici e di interazione;
- codifica One-Hot con frequenza minima pari a 5;
- eliminazione delle categorie di riferimento e delle colonne nulle;
- tolleranza numerica della regressione lineare pari a 10^-6.

Per confrontare le configurazioni abbiamo utilizzato una cross-validation GroupKFold a cinque fold sulle 447.030 vendite del training set, mantenendo la separazione dei veicoli attraverso il VIN.

Abbiamo adottato come criterio progettuale un peggioramento massimo del MAE pari allo 0,5% rispetto alla configurazione di riferimento.

La selezione non è stata effettuata considerando esclusivamente il MAE complessivo, ma anche il RMSE, il coefficiente di determinazione R², la dimensionalità della rappresentazione, il costo computazionale, il numero di previsioni negative e gli errori nei sottogruppi problematici.

#### 2.1.6.1. Rimozione delle singole caratteristiche numeriche

Per valutare il contributo delle caratteristiche numeriche abbiamo effettuato un'analisi di ablazione (Feature Ablation), addestrando diverse regressioni lineari nelle quali è stata rimossa una singola caratteristica alla volta.

La configurazione AF corrisponde alla strategia AB e costituisce il riferimento dell'esperimento.

| Strategia | Caratteristica rimossa          | MAE OOF (USD) | RMSE OOF (USD) | Variazione MAE (USD) |
| --------- | ------------------------------- | ------------: | -------------: | -------------------: |
| AF        | Nessuna                         |      1.891,52 |       3.036,56 |                 0,00 |
| AG        | Età del veicolo                 |      2.124,61 |       3.467,11 |              +233,09 |
| AH        | Logaritmo della percorrenza     |      1.902,30 |       3.046,48 |               +10,78 |
| AI        | Stato di conservazione          |      1.995,60 |       3.160,47 |              +104,08 |
| AJ        | Indicatore percorrenza sospetta |      1.894,86 |       3.040,61 |                +3,34 |
| AK        | Indicatore condizione mancante  |      1.901,37 |       3.047,29 |                +9,85 |
| AL        | Percorrenza annua               |      1.925,63 |       3.085,28 |               +34,11 |
| AM        | Età quadratica                  |      1.948,12 |       3.124,28 |               +56,60 |
| AN        | Interazione età-condizione      |      1.891,99 |       3.044,51 |                +0,47 |

L'età del veicolo risulta la caratteristica numerica con il maggiore contributo predittivo marginale, seguita dallo stato di conservazione.

La rimozione dell'età comporta un incremento del MAE pari a 233,09 USD, mentre la rimozione dello stato di conservazione determina un incremento pari a 104,08 USD.

Anche l'età quadratica e la percorrenza annua contribuiscono alla capacità predittiva del modello, confermando l'utilità delle trasformazioni introdotte durante il feature engineering.

Le uniche caratteristiche che possono essere rimosse singolarmente rispettando il limite progettuale dello 0,5% sono:

- l'indicatore delle percorrenze sospette;
- l'interazione tra età e stato di conservazione.

Queste due caratteristiche sono state quindi individuate come candidate per la successiva analisi combinata.

Il contributo marginale ottenuto attraverso l'ablazione dipende dalla presenza delle altre caratteristiche nel modello e non rappresenta una misura assoluta dell'importanza della variabile.

![Prestazioni predittive dopo la rimozione delle feature numeriche](risultati/prestazioni_selezione_numeriche.png)

_Figura da numerare. Prestazioni predittive dopo la rimozione delle feature numeriche._

![Contributo predittivo marginale delle feature numeriche](risultati/contributo_feature_numeriche.png)

_Figura da numerare. Contributo predittivo marginale delle feature numeriche._

![Costo computazionale della selezione numerica](risultati/tempi_selezione_numeriche.png)

_Figura da numerare. Costo computazionale della selezione numerica._

Il tempo equivalente di valutazione delle configurazioni con rimozione varia tra 101,32 e 120,03 secondi, rispetto ai 111,52 secondi del riferimento. La selezione numerica è quindi motivata principalmente dall’utilità predittiva, non dal risparmio computazionale. I tempi sono indicativi e il riferimento proviene da una precedente esecuzione.

#### 2.1.6.2. Rimozione dei singoli blocchi categorici

Una procedura analoga è stata applicata alle variabili categoriche.

In questo caso, invece di eliminare singolarmente le colonne generate dalla codifica One-Hot, abbiamo rimosso interi blocchi di caratteristiche associati alle variabili categoriche originali.

Questa scelta consente di valutare il contributo complessivo di ciascuna informazione categorica, evitando di alterare arbitrariamente la rappresentazione delle singole categorie.

| Strategia | Blocco rimosso             | MAE OOF (USD) | RMSE OOF (USD) | Variazione MAE (USD) |
| --------- | -------------------------- | ------------: | -------------: | -------------------: |
| AO        | Nessuno                    |      1.891,52 |       3.036,56 |                 0,00 |
| AP        | Marca                      |      1.911,54 |       3.117,73 |               +20,02 |
| AQ        | Marca-modello              |      1.913,78 |       3.114,38 |               +22,26 |
| AR        | Carrozzeria                |      1.919,06 |       3.072,84 |               +27,54 |
| AS        | Trasmissione               |      1.891,42 |       3.036,74 |                -0,10 |
| AT        | Area geografica            |      1.900,73 |       3.044,25 |                +9,21 |
| AU        | Marca-modello-allestimento |      2.509,84 |       3.801,90 |              +618,32 |

Il blocco marca-modello-allestimento risulta quello con il maggiore contributo predittivo marginale.

La sua rimozione riduce il numero medio di caratteristiche da 3.545,2 a 845,6, ma determina un aumento del MAE pari a 618,32 USD.

Nonostante le dipendenze gerarchiche precedentemente individuate tra marca, modello e allestimento, la presenza simultanea dei relativi blocchi risulta utile alla previsione del prezzo.

La rimozione della trasmissione produce una variazione del MAE pressoché nulla, mentre l'eliminazione dell'area geografica determina un peggioramento contenuto entro il limite progettuale.

Abbiamo quindi individuato due ulteriori candidate alla rimozione:

- il tipo di trasmissione;
- l'area geografica.

![Prestazioni predittive dopo la rimozione dei blocchi categorici](risultati/prestazioni_selezione_categoriche.png)

_Figura da numerare. Prestazioni predittive dopo la rimozione dei blocchi categorici._

![Contributo predittivo marginale dei blocchi categorici](risultati/contributo_blocchi_categorici.png)

_Figura da numerare. Contributo predittivo marginale dei blocchi categorici._

![Dimensionalità dopo la rimozione dei blocchi categorici](risultati/dimensionalita_selezione_categoriche.png)

_Figura da numerare. Dimensionalità dopo la rimozione dei blocchi categorici._

![Compromesso tra accuratezza e dimensionalità](risultati/compromesso_selezione_categoriche.png)

_Figura da numerare. Compromesso tra accuratezza e dimensionalità._

![Costo computazionale della selezione categorica](risultati/tempi_selezione_categoriche.png)

_Figura da numerare. Costo computazionale della selezione categorica._

La rimozione del blocco marca-modello-allestimento riduce la dimensionalità del 76,15% e il tempo equivalente da 111,52 a 73,96 secondi, ma aumenta il MAE del 32,69%. Il risparmio non giustifica quindi la perdita di accuratezza. I tempi sono indicativi e il riferimento proviene da una precedente esecuzione.

#### 2.1.6.3. Selezione combinata delle caratteristiche

Le analisi di ablazione numerica e categorica hanno permesso di individuare quattro caratteristiche candidate alla rimozione:

- P: indicatore delle percorrenze sospette;
- I: interazione tra età e stato di conservazione;
- T: tipo di trasmissione;
- G: area geografica.

La rimozione simultanea di più caratteristiche può produrre effetti differenti rispetto a quelli osservati eliminandole singolarmente.

Per questo motivo abbiamo valutato tutte le possibili combinazioni di rimozione delle quattro candidate.

Il numero complessivo delle configurazioni è pari a 2^4 = 16, includendo la configurazione di riferimento senza alcuna rimozione.

Per ciascuna configurazione abbiamo addestrato cinque regressioni lineari, utilizzando gli stessi fold e condividendo le operazioni di preprocessing all'interno di ciascun fold.

L'esperimento ha comportato l'addestramento di 80 modelli e la produzione di 7.152.480 previsioni out-of-fold.

La configurazione AV, corrispondente alla precedente strategia AB, è stata nuovamente addestrata per verificare la riproducibilità dei risultati.

La differenza rispetto al MAE storico è risultata pari a soli 0,0018 USD, confermando la coerenza delle procedure sperimentali.

| Strategia | Caratteristiche rimosse | MAE OOF (USD) | RMSE OOF (USD) | R² OOF | Variazione MAE (%) | Ammissibile |
| --------- | ----------------------- | ------------: | -------------: | -----: | -----------------: | ----------- |
| AV        | Nessuna                 |      1.891,52 |       3.036,56 | 0,9028 |             0,0000 | Sì          |
| AW        | P                       |      1.894,86 |       3.040,61 | 0,9025 |            +0,1763 | Sì          |
| AX        | I                       |      1.891,99 |       3.044,51 | 0,9022 |            +0,0249 | Sì          |
| AY        | T                       |      1.891,42 |       3.036,74 | 0,9027 |            -0,0054 | Sì          |
| AZ        | G                       |      1.900,73 |       3.044,25 | 0,9023 |            +0,4867 | Sì          |
| BA        | P + I                   |      1.895,13 |       3.048,15 | 0,9020 |            +0,1909 | Sì          |
| BB        | P + T                   |      1.894,73 |       3.040,75 | 0,9025 |            +0,1694 | Sì          |
| BC        | P + G                   |      1.904,08 |       3.048,36 | 0,9020 |            +0,6638 | No          |
| BD        | I + T                   |      1.891,88 |       3.044,65 | 0,9022 |            +0,0190 | Sì          |
| BE        | I + G                   |      1.901,19 |       3.052,14 | 0,9018 |            +0,5109 | No          |
| BF        | T + G                   |      1.900,51 |       3.044,31 | 0,9023 |            +0,4749 | Sì          |
| BG        | P + I + T               |      1.895,03 |       3.048,22 | 0,9020 |            +0,1853 | Sì          |
| BH        | P + I + G               |      1.904,32 |       3.055,78 | 0,9015 |            +0,6765 | No          |
| BI        | P + T + G               |      1.903,86 |       3.048,41 | 0,9020 |            +0,6522 | No          |
| BJ        | I + T + G               |      1.900,98 |       3.052,15 | 0,9018 |            +0,5000 | Sì          |
| BK        | P + I + T + G           |      1.904,13 |       3.055,84 | 0,9015 |            +0,6664 | No          |

![Prestazioni predittive delle configurazioni combinate](risultati/prestazioni_selezione_combinata.png)

_Figura da numerare. Confronto del MAE e del RMSE delle sedici configurazioni sperimentali._

Il valore massimo ammissibile del MAE, calcolato utilizzando i risultati non arrotondati, è pari a 1.900,9794 USD.

Undici configurazioni, compresa quella di riferimento, rispettano il criterio progettuale.

![Variazione del MAE dopo la rimozione combinata](risultati/variazione_mae_selezione_combinata.png)

_Figura da numerare. Variazione del MAE rispetto alla configurazione AV e limite massimo di peggioramento dello 0,5%._

La strategia AY presenta il MAE minimo, mentre la strategia BJ rappresenta la configurazione ammissibile con il minor numero di caratteristiche.

La scelta finale non può tuttavia essere effettuata considerando esclusivamente queste due informazioni.

#### 2.1.6.4. Analisi dei sottogruppi problematici

Per approfondire gli effetti della selezione abbiamo analizzato separatamente le osservazioni caratterizzate da letture sospette del contachilometri e da valori originariamente mancanti.

| Sottogruppo                                | Vendite nel training set |
| ------------------------------------------ | -----------------------: |
| Percorrenze sospette complessive           |                    1.105 |
| Percorrenza pari a 1                       |                    1.050 |
| Percorrenza pari a 999.999                 |                       55 |
| Condizione mancante                        |                    9.474 |
| Percorrenza originariamente mancante       |                       75 |
| Condizione e percorrenza entrambe mancanti |                       53 |

I sottogruppi possono sovrapporsi e non costituiscono necessariamente una partizione del training set.

![Effetto della selezione combinata sui sottogruppi problematici](risultati/errori_sottogruppi_selezione_combinata.png)

_Figura da numerare. Variazioni percentuali del MAE nei sottogruppi problematici rispetto alla configurazione AV. Sono rappresentate soltanto le configurazioni che rispettano la soglia progettuale._

**Indicatore delle percorrenze sospette**

La rimozione dell'indicatore delle percorrenze sospette, rappresentata dalla strategia AW, determina un incremento complessivo del MAE di appena lo 0,1763%.

Tuttavia, analizzando separatamente le percorrenze sospette emergono risultati sensibilmente differenti.

| Sottogruppo                   | MAE con indicatore (USD) | MAE senza indicatore (USD) | Peggioramento |
| ----------------------------- | -----------------------: | -------------------------: | ------------: |
| Tutte le percorrenze sospette |                 2.677,52 |                   3.754,82 |        40,23% |
| Percorrenza pari a 1          |                 2.711,24 |                   3.741,58 |        38,00% |
| Percorrenza pari a 999.999    |                 2.033,82 |                   4.007,57 |        97,05% |

Le percorrenze sospette costituiscono soltanto lo 0,2472% delle vendite del training set.

Di conseguenza, il MAE complessivo non evidenzia adeguatamente il forte peggioramento osservato in questi sottogruppi.

Questo risultato dimostra l'importanza di affiancare alle metriche globali una valutazione specifica delle osservazioni problematiche.

Abbiamo quindi deciso di mantenere l'indicatore delle percorrenze sospette.

**Interazione tra età e stato di conservazione**

La rimozione dell'interazione comporta un incremento del MAE complessivo pari a soli 0,47 USD.

Tuttavia, il RMSE aumenta da 3.036,56 a 3.044,51 USD e il numero di previsioni negative passa da 11.157 a 12.304, con un incremento relativo del 10,28%.

La rimozione migliora invece del 2,44% il MAE delle osservazioni con stato di conservazione mancante.

Considerando complessivamente questi risultati e il fatto che l'interazione occupa una sola colonna della matrice delle caratteristiche, abbiamo deciso di mantenerla.

![Numero di previsioni negative nelle configurazioni combinate](risultati/negative_selezione_combinata.png)

_Figura da numerare. Numero di previsioni negative ottenute durante la cross-validation per ciascuna configurazione._

Le previsioni negative costituiscono un limite della regressione lineare applicata direttamente al prezzo di vendita e saranno approfondite nella successiva fase di modellazione.

**Tipo di trasmissione**

La rimozione della trasmissione produce una riduzione del MAE pari a 0,10 USD e un incremento del RMSE pari a 0,18 USD.

Anche nei sottogruppi problematici le variazioni risultano contenute.

Non possiamo attribuire significatività statistica a queste differenze, ma possiamo concludere che la trasmissione fornisce un contributo predittivo marginale trascurabile nella configurazione lineare analizzata.

Abbiamo quindi deciso di rimuoverla dalla rappresentazione selezionata.

**Area geografica**

La rimozione dell'area geografica comporta l'eliminazione di 37 colonne, ma determina un aumento del MAE in tutti e cinque i fold.

Il peggioramento medio è pari a 9,21 USD, equivalente allo 0,4867%.

Nonostante il rispetto del limite progettuale, la perdita di accuratezza risulta sistematica, mentre la riduzione della dimensionalità è pari a circa l'1,04%.

Abbiamo pertanto deciso di mantenere l'area geografica, privilegiando l'accuratezza predittiva.

#### 2.1.6.5. Scelta della configurazione finale

Dopo aver valutato il comportamento complessivo delle configurazioni e gli effetti sui sottogruppi problematici, abbiamo confrontato quattro strategie principali.

| Metrica                               |       AV |       AY |       AZ |       BF |
| ------------------------------------- | -------: | -------: | -------: | -------: |
| MAE OOF (USD)                         | 1.891,52 | 1.891,42 | 1.900,73 | 1.900,51 |
| RMSE OOF (USD)                        | 3.036,56 | 3.036,74 | 3.044,25 | 3.044,31 |
| R² OOF                                |   0,9028 |   0,9027 |   0,9023 |   0,9023 |
| Numero medio di caratteristiche       |  3.545,2 |  3.543,2 |  3.508,2 |  3.506,2 |
| Previsioni negative                   |   11.157 |   11.172 |   11.081 |   11.098 |
| Tempo equivalente per cinque fold (s) |   110,75 |   108,80 |    99,50 |    95,64 |

![Riduzione della dimensionalità nelle configurazioni combinate](risultati/dimensionalita_selezione_combinata.png)

_Figura da numerare. Numero medio di colonne eliminate rispetto alla configurazione AV._

![Costo computazionale delle configurazioni combinate](risultati/tempi_selezione_combinata.png)

_Figura da numerare. Tempo equivalente di valutazione delle configurazioni sui cinque fold._

La configurazione BF rappresenta una possibile alternativa qualora si volesse privilegiare il costo computazionale.

Considerando tuttavia il limitato risparmio di dimensionalità, abbiamo selezionato la strategia AY, che prevede esclusivamente la rimozione del tipo di trasmissione.

La configurazione selezionata comprende le seguenti caratteristiche numeriche:

| Caratteristica                      | Descrizione                                                  |
| ----------------------------------- | ------------------------------------------------------------ |
| Età del veicolo                     | Differenza tra anno di vendita e anno del modello            |
| Logaritmo della percorrenza         | Trasformazione logaritmica della lettura del contachilometri |
| Stato di conservazione              | Punteggio normalizzato sulla scala da 1 a 5                  |
| Indicatore percorrenza sospetta     | Indicatore delle letture pari a 1 o 999.999                  |
| Indicatore condizione mancante      | Indicatore dell'assenza del punteggio di conservazione       |
| Percorrenza annua                   | Stima della percorrenza rapportata all'età del veicolo       |
| Età quadratica centrata             | Termine quadratico costruito dopo la centratura              |
| Interazione età-condizione centrata | Prodotto delle caratteristiche centrate                      |

Le variabili categoriche mantenute sono:

| Blocco categorico          | Informazione rappresentata                           |
| -------------------------- | ---------------------------------------------------- |
| Marca                      | Produttore del veicolo                               |
| Marca-modello              | Identificazione del modello all'interno della marca  |
| Marca-modello-allestimento | Identificazione della specifica versione del veicolo |
| Carrozzeria                | Tipologia di carrozzeria                             |
| Area geografica            | Area geografica associata alla vendita               |

La configurazione mantiene quindi otto caratteristiche numeriche e cinque blocchi categorici, per un totale medio di 3.543,2 colonne dopo la codifica e la selezione effettuate nei cinque fold.

Restano confermate la frequenza minima delle categorie pari a 5, la centratura combinata Z, la gestione delle categorie di riferimento AB e la tolleranza numerica pari a 10^-6.

#### 2.1.6.6. Bilancio del feature engineering

Le attività di preparazione, trasformazione e selezione delle caratteristiche hanno permesso di migliorare progressivamente le prestazioni della regressione lineare.

| Fase                                      | MAE OOF (USD) |
| ----------------------------------------- | ------------: |
| Caratteristiche numeriche originali       |      4.999,91 |
| Gestione delle percorrenze sospette       |      4.995,61 |
| Gestione dei valori mancanti              |      4.979,06 |
| Trasformazioni numeriche                  |      4.814,02 |
| Introduzione delle variabili categoriche  |      1.958,40 |
| Ottimizzazione della frequenza minima     |      1.891,50 |
| Ottimizzazione numerica e centratura      |      1.891,51 |
| Gestione delle ridondanze categoriche     |      1.891,52 |
| Selezione combinata delle caratteristiche |      1.891,42 |

Rispetto alla configurazione iniziale del feature engineering, il MAE si è ridotto di 3.108,49 USD, corrispondenti a un miglioramento del 62,17%.

Il maggiore contributo è stato ottenuto attraverso l'introduzione delle informazioni relative a marca, modello e allestimento.

L'intero percorso evidenzia come la qualità della rappresentazione dei dati possa influenzare significativamente la capacità predittiva di un algoritmo, anche mantenendo invariata la tipologia di modello utilizzata.

I risultati ottenuti presentano tuttavia alcuni limiti:

- le metriche derivano dalla cross-validation sul training set;
- la soglia dello 0,5% costituisce una scelta progettuale e non un test di significatività statistica;
- le conclusioni sulla selezione delle caratteristiche dipendono dall'algoritmo utilizzato;
- i sottogruppi poco numerosi richiedono cautela nell'interpretazione;
- i tempi computazionali dipendono dall'ambiente hardware e dalle condizioni di esecuzione;
- il problema delle previsioni negative non è ancora stato risolto.

La configurazione AY rappresenta pertanto la rappresentazione selezionata mediante regressione lineare, prima della valutazione separata della variabile MMR e del confronto con gli altri algoritmi predittivi.

Il test set non è stato utilizzato durante questi esperimenti di selezione e nessuna osservazione è stata eliminata dal dataset filtrato.

### 2.1.7. Valutazione della variabile MMR

Il Manheim Market Report (MMR) è una valutazione del mercato automobilistico all’ingrosso. La documentazione ufficiale di Manheim descrive un sistema basato sulle transazioni storiche, con maggiore peso alle vendite recenti e aggiornamenti periodici; la guida agli acquirenti mostra che la valutazione può essere consultata nel contesto dell’asta. Queste fonti descrivono il servizio, ma non attestano quando siano stati estratti i valori MMR contenuti nel dataset delle vendite del 2014–2015. Non è quindi possibile escludere che la valutazione incorpori informazioni successive alla vendita da prevedere. La correlazione elevata, da sola, non dimostra data leakage. Il modello assistito viene considerato un esperimento condizionato alla disponibilità preventiva del MMR, non un risultato prospettico verificato.

#### Analisi preliminare

L’analisi preliminare riguarda esclusivamente le 447.030 vendite del training set. Tutti i valori MMR sono positivi e finiti; non sono necessarie imputazioni in questo insieme. Il minimo è 25 USD, il massimo 182.000 USD, la media 13.768,40 USD e la mediana 12.250 USD. I prezzi effettivi hanno media 13.609,79 USD e mediana 12.100 USD. Pearson e Spearman sono rispettivamente 0,983992 e 0,979501.

Usando direttamente MMR come previsione, il MAE è 1.085,96 USD, il RMSE 1.744,80 USD e R² 0,967893. Definendo lo scostamento come prezzo effettivo meno MMR, la media è −158,61 USD e la mediana −50 USD: si osservano 208.988 sottostime, 229.062 sovrastime e 8.980 coincidenze. Il 63,43% delle vendite presenta uno scostamento assoluto non superiore a 1.000 USD e l’86,54% non superiore a 2.000 USD. I grafici limitano la visualizzazione ma non eliminano osservazioni dalle statistiche: 59 punti sono fuori scala nello scatter di 20.000 vendite e 1.192 nell’istogramma degli scostamenti.

![Relazione tra MMR e prezzo effettivo](risultati/scatter_mmr_prezzo.png)

_Figura da numerare. Relazione tra MMR e prezzo effettivo._

![Distribuzione degli scostamenti tra prezzo e MMR](risultati/distribuzione_errori_mmr.png)

_Figura da numerare. Distribuzione degli scostamenti tra prezzo e MMR._

![MAE relativo del MMR diretto per fascia](risultati/errore_relativo_mmr_per_fascia.png)

_Figura da numerare. MAE relativo del MMR diretto per fascia._

#### Confronto delle strategie predittive

La suddivisione per VIN mantiene 440.227 VIN e 447.030 vendite in addestramento e 110.057 VIN e 111.769 vendite nel test, senza sovrapposizioni. La valutazione usa GroupKFold a cinque fold sul training set: 357.624 vendite per addestramento e 89.406 per validazione in ciascun fold. Le trasformazioni apprese dai dati sono stimate all’interno del fold di addestramento. La configurazione AY mantiene otto feature numeriche, cinque blocchi categorici, centratura Z, categorie di riferimento AB, frequenza minima 5 e tolleranza 10^-6. Il prezzo effettivo non viene impiegato come predittore; nel modello BP viene utilizzato solo per costruire il target di addestramento, pari a prezzo effettivo meno MMR.

Le cinque strategie sono BL (previsione uguale a MMR), BM (regressione lineare sul solo MMR con intercetta), BN (regressione autonoma AY riaddestrata), BO (AY con aggiunta di MMR come predittore) e BP (regressione AY sul residuo rispetto a MMR, sommando poi MMR alla previsione del residuo). In BL e BP il coefficiente del MMR è fissato a 1; in BM e BO viene stimato. Le metriche sono calcolate sulle previsioni out-of-fold (OOF) concatenate. Non viene applicato alcun limite inferiore alle previsioni. Il test non è utilizzato in questi esperimenti, ma era già stato consultato nelle regressioni preliminari: non costituisce un insieme completamente indipendente dalle scelte esplorative.

| Strategia | Descrizione | MAE (USD) | RMSE (USD) | R² | Previsioni negative |
| --- | ---: | ---: | ---: | ---: | ---: |
| BL | MMR diretto | 1.085,96 | 1.744,80 | 0,967893 | 0 |
| BM | Regressione sul solo MMR | 1.090,50 | 1.735,35 | 0,968240 | 28 |
| BN | Configurazione AY senza MMR | 1.891,42 | 3.036,74 | 0,902743 | 11.172 |
| BO | AY + MMR | 967,77 | 1.531,95 | 0,975249 | 1.636 |
| BP | Correzione dei residui MMR | 971,19 | 1.542,54 | 0,974906 | 1.646 |

BO presenta il MAE minimo, 967,77 USD, con una riduzione di 118,19 USD (10,88%) rispetto a BL e di 923,65 USD (48,83%) rispetto a BN. BP migliora BL di circa 114,76 USD; BM riduce leggermente il RMSE ma aumenta il MAE di 4,54 USD rispetto al riferimento. BO è migliore in tutti e cinque i fold per MAE. La deviazione standard dei MAE dei fold è 1,67 USD per BO, 2,33 per BP e 2,83 per BL; questo misura la variabilità tra le suddivisioni, non l’incertezza della previsione su vendite future.

![Confronto delle prestazioni predittive con e senza MMR](risultati/prestazioni_confronto_mmr.png)

_Figura da numerare. Confronto delle prestazioni predittive con e senza MMR._

![Riduzione del MAE rispetto al MMR diretto](risultati/miglioramento_confronto_mmr.png)

_Figura da numerare. Riduzione del MAE rispetto al MMR diretto._

#### Analisi per fascia di prezzo

| Fascia | Vendite | BL | BM | BN | BO | BP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Meno di 5.000 | 81.932 | 929,03 | 907,07 | 1.702,55 | 795,08 | 801,54 |
| 5.000 - 9.999 | 87.847 | 1.120,51 | 1.106,11 | 1.660,73 | 921,10 | 921,66 |
| 10.000 - 19.999 | 186.080 | 970,56 | 978,99 | 1.601,22 | 878,99 | 882,48 |
| 20.000 - 29.999 | 66.575 | 1.272,62 | 1.301,21 | 2.082,08 | 1.170,31 | 1.181,21 |
| 30.000 - 49.999 | 21.804 | 1.710,45 | 1.776,30 | 4.152,49 | 1.663,69 | 1.657,98 |
| 50.000 e oltre | 2.792 | 2.966,71 | 3.033,58 | 11.829,37 | 3.157,20 | 3.049,70 |

![MAE per fascia di prezzo effettivo](risultati/mae_fasce_confronto_mmr.png)

_Figura da numerare. MAE per fascia di prezzo effettivo._

![MAE relativo per fascia di prezzo effettivo](risultati/mae_relativo_fasce_confronto_mmr.png)

_Figura da numerare. MAE relativo per fascia di prezzo effettivo._

#### Sottogruppi, stabilità e limiti

| Sottogruppo | Vendite | BL | BM | BN | BO | BP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Percorrenze sospette | 1.105 | 4.724,89 | 4.637,93 | 2.677,23 | 3.106,02 | 3.200,65 |
| Odometer = 1 | 1.050 | 4.855,44 | 4.765,25 | 2.710,73 | 3.084,34 | 3.170,40 |
| Odometer = 999999 | 55 | 2.232,73 | 2.207,18 | 2.037,75 | 3.520,02 | 3.778,07 |
| Altre percorrenze | 445.925 | 1.076,94 | 1.081,71 | 1.889,47 | 962,47 | 965,67 |
| Condizione mancante | 9.474 | 1.182,51 | 1.166,24 | 2.075,11 | 1.153,11 | 1.165,36 |
| Percorrenza mancante | 75 | 2.067,17 | 2.019,57 | 3.019,98 | 1.931,82 | 1.943,69 |
| Entrambi mancanti | 53 | 1.728,55 | 1.687,66 | 2.786,48 | 1.607,42 | 1.590,62 |
| Entrambi disponibili | 437.534 | 1.083,78 | 1.088,77 | 1.887,36 | 963,67 | 966,90 |

BO migliora il MMR diretto in cinque fasce su sei; sopra o pari a 50.000 USD BL resta migliore. Il MAE relativo è 100 × MAE / prezzo medio effettivo della fascia, non il MAPE. Le fasce di prezzo effettivo servono solo alla valutazione degli errori e non possono essere utilizzate per scegliere il modello al momento della previsione. I veicoli economici presentano errori relativi particolarmente elevati. Per le percorrenze sospette BN risulta più accurato dei modelli assistiti; il gruppo con lettura 999.999 contiene appena 55 vendite. I gruppi possono sovrapporsi e quelli poco numerosi non consentono conclusioni generali. Non è dimostrato che le letture anomale causino errori nella valutazione MMR.

Le previsioni negative sono 11.172 per BN e 1.636 per BO (1.632 nella fascia inferiore a 5.000 USD); il problema non è eliminato dall’aggiunta di MMR. La correzione delle previsioni negative dovrà essere valutata nella fase di confronto dei modelli, senza utilizzare il test per scegliere la strategia. Il coefficiente medio MMR di BM è circa 0,991 e quello di BO circa 0,936 sulla scala originale; a parità delle altre feature, un incremento di 1.000 USD del MMR è associato in BO a circa 936 USD di incremento previsto. Non è una quota di prezzo spiegato né una relazione causale.

![Numero di previsioni negative](risultati/negative_confronto_mmr.png)

_Figura da numerare. Numero di previsioni negative._

![Stabilità del coefficiente MMR nei fold](risultati/coefficienti_confronto_mmr.png)

_Figura da numerare. Stabilità del coefficiente MMR nei fold._

#### Configurazioni adottate e conclusione del feature engineering

Si adottano due percorsi: **AY/BN come modello autonomo principale**, indipendente dal MMR, e **BO come modello assistito complementare**, utilizzabile in modo prospettico solo se la disponibilità preventiva del MMR sarà dimostrata. Il primo utilizza otto feature numeriche e cinque blocchi categorici; il secondo aggiunge MMR. Entrambi escludono la trasmissione. Le dimensionalità medie sono rispettivamente 3.543,2 e 3.544,2 colonne. La scelta riguarda la rappresentazione valutata mediante regressione lineare, non implica che sia ottimale per tutti gli algoritmi. Il confronto successivo tra algoritmi e l’ottimizzazione saranno condotti sul training set con validazione per VIN. Il dataset filtrato resta invariato.

#### Riferimenti specifici per MMR

- [Manheim, Manheim Market Report (MMR) Help](https://site.manheim.com/tutorials/manheim-market-report-help).
- [Manheim, Simulcast Buyer’s Guide](https://site.manheim.com/en/help/simulcast/simulcast_buyers_guide_en.html).
- [Manheim, How to Make Sense of Manheim Market Report (MMR) in a Volatile Market, 2 aprile 2020](https://press.manheim.com/2020-04-02-How-to-Make-Sense-of-Manheim-Market-Report-MMR-in-a-Volatile-Market).


## Previsione del prezzo di vendita

### Suddivisione per VIN

Le 558.799 vendite si riferiscono a **550.284 VIN distinti**. Abbiamo individuato 8.326 VIN presenti più volte, ai quali sono associate complessivamente 16.841 vendite. Dividendo casualmente le singole righe, vendite dello stesso veicolo potrebbero comparire sia nell’addestramento sia nel test. Per valutare la capacità dei modelli di stimare il prezzo di veicoli mai osservati durante l’addestramento, abbiamo quindi effettuato la suddivisione per VIN.

Abbiamo ordinato i VIN distinti e li abbiamo suddivisi casualmente, assegnandone circa l’80% all’addestramento e il 20% al test. Abbiamo utilizzato un seme fisso (`random_state=42`) per rendere la suddivisione riproducibile. Ogni vendita è stata poi assegnata al gruppo del proprio VIN.

| Insieme       | Veicoli distinti (VIN) | Vendite |
| ------------- | ---------------------: | ------: |
| Addestramento |                440.227 | 447.030 |
| Test          |                110.057 | 111.769 |
| Totale        |                550.284 | 558.799 |

Il controllo sull’intersezione dei due insiemi ha confermato che **nessun VIN compare sia nell’addestramento sia nel test**.

### Modello di riferimento e regressioni lineari

Per confrontare i modelli abbiamo utilizzato l’errore assoluto medio (_Mean Absolute Error_, MAE). Per ogni vendita del test abbiamo calcolato la differenza in valore assoluto tra il prezzo previsto e quello effettivo, quindi abbiamo fatto la media di queste differenze. Il MAE indica di quanti dollari, in media, la previsione si discosta dal prezzo di vendita.

Come modello di riferimento (_baseline_) abbiamo assegnato a ogni vendita del test lo stesso prezzo previsto, pari a **12.100 USD**. Questo valore è la mediana dei prezzi delle 447.030 vendite di addestramento. Abbiamo scelto la mediana perché, tra tutte le previsioni costanti, minimizza l’errore assoluto medio sui dati di addestramento.

Abbiamo quindi addestrato una prima regressione lineare utilizzando l’anno del modello (`year`) e la lettura del contachilometri (`odometer`). Alla seconda regressione abbiamo aggiunto il punteggio ricavato da `condition`, per misurare quanto la conoscenza dello stato di conservazione migliori la previsione.

Per mantenere tutte le vendite nel confronto, abbiamo sostituito i valori mancanti di ciascun predittore con la mediana della rispettiva variabile, calcolata sulle sole vendite di addestramento. Abbiamo applicato gli stessi valori di sostituzione ai dati di test.

| Modello                                                    | MAE sul test (USD) | Riduzione del MAE rispetto alla baseline |
| ---------------------------------------------------------- | -----------------: | ---------------------------------------: |
| Baseline a prezzo mediano                                  |           7.026,64 |                                        — |
| Regressione con anno e percorrenza                         |           5.299,68 |                                   24,58% |
| Regressione con anno, percorrenza e stato di conservazione |           5.022,26 |                                   28,53% |

![Errore assoluto medio della baseline e delle due regressioni sulle stesse vendite di test](risultati/errore_modelli.png)

_Figura 30. Errore assoluto medio (MAE) in dollari per vendita sulle stesse 111.769 vendite di test. Le barre più corte indicano stime più vicine al prezzo effettivo. Gli importi nel grafico sono arrotondati al dollaro._

La riduzione maggiore dell’errore si osserva quando si passa dal prezzo mediano a una previsione che tiene conto dell’anno e della percorrenza del veicolo. Il MAE scende di 1.726,96 USD per vendita. Aggiungendo lo stato di conservazione, l’errore diminuisce di altri 277,42 USD, con un miglioramento del **5,23% rispetto alla regressione con due variabili**. Rispetto alla baseline, la riduzione complessiva è di **2.004,38 USD per vendita**.

### Confronto delle regressioni per fascia di percorrenza

Per approfondire il confronto tra le due regressioni lineari, abbiamo suddiviso le 111.769 vendite di test nelle stesse quattro fasce di percorrenza utilizzate durante l’analisi esplorativa. Abbiamo inoltre considerato separatamente le vendite per le quali la lettura del contachilometri non è disponibile.

Per ciascuna fascia abbiamo calcolato il MAE dei due modelli, mantenendo le previsioni ottenute dalle regressioni già addestrate. In questo modo possiamo verificare se l’aggiunta dello stato di conservazione riduce l’errore in misura diversa a seconda della percorrenza del veicolo.

| Fascia di percorrenza       | Vendite | MAE senza condizione (USD) | MAE con condizione (USD) | Riduzione (USD) |
| --------------------------- | ------: | -------------------------: | -----------------------: | --------------: |
| Meno di 25.000              |  23.610 |                   7.336,60 |                 7.093,90 |          242,69 |
| Da 25.000 a meno di 50.000  |  30.631 |                   5.990,89 |                 5.697,17 |          293,71 |
| Da 50.000 a meno di 100.000 |  30.119 |                   4.952,36 |                 4.562,16 |          390,19 |
| Da 100.000 in su            |  27.390 |                   3.151,47 |                 2.986,05 |          165,41 |
| Contachilometri mancante    |      19 |                   7.244,04 |                 7.387,61 |         -143,56 |
| Totale                      | 111.769 |                   5.299,68 |                 5.022,26 |          277,42 |

L’aggiunta dello stato di conservazione riduce il MAE in tutte e quattro le fasce di percorrenza. Il miglioramento maggiore si osserva nella fascia da 50.000 a meno di 100.000, nella quale l’errore diminuisce di **390,19 USD per vendita**, pari al 7,88% rispetto alla regressione con anno e percorrenza.

Una possibile interpretazione è che, nelle fasce di percorrenza intermedie, veicoli con letture simili del contachilometri possano presentare stati di conservazione differenti. La conoscenza di questa caratteristica contribuisce quindi a migliorare la stima del prezzo di vendita.

Osserviamo inoltre che il MAE diminuisce all’aumentare della fascia di percorrenza in entrambi i modelli. Questo risultato deve essere interpretato tenendo conto dei prezzi mediani individuati durante l’analisi esplorativa, che passano da 18.400 USD nella prima fascia a 3.900 USD nell’ultima. Un errore assoluto inferiore non implica necessariamente una maggiore precisione rispetto al valore del veicolo.

Nelle 19 vendite con contachilometri mancante, l’aggiunta dello stato di conservazione aumenta invece il MAE di 143,56 USD. Il numero ridotto di osservazioni non consente di generalizzare questo risultato.

Le riduzioni riportate nella tabella sono state calcolate prima dell’arrotondamento dei singoli MAE.

### Limiti della valutazione e sviluppi successivi

Le regressioni presentate costituiscono un confronto preliminare. L’analisi esplorativa è stata condotta sull’intero dataset e il test per VIN è già stato utilizzato per valutare i modelli iniziali. Non è quindi opportuno considerare tale test come un insieme finale completamente indipendente dalle scelte esplorative. Nelle fasi successive, le trasformazioni apprese dai dati e la selezione degli iperparametri dovranno essere effettuate esclusivamente sui dati di addestramento, mediante validazione per gruppi di VIN. I risultati sul test già consultato dovranno essere interpretati tenendo conto di questo limite.


### 2.2 – Confronto iniziale degli algoritmi di regressione

Il confronto iniziale mantiene le configurazioni AY (autonoma, senza MMR) e BO (assistita, con MMR), definite durante il feature engineering. AY comprende otto caratteristiche numeriche e cinque blocchi categorici, con soglia minima 5, centratura Z, codifica AB e rimozione della trasmissione; BO aggiunge MMR standardizzato. Manteniamo il medesimo preprocessing per garantire la comparabilità, senza assumere che sia ottimale per ciascun algoritmo.

La GroupKFold a cinque fold utilizza esclusivamente le 447.030 vendite del training (440.227 VIN distinti): 357.624 osservazioni di addestramento e 89.406 di validazione per fold, senza VIN condivisi. Le trasformazioni sono apprese solo sul training del fold. Ogni vendita riceve una previsione OOF per configurazione e algoritmo. Il test di 111.769 vendite non viene utilizzato in questa fase; era già stato consultato nelle regressioni preliminari, quindi non va descritto come completamente indipendente da tutte le scelte precedenti. Il MAE è il criterio primario; RMSE, R², stabilità, plausibilità economica e tempi completano il confronto.

### 2.2.1 – Centralizzazione del preprocessing

Il modulo `modelli/preprocessing.py` riutilizza le funzioni già sperimentate (`prepara_training`, `prepara_fold`, `seleziona_caratteristiche`, `costruisci_matrice`, `recupera_mmr`). AY è costruita una sola volta per fold; BO aggiunge la colonna MMR, scalata con `StandardScaler` appreso sul training. Le matrici sono conservate in formato CSR. `verifica_preprocessing.py` controlla copertura, separazione dei VIN, dimensioni, finitezza e corrispondenza esatta delle colonne AY con le prime colonne di BO.

| Fold | AY | BO |
| --- | --- | --- |
| 1 | 3.543 | 3.544 |
| 2 | 3.543 | 3.544 |
| 3 | 3.542 | 3.543 |
| 4 | 3.546 | 3.547 |
| 5 | 3.542 | 3.543 |
| Media | 3.543,2 | 3.544,2 |

Nel primo fold, AY occupa 51,28 MiB in CSR contro 9.666,91 MiB teorici in formato denso; BO 55,37 MiB contro 9.669,64 MiB. Le matrici di validazione occupano rispettivamente 12,82 e 13,85 MiB in CSR. Il risparmio per le matrici di addestramento è circa 99,47% e 99,43%. La densità è rispettivamente 0,3443% e 0,3724%. La memoria teorica densa è calcolata senza effettuare la conversione; la memoria CSR considera gli array `data`, `indices` e `indptr`, non l’intero processo Python. La verifica ha richiesto 14,83 s effettivi (tempi equivalenti AY 11,78 s, BO 12,13 s). Non sono stati addestrati modelli in questa verifica.

### 2.2.2 – Centralizzazione della valutazione e regressione lineare

`valutazione.py` clona ogni stimatore prima del fit, registra previsioni OOF nell’ordine originale, verifica copertura unitaria, calcola metriche sui singoli fold e sull’insieme OOF completo e salva i CSV. `confronto_regressori.py` verifica la riproducibilità delle prestazioni storiche: MAE 1.891,42 e 967,77 USD, RMSE 3.036,74 e 1.531,95 USD, R² 0,902743 e 0,975249, rispettivamente per AY e BO; anche le 11.172 e 1.636 previsioni negative coincidono. Le tolleranze di confronto sono 0,10 USD per MAE/RMSE, 0,000002 per R², 0,01 per le feature medie e zero per i conteggi negativi. I controlli sono stati superati. Non vengono corrette le previsioni negative.

La regressione lineare minimizza la somma dei quadrati dei residui; la tolleranza del solutore sparso resta 10⁻⁶. Questo esperimento riproduce il riferimento del feature engineering senza modificare il dataset.

### 2.2.3 – Ridge Regression

Ridge aggiunge alla somma dei quadrati dei residui la penalità L2 α × somma dei quadrati dei coefficienti (esclusa l’intercetta). La regolarizzazione può stabilizzare la stima in presenza di dipendenze tra caratteristiche, senza eliminare direttamente le colonne. Usiamo α=1 e il solutore LSQR compatibile con matrici sparse. In AY il MAE aumenta di 6,35 USD (+0,34%), mentre in BO diminuisce di 1,34 USD (−0,14%); la direzione è la stessa in tutti e cinque i fold. Il tempo equivalente diminuisce del 46,72% in AY e del 44,24% in BO. Il vantaggio principale osservato è computazionale. Il numero effettivo di iterazioni non è stato registrato e α non è ancora ottimizzato.

### 2.2.4 – Decision Tree Regressor

L’albero suddivide ricorsivamente le osservazioni secondo la riduzione dell’errore quadratico. La previsione è la media dei prezzi della foglia: con target positivi, le previsioni sono positive. La profondità è limitata a 20, con almeno 20 osservazioni per suddivisione e 10 per foglia (parametri effettivamente eseguiti). L’albero peggiora il MAE rispetto alla lineare in tutti i fold: +37,82% in AY e +6,73% in BO. BO migliora comunque il MMR diretto di circa il 4,89%. La codifica one-hot, i vincoli strutturali e la varianza dell’albero sono possibili spiegazioni, non cause dimostrate. La profondità effettiva, i nodi e le metriche sul training non sono stati registrati.

### 2.2.5 – Random Forest Regressor

La foresta aggrega la media delle previsioni di 50 alberi, costruiti su campioni bootstrap e con selezione casuale delle caratteristiche candidate. Manteniamo profondità 20, minimo 20 per suddivisione e 10 per foglia; ogni bootstrap estrae l’80% delle osservazioni del fold con reinserimento, `max_features=0.3`, `n_jobs=4`. La valutazione resta GroupKFold, non out-of-bag. Sono stati addestrati 500 alberi complessivamente. La foresta migliora l’albero singolo in AY (−2,94% MAE) e BO (−9,23%). In AY resta meno accurata della lineare; in BO raggiunge 937,53 USD, circa il 13,67% in meno del MMR diretto. Il RMSE BO è però maggiore di Ridge e della lineare. Le previsioni sono tutte positive senza clipping. Il costo equivalente BO è circa 14,5 volte quello di Ridge BO, per un miglioramento del MAE di circa il 2,99%.

### 2.2.6 – Gradient Boosting Regressor

Il boosting costruisce alberi sequenziali per approssimare il gradiente negativo della perdita; con perdita quadratica apprende i residui. La previsione viene aggiornata come F_m(x) = F_(m−1)(x) + η h_m(x). La configurazione iniziale usa 50 stadi, learning rate 0,1, profondità 4, subsample 0,5 e max_features 0,3. L’obiettivo era contenere il costo dopo l’esperimento con la foresta. Non è stato impiegato early stopping interno. Il MAE peggiora rispetto alla lineare di circa l’82,59% in AY e il 27,05% in BO; BO non supera il MMR diretto. La dispersione tra fold BO è elevata (67,93 USD). La perdita sul training osservata durante l’esecuzione continua a diminuire negli ultimi stadi riportati, ma non dimostra che aumentare gli stadi migliori la validazione. Non possiamo distinguere con certezza underfitting e overfitting. I risultati riguardano solo questa configurazione preliminare.

#### Parametri utilizzati

| Algoritmo | Parametri effettivi dell’esperimento |
| --- | --- |
| Linear Regression | `tol=1e-6`, intercetta attiva |
| Ridge | `alpha=1.0`, `solver="lsqr"`, `tol=1e-6`, `max_iter=10000`, intercetta attiva |
| Decision Tree | `criterion="squared_error"`, `splitter="best"`, `max_depth=20`, `min_samples_split=20`, `min_samples_leaf=10`, `max_features=None`, `random_state=42` |
| Random Forest | `n_estimators=50`, `criterion="squared_error"`, `max_depth=20`, `min_samples_split=20`, `min_samples_leaf=10`, `max_features=0.3`, `bootstrap=True`, `max_samples=0.8`, `n_jobs=4`, `random_state=42`, `oob_score=False` |
| Gradient Boosting | `n_estimators=50`, `loss="squared_error"`, `learning_rate=0.1`, `max_depth=4`, `min_samples_split=20`, `min_samples_leaf=10`, `subsample=0.5`, `max_features=0.3`, `random_state=42`, `verbose=1`, `n_iter_no_change=None` |

### 2.2.7 – Confronto complessivo dei regressori

`riepilogo_regressori.py` consolida i CSV a precisione completa senza nuovi addestramenti. Sono state verificate 10 configurazioni e 50 fold, per 50 modelli e 4.470.300 previsioni OOF complessive (non osservazioni distinte). Gli alberi addestrati sono 1.010: 10 singoli, 500 nella foresta e 500 nel boosting. Il MMR diretto BL (MAE 1.085,96 USD, RMSE 1.744,80 USD, R² 0,967893, zero negative) è un benchmark esterno ai cinque regressori, non un modello autonomo.


#### Configurazione AY

| Algoritmo | MAE (USD) | RMSE (USD) | R² | Dev. MAE (USD) | Negative | Tempo (s) |
| --- | --- | --- | --- | --- | --- | --- |
| Linear Regression | 1.891,42 | 3.036,74 | 0,902743 | 4,26 | 11.172 | 110,70 |
| Ridge Regression | 1.897,77 | 3.049,43 | 0,901928 | 3,56 | 11.310 | 58,98 |
| Decision Tree | 2.606,74 | 4.094,72 | 0,823171 | 11,38 | 0 | 88,85 |
| Random Forest | 2.530,06 | 3.982,22 | 0,832753 | 8,31 | 0 | 395,42 |
| Gradient Boosting | 3.453,45 | 5.228,52 | 0,711687 | 19,57 | 5 | 62,53 |


#### Configurazione BO

| Algoritmo | MAE (USD) | RMSE (USD) | R² | Dev. MAE (USD) | Negative | Tempo (s) |
| --- | --- | --- | --- | --- | --- | --- |
| Linear Regression | 967,77 | 1.531,95 | 0,975249 | 1,67 | 1.636 | 94,75 |
| Ridge Regression | 966,43 | 1.529,65 | 0,975323 | 1,76 | 1.604 | 52,83 |
| Decision Tree | 1.032,88 | 1.623,17 | 0,972213 | 2,33 | 0 | 251,82 |
| Random Forest | 937,53 | 1.589,44 | 0,973356 | 3,23 | 0 | 766,21 |
| Gradient Boosting | 1.229,53 | 1.843,37 | 0,964163 | 67,93 | 1 | 70,62 |

I tempi equivalenti sommano preprocessing, fit e previsione su cinque fold per configurazione; poiché AY e BO condividono parte del preprocessing, la somma non coincide con la durata effettiva. Le durate effettive osservate sono 195,98 s (lineare), 102,49 s (Ridge), 331,32 s (albero), 1.152,39 s (foresta), 123,70 s (boosting): totale 1.905,88 s, circa 31 minuti e 46 secondi. Sono misurazioni di singole esecuzioni e non benchmark ripetuti.

![Confronto del MAE](risultati/mae_confronto_regressori.png)

_Figura da numerare. Confronto del MAE. Il MAE privilegia la lineare in AY e la foresta in BO. La linea tratteggiata in BO indica il MMR diretto (BL)._

![Confronto del RMSE](risultati/rmse_confronto_regressori.png)

_Figura da numerare. Confronto del RMSE. Il RMSE penalizza maggiormente gli errori grandi: Ridge BO supera la foresta secondo questa metrica._

![Coefficienti di determinazione](risultati/r2_confronto_regressori.png)

_Figura da numerare. Coefficienti di determinazione. R² è coerente con il RMSE sullo stesso insieme di osservazioni; non costituisce una conferma indipendente._


**AY – MAE per fold (USD)**

| Fold | Linear Regression | Ridge Regression | Decision Tree | Random Forest | Gradient Boosting |
| --- | --- | --- | --- | --- | --- |
| 1 | 1.895,50 | 1.901,03 | 2.611,83 | 2.546,47 | 3.470,93 |
| 2 | 1.883,94 | 1.891,66 | 2.618,65 | 2.526,67 | 3.463,36 |
| 3 | 1.894,28 | 1.899,64 | 2.593,52 | 2.523,62 | 3.434,27 |
| 4 | 1.893,93 | 1.900,65 | 2.617,06 | 2.525,99 | 3.472,90 |
| 5 | 1.889,47 | 1.895,87 | 2.592,65 | 2.527,57 | 3.425,80 |


**BO – MAE per fold (USD)**

| Fold | Linear Regression | Ridge Regression | Decision Tree | Random Forest | Gradient Boosting |
| --- | --- | --- | --- | --- | --- |
| 1 | 966,88 | 965,74 | 1.029,62 | 934,08 | 1.195,19 |
| 2 | 967,75 | 966,27 | 1.032,40 | 935,15 | 1.205,42 |
| 3 | 965,22 | 963,71 | 1.032,40 | 935,97 | 1.345,11 |
| 4 | 968,94 | 967,49 | 1.036,89 | 942,80 | 1.257,18 |
| 5 | 970,07 | 968,97 | 1.033,10 | 939,63 | 1.144,74 |

![MAE nei cinque fold](risultati/mae_fold_regressori.png)

_Figura da numerare. MAE nei cinque fold. I fold non sono una sequenza temporale. Il boosting BO presenta il massimo errore nel terzo fold._

![Differenze appaiate del MAE](risultati/delta_mae_fold_regressori.png)

_Figura da numerare. Differenze appaiate del MAE. Delta = MAE del modello meno MAE della lineare nello stesso fold; valori negativi indicano miglioramento._

![Variabilità del MAE](risultati/stabilita_confronto_regressori.png)

_Figura da numerare. Variabilità del MAE. La deviazione standard descrive la dispersione fra cinque fold, non un intervallo di confidenza._

La lineare è prima per MAE in tutti i fold AY, la foresta in tutti i fold BO. Ridge BO è leggermente migliore della lineare in tutti i fold, ma la differenza è modesta. Il boosting BO ha la maggiore variabilità, con un MAE di 1.345,11 USD nel terzo fold e 1.144,74 USD nel quinto.

![Previsioni negative](risultati/negative_confronto_regressori.png)

_Figura da numerare. Previsioni negative. Albero e foresta non producono prezzi negativi; le scale dei due pannelli sono distinte._

| Algoritmo | AY (%) | BO (%) |
| --- | --- | --- |
| Linear Regression | 2,4992 | 0,3660 |
| Ridge Regression | 2,5300 | 0,3588 |
| Decision Tree | 0,0000 | 0,0000 |
| Random Forest | 0,0000 | 0,0000 |
| Gradient Boosting | 0,0011 | 0,0002 |

L’assenza di prezzi negativi non implica da sola maggiore accuratezza. La correzione dei prezzi negativi e l’eventuale trasformazione del target verranno confrontate in seguito, senza scegliere utilizzando il test.

| Algoritmo | Config. | Errore medio (USD) | Errore mediano (USD) | ≤500 (%) | ≤1.000 (%) | ≤2.000 (%) | ≤5.000 (%) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Linear Regression | AY | 0,34 | -37,32 | 21,63 | 40,76 | 68,11 | 93,67 |
| Ridge Regression | AY | -0,23 | -42,01 | 21,55 | 40,61 | 67,94 | 93,64 |
| Decision Tree | AY | 7,49 | -335,29 | 17,12 | 32,19 | 55,16 | 86,59 |
| Random Forest | AY | 16,38 | -455,47 | 16,28 | 31,05 | 54,76 | 88,25 |
| Gradient Boosting | AY | 2,78 | -1.015,74 | 10,10 | 20,33 | 40,15 | 80,01 |
| Linear Regression | BO | -0,10 | 18,53 | 38,75 | 66,29 | 89,69 | 98,90 |
| Ridge Regression | BO | -0,15 | 18,54 | 38,78 | 66,33 | 89,72 | 98,91 |
| Decision Tree | BO | -0,44 | -7,44 | 38,28 | 63,81 | 87,32 | 98,72 |
| Random Forest | BO | 0,32 | -23,70 | 42,04 | 68,27 | 89,91 | 98,92 |
| Gradient Boosting | BO | 0,11 | -88,80 | 29,72 | 54,65 | 82,80 | 98,34 |

![Percentuali entro soglie di errore](risultati/soglie_errore_regressori.png)

_Figura da numerare. Percentuali entro soglie di errore. Le quattro soglie sono discrete ed equidistanti graficamente, non numericamente. Le percentuali sono cumulative, non intervalli di confidenza._

Gli errori con segno sono definiti come prezzo effettivo meno prezzo previsto: valori negativi indicano sovrastima. Le percentuali entro soglia sono calcolate sulle 447.030 previsioni OOF per combinazione. Per BO la foresta raggiunge il 68,27% entro 1.000 USD, mentre il MMR diretto raggiunge il 63,43%. Il RMSE più alto della foresta rispetto a Ridge è compatibile con una maggiore incidenza di errori grandi, da verificare sui residui individuali.

![Costo computazionale](risultati/tempi_confronto_regressori.png)

_Figura da numerare. Costo computazionale. I tempi equivalenti includono preprocessing, addestramento e previsione; sono misure di singole esecuzioni._

![Compromesso accuratezza-tempo](risultati/compromesso_regressori.png)

_Figura da numerare. Compromesso accuratezza-tempo. L’asse dei tempi è logaritmico e le scale verticali sono separate._

La frontiera di Pareto rispetto a MAE e tempo equivalente comprende lineare e Ridge per AY, Ridge e Random Forest per BO. È un confronto limitato ai cinque algoritmi e ai parametri provati, senza includere la positività o il RMSE come obiettivi aggiuntivi. Ridge AY peggiora il MAE solo dello 0,34% rispetto alla lineare, quasi dimezzando il tempo. Random Forest BO minimizza il MAE ma Ridge BO minimizza il RMSE e il tempo. Nessuno di questi risultati stabilisce una superiorità universale.

AY rimane il percorso principale; BO è complementare e utilizzabile prospetticamente solo se si dimostrerà che MMR era disponibile prima della vendita. La separazione per VIN non risolve un eventuale leakage temporale. Gli iperparametri e la gestione delle previsioni negative saranno valutati nella fase 2.3 sul training, con ricerche mirate e salvataggi intermedi per contenere il costo. La fase 2.4 sarà dedicata alla valutazione finale sul test e la 2.5 all’interpretazione e agli errori. Le singole previsioni OOF non sono state salvate nei CSV di questa fase, quindi non è possibile ricostruire da essi la distribuzione completa dei residui o gli errori per fascia di prezzo. La deviazione standard tra fold non è una misura di significatività statistica; i fold condividono parte dei dati di addestramento.


### 2.3 – Ottimizzazione mirata degli iperparametri (prima parte)

Le configurazioni AY e BO mantengono il preprocessing della fase 2.2, rispettivamente senza e con MMR. La selezione avviene esclusivamente sulle 447.030 vendite del training, con GroupKFold per VIN. Il test di 111.769 vendite non entra in questi esperimenti; era stato tuttavia consultato nelle regressioni preliminari, quindi non va descritto come completamente indipendente da ogni scelta precedente. Il MAE è il criterio principale, integrato da RMSE, complessità, stabilità e costo. Le ricerche a due fold sono screening, non stime indipendenti né dimostrazioni di ottimalità globale.

#### 2.3.1 – Ridge Regression

La penalizzazione L2 limita l'ampiezza dei coefficienti senza imporne l'annullamento. Abbiamo confrontato alpha = 0,01; 0,1; 1; 10; 100; 1.000 su cinque fold, recuperando il riferimento alpha=1. Per BO abbiamo poi provato 20, 50, 200 e 500. Solver lsqr, tolleranza 1e-6, max_iter=10000 e intercetta invariati. La scelta AY è alpha=0,01: il vantaggio rispetto alla regressione lineare è marginale. Per BO scegliamo alpha=100: alpha=200 ha un MAE praticamente identico; alpha=50 presenta RMSE leggermente inferiore. La scelta non elimina le previsioni negative.


| configurazione | alpha | mae | rmse | negative | tempo_totale |
| --- | --- | --- | --- | --- | --- |
| AY | 0,01 | 1.891,39 | 3.036,54 | 11.169 | 108,38 |
| AY | 0,10 | 1.891,94 | 3.037,10 | 11.178 | 92,09 |
| AY | 1,00 | 1.897,77 | 3.049,43 | 11.310 | 58,98 |
| AY | 10,00 | 1.944,50 | 3.134,83 | 12.353 | 33,22 |
| AY | 100,00 | 2.188,64 | 3.633,97 | 15.550 | 20,59 |
| AY | 1.000,00 | 2.725,31 | 4.575,69 | 16.078 | 15,58 |
| BO | 0,01 | 967,74 | 1.531,87 | 1.636 | 97,94 |
| BO | 0,10 | 967,46 | 1.531,35 | 1.627 | 83,30 |
| BO | 1,00 | 966,43 | 1.529,65 | 1.604 | 52,83 |
| BO | 10,00 | 964,23 | 1.527,28 | 1.572 | 30,86 |
| BO | 100,00 | 962,37 | 1.526,77 | 1.575 | 20,13 |
| BO | 1.000,00 | 964,18 | 1.530,50 | 1.501 | 15,96 |


Affinamento BO (include riferimenti già calcolati):

| configurazione | alpha | mae | rmse | negative | tempo_totale |
| --- | --- | --- | --- | --- | --- |
| BO | 0,01 | 967,74 | 1.531,87 | 1.636 | 97,94 |
| BO | 0,10 | 967,46 | 1.531,35 | 1.627 | 83,30 |
| BO | 1,00 | 966,43 | 1.529,65 | 1.604 | 52,83 |
| BO | 10,00 | 964,23 | 1.527,28 | 1.572 | 30,86 |
| BO | 20,00 | 963,45 | 1.526,73 | 1.568 | 25,96 |
| BO | 50,00 | 962,67 | 1.526,51 | 1.568 | 22,29 |
| BO | 100,00 | 962,37 | 1.526,77 | 1.575 | 20,13 |
| BO | 200,00 | 962,37 | 1.527,39 | 1.567 | 18,27 |
| BO | 500,00 | 962,96 | 1.528,78 | 1.534 | 16,50 |
| BO | 1.000,00 | 964,18 | 1.530,50 | 1.501 | 15,96 |


![MAE della ricerca Ridge](risultati/mae_ottimizzazione_ridge.png)

![MAE dell’affinamento Ridge](risultati/mae_affinamento_ridge.png)

#### 2.3.2 – Decision Tree Regressor

Abbiamo studiato la profondità massima e successivamente la numerosità minima delle foglie. Screening sui primi due fold e completamento dei candidati sui cinque fold; i riferimenti già disponibili sono stati riutilizzati. La ricerca di profondità comprende 10, 15, 20, 30, 40 e None. Per AY scegliamo alberi senza limite esplicito di profondità, min_samples_leaf=5 e min_samples_split=10 (strategia B); per BO profondità 10, foglia minima 20 e split minimo 40 (strategia D). Criterio squared_error, splitter best, max_features=None e random_state=42 invariati. Per AY la foglia minima 2 produce RMSE inferiore ma MAE e gap maggiori rispetto a B. Per BO il beneficio della strategia D rispetto al riferimento della ricerca foglie è modesto. Entrambi gli alberi selezionati producono zero previsioni negative.


| configurazione | max_depth | mae | rmse | gap_mae | tempo_totale |
| --- | --- | --- | --- | --- | --- |
| AY | 20 | 2.606,74 | 4.094,72 | None | 88,85 |
| AY | 40 | 1.908,09 | 3.299,84 | 275,38 | 178,55 |
| AY | None | 1.747,78 | 3.156,90 | 356,48 | 239,01 |
| BO | 10 | 975,60 | 1.557,63 | 19,74 | 51,39 |
| BO | 15 | 994,26 | 1.585,58 | 92,86 | 145,83 |
| BO | 20 | 1.032,88 | 1.623,17 | None | 251,82 |

| configurazione | max_depth | min_samples_leaf | min_samples_split | mae | rmse | gap_mae | tempo_totale |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AY | None | 2 | 4 | 1.697,95 | 2.892,76 | 1.125,03 | 770,07 |
| AY | None | 5 | 10 | 1.679,74 | 2.912,88 | 593,51 | 340,45 |
| AY | None | 10 | 20 | 1.747,78 | 3.156,90 | 356,48 | 239,01 |
| BO | 10 | 10 | 20 | 975,60 | 1.557,63 | 19,74 | 51,39 |
| BO | 10 | 20 | 40 | 975,20 | 1.558,66 | 17,58 | 51,66 |
| BO | 10 | 50 | 100 | 975,84 | 1.566,36 | 14,83 | 51,73 |


Screening preliminari (due fold):

| configurazione | max_depth | fold_valutati | mae_medio | delta_vs_20 | finalista |
| --- | --- | --- | --- | --- | --- |
| AY | 10 | 2,00 | 3.545,67 | 930,43 | no |
| AY | 15 | 2,00 | 3.002,00 | 386,76 | no |
| AY | 20 | 2,00 | 2.615,24 | 0,00 | si |
| AY | 30 | 2,00 | 2.148,03 | -467,21 | no |
| AY | 40 | 2,00 | 1.922,11 | -693,13 | si |
| AY | None | 2,00 | 1.746,34 | -868,90 | si |
| BO | 10 | 2,00 | 974,57 | -56,44 | si |
| BO | 15 | 2,00 | 992,65 | -38,36 | si |
| BO | 20 | 2,00 | 1.031,01 | 0,00 | si |
| BO | 30 | 2,00 | 1.062,69 | 31,68 | no |
| BO | 40 | 2,00 | 1.065,10 | 34,08 | no |
| BO | None | 2,00 | 1.065,18 | 34,17 | no |

| configurazione | strategia | max_depth | min_samples_leaf | min_samples_split | fold_valutati | mae_medio | delta_vs_C | finalista |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AY | A | None | 2 | 4 | 2,00 | 1.704,19 | -42,15 | si |
| AY | B | None | 5 | 10 | 2,00 | 1.685,45 | -60,89 | si |
| AY | C | None | 10 | 20 | 2,00 | 1.746,34 | 0,00 | si |
| AY | D | None | 20 | 40 | 2,00 | 1.880,24 | 133,90 | no |
| AY | E | None | 50 | 100 | 2,00 | 2.170,98 | 424,64 | no |
| BO | A | 10 | 2 | 4 | 2,00 | 978,47 | 3,89 | no |
| BO | B | 10 | 5 | 10 | 2,00 | 975,79 | 1,22 | no |
| BO | C | 10 | 10 | 20 | 2,00 | 974,57 | 0,00 | si |
| BO | D | 10 | 20 | 40 | 2,00 | 974,50 | -0,08 | si |
| BO | E | 10 | 50 | 100 | 2,00 | 975,06 | 0,49 | si |
| BO | F | 5 | 10 | 20 | 2,00 | 1.171,89 | 197,32 | no |
| BO | G | 8 | 10 | 20 | 2,00 | 993,48 | 18,90 | no |


![Profondità e MAE](risultati/mae_profondita_albero.png)

![Dimensione minima delle foglie e MAE](risultati/mae_foglie_albero.png)

#### 2.3.3 – Random Forest Regressor

La ricerca è sequenziale: struttura, max_features, max_samples, numero di alberi e validazione completa. Le prime tre ricerche utilizzano 10 alberi e i primi due fold. Bootstrap con reinserimento, random_state=42 e n_jobs=4 rimangono invariati. Il parametro max_samples indica il numero di estrazioni, non il numero di osservazioni distinte.

**a) Struttura degli alberi.** Il riferimento R ha profondità 20, foglia minima 10 e split minimo 20. Si selezionano per il passaggio successivo AY B e C, BO R e F.


| configurazione | strategia | max_depth | min_samples_leaf | min_samples_split | mae | rmse | tempo_totale |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AY | R | 20 | 10 | 20 | 2.554,46 | 4.024,01 | 37,13 |
| AY | A | 40 | 10 | 20 | 1.881,07 | 3.293,55 | 69,39 |
| AY | B | None | 10 | 20 | 1.724,69 | 3.135,82 | 88,72 |
| AY | C | None | 5 | 10 | 1.559,78 | 2.748,35 | 121,92 |
| BO | R | 20 | 10 | 20 | 965,61 | 1.650,91 | 68,01 |
| BO | D | 10 | 10 | 20 | 1.177,16 | 1.964,48 | 16,59 |
| BO | E | 10 | 20 | 40 | 1.209,83 | 2.058,96 | 16,19 |
| BO | F | 15 | 10 | 20 | 999,08 | 1.663,23 | 40,53 |


**b.1) Campionamento delle feature.** La frazione 0,5 viene scelta per AY C e BO F. Per AY la frazione 1 migliora marginalmente il MAE ma peggiora RMSE, gap e costo rispetto a 0,5. Per BO F con 0,5 offre un compromesso migliore rispetto a R con 0,5.

| configurazione | strategia | max_features | mae | rmse | gap_mae | tempo_totale |
| --- | --- | --- | --- | --- | --- | --- |
| AY | B | 0,10 | 1.969,60 | 3.572,83 | 83,04 | 36,72 |
| AY | B | 0,30 | 1.724,69 | 3.135,82 | 144,93 | 88,72 |
| AY | B | 0,50 | 1.673,54 | 3.052,89 | 171,74 | 133,71 |
| AY | B | 1,00 | 1.667,41 | 3.059,81 | 204,51 | 232,02 |
| AY | C | 0,10 | 1.750,10 | 3.084,16 | 142,55 | 50,64 |
| AY | C | 0,30 | 1.559,78 | 2.748,35 | 246,12 | 121,92 |
| AY | C | 0,50 | 1.523,08 | 2.704,25 | 287,41 | 179,59 |
| AY | C | 1,00 | 1.517,39 | 2.716,94 | 330,23 | 311,97 |
| BO | R | 0,10 | 1.344,99 | 2.255,60 | 24,15 | 18,71 |
| BO | R | 0,30 | 965,61 | 1.650,91 | 65,27 | 68,01 |
| BO | R | 0,50 | 941,93 | 1.548,98 | 89,68 | 125,06 |
| BO | R | 1,00 | 946,05 | 1.531,81 | 107,61 | 246,06 |
| BO | F | 0,10 | 1.803,83 | 3.063,22 | 11,48 | 12,26 |
| BO | F | 0,30 | 999,08 | 1.663,23 | 36,15 | 40,53 |
| BO | F | 0,50 | 940,18 | 1.535,08 | 51,45 | 78,22 |
| BO | F | 1,00 | 942,63 | 1.528,77 | 62,58 | 158,71 |


**b.2) Campionamento delle osservazioni.** AY sceglie 1,0, che migliora entrambi i fold; BO conserva 0,8, pur avendo 1,0 un MAE medio inferiore di circa 0,99 USD: RMSE, costo e complessità favoriscono 0,8.

| configurazione | max_samples | mae | rmse | gap_mae | tempo_totale |
| --- | --- | --- | --- | --- | --- |
| AY | 0,50 | 1.607,33 | 2.881,29 | 217,65 | 130,70 |
| AY | 0,80 | 1.523,08 | 2.704,25 | 287,41 | 179,59 |
| AY | 1,00 | 1.489,92 | 2.656,26 | 319,63 | 208,67 |
| BO | 0,50 | 945,21 | 1.556,14 | 40,75 | 60,14 |
| BO | 0,80 | 940,18 | 1.535,08 | 51,45 | 78,22 |
| BO | 1,00 | 939,19 | 1.539,01 | 55,62 | 87,65 |


**c) Numero di alberi.** Con warm_start si costruiscono progressivamente 10, 20, 30 e 50 alberi sulla stessa matrice di training. In totale 200 alberi invece di 440 per gli addestramenti indipendenti, risparmio teorico del 54,55% sul numero di alberi (non necessariamente sul tempo). I miglioramenti marginali motivano l’arresto a 50; 100 non è stato sperimentato.

| configurazione | n_estimators | mae | rmse | gap_mae | tempo_totale |
| --- | --- | --- | --- | --- | --- |
| AY | 10 | 1.489,92 | 2.656,26 | 319,63 | 209,20 |
| AY | 20 | 1.468,07 | 2.609,74 | 321,29 | 412,05 |
| AY | 30 | 1.457,88 | 2.592,60 | 320,98 | 614,98 |
| AY | 50 | 1.449,21 | 2.570,46 | 320,58 | 975,12 |
| BO | 10 | 940,18 | 1.535,08 | 51,45 | 77,48 |
| BO | 20 | 934,64 | 1.531,26 | 50,96 | 147,57 |
| BO | 30 | 933,61 | 1.529,14 | 50,43 | 221,98 |
| BO | 50 | 930,73 | 1.525,41 | 50,22 | 352,10 |


![MAE dello screening strutturale](risultati/mae_struttura_random_forest.png)

![MAE al variare delle feature](risultati/mae_feature_random_forest.png)

![MAE al variare del campionamento](risultati/mae_samples_random_forest.png)

![MAE al variare del numero di alberi](risultati/mae_estimators_random_forest.png)

**d) Validazione completa.** Si recuperano i quattro modelli dei primi due fold dai checkpoint joblib, si ricalcolano le previsioni e si addestrano sei nuove foreste per i fold 3–5. La sessione dura 1.948,71 s. Le configurazioni sono AY C (max_depth=None, min_samples_leaf=5, min_samples_split=10, max_features=0,5, max_samples=1,0) e BO F (15, 10, 20, 0,5, 0,8). Entrambe hanno 50 alberi, squared_error, bootstrap=True, random_state=42, n_jobs=4, oob_score=False. La copertura OOF è completa secondo il terminale. Le metriche aggregate si riferiscono alle singole previsioni OOF, non alla media degli R² dei fold.


| configurazione | fold | mae | rmse | gap_mae | negative |
| --- | --- | --- | --- | --- | --- |
| AY | 1 | 1.448,49 | 2.589,00 | 322,60 | 0 |
| BO | 1 | 929,30 | 1.533,98 | 50,53 | 0 |
| AY | 2 | 1.449,93 | 2.551,79 | 318,55 | 0 |
| BO | 2 | 932,17 | 1.516,78 | 49,91 | 0 |
| AY | 3 | 1.451,83 | 2.508,93 | 323,88 | 0 |
| BO | 3 | 929,08 | 1.487,28 | 48,83 | 0 |
| AY | 4 | 1.455,02 | 2.554,96 | 322,74 | 0 |
| BO | 4 | 936,52 | 1.546,83 | 58,15 | 0 |
| AY | 5 | 1.449,61 | 2.547,36 | 322,57 | 0 |
| BO | 5 | 933,16 | 1.514,32 | 54,26 | 0 |


| configurazione | mae | rmse | r2 | negative | deviazione_mae | mae_training | gap_mae | tempo_totale |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AY | 1.450,98 | 2.550,54 | 0,931393 | 0 | 2,29 | 1.128,91 | 322,07 | 2.375,61 |
| BO | 932,05 | 1.519,97 | 0,975634 | 0 | 2,74 | 879,71 | 52,33 | 860,87 |


| configurazione | errore_medio | errore_mediano | entro_500 | entro_1000 | entro_2000 | entro_5000 |
| --- | --- | --- | --- | --- | --- | --- |
| AY | 23,21 | -116,91 | 31,09 | 53,97 | 78,68 | 96,04 |
| BO | -0,05 | -15,53 | 41,96 | 68,18 | 89,95 | 98,97 |


I valori delle soglie sono percentuali cumulative; l’errore con segno è prezzo effettivo meno previsto. Rispetto alla foresta iniziale AY riduce il MAE del 42,65% e BO dello 0,58%; il RMSE si riduce rispettivamente del 35,95% e 4,37%. AY ha un gap medio di 322,07 USD, BO di 52,33 USD. I gap non dimostrano assenza di overfitting. I tempi equivalenti includono preprocessing, fit e previsione, non diagnostica, e comprendono i fit storici; non coincidono con la durata della sessione. AY richiede circa sei volte il tempo iniziale. Il fit domina il costo: una revisione del preprocessing da sola non può eliminare il costo intrinseco della foresta.

![Confronto MAE iniziale e ottimizzato](risultati/mae_validazione_random_forest.png)

![Confronto RMSE](risultati/rmse_validazione_random_forest.png)

![Confronto tempi equivalenti](risultati/tempo_totale_validazione_random_forest.png)

![MAE nei cinque fold](risultati/mae_fold_validazione_random_forest.png)

![Training e validazione](risultati/gap_validazione_random_forest.png)

#### Bilancio provvisorio prima della revisione del codice

| Regressore | MAE AY (USD) | MAE BO (USD) |
| --- | ---: | ---: |
| Linear Regression | 1.891,42 | 967,77 |
| Ridge ottimizzata | 1.891,39 | 962,37 |
| Decision Tree ottimizzato | 1.679,74 | 975,20 |
| Random Forest ottimizzata | 1.450,98 | 932,05 |
| Gradient Boosting iniziale | 3.453,45 | 1.229,53 |

La Random Forest è il miglior modello per MAE tra quelli provati, non una scelta finale sul test. BO rimane complementare e condizionato alla disponibilità del MMR prima della vendita; la separazione per VIN non risolve eventuali problemi temporali del MMR. Prima di ottimizzare Gradient Boosting si prevede una revisione del codice su un ramo separato, con verifica di equivalenza, conservazione degli output storici e benchmark. Restano aperti Gradient Boosting, gestione delle previsioni negative, confronto finale, test, interpretazione, approfondimento del clustering e delle serie temporali.


### Revisione della riproducibilità prima dell’ottimizzazione del Gradient Boosting

Dopo la Random Forest abbiamo riorganizzato il codice senza modificare la metodologia sperimentale. La lettura unificata del training, la condivisione delle procedure di validazione e la cache delle matrici riducono le operazioni ripetute. Il codice operativo è passato da 38.989 a 36.664 righe fisiche (−5,96%), escludendo gli script di verifica. I test sintetici hanno confermato il comportamento delle procedure modificate; sul dataset reale, il confronto con la versione originale ha confermato l’identità delle matrici AY e BO dei cinque fold, degli indici e dello scaler MMR. Non sono stati ripetuti gli addestramenti storici.

Nel benchmark finale su Windows (tre repliche, senza fit), il tempo mediano di caricamento è passato da 18,30 a 11,34 secondi senza cache; la preparazione delle matrici da cache calda da 12,18 a 1,56 secondi e il tempo dell’intero processo da 34,49 a 16,74 secondi. Il picco RAM è aumentato da 848,87 a 890,30 MiB con cache calda (1063,10 MiB senza cache). La cache comporta un costo di costruzione iniziale; la convenienza dal terzo esperimento è una stima basata sui tempi mediani. Questi risultati riguardano la preparazione degli esperimenti, non la velocità di addestramento o la qualità predittiva. I dettagli tecnici e i limiti delle verifiche sono riportati in `DOCUMENTAZIONE.md`.

#### 2.3.4 – Gradient Boosting Regressor

La ricerca degli iperparametri è stata svolta sui fold 1 e 2 del training, separati per VIN (89.406 osservazioni di validazione per fold). AY usa le caratteristiche del veicolo; BO aggiunge MMR, la cui disponibilità prima della vendita non è accertata. Il test set non è stato usato in questa fase di selezione. Si è adottata una ricerca sequenziale, non una griglia cartesiana esaustiva, privilegiando il MAE e considerando RMSE, gap e costo computazionale.

##### 2.3.4.a.1 – Screening della profondità

| Config. | max_depth | MAE (USD) | RMSE (USD) | Gap MAE (USD) | Tempo equivalente (s) |
| --- | --- | --- | --- | --- | --- |
| AY | 4 | 3.467,15 | 5.246,87 | 2,59 | 25,10 |
| AY | 6 | 3.021,66 | 4.574,55 | 6,66 | 37,30 |
| AY | 8 | 2.686,53 | 4.089,90 | 12,88 | 55,19 |
| AY | 10 | 2.390,01 | 3.689,15 | 22,91 | 78,35 |
| BO | 4 | 1.200,31 | 1.814,86 | 1,99 | 27,63 |
| BO | 2 | 1.818,52 | 2.723,03 | -3,30 | 16,78 |
| BO | 6 | 1.029,29 | 1.617,81 | 6,08 | 48,57 |
| BO | 8 | 973,31 | 1.556,53 | 14,85 | 79,02 |

Scelta: AY: 10; BO: 8, da approfondire.

![a.1 – Screening della profondità – AY](risultati/prestazioni_struttura_gradient_boosting_AY.png)

![a.1 – Screening della profondità – BO](risultati/prestazioni_struttura_gradient_boosting_BO.png)

##### 2.3.4.a.2 – Affinamento della profondità

| Config. | max_depth | MAE (USD) | RMSE (USD) | Gap MAE (USD) | Tempo equivalente (s) |
| --- | --- | --- | --- | --- | --- |
| AY | 10 | 2.390,01 | 3.689,15 | 22,91 | 78,35 |
| AY | 12 | 2.185,71 | 3.432,69 | 36,02 | 103,92 |
| AY | 15 | 1.955,66 | 3.149,14 | 57,51 | 157,62 |
| AY | 20 | 1.715,33 | 2.876,77 | 94,64 | 238,82 |
| BO | 8 | 973,31 | 1.556,53 | 14,85 | 79,02 |
| BO | 10 | 940,51 | 1.519,64 | 26,16 | 125,86 |
| BO | 12 | 923,29 | 1.498,88 | 42,29 | 192,81 |
| BO | 15 | 914,25 | 1.491,47 | 76,21 | 310,40 |

Scelta: AY: 20; BO: 12, preferito a 15 per il costo inferiore.

![a.2 – Affinamento della profondità – AY](risultati/prestazioni_affinamento_profondita_gradient_boosting_AY.png)

![a.2 – Affinamento della profondità – BO](risultati/prestazioni_affinamento_profondita_gradient_boosting_BO.png)

##### 2.3.4.a.3 – Dimensione delle foglie

| Config. | min_samples_leaf | min_samples_split | MAE (USD) | RMSE (USD) | Gap MAE (USD) | Tempo equivalente (s) |
| --- | --- | --- | --- | --- | --- | --- |
| AY | 10 | 20 | 1.715,33 | 2.876,77 | 94,64 | 238,82 |
| AY | 5 | 10 | 1.652,68 | 2.612,38 | 127,01 | 269,69 |
| AY | 20 | 40 | 1.789,54 | 3.047,33 | 65,33 | 205,95 |
| AY | 50 | 100 | 1.927,77 | 3.466,04 | 43,38 | 173,94 |
| BO | 10 | 20 | 923,29 | 1.498,88 | 42,29 | 192,81 |
| BO | 5 | 10 | 921,03 | 1.490,50 | 50,84 | 199,33 |
| BO | 20 | 40 | 924,84 | 1.505,44 | 35,80 | 186,62 |
| BO | 50 | 100 | 933,48 | 1.540,41 | 26,42 | 171,49 |

Scelta: AY: 5/10; BO: 10/20, per il beneficio marginale delle foglie più piccole.

![a.3 – Dimensione delle foglie – AY](risultati/prestazioni_foglie_gradient_boosting_AY.png)

![a.3 – Dimensione delle foglie – BO](risultati/prestazioni_foglie_gradient_boosting_BO.png)

##### 2.3.4.b.1 – Selezione delle feature per split

| Config. | max_features | MAE (USD) | RMSE (USD) | Gap MAE (USD) | Tempo equivalente (s) |
| --- | --- | --- | --- | --- | --- |
| AY | 0.3 | 1.652,68 | 2.612,38 | 127,01 | 269,69 |
| AY | 0.1 | 1.813,07 | 2.822,60 | 64,87 | 98,79 |
| AY | 0.5 | 1.611,41 | 2.552,87 | 148,08 | 397,92 |
| AY | 1.0 | 1.586,17 | 2.515,60 | 166,93 | 678,20 |
| BO | 0.3 | 923,29 | 1.498,88 | 42,29 | 192,81 |
| BO | 0.1 | 1.146,01 | 1.797,23 | 18,39 | 52,11 |
| BO | 0.5 | 910,17 | 1.478,21 | 53,25 | 340,47 |
| BO | 1.0 | 915,45 | 1.487,27 | 58,76 | 654,38 |

Scelta: 0,5 per entrambi: compromesso per AY, migliore MAE per BO.

![b.1 – Selezione delle feature per split – AY](risultati/prestazioni_feature_gradient_boosting_AY.png)

![b.1 – Selezione delle feature per split – BO](risultati/prestazioni_feature_gradient_boosting_BO.png)

##### 2.3.4.b.2 – Campionamento delle osservazioni

| Config. | subsample | MAE (USD) | RMSE (USD) | Gap MAE (USD) | Tempo equivalente (s) |
| --- | --- | --- | --- | --- | --- |
| AY | 0.5 | 1.611,41 | 2.552,87 | 148,08 | 397,92 |
| AY | 0.8 | 1.558,29 | 2.468,17 | 199,99 | 537,93 |
| AY | 1.0 | 1.544,72 | 2.457,08 | 228,43 | 567,78 |
| BO | 0.5 | 910,17 | 1.478,21 | 53,25 | 340,47 |
| BO | 0.8 | 908,23 | 1.475,46 | 65,77 | 428,05 |
| BO | 1.0 | 908,34 | 1.477,11 | 73,49 | 424,51 |

Scelta: AY: 1,0; BO: 0,5, per il risparmio di tempo a fronte di una differenza minima di MAE.

![b.2 – Campionamento delle osservazioni – AY](risultati/prestazioni_subsample_gradient_boosting_AY.png)

![b.2 – Campionamento delle osservazioni – BO](risultati/prestazioni_subsample_gradient_boosting_BO.png)

##### 2.3.4.c.1 – Numero di alberi

| Config. | n_estimators | MAE (USD) | RMSE (USD) | Gap MAE (USD) | Tempo equivalente (s) |
| --- | --- | --- | --- | --- | --- |
| AY | 50 | 1.544,72 | 2.457,08 | 228,43 | 586,68 |
| AY | 75 | 1.414,90 | 2.289,32 | 253,12 | 718,05 |
| AY | 100 | 1.357,49 | 2.215,65 | 269,26 | 841,25 |
| AY | 150 | 1.295,88 | 2.140,11 | 294,55 | 1.076,35 |
| BO | 50 | 910,17 | 1.478,21 | 53,25 | 337,09 |
| BO | 75 | 904,30 | 1.471,72 | 56,71 | 392,17 |
| BO | 100 | 903,38 | 1.471,18 | 58,55 | 439,08 |
| BO | 150 | 901,55 | 1.469,00 | 61,66 | 529,04 |

Scelta: 150 alberi come riferimento per entrambi; miglioramento ancora significativo per AY.

![c.1 – Numero di alberi – AY](risultati/prestazioni_estimators_gradient_boosting_AY.png)

![c.1 – Numero di alberi – BO](risultati/prestazioni_estimators_gradient_boosting_BO.png)

##### 2.3.4.c.2.a – Learning rate 0,20

| Config. | learning_rate | n_estimators | MAE (USD) | RMSE (USD) | Gap MAE (USD) | Tempo equivalente (s) |
| --- | --- | --- | --- | --- | --- | --- |
| AY | 0.1 | 50 | 1.544,72 | 2.457,08 | 228,43 | 586,68 |
| AY | 0.1 | 75 | 1.414,90 | 2.289,32 | 253,12 | 718,05 |
| AY | 0.1 | 100 | 1.357,49 | 2.215,65 | 269,26 | 841,25 |
| AY | 0.1 | 150 | 1.295,88 | 2.140,11 | 294,55 | 1.076,35 |
| AY | 0.2 | 25 | 1.556,59 | 2.471,75 | 230,83 | 286,12 |
| AY | 0.2 | 50 | 1.384,12 | 2.250,06 | 276,56 | 412,31 |
| AY | 0.2 | 75 | 1.320,47 | 2.172,90 | 305,73 | 531,32 |
| BO | 0.1 | 50 | 910,17 | 1.478,21 | 53,25 | 337,09 |
| BO | 0.1 | 75 | 904,30 | 1.471,72 | 56,71 | 392,17 |
| BO | 0.1 | 100 | 903,38 | 1.471,18 | 58,55 | 439,08 |
| BO | 0.1 | 150 | 901,55 | 1.469,00 | 61,66 | 529,04 |
| BO | 0.2 | 25 | 921,16 | 1.493,51 | 52,18 | 165,00 |
| BO | 0.2 | 50 | 916,67 | 1.489,00 | 56,91 | 209,20 |
| BO | 0.2 | 75 | 914,88 | 1.485,99 | 61,03 | 253,70 |

Scelta: 0,20 non supera il riferimento 0,10 con 150 alberi.

![c.2.a – Learning rate 0,20 – AY](risultati/prestazioni_learning_rate_020_gradient_boosting_AY.png)

![c.2.a – Learning rate 0,20 – BO](risultati/prestazioni_learning_rate_020_gradient_boosting_BO.png)

##### 2.3.4.c.2.b – Learning rate 0,05

| Config. | learning_rate | n_estimators | MAE (USD) | RMSE (USD) | Gap MAE (USD) | Tempo equivalente (s) |
| --- | --- | --- | --- | --- | --- | --- |
| AY | 0.1 | 50 | 1.544,72 | 2.457,08 | 228,43 | 586,68 |
| AY | 0.1 | 75 | 1.414,90 | 2.289,32 | 253,12 | 718,05 |
| AY | 0.1 | 100 | 1.357,49 | 2.215,65 | 269,26 | 841,25 |
| AY | 0.1 | 150 | 1.295,88 | 2.140,11 | 294,55 | 1.076,35 |
| AY | 0.2 | 25 | 1.556,59 | 2.471,75 | 230,83 | 286,12 |
| AY | 0.2 | 50 | 1.384,12 | 2.250,06 | 276,56 | 412,31 |
| AY | 0.2 | 75 | 1.320,47 | 2.172,90 | 305,73 | 531,32 |
| AY | 0.05 | 100 | 1.536,01 | 2.442,29 | 223,70 | 1.176,36 |
| AY | 0.05 | 150 | 1.410,19 | 2.281,73 | 246,22 | 1.436,05 |
| AY | 0.05 | 200 | 1.346,18 | 2.200,45 | 263,78 | 1.684,22 |
| BO | 0.1 | 50 | 910,17 | 1.478,21 | 53,25 | 337,09 |
| BO | 0.1 | 75 | 904,30 | 1.471,72 | 56,71 | 392,17 |
| BO | 0.1 | 100 | 903,38 | 1.471,18 | 58,55 | 439,08 |
| BO | 0.1 | 150 | 901,55 | 1.469,00 | 61,66 | 529,04 |
| BO | 0.2 | 25 | 921,16 | 1.493,51 | 52,18 | 165,00 |
| BO | 0.2 | 50 | 916,67 | 1.489,00 | 56,91 | 209,20 |
| BO | 0.2 | 75 | 914,88 | 1.485,99 | 61,03 | 253,70 |
| BO | 0.05 | 100 | 907,53 | 1.478,34 | 54,98 | 666,32 |
| BO | 0.05 | 150 | 900,97 | 1.470,04 | 58,74 | 780,75 |
| BO | 0.05 | 200 | 899,21 | 1.467,43 | 60,66 | 878,44 |

Scelta: 0,10 mantenuto per entrambi: BO a 0,05/200 migliora di soli 2,34 USD ma richiede il 66% di tempo in più.

![c.2.b – Learning rate 0,05 – AY](risultati/prestazioni_learning_rate_005_gradient_boosting_AY.png)

![c.2.b – Learning rate 0,05 – BO](risultati/prestazioni_learning_rate_005_gradient_boosting_BO.png)

##### 2.3.4.c.3 – Affinamento conclusivo AY

| Config. | n_estimators | MAE (USD) | RMSE (USD) | Gap MAE (USD) | Tempo equivalente (s) |
| --- | --- | --- | --- | --- | --- |
| AY | 150 | 1.295,88 | 2.140,11 | 294,55 | 1.076,35 |
| AY | 200 | 1.261,97 | 2.100,01 | 314,19 | 1.307,93 |
| AY | 250 | 1.240,68 | 2.075,29 | 329,78 | 1.537,13 |

Scelta: AY: 250 alberi. Il beneficio marginale decresce; non si dimostra un ottimo assoluto.

![c.3 – Affinamento conclusivo AY – AY](risultati/prestazioni_affinamento_estimators_gradient_boosting_AY.png)

##### 2.3.4.d – Validazione OOF completa

Sono stati fissati loss=squared_error, learning_rate=0,1, max_features=0,5 e random_state=42. AY usa profondità 20, leaf 5, split 10, subsample 1,0 e 250 alberi; BO profondità 12, leaf 10, split 20, subsample 0,5 e 150 alberi. I quattro modelli dei primi due fold sono recuperati; per i restanti tre fold per configurazione sono stati costruiti 1.200 nuovi alberi. Ogni configurazione copre 447.030 osservazioni OOF.

| Indicatore | AY | BO |
| --- | --- | --- |
| mae | 1.240,64 | 903,06 |
| rmse | 2.061,47 | 1.453,06 |
| r2 | 0,955181 | 0,977732 |
| negative | 78 | 4 |
| errore_medio | 14,59 | -0,21 |
| errore_mediano | -51,11 | -7,43 |
| entro_500 | 33,40 | 43,00 |
| entro_1000 | 57,89 | 69,39 |
| entro_2000 | 83,04 | 90,53 |
| entro_5000 | 97,59 | 99,05 |
| deviazione_mae | 2,52 | 1,93 |
| feature_medie | 3.543,20 | 3.544,20 |
| mae_training | 910,47 | 840,43 |
| gap_mae | 330,17 | 62,63 |
| foglie_medie_albero | 1.688,56 | 343,66 |
| profondita_media_albero | 20,00 | 12,00 |
| tempo_preprocessing | 12,16 | 12,52 |
| tempo_addestramento | 3.695,04 | 1.283,07 |
| tempo_previsione | 17,06 | 7,93 |
| tempo_diagnostica | 66,83 | 31,08 |
| tempo_totale | 3.724,26 | 1.303,53 |

| Fold | MAE AY | MAE BO |
| --- | --- | --- |
| 1 | 1.241,84 | 900,25 |
| 2 | 1.239,52 | 902,85 |
| 3 | 1.243,80 | 902,01 |
| 4 | 1.241,64 | 904,28 |
| 5 | 1.236,40 | 905,91 |

| Config. | Metrica | Iniziale | Ottimizzato | Variazione % |
| --- | --- | --- | --- | --- |
| AY | mae | 3.453,45 | 1.240,64 | -64,08 |
| AY | rmse | 5.228,52 | 2.061,47 | -60,57 |
| AY | r2 | 0,711687 | 0,955181 | 34,21 |
| AY | negative | 5,00 | 78,00 | 1.460,00 |
| AY | tempo_totale | 62,53 | 3.724,26 | 5.855,64 |
| BO | mae | 1.229,53 | 903,06 | -26,55 |
| BO | rmse | 1.843,37 | 1.453,06 | -21,17 |
| BO | r2 | 0,964163 | 0,977732 | 1,41 |
| BO | negative | 1,00 | 4,00 | 300,00 |
| BO | tempo_totale | 70,62 | 1.303,53 | 1.745,72 |

Il Gradient Boosting ottiene il MAE più basso dei cinque regressori valutati finora. Rispetto alla Random Forest (1.450,98 USD AY e 932,05 USD BO), il MAE cala rispettivamente del 14,50% e del 3,11%. BO migliora anche il benchmark MMR diretto (1.085,96 USD) del 16,84%. Il gap AY è maggiore di quello BO; la bassa dispersione tra fold non esclude overfitting. I primi due fold sono stati usati per il tuning e gli altri condividono parte dei dati di addestramento: la valutazione non è indipendente. Il test era stato consultato nelle regressioni preliminari, perciò non va descritto come completamente incontaminato. Le 78 previsioni negative AY e le 4 BO saranno analizzate nella fase 2.3.5.

Il costo equivalente è la somma di preprocessing, fit e previsione, senza diagnostica, e include i tempi storici dei modelli recuperati. Dai timestamp del PC si ricostruiscono circa 51 min 34 s per la sessione finale; non è disponibile il tempo effettivo stampato prima dello spegnimento. Le differenze temporali tra regressori non sono un benchmark controllato.

![Validazione Gradient Boosting – mae](risultati/mae_validazione_gradient_boosting.png)

![Validazione Gradient Boosting – rmse](risultati/rmse_validazione_gradient_boosting.png)

![Validazione Gradient Boosting – tempo_totale](risultati/tempo_totale_validazione_gradient_boosting.png)

![Validazione Gradient Boosting – mae_fold](risultati/mae_fold_validazione_gradient_boosting.png)

![Validazione Gradient Boosting – gap](risultati/gap_validazione_gradient_boosting.png)

#### 2.3.5 – Gestione delle previsioni negative

##### 2.3.5.a – Recupero e verifica delle previsioni OOF

Si riutilizzano le previsioni out-of-fold (OOF) dei cinque regressori sulle 447.030 vendite del training, con cinque fold per VIN (89.406 osservazioni di validazione ciascuno). Il test da 111.769 vendite non viene utilizzato in questa fase. I 31 archivi NPZ selezionati contengono le previsioni di Ridge, Decision Tree, Random Forest e Gradient Boosting; sono stati verificati gli indici dei 30 checkpoint per fold tramite SHA256, la copertura unitaria, l'assenza di valori non finiti e le metriche storiche. Il vettore dei prezzi reali del Gradient Boosting coincide byte per byte con quello ricaricato dal training. Per la regressione lineare sono stati effettuati solo dieci nuovi fit, con preprocessing condiviso e costruttore storico: MAE, RMSE, R² e numero di negative coincidono alla precisione visualizzata. Non è possibile verificare l'identità delle singole previsioni lineari con quelle storiche non archiviate.

Sono state salvate e rilette 4.470.300 previsioni originali (3.576.240 recuperate, 894.060 ricostruite) in un archivio locale unificato. Non sono stati ripetuti i fit degli altri quattro regressori. La verifica riguarda le previsioni NPZ e non certifica l'integrità di tutti i modelli joblib.

##### 2.3.5.b – Frequenza, profili e sovrapposizione

Le 25.634 previsioni negative sono conteggi di coppie osservazione-modello-configurazione, non di veicoli distinti. AY ne presenta 22.419 e BO 3.215. Le due regressioni lineari sono prive di vincoli sul segno, mentre gli alberi singoli e le foreste adottate prevedono medie di target positivi. Il boosting additivo può invece produrre valori negativi.

| Modello | Configurazione | Negative | Incidenza (%) | Minimo negativo ($) | Mediana negativa ($) |
|---|---|---:|---:|---:|---:|
| Linear Regression | AY | 11172 | 2.499161 | -13.030,16 | -1.117,56 |
| Linear Regression | BO | 1636 | 0.365971 | -5.059,63 | -324,47 |
| Ridge | AY | 11169 | 2.498490 | -13.031,04 | -1.119,11 |
| Ridge | BO | 1575 | 0.352325 | -5.026,66 | -296,12 |
| Decision Tree | AY | 0 | 0.000000 | — | — |
| Decision Tree | BO | 0 | 0.000000 | — | — |
| Random Forest | AY | 0 | 0.000000 | — | — |
| Random Forest | BO | 0 | 0.000000 | — | — |
| Gradient Boosting | AY | 78 | 0.017448 | -1.920,34 | -304,52 |
| Gradient Boosting | BO | 4 | 0.000895 | -773,34 | -431,83 |

Nella fascia [0, 5.000) USD (81.932 vendite), le negative AY sono 11.064 per Linear Regression (13,5039% della fascia), 11.061 per Ridge (13,5002%) e 78 per Gradient Boosting (0,0952%). In BO sono rispettivamente 1.632, 1.570 e 4 (1,9919%, 1,9162%, 0,0049%). Circa il 99% delle negative lineari AY e tutte quelle del boosting ricadono in questa fascia. Le poche negative lineari fuori fascia si concentrano sotto 20.000 USD.

Per Linear Regression AY, le mediane negative/non negative sono: prezzo 1.300/12.400 USD; età 13/3 anni; percorrenza valida 161.684/50.844 (unità originale non confermata); condition 2,0/3,6; MMR 1.500/12.500 USD. Ridge AY presenta un profilo simile. Per Gradient Boosting AY: prezzo 400/12.100 USD, età 14,5/3 anni, percorrenza valida 150.513/52.454,5, condition 1,0/3,6. Le statistiche sono calcolate sui valori validi prima dell'imputazione; i gruppi vuoti non hanno statistiche definite.

Fra le 78 negative del boosting AY, 50 (64,10%) presentano l'indicatore di percorrenza sospetta, contro lo 0,236% delle non negative. È un'associazione, non una dimostrazione di causalità o di efficacia dell'indicatore. Per BO le sole quattro negative non consentono generalizzazioni. Linear Regression e Ridge AY condividono 11.155 negative su un'unione di 11.186 (Jaccard 99,72%); in BO condividono 1.431 su 1.780 (80,39%). Il boosting AY condivide 54 negative con ciascuno dei due modelli lineari AY. Jaccard è lasciato indefinito quando l'unione è vuota.

![Frequenza negative AY](risultati/frequenza_previsioni_negative_AY.png)

![Frequenza negative BO](risultati/frequenza_previsioni_negative_BO.png)

![Negative per fascia AY](risultati/fasce_previsioni_negative_AY.png)

![Negative per fascia BO](risultati/fasce_previsioni_negative_BO.png)

##### 2.3.5.c – Valutazione del clipping

Si confrontano le previsioni originali con max(0, previsione) e max(1, previsione), senza nuovi fit. Il limite di 1 USD è il minimo osservato nel training. Per ogni prezzo reale y ≥ 1, la proiezione della previsione sull'intervallo [1, +∞) non aumenta l'errore assoluto né quadratico; quindi MAE e RMSE non possono peggiorare su questo dominio. Il test non viene utilizzato per scegliere la soglia.

| Modello | Config. | MAE originale ($) | MAE clipping 0 ($) | MAE clipping 1 ($) | RMSE clipping 1 ($) | R² clipping 1 | Modificate clipping 1 |
|---|---|---:|---:|---:|---:|---:|---:|
| Linear Regression | AY | 1.891,42 | 1.852,13 | 1.852,11 | 2.998,35 | 0.905186 | 11179 |
| Linear Regression | BO | 967,77 | 965,13 | 965,12 | 1.529,16 | 0.975339 | 1638 |
| Ridge | AY | 1.891,39 | 1.852,10 | 1.852,07 | 2.998,14 | 0.905200 | 11173 |
| Ridge | BO | 962,37 | 959,83 | 959,82 | 1.524,05 | 0.975503 | 1576 |
| Decision Tree | AY | 1.679,74 | 1.679,74 | 1.679,74 | 2.912,88 | 0.910515 | 0 |
| Decision Tree | BO | 975,20 | 975,20 | 975,20 | 1.558,66 | 0.974378 | 0 |
| Random Forest | AY | 1.450,98 | 1.450,98 | 1.450,98 | 2.550,54 | 0.931393 | 0 |
| Random Forest | BO | 932,05 | 932,05 | 932,05 | 1.519,97 | 0.975634 | 0 |
| Gradient Boosting | AY | 1.240,64 | 1.240,56 | 1.240,56 | 2.061,42 | 0.955183 | 78 |
| Gradient Boosting | BO | 903,06 | 903,06 | 903,06 | 1.453,06 | 0.977732 | 4 |

Il clipping a zero elimina tutte le 25.634 negative ma lascia altrettante previsioni non positive. Il clipping a uno modifica 25.648 previsioni, ossia le 25.634 negative più 14 previsioni già positive ma inferiori a 1 USD (7 Linear AY, 2 Linear BO, 4 Ridge AY, 1 Ridge BO), e lascia zero previsioni non positive. Il MAE dei modelli lineari AY diminuisce di circa 39 USD (2,08%); quello del boosting AY di 0,077699 USD, quello BO di 0,004346 USD. Decision Tree e Random Forest rimangono invariati. Il confronto delle 150 righe per fold conferma che nessuna delle 50 combinazioni modello-configurazione-fold peggiora MAE o RMSE con il clipping; le aggregazioni globali di MAE e RMSE coincidono con il riepilogo (scostamento massimo inferiore a 1e-10 USD).

![Beneficio clipping AY](risultati/beneficio_clipping_AY.png)

![Beneficio clipping BO](risultati/beneficio_clipping_BO.png)

##### 2.3.5.d–e – Scelta della correzione e limiti

Si seleziona il clipping a 1 USD per tutti i regressori, da applicare dopo la previsione anche nella successiva valutazione sul test. L'archivio OOF originale rimane invariato. La classifica OOF per MAE non cambia: Gradient Boosting è primo in AY (1.240,56 USD) e BO (903,06 USD), seguito da Random Forest. Un prezzo corretto a 1 USD non è necessariamente una stima economicamente realistica; la correzione soddisfa il vincolo di positività ma non risolve le cause degli errori. La soglia è valida per il dominio studiato, non per qualsiasi mercato. La trasformazione logaritmica del target non è stata sperimentata: resta uno sviluppo futuro e non si può concludere che sia inferiore. BO rimane condizionato alla disponibilità del MMR prima della vendita. I risultati sono OOF sul training, con fold già utilizzati nello screening e test consultato nelle analisi preliminari; non rappresentano una verifica completamente indipendente.

#### 2.3.6 – Confronto conclusivo dei regressori

La valutazione confronta cinque regressori su 447.030 vendite del training, con cinque fold raggruppati per VIN e clipping a 1 USD. Il benchmark MMR diretto è incluso in BO. Nessun nuovo fit e nessun accesso al test durante questa fase. I primi due fold hanno contribuito allo screening di alcuni iperparametri; questa non è una validazione indipendente o nested.

##### Accuratezza, stabilità e distribuzione degli errori

**AY**

| Modello | MAE | RMSE | R² | STD MAE | P90 | P95 |
| --- | --- | --- | --- | --- | --- | --- |
| Gradient Boosting | 1240.562517 | 2061.419594 | 0.955183 | 2.534633 | 2657.549156 | 3668.055618 |
| Random Forest | 1450.976695 | 2550.535566 | 0.931393 | 2.291894 | 3151.645466 | 4469.328767 |
| Decision Tree | 1679.739038 | 2912.877153 | 0.910515 | 6.325094 | 3711.111111 | 5287.500000 |
| Ridge | 1852.073062 | 2998.136511 | 0.905200 | 4.608530 | 3910.928311 | 5417.765062 |
| Linear Regression | 1852.107156 | 2998.351973 | 0.905186 | 4.609397 | 3910.957584 | 5417.955323 |

| Modello | Entro 500 (%) | Entro 1000 (%) | Entro 2000 (%) | Entro 5000 (%) | Errore medio | Errore mediano |
| --- | --- | --- | --- | --- | --- | --- |
| Gradient Boosting | 33.410957 | 57.898351 | 83.036038 | 97.586068 | 14.512886 | -51.112130 |
| Random Forest | 31.088741 | 53.970427 | 78.679954 | 96.041653 | 23.213263 | -116.911210 |
| Decision Tree | 28.412411 | 49.378118 | 73.937320 | 94.405745 | 16.727157 | -30.000000 |
| Ridge | 22.098069 | 41.574615 | 69.076125 | 94.028812 | -38.991531 | -37.357727 |
| Linear Regression | 22.100083 | 41.564996 | 69.078138 | 94.026575 | -38.972389 | -37.315124 |

**BO**

| Modello | MAE | RMSE | R² | STD MAE | P90 | P95 |
| --- | --- | --- | --- | --- | --- | --- |
| Gradient Boosting | 903.056087 | 1453.059977 | 0.977732 | 1.931028 | 1951.333371 | 2640.457193 |
| Random Forest | 932.047079 | 1519.971797 | 0.975634 | 2.744477 | 2004.265692 | 2713.926334 |
| Ridge | 959.823746 | 1524.049929 | 0.975503 | 1.813990 | 2010.637802 | 2716.205808 |
| Linear Regression | 965.122538 | 1529.161913 | 0.975339 | 1.635725 | 2020.999129 | 2725.047729 |
| Decision Tree | 975.204772 | 1558.659733 | 0.974378 | 3.003380 | 2088.956215 | 2831.402342 |
| MMR diretto | 1085.957723 | 1744.802845 | 0.967893 | 2.834076 | 2350.000000 | 3200.000000 |

| Modello | Entro 500 (%) | Entro 1000 (%) | Entro 2000 (%) | Entro 5000 (%) | Errore medio | Errore mediano |
| --- | --- | --- | --- | --- | --- | --- |
| Gradient Boosting | 43.003602 | 69.386842 | 90.526810 | 99.051965 | -0.212491 | -7.431168 |
| Random Forest | 41.958482 | 68.181330 | 89.954589 | 98.966065 | -0.052838 | -15.534786 |
| Ridge | 39.144353 | 66.669575 | 89.878308 | 98.917075 | -2.664014 | 19.043067 |
| Linear Regression | 38.903877 | 66.405834 | 89.768919 | 98.904324 | -2.746425 | 18.522906 |
| Decision Tree | 39.802698 | 66.342527 | 89.007002 | 98.862269 | -0.300113 | -23.753933 |
| MMR diretto | 39.156880 | 63.433103 | 86.542738 | 98.303693 | -158.613831 | -50.000000 |

Gradient Boosting è primo per MAE in tutti i fold e per MAE, RMSE e R² globali in entrambi gli scenari. Non è il più stabile in termini di deviazione standard assoluta: Random Forest in AY e Linear Regression in BO hanno dispersione inferiore. Gli errori con segno sono definiti come reale meno previsto.

##### Fasce di prezzo

**AY – MAE in USD**

| fascia | Decision Tree | Gradient Boosting | Linear Regression | Random Forest | Ridge |
| --- | --- | --- | --- | --- | --- |
| 0-5000 | 1127.583156 | 853.432046 | 1489.261341 | 1034.078127 | 1489.230115 |
| 5000-10000 | 1530.754929 | 1081.977450 | 1659.639492 | 1291.384960 | 1659.650354 |
| 10000-20000 | 1488.951101 | 1098.716229 | 1601.201985 | 1241.085049 | 1601.295754 |
| 20000-30000 | 2159.505810 | 1635.789449 | 2082.084117 | 1872.056867 | 2081.914267 |
| 30000-50000 | 3549.924397 | 2661.504059 | 4152.492436 | 3129.551490 | 4151.935292 |
| 50000-oltre | 9240.938071 | 6523.481980 | 11829.366277 | 9545.736202 | 11826.633580 |

**BO – MAE in USD**

| fascia | Decision Tree | Gradient Boosting | Linear Regression | MMR diretto | Random Forest | Ridge |
| --- | --- | --- | --- | --- | --- | --- |
| 0-5000 | 758.568059 | 694.828337 | 780.666879 | 929.032002 | 731.169861 | 774.759893 |
| 5000-10000 | 923.472606 | 858.132883 | 921.060301 | 1120.511765 | 886.914447 | 917.118952 |
| 10000-20000 | 883.739215 | 811.325161 | 878.985143 | 970.560555 | 838.306922 | 875.877883 |
| 20000-30000 | 1216.321252 | 1134.871024 | 1170.307752 | 1272.623537 | 1157.320685 | 1165.461495 |
| 30000-50000 | 1727.865124 | 1640.588101 | 1663.687982 | 1710.454366 | 1655.094095 | 1643.777023 |
| 50000-oltre | 3428.847135 | 3253.323888 | 3157.198530 | 2966.714542 | 3476.208743 | 3084.299081 |

Gradient Boosting AY è migliore in tutte le fasce; BO è migliore nelle prime cinque. Nella fascia da 50.000 USD (2.792 vendite, circa 0,62% del training) il MMR diretto è migliore di tutti i regressori BO. Le fasce sono definite dal prezzo reale, non disponibile in previsione: non possono essere utilizzate direttamente per scegliere un modello in produzione.

##### Contributo del MMR

| Modello | Riduzione MAE AY-BO | Riduzione % | BO migliore % | BO peggiore % | Pari % | Riduzione vs MMR |
| --- | --- | --- | --- | --- | --- | --- |
| Linear Regression | 886.984618 | 47.890567 | 70.238910 | 29.527325 | 0.233765 | 120.835185 |
| Ridge | 892.249316 | 48.175708 | 70.116994 | 29.670716 | 0.212290 | 126.133978 |
| Decision Tree | 704.534266 | 41.943079 | 64.248708 | 35.750397 | 0.000895 | 110.752951 |
| Random Forest | 518.929616 | 35.764159 | 63.178086 | 36.821914 | 0.000000 | 153.910644 |
| Gradient Boosting | 337.506431 | 27.205919 | 61.096123 | 38.903429 | 0.000447 | 182.901637 |

Il miglioramento globale di Gradient Boosting BO rispetto al MMR diretto è 182,90 USD (16,84%). BO migliora rispetto ad AY nel 61,10% delle osservazioni per Gradient Boosting, ma peggiora nel 38,90%. I due scenari hanno iperparametri ottimizzati separatamente: il confronto non isola causalmente il contributo della singola feature. BO è utilizzabile in previsione soltanto se MMR è disponibile prima della vendita; il dataset non certifica tale tempistica.

##### Costo computazionale e selezione

| Modello | Config. | Tempo equivalente (s) | Fit (s) | Predict (s) |
| --- | --- | --- | --- | --- |
| Linear Regression | AY | 110.698843 | 98.750252 | 0.011962 |
| Ridge | AY | 108.382540 | 96.532012 | 0.012571 |
| Decision Tree | AY | 340.448869 | 328.437188 | 0.188010 |
| Random Forest | AY | 2375.605539 | 2361.733506 | 2.298489 |
| Gradient Boosting | AY | 3724.261556 | 3695.041191 | 17.063921 |
| Linear Regression | BO | 94.752091 | 82.438648 | 0.013991 |
| Ridge | BO | 20.128172 | 7.921353 | 0.011537 |
| Decision Tree | BO | 51.655317 | 39.418388 | 0.062204 |
| Random Forest | BO | 860.868315 | 847.972397 | 0.978696 |
| Gradient Boosting | BO | 1303.525404 | 1283.072214 | 7.931710 |
| MMR diretto | BO | — | — | — |

I tempi sono storici, riferiti a cinque fold e sessioni differenti, non un benchmark controllato né tempi di un singolo fit finale. Il benchmark MMR non ha tempi misurati. Ridge BO è una valida alternativa economica: circa 20,13 s contro 1.303,53 s di Gradient Boosting, con MAE superiore di 56,77 USD. Si propone Gradient Boosting AY come modello autonomo principale e Gradient Boosting BO come modello assistito condizionale; Ridge BO come alternativa leggera. Per il confronto finale sul test si propone di mantenere tutti e cinque i regressori con parametri congelati e clipping uniforme, senza selezione successiva sul test. Il test era stato consultato nelle prime regressioni preliminari, quindi non è un holdout completamente incontaminato.

![Confronto finale mae AY](risultati/finale_mae_AY.png)

![Confronto finale rmse AY](risultati/finale_rmse_AY.png)

![Confronto finale r2 AY](risultati/finale_r2_AY.png)

![Confronto finale fold AY](risultati/finale_fold_AY.png)

![Confronto finale fasce AY](risultati/finale_fasce_AY.png)

![Confronto finale costo AY](risultati/finale_costo_AY.png)

![Confronto finale distribuzione AY](risultati/finale_distribuzione_AY.png)

![Confronto finale mae BO](risultati/finale_mae_BO.png)

![Confronto finale rmse BO](risultati/finale_rmse_BO.png)

![Confronto finale r2 BO](risultati/finale_r2_BO.png)

![Confronto finale fold BO](risultati/finale_fold_BO.png)

![Confronto finale fasce BO](risultati/finale_fasce_BO.png)

![Confronto finale costo BO](risultati/finale_costo_BO.png)

![Confronto finale distribuzione BO](risultati/finale_distribuzione_BO.png)


### 2.4 – Valutazione finale sul test set

#### 2.4.a–b – Preparazione e preprocessing

La suddivisione storica per VIN è stata riprodotta: 447.030 vendite e 440.227 VIN nel training, 111.769 vendite e 110.057 VIN nel test, nessun VIN condiviso. Tutti i valori MMR del test sono finiti e positivi. Il preprocessing è appreso solo sul training completo e applicato al test; le matrici AY sono state confrontate esattamente con il percorso storico. AY contiene 3.713 feature (8 numeriche, 55 make, 725 marca-modello, 43 body, 37 state, 2.845 marca-modello-trim); BO aggiunge MMR standardizzato. AB elimina nove colonne e AY elimina le due colonne residue della trasmissione. L'aumento rispetto alla media dei fold (3.543,2 e 3.544,2) è coerente con la maggiore numerosità del training. Le quattro matrici CSR occupano rispettivamente 64,10, 16,03, 69,22 e 17,30 MiB. Preparazione e audit: 24,31 s.

#### 2.4.c–e – Addestramento definitivo

Dieci fit sul training completo, con iperparametri già selezionati, nessun nuovo tuning. Tutti i modelli sono stati salvati prima della valutazione. Clipping a 1 USD come stabilito in precedenza. Sessione effettiva 2.323,93 s. Il test era stato consultato nelle regressioni preliminari: non è un holdout completamente incontaminato; inoltre alcuni fold OOF erano usati per il tuning. BO è utilizzabile in previsione solo se MMR è disponibile prima della vendita, condizione non verificabile per ogni record.

| Modello | Config. | MAE OOF | MAE test | RMSE OOF | RMSE test | R² test | Fit (s) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Linear Regression | AY | 1.852,11 | 1.862,99 | 2.998,35 | 3.085,09 | 0,900867 | 24,20 |
| Ridge | AY | 1.852,07 | 1.862,96 | 2.998,14 | 3.085,11 | 0,900867 | 23,87 |
| Decision Tree | AY | 1.679,74 | 1.633,01 | 2.912,88 | 2.926,30 | 0,910809 | 90,79 |
| Random Forest | AY | 1.450,98 | 1.405,31 | 2.550,54 | 2.589,39 | 0,930165 | 655,71 |
| Gradient Boosting | AY | 1.240,56 | 1.230,19 | 2.061,42 | 2.166,49 | 0,951113 | 929,59 |
| Linear Regression | BO | 965,12 | 964,43 | 1.529,16 | 1.640,62 | 0,971965 | 20,42 |
| Ridge | BO | 959,82 | 959,51 | 1.524,05 | 1.636,73 | 0,972098 | 2,08 |
| Decision Tree | BO | 975,20 | 975,04 | 1.558,66 | 1.663,27 | 0,971186 | 9,98 |
| Random Forest | BO | 932,05 | 930,18 | 1.519,97 | 1.618,42 | 0,972719 | 225,60 |
| Gradient Boosting | BO | 903,06 | 901,06 | 1.453,06 | 1.566,80 | 0,974432 | 321,34 |
| MMR diretto | BO | 1.085,96 | 1.088,77 | 1.744,80 | 1.848,46 | 0,964412 | — |

#### 2.4.f–g – Generalizzazione e analisi degli errori

Gradient Boosting mantiene il miglior MAE, RMSE e R² in entrambe le configurazioni; la classifica MAE resta invariata. Il MAE scende in otto configurazioni su dieci, ma il RMSE cresce in tutte. I fit finali usano più osservazioni dei fit dei fold, quindi le differenze non isolano un singolo effetto. Ridge BO è un'alternativa veloce (2,08 s contro 321,34 s di fit, MAE superiore del 6,49%); i tempi sono misure di una singola sessione, non benchmark replicati.

| Fascia USD | N training | N test | % training | % test |
| --- | --- | --- | --- | --- |
| 0-5k | 81932 | 20412 | 18,33 | 18,26 |
| 5-10k | 87847 | 22067 | 19,65 | 19,74 |
| 10-20k | 186080 | 46626 | 41,63 | 41,72 |
| 20-30k | 66575 | 16514 | 14,89 | 14,78 |
| 30-50k | 21804 | 5404 | 4,88 | 4,83 |
| 50k+ | 2792 | 746 | 0,62 | 0,67 |

Le frequenze delle sei fasce sono simili. Non si può dedurre da questo l'identità delle distribuzioni delle altre variabili. Con MSE = somma dei contributi (n_k/n) MSE_k, la differenza test meno OOF è scomposta per fascia. La fascia da 50.000 USD domina l'incremento per tutti i regressori e MMR; le altre cinque fasce hanno contributi negativi per entrambi i Gradient Boosting.

| Fascia | Δ MSE AY (USD²) | Δ MSE BO (USD²) |
| --- | --- | --- |
| 0-5k | -12.008,98 | -7.843,96 |
| 5-10k | -39.258,10 | -10.182,65 |
| 10-20k | -237,57 | -686,17 |
| 20-30k | -41.933,09 | -18.791,70 |
| 30-50k | -14.701,04 | -10.870,77 |
| 50k+ | 552.382,00 | 391.843,44 |

| Modello | Insieme | P90 | P95 | P99 | Quota SSE top 1% (%) | RMSE senza top 1% |
| --- | --- | --- | --- | --- | --- | --- |
| Gradient Boosting AY | OOF | 2.657,55 | 3.668,06 | 7.227,45 | 41,09 | 1.590,17 |
| Gradient Boosting AY | test | 2.634,56 | 3.615,79 | 7.131,94 | 48,08 | 1.568,91 |
| Gradient Boosting BO | OOF | 1.951,33 | 2.640,46 | 4.906,50 | 37,92 | 1.150,66 |
| Gradient Boosting BO | test | 1.955,26 | 2.643,60 | 4.850,63 | 46,92 | 1.147,21 |
| MMR diretto BO | OOF | 2.350,00 | 3.200,00 | 6.200,00 | 36,29 | 1.399,72 |
| MMR diretto BO | test | 2.350,00 | 3.225,00 | 6.150,00 | 43,18 | 1.400,41 |

L'1% peggiore (1.118 vendite nel test per modello) concentra il 48,08% e 46,92% della SSE dei due GB. Il RMSE diagnostico senza tale quota diminuisce rispetto a OOF; non è una metrica ufficiale e nessuna vendita viene rimossa. I massimi errori assoluti superano 207.000 USD nel test per GB e MMR; non si è verificato se corrispondano alla stessa vendita o a un errore nei dati. La fascia alta comprende 746 vendite (0,67%) e rappresenta il 26,30% della SSE di GB AY e il 23,46% di GB BO. La scomposizione combina variazioni di frequenza e MSE interno alla fascia; non stabilisce un nesso causale.

| Fascia | MAE GB AY | MAE GB BO | MAE MMR |
| --- | --- | --- | --- |
| 0-5k | 845,61 | 684,90 | 930,18 |
| 5-10k | 1.059,05 | 849,30 | 1.109,08 |
| 10-20k | 1.090,56 | 809,40 | 971,50 |
| 20-30k | 1.616,09 | 1.136,49 | 1.284,89 |
| 30-50k | 2.597,32 | 1.627,30 | 1.692,34 |
| 50k+ | 7.095,51 | 3.603,06 | 3.443,09 |

I residui sono definiti come reale meno predetto. Per GB AY il residuo medio è +18,16 USD, mediano −48,40; per BO +2,88 e −7,49. Medie vicine a zero non escludono errori sistematici per sottogruppi: nelle fasce basse si osserva sovrastima media, nelle fasce alte sottostima media. I grafici hexbin mostrano tutte le vendite, con conteggi in scala logaritmica; gli estremi comprimono la zona centrale.

| Modello | Riduzione MAE AY→BO (%) | Riduzione vs MMR (%) | BO migliore di AY (%) | BO peggiore di AY (%) | BO migliore di MMR (%) |
| --- | --- | --- | --- | --- | --- |
| Linear Regression | 48,23 | 11,42 | 70,49 | 29,31 | 54,39 |
| Ridge | 48,50 | 11,87 | 70,30 | 29,52 | 54,77 |
| Decision Tree | 40,29 | 10,45 | 63,59 | 36,41 | 55,51 |
| Random Forest | 33,81 | 14,57 | 62,25 | 37,75 | 58,62 |
| Gradient Boosting | 26,75 | 17,24 | 60,85 | 39,15 | 59,35 |

GB BO migliora il MAE del MMR del 17,24%, ma non ogni vendita (59,35% di miglioramenti rispetto al benchmark). Nella fascia da 50.000 USD il suo MAE è superiore a MMR; Ridge BO ha MAE 3.436,53 USD, marginalmente inferiore a MMR. Non si cambia la selezione in base al test né si costruisce una regola basata sul prezzo reale, ignoto in previsione. AY e BO sono ottimizzati separatamente, dunque il confronto non isola causalmente il contributo di MMR. Si mantengono GB AY e GB BO come modelli selezionati e Ridge BO come alternativa a basso costo.

![concentrazione sse](risultati/test_finale_concentrazione_sse.png)

![costo AY](risultati/test_finale_costo_AY.png)

![costo BO](risultati/test_finale_costo_BO.png)

![delta mse AY](risultati/test_finale_delta_mse_AY.png)

![delta mse BO](risultati/test_finale_delta_mse_BO.png)

![distribuzione prezzi](risultati/test_finale_distribuzione_prezzi.png)

![fasce AY](risultati/test_finale_fasce_AY.png)

![fasce BO](risultati/test_finale_fasce_BO.png)

![mae AY](risultati/test_finale_mae_AY.png)

![mae BO](risultati/test_finale_mae_BO.png)

![reali predetti AY](risultati/test_finale_reali_predetti_AY.png)

![reali predetti BO](risultati/test_finale_reali_predetti_BO.png)

![residui AY](risultati/test_finale_residui_AY.png)

![residui BO](risultati/test_finale_residui_BO.png)

![rmse AY](risultati/test_finale_rmse_AY.png)

![rmse BO](risultati/test_finale_rmse_BO.png)


### 2.5 – Interpretazione dei modelli

#### 2.5.1–3 – Coefficienti, importanza MDI e aggregazione per blocco

Sono stati recuperati i dieci regressori definitivi, senza nuovi addestramenti. Le configurazioni AY e BO contengono rispettivamente 3.713 e 3.714 feature. Per i modelli lineari si analizzano i coefficienti; per gli alberi si utilizzano le importanze normalizzate basate sulla riduzione dell’impurità (MDI). Le quote dei coefficienti assoluti dipendono dalla scala, dalla codifica e dalla numerosità delle colonne e non rappresentano quote di capacità predittiva confrontabili con MDI.

**Configurazione AY: quote MDI per blocco (%)**

| Blocco | Decision Tree | Random Forest | Gradient Boosting |
|---|---:|---:|---:|
| numeriche | 52,54 | 52,35 | 51,05 |
| make | 18,93 | 18,65 | 18,95 |
| marca_modello | 13,82 | 13,57 | 14,87 |
| body | 10,97 | 10,68 | 9,87 |
| state | 0,28 | 0,33 | 0,38 |
| marca_modello_trim | 3,46 | 4,42 | 4,88 |

**Configurazione BO: quote MDI per blocco (%)**

| Blocco | Decision Tree | Random Forest | Gradient Boosting |
|---|---:|---:|---:|
| numeriche | 0,79 | 20,42 | 23,36 |
| make | 0,00 | 1,28 | 1,09 |
| marca_modello | 0,00 | 0,34 | 0,61 |
| body | 0,00 | 0,37 | 0,46 |
| state | 0,01 | 0,04 | 0,13 |
| marca_modello_trim | 0,00 | 0,11 | 0,17 |
| mmr | 99,20 | 77,44 | 74,17 |

Nel Gradient Boosting AY prevalgono le feature numeriche (51,05% MDI), in particolare età, logaritmo della percorrenza e condizioni. In BO il MMR rappresenta il 74,17% MDI, mentre le numeriche conservano il 23,36%. MDI può favorire variabili con numerosi punti di suddivisione e risente delle dipendenze tra feature.

**Coefficienti numerici (USD per unità della feature trasformata)**

| Feature | Linear AY | Ridge AY | Linear BO | Ridge BO |
|---|---:|---:|---:|---:|
| eta_veicolo | -6924,14 | -6924,19 | 105,70 | 236,93 |
| log_odometer | -681,52 | -681,84 | 101,30 | 117,48 |
| condition_score | 1134,67 | 1134,67 | 952,42 | 946,24 |
| odometer_sospetto | -158,08 | -158,09 | -182,78 | -183,05 |
| condition_mancante | -270,60 | -270,55 | -136,63 | -132,97 |
| percorrenza_annua | -1062,92 | -1062,89 | -84,97 | -66,58 |
| eta_quadrato | 1720,55 | 1720,27 | -94,46 | -129,05 |
| eta_condizione | -302,44 | -302,61 | -161,22 | -160,80 |
| mmr | — | — | 9041,24 | 9227,85 |

I coefficienti dell’età e della percorrenza cambiano segno in BO. Questo non implica un’inversione del loro effetto economico: si tratta di associazioni condizionate alle altre feature trasformate, incluso MMR. Età, quadrato e interazione devono essere considerati congiuntamente.

#### 2.5.4 – Permutation importance raggruppata

Si utilizza un campione casuale comune di 10.000 vendite del test, senza reinserimento, seed 42. Per ogni gruppo si effettuano cinque permutazioni delle righe, con gli stessi ordini per AY e BO. Le otto numeriche derivate sono permutate insieme, così come le colonne di marca, modello e allestimento. Carrozzeria, Stato e MMR costituiscono gruppi separati. Le matrici rimangono sparse; le previsioni applicano il clipping a 1 USD già stabilito. L’importanza è la differenza tra MAE permutato e MAE di riferimento.

| Configurazione | Gruppo | MAE base | Incremento medio MAE | Dev. standard | Minimo | Massimo |
|---|---|---:|---:|---:|---:|---:|
| AY | numeriche | 1217,79 | 6892,70 | 62,96 | 6799,43 | 6970,97 |
| AY | identita_veicolo | 1217,79 | 4013,37 | 56,31 | 3921,25 | 4073,27 |
| AY | carrozzeria | 1217,79 | 1895,04 | 22,24 | 1855,38 | 1907,17 |
| AY | stato | 1217,79 | 60,16 | 3,71 | 55,85 | 63,65 |
| BO | numeriche | 889,18 | 948,63 | 14,37 | 932,11 | 970,29 |
| BO | identita_veicolo | 889,18 | 64,02 | 4,46 | 56,16 | 67,10 |
| BO | carrozzeria | 889,18 | 18,64 | 1,35 | 16,83 | 20,00 |
| BO | stato | 889,18 | 48,63 | 2,77 | 45,55 | 51,81 |
| BO | mmr | 889,18 | 8014,76 | 60,12 | 7909,75 | 8058,08 |

Tutte le 45 permutazioni aumentano il MAE. In AY il gruppo numerico è il più importante, seguito dall’identità del veicolo e dalla carrozzeria. In BO prevale MMR; le caratteristiche numeriche restano rilevanti. La graduatoria dei gruppi principali è coerente con MDI. La permutazione può creare combinazioni incoerenti tra gruppi, anche se preserva le dipendenze interne. Le deviazioni standard campionarie (ddof=1) descrivono la variabilità delle cinque ripetizioni, non intervalli di confidenza. Le importanze non sono additive, non sono effetti causali e non equivalgono a eliminare una feature e riaddestrare il modello.

#### 2.5.5–7 – Sintesi interpretativa e conclusioni della regressione

Per mantenere equilibrato il progetto si conclude l’interpretazione con coefficienti, MDI e permutation importance, senza ulteriori PDP o ottimizzazioni. Il Gradient Boosting AY è il modello autonomo selezionato (MAE test 1.230,19 USD); il Gradient Boosting BO è il modello assistito selezionato (901,06 USD), subordinatamente alla disponibilità del MMR prima della vendita. Ridge BO è un’alternativa a basso costo (959,51 USD). Il test è separato per VIN ma era stato consultato nelle regressioni preliminari; non è un holdout completamente incontaminato. Le analisi interpretative sul test sono descrittive e non comportano modifiche ai modelli.

Grafici dell’interpretazione:

![interpretazione blocchi coefficienti AY](risultati/interpretazione_blocchi_coefficienti_AY.png)

![interpretazione blocchi coefficienti BO](risultati/interpretazione_blocchi_coefficienti_BO.png)

![interpretazione blocchi mdi AY](risultati/interpretazione_blocchi_mdi_AY.png)

![interpretazione blocchi mdi BO](risultati/interpretazione_blocchi_mdi_BO.png)

![interpretazione numeriche AY](risultati/interpretazione_numeriche_AY.png)

![interpretazione numeriche BO](risultati/interpretazione_numeriche_BO.png)

![permutazione importanza AY](risultati/permutazione_importanza_AY.png)

![permutazione importanza BO](risultati/permutazione_importanza_BO.png)


## Clustering dei veicoli per caratteristiche

Abbiamo applicato K-means alle 558.799 vendite per individuare gruppi di veicoli simili per anno del modello, percorrenza e stato di conservazione. Abbiamo tenuto da parte il prezzo di vendita per verificare, dopo la formazione dei gruppi, se a profili diversi corrispondessero prezzi mediani diversi.

Prima del clustering abbiamo sostituito i valori mancanti con la mediana della rispettiva variabile e standardizzato le tre caratteristiche. La standardizzazione rende confrontabili le scale. Ad esempio, una lettura del contachilometri può essere espressa in decine di migliaia di unità, mentre il punteggio di conservazione varia da 1 a 5. Usando direttamente i valori originali, la percorrenza avrebbe avuto un peso sproporzionato nel calcolo delle distanze.

### Scelta del numero di gruppi

Abbiamo confrontato quattro soluzioni, da 2 a 5 gruppi. Per ciascuna soluzione abbiamo applicato K-means a tutte le vendite e calcolato il punteggio di silhouette sullo stesso campione casuale di 3.000 vendite. Il punteggio tiene conto sia della vicinanza tra le osservazioni dello stesso gruppo sia della loro separazione dal gruppo alternativo più vicino.

| Numero di gruppi | Silhouette sul campione |
| ---------------: | ----------------------: |
|                2 |                   0,498 |
|                3 |                   0,377 |
|                4 |                   0,394 |
|                5 |                   0,377 |

Abbiamo scelto la soluzione a **due gruppi**, che ha ottenuto il punteggio più alto tra quelle esaminate.

### Caratteristiche e prezzi dei due gruppi

La tabella descrive i gruppi attraverso le mediane dei valori originali osservati. Le percentuali indicano la quota delle vendite assegnate a ciascun gruppo.

| Caratteristica                      | Gruppo 1 | Gruppo 2 |
| ----------------------------------- | -------: | -------: |
| Numero di vendite                   |  186.412 |  372.387 |
| Quota delle vendite                 |    33,4% |    66,6% |
| Anno mediano del modello            |     2006 |     2013 |
| Lettura mediana del contachilometri |  119.307 |   35.109 |
| Condizione mediana (scala da 1 a 5) |      2,5 |      4,0 |
| Prezzo mediano di vendita (USD)     |    4.500 |   15.400 |

![Distribuzione dei prezzi di vendita nei due gruppi di veicoli individuati da K-means](risultati/prezzi_cluster.png)

_Figura 31. Percentuale delle vendite di ciascun gruppo nelle cinque fasce di prezzo. Le barre dello stesso colore sommano al 100%, salvo arrotondamenti. Le due barre affiancate permettono di confrontare auto più datate e auto più recenti all’interno della stessa fascia._

Il primo gruppo comprende auto tipicamente più datate e con maggiore percorrenza. Il secondo raccoglie circa due vendite su tre e presenta un anno mediano del modello più recente di sette anni, una lettura mediana del contachilometri inferiore e un punteggio mediano di conservazione più elevato.

Il prezzo mediano di vendita è di **4.500 USD nel primo gruppo e 15.400 USD nel secondo**, con una differenza di 10.900 USD. Il prezzo mediano del secondo gruppo è quindi circa 3,4 volte quello del primo. Questa differenza emerge anche se i gruppi sono stati formati utilizzando soltanto le caratteristiche dei veicoli.

### Clustering definitivo: K-Means e DBSCAN

L'esperimento preliminare sopra riportato è conservato come storico; i risultati definitivi sono quelli di questa sezione. In coerenza con le tesine di esempio (studenti, capitolo 4; tennis, §§4.5–4.7), confrontiamo K-Means e DBSCAN mediante standardizzazione, PCA, metodo del gomito e silhouette. La consegna richiede il clustering, ma non prescrive un algoritmo specifico.

Usiamo tutte le 558.799 vendite per il preprocessing descrittivo. Le tre caratteristiche sono età (anno di vendita meno anno del modello), percorrenza e condizione normalizzata. Il prezzo non entra nel clustering. Le 1.387 percorrenze sospette (1 e 999999) sono trattate come mancanti, oltre alle 94 già mancanti. Imputiamo 1.481 percorrenze e 11.794 condizioni mediante mediana; l'età non presenta valori mancanti. Le mediane sono rispettivamente 3 anni, 52.401 unità originali del contachilometri e 3,6. StandardScaler produce media prossima a zero e deviazione standard unitaria. Non assumiamo un'unità di percorrenza non verificata.

La PCA spiega il 74,877% della varianza con PC1, il 18,082% con PC2 e il 7,041% con PC3. Le prime due componenti conservano il 92,959%; sono usate per visualizzare i gruppi, mentre gli algoritmi operano sulle tre feature standardizzate.

![Varianza spiegata dalla PCA](risultati/clustering_pca_varianza.png)

#### K-Means: scelta di k

K-Means viene addestrato sul dataset completo con n_init=10 e random_state=42. Si confrontano k da 1 a 6; la silhouette è calcolata sullo stesso campione casuale di 3.000 vendite e non è definita per k=1.

| k | WCSS | Silhouette |
|---:|---:|---:|
| 1 | 1676397.00 | — |
| 2 | 760580.07 | 0.498520 |
| 3 | 571742.35 | 0.371599 |
| 4 | 456595.91 | 0.393023 |
| 5 | 389582.37 | 0.375195 |
| 6 | 340755.63 | 0.300900 |

![Metodo del gomito](risultati/clustering_kmeans_elbow.png)

![Silhouette per k](risultati/clustering_kmeans_silhouette.png)

Il gomito e il massimo della silhouette (0,498520) indicano k=2 tra i candidati. La riduzione del WCSS da k=1 a k=2 è del 54,63%. I due gruppi sono descritti attraverso le mediane delle caratteristiche osservate, escludendo i mancanti e le percorrenze sospette; il prezzo è utilizzato soltanto a posteriori.

| Cluster | Vendite | Quota (%) | Età mediana | Percorrenza mediana | Condizione mediana | Prezzo mediano (USD) |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 186453 | 33.37 | 9.0 | 119636.0 | 2.5 | 4500.0 |
| 1 | 372346 | 66.63 | 2.0 | 35140.0 | 4.0 | 15400.0 |

![K-Means nel piano PCA](risultati/clustering_kmeans_pca.png)

Il cluster 0 contiene veicoli più datati, con maggiore percorrenza e condizioni inferiori; il cluster 1 contiene veicoli più recenti e meglio conservati. Il prezzo mediano del secondo è circa 3,42 volte quello del primo, pur non essendo stato utilizzato per formare i gruppi.

#### DBSCAN

Per contenere il costo di memoria usiamo un campione casuale senza reinserimento di 10.000 vendite (seme 42). Per min_samples=5 e 10, i candidati eps sono i quantili 90%, 95% e 98% delle distanze al vicino corrispondente, includendo il punto stesso. Non si tratta di una ricerca automatica del gomito. La silhouette esclude il rumore da un sottoinsieme fisso di 3.000 osservazioni.

![Distanze ordinate ai vicini](risultati/clustering_dbscan_kdistance.png)

| min_samples | eps | Cluster | Rumore (%) | Silhouette senza rumore | Gruppo maggiore (%) |
|---:|---:|---:|---:|---:|---:|
| 5 | 0.239538 | 47 | 7.07 | -0.147208 | 17.95 |
| 5 | 0.294559 | 7 | 3.30 | 0.113838 | 95.82 |
| 5 | 0.443894 | 7 | 1.23 | 0.207147 | 97.67 |
| 10 | 0.290773 | 2 | 6.25 | 0.363393 | 93.37 |
| 10 | 0.387504 | 4 | 2.75 | 0.223746 | 96.47 |
| 10 | 0.576364 | 2 | 1.10 | 0.323797 | 98.45 |

Selezioniamo m10_q90 (eps=0,29077280233992026, min_samples=10), che massimizza la silhouette tra le sei prove. La soluzione è fortemente sbilanciata.

| Gruppo | Vendite | Quota (%) | Età mediana | Percorrenza mediana | Condizione mediana | Prezzo mediano (USD) |
|---:|---:|---:|---:|---:|---:|---:|
| -1 | 625 | 6.25 | 11.0 | 161899.5 | 2.7 | 2800.0 |
| 0 | 9337 | 93.37 | 3.0 | 48415.0 | 3.6 | 12800.0 |
| 1 | 38 | 0.38 | 1.0 | 27051.0 | 1.0 | 8250.0 |

![DBSCAN nel piano PCA](risultati/clustering_dbscan_pca.png)

Il cluster 0 comprende il 93,37% del campione; il cluster 1 comprende 38 vendite di veicoli relativamente recenti ma con condizioni mediane pari a 1. Il rumore (-1) comprende 625 vendite, tipicamente più datate e con percorrenza elevata. Il rumore non è necessariamente un errore nei dati.

#### Confronto conclusivo

| Algoritmo | Silhouette sul campione di valutazione | Numero valutato | Silhouette sulle stesse osservazioni non rumorose |
|---|---:|---:|---:|
| K-Means | 0,513365 | 3000 | 0,520138 |
| DBSCAN | 0,363393 | 2794 | 0,363393 |

Il sottoinsieme comune contiene 2.794 vendite. K-Means è preferito per la maggiore silhouette e la segmentazione più interpretabile; il suo fit riguarda l'intero dataset, quello DBSCAN soltanto il campione, per cui il confronto non dimostra superiorità universale. Non è necessario introdurre HDBSCAN o ulteriori tecniche: la segmentazione risponde all'obiettivo descrittivo con due macrogruppi, senza implicare l'esistenza di due categorie naturali nettamente separate.

## Serie temporale dei prezzi dei veicoli usati

Per studiare l’andamento dei prezzi nel tempo abbiamo utilizzato la serie mensile FRED `CUUR0000SETA02`, un indice dei prezzi al consumo di auto e camion usati negli Stati Uniti. Il dataset _Vehicle Sales Data_ descrive il prezzo in USD di ciascuna vendita. La serie FRED permette di osservare come cambia, mese dopo mese, il livello dei prezzi dell’intera categoria.

Il periodo osservato va da dicembre 1952 a ottobre 2026. La verifica delle date ha confermato che sono presenti tutti gli 887 mesi del periodo. Il valore dell’indice è disponibile per 881 mesi. I sei valori mancanti si concentrano nel 1968.

### Andamento dei prezzi rispetto a dicembre 1952

Per rendere intuitiva la lettura del grafico abbiamo preso dicembre 1952 come punto di partenza. Per ogni mese abbiamo diviso il valore dell’indice per quello iniziale, sottratto 1 e moltiplicato il risultato per 100. In questo modo dicembre 1952 corrisponde allo 0% e un valore di +100% indica che i prezzi sono raddoppiati rispetto a quel mese.

![Variazione percentuale dei prezzi di auto e camion usati negli Stati Uniti rispetto a dicembre 1952](risultati/serie_prezzi_fred.png)

_Figura 32. Variazione dei prezzi di auto e camion usati negli Stati Uniti rispetto a dicembre 1952. La linea tratteggiata indica il livello di partenza (0%). Le interruzioni nel 1968 corrispondono ai mesi per cui manca il valore dell’indice. Fonte: FRED, serie `CUUR0000SETA02`._

A ottobre 2026 l’indice è circa **6,4 volte quello di dicembre 1952**, con un aumento complessivo del **537%**. L’aumento non è stato uniforme. Il grafico mostra una forte crescita nei primi anni 2020, seguita da una diminuzione rispetto al picco.

### Variazioni dei prezzi rispetto all’anno precedente

Per individuare i periodi di maggiore aumento e diminuzione dei prezzi su base annua, abbiamo confrontato il valore dell’indice di ciascun mese con quello dello stesso mese dell’anno precedente. I primi 12 mesi non hanno un termine di confronto nella serie. Ciascuno dei sei valori mancanti del 1968 impedisce inoltre due confronti: quello relativo al mese stesso e quello relativo allo stesso mese del 1969. Abbiamo così ottenuto **863 confronti annuali validi**.

L’aumento più forte si è verificato tra **giugno 2020 e giugno 2021**, quando i prezzi di auto e camion usati negli Stati Uniti sono cresciuti del **45,24%**. In un solo anno il livello dei prezzi è quindi aumentato di quasi la metà. Il calo più forte si è registrato tra **aprile 1953 e aprile 1954**, con una diminuzione del **18,77%**.

### Previsione dei prezzi nei 24 mesi successivi

Abbiamo utilizzato i dati disponibili fino a ottobre 2024 per prevedere l’andamento dei prezzi di auto e camion usati negli Stati Uniti nei 24 mesi successivi. Abbiamo confrontato due previsioni. La prima mantiene i prezzi al livello di ottobre 2024 per tutto il periodo. La seconda usa un modello ARIMA(1,1,0) senza deriva, che tiene conto di come la variazione dei prezzi in un mese è legata a quella del mese precedente.

![Prezzi osservati e previsti rispetto a ottobre 2024](risultati/previsione_fred.png)

_Figura 33. Variazione dei prezzi rispetto a ottobre 2024. La linea blu mostra l’andamento osservato, la linea arancione tratteggiata la previsione ARIMA e la linea grigia la previsione a prezzi invariati. Un valore di +1% indica prezzi più alti dell’1% rispetto a ottobre 2024._

Per valutare le due previsioni abbiamo misurato, mese per mese, la distanza tra il valore previsto dell’indice e quello osservato. Da novembre 2024 a ottobre 2026, l’errore assoluto medio è stato di 4,604 punti indice per la previsione a prezzi invariati e di 4,004 per ARIMA. Su questi 24 mesi, ARIMA ha quindi ridotto l’errore medio del 13,0%.


### Analisi statistica e forecasting definitivo

La previsione precedente con ARIMA(1,1,0) costituisce un esperimento preliminare. L'analisi definitiva riprende la metodologia dei due esempi del Progetto 1 (`Classificazione_clustering_timeSeries.pdf` e `DescAnalysis_Class_Cluster_Forec.pdf`, capitolo 5 per il secondo), che confrontano modelli ARIMA e SARIMAX e valutano gli errori di previsione. Qui si usa SARIMA senza regressori esogeni, con periodicità mensile pari a 12. La serie è mantenuta nella versione già acquisita, senza aggiornarla.

#### Diagnostica del training

Il training va da dicembre 1952 a ottobre 2024 (863 mesi, 857 valori osservati); il test da novembre 2024 a ottobre 2026 (24 mesi, tutti osservati). Solo per STL, ADF, ACF e PACF si interpolano linearmente i sei mesi mancanti del 1968 all'interno del training, lasciando intatto il CSV originale. La decomposizione STL additiva robusta con periodo 12 evidenzia un trend di lungo periodo, oscillazioni stagionali e una maggiore variabilità dopo il 2020.

![Decomposizione STL del training](risultati/fred_stl.png)

Il test ADF con intercetta e selezione dei ritardi tramite AIC verifica l'ipotesi nulla di radice unitaria. Al livello del 5% non si rifiuta l'ipotesi sui livelli, mentre la si rifiuta sulle prime differenze.

| Serie | Statistica ADF | p-value | Ritardi | Osservazioni effettive |
|---|---:|---:|---:|---:|
| Livelli | -0,565060 | 0,878683 | 21 | 841 |
| Prima differenza | -5,431859 | 0,000002903 | 21 | 840 |

![Livelli e prima differenza](risultati/fred_differenziazione.png)

La prima differenziazione motiva d=1; non garantisce però la costanza della varianza. Le ACF e PACF delle differenze mostrano dipendenze ai primi ritardi e picchi dell'ACF a 12 e 24 mesi, motivando il confronto con una componente stagionale.

![ACF e PACF delle differenze mensili](risultati/fred_acf_pacf.png)

#### Selezione e diagnostica dei modelli

Si stimano quattro ARIMA senza deriva e tre estensioni stagionali del migliore ARIMA, mantenendo D=0. I sei valori mancanti rimangono nelle posizioni originali e sono gestiti dalla formulazione in spazio di stato. Tutti i sette fit convergono. La scelta avviene mediante il minimo AIC entro ciascuna famiglia, esclusivamente sul training.

| Modello | AIC | BIC | Selezionato |
|---|---:|---:|---|
| ARIMA(1, 1, 0) | 3018.133 | 3027.652 | No |
| ARIMA(2, 1, 0) | 3005.393 | 3019.670 | No |
| ARIMA(3, 1, 0) | 2934.626 | 2953.663 | Sì |
| ARIMA(1, 1, 1) | 3012.873 | 3027.151 | No |
| SARIMA(3, 1, 0)x(1, 0, 0, 12) | 2900.847 | 2924.644 | No |
| SARIMA(3, 1, 0)x(0, 0, 1, 12) | 2911.850 | 2935.646 | No |
| SARIMA(3, 1, 0)x(1, 0, 1, 12) | 2837.082 | 2865.638 | Sì |

SARIMA(3,1,0)(1,0,1) con periodo 12 riduce l'AIC di 97,54 rispetto ad ARIMA(3,1,0). La diagnostica usa le innovazioni standardizzate sul tratto continuo dicembre 1969–ottobre 2024 (659 mesi), con correzione dei gradi di libertà per i parametri AR/MA.

| Modello | Ritardo | Q Ljung-Box | p-value |
|---|---:|---:|---:|
| ARIMA(3, 1, 0) | 12 | 76.106 | 9.55268e-13 |
| ARIMA(3, 1, 0) | 24 | 147.287 | 5.74804e-21 |
| SARIMA(3, 1, 0)x(1, 0, 1, 12) | 12 | 52.447 | 4.76572e-09 |
| SARIMA(3, 1, 0)x(1, 0, 1, 12) | 24 | 79.568 | 2.20746e-09 |

![Innovazioni standardizzate e ACF dei residui](risultati/fred_residui_modelli.png)

La componente stagionale attenua le autocorrelazioni ai ritardi 12 e 24, ma tutti i test rifiutano l'ipotesi nulla di assenza di autocorrelazione al 5%. La dinamica residua e la variabilità elevata dopo il 2020 limitano l'adeguatezza dei modelli e l'affidabilità degli intervalli di previsione. Non si procede a ulteriore tuning.

#### Valutazione delle previsioni

I modelli selezionati e il benchmark naïve (178,744 punti indice) prevedono tutti i 24 mesi del test a origine fissa, senza aggiornamenti con i valori osservati nel test. MAE e RMSE sono espressi in punti indice, MAPE in percentuale.

| Modello | MAE | RMSE | MAPE |
|---|---:|---:|---:|
| Naive | 4.604083 | 5.381695 | 2.493578% |
| ARIMA | 3.776326 | 4.573389 | 2.047293% |
| SARIMA | 3.122354 | 3.498420 | 1.703603% |

![Confronto delle previsioni sul test](risultati/fred_forecast_test.png)

SARIMA ottiene il MAE più basso, con una riduzione del 32,18% rispetto al naïve e del 17,32% rispetto ad ARIMA; il RMSE diminuisce del 34,99% rispetto al naïve. La componente stagionale riproduce meglio le oscillazioni, pur sottostimando il picco estivo del 2025 e sovrastimando alcuni mesi iniziali del 2026. Il test era già stato consultato nell'esperimento preliminare e viene ora utilizzato anche per scegliere il modello della proiezione; non costituisce una validazione indipendente del vincitore.

#### Proiezione illustrativa a dodici mesi

SARIMA viene ristimato una sola volta sull'intera serie (887 mesi, 881 osservati), mantenendo gli ordini selezionati. La proiezione da novembre 2026 a ottobre 2027 è riferita all'ultimo dato del dataset (180,768 a ottobre 2026), non a dati aggiornati successivamente.

| Mese | Previsione | Limite inferiore 95% | Limite superiore 95% |
|---|---:|---:|---:|
| 2026-11 | 178.428 | 175.960 | 180.896 |
| 2026-12 | 176.030 | 171.271 | 180.790 |
| 2027-01 | 174.145 | 167.137 | 181.154 |
| 2027-02 | 174.139 | 165.368 | 182.910 |
| 2027-03 | 175.329 | 165.237 | 185.420 |
| 2027-04 | 177.343 | 166.273 | 188.413 |
| 2027-05 | 179.166 | 167.316 | 191.017 |
| 2027-06 | 181.265 | 168.731 | 193.799 |
| 2027-07 | 181.729 | 168.545 | 194.914 |
| 2027-08 | 181.564 | 167.737 | 195.391 |
| 2027-09 | 179.248 | 164.782 | 193.715 |
| 2027-10 | 178.443 | 163.349 | 193.538 |

![Proiezione SARIMA e intervalli di previsione](risultati/fred_forecast_futuro.png)

La proiezione puntuale raggiunge il minimo a febbraio 2027 (174,139) e il massimo a luglio (181,729); termina a ottobre 2027 a 178,443, circa l'1,29% sotto ottobre 2026. Gli intervalli nominali al 95% si ampliano con l'orizzonte; la loro copertura effettiva non è verificata e può risentire dei limiti dei residui. La previsione riguarda un indice aggregato dei prezzi, non il prezzo in dollari di un singolo veicolo.

Il confronto è circoscritto alle sette specificazioni e a un solo periodo di test: SARIMA è il migliore tra i modelli provati, non necessariamente in altri periodi. L'analisi si conclude qui, in linea con gli esempi e senza introdurre nuovi algoritmi.

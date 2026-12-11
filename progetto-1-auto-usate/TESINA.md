# Used Car Market Analysis

## 1. Introduzione

Il mercato delle automobili usate è caratterizzato da veicoli molto diversi tra loro per età, percorrenza, stato di conservazione e caratteristiche commerciali. Il prezzo di una singola vettura dipende da queste informazioni, mentre il livello generale dei prezzi può variare in funzione di dinamiche che interessano l’intero mercato. Per distinguere questi due aspetti, abbiamo sviluppato un progetto che studia il mercato delle automobili usate attraverso tre attività: regressione del prezzo di vendita, segmentazione dei veicoli mediante clustering e previsione di un indice mensile dei prezzi. L’analisi è organizzata secondo i task previsti dalla consegna del Progetto 1. La regressione considera sia un modello autonomo sia un modello assistito dalla valutazione MMR. La serie FRED costituisce una fonte distinta dalle singole vendite.

### 1.1 Obiettivi del progetto

La prima domanda riguarda la possibilità di stimare il prezzo di vendita di una specifica automobile sulla base delle sue caratteristiche. La seconda riguarda la presenza di segmenti omogenei rispetto all’età, all’utilizzo e allo stato di conservazione. La terza considera l’evoluzione nel tempo del livello generale dei prezzi. Le tre domande si riferiscono a unità di analisi differenti e richiedono quindi procedure di valutazione differenti.

### 1.2 Strumenti e organizzazione del lavoro

L’implementazione è in Python: NumPy e SciPy per le operazioni numeriche, scikit-learn per preprocessing, regressione e clustering, Matplotlib per i grafici, Statsmodels per i modelli statistici temporali e Joblib per gli artefatti di addestramento. L’ambiente di riferimento è Python 3.12.10 su Windows 11; le versioni esatte delle dipendenze sono conservate in requirements.txt. Il lavoro utilizza la configurazione consolidata e verificata sul dataset reale, senza introdurre ulteriori esperimenti.

Tutte le figure della relazione sono elaborazioni sui dati impiegati nel progetto. Per ciascuna analisi specifichiamo il campione, la grandezza rappresentata, le unità di misura e il significato dei risultati. Le due fonti dei dati sono descritte nel capitolo seguente.

## 2. Dataset

### 2.1 Scelta dei dataset

Per lo studio dei prezzi individuali e la segmentazione abbiamo scelto Vehicle Sales Data: contiene vendite effettive e caratteristiche dei veicoli, necessarie sia per definire il target della regressione sia per confrontare esemplari con profili diversi. Per il forecasting abbiamo invece utilizzato una serie mensile FRED/BLS relativa all’indice statunitense dei prezzi al consumo di auto e camion usati (CUUR0000SETA02). La scelta di due fonti è motivata dalle unità di analisi differenti: le vendite del 2014–2015 consentono di studiare prezzi e caratteristiche a livello di singola transazione, mentre la serie storica descrive l’evoluzione aggregata del livello dei prezzi su un orizzonte di molti decenni. Il capitolo 6 presenta nel dettaglio la serie, il periodo osservato e il trattamento dei valori mancanti.

### 2.2 Descrizione di Vehicle Sales Data

Il dataset Vehicle Sales Data (`car_prices.csv`, nell'archivio `archive.zip`) contiene 558.837 record di vendite del 2014–2015 e 16 colonne. Ogni riga rappresenta una vendita, non necessariamente un veicolo distinto. Le variabili sono:

_Tabella 2.1 – Attributi del dataset Vehicle Sales Data._

| Variabili | Significato |
|---|---|
| year, make, model, trim | Anno del modello, marca, modello, allestimento |
| body, transmission | Carrozzeria e trasmissione |
| vin, state | Identificativo del veicolo e Stato |
| condition, odometer | Condizioni e lettura del contachilometri |
| color, interior, seller | Colore, interni, venditore |
| mmr, sellingprice, saledate | Valutazione MMR, prezzo effettivo in USD e data di vendita |

### 2.3 Qualità delle variabili

Prima del filtraggio, il controllo dei campi vuoti individua situazioni diverse per frequenza e significato. L'assenza del prezzo compromette direttamente il target della regressione, mentre l'assenza di una caratteristica può essere gestita durante il preprocessing. I conteggi seguenti provengono dal controllo dell'archivio originale, non dal dataset dopo la pulizia.

_Tabella 2.2 – Valori mancanti nel dataset originale._

| Variabile | Celle vuote | Variabile | Celle vuote |
|---|---:|---|---:|
| year | 0 | condition | 11.820 |
| make | 10.301 | odometer | 94 |
| model | 10.399 | color | 749 |
| trim | 10.651 | interior | 749 |
| body | 13.195 | seller | 0 |
| transmission | 65.352 | mmr | 38 |
| vin | 4 | sellingprice | 12 |
| state | 0 | saledate | 12 |

La trasmissione è la variabile con più valori mancanti (circa l'11,7% dei record originari). I quattro VIN vuoti sono associati a righe con data anomala e vengono rimossi dal filtraggio. I dodici record senza prezzo sono anche privi della data di vendita. La presenza di valori mancanti è quindi descritta prima di scegliere le strategie di preprocessing, senza sostituire automaticamente i campi vuoti con zero.

### 2.4 ETL – Preparazione e verifica dei dati

La preparazione dei dati segue una procedura ETL (Extract, Transform, Load): l'archivio viene aperto, le righe vengono controllate e la versione filtrata viene salvata separatamente. La verifica del numero di campi è necessaria, ma non sufficiente: una riga può contenere 16 campi e avere comunque valori associati alle colonne sbagliate. È per questo che si controllano anche la struttura della data, la presenza del prezzo e la coerenza del VIN. Un esempio effettivo è il record Volkswagen Jetta in cui il valore automatic compare nel VIN, mentre un identificativo del veicolo compare nello Stato. Una data composta soltanto da cifre in questo contesto non è interpretabile come la normale data di vendita.

La scelta di escludere le 38 righe anomale evita di attribuire a una variabile valori che appartengono a un'altra. La percentuale rimossa è circa lo 0,0068% del dataset originale. Al contrario, una lettura sospetta del contachilometri o un punteggio mancante non impediscono di utilizzare tutte le altre informazioni della vendita: questi problemi vengono affrontati con trasformazioni mirate. Il VIN serve a identificare osservazioni dipendenti, non viene utilizzato come predittore. La vendita ripetuta dello stesso veicolo è infatti una possibilità reale e non deve essere confusa automaticamente con una duplicazione errata.

Si escludono 12 record privi di prezzo e 26 record con data anomala costituita da cifre, compatibili con uno spostamento dei campi. Rimangono 558.799 vendite. Non si eliminano automaticamente i prezzi estremi: il minimo è 1 dollaro e il massimo 230.000 dollari. Si osservano 550.284 VIN distinti, senza valori mancanti; 8.326 VIN ricorrono più volte, per 16.841 vendite. Questi controlli motivano la suddivisione per VIN nella regressione.

## 3. Analisi descrittiva

Dopo la pulizia del dataset, abbiamo effettuato un’analisi esplorativa sulle 558.799 vendite valide. L’obiettivo è conoscere il comportamento delle variabili, individuare eventuali anomalie e comprendere quali informazioni potrebbero risultare utili alle analisi successive. Il prezzo di vendita è la grandezza di riferimento dei confronti economici. Le frequenze descrivono il numero di vendite osservate, mentre le mediane riassumono il prezzo tipico di un gruppo. Per le variabili con valori mancanti indichiamo il numero di osservazioni effettivamente utilizzate, evitando di interpretare ogni grafico come se fosse necessariamente costruito sullo stesso insieme completo di dati.

Le elaborazioni sono state condotte con Python e i grafici con Matplotlib. Nelle distribuzioni e nelle graduatorie, le tonalità del verde petrolio identificano le frequenze e quelle dell’arancione i prezzi o le differenze di prezzo, ove appropriato. Le matrici di correlazione impiegano invece una scala divergente per rendere distinguibili i segni delle associazioni.

### 3.1 Distribuzione dei prezzi di vendita

L'analisi descrittiva ha due funzioni complementari: comprendere la composizione del campione e individuare le criticità che possono influenzare il modello. Nel caso del prezzo, la media è sensibile agli estremi; la mediana, invece, separa le osservazioni ordinate in due metà ed è più robusta rispetto a una coda lunga. Il primo e il terzo quartile delimitano il 50% centrale delle osservazioni. La loro differenza, 11.300 USD, rappresenta lo scarto interquartile (IQR). La presenza di valori molto elevati rispetto alla mediana suggerisce di affiancare al MAE una metrica più sensibile agli errori di grande entità, quale il RMSE.

I prezzi estremi sono mantenuti nel dataset perché non è disponibile una verifica indipendente che consenta di distinguere con certezza una transazione eccezionale da un errore di registrazione. Questa scelta è prudente rispetto alla rimozione arbitraria, ma comporta una maggiore sensibilità delle metriche quadratiche e richiede di discutere gli errori nelle fasce più costose.

_Tabella 3.1 – Statistiche descrittive del prezzo di vendita (USD)._

| Indicatore | USD |
|---|---:|
| Minimo | 1 |
| Primo quartile | 6.900 |
| Mediana | 12.100 |
| Media | 13.611,36 |
| Terzo quartile | 18.200 |
| Massimo | 230.000 |

La media supera la mediana: la distribuzione è asimmetrica a destra. La fascia 10–12 mila dollari è particolarmente frequente (60.752 vendite). Il grafico limita l'intervallo visualizzato per rendere leggibile la parte centrale, senza rimuovere i prezzi estremi dai dati.

La Figura 3.1 è un istogramma: ogni barra raggruppa i prezzi di vendita in intervalli di ampiezza pari a 2.000 USD e la sua altezza indica quante transazioni ricadono nell’intervallo. La barra in verde petrolio più scuro individua la classe modale, compresa tra 10.000 e meno di 12.000 USD, con 60.752 vendite. Le linee verticali distinguono la media (13.611,36 USD) dalla mediana (12.100 USD). La presenza di poche vendite a prezzi molto elevati sposta la media verso destra. Per rendere visibile la parte principale della distribuzione il grafico si ferma a 50.000 USD: rappresenta circa il 99,4% delle vendite, mentre le 3.538 transazioni da 50.000 USD in su non vengono escluse dall’analisi. Questo spiega perché affianchiamo alla mediana e al MAE indicatori sensibili agli estremi.

![Distribuzione dei prezzi di vendita](risultati/distribuzione_prezzi.png)

_Figura 3.1 – Distribuzione dei prezzi di vendita._

### 3.2 Anno del modello

L'anno del modello è un indicatore indiretto dell'età del veicolo. Poiché le vendite non avvengono tutte nello stesso momento, per la regressione si costruisce l'età a partire dall'anno di vendita. La percorrenza descrive invece l'intensità di utilizzo accumulata: due veicoli dello stesso anno possono avere letture molto diverse. La condizione fornisce un terzo punto di vista, legato allo stato di conservazione. Considerare congiuntamente queste tre variabili permette di rappresentare differenze che nessuna delle tre può spiegare da sola.

La relazione tra anno del modello e prezzo non deve essere interpretata come una curva di deprezzamento longitudinale. I veicoli appartenenti a ciascun anno differiscono anche per marca, modello, allestimento e caratteristiche non osservate. Le coorti più antiche sono inoltre poco rappresentate, quindi le mediane riferite a pochi veicoli sono meno informative di quelle delle coorti recenti.

Gli anni dei modelli vanno dal 1982 al 2015. I modelli 2012–2014 rappresentano 281.541 vendite (50,38%). Il prezzo mediano cresce da 1.300 USD per l'anno 2000 a 21.500 USD per il 2015. Il confronto è trasversale e non misura la svalutazione nel tempo di uno stesso veicolo.

Nella Figura 3.2 l’asse orizzontale rappresenta l’anno del modello, non la data della vendita; l’altezza delle barre indica il numero di transazioni appartenenti a ciascun anno. Il massimo si osserva nel 2012, con 102.313 vendite, e la concentrazione negli anni 2012–2014 è evidente. La distribuzione non è uniforme: i modelli più vecchi sono poco rappresentati rispetto a quelli recenti. Questo aspetto deve essere considerato nel confronto dei prezzi, perché una mediana calcolata per un anno con poche osservazioni può dipendere fortemente dalla composizione della coorte. La frequenza non è una misura del numero di automobili prodotte in ciascun anno.

![Distribuzione degli anni dei modelli](risultati/distribuzione_anni.png)

_Figura 3.2 – Distribuzione degli anni dei modelli._

Per verificare se l’anno del modello fornisca informazione sul prezzo, nella Figura 3.3 abbiamo riportato per ogni anno la mediana dei prezzi di vendita in dollari. Ogni punto corrisponde quindi a un gruppo di transazioni, non a una singola automobile. Per le coorti più recenti si osserva un incremento marcato del prezzo mediano, da 1.300 USD per i modelli del 2000 a 21.500 USD per quelli del 2015. Alcuni dei modelli più antichi presentano mediane non allineate a questa tendenza: il numero ridotto di vendite può rendere tali risultati meno stabili. Questa analisi motiva l’impiego dell’età nella regressione, senza permettere di ricostruire il deprezzamento nel tempo di un singolo esemplare.

![Prezzo mediano per anno](risultati/prezzo_mediano_per_anno.png)

_Figura 3.3 – Prezzo mediano per anno del modello._

### 3.3 Percorrenza dei veicoli

Il contachilometri presenta 94 valori mancanti e 1.387 letture sospette (1.315 uguali a 1 e 72 uguali a 999999). Non si assume un'unità di misura non documentata. Il prezzo diminuisce al crescere della lettura:

_Tabella 3.2 – Fasce di percorrenza e prezzi mediani._

| Fascia di percorrenza | Vendite | Prezzo mediano USD |
|---|---:|---:|
| Meno di 25.000 | 118.461 | 18.400 |
| 25.000–49.999 | 151.646 | 15.500 |
| 50.000–99.999 | 151.329 | 10.400 |
| Da 100.000 | 137.269 | 3.900 |

Escludendo le letture sospette la mediana della prima fascia è 18.500 USD. Per il modello predittivo queste letture saranno trattate come mancanti, conservando un indicatore dedicato.

### 3.4 Stato di conservazione

I valori delle condizioni sono ricondotti alla scala 1–5 mantenendo i valori già nella scala e dividendo per dieci i codici a due cifre validi. Si ottengono 41 livelli, 547.005 valori presenti e 11.794 mancanti. La mediana è 3,6. I prezzi mediani passano da 1.700 USD per condizione 1 a 22.100 USD per condizione 5. Le vendite con condizione mancante hanno un prezzo mediano più basso (4.300 contro 12.300 USD), motivando un indicatore di mancanza.

La Figura 3.4 descrive il numero di vendite per punteggio di conservazione, dopo avere ricondotto i codici alla scala da 1 a 5. Sono rappresentate soltanto le 547.005 vendite per le quali il punteggio è disponibile. La barra più alta corrisponde a 1,9, con 42.276 osservazioni, mentre molti altri punteggi sono concentrati nella parte medio-alta della scala. Il grafico non rappresenta una distribuzione continua: i punteggi assumono valori discreti. La presenza di concentrazioni specifiche e dei 11.794 valori mancanti richiede di distinguere la condizione osservata dalla sua imputazione durante la costruzione delle feature.

![Distribuzione delle condizioni](risultati/distribuzione_condition.png)

_Figura 3.4 – Distribuzione dello stato di conservazione._

Nella Figura 3.5 abbiamo confrontato i prezzi mediani associati ai diversi punteggi di conservazione. Il prezzo è riportato sull’asse verticale in USD; la dimensione dei punti indica la numerosità delle vendite del gruppo. Il grafico mostra una tendenza crescente: alle condizioni migliori corrispondono prezzi mediani generalmente più elevati. Per esempio, il passaggio dal punteggio 1 al punteggio 5 è associato a mediane da 1.700 a 22.100 USD. Non tutti i punti seguono una crescita perfettamente regolare, perché i gruppi possono differire anche per età, marca e modello. La relazione osservata costituisce comunque una motivazione per includere la condizione nelle analisi di regressione e clustering.

![Prezzo mediano per condizione](risultati/prezzo_mediano_per_condition.png)

_Figura 3.5 – Prezzo mediano per punteggio di conservazione._

### 3.5 Marca, modello e carrozzeria

#### 3.5.1 Marche e modelli

Le variabili nominali presentano una difficoltà diversa da quelle numeriche: non esiste un ordinamento naturale tra Ford, Toyota e BMW, né tra una berlina e un SUV. Prima di calcolare le frequenze si uniformano le forme testuali per evitare che differenze di maiuscole e minuscole generino categorie artificiali. La normalizzazione riduce le marche distinte da 96 a 66 e le carrozzerie da 86 a 45. La costruzione di coppie marca-modello evita inoltre di trattare come necessariamente equivalenti denominazioni uguali appartenenti a produttori differenti.

I confronti di prezzo utilizzano prevalentemente mediane e un numero minimo di osservazioni per le graduatorie delle categorie più costose. Una categoria rara può avere un prezzo tipico molto elevato semplicemente perché contiene pochi esemplari particolari. La soglia di 100 vendite adottata nei grafici descrittivi non coincide con la soglia 5 della codifica predittiva: la prima riguarda la leggibilità e la stabilità del confronto, la seconda il compromesso tra dimensionalità e informazione nel training.

Tra le marche osservate Ford è la più frequente (93.996 vendite), seguita da Chevrolet e Nissan. Frequenza e prezzo sono informazioni distinte: tra marche con almeno 100 vendite, Bentley ha una mediana di 62.250 USD e Porsche di 41.000 USD. Queste frequenze descrivono il campione, non quote dell'intero mercato. Il modello Nissan Altima compare 19.349 volte; anche all'interno della stessa marca i prezzi possono essere molto diversi (Ford Explorer 22.100 USD, Focus 10.100 USD).

La Figura 3.6 ordina le quindici marche con il maggiore numero di vendite nel campione. La lunghezza delle barre indica il numero di transazioni, non il prezzo o il valore economico complessivo. Ford è la marca più presente con 93.996 vendite, seguita da Chevrolet (60.587) e Nissan (54.017). Le quindici categorie rappresentate raccolgono circa l’83,42% delle vendite con marca disponibile. Il forte squilibrio fra le frequenze suggerisce che il modello predittivo incontrerà marche molto comuni e altre poco rappresentate; ciò motiva una gestione esplicita delle categorie rare. Non possiamo interpretare queste frequenze come quote del mercato statunitense nel suo complesso.

![Marche più vendute](risultati/marche_piu_vendute.png)

_Figura 3.6 – Marche più vendute nel campione._

La Figura 3.7 adotta un criterio differente dalla graduatoria precedente: le barre arancioni rappresentano il prezzo mediano, espresso in USD, delle marche con almeno 100 transazioni. Bentley presenta la mediana più alta (62.250 USD), seguita da Maserati (44.550 USD) e Porsche (41.000 USD). La posizione di una marca in questa graduatoria non dipende direttamente dal numero di vendite, ma dai prezzi delle auto osservate. Il confronto con la Figura 3.6 mostra quindi che diffusione e prezzo tipico descrivono aspetti distinti del campione. La soglia di numerosità evita che la graduatoria sia dominata da categorie con pochissimi esemplari, senza eliminare tali categorie dal dataset predittivo.

![Prezzo mediano per marca](risultati/prezzo_mediano_per_marca.png)

_Figura 3.7 – Prezzo mediano per marca (almeno 100 vendite)._

Nella Figura 3.8 l’unità di raggruppamento non è più la sola marca, ma la coppia marca-modello. La Nissan Altima è il modello più frequente con 19.349 vendite; seguono Ford F-150 (14.479) e Ford Fusion (12.945). Si considerano le vendite con entrambe le informazioni disponibili. La presenza di più modelli della stessa marca nella graduatoria rende evidente che il produttore, da solo, non descrive completamente l’identità commerciale dell’automobile. Per questo nella regressione abbiamo mantenuto sia le informazioni generali sulla marca sia le combinazioni più specifiche di marca, modello e allestimento.

![Modelli più venduti](risultati/modelli_piu_venduti.png)

_Figura 3.8 – Coppie marca-modello più frequenti._

#### 3.5.2 Tipologie di carrozzeria

Sedan e SUV costituiscono le carrozzerie più frequenti (241.332 e 143.844 vendite). Le mediane sono 11.000 e 15.100 USD; per Mega Cab la mediana è 28.600 USD su 111 vendite. I boxplot descrivono la dispersione delle principali carrozzerie; l'eventuale omissione grafica dei punti estremi non implica la loro eliminazione dai dati.

La Figura 3.9 riporta le carrozzerie più rappresentate tra le vendite con tipologia nota. Le barre evidenziano la netta prevalenza di Sedan (241.332 vendite) e SUV (143.844 vendite), mentre le altre categorie presentano frequenze molto inferiori. La distribuzione è quindi sbilanciata anche per questa variabile. La distinzione tra frequenze elevate e categorie di nicchia è rilevante quando si interpreta il prezzo mediano e quando si costruiscono le variabili one-hot: una tipologia molto rara offre meno osservazioni dalle quali apprendere. Le frequenze, tuttavia, non indicano che una carrozzeria sia più costosa o di qualità superiore.

![Carrozzerie più vendute](risultati/carrozzerie_piu_vendute.png)

_Figura 3.9 – Carrozzerie più rappresentate._

Nella Figura 3.10 abbiamo ordinato le carrozzerie in base al prezzo mediano, considerando soltanto i gruppi con almeno 100 vendite. Mega Cab si colloca in cima alla graduatoria con 28.600 USD, mentre i SUV, pur essendo molto frequenti, hanno una mediana pari a 15.100 USD. Le categorie di maggiore valore possono dunque essere molto meno rappresentate delle berline e dei SUV. Il prezzo dipende anche dagli altri attributi del veicolo, perciò questa differenza non rappresenta l’effetto isolato della carrozzeria. La graduatoria mostra però che la tipologia è una caratteristica informativa da considerare nel modello.

![Prezzo mediano per carrozzeria](risultati/prezzo_mediano_per_carrozzeria.png)

_Figura 3.10 – Prezzo mediano per tipologia di carrozzeria._

La Figura 3.11 approfondisce il confronto tramite boxplot, in modo da non limitare l’analisi a una singola mediana. Per ogni carrozzeria l’intervallo tra il primo e il terzo quartile è rappresentato dalla scatola, la linea interna identifica la mediana e i baffi descrivono l’estensione dei valori secondo la convenzione del boxplot. Il numero di osservazioni è indicato accanto alla categoria. Si nota, ad esempio, che le berline presentano prezzi mediani inferiori rispetto ai SUV e che alcune tipologie mostrano una dispersione più ampia. Le scatole sovrapposte indicano che i prezzi possono essere simili anche per carrozzerie differenti. I punti estremi non sono mostrati, ma non vengono esclusi dal calcolo delle statistiche o dalle analisi successive.

![Distribuzione dei prezzi per carrozzeria](risultati/boxplot_prezzi_carrozzerie.png)

_Figura 3.11 – Distribuzione dei prezzi per carrozzeria (boxplot)._

### 3.6 Correlazioni tra le variabili

Il coefficiente di Pearson è il rapporto tra covarianza e prodotto delle deviazioni standard: misura intensità e direzione dell'associazione lineare. Spearman si ottiene applicando Pearson ai ranghi, gestendo i valori uguali mediante ranghi medi; rileva anche associazioni monotone non lineari. Entrambi variano tra −1 e 1. Un valore vicino a zero non esclude una relazione non monotona.

L'uso delle stesse osservazioni complete rende confrontabili le due matrici. Nel nostro caso i valori assoluti di Spearman con il prezzo superano quelli di Pearson, coerentemente con relazioni monotone che non sono necessariamente lineari. La forte dipendenza tra anno e percorrenza suggerisce inoltre di non leggere un coefficiente di regressione come effetto isolato di una variabile senza considerare le altre. Le correlazioni costituiscono una guida esplorativa, non un criterio sufficiente per escludere un predittore.

Si confrontano le correlazioni lineari di Pearson e monotone di Spearman sulle 546.976 osservazioni complete per anno, percorrenza, condizione e prezzo. Il prezzo è positivamente associato all'anno e alle condizioni e negativamente alla percorrenza.

_Tabella 3.3 – Correlazioni Pearson e Spearman con il prezzo._

| Variabile | Pearson con prezzo | Spearman con prezzo |
|---|---:|---:|
| Anno | 0,5799 | 0,6695 |
| Percorrenza | −0,5782 | −0,6988 |
| Condizioni | 0,5388 | 0,6167 |

Anno e percorrenza sono a loro volta fortemente correlati (Pearson −0,7723). Le correlazioni non dimostrano causalità, ma orientano la scelta delle variabili.

La Figura 3.12 visualizza la matrice di correlazione di Pearson calcolata sulle 546.976 vendite complete per le quattro variabili considerate. Ogni cella indica la correlazione fra la variabile della riga e quella della colonna; la diagonale assume valore 1 perché ogni variabile è perfettamente correlata con sé stessa. Le tonalità rosse indicano associazioni lineari positive e quelle blu associazioni negative. L’anno del modello presenta una correlazione di circa 0,580 con il prezzo, la condizione di 0,539 e la percorrenza di −0,578. L’associazione fra anno e percorrenza è particolarmente marcata (−0,772): i veicoli più recenti tendono ad avere letture inferiori. Ciò segnala che le variabili non devono essere interpretate come fattori completamente indipendenti.

![Matrice di Pearson](risultati/correlazione_pearson.png)

_Figura 3.12 – Matrice di correlazione di Pearson._

La Figura 3.13 utilizza le medesime vendite complete e la stessa scala cromatica, ma calcola Spearman sui ranghi anziché sui valori originali. Questo permette di confrontare la presenza di relazioni monotone con quelle lineari evidenziate da Pearson. Le associazioni tra prezzo e anno (0,669), percorrenza (−0,699) e condizione (0,617) risultano più marcate in valore assoluto. Anche l’associazione fra anno e percorrenza cresce in intensità, raggiungendo −0,814. Il risultato è compatibile con relazioni che mantengono prevalentemente la stessa direzione senza essere ben descritte da una retta. Non dimostra da solo quale forma funzionale debba essere utilizzata nel modello.

![Matrice di Spearman](risultati/correlazione_spearman.png)

_Figura 3.13 – Matrice di correlazione di Spearman._

Per sintetizzare i risultati delle due matrici abbiamo isolato le associazioni con il prezzo nella Figura 3.14. Le barre blu rappresentano Pearson e quelle arancioni Spearman; sopra lo zero si trovano le relazioni positive, sotto lo zero quelle negative. In tutti e tre i confronti Spearman ha un valore assoluto superiore. La percorrenza è associata negativamente al prezzo, mentre anno e condizioni presentano associazioni positive. Questo confronto motiva l’esame di trasformazioni non lineari, come il logaritmo della percorrenza e il quadrato dell’età. Non utilizziamo però i coefficienti di correlazione come dimostrazione di causalità o come unico criterio di selezione delle feature.

![Confronto delle correlazioni con il prezzo](risultati/correlazioni_con_prezzo.png)

_Figura 3.14 – Confronto delle correlazioni con il prezzo._

## 4. Regressione del prezzo

### 4.1 Introduzione al task di regressione

Il primo task di apprendimento automatico consiste nella stima del prezzo di vendita di una specifica automobile. Disponiamo di un insieme di vendite per le quali il prezzo effettivo è noto; questo permette di addestrare algoritmi supervisionati e di confrontare le loro previsioni con i prezzi osservati. Non si tratta di prevedere l’andamento futuro dell’intero mercato, che è invece oggetto del forecasting. Per rispondere alla domanda predittiva abbiamo definito due scenari: AY, che impiega le caratteristiche del veicolo senza una valutazione esterna, e BO, che aggiunge la valutazione Manheim Market Report (MMR). Il confronto è importante perché permette di distinguere il contributo delle informazioni proprie del veicolo dalla disponibilità di una valutazione di mercato già esistente.

Il processo di regressione comprende la preparazione delle feature, la suddivisione delle vendite per identificativo del veicolo, l’addestramento dei regressori, la validazione delle configurazioni e l’analisi degli errori. In questa versione vengono riprodotte le configurazioni iniziali e finali definite durante lo sviluppo; non vengono ripetute tutte le prove intermedie di selezione.

### 4.2 Preprocessing e feature engineering

#### 4.2.1 Trasformazioni delle variabili numeriche e categoriche

Una pipeline predittiva deve separare le trasformazioni applicate ai dati dal loro apprendimento. Ad esempio, la mediana con cui sostituire una percorrenza mancante viene calcolata sui soli esempi di training; per un nuovo veicolo si riutilizza quella stessa mediana. Se si utilizzassero anche i valori del test per determinarla, parte dell'informazione del test entrerebbe nella costruzione del modello. Lo stesso principio vale per la media, la deviazione standard, l'insieme delle categorie e la loro frequenza.

Le feature numeriche rappresentano sia caratteristiche originali sia trasformazioni motivate dall'analisi esplorativa. Il logaritmo log(1+x) comprime le letture di percorrenza molto elevate mantenendo l'ordinamento e permettendo di rappresentare relazioni non lineari. L'età al quadrato introduce una curvatura nel modello lineare; l'interazione età-condizione permette che l'associazione della condizione con il prezzo vari al variare dell'età. La centratura prima del quadrato e del prodotto riduce la dipendenza dovuta alla costruzione di queste feature, senza eliminare necessariamente la multicollinearità. La standardizzazione z=(x−μ)/σ rende confrontabile la scala numerica delle feature e in particolare rende più interpretabile la penalizzazione Ridge.

Per le categorie nominali il One-Hot Encoding crea indicatori binari di appartenenza. Una codifica intera arbitraria imporrebbe invece un ordine non giustificato. La rappresentazione sparsa CSR memorizza principalmente i valori non nulli, una scelta utile quando migliaia di colonne contengono quasi sempre zeri. Le categorie rare sono riunite in un gruppo comune per evitare colonne con pochissimi esempi. La rimozione della categoria di riferimento limita le dipendenze esatte tra indicatori; non implica che tutte le dipendenze tra marca, modello e allestimento scompaiano.

Il MMR è trattato in un secondo scenario per distinguere una stima indipendente da una che dispone già di una valutazione di mercato. Il confronto non costituisce una prova causale dell'effetto della singola variabile MMR, poiché i due scenari adottano anche configurazioni finali degli algoritmi selezionate separatamente.

Il prezzo effettivo è la variabile target. Si studiano due configurazioni: AY, basata sulle caratteristiche del veicolo, e BO, che aggiunge la valutazione Manheim Market Report (MMR). Il MMR diretto costituisce un benchmark. Il momento di produzione della singola valutazione non è documentato nel dataset: BO è utilizzabile in pratica soltanto se il MMR è disponibile prima della vendita; non si esclude un rischio di leakage temporale. AY costituisce il modello autonomo principale.

#### 4.2.2 Suddivisione del campione e configurazioni definitive

Il passaggio dalla singola riga all’identificativo del veicolo è essenziale per evitare che la stessa automobile, venduta più volte, contribuisca contemporaneamente all’addestramento e alla valutazione. Una volta separati i VIN, tutte le trasformazioni vengono determinate sul training e riapplicate alle osservazioni escluse. Questa procedura viene ripetuta all’interno dei fold: la preparazione non deve sfruttare indirettamente i dati che saranno usati per misurare l’errore.

La suddivisione casuale per VIN (seed 42, 80/20 sui VIN ordinati) evita che lo stesso veicolo appartenga a training e test. Si ottengono 447.030 vendite di 440.227 VIN nel training e 111.769 vendite di 110.057 VIN nel test, senza sovrapposizione. La cross-validation a cinque fold usa GroupKFold per VIN. Ogni fold contiene 89.406 vendite di validazione. Preprocessing, mediane, scaler e categorie vengono appresi sul sottoinsieme di addestramento. Il test era già stato consultato nelle prime regressioni preliminari: la valutazione conclusiva non è una validazione completamente indipendente. La suddivisione non è temporale.

Le otto variabili numeriche definitive sono:

_Tabella 4.1 – Feature numeriche utilizzate nella regressione._

| Feature | Trasformazione |
|---|---|
| eta_veicolo | Anno di vendita meno anno del modello (anche −1) |
| log_odometer | log(1 + percorrenza imputata) |
| condition_score | Condizione normalizzata e imputata |
| odometer_sospetto | Indicatore delle letture 1 e 999999 |
| condition_mancante | Indicatore di condizione mancante |
| percorrenza_annua | Percorrenza imputata divisa per max(età, 1) |
| eta_quadrato | Quadrato dell'età centrata |
| eta_condizione | Prodotto di età e condizione centrate |

Le mediane gestiscono i mancanti; le feature numeriche sono standardizzate. Le cinque famiglie categoriche sono marca, marca-modello, carrozzeria, Stato e marca-modello-allestimento. Le categorie sono normalizzate; le frequenze inferiori a 5 sono accorpate, così come le categorie non osservate durante il fit; i mancanti hanno una codifica dedicata. Si usa One-Hot Encoding sparso, rimuovendo una categoria di riferimento e le colonne nulle nel training. La trasmissione è esclusa dalla configurazione finale; VIN, venditore, colore e interni non entrano nella regressione. BO aggiunge MMR standardizzato. Sul training completo le matrici hanno 3.713 e 3.714 colonne.

Le scelte derivano da prove di sviluppo sul training (selezione di feature, gestione delle categorie rare e centratura per ridurre la multicollinearità). La versione di consegna implementa il preprocessing selezionato, senza ripetere tutte le prove storiche. Il confronto iniziale/finale dei modelli usa lo stesso preprocessing definitivo.

### 4.3 Modelli di regressione e configurazioni

La regressione è un problema di apprendimento supervisionato in cui, a differenza della classificazione, l'output è un valore numerico continuo. Sia x il vettore delle feature trasformate e y il prezzo osservato. I cinque modelli scelti rappresentano tre famiglie: modelli lineari, alberi decisionali ed ensemble di alberi. Il loro confronto consente di valutare se la maggiore flessibilità dei modelli non lineari migliori effettivamente la previsione rispetto a una relazione additiva più semplice.

**Linear Regression.** Il modello assume una funzione della forma ŷ = β₀ + Σⱼ βⱼxⱼ. I coefficienti sono stimati minimizzando la somma dei quadrati dei residui. La linearità riguarda i coefficienti delle feature già trasformate: grazie alle feature quadratiche e alle interazioni, la relazione con le variabili originali non deve essere strettamente lineare. Nel nostro caso rappresenta il riferimento per misurare il beneficio di algoritmi più flessibili.

**Ridge.** La regressione Ridge minimizza la somma dei quadrati degli errori più αΣⱼβⱼ². Con α positivo la penalizzazione riduce l'ampiezza dei coefficienti, contenendo la sensibilità a variabili ridondanti e a categorie poco rappresentate. Un α eccessivo può però produrre underfitting. La scelta di valori distinti per AY e BO riflette la diversa struttura informativa dei due scenari.

**Decision Tree.** L'albero costruisce una successione di partizioni binarie, scegliendo feature e soglie in modo da ridurre l'impurità. Per la regressione con criterio squared_error, ogni foglia predice la media dei target delle osservazioni che vi arrivano. Una maggiore profondità permette di distinguere più combinazioni di caratteristiche, ma aumenta il rischio di adattarsi alle particolarità del training. I parametri max_depth, min_samples_leaf e min_samples_split controllano tale complessità.

**Random Forest.** Il bagging costruisce più alberi utilizzando campioni bootstrap; a ogni suddivisione si considera un sottoinsieme casuale delle feature. La previsione finale è la media delle previsioni degli alberi. La diversificazione riduce la correlazione tra gli errori dei singoli alberi e può contenere la varianza rispetto a un albero isolato. I 50 alberi adottati sono un compromesso sperimentale, non una scelta universalmente ottimale.

**Gradient Boosting.** A differenza della foresta, gli alberi sono aggiunti in sequenza. Con perdita quadratica, ogni nuovo albero apprende approssimativamente i residui della previsione corrente; l'aggiornamento è Fₘ(x)=Fₘ₋₁(x)+νhₘ(x), con ν=0,1. Il numero di alberi, la profondità, il numero minimo di esempi per foglia e il campionamento regolano capacità e costo. I modelli finali AY e BO usano rispettivamente 250 e 150 alberi. La scelta dei parametri deriva dalla fase sperimentale archiviata e non da una ricerca svolta dopo la valutazione finale.

_Tabella 4.2 – Configurazioni iniziali e finali dei regressori._

| Modello | Parametri iniziali | Finali AY | Finali BO |
|---|---|---|---|
| Linear Regression | tolleranza 10⁻⁶ | invariati | invariati |
| Ridge | alpha=1 | alpha=0,01 | alpha=100 |
| Decision Tree | depth=20, leaf=10, split=20 | depth=None, leaf=5, split=10 | depth=10, leaf=20, split=40 |
| Random Forest | 50 alberi, depth=20, leaf=10, split=20, features=0,3, samples=0,8 | 50, None, 5, 10, 0,5, 1 | 50, 15, 10, 20, 0,5, 0,8 |
| Gradient Boosting | 50 alberi, depth=4, leaf=10, split=20, features=0,3, subsample=0,5 | 250, 20, 5, 10, 0,5, 1 | 150, 12, 10, 20, 0,5, 0,5 |

Gradient Boosting usa learning rate 0,1; gli alberi usano random_state=42; Ridge usa lsqr, tolleranza 10⁻⁶ e massimo 10.000 iterazioni. Gli ordini finali sono quelli scelti mediante screening sul training, con alcune prove su due fold e validazione finale su cinque. Non si tratta di una ricerca esaustiva o di una nested cross-validation. Il codice di consegna riproduce le configurazioni congelate, non una nuova selezione.

### 4.4 Addestramento, validazione e confronto dei risultati

La validazione è progettata a livello di veicolo e non di singola riga. Una divisione casuale delle vendite potrebbe mettere lo stesso VIN in training e test, facendo apparire più facile la previsione grazie a informazioni su un veicolo già osservato. I VIN distinti vengono divisi in due insiemi disgiunti, e la cross-validation GroupKFold mantiene questa separazione anche all'interno del training. Il test misura quindi la capacità di generalizzare a VIN non utilizzati nell'addestramento, ma non simula necessariamente una previsione in un periodo futuro.

In ciascuno dei cinque fold si addestra sui quattro blocchi rimanenti e si predice sul blocco escluso. Le previsioni out-of-fold (OOF) vengono ricomposte nell'ordine originario: ciascuna vendita del training dispone di una previsione da un modello che non l'ha osservata durante il fit. Il MAE globale non è un semplice indice di adattamento al training; resta comunque influenzato dalla selezione storica dei parametri sugli stessi fold.

Il MAE rappresenta l'ampiezza media dell'errore in dollari e tratta linearmente gli scostamenti. Il RMSE penalizza maggiormente gli errori grandi perché eleva gli scostamenti al quadrato prima di calcolare la media. R² confronta la somma dei quadrati degli errori con quella di un predittore costante pari alla media del target valutato. Un R² elevato non significa che ogni previsione sia vicina al valore reale; è utile leggerlo insieme a MAE, RMSE e analisi per fascia.

Formule utilizzate: MAE = (1/n) Σᵢ|yᵢ−ŷᵢ|; RMSE = √[(1/n) Σᵢ(yᵢ−ŷᵢ)²]; R² = 1 − Σᵢ(yᵢ−ŷᵢ)² / Σᵢ(yᵢ−ȳ)².

MAE e RMSE sono espressi in dollari. Le previsioni OOF vengono aggregate prima di calcolare le metriche, in modo che la valutazione tenga conto dell’intero insieme delle vendite di training predette fuori dal rispettivo fold.

Le previsioni negative dei regressori lineari e di alcuni Gradient Boosting sono fisicamente incompatibili con i prezzi positivi. Si applica a tutti i regressori il clipping ŷ = max(1, ŷ). Poiché i prezzi osservati sono almeno 1 USD, questa trasformazione non aumenta l'errore assoluto o quadratico. Il valore minimo non garantisce da solo la plausibilità economica. Nella tabella il confronto fra configurazioni iniziali e ottimizzate usa le previsioni originali, prima del clipping.

_Tabella 4.3 – Confronto OOF prima del clipping._

| Scenario | Modello | MAE iniziale | MAE ottimizzato | Negative OOF ottimizzate |
|---|---|---|---|---|
| AY | Linear Regression | 1891.42 | 1891.42 | 11172 |
| AY | Ridge | 1897.77 | 1891.39 | 11169 |
| AY | Decision Tree | 2606.74 | 1679.74 | 0 |
| AY | Random Forest | 2530.06 | 1450.98 | 0 |
| AY | Gradient Boosting | 3453.45 | 1240.64 | 78 |
| BO | Linear Regression | 967.77 | 967.77 | 1636 |
| BO | Ridge | 966.43 | 962.37 | 1575 |
| BO | Decision Tree | 1032.88 | 975.20 | 0 |
| BO | Random Forest | 937.53 | 932.05 | 0 |
| BO | Gradient Boosting | 1229.53 | 903.06 | 4 |

Nella Figura 4.1 confrontiamo l’errore assoluto medio sulle previsioni out-of-fold delle configurazioni iniziali e definitive. I due pannelli distinguono AY (senza MMR) e BO (con MMR), con la stessa scala verticale in dollari. Per ogni algoritmo la barra tratteggiata indica il valore iniziale e quella piena il valore finale con clipping a 1 USD; i colori distinguono i cinque regressori. In AY il miglioramento è particolarmente evidente per Gradient Boosting: il MAE passa da circa 3.453 a 1.241 USD. In BO gli errori di partenza sono più contenuti e i miglioramenti generalmente minori. Il grafico include sia l’effetto della configurazione finale sia quello del clipping; la tabella delle configurazioni originali, prima del clipping, permette invece di leggere separatamente il confronto precedente alla correzione delle previsioni non positive.

![Confronto del MAE OOF dei regressori definitivi](risultati/regressione_oof_mae.png)

_Figura 4.1 – MAE OOF delle configurazioni iniziali e finali (con clipping)._

Gradient Boosting è il migliore per MAE nelle due configurazioni. Il clipping riduce soprattutto gli errori dei regressori lineari in AY; non modifica la graduatoria per MAE. La tabella successiva riporta le valutazioni con clipping e il benchmark MMR non modificato.

_Tabella 4.4 – Metriche OOF e sul test dopo il clipping dei regressori._

| Scenario | Modello | MAE OOF | MAE test | RMSE test | R² test |
|---|---|---|---|---|---|
| AY | Linear Regression | 1852.11 | 1862.99 | 3085.09 | 0.9009 |
| AY | Ridge | 1852.07 | 1862.96 | 3085.11 | 0.9009 |
| AY | Decision Tree | 1679.74 | 1633.01 | 2926.30 | 0.9108 |
| AY | Random Forest | 1450.98 | 1405.31 | 2589.39 | 0.9302 |
| AY | Gradient Boosting | 1240.56 | 1230.19 | 2166.49 | 0.9511 |
| BO | Linear Regression | 965.12 | 964.43 | 1640.62 | 0.9720 |
| BO | Ridge | 959.82 | 959.51 | 1636.73 | 0.9721 |
| BO | Decision Tree | 975.20 | 975.04 | 1663.27 | 0.9712 |
| BO | Random Forest | 932.05 | 930.18 | 1618.42 | 0.9727 |
| BO | Gradient Boosting | 903.06 | 901.06 | 1566.80 | 0.9744 |
| BO | MMR diretto | 1085.96 | 1088.77 | 1848.46 | 0.9644 |

La Figura 4.2 passa dalla validazione sul training al test di 111.769 vendite con VIN distinti da quelli di addestramento. L’altezza di ciascuna barra rappresenta il MAE in USD: valori minori corrispondono a previsioni mediamente più vicine al prezzo effettivo. Nel pannello AY il Gradient Boosting, evidenziato in arancione, presenta il valore minimo di 1.230,19 USD; nel pannello BO lo stesso tipo di algoritmo raggiunge 901,06 USD. Il benchmark grigio MMR diretto ottiene 1.088,77 USD, superiore al Gradient Boosting BO. Il confronto mostra la convenienza predittiva della configurazione assistita, nei limiti della disponibilità temporale del MMR. La consultazione preliminare del test impedisce di considerare questa valutazione completamente indipendente.

![Confronto del MAE sul test](risultati/regressione_test_mae.png)

_Figura 4.2 – MAE sul test nei due scenari predittivi._

### 4.5 Analisi degli errori

Per valutare il comportamento dei modelli non è sufficiente stabilire quale abbia il MAE più basso. Due modelli con lo stesso MAE possono distribuire l'errore in modo molto diverso: uno può essere mediamente stabile ma produrre poche previsioni molto sbagliate, l'altro può avere scostamenti più uniformi. La differenza fra MAE e RMSE rende visibile il peso dei valori estremi.

Si confrontano le fasce di prezzo effettivo per individuare le aree in cui la previsione è più difficile. Questo raggruppamento utilizza un valore noto soltanto dopo la vendita, quindi serve alla diagnosi e non può essere trasformato direttamente in una procedura di selezione del regressore per una vendita futura. Il comportamento dei veicoli costosi va interpretato considerando anche la minore numerosità di questa parte del campione, non come dimostrazione di una particolare causa economica.

Gradient Boosting AY ottiene un MAE di 1.230,19 USD, mentre BO ottiene 901,06 USD. BO riduce il MAE del 26,75% rispetto ad AY e del 17,24% rispetto al MMR diretto. Ridge BO è un'alternativa economica in termini computazionali: il fit definitivo ha richiesto circa 2,08 secondi contro 321,34 del Gradient Boosting BO, nell'ambiente originale; il MAE è 959,51 USD. I tempi dipendono dall'hardware e non sono criteri di equivalenza numerica.

Il RMSE sul test aumenta rispetto alle OOF per tutti i regressori, pur con MAE generalmente stabile. La quota di errore quadratico concentrata nell'1% peggiore del test è 48,08% per GB AY e 46,92% per GB BO. La fascia da 50.000 USD (746 vendite nel test) contribuisce in modo importante all'aumento dell'errore quadratico. In questa fascia il MAE di GB BO è 3.603,06 USD contro 3.443,09 del MMR. L'analisi diagnostica non esclude queste vendite dalle metriche ufficiali e non modifica il modello dopo il test.

La Figura 4.3 scompone il MAE sul test per fasce definite dal prezzo effettivamente osservato. Le due linee arancioni distinguono Gradient Boosting AY e BO mediante tratti e marcatori differenti; la linea grigia indica il MMR diretto. Per le fasce meno costose le differenze tra i metodi sono contenute rispetto alla fascia da 50.000 USD in su, nella quale l’errore AY raggiunge circa 7.096 USD. Nella stessa fascia BO ottiene 3.603,06 USD e MMR 3.443,09 USD: il modello con MMR non è quindi migliore del benchmark in ogni sottogruppo. Le fasce sono definite con il prezzo osservato, perciò questo confronto è uno strumento diagnostico, non una regola operativa per scegliere il regressore prima della vendita.

![MAE sul test per fascia di prezzo: Gradient Boosting e MMR](risultati/regressione_fasce_mae.png)

_Figura 4.3 – MAE sul test per fascia di prezzo osservato._

### 4.6 Interpretazione delle feature

La prestazione predittiva e l'interpretabilità rispondono a domande distinte. I coefficienti dei modelli lineari descrivono il contributo condizionale di una feature nella rappresentazione utilizzata, mentre le importanze degli alberi descrivono quanto le feature contribuiscono alle partizioni. Per le variabili numeriche standardizzate, un coefficiente si riferisce a una variazione di una deviazione standard della feature trasformata, a parità delle altre feature. Questa condizione può essere difficilmente realizzabile per variabili derivate dalla stessa grandezza.

La Mean Decrease in Impurity (MDI) somma le riduzioni di impurità associate alle suddivisioni, pesandole per il numero relativo di osservazioni. Per gli ensemble le importanze sono aggregate tra gli alberi e normalizzate. La somma per blocchi di feature permette di interpretare congiuntamente le colonne della codifica one-hot, ma può riflettere il numero di opportunità di suddivisione disponibili.

La permutation importance fornisce un punto di vista complementare, basato sulla variazione della prestazione su dati di valutazione: si confronta il MAE dopo il rimescolamento di un gruppo di colonne con il MAE originale, mantenendo invariato il modello. Un incremento elevato indica dipendenza predittiva da quel gruppo nella distribuzione esaminata. Le cinque ripetizioni riducono la dipendenza dal singolo rimescolamento; non rendono però i risultati una stima di causalità o di un effetto di intervento.

I coefficienti delle regressioni lineari sono riferiti alle feature trasformate: ad esempio l'età di Linear Regression AY ha coefficiente −6.924,14, la percorrenza logaritmica −681,52 e la condizione +1.134,67. Non rappresentano variazioni in dollari per anno o unità di percorrenza originale; inoltre le feature derivate sono dipendenti. Le variabili categoriche non sono confrontate sommando indiscriminatamente migliaia di coefficienti.

La Figura 4.4 confronta i coefficienti numerici di Linear Regression e Ridge nello scenario senza MMR. Le barre a sinistra dello zero indicano coefficienti negativi, quelle a destra coefficienti positivi; il colore identifica il modello. Il coefficiente dell’età è circa −6.924 USD per unità della feature standardizzata, quello della percorrenza logaritmica è negativo e quello della condizione è positivo. Anche il quadrato dell’età e l’interazione con la condizione partecipano alla funzione predittiva. I coefficienti dei due modelli sono molto simili in AY, coerentemente con la penalizzazione Ridge finale contenuta. Poiché le feature sono trasformate e in parte dipendenti, questi valori non possono essere interpretati direttamente come la variazione di prezzo per un anno aggiuntivo o per una singola unità del contachilometri.

![Coefficienti numerici AY](risultati/interpretazione_numeriche_AY.png)

_Figura 4.4 – Coefficienti numerici dei regressori lineari – AY._

Nella Figura 4.5 sono riportati i coefficienti delle stesse famiglie di caratteristiche nello scenario BO, aggiungendo la valutazione MMR. Quest’ultima ha un coefficiente positivo molto più grande rispetto alle altre variabili rappresentate (circa 9.041 USD nel modello lineare e 9.228 USD in Ridge per unità trasformata). Le grandezze e in alcuni casi i segni dei coefficienti delle altre caratteristiche cambiano rispetto ad AY. Ciò è coerente con la presenza di un predittore già fortemente informativo sul prezzo di mercato. La differenza fra i coefficienti non misura un effetto causale del MMR e non consente di confrontare direttamente i coefficienti con le importanze degli alberi.

![Coefficienti numerici BO](risultati/interpretazione_numeriche_BO.png)

_Figura 4.5 – Coefficienti numerici dei regressori lineari – BO._

Per i modelli ad albero si aggrega la riduzione normalizzata dell'impurità (MDI) per blocco. In AY il blocco numerico raccoglie circa il 51–53% dell'importanza. In Gradient Boosting BO, MMR raccoglie il 74,17% e le numeriche il 23,36%. MDI può privilegiare feature con molte possibili suddivisioni e non misura direttamente l'effetto sul prezzo.

La Figura 4.6 rappresenta l’importanza MDI aggregata per gruppi di feature nei tre modelli basati su alberi senza MMR. Ogni barra orizzontale somma al 100%; i segmenti colorati esprimono le quote della riduzione normalizzata dell’impurità attribuite ai diversi blocchi. Le caratteristiche numeriche occupano circa il 52,5% dell’importanza nell’albero decisionale, il 52,4% nella Random Forest e il 51,0% nel Gradient Boosting. I blocchi relativi alla marca, alla coppia marca-modello e alla carrozzeria rappresentano un’ulteriore parte consistente. Le quote inferiori al 6% restano visibili ma non etichettate. L’indice descrive l’utilizzo delle feature nelle partizioni degli alberi, non un aumento percentuale del prezzo associato a ciascuna caratteristica.

![Importanze MDI AY](risultati/interpretazione_blocchi_mdi_AY.png)

_Figura 4.6 – Importanza MDI aggregata per blocchi – AY._

La Figura 4.7 ripete l’analisi MDI introducendo il MMR. I segmenti grigi mostrano che la valutazione di mercato concentra il 99,2% dell’importanza nell’albero decisionale, il 77,4% nella Random Forest e il 74,2% nel Gradient Boosting. In quest’ultimo le caratteristiche numeriche conservano una quota del 23,4%, molto più alta rispetto all’albero singolo. Le importanze delle categorie commerciali diventano invece marginali. La configurazione BO utilizza un’informazione che sintetizza già numerose caratteristiche rilevanti per il prezzo; il grafico evidenzia questa dipendenza, ma la MDI non costituisce da sola una verifica della correttezza o della disponibilità temporale del MMR.

![Importanze MDI BO](risultati/interpretazione_blocchi_mdi_BO.png)

_Figura 4.7 – Importanza MDI aggregata per blocchi – BO._

La Permutation Importance dei Gradient Boosting misura l'aumento del MAE permutando gruppi di feature su 10.000 vendite del test, con cinque ripetizioni e seme 42. Si permutano insieme le numeriche e, separatamente, marca/modello/allestimento per limitare incoerenze interne.

_Tabella 4.5 – Incremento medio del MAE per gruppo permutato._

| Scenario | Gruppo | Incremento MAE medio (USD) |
|---|---|---|
| AY | Numeriche | 6.892,70 |
| AY | Identità | 4.013,37 |
| AY | Carrozzeria | 1.895,04 |
| AY | Stato | 60,16 |
| BO | Numeriche | 948,63 |
| BO | Identità | 64,02 |
| BO | Carrozzeria | 18,64 |
| BO | Stato | 48,63 |
| BO | MMR | 8.014,76 |

Nella Figura 4.8 analizziamo l’importanza predittiva attraverso la permutazione raggruppata. Il modello Gradient Boosting AY rimane invariato e viene valutato su 10.000 vendite del test, con MAE iniziale sul campione pari a 1.217,79 USD. Il rimescolamento delle colonne di un gruppo interrompe la corrispondenza tra le relative informazioni e la singola automobile. L’asse orizzontale rappresenta l’incremento medio del MAE rispetto alla valutazione originale. Le caratteristiche numeriche (6.892,70 USD) e l’identità del veicolo (4.013,37 USD) sono i blocchi da cui dipendono maggiormente le previsioni; seguono la carrozzeria (1.895,04 USD) e lo Stato geografico (60,16 USD). Le barre nere indicano una deviazione standard degli incrementi sulle cinque permutazioni, non intervalli di confidenza. Un incremento elevato indica maggiore dipendenza predittiva dal gruppo, non l’effetto causale della variabile sul prezzo.

![Permutation Importance AY](risultati/permutazione_importanza_AY.png)

_Figura 4.8 – Permutation Importance raggruppata – AY, senza MMR._

La Figura 4.9 utilizza lo stesso campione e la stessa scala orizzontale, ma considera Gradient Boosting BO, che dispone del MMR. Il MAE prima delle permutazioni è 889,18 USD. Il rimescolamento del MMR produce un incremento medio dell’errore di 8.014,76 USD; la permutazione delle caratteristiche numeriche comporta invece un incremento di 948,63 USD. Gli altri gruppi danno incrementi molto inferiori. Rispetto allo scenario AY si osserva quindi un cambiamento netto nelle informazioni da cui dipende il modello. Tale risultato è coerente con il confronto MDI e rende importante conoscere il momento in cui la valutazione di mercato è stata prodotta. Il metodo può generare combinazioni di feature poco realistiche e non equivale a eliminare un gruppo e addestrare nuovamente il modello.

![Permutation Importance BO](risultati/permutazione_importanza_BO.png)

_Figura 4.9 – Permutation Importance raggruppata – BO, con MMR._

Il confronto AY–BO riflette anche le differenze tra gli iperparametri selezionati separatamente.

### 4.7 Conclusioni sul task di regressione

Il confronto mostra che i modelli basati su alberi, e in particolare Gradient Boosting, sfruttano efficacemente le relazioni non lineari tra le caratteristiche delle auto. Nello scenario AY, il MAE sul test scende a 1.230,19 USD, mentre nello scenario BO raggiunge 901,06 USD. AY rimane lo scenario di riferimento per una stima autonoma, perché il suo funzionamento non dipende dalla disponibilità di una valutazione di mercato. BO offre un vantaggio predittivo nel dataset esaminato, ma tale vantaggio è utilizzabile in pratica solo se il MMR è disponibile prima della vendita.

L’analisi per fasce evidenzia errori più ampi per le automobili costose, e la differenza tra MAE e RMSE sottolinea il peso delle previsioni più lontane dai prezzi effettivi. Le tecniche di interpretazione completano il confronto delle prestazioni: le caratteristiche numeriche e l’identità del veicolo assumono un ruolo centrale senza MMR, mentre la valutazione di mercato domina nello scenario assistito. Questi risultati non dimostrano relazioni causali. Inoltre, la consultazione preliminare del test e la suddivisione non temporale limitano la generalizzabilità del confronto.

## 5. Clustering

### 5.1 Obiettivi e preprocessing

Il clustering è una tecnica di apprendimento non supervisionato: non si assegna a priori una classe ai veicoli e non si usa il prezzo come target. Si ricerca invece una struttura nei dati descritta mediante le somiglianze tra le caratteristiche. L'uso di età, percorrenza e condizioni consente di costruire gruppi interpretabili dal punto di vista fisico e poi di osservare se essi differiscono anche economicamente.

La distanza euclidea è sensibile alle scale di misura. Senza standardizzazione, una differenza di migliaia di unità del contachilometri dominerebbe una differenza di pochi anni o punti di condizione. Si applica quindi z=(x−μ)/σ separatamente alle tre variabili dopo l'imputazione. Qui le statistiche sono calcolate sull'intero dataset, perché l'obiettivo è descrittivo e non una valutazione supervisionata su dati futuri. L'imputazione mediana è robusta agli estremi, ma può creare concentrazioni artificiali nelle distribuzioni.

La Principal Component Analysis (PCA) individua combinazioni lineari ortogonali delle variabili standardizzate. La prima componente massimizza la varianza proiettata; le successive massimizzano la varianza residua con il vincolo di ortogonalità. La quota spiegata è il rapporto fra l'autovalore della componente e la somma degli autovalori. La visualizzazione bidimensionale conserva gran parte della variabilità, ma non tutta: per questo gli algoritmi vengono applicati nello spazio originale standardizzato a tre dimensioni.

In coerenza con le tesine di esempio (studenti, capitolo 4; tennis, §§4.5–4.7), confrontiamo K-Means e DBSCAN mediante standardizzazione, PCA, metodo del gomito e silhouette. La consegna richiede il clustering, ma non prescrive un algoritmo specifico.

Usiamo tutte le 558.799 vendite per il preprocessing descrittivo. Le tre caratteristiche sono età (anno di vendita meno anno del modello), percorrenza e condizione normalizzata. Il prezzo non entra nel clustering. Le 1.387 percorrenze sospette (1 e 999999) sono trattate come mancanti, oltre alle 94 già mancanti. Imputiamo 1.481 percorrenze e 11.794 condizioni mediante mediana; l'età non presenta valori mancanti. Le mediane sono rispettivamente 3 anni, 52.401 unità originali del contachilometri e 3,6. StandardScaler produce media prossima a zero e deviazione standard unitaria. Non assumiamo un'unità di percorrenza non verificata.

### 5.2 Applicazione della PCA

La PCA spiega il 74,877% della varianza con PC1, il 18,082% con PC2 e il 7,041% con PC3. Le prime due componenti conservano il 92,959%; sono usate per visualizzare i gruppi, mentre gli algoritmi operano sulle tre feature standardizzate.

La Figura 5.1 mostra il contributo delle tre componenti principali alla varianza totale delle feature standardizzate. Le barre in verde petrolio indicano la percentuale spiegata da ciascuna componente: 74,88% per PC1, 18,08% per PC2 e 7,04% per PC3. La linea arancione rappresenta invece la varianza cumulata, che raggiunge circa il 92,96% con due componenti e il 100% con tre. La proiezione su PC1 e PC2 è quindi una rappresentazione sintetica molto informativa per visualizzare i gruppi. Non abbiamo tuttavia ridotto il numero di feature per addestrare K-Means e DBSCAN: entrambi utilizzano lo spazio delle tre caratteristiche standardizzate, conservando anche la parte di variabilità non rappresentata nel piano.

![Varianza spiegata dalla PCA](risultati/clustering_pca_varianza.png)

_Figura 5.1 – Varianza spiegata e cumulata delle componenti principali._

### 5.3 Clustering mediante K-Means

#### 5.3.1 Scelta del numero di cluster

K-Means suddivide le osservazioni in k gruppi minimizzando la somma delle distanze quadratiche dai rispettivi centroidi, WCSS = ΣⱼΣₓ∈Cⱼ‖x−μⱼ‖². L'algoritmo alterna l'assegnazione al centroide più vicino e l'aggiornamento dei centroidi mediante la media delle osservazioni assegnate. Poiché il risultato può dipendere dall'inizializzazione, si utilizzano dieci inizializzazioni e un seme fissato per la riproducibilità.

Il WCSS diminuisce necessariamente all'aumentare del numero dei gruppi: il suo valore minimo da solo non determina k. Il metodo del gomito ricerca una zona oltre la quale ulteriori gruppi producono un beneficio decrescente. La silhouette valuta invece la separazione relativa: per una osservazione, a è la distanza media dagli altri punti del proprio gruppo e b la minima distanza media da un altro gruppo; s=(b−a)/max(a,b). Valori prossimi a 1 indicano buona separazione, valori vicini a zero punti di confine, valori negativi possibili assegnazioni problematiche. Il massimo fra i candidati non dimostra l'esistenza di una partizione naturale univoca.

K-Means viene addestrato sul dataset completo con n_init=10 e random_state=42. Si confrontano k da 1 a 6; la silhouette è calcolata sullo stesso campione casuale di 3.000 vendite e non è definita per k=1.

_Tabella 5.1 – Confronto WCSS e silhouette per K-Means._

| k | WCSS | Silhouette |
|---:|---:|---:|
| 1 | 1676397.00 | — |
| 2 | 760580.07 | 0.498520 |
| 3 | 571742.35 | 0.371599 |
| 4 | 456595.91 | 0.393023 |
| 5 | 389582.37 | 0.375195 |
| 6 | 340755.63 | 0.300900 |

La Figura 5.2 mostra come varia il WCSS, ossia la somma delle distanze quadratiche dai centroidi, al crescere del numero di cluster da uno a sei. Il WCSS diminuisce necessariamente quando si permette al modello di utilizzare più centroidi; l’obiettivo non è quindi individuare il valore assoluto minimo, che favorirebbe sempre il numero maggiore di cluster. Il tratto più ripido è quello da k=1 a k=2, con una riduzione del 54,63%, da 1.676.397 a 760.580 circa. Successivamente la discesa è meno pronunciata. La scelta evidenziata in arancione, k=2, rappresenta un possibile compromesso fra compattezza e semplicità della partizione, da confermare attraverso la silhouette.

![Metodo del gomito](risultati/clustering_kmeans_elbow.png)

_Figura 5.2 – Metodo del gomito: WCSS per numero di cluster._

La Figura 5.3 riporta la silhouette media per i valori di k compresi tra 2 e 6, calcolata sullo stesso campione casuale di 3.000 vendite. Il valore per k=1 non è definito, perché manca un gruppo alternativo con cui confrontare le distanze. A differenza del WCSS, per la silhouette valori maggiori indicano una migliore separazione relativa. Il massimo si ottiene con k=2 (0,498520); aumentando il numero di gruppi il punteggio si riduce, pur con una piccola risalita per k=4. Questo risultato conferma la scelta suggerita dal metodo del gomito. Il punteggio rimane inferiore a 1: non tutti i veicoli appartengono a gruppi nettamente separati.

![Silhouette per k](risultati/clustering_kmeans_silhouette.png)

_Figura 5.3 – Silhouette media per numero di cluster._

#### 5.3.2 Profilo dei cluster e interpretazione

Il gomito e il massimo della silhouette (0,498520) indicano k=2 tra i candidati. La riduzione del WCSS da k=1 a k=2 è del 54,63%. I due gruppi sono descritti attraverso le mediane delle caratteristiche osservate, escludendo i mancanti e le percorrenze sospette; il prezzo è utilizzato soltanto a posteriori.

_Tabella 5.2 – Profili dei due cluster K-Means sul dataset completo._

| Cluster | Vendite | Quota (%) | Età mediana | Percorrenza mediana | Condizione mediana | Prezzo mediano (USD) |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 186453 | 33.37 | 9.0 | 119636.0 | 2.5 | 4500.0 |
| 1 | 372346 | 66.63 | 2.0 | 35140.0 | 4.0 | 15400.0 |

La Figura 5.4 mostra una proiezione di 10.000 vendite nel piano delle prime due componenti principali, dopo l’addestramento di K-Means sulle 558.799 vendite. I punti arancioni indicano il cluster 0, relativo a veicoli generalmente più datati, quelli verde petrolio il cluster 1, relativo a veicoli generalmente più recenti; i simboli scuri individuano i centroidi proiettati. Le percentuali in legenda si riferiscono al campione visualizzato, mentre le quote dell’intero dataset sono riportate nella tabella dei profili. La separazione è soprattutto visibile lungo PC1, ma si notano zone vicine al confine e una struttura a bande legata anche alla natura discreta delle feature. La PCA è utilizzata esclusivamente per la rappresentazione bidimensionale dei gruppi.

![K-Means nel piano PCA](risultati/clustering_kmeans_pca.png)

_Figura 5.4 – Visualizzazione dei cluster K-Means nel piano PCA._

Il cluster 0 contiene veicoli più datati, con maggiore percorrenza e condizioni inferiori; il cluster 1 contiene veicoli più recenti e meglio conservati. Il prezzo mediano del secondo è circa 3,42 volte quello del primo, pur non essendo stato utilizzato per formare i gruppi.

### 5.4 Clustering mediante DBSCAN

#### 5.4.1 Metodo e selezione dei parametri

DBSCAN (Density-Based Spatial Clustering of Applications with Noise) costruisce gruppi a partire da regioni sufficientemente dense. Un punto è core se nel suo intorno di raggio eps si trovano almeno min_samples osservazioni, incluso il punto stesso. I punti raggiungibili tramite una catena di punti core possono appartenere allo stesso gruppo; un punto non core vicino a un core può essere un punto di bordo. I punti che non risultano assegnati sono etichettati come rumore.

A differenza di K-Means, DBSCAN non richiede di fissare direttamente il numero di gruppi e può rappresentare forme non sferiche. Tuttavia, se le densità locali sono differenti, un solo valore eps può unire regioni distinte oppure frammentare regioni meno dense. Nel nostro dataset la presenza di variabili discrete e valori imputati può produrre accumuli di punti. Si confrontano pertanto sei coppie di parametri senza introdurre nuovi algoritmi. Il campionamento rende il confronto computazionalmente più sostenibile, ma la struttura del campione non coincide necessariamente con quella del dataset completo.

Per contenere il costo di memoria usiamo un campione casuale senza reinserimento di 10.000 vendite (seme 42). Per min_samples=5 e 10, i candidati eps sono i quantili 90%, 95% e 98% delle distanze al vicino corrispondente, includendo il punto stesso. Non si tratta di una ricerca automatica del gomito. La silhouette esclude il rumore da un sottoinsieme fisso di 3.000 osservazioni.

Per selezionare un raggio di vicinato appropriato per DBSCAN, nella Figura 5.5 abbiamo ordinato in modo crescente le distanze al quinto e al decimo vicino, secondo la convenzione che include il punto stesso. Le due curve distinguono i valori di min_samples pari a 5 e 10. Nella parte finale delle curve la distanza cresce rapidamente, indicando osservazioni in zone meno dense. La linea tratteggiata arancione indica il raggio selezionato, circa 0,291, corrispondente al novantesimo percentile delle distanze con min_samples=10. Il grafico permette di motivare i candidati, ma la selezione definitiva deriva dal confronto delle sei configurazioni e della silhouette senza rumore, non dalla sola ispezione visiva del gomito.

![Distanze ordinate ai vicini](risultati/clustering_dbscan_kdistance.png)

_Figura 5.5 – Distanze ordinate ai vicini per la scelta di epsilon._

_Tabella 5.3 – Confronto delle configurazioni DBSCAN._

| min_samples | eps | Cluster | Rumore (%) | Silhouette senza rumore | Gruppo maggiore (%) |
|---:|---:|---:|---:|---:|---:|
| 5 | 0.239538 | 47 | 7.07 | -0.147208 | 17.95 |
| 5 | 0.294559 | 7 | 3.30 | 0.113838 | 95.82 |
| 5 | 0.443894 | 7 | 1.23 | 0.207147 | 97.67 |
| 10 | 0.290773 | 2 | 6.25 | 0.363393 | 93.37 |
| 10 | 0.387504 | 4 | 2.75 | 0.223746 | 96.47 |
| 10 | 0.576364 | 2 | 1.10 | 0.323797 | 98.45 |

#### 5.4.2 Analisi della partizione ottenuta

Selezioniamo m10_q90 (eps=0,29077280233992026, min_samples=10), che massimizza la silhouette tra le sei prove. La soluzione è fortemente sbilanciata.

_Tabella 5.4 – Profili dei gruppi DBSCAN e del rumore._

| Gruppo | Vendite | Quota (%) | Età mediana | Percorrenza mediana | Condizione mediana | Prezzo mediano (USD) |
|---:|---:|---:|---:|---:|---:|---:|
| -1 | 625 | 6.25 | 11.0 | 161899.5 | 2.7 | 2800.0 |
| 0 | 9337 | 93.37 | 3.0 | 48415.0 | 3.6 | 12800.0 |
| 1 | 38 | 0.38 | 1.0 | 27051.0 | 1.0 | 8250.0 |

Nella Figura 5.6 i punti sono rappresentati nel piano PCA e colorati in base alle etichette assegnate da DBSCAN alle 10.000 vendite del campione. Il cluster arancione comprende il 93,37% delle osservazioni, il piccolo gruppo verde petrolio soltanto lo 0,38%, mentre i punti grigi indicano il rumore (6,25%). Il gruppo principale occupa gran parte della regione densa e i punti non assegnati compaiono anche nelle aree meno dense. Questa soluzione è molto più sbilanciata rispetto a K-Means e non fornisce due macrosegmenti di dimensioni comparabili. Il rumore non è sinonimo di dati errati: identifica soltanto punti che, con il raggio e la soglia adottati, non sono assegnati a una regione densa.

![DBSCAN nel piano PCA](risultati/clustering_dbscan_pca.png)

_Figura 5.6 – Visualizzazione dei cluster DBSCAN nel piano PCA._

Il cluster 0 comprende il 93,37% del campione; il cluster 1 comprende 38 vendite di veicoli relativamente recenti ma con condizioni mediane pari a 1. Il rumore (-1) comprende 625 vendite, tipicamente più datate e con percorrenza elevata. Il rumore non è necessariamente un errore nei dati.

### 5.5 Confronto dei risultati e conclusioni

Il confronto delle silhouette richiede attenzione: K-Means assegna ogni punto a un cluster, mentre DBSCAN può escludere osservazioni come rumore. Per evitare un confronto tra insiemi differenti si calcola anche la silhouette dei due algoritmi sulle stesse 2.794 osservazioni non rumorose. I gruppi non vengono riaddestrati su questo sottoinsieme: si confrontano le etichette già ottenute. Il risultato deve essere interpretato insieme alle numerosità e ai profili dei gruppi, poiché una metrica interna non misura direttamente l'utilità di una segmentazione per una decisione commerciale.

_Tabella 5.5 – Confronto della silhouette di K-Means e DBSCAN._

| Algoritmo | Silhouette sul campione di valutazione | Numero valutato | Silhouette sulle stesse osservazioni non rumorose |
|---|---:|---:|---:|
| K-Means | 0,513365 | 3000 | 0,520138 |
| DBSCAN | 0,363393 | 2794 | 0,363393 |

Il sottoinsieme comune contiene 2.794 vendite. K-Means è preferito per la maggiore silhouette e la segmentazione più interpretabile; il suo fit riguarda l'intero dataset, quello DBSCAN soltanto il campione, per cui il confronto non dimostra superiorità universale. La segmentazione risponde all'obiettivo descrittivo con due macrogruppi, senza implicare l'esistenza di due categorie naturali nettamente separate.

## 6. Analisi delle serie temporali e forecasting

### 6.1 Introduzione e descrizione della serie

Per studiare l’andamento dei prezzi nel tempo abbiamo utilizzato la serie mensile FRED `CUUR0000SETA02`, un indice dei prezzi al consumo di auto e camion usati negli Stati Uniti. Il dataset _Vehicle Sales Data_ descrive il prezzo in USD di ciascuna vendita. La serie FRED permette di osservare come cambia, mese dopo mese, il livello dei prezzi dell’intera categoria.

Il periodo osservato va da dicembre 1952 a ottobre 2026. La verifica delle date ha confermato che sono presenti tutti gli 887 mesi del periodo. Il valore dell’indice è disponibile per 881 mesi. I sei valori mancanti si concentrano nel 1968.

### 6.2 Analisi preliminare: andamento di lungo periodo

Una serie temporale è una successione di osservazioni ordinate nel tempo; l'ordine è parte integrante dell'informazione. Il valore di un mese può dipendere dai mesi precedenti, per cui una suddivisione casuale analoga a quella della regressione sui veicoli non è appropriata. Qui si considera un indice mensile aggregato e si mantiene la distanza temporale costante. Le lacune del 1968 non sono mesi assenti dal calendario, ma mesi presenti con valore non osservato.

Il confronto con dicembre 1952 è una trasformazione relativa al primo valore della serie, distinta dalla base ufficiale dell'indice. Permette di leggere la crescita cumulata, mentre la variazione su dodici mesi confronta periodi omologhi dell'anno. Entrambe sono trasformazioni descrittive; per stimare ARIMA e SARIMA si utilizzano invece i livelli originali dell'indice.

Per rendere intuitiva la lettura del grafico abbiamo preso dicembre 1952 come punto di partenza. Per ogni mese abbiamo diviso il valore dell’indice per quello iniziale, sottratto 1 e moltiplicato il risultato per 100. In questo modo dicembre 1952 corrisponde allo 0% e un valore di +100% indica che i prezzi sono raddoppiati rispetto a quel mese. Indicando con Iₜ l’indice al mese t e con I₀ il valore di dicembre 1952, la trasformazione è Vₜ = 100 × (Iₜ / I₀ − 1).

La Figura 6.1 mostra l’evoluzione percentuale cumulata dell’indice CPI di auto e camion usati rispetto a dicembre 1952. L’asse verticale non riporta il prezzo in dollari di un veicolo: esprime la variazione del livello dell’indice rispetto al mese iniziale. La crescita di lungo periodo è accompagnata da fasi di stabilità, diminuzione e forte rialzo, particolarmente visibili nei primi anni 2020. A ottobre 2026 la variazione è circa +537%, pari a un livello dell’indice di circa 6,4 volte il valore iniziale. Le interruzioni nel 1968 indicano valori non disponibili, non variazioni nulle. Il grafico giustifica l’uso di una metodologia che tenga conto dell’ordine temporale delle osservazioni.

![Variazione percentuale dei prezzi di auto e camion usati negli Stati Uniti rispetto a dicembre 1952](risultati/serie_prezzi_fred.png)

_Figura 6.1 – Variazione cumulata del CPI rispetto a dicembre 1952 (FRED/BLS)._

A ottobre 2026 l’indice è circa **6,4 volte quello di dicembre 1952**, con un aumento complessivo del **537%**. L’aumento non è stato uniforme. Il grafico mostra una forte crescita nei primi anni 2020, seguita da una diminuzione rispetto al picco.

### 6.3 Analisi delle variazioni su base annua

Per individuare i periodi di maggiore aumento e diminuzione dei prezzi su base annua, abbiamo confrontato il valore dell’indice di ciascun mese con quello dello stesso mese dell’anno precedente. L’indicatore utilizzato è 100 × (Iₜ / Iₜ₋₁₂ − 1): un valore positivo indica un aumento rispetto allo stesso mese dell’anno precedente, mentre un valore negativo indica una diminuzione. Diversamente dalla variazione cumulata, questa misura non mantiene fisso il riferimento iniziale, ma lo aggiorna ogni mese. I primi 12 mesi non hanno un termine di confronto nella serie. Ciascuno dei sei valori mancanti del 1968 impedisce inoltre due confronti: quello relativo al mese stesso e quello relativo allo stesso mese del 1969. Abbiamo così ottenuto **863 confronti annuali validi**.

L’aumento più forte si è verificato tra **giugno 2020 e giugno 2021**, quando i prezzi di auto e camion usati negli Stati Uniti sono cresciuti del **45,24%**. In un solo anno il livello dei prezzi è quindi aumentato di quasi la metà. Il calo più forte si è registrato tra **aprile 1953 e aprile 1954**, con una diminuzione del **18,77%**.

### 6.4 Diagnostica e preparazione della serie

L'analisi definitiva riprende la metodologia dei due esempi del Progetto 1 (`Classificazione_clustering_timeSeries.pdf` e `DescAnalysis_Class_Cluster_Forec.pdf`, capitolo 5 per il secondo), che confrontano modelli ARIMA e SARIMAX e valutano gli errori di previsione. Qui si usa SARIMA senza regressori esogeni, con periodicità mensile pari a 12. La serie è mantenuta nella versione già acquisita, senza aggiornarla.

#### 6.4.1 Decomposizione, stazionarietà e autocorrelazioni

La decomposizione additiva rappresenta la serie come yₜ=Tₜ+Sₜ+Rₜ, con trend, componente stagionale e residuo. STL utilizza regressioni locali per stimare tali componenti; l'opzione robusta limita l'influenza di osservazioni eccezionali. Con periodo 12 si ricercano oscillazioni ricorrenti all'interno dell'anno. La componente residua non equivale automaticamente agli errori di previsione di un modello ARIMA.

Secondo la metodologia presentata nelle Parti 3 e 5 del corso, la stazionarietà debole richiede media e varianza costanti e autocovarianza dipendente dal ritardo, non dall'istante. Il test Augmented Dickey-Fuller considera l'ipotesi nulla di radice unitaria. Una mancata reiezione non dimostra che la radice unitaria sia presente; la reiezione, a sua volta, non dimostra tutte le proprietà di stazionarietà. La differenza Δyₜ=yₜ−yₜ₋₁ è utilizzata per ridurre la persistenza dei livelli. L'ADF è calcolato sul solo training, con intercetta e selezione del numero di ritardi tramite AIC.

La funzione di autocorrelazione ACF misura la relazione fra la serie e la sua versione ritardata. La PACF misura l'associazione lineare a un dato ritardo dopo aver controllato i ritardi intermedi. Questi strumenti orientano la scelta di ordini autoregressivi e a media mobile; non identificano necessariamente in modo univoco un modello. La presenza di dipendenze a 12 e 24 mesi motiva l'esame della stagionalità annuale.

Il training va da dicembre 1952 a ottobre 2024 (863 mesi, 857 valori osservati); il test da novembre 2024 a ottobre 2026 (24 mesi, tutti osservati). Solo per STL, ADF, ACF e PACF si interpolano linearmente i sei mesi mancanti del 1968 all'interno del training, lasciando intatto il CSV originale. La decomposizione STL additiva robusta con periodo 12 evidenzia un trend di lungo periodo, oscillazioni stagionali e una maggiore variabilità dopo il 2020.

La Figura 6.2 riporta i quattro pannelli della decomposizione STL sul training: serie utilizzata per la diagnostica, trend, stagionalità e residuo. Il trend evidenzia l’evoluzione di lungo periodo e il forte cambiamento dei livelli nei primi anni 2020. Il pannello stagionale mostra oscillazioni ricorrenti all’interno dell’anno, con ampiezza non costante nel tempo. Nei residui si nota un aumento della variabilità in corrispondenza del periodo recente. Il periodo adottato è pari a 12 mesi, coerente con la frequenza mensile. Questi risultati suggeriscono di considerare una componente stagionale nella modellazione, ma non dimostrano da soli che il residuo della serie sia rumore bianco. I sei valori mancanti sono interpolati esclusivamente per questa diagnostica e per le altre analisi preliminari del training.

![Decomposizione STL del training](risultati/fred_stl.png)

_Figura 6.2 – Decomposizione STL del training._

Il test ADF con intercetta e selezione dei ritardi tramite AIC verifica l'ipotesi nulla di radice unitaria. Al livello del 5% non si rifiuta l'ipotesi sui livelli, mentre la si rifiuta sulle prime differenze.

_Tabella 6.1 – Test ADF sui livelli e sulle prime differenze._

| Serie | Statistica ADF | p-value | Ritardi | Osservazioni effettive |
|---|---:|---:|---:|---:|
| Livelli | -0,565060 | 0,878683 | 21 | 841 |
| Prima differenza | -5,431859 | 0,000002903 | 21 | 840 |

Nella Figura 6.3 il pannello superiore rappresenta i livelli dell’indice, mentre il pannello inferiore riporta la differenza tra ciascun mese e quello precedente, espressa in punti dell’indice. Nei livelli si osserva un andamento persistente, mentre le differenze oscillano maggiormente attorno a zero. I p-value ADF riportati nei titoli sono rispettivamente circa 0,879 e 2,9 × 10⁻⁶. Al livello del 5% non rifiutiamo la presenza di radice unitaria nei livelli, mentre la rifiutiamo dopo la prima differenziazione. Ciò motiva la scelta d=1 nei modelli successivi. La maggiore ampiezza delle oscillazioni dopo il 2020 rimane tuttavia evidente: l’esito ADF non garantisce la costanza della varianza.

![Livelli e prima differenza](risultati/fred_differenziazione.png)

_Figura 6.3 – Livelli e prima differenza mensile del training._

La prima differenziazione motiva d=1; non garantisce però la costanza della varianza. Le ACF e PACF delle differenze mostrano dipendenze ai primi ritardi e picchi dell'ACF a 12 e 24 mesi, motivando il confronto con una componente stagionale.

La Figura 6.4 rappresenta ACF e PACF calcolate sulle differenze mensili del training. L’asse orizzontale indica il ritardo espresso in mesi e l’asse verticale il coefficiente di autocorrelazione. Le fasce colorate indicano gli intervalli di confidenza riportati nei grafici. La forte autocorrelazione al primo ritardo e i picchi ai ritardi 12 e 24 nell’ACF indicano dipendenza a breve termine e possibili relazioni annuali. La PACF permette di osservare le associazioni ai singoli ritardi al netto di quelli intermedi, con contributi evidenti nei primi ritardi. Questi elementi orientano il confronto degli ordini autoregressivi e dei termini stagionali, senza determinare automaticamente una sola specificazione corretta.

![ACF e PACF delle differenze mensili](risultati/fred_acf_pacf.png)

_Figura 6.4 – ACF e PACF delle differenze mensili._

### 6.5 Modelli ARIMA e SARIMA

#### 6.5.1 Selezione delle specificazioni e diagnostica dei residui

ARIMA(p,d,q) combina una parte autoregressiva (AR), una differenziazione di ordine d e una parte a media mobile (MA). Indicando con B l'operatore di ritardo, la forma sintetica senza deriva è φ(B)(1−B)ᵈyₜ=θ(B)εₜ. I parametri p e q specificano rispettivamente l'ordine dei termini autoregressivi e delle innovazioni passate. La scelta d=1 è motivata dal comportamento dell'ADF.

SARIMA(p,d,q)(P,D,Q)ₛ estende il modello tramite fattori autoregressivi e a media mobile ai ritardi stagionali e un eventuale differenziamento stagionale. Con s=12, P=1 rappresenta un termine autoregressivo stagionale e Q=1 una componente delle innovazioni al ritardo annuale. Le prove mantengono D=0: non si introduce una differenziazione stagionale ulteriore rispetto a quella ordinaria. Non si aggiungono regressori esogeni; si usa quindi SARIMA come caso particolare della famiglia SARIMAX.

L'AIC è definito come 2k−2 ln(L), dove k è il numero di parametri e L la verosimiglianza massimizzata. Il BIC sostituisce la penalizzazione 2k con k ln(n). Valori inferiori indicano un compromesso preferibile tra aderenza ai dati e complessità tra modelli stimati sulla stessa serie. La selezione AIC non sostituisce la verifica dei residui né la valutazione su dati successivi.

Il test di Ljung-Box valuta congiuntamente le autocorrelazioni fino a un ritardo h. La statistica Q=n(n+2)Σₖρ̂ₖ²/(n−k) è confrontata con una distribuzione chi-quadrato approssimata, con correzione per i parametri AR e MA stimati. Se il p-value è inferiore al livello di significatività, si rifiuta l'assenza di autocorrelazione congiunta. Un modello con AIC inferiore può comunque lasciare struttura nei residui: il nostro confronto evidenzia proprio questo limite.

Si stimano quattro ARIMA senza deriva e tre estensioni stagionali del migliore ARIMA, mantenendo D=0. I sei valori mancanti rimangono nelle posizioni originali e sono gestiti dalla formulazione in spazio di stato. Tutti i sette fit convergono. La scelta avviene mediante il minimo AIC entro ciascuna famiglia, esclusivamente sul training.

_Tabella 6.2 – Confronto AIC e BIC dei modelli ARIMA e SARIMA._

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

_Tabella 6.3 – Test di Ljung-Box sui residui._

| Modello | Ritardo | Q Ljung-Box | p-value |
|---|---:|---:|---:|
| ARIMA(3, 1, 0) | 12 | 76.106 | 9.55268e-13 |
| ARIMA(3, 1, 0) | 24 | 147.287 | 5.74804e-21 |
| SARIMA(3, 1, 0)x(1, 0, 1, 12) | 12 | 52.447 | 4.76572e-09 |
| SARIMA(3, 1, 0)x(1, 0, 1, 12) | 24 | 79.568 | 2.20746e-09 |

La Figura 6.5 confronta le innovazioni standardizzate e la loro funzione di autocorrelazione per ARIMA e SARIMA, nel tratto continuo dicembre 1969–ottobre 2024. I pannelli di sinistra mostrano l’evoluzione degli errori nel tempo, mentre quelli di destra misurano la correlazione tra gli errori a ritardi diversi. Dopo il 2020 si notano innovazioni molto più ampie rispetto a diversi periodi precedenti. L’introduzione della componente stagionale riduce alcune autocorrelazioni, in particolare ai ritardi annuali, ma non le elimina. I test di Ljung-Box confermano che l’ipotesi nulla di assenza di autocorrelazione congiunta viene rifiutata. Pertanto, nonostante il migliore AIC di SARIMA, la diagnostica indica una struttura residua e impone cautela nell’interpretazione della previsione.

![Innovazioni standardizzate e ACF dei residui](risultati/fred_residui_modelli.png)

_Figura 6.5 – Innovazioni standardizzate e autocorrelazioni residue._

La componente stagionale attenua le autocorrelazioni ai ritardi 12 e 24, ma tutti i test rifiutano l'ipotesi nulla di assenza di autocorrelazione al 5%. La dinamica residua e la variabilità elevata dopo il 2020 limitano l'adeguatezza dei modelli e l'affidabilità degli intervalli di previsione. Non si procede a ulteriore tuning.

### 6.6 Valutazione delle previsioni sul test

La valutazione temporale usa un'origine fissa: tutti i valori di test vengono previsti a partire dall'ultimo mese del training, ottobre 2024. Ciò distingue l'esperimento da un aggiornamento mensile a un passo, che beneficerebbe di osservazioni reali aggiuntive durante il test. Il benchmark naïve mantiene costante l'ultimo livello osservato, senza stimare parametri.

Oltre a MAE e RMSE, misurati in punti dell'indice, si usa MAPE = (100/n) Σᵢ |(yᵢ−ŷᵢ)/yᵢ|. La misura percentuale facilita la lettura dell'errore relativo ai livelli osservati; sarebbe problematica per valori nulli o molto prossimi a zero. Il confronto sullo stesso periodo e alla stessa origine rende le tre strategie confrontabili entro il disegno sperimentale adottato.

I modelli selezionati e il benchmark naïve (178,744 punti indice) prevedono tutti i 24 mesi del test a origine fissa, senza aggiornamenti con i valori osservati nel test. MAE e RMSE sono espressi in punti indice, MAPE in percentuale.

_Tabella 6.4 – Metriche di previsione sul test temporale._

| Modello | MAE | RMSE | MAPE |
|---|---:|---:|---:|
| Naive | 4.604083 | 5.381695 | 2.493578% |
| ARIMA | 3.776326 | 4.573389 | 2.047293% |
| SARIMA | 3.122354 | 3.498420 | 1.703603% |

La Figura 6.6 mette a confronto i valori effettivamente osservati durante i 24 mesi del test con le previsioni naïve, ARIMA e SARIMA, tutte ottenute a partire da ottobre 2024. La linea verticale tratteggiata indica il confine temporale e le diverse linee distinguono i modelli. Il benchmark naïve rimane costante all’ultimo valore noto, mentre ARIMA riproduce un andamento sostanzialmente stabile. SARIMA rappresenta maggiormente le oscillazioni, pur non raggiungendo il picco del 2025 e non riproducendo completamente il calo iniziale del 2026. La maggiore vicinanza complessiva ai valori osservati è confermata dal MAE, pari a 3,12 punti indice contro 3,78 di ARIMA e 4,60 del naïve. Gli errori sono espressi in punti indice, non in dollari; le previsioni non vengono aggiornate con le osservazioni del test.

![Confronto delle previsioni sul test](risultati/fred_forecast_test.png)

_Figura 6.6 – Confronto delle previsioni sul periodo di test._

SARIMA ottiene il MAE più basso, con una riduzione del 32,18% rispetto al naïve e del 17,32% rispetto ad ARIMA; il RMSE diminuisce del 34,99% rispetto al naïve. La componente stagionale riproduce meglio le oscillazioni, pur sottostimando il picco estivo del 2025 e sovrastimando alcuni mesi iniziali del 2026. Il test era già stato consultato nell'esperimento preliminare e viene ora utilizzato anche per scegliere il modello della proiezione; non costituisce una validazione indipendente del vincitore.

### 6.7 Proiezione illustrativa a dodici mesi

Una volta scelto il modello con il miglior risultato sul periodo di valutazione, si ristima la medesima specificazione su tutte le osservazioni disponibili. Il risultato non è un nuovo test: si tratta di una previsione per mesi successivi al termine dello snapshot. Gli intervalli nominali al 95% riflettono l'incertezza di previsione secondo le ipotesi del modello. La loro ampiezza dipende dall'orizzonte e dalla propagazione delle innovazioni. Non vanno interpretati come una garanzia che tutti i valori futuri cadano entro i limiti, soprattutto alla luce delle autocorrelazioni residue significative.

SARIMA viene ristimato una sola volta sull'intera serie (887 mesi, 881 osservati), mantenendo gli ordini selezionati. La proiezione da novembre 2026 a ottobre 2027 è riferita all'ultimo dato del dataset (180,768 a ottobre 2026), non a dati aggiornati successivamente.

_Tabella 6.5 – Proiezione mensile e intervalli nominali di previsione._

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

La Figura 6.7 mostra la proiezione dei successivi dodici mesi mediante SARIMA ristimato sull’intero snapshot. La linea continua scura rappresenta i valori storici più recenti, la linea tratteggiata verde petrolio la previsione puntuale e la fascia colorata gli intervalli nominali di previsione al 95%. La linea verticale delimita l’ultimo mese osservato, ottobre 2026. La previsione raggiunge il minimo a febbraio 2027 (174,139 punti indice) e il massimo a luglio (181,729); termina a ottobre 2027 a 178,443 punti, circa l’1,29% sotto ottobre 2026. La fascia tende ad ampliarsi al crescere dell’orizzonte, rendendo visibile l’incertezza del modello. Gli intervalli non costituiscono una garanzia di copertura, soprattutto alla luce delle autocorrelazioni residue significative. La proiezione non descrive il prezzo futuro in dollari di una singola automobile e non utilizza osservazioni successive allo snapshot.

![Proiezione SARIMA e intervalli di previsione](risultati/fred_forecast_futuro.png)

_Figura 6.7 – Proiezione SARIMA a dodici mesi e intervalli nominali al 95%._

## 7. Conclusioni e limitazioni

Il progetto mostra che le caratteristiche dei veicoli consentono una previsione del prezzo utile, con Gradient Boosting AY quale migliore regressore autonomo tra quelli confrontati. Il MMR migliora la previsione se disponibile prima della vendita; BO è pertanto un risultato condizionale. Gli errori estremi e la non indipendenza completa del test sono limiti da considerare. K-Means individua due macrosegmenti differenziati per età, percorrenza, condizioni e prezzo, con maggiore separazione rispetto al DBSCAN provato. Nella serie mensile FRED, SARIMA migliora la previsione rispetto al benchmark costante e ad ARIMA, ma l'autocorrelazione residua impedisce di considerare gli intervalli come una garanzia.

La verifica finale della versione consolidata ha confermato sul dataset reale l’identità delle quattro matrici sparse CSR e dell’ordine delle feature, le previsioni OOF definitive e le previsioni dei dieci regressori sul test; non ha richiesto nuovi fit. I riepiloghi iniziali OOF sono stati recuperati dallo storico. Le altre 17 operazioni di analisi, preparazione, clustering e forecasting sono state rieseguite con esito positivo. La procedura indipendente dal backup è disponibile nel codice, ma non è stata rieseguita integralmente sul dataset reale dopo la semplificazione.

Il confronto è circoscritto alle sette specificazioni e a un solo periodo di test: la superiorità di SARIMA vale per i modelli e il periodo esaminati. La proiezione è condizionata alla storia osservata e alle ipotesi del modello.

Le tre analisi rispondono a domande complementari: stima del prezzo individuale, descrizione dei segmenti di mercato e previsione dell'indice aggregato. I risultati descrivono i dataset e i periodi esaminati, non una validità universale dei modelli.

## 8. Bibliografia e riproducibilità

### 8.1 Fonti dei dati e riferimenti

- Vehicle Sales Data, archivio `archive.zip`, file `car_prices.csv` (snapshot utilizzato nel progetto).
- FRED/BLS, [CPI Used Cars and Trucks, CUUR0000SETA02](https://fred.stlouisfed.org/series/CUUR0000SETA02), snapshot fino a ottobre 2026.
- Manheim, [Manheim Market Report](https://site.manheim.com/tutorials/manheim-market-report-help).
- Materiale del corso Data Science UNIVPM, Parti 1–8 sulle serie temporali; consegna del Progetto 1; tesine `Classificazione_clustering_timeSeries.pdf` e `DescAnalysis_Class_Cluster_Forec.pdf`.
### 8.2 Riproducibilità e organizzazione dei risultati

La relazione presenta la versione consolidata degli esperimenti (branch progetto1-consegna, commit 7a5de5b). Le prove intermedie di sviluppo e i dettagli della selezione degli iperparametri sono conservati nel branch `progetto1-versione-integrale` (commit `224faad`); non sono nuove analisi della versione di consegna. I risultati qui riportati provengono dalle esecuzioni effettive della versione integrale. La pipeline consolidata conserva le configurazioni iniziali e finali per riprodurre i confronti.

Tutti i grafici della relazione sono elaborazioni sui dataset utilizzati nel progetto, salvo l’indicazione della fonte dell’indice FRED. La revisione grafica dell’11 dicembre 2026 ha introdotto titoli esplicativi, indicazioni sui campioni, colori coerenti, unità di misura e annotazioni sui risultati. Tutte le 36 figure sono state rigenerate; i 20 CSV originali sono rimasti invariati, senza nuovi addestramenti dei regressori. Il confronto delle metriche di K-Means ammette soltanto differenze numeriche entro la tolleranza esplicita dell’installatore.

Per eseguire il codice e consultare le tabelle complete, utilizzare `DOCUMENTAZIONE.md` e `README.md`.

# Football Transfer Network Analysis

Università Politecnica delle Marche — Facoltà di Ingegneria — Dipartimento di Ingegneria dell’Informazione

**Progetto 2 – Data Science**

Analisi strutturale e comparativa dei trasferimenti calcistici (2005–2024) tramite NetworkX

Docenti: Prof. Domenico Ursino; Dott. Michele Marchetti

Componenti del gruppo: ______________________________

Anno accademico: __________________

## Indice (pagine della versione PDF)

- 1. Introduzione — p. 5
  - 1.1 Obiettivi e domande di ricerca — p. 5
  - 1.2 Strumenti e organizzazione del lavoro — p. 5
- 2. Dataset e preparazione dei dati — p. 6
  - 2.1 Qualità delle variabili — p. 6
  - 2.2 Preprocessing e identificazione delle società — p. 7
  - 2.3 Analisi esplorativa dei trasferimenti — p. 7
- 3. Costruzione della rete — p. 9
  - 3.1 Implementazione e verifica — p. 9
- 4. Proprietà strutturali della rete — p. 10
  - 4.1 Dimensione e densità — p. 10
  - 4.2 Grado e intensità dei trasferimenti — p. 10
  - 4.3 Distribuzione dei pesi — p. 12
  - 4.4 Componenti connesse e distanze — p. 12
  - 4.5 Reciprocità e clustering — p. 13
- 5. Misure di centralità — p. 14
  - 5.1 Impostazione metodologica — p. 14
  - 5.2 Centralità di grado e strength — p. 14
  - 5.3 Closeness centrality — p. 15
  - 5.4 Betweenness centrality — p. 16
  - 5.5 Eigenvector centrality — p. 16
  - 5.6 PageRank — p. 16
  - 5.7 Confronto delle graduatorie — p. 19
  - 5.8 Sintesi dei profili di centralità — p. 20
- 6. Strutture locali e comunità — p. 20
  - 6.1 Censimento delle triadi — p. 20
  - 6.2 K-core — p. 22
  - 6.3 Clique — p. 22
  - 6.4 Community detection mediante Louvain — p. 23
  - 6.5 Collegamento con le centralità — p. 26
- 7. Ego network — p. 27
  - 7.1 Definizione e metodologia — p. 27
  - 7.2 Juventus — p. 27
  - 7.3 Real Madrid — p. 28
  - 7.4 Manchester City — p. 29
  - 7.5 Confronto delle tre reti locali — p. 30
- 8. Analisi comparativa della rete — p. 31
  - 8.1 Confronto delle reti quinquennali — p. 31
  - 8.2 Evoluzione del PageRank — p. 32
  - 8.3 Sensibilità ai prestiti — p. 33
- 9. Conclusioni e limiti — p. 35
  - 9.1 Discussione dei risultati — p. 35
  - 9.2 Limitazioni metodologiche — p. 35
  - 9.3 Riproducibilità e revisione finale — p. 35
- Riferimenti bibliografici — p. 36

## Elenco delle figure

- Figura 2.1 – Numero di trasferimenti validi per anno. — p. 8
- Figura 2.2 – Distribuzione delle categorie ricavate dal campo fee. — p. 8
- Figura 4.1 – Distribuzione dei gradi entranti e uscenti. — p. 11
- Figura 4.2 – Frequenze dei pesi degli archi, asse verticale logaritmico. — p. 12
- Figura 4.3 – Dimensioni delle componenti fortemente connesse, asse verticale logaritmico. — p. 13
- Figura 5.1 – Prime dieci società per closeness nelle due direzioni. — p. 15
- Figura 5.2 – Graduatorie di betweenness, eigenvector e PageRank pesato; le scale sono specifiche per ciascuna metrica. — p. 18
- Figura 5.3 – Matrice di correlazione di Spearman sui nodi comuni. — p. 19
- Figura 6.1 – Frequenze delle 13 configurazioni debolmente connesse. — p. 21
- Figura 6.2 – Distribuzione del core number. — p. 22
- Figura 6.3 – Dimensione delle 14 comunità; il paese indicato è quello più rappresentato, non necessariamente maggioritario. — p. 25
- Figura 6.4 – Visualizzazione aggregata delle comunità e dei 25 archi intercomunitari selezionati per peso. L’assenza di un arco nel grafico non implica assenza di trasferimenti. — p. 26
- Figura 7.1 – Juventus e i 12 partner principali. — p. 28
- Figura 7.2 – Real Madrid e i 12 partner principali. — p. 29
- Figura 7.3 – Manchester City e i 12 partner principali. — p. 30
- Figura 8.1 – Indicatori strutturali nei quattro quinquenni. — p. 32
- Figura 8.2 – Posizione relativa dei tre club. — p. 33
- Figura 8.3 – Sensibilità degli indicatori all’esclusione dei prestiti identificati. — p. 34

## 1. Introduzione
La Social Network Analysis (SNA) studia le relazioni tra entità attraverso gli strumenti della teoria dei grafi. Nel mercato calcistico, il trasferimento di un calciatore stabilisce una relazione direzionale tra la società di provenienza e quella di destinazione. L'aggregazione di queste relazioni permette di studiare il mercato non soltanto attraverso le singole operazioni, ma anche attraverso la struttura complessiva delle connessioni tra società.

### 1.1 Obiettivi e domande di ricerca

Una singola operazione di mercato contiene informazioni sul giocatore e sulle società coinvolte; quando si osservano più stagioni, tuttavia, l'insieme dei trasferimenti rivela relazioni che non emergono dalla lettura delle singole transazioni. Si può distinguere, per esempio, una società che opera con molti interlocutori da una che ripete frequentemente gli scambi con pochi partner. Per questa ragione la rete costituisce una rappresentazione complementare alle consuete statistiche di mercato. L'unità dell'analisi non è il calciatore, ma il club e il suo insieme di relazioni.

L'obiettivo del progetto è individuare le società maggiormente centrali, distinguere l'ampiezza delle loro relazioni dall'intensità dei trasferimenti e studiare le strutture e le comunità della rete. L'analisi è stata realizzata in Python mediante NetworkX, utilizzando una sola tipologia di nodi e una sola tipologia di archi.

La prima domanda riguarda la struttura del mercato rappresentato: quanto è fitta la rete e in quale misura i club risultano reciprocamente raggiungibili? La seconda riguarda la centralità: gli stessi club occupano posizioni rilevanti se si considera il numero dei partner, la distanza, l'intermediazione o l'intensità dei movimenti? La terza riguarda l'organizzazione locale e globale: esistono nuclei coesi e comunità che riflettono, almeno in parte, le appartenenze ai campionati? Infine, si studia se tali caratteristiche varino tra periodi quinquennali e quando si escludono i prestiti identificati. Le tre ego network consentono di ricondurre le misure globali a casi concreti.

### 1.2 Strumenti e organizzazione del lavoro

NetworkX fornisce strutture dati e algoritmi per la rappresentazione di grafi orientati e pesati, il calcolo di cammini, componenti, centralità e partizioni. Pandas è utilizzato per verificare e aggregare le osservazioni e per organizzare i risultati in tabelle; Matplotlib produce le rappresentazioni grafiche. Il progetto segue la consegna del corso, che richiede una descrizione del dataset e analisi di rete motivate dagli obiettivi scelti. Le metodologie delle lezioni, in particolare la Parte IX, guidano l'interpretazione delle centralità e delle strutture locali. Il lavoro non richiede un modello predittivo: si tratta di uno studio empirico e descrittivo di una rete aggregata.

La pipeline comprende otto script, dall'ispezione del CSV fino alle analisi comparative. I file tabellari intermedi e il grafo salvato consentono di separare le elaborazioni, mentre i report raccolgono i valori numerici utilizzati nella relazione. Le visualizzazioni adottano un modulo grafico comune, così che i medesimi dati possano essere rappresentati in modo coerente senza modificare gli algoritmi.

## 2. Dataset e preparazione dei dati

Il dataset selezionato è contenuto nel file `football_transfers_data.csv`, di dimensione pari a 60.222.838 byte. L'intestazione comprende 48 variabili, relative ai calciatori, alle società di provenienza e destinazione, ai campionati, alle informazioni temporali e alle caratteristiche economiche dei trasferimenti.

Per la costruzione della rete assumono particolare importanza gli identificativi delle società (`source_club_id`, `target_club_id`), accompagnati dalle rispettive denominazioni. I campi temporali e la chiave del trasferimento saranno utilizzati per i controlli di qualità. I primi record mostrano trasferimenti gratuiti, prestiti e rientri da prestiti: la loro gestione è descritta nella fase di preprocessing.

La fonte di acquisizione indicata durante la selezione del dataset è Zenodo (https://doi.org/10.5281/zenodo.17921143). La copertura temporale e il numero di osservazioni sono verificati nel seguito; la documentazione dell’autore, come riportato nella verifica originaria del progetto, indica la provenienza da Transfermarkt e dichiara la licenza CC BY 4.0. Il nome locale del CSV differisce da quello indicato nel README; la corrispondenza dei conteggi è verificata, non quella dell’impronta digitale.

La distinzione tra dato disponibile e dato pertinente è importante. Un dataset di trasferimenti può contenere informazioni personali, economiche e sportive non necessarie alla costruzione di un grafo di società. Il progetto conserva l'identità delle operazioni, gli estremi del trasferimento, il periodo e le informazioni sui campionati; non stima il valore del giocatore né utilizza il prezzo come misura della distanza tra club. Il campo `fee` è utilizzato per identificare le categorie descrittive e per la successiva analisi di sensibilità ai prestiti.

La copertura della fonte non coincide necessariamente con l'universo di tutti i trasferimenti. La documentazione dell'autore riportata nei materiali del progetto descrive una selezione di 50 campionati e 41.734 calciatori, con dati raccolti da Transfermarkt. Le conclusioni saranno pertanto riferite alla rete osservata, non a una popolazione mondiale esaustiva.

### 2.1 Qualità delle variabili
Il dataset comprende 141.538 osservazioni e 48 variabili, distribuite nei venti anni dal 2005 al 2024. Non sono presenti duplicati integrali né chiavi di trasferimento duplicate o mancanti. Gli identificativi delle società e le relative denominazioni sono completi. I soli campi con valori mancanti sono `fee` (13) e `fee_cleaned` (75.472, 53,32%). Poiché il peso degli archi rappresenta la frequenza dei trasferimenti, tali lacune non richiedono imputazione né eliminazione delle osservazioni.

La verifica degli identificativi ha rilevato 1.531 ID distinti, di cui 938 associati a più denominazioni; inoltre dieci denominazioni sono associate a più ID. Si utilizzano pertanto gli identificativi come chiavi dei nodi, evitando la frammentazione dovuta alle varianti dei nomi e la fusione dovuta alle omonimie.

Questi controlli hanno conseguenze diverse. Un duplicato di una transazione aumenterebbe artificialmente il peso dell'arco; un identificativo mancante renderebbe invece impossibile determinare uno degli estremi. La presenza di più denominazioni per uno stesso ID non costituisce di per sé un errore, perché un club può essere indicato con abbreviazioni, traduzioni o denominazioni differenti. Inversamente, lo stesso nome non garantisce l'identità di due società. Il criterio basato sull'ID mantiene stabile l'unità di analisi. Il dato economico incompleto non viene sostituito con zero: l'assenza di un importo non implica che il trasferimento sia gratuito.

### 2.2 Preprocessing e identificazione delle società
Sono state selezionate 14 variabili pertinenti. L'unico record escluso riguarda un movimento dalla società G. Bordeaux a FC Girondins Bordeaux, entrambe identificate dall'ID 40, nell'estate 2023. Tale osservazione genererebbe un autoarco e non rappresenta una relazione fra club distinti. Restano 141.537 trasferimenti, 1.531 ID e 70.069 coppie ordinate distinte. Per ciascun club viene selezionata la denominazione più frequente tra gli estremi delle osservazioni valide; le parità sono risolte privilegiando la lunghezza e quindi l'ordine alfabetico. Il file originale non viene modificato.

Sono mantenuti anche prestiti e rientri, poiché l'obiettivo è la mobilità tra società, non la sola compravendita. I controlli euristici non hanno segnalato entità non societarie o anomalie di codifica nelle denominazioni agli estremi, senza tuttavia garantire una validazione esaustiva.

L'esclusione dell'unico autoarco si basa sull'uguaglianza degli identificativi, non sulla somiglianza delle stringhe. L'operazione dell'estate 2023 ha chiave `1041958_2023_s_40_40`; le denominazioni differiscono, ma entrambe identificano il nodo 40. Conservandola si attribuirebbe alla società una relazione verso sé stessa, non coerente con l'obiettivo di analizzare relazioni tra club distinti. La decisione riguarda un solo record e non altera il numero delle società.

Il preprocessing produce `trasferimenti_puliti.csv` e `club.csv`: il primo conserva una riga per movimento valido, il secondo contiene una denominazione rappresentativa per ogni ID. Separare queste due tabelle consente di non usare i nomi come chiavi di aggregazione e di mantenere traccia delle osservazioni che determinano i pesi. Il CSV originale resta intatto.

### 2.3 Analisi esplorativa dei trasferimenti

La Figura 2.1 mostra la distribuzione annuale dei movimenti dopo la pulizia. In ascissa compare l'anno di registrazione del trasferimento; l'altezza di ciascuna barra è il numero di record validi, non il numero di club né il valore economico scambiato. L'arancione evidenzia l'anno con il conteggio massimo. L'intervallo comprende venti anni e permette di valutare la numerosità dei periodi che saranno utilizzati nella successiva analisi comparativa. Nel 2005 si osservano 3.862 movimenti, contro 8.241 nel 2024; il massimo è di 8.435 nel 2022. La diminuzione del 2020, da 7.961 a 7.463, è osservabile nel campione, ma non viene attribuita a una causa specifica in assenza di una verifica dedicata.

![Trasferimenti registrati per anno](risultati/trasferimenti_per_anno.png)

*Figura 2.1 – Numero di trasferimenti validi per anno.*

L'andamento descrive i trasferimenti registrati nella fonte: non consente di separare l'evoluzione effettiva del mercato da eventuali variazioni nella copertura dei dati.

Per distinguere le modalità con cui si stabiliscono le relazioni, la Figura 2.2 raggruppa i record mediante le diciture del campo `fee`. Le barre rappresentano frequenze assolute e le etichette riportano anche la quota sul totale dei trasferimenti validi. I gratuiti costituiscono la categoria più numerosa, con 40.987 osservazioni. Prestiti e rientri sono tenuti separati, perché possono avere significati differenti pur rappresentando entrambi uno spostamento tra società. Sommando le due categorie si ottengono 64.733 movimenti, quasi metà della base analitica. Tale incidenza rende particolarmente utile verificare in seguito se l'esclusione di queste diciture cambi la struttura della rete.

![Tipologie di trasferimento](risultati/tipologie_trasferimenti.png)

*Figura 2.2 – Distribuzione delle categorie ricavate dal campo fee.*

La Tabella 2.1 riporta i conteggi utilizzati per la classificazione descrittiva.

*Tabella 2.1 – Tipologie di trasferimento dopo la pulizia.*

| Categoria | Numero |
|---|---:|
| Trasferimenti gratuiti | 40.987 |
| Altro / importo non classificato | 35.804 |
| Prestiti | 33.104 |
| Rientri da prestito | 31.629 |
| Mancante | 13 |
| Totale | 141.537 |

Le categorie sono ricavate mediante regole testuali sul campo `fee`; la categoria residuale comprende anche valori economici ignoti e non può essere interpretata come insieme di sole cessioni a pagamento. La quota di prestiti e rientri è pari al 45,74% delle osservazioni valide.

## 3. Costruzione della rete

La rete è rappresentata come un grafo orientato e pesato $G=(V,E,w)$, dove $V$ rappresenta le società calcistiche, $E$ le coppie ordinate di società collegate da almeno un trasferimento valido e $w(i,j)$ il numero di tali trasferimenti dalla società $i$ alla società $j$. Gli identificativi dei club consentono di distinguere le entità indipendentemente da eventuali variazioni nelle denominazioni, previa verifica della loro coerenza.

Il numero di archi rappresenta quindi il numero di relazioni direzionali distinte, mentre la somma dei pesi rappresenta il numero di trasferimenti inclusi nella rete. La scelta delle metriche terrà conto della differenza tra frequenza e distanza.

Per chiarire il significato della rappresentazione, si può distinguere la matrice di adiacenza binaria $A$ dalla matrice dei pesi $W$. Nel nostro caso $A_{ij}=1$ se è stato registrato almeno un trasferimento da $i$ a $j$ e $A_{ij}=0$ altrimenti. L'elemento $W_{ij}$ è invece il numero dei movimenti osservati nella medesima direzione. La matrice dei pesi non è necessariamente simmetrica: i movimenti da un club A verso un club B possono essere più numerosi di quelli nel verso opposto. Un giocatore che ritorna dalla società B ad A genera un record in direzione inversa, se registrato nella fonte.

Questa scelta produce un grafo semplice orientato: operazioni ripetute tra gli stessi due club non diventano archi paralleli, ma incrementano il peso dell'unico arco corrispondente. Quando l'analisi richiede una struttura non orientata, come nel caso di clique e k-core, si costruisce una proiezione binaria in cui esiste un collegamento se almeno uno dei due versi era presente. Non si modifica il grafo di partenza. Le due rappresentazioni rispondono a domande diverse: la prima riguarda i flussi, la seconda l'esistenza di una relazione.

La rete è aggregata su venti anni. Un cammino A → B → C indica l'esistenza di due collegamenti nella finestra osservata; non garantisce che il trasferimento A → B preceda quello B → C o che sia coinvolto lo stesso calciatore. Questa distinzione è fondamentale per interpretare le distanze e la betweenness.

### 3.1 Implementazione e verifica
La rete è stata costruita con `nx.DiGraph`, aggregando i trasferimenti per coppia ordinata di identificativi. Ogni nodo possiede una denominazione rappresentativa (`nome`); ogni arco ha un peso intero positivo (`weight`). Il grafo è stato salvato in formato GraphML e riletto, verificando orientamento, attributi nodali e pesi degli archi.

*Tabella 3.1 – Dimensione e controlli di integrità della rete.*

| Indicatore | Valore |
|---|---:|
| Nodi | 1.531 |
| Archi | 70.069 |
| Somma dei pesi | 141.537 |
| Autoarchi | 0 |
| Componenti debolmente connesse | 1 |
| Componenti fortemente connesse | 38 |
| Peso minimo | 1 |
| Peso massimo | 102 |

La somma dei pesi coincide con il numero delle osservazioni valide, confermando la conservazione dei trasferimenti nell'aggregazione. L'unica componente debolmente connessa comprende tutti i nodi, ma la presenza di 38 componenti fortemente connesse mostra che la raggiungibilità reciproca non vale per l'intera rete. I cammini nel grafo aggregato rappresentano collegamenti strutturali e non necessariamente sequenze cronologiche di trasferimenti dello stesso calciatore.

La Tabella 3.1 riassume i controlli effettuati prima delle analisi. L'invariante più importante è $\sum_{(i,j)\in E} w_{ij}=141537$: ciascuna osservazione valida deve contribuire una volta al conteggio aggregato. Il file GraphML preserva sia gli identificativi sia gli attributi, permettendo agli script successivi di lavorare sulla stessa rete. Tale separazione evita di ricostruire il grafo ogni volta e facilita la verifica delle elaborazioni.

## 4. Proprietà strutturali della rete
### 4.1 Dimensione e densità
La densità del grafo orientato privo di autoarchi è $D=m/[n(n-1)]$. Con 1.531 nodi e 70.069 archi, si ottiene 0,02991295 (2,99%). La rete è relativamente sparsa rispetto al grafo completo. La proiezione non orientata contiene 48.132 archi e ha densità 0,04109579.

Il denominatore $n(n-1)$ conta le coppie ordinate di società distinte, mentre in un grafo non orientato i legami possibili sono $n(n-1)/2$. Non si dividono i 141.537 trasferimenti per il numero delle coppie, perché ciò mescolerebbe esistenza della relazione e frequenza. La densità descrive la percentuale di relazioni potenziali effettivamente presenti nel periodo. Una rete sparsa può comunque essere ampiamente raggiungibile, perché la connessione tramite cammini non richiede l'esistenza di un arco diretto per ogni coppia. Questa è precisamente una proprietà che sarà verificata attraverso le componenti connesse.

### 4.2 Grado e intensità dei trasferimenti
Il grado entrante e quello uscente misurano il numero di società distinte rispettivamente di provenienza e destinazione; il grado totale è la loro somma e può contare due volte un vicino reciproco. La strength è invece la somma dei pesi degli archi incidenti nella direzione considerata.

In termini matematici, indicando con $i$ la società esaminata, si definiscono $k_i^{in}=\sum_j A_{ji}$ e $k_i^{out}=\sum_j A_{ij}$. Analogamente, $s_i^{in}=\sum_j W_{ji}$ e $s_i^{out}=\sum_j W_{ij}$ misurano la strength. L'unità del grado è il partner direzionale distinto, quella della strength il numero dei movimenti. La Tabella 4.1 riporta le statistiche descrittive per le cinque grandezze. La differenza fra grado e strength permette, ad esempio, di distinguere un club che acquista da molte società da uno che registra numerosi arrivi anche concentrandosi su pochi interlocutori.

*Tabella 4.1 – Statistiche descrittive dei gradi e delle strength.*

| Statistica | Grado in | Grado out | Grado totale | Strength in | Strength out |
|---|---:|---:|---:|---:|---:|
| Media | 45,77 | 45,77 | 91,53 | 92,45 | 92,45 |
| Mediana | 34 | 31 | 66 | 60 | 56 |
| Deviazione standard campionaria | 39,78 | 43,22 | 82,58 | 94,49 | 101,70 |
| Massimo | 223 | 217 | 440 | 656 | 701 |

La Figura 4.1 confronta, sullo stesso insieme di 1.531 nodi, il grado entrante (blu) e il grado uscente (verde petrolio). Le classi hanno ampiezza pari a 20 partner; la frequenza verticale indica quanti club ricadono nell'intervallo. Entrambe le distribuzioni presentano molti club nella zona dei piccoli gradi e una coda verso destra. Il confronto delle mediane, 34 in ingresso e 31 in uscita, descrive il club centrale nell'ordinamento dei rispettivi gradi; i massimi sono invece 223 e 217. Le due medie coincidono per costruzione, poiché ciascun arco orientato contribuisce una volta alla somma dei gradi entranti e una volta a quella dei gradi uscenti. Non sarebbe corretto interpretare questa uguaglianza come equilibrio dei movimenti di ogni singola società.

![Distribuzione dei gradi](risultati/distribuzione_gradi.png)

*Figura 4.1 – Distribuzione dei gradi entranti e uscenti.*

L'Udinese Calcio presenta i massimi gradi entrante (223) e uscente (217), seguita per grado totale da SL Benfica (416) e Olympiacos (405). Il Genoa detiene invece le massime strength entrante (656) e uscente (701). I risultati distinguono l'ampiezza delle relazioni dall'intensità dei movimenti, che includono prestiti e rientri. La somma dei gradi entranti e quella degli uscenti coincidono entrambe con il numero di archi; le due somme delle strength coincidono con il numero di trasferimenti.

### 4.3 Distribuzione dei pesi
La Figura 4.2 considera ciascuno dei 70.069 archi, anziché ciascun club. Il valore orizzontale è il numero di trasferimenti aggregati in un singolo verso; quello verticale conta quanti archi hanno quel peso. La scala logaritmica dell'asse verticale consente di osservare le frequenze molto ridotte della coda senza appiattirle rispetto alla barra più alta. La barra arancione corrisponde al peso uno, presente nel 61,77% delle relazioni. La media, circa due trasferimenti per arco, è superiore alla mediana pari a uno. Il massimo di 102 evidenzia l'esistenza di relazioni ripetute, che un grafo non pesato non potrebbe distinguere da un singolo movimento.

![Distribuzione dei pesi](risultati/distribuzione_pesi.png)

*Figura 4.2 – Frequenze dei pesi degli archi, asse verticale logaritmico.*

Il peso medio esatto arrotondato a quattro decimali è 2,0200; gli archi con peso unitario sono 43.281. I collegamenti più intensi sono NK Lokomotiva → GNK Dinamo Zagreb (102), GNK Dinamo Zagreb → NK Lokomotiva (87), Udinese Calcio → Watford FC (52) e Watford FC → Udinese Calcio (44). La concentrazione degli scambi suggerisce relazioni preferenziali, senza permettere di identificarne le cause. La forma della distribuzione non costituisce una prova di legge di potenza.

### 4.4 Componenti connesse e distanze
Nella Figura 4.3 le componenti fortemente connesse sono ordinate per dimensione. L'asse verticale è logaritmico: non si confrontano le altezze come proporzioni lineari del numero di nodi. La prima barra verde raccoglie 1.494 società, mentre ciascuna delle altre 37 corrisponde a un solo nodo. La componente dominante rende possibile lo studio delle distanze orientate fra tutte le coppie al suo interno. La presenza di componenti singole non contraddice l'unica componente debolmente connessa: è sufficiente perdere la direzione degli archi perché l'intera rete risulti collegata.

![Componenti fortemente connesse](risultati/componenti_forti.png)

*Figura 4.3 – Dimensioni delle componenti fortemente connesse, asse verticale logaritmico.*

La componente dominante comprende il 97,58% dei club. Le componenti singole non sono nodi isolati: tre club hanno grado entrante nullo e 34 grado uscente nullo, ma tutti hanno grado totale positivo. La raggiungibilità è strutturale, non cronologica.

*Tabella 4.2 – Distanza media e diametro dei sottografi connessi.*

| Ambito del calcolo | Nodi | Distanza media | Diametro |
|---|---:|---:|---:|
| Maggiore SCC orientata | 1.494 | 2,567993 | 6 |
| Proiezione non orientata della WCC | 1.531 | 2,409122 | 5 |

Le distanze minime sono calcolate esattamente tramite BFS senza pesi, poiché una frequenza non è una distanza. La maggiore SCC consente di considerare tutte le coppie ordinate al suo interno, escludendo le distanze da un nodo a se stesso. Il diametro è la massima distanza minima. Nella proiezione non orientata i cammini non devono rispettare il verso degli archi; il confronto è descrittivo, in quanto gli insiemi di nodi differiscono.

Nella Tabella 4.2 la distanza media orientata risulta pari a 2,568 e il diametro a 6: nella maggiore SCC il numero medio di archi necessari per collegare una coppia ordinata è inferiore a tre. Nella proiezione non orientata dell'intera rete i corrispondenti valori sono 2,409 e 5. Il secondo risultato è compatibile con l'eliminazione dei vincoli di direzione, ma non rappresenta un confronto controllato sulle stesse coppie, poiché comprende anche i 37 nodi esterni alla SCC dominante. L'algoritmo BFS esplora i nodi per distanza crescente a partire dalla sorgente e, in assenza di costi sugli archi, restituisce il numero minimo di passi. Le metriche non sono interpretate come tempi o costi di trasferimento.

### 4.5 Reciprocità e clustering
La reciprocità è la quota di archi per cui esiste l'arco inverso. Si rilevano 43.874 archi reciproci, equivalenti a 21.937 coppie bidirezionali, e una reciprocità del 62,62%. L'inclusione dei prestiti e dei rientri potrebbe contribuire al risultato, ma non ne dimostra la causa.

Il clustering medio non pesato vale 0,359267 nel grafo orientato e 0,380584 nella proiezione non orientata. Quest'ultimo misura, per ogni nodo, la frazione di collegamenti esistenti tra i suoi vicini rispetto a quelli possibili, con valore zero per meno di due vicini; il risultato globale riportato è la media dei coefficienti locali. La variante orientata tiene conto delle configurazioni direzionali dei triangoli. La combinazione di distanze brevi e clustering apprezzabile motiva l'analisi delle strutture locali e delle comunità, ma non dimostra formalmente la proprietà small-world senza un confronto con reti di riferimento.

Indicando con $t_i$ il numero di collegamenti tra i $k_i$ vicini nella proiezione non orientata, il coefficiente locale è $C_i=2t_i/[k_i(k_i-1)]$ per $k_i\geq 2$. Il valore medio è calcolato attribuendo lo stesso peso a ciascun club, non a ogni triangolo. Per il grafo orientato NetworkX considera i triangoli orientati e corregge il denominatore per le relazioni reciproche; non utilizziamo la formula non orientata su gradi direzionali. La reciprocità $R=43874/70069$ misura invece la quota di archi per i quali è presente l'inverso, a prescindere dall'uguaglianza dei rispettivi pesi. Un club può quindi partecipare a una relazione reciproca pur avendo un flusso nettamente maggiore in un verso.

Queste due metriche descrivono proprietà complementari: la reciprocità riguarda due nodi e la presenza di due versi; il clustering riguarda la chiusura dei vicinati. Un valore elevato della prima non rende necessariamente elevato il secondo. L'analisi dei prestiti del Capitolo 8 esamina quanto entrambe le proprietà siano sensibili alla rimozione dei movimenti identificati.

## 5. Misure di centralità

### 5.1 Impostazione metodologica
Le misure di centralità consentono di distinguere ruoli differenti nella rete dei trasferimenti. Il grafo orientato completo è utilizzato per grado, closeness, betweenness e PageRank. Per l'eigenvector si considera la maggiore componente fortemente connessa, di 1.494 nodi, ottenendo una soluzione positiva univoca a meno della normalizzazione. Le altre 37 società non ricevono un punteggio eigenvector in questa configurazione. Il peso è una frequenza di trasferimenti e non viene utilizzato come distanza.

Una graduatoria unica non è sufficiente per esprimere il ruolo di una società nel mercato. Il grado misura una proprietà locale e non considera collegamenti indiretti. Closeness e betweenness utilizzano cammini minimi e descrivono proprietà dell'intera rete. Eigenvector e PageRank attribuiscono invece rilevanza in maniera ricorsiva, tenendo conto delle relazioni con nodi a loro volta importanti. Per questo motivo i punteggi non hanno una scala direttamente confrontabile e l'analisi considera le rispettive posizioni relative. In accordo con le lezioni sulle centralità (Parte IX, pp. 53–70 del PDF), la scelta di una misura è legata alla domanda a cui deve rispondere.

### 5.2 Centralità di grado e strength
Le centralità entrante e uscente sono rispettivamente $k_i^{in}/(n-1)$ e $k_i^{out}/(n-1)$; la centralità di grado totale è la loro somma e può teoricamente superare uno in un grafo orientato. La strength è invece la somma dei pesi degli archi incidenti nella direzione considerata. Udinese occupa la prima posizione per grado entrante (223), uscente (217) e totale (440). Genoa domina per strength entrante (656) e uscente (701). Si distingue così l'ampiezza delle relazioni dall'intensità dei movimenti.

Il valore di degree in dell'Udinese, circa 0,14575, indica che il club ha ricevuto almeno un trasferimento da circa il 14,6% delle altre società incluse nella rete. Non indica che abbia ricevuto il 14,6% di tutti i giocatori. La strength del Genoa, al contrario, somma gli arrivi e le partenze registrati, includendo prestiti e rientri. Queste differenze motivano il mantenimento separato delle due famiglie di misure. La graduatoria completa è contenuta nel report delle centralità; la Tabella 5.1, presentata dopo le centralità avanzate, ne riassume i primi posti.

### 5.3 Closeness centrality
La closeness entrante è calcolata sui cammini minimi verso il nodo; quella uscente sul grafo con archi invertiti. Indicando con r il numero di altri nodi raggiungibili nella direzione considerata, la correzione Wasserman-Faust è $(r/(n-1))(r/\sum_j d_j)$, con valore zero se r=0. L'Udinese risulta prima in entrambe le configurazioni (0,49601748 e 0,50547459), evidenziando la propria vicinanza strutturale agli altri club.

La Figura 5.1 riporta le prime dieci società per ciascuna direzione della closeness. Le barre sono ordinate per punteggio; il primo posto è evidenziato in arancione, mentre le altre barre distinguono entrata e uscita. I valori sono adimensionali e riferiti alla rete orientata non pesata. Udinese è prima in entrambi i pannelli, ma le società successive non coincidono: Benfica e Genoa seguono nell'entrante, Olympiacos e Standard Liège nell'uscente. Ciò mostra come la direzione sia informativa: essere strutturalmente raggiungibile da molti club con pochi passaggi non implica la stessa facilità nel raggiungerli.

![Closeness entrante e uscente](risultati/closeness.png)

*Figura 5.1 – Prime dieci società per closeness nelle due direzioni.*

La correzione per la raggiungibilità ha particolare importanza nel nostro grafo, che non è completamente fortemente connesso. Senza di essa, un nodo capace di raggiungere pochi altri nodi molto vicini potrebbe ricevere un punteggio ingannevolmente elevato. Il fattore $r/(n-1)$ riduce il punteggio in funzione della quota raggiungibile. Le due graduatorie della Figura 5.1 sono calcolate sull'intero grafo, utilizzando l'inversione degli archi soltanto per misurare la direzione uscente.

### 5.4 Betweenness centrality
La betweenness somma, per le coppie ordinate di nodi distinti dal nodo osservato, la quota dei cammini minimi che lo attraversano, assegnando contributo nullo alle coppie non raggiungibili. È calcolata esattamente con l'algoritmo di Brandes e normalizzata per $(n-1)(n-2)$. L'Udinese è prima (0,01184202), seguita da CSKA-Sofia (0,01061107) e Red Star (0,00956471). La presenza di società dell'Europa orientale nelle prime posizioni motiva l'approfondimento delle comunità, senza dimostrare un ruolo effettivo nelle trattative.

In notazione matematica, per il nodo $i$ e per coppie ordinate $s,t$ diverse da $i$, il numeratore della betweenness è la somma di $\sigma_{st}(i)/\sigma_{st}$, dove $\sigma_{st}$ è il numero di cammini minimi e $\sigma_{st}(i)$ il numero di quelli che passano per $i$. Si assegna contributo zero se non esiste un cammino. L'algoritmo di Brandes evita di enumerare esplicitamente tutti i cammini minimi, accumulando le dipendenze attraverso le visite del grafo. Il risultato 0,011842 dell'Udinese è un punteggio normalizzato di intermediazione strutturale, non la quota dei trasferimenti che il club ha gestito per conto di terzi. L'uso di distanze non pesate risponde alla stessa motivazione adottata nel calcolo della closeness.

### 5.5 Eigenvector centrality

L'eigenvector non pesata considera ricorsivamente la centralità dei predecessori, secondo $x_i=\lambda^{-1}\sum_j A_{ji}x_j$. Il Chelsea guida la graduatoria (0,10037812), seguito da Fulham e Benfica. Cinque club inglesi figurano nella top ten; Udinese è nona.

La eigenvector centrality valorizza i collegamenti in ingresso da nodi con punteggio già elevato. In un grafo orientato e non fortemente connesso possono sorgere problemi di interpretazione dei punteggi tra componenti. Per questo il calcolo è limitato alla maggiore SCC, lasciando non assegnati i 37 punteggi rimanenti. La norma euclidea del vettore ottenuto è uno. L'iterazione usa al massimo 5.000 passi e tolleranza 10⁻¹⁰. Non si sostituiscono i valori mancanti con zero, poiché in questa configurazione la metrica non è stata calcolata per quei nodi. La graduatoria di Chelsea e Fulham va letta tenendo conto di questa popolazione e dell'assenza dei pesi.

### 5.6 PageRank

Il PageRank pesato distribuisce il punteggio lungo gli archi in proporzione ai pesi uscenti, con fattore di damping 0,85 e gestione standard dei nodi senza uscite. Genoa è primo (0,00321981), seguito da Udinese (0,00293559) e Olympiacos (0,00292978). Sette club italiani figurano nella top ten. Il confronto con eigenvector risente sia dei pesi sia della diversa formulazione e dell'insieme dei nodi considerato: non è un esperimento che isola l'effetto dei pesi.

Il PageRank può essere interpretato come la distribuzione stazionaria di un processo che segue i collegamenti con probabilità $\alpha$ e riparte da un nodo casuale con probabilità $1-\alpha$. Nel caso pesato, per un predecessore $j$ con strength uscente positiva, la probabilità di passare a $i$ è $w_{ji}/s_j^{out}$. La rilevanza trasmessa non cresce soltanto con il peso assoluto: dipende anche da come il nodo sorgente distribuisce i propri movimenti tra i destinatari. Con teletrasporto uniforme e gestione uniforme dei nodi senza uscite, si può esprimere il punteggio come

$$p_i=\frac{1-\alpha}{n}+\alpha\sum_{j:s_j^{out}>0}\frac{w_{ji}}{s_j^{out}}p_j+\frac{\alpha}{n}\sum_{j:s_j^{out}=0}p_j.$$

Nell'implementazione $\alpha=0,85$, il massimo numero di iterazioni è 1.000 e la tolleranza 10⁻¹². La somma dei punteggi è pari a uno. Il modello matematico non descrive una traiettoria effettiva di calciatori: è una procedura per assegnare importanza strutturale agli arrivi, tenendo conto della frequenza relativa dei collegamenti in uscita dai predecessori.

La Figura 5.2 raccoglie tre graduatorie in pannelli separati, con assi specifici per ciascuna misura. Nella betweenness l'Udinese precede CSKA-Sofia e Red Star; nell'eigenvector Chelsea precede Fulham e Benfica; nel PageRank Genoa precede Udinese e Olympiacos. Le diverse scale non vanno confrontate direttamente: la normalizzazione di una centralità non trasforma il suo valore nella stessa unità delle altre. L'interesse della figura è la differenza di ordinamento, non la maggiore altezza di un punteggio rispetto a quello di un'altra misura. Nel contesto dei trasferimenti, si distinguono così un nodo frequentemente attraversato nei cammini minimi, un nodo con predecessori a loro volta centrali e un nodo che riceve molta rilevanza attraverso flussi pesati. Il grafo non dimostra l'effettivo ruolo di intermediario contrattuale di un club.

![Centralità avanzate](risultati/centralita_avanzate.png)

*Figura 5.2 – Graduatorie di betweenness, eigenvector e PageRank pesato; le scale sono specifiche per ciascuna metrica.*

*Tabella 5.1 – Prime società per le otto misure di centralità.*

| Metrica | Prima società | Punteggio |
|---|---|---:|
| Degree entrante | Udinese | 0,14575163 |
| Degree uscente | Udinese | 0,14183007 |
| Degree totale | Udinese | 0,28758170 |
| Closeness entrante | Udinese | 0,49601748 |
| Closeness uscente | Udinese | 0,50547459 |
| Betweenness | Udinese | 0,01184202 |
| Eigenvector | Chelsea | 0,10037812 |
| PageRank | Genoa | 0,00321981 |

### 5.7 Confronto delle graduatorie
Il coefficiente di Spearman misura la concordanza monotona tra i ranghi. Il confronto è svolto sui 1.494 nodi con tutte le otto misure disponibili, senza ricalcolare le altre centralità sulla sola SCC.

La Figura 5.3 confronta tutte le coppie delle otto centralità: ogni cella indica il coefficiente di Spearman tra due graduatorie sui medesimi 1.494 club. La diagonale è unitaria e la matrice è simmetrica; la scala cromatica va da −1 a +1.

![Correlazioni delle centralità](risultati/correlazioni_centralita.png)

*Figura 5.3 – Matrice di correlazione di Spearman sui nodi comuni.*

Tutte le correlazioni sono positive, comprese tra 0,7838 e 0,9935 escludendo la diagonale, e per questo prevalgono le tonalità rosse nella matrice. La correlazione tra grado entrante e uscente è 0,9741. Il fatto che anche il valore minore sia elevato suggerisce una struttura di importanza condivisa, ma non elimina i diversi profili messi in luce dalle graduatorie. Le relazioni più forti riguardano il grado totale e le sue componenti, anche per la loro dipendenza algebrica. Closeness entrante e uscente presentano correlazione 0,9612; betweenness e PageRank 0,9305. Eigenvector e betweenness presentano la correlazione minore (0,7838), pur mantenendo una forte associazione positiva. Le parità teoriche dei gradi devono essere lette sui conteggi interi, poiché l'aritmetica in virgola mobile può introdurre minime differenze nei ranghi.

A differenza della correlazione lineare di Pearson sui punteggi originari, Spearman confronta gli ordinamenti. Questo è appropriato perché le centralità sono normalizzate in modo differente. La matrice è ottenuta con la correlazione di Pearson applicata ai ranghi, trattando le parità con ranghi medi secondo l'implementazione utilizzata. La forte concordanza tra le centralità di grado e closeness è compatibile con la struttura della rete: disporre di più partner diretti può contribuire alla vicinanza strutturale. Tuttavia, non si tratta di una prova causale, e l'associazione è calcolata solo sui club per i quali tutte le misure sono disponibili.

### 5.8 Sintesi dei profili di centralità
Emergono tre profili: Udinese per ampiezza, vicinanza e intermediazione strutturale; Genoa per intensità dei movimenti e PageRank; Chelsea per centralità ricorsiva non pesata. Olympiacos compare nelle prime cinque posizioni di tutte le otto misure. La concordanza generale delle graduatorie non elimina le differenze tra le prime posizioni. Le misure descrivono il mercato rappresentato dal dataset, non la qualità sportiva, la ricchezza dei club o la causalità dei trasferimenti. Le verifiche sui CSV confermano la coerenza dei gradi, la normalizzazione e la matrice delle correlazioni.

## 6. Strutture locali e comunità

### 6.1 Censimento delle triadi
Il censimento esatto sul grafo orientato distingue 16 configurazioni di sottografi indotti da tre nodi, secondo la classificazione illustrata nelle lezioni (Parte IX, pp. 75–88 del PDF). Su 596.929.245 terne, 528.027.345 sono di tipo 003, 35.352.256 di tipo 012 e 29.310.026 di tipo 102; le restanti 4.239.618 (0,71%) sono debolmente connesse.

Le triadi sono definite considerando tutte le relazioni presenti tra tre nodi distinti. Il loro numero totale è $\binom{1531}{3}=596929245$, che costituisce un controllo dell'esattezza del censimento. Il codice MAN identifica il numero di diadi mutue (M), asimmetriche (A) e nulle (N); alcune configurazioni sono distinte da un suffisso che specifica la disposizione delle frecce. Per esempio, 003 indica tre diadi nulle, 102 una diade mutua e due nulle, 201 due diadi mutue e una nulla. Il censimento non considera il peso degli archi. L'obiettivo è comprendere come si organizzano le relazioni a tre club, senza confondere la loro frequenza con quella dei singoli trasferimenti. La Tabella 6.1 elenca tutte le configurazioni connesse.

*Tabella 6.1 – Frequenze delle tredici triadi debolmente connesse.*

| Tipo connesso | Frequenza |
|---|---:|
| 021D | 325.863 |
| 021U | 263.234 |
| 021C | 565.292 |
| 111D | 855.100 |
| 111U | 1.006.133 |
| 030T | 30.800 |
| 030C | 8.755 |
| 201 | 771.686 |
| 120D | 31.178 |
| 120U | 35.644 |
| 120C | 58.951 |
| 210 | 159.677 |
| 300 | 127.305 |

Per rendere leggibile il confronto delle configurazioni locali, la Figura 6.1 rappresenta soltanto le tredici triadi debolmente connesse, ordinate per frequenza. Le tre configurazioni disconnesse sono incluse nel censimento ma non mostrate, altrimenti la frequenza delle terne prive di archi dominerebbe la figura. Le etichette riportano il numero di triadi; il verde petrolio identifica i tipi 111U, 111D e 201, in cui sono presenti legami reciproci. La loro frequenza complessiva è 2.632.919, pari a circa il 62,1% delle triadi connesse. Il tipo 030C, un ciclo orientato a tre nodi senza archi inversi, è molto meno frequente (8.755), mentre 127.305 triadi sono di tipo 300, completamente reciproco. Non si può dedurre da questo confronto che una configurazione sia anomala rispetto a un processo casuale.

![Triadi connesse](risultati/triadi.png)

*Figura 6.1 – Frequenze delle 13 configurazioni debolmente connesse.*

In particolare, il tipo 111 comprende una diade mutua e una asimmetrica; il tipo 201 comprende due diadi mutue. La concentrazione osservata è coerente con la presenza di molti archi reciproci nella rete, già misurata nel Capitolo 4. Non è stato applicato un modello nullo: le frequenze non dimostrano una sovrarappresentazione statistica di motivi.

### 6.2 K-core
La decomposizione sulla proiezione non orientata individua un core massimo di ordine 55, con 291 nodi (19,01%) e 13.078 archi. Ogni nodo ha almeno 55 vicini all'interno del nucleo. La densità del nucleo è 0,30994, contro 0,04110 della proiezione completa.

Il k-core, presentato nella Parte IX delle lezioni (pp. 91–94 del PDF), si costruisce rimuovendo ripetutamente i nodi che possiedono meno di k vicini nella rete residua. Il processo termina quando tutti i nodi rimasti soddisfano la soglia. Il core number di un nodo corrisponde al massimo ordine del core cui appartiene. La decomposizione individua quindi una zona di coesione che non può essere desunta da una semplice graduatoria di grado: il grado deve essere sostenuto da relazioni interne al sottografo. In questo progetto viene applicata alla proiezione non orientata, poiché il requisito riguarda l'esistenza dei collegamenti tra i club e non la loro direzione. La differenza di densità, circa 31% nel nucleo contro 4,11% nella proiezione completa, descrive una regione relativamente più coesa della rete osservata.

La Figura 6.2 visualizza quanti nodi condividono ciascun core number. L'asse orizzontale non rappresenta il grado originario del club: un nodo con molti vicini poco connessi tra loro può avere un core number inferiore al suo grado. La barra arancione evidenzia i 291 nodi del nucleo di ordine 55, il massimo valore osservato. Nel nucleo ciascun club dispone di almeno 55 partner distinti interni, indipendentemente dal numero dei trasferimenti o dal verso delle relazioni originarie. La figura mostra quindi una forma di coesione collettiva, complementare alla centralità individuale.

![Distribuzione dei core number](risultati/distribuzione_core.png)

*Figura 6.2 – Distribuzione del core number.*

### 6.3 Clique
Una clique è un insieme di nodi tutti collegati tra loro (Parte IX delle lezioni, pp. 89–90 del PDF). Si distingue la clique massimale, alla quale non può essere aggiunto alcun altro nodo mantenendo la completezza, dalla clique massima, che ha la maggiore cardinalità fra tutte le clique. La differenza è importante perché possono esistere molte clique massimali di dimensioni differenti. La ricerca viene effettuata sulla proiezione non orientata: ogni coppia del gruppo deve avere almeno una relazione in uno dei due versi, non necessariamente trasferimenti reciproci. Un k-core richiede invece almeno k vicini interni e non la completezza del sottografo. Una clique di q nodi appartiene a un core di ordine almeno q−1, da cui deriva il limite superiore dato dal massimo core number più uno.

L'enumerazione delle clique massimali sulla proiezione non orientata è stata interrotta dopo 100.000 risultati. La maggiore dimensione osservata è 29; il limite superiore dato dalla degeneracy più uno è 56. Pertanto 29 ≤ ω(G) ≤ 56, senza certificazione del massimo globale. La clique osservata comprende 29 società del sistema calcistico inglese (incluso Cardiff City), con 406 coppie collegate. La ricerca è parziale e dipende dall'ordine di enumerazione: le frequenze delle clique osservate non sono stime rappresentative della rete.

Il limite di 100.000 è stato scelto per evitare il costo potenzialmente molto elevato di una ricerca esaustiva. L'ordine interno di visita può cambiare anche a parità di grafo e parametri. Durante la revisione grafica, una nuova esecuzione ha riportato una clique di 30 nodi, mentre l'esecuzione successiva ha restituito una clique di 29 nodi con composizione differente rispetto al report originale. Il controllo conclusivo ha verificato completezza e massimalità delle due clique di 29 nodi, non quella di 30 del tentativo interrotto. Si conserva dunque il limite inferiore verificato di 29 e quello superiore teorico di 56; il valore di 30 è segnalato come osservazione non validata indipendentemente. Il report originale è stato preservato. Non è necessario cambiare l'algoritmo o certificare la clique massima globale per rispondere alla domanda descrittiva del progetto.

### 6.4 Community detection mediante Louvain
Una comunità è un insieme di nodi che mostra un'organizzazione interna delle relazioni più intensa rispetto a una struttura di riferimento. Non è richiesta la completezza, come nel caso delle clique, e la partizione assegna ogni nodo a un solo gruppo. Louvain è una procedura euristica che alterna spostamenti di nodi tra comunità, guidati dall'incremento di modularità, e aggregazioni dei gruppi così ottenuti. Nel caso orientato pesato, la funzione obiettivo confronta il peso osservato degli archi interni con il peso atteso in un modello che tiene conto delle strength entranti e uscenti. Indicando con $M=\sum_{ij}w_{ij}$ la somma dei pesi, si può scrivere

$$Q=\frac{1}{M}\sum_{i,j}\left(w_{ij}-\gamma\frac{s_i^{out}s_j^{in}}{M}\right)\delta(c_i,c_j),$$

dove $c_i$ è la comunità assegnata al nodo i, $\delta$ vale uno se le comunità coincidono e zero altrimenti, e $\gamma$ è il parametro di risoluzione. La modularità non coincide con la semplice percentuale di trasferimenti interni perché sottrae un termine atteso. In questo progetto $\gamma=1$; il seme fissato a 42 rende la configurazione riproducibile nell'ambiente adottato, senza garantire che rappresenti l'unica partizione possibile. I paesi dei campionati non sono utilizzati come input dell'algoritmo: servono all'interpretazione successiva.

Louvain è applicato al grafo orientato e pesato con resolution=1 e seed=42. L'algoritmo ottimizza euristicamente la modularità, senza garanzia di ottimo globale. La partizione comprende 14 comunità, con modularità 0,62992280. I trasferimenti interni sono 101.806 (71,93%), quelli esterni 39.731 (28,07%).

La Tabella 6.2 confronta dimensioni, paese prevalente, numero di paesi e movimenti interni delle comunità. L'identificativo numerico è assegnato dopo l'ordinamento per numerosità e non rappresenta un giudizio di qualità. Il fatto che il 71,93% dei movimenti sia interno alle comunità indica la concentrazione delle transazioni nei gruppi individuati; i restanti movimenti mostrano che la rete delle comunità non costituisce un insieme di mercati indipendenti. La modularità di circa 0,630 quantifica l'organizzazione rispetto al modello di riferimento della funzione obiettivo, ma non è una percentuale di bontà o una soglia di significatività statistica.

*Tabella 6.2 – Dimensioni, paesi prevalenti e movimenti interni delle comunità.*

| Comunità | Club | Paese più rappresentato | Quota | Paesi | Movimenti interni |
|---|---:|---|---:|---:|---:|
| C1 | 249 | Romania | 20,48% | 9 | 9.007 |
| C2 | 156 | Norway | 36,54% | 6 | 5.636 |
| C3 | 151 | England | 63,58% | 5 | 18.853 |
| C4 | 146 | United States | 21,23% | 5 | 10.139 |
| C5 | 144 | France | 44,44% | 5 | 7.955 |
| C6 | 113 | Germany | 79,65% | 3 | 7.823 |
| C7 | 93 | Poland | 38,71% | 5 | 4.685 |
| C8 | 86 | Russia | 100,00% | 1 | 5.415 |
| C9 | 83 | Italy | 98,80% | 2 | 11.741 |
| C10 | 81 | Brazil | 51,85% | 3 | 5.258 |
| C11 | 81 | Spain | 100,00% | 1 | 5.935 |
| C12 | 63 | Ukraine | 63,49% | 3 | 2.072 |
| C13 | 47 | Netherlands | 93,62% | 4 | 4.634 |
| C14 | 38 | Switzerland | 100,00% | 1 | 2.653 |

Nella Figura 6.3 ogni barra rappresenta una comunità e la sua lunghezza è il numero dei club assegnati. Il colore identifica lo stesso gruppo anche nella figura aggregata dei flussi. Il paese accanto all'identificativo è quello più rappresentato secondo le etichette del dataset, non un vincolo imposto all'algoritmo. La comunità C1 è la più grande (249 club), seguita da C2 (156) e C3 (151); la più piccola è C14 (38). Non basta la numerosità per descrivere l'intensità dei movimenti interni: C3, pur essendo meno numerosa di C1, registra 18.853 trasferimenti interni contro 9.007. Dimensione, composizione e frequenza degli scambi forniscono pertanto informazioni differenti.

![Dimensione delle comunità](risultati/dimensione_comunita.png)

*Figura 6.3 – Dimensione delle 14 comunità; il paese indicato è quello più rappresentato, non necessariamente maggioritario.*

I paesi sono associati ai club a posteriori sulla base delle osservazioni del dataset; nessun club risulta senza paese o con più paesi osservati. La quota aggregata dei paesi più rappresentati è 838/1.531 = 54,74%. Russia, Spagna e Svizzera hanno comunità interamente nazionali; C9 include 82 club italiani e ND Gorica (Slovenia). C1 raggruppa 249 club di nove paesi, soprattutto dell'Europa orientale e balcanica. C4 comprende Stati Uniti e Uruguay (31 club ciascuno), Colombia (30), Messico (28) e Cile (26); l'etichetta Stati Uniti risolve una parità, non indica una maggioranza. La categoria geografica è quella riportata dal dataset, non una verifica indipendente.

La concentrazione geografica varia notevolmente tra gruppi: C6 ha 90 club con etichetta Germania su 113, mentre C1 ha come etichetta più frequente Romania per soli 51 club su 249. L'appartenenza a un campionato può quindi coincidere in alcuni casi con una struttura di scambio interna, ma non spiega da sola la partizione. La quota aggregata del 54,74% pesa i gruppi per la rispettiva numerosità. Il dato non è la media semplice delle quote delle 14 comunità e non va interpretato come accuratezza di classificazione, poiché le comunità non sono state stimate per predire il paese.

La Figura 6.4 rappresenta una rete aggregata, nella quale ciascun nodo corrisponde a una delle 14 comunità e non a una singola società. La dimensione cresce con il numero dei club (con una dimensione minima); il colore mantiene l'identità della comunità. Le frecce indicano il verso dei trasferimenti aggregati tra gruppi e il loro spessore cresce con la frequenza. Per evitare un disegno illeggibile sono visualizzati soltanto i 25 flussi esterni più intensi. La disposizione circolare non codifica distanza geografica o vicinanza matematica: è una scelta grafica. I trasferimenti interni, pari a 101.806, non sono rappresentati come autoarchi in questa figura. Il numero di frecce visibili non costituisce quindi una misura di isolamento di una comunità; i 39.731 trasferimenti esterni complessivi sono quelli utilizzati nell'analisi. I 25 flussi selezionati comprendono 14.674 trasferimenti, come riportato nella nota della figura: circa il 36,9% dei movimenti esterni. C5, C3 e C9 compaiono in numerosi collegamenti evidenziati, mentre C2, C8, C12 e C14 non mostrano frecce nel disegno. Questo dipende dal criterio di visualizzazione, non dimostra l'assenza di relazioni esterne.

![Flussi tra comunità](risultati/rete_comunita.png)

*Figura 6.4 – Visualizzazione aggregata delle comunità e dei 25 archi intercomunitari selezionati per peso. L'assenza di un arco nel grafico non implica assenza di trasferimenti.*

### 6.5 Collegamento con le centralità
Udinese, Genoa e Chelsea appartengono al 55-core; le prime due sono nella C9, Chelsea nella C3. Sette società della top 10 per betweenness appartengono alla C1: CSKA-Sofia, Red Star, Levski Sofia, Olympiacos, CFR Cluj, FC Dinamo 1948 e Partizan. Questo dato mostra una concentrazione di nodi con elevata intermediazione nella comunità, ma non dimostra che i loro cammini minimi attraversino prevalentemente confini comunitari. La partizione rivela la coesistenza di gruppi nazionali e regionali internazionali.

L'intersezione tra core e comunità aiuta a distinguere due aspetti della struttura. L'appartenenza al core massimo richiede una soglia di grado interno nella proiezione; l'appartenenza a una comunità dipende invece dall'ottimizzazione della modularità pesata sul grafo orientato. Un club può quindi essere parte del nucleo più coeso e appartenere a gruppi diversi. Udinese e Genoa condividono C9, mentre Chelsea appartiene a C3: il ruolo centrale non è limitato a un solo gruppo. La presenza di sette società della top ten per betweenness in C1 fornisce un collegamento descrittivo tra le analisi, ma per dimostrare un ruolo di ponte tra comunità sarebbe necessario distinguere i cammini intercomunitari da quelli interni. Tale elaborazione non è stata effettuata.

## 7. Ego network

### 7.1 Definizione e metodologia
Le tre società selezionate (Juventus, Real Madrid e Manchester City) sono confrontate mediante sottografi indotti dal nodo centrale e dall'unione dei suoi predecessori e successori. Le metriche riguardano tutti i vicini; le figure mostrano soltanto i 12 partner più frequenti, ordinati per somma dei pesi nelle due direzioni, con parità risolte per ID. Il colore distingue la comunità dell'ego dalle altre; lo spessore degli archi incidenti cresce con la frequenza, con una scala di spessore comune alle tre figure.

Un'ego network è una sottorete centrata su un nodo, chiamato ego, e sui suoi vicini, chiamati alter (Parte IX, p. 73 del PDF). In questo caso il raggio è uno e l'insieme comprende sia predecessori sia successori del club. Il sottografo è indotto: vengono mantenuti anche gli archi tra gli alter, e non soltanto quelli incidenti all'ego. La densità tra soli vicini è quindi un indicatore distinto dalla densità del sottografo completo. Un vicino è reciproco se esiste un arco in entrambi i versi rispetto all'ego, mentre la quota di appartenenza alla stessa comunità è calcolata sui vicini distinti. La Tabella 7.1 confronta tutte le metriche sul sottografo completo; le figure utilizzano lo stesso criterio di selezione per evitare di rappresentare contemporaneamente centinaia di nodi e migliaia di archi. La posizione circolare dei partner non rappresenta la distanza geografica. La dimensione dei nodi evidenzia il club focale e non codifica una centralità.

*Tabella 7.1 – Confronto delle tre ego network complete.*

| Metrica | Juventus | Real Madrid | Man City |
|---|---:|---:|---:|
| Vicini distinti | 195 | 99 | 194 |
| Archi del sottografo | 8.547 | 4.006 | 9.833 |
| Densità | 0,223626 | 0,404646 | 0,259926 |
| Densità tra vicini | 0,217235 | 0,396207 | 0,253913 |
| Vicini reciproci | 134 | 63 | 132 |
| Vicini della stessa comunità | 32,82% | 35,35% | 30,41% |
| Movimenti entranti / uscenti | 528 / 572 | 194 / 224 | 344 / 374 |

Le misure della Tabella 7.1 riguardano il sottografo completo di ciascun club. Il numero di movimenti incidenti all'ego non coincide con il numero degli archi del sottografo, che comprende anche i collegamenti tra i partner. Le tre figure permettono di leggere le relazioni principali senza ridurre l'insieme utilizzato per i calcoli.

### 7.2 Juventus

La Figura 7.1 mostra il sottografo dei dodici partner più frequenti della Juventus, con il club focale al centro. I nodi dei partner riportano nome, identificativo e somma dei movimenti nelle due direzioni. Le frecce blu indicano entrate nella Juventus e quelle verde petrolio uscite, mentre gli archi grigi rappresentano relazioni tra i partner. Il nodo focale è arancione, i partner blu appartengono alla stessa comunità e quelli grigi a comunità differenti. Tutti i dodici partner rappresentati risultano della stessa comunità; ciò non vale per l'intero insieme dei 195 vicini, nel quale la quota è 32,82%. Il Genoa, con 49 movimenti complessivi, è il partner principale; Empoli (34) e Atalanta (31) seguono nella graduatoria. La Juventus registra 528 entrate e 572 uscite e possiede 134 vicini reciproci. La figura evidenzia il nucleo dei rapporti più intensi, non una rappresentazione completa dei suoi partner.

![Ego network Juventus](risultati/ego_506.png)

*Figura 7.1 – Juventus e i 12 partner principali.*

### 7.3 Real Madrid

La Figura 7.2 applica il medesimo criterio di selezione e la stessa codifica cromatica al Real Madrid. Getafe è il partner principale con 24 movimenti, seguito dal Chelsea con 13; Real Zaragoza, Sevilla ed Espanyol hanno 12 movimenti ciascuno. I valori nella parte superiore descrivono l'ego network completo: 99 vicini e 4.006 archi. Il Real Madrid ha meno partner rispetto agli altri due club, ma la densità del suo sottografo è 40,46%, e quella tra i soli vicini è 39,62%. Si osserva dunque una rete locale più compatta rispetto alle altre due, in termini di quota di archi possibili realizzati. Questo dato non dimostra una politica di mercato più efficiente, perché dipende anche dalla popolazione dei vicini e dalla dimensione della rete.

![Ego network Real Madrid](risultati/ego_418.png)

*Figura 7.2 – Real Madrid e i 12 partner principali.*

### 7.4 Manchester City

La Figura 7.3 riguarda il Manchester City. Girona emerge con 32 movimenti; seguono Sunderland e Aston Villa (14 ciascuno), Troyes e Celtic (13 ciascuno). Il sottografo completo contiene 194 vicini e 9.833 archi, più dei 8.547 della Juventus nonostante un numero di vicini quasi uguale. La densità è del 25,99%, mentre quella tra i soli vicini è del 25,39%. Anche in questo caso le frecce distinguono le direzioni e lo spessore usa la stessa scala adottata per Juventus e Real Madrid. Il valore riportato accanto a ogni partner è invece il totale in entrata e in uscita. La presenza di relazioni intense è un risultato descrittivo: non vengono analizzati eventuali rapporti societari, proprietari o accordi contrattuali.

![Ego network Manchester City](risultati/ego_281.png)

*Figura 7.3 – Manchester City e i 12 partner principali.*

### 7.5 Confronto delle tre reti locali

Il confronto nella Tabella 7.1 mostra come la numerosità dei vicini e la densità siano proprietà distinte. Juventus e Manchester City hanno quasi lo stesso numero di vicini, rispettivamente 195 e 194, ma il sottografo del City presenta più archi. Il Real Madrid ha il numero più basso di vicini e la densità più elevata. Il numero di trasferimenti incidenti all'ego è invece maggiore per la Juventus (1.100), seguita da Manchester City (718) e Real Madrid (418). Le quote di appartenenza alla stessa comunità variano dal 30,41% al 35,35%, e non coincidono con la composizione visibile dei partner principali. La selezione per intensità non costituisce infatti un campione casuale. I tre esempi illustrano perché non sia sufficiente un unico indicatore per descrivere il comportamento strutturale di una società.

## 8. Analisi comparativa della rete

### 8.1 Confronto delle reti quinquennali
Quattro grafi orientati e pesati sono ricostruiti separatamente, considerando i club attivi nel periodo. Le definizioni delle metriche sono quelle della rete completa; Louvain usa resolution 1 e seed 42, PageRank pesato usa alpha 0,85.

L'aggregazione sull'intero intervallo 2005–2024 è utile per ricostruire la rete complessiva, ma attenua i cambiamenti temporali. Il confronto per quinquenni utilizza quattro finestre disgiunte di uguale durata. I trasferimenti sono attribuiti all'anno di registrazione e ogni rete contiene soltanto i club che compaiono nel proprio periodo. In questo modo non si includono artificialmente nodi inattivi come isolati; d'altra parte, i denominatori delle metriche cambiano nel tempo. La Tabella 8.1 riporta le dimensioni delle reti, mentre la Tabella 8.2 raccoglie gli indicatori di struttura. Il controllo della somma dei movimenti nei quattro periodi restituisce 141.537, cioè il totale della rete completa. I conteggi dei nodi e degli archi non sono invece additivi, perché uno stesso club o una stessa coppia possono comparire in più quinquenni.

*Tabella 8.1 – Dimensioni e densità delle quattro reti quinquennali.*

| Periodo | Club | Archi | Movimenti | Densità |
| --- | ---: | ---: | ---: | ---: |
| 2005–09 | 1.022 | 17.504 | 25.352 | 0,016775 |
| 2010–14 | 1.060 | 23.093 | 35.978 | 0,020572 |
| 2015–19 | 1.041 | 26.140 | 39.666 | 0,024145 |
| 2020–24 | 1.047 | 27.746 | 40.541 | 0,025335 |

*Tabella 8.2 – Indicatori strutturali e modularità per quinquennio.*

| Periodo | Reciprocità | Clustering | Quota SCC | Comunità | Modularità |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2005–09 | 0,519081 | 0,221353 | 0,931507 | 14 | 0,653929 |
| 2010–14 | 0,558524 | 0,271695 | 0,969811 | 15 | 0,669416 |
| 2015–19 | 0,559296 | 0,267241 | 0,979827 | 12 | 0,629254 |
| 2020–24 | 0,564189 | 0,246305 | 0,987584 | 12 | 0,585594 |

La rete osservata diventa più densa e raggiungibile; la modularità diminuisce dopo il secondo periodo, suggerendo una separazione meno marcata dei gruppi, senza dimostrare maggiore internazionalizzazione. Le variazioni della copertura e dei club attivi limitano la comparabilità.

La Figura 8.1 mostra quattro indicatori su pannelli distinti con la stessa scala verticale, così che le variazioni non siano amplificate artificialmente da assi molto ristretti. La reciprocità passa da 0,519 a 0,564; la quota dei nodi nella maggiore SCC cresce da 0,932 a 0,988. Il clustering orientato raggiunge il massimo nel secondo periodo (0,272) e poi scende a 0,246. La modularità ha il massimo nel 2010–2014 (0,669) e nell'ultimo periodo vale 0,586. Le curve descrivono pertanto una crescente raggiungibilità della rete osservata, ma non un aumento uniforme di tutti gli indicatori di coesione. La numerosità delle comunità e l'insieme dei club possono variare: il confronto non segue una popolazione fissa.

![Confronto temporale](risultati/confronto_temporale.png)

*Figura 8.1 – Indicatori strutturali nei quattro quinquenni.*

### 8.2 Evoluzione del PageRank

Per confrontare le posizioni PageRank si usa il rango relativo 100(n-r)/(n-1), con r rango decrescente medio in caso di parità e n numero di club attivi. Non è il punteggio PageRank.

*Tabella 8.3 – Rango relativo di PageRank nei quattro periodi.*

| Club | 2005–09 | 2010–14 | 2015–19 | 2020–24 |
|---|---:|---:|---:|---:|
| Juventus | 98,43 | 99,53 | 99,81 | 89,39 |
| Real Madrid | 77,77 | 43,53 | 56,54 | 43,69 |
| Man City | 89,81 | 93,01 | 95,00 | 91,30 |

L'ordinamento relativo risolve un problema di comparabilità: PageRank è normalizzato in modo che la somma dei punteggi di una rete sia uno, quindi cambiando il numero di nodi e la struttura dei flussi cambia anche la distribuzione dei valori. Il rango relativo, mostrato nella Tabella 8.3, riporta le posizioni su una scala comune da 0 a 100. Non elimina però le differenze nella composizione della rete né la dipendenza dalla copertura della fonte. Un valore 100 identifica il primo classificato in assenza di parità; se due società hanno lo stesso punteggio si utilizza il rango medio. Nessuno dei tre club selezionati è assente nei quattro periodi osservati.

La Figura 8.2 rappresenta il rango relativo di Juventus, Real Madrid e Manchester City nei quattro periodi. Valori vicini a 100 indicano una posizione prossima al primo posto; non sono probabilità PageRank, percentuali di trasferimenti o misure del valore della rosa. La Juventus si colloca oltre 98 nei primi tre quinquenni e scende a 89,39 nell'ultimo. Il Manchester City rimane sopra 89 e termina a 91,30, superando la Juventus nell'ultimo periodo. Il Real Madrid, dopo il valore iniziale di 77,77, si colloca più in basso nella graduatoria relativa. Il confronto è utile per evidenziare cambiamenti di posizione rispetto ai club attivi, ma non spiega perché questi avvengano.

![Ranghi PageRank](risultati/pagerank_temporale.png)

*Figura 8.2 – Posizione relativa dei tre club.*

### 8.3 Sensibilità ai prestiti
Si escludono i movimenti la cui dicitura fee contiene loan, inclusi i rientri identificati; importi ignoti e non classificati restano. Sono rimossi 64.733 record (45,74%).

I prestiti e i rientri sono parte integrante della rete completa perché rappresentano mobilità tra società, ma possono generare collegamenti differenti da quelli associati a trasferimenti permanenti. Si considera quindi un secondo scenario con la medesima costruzione del grafo e i medesimi parametri degli algoritmi, eliminando soltanto i record riconosciuti dalle diciture del campo fee. Il confronto non costituisce la ricostruzione esaustiva di un mercato senza prestiti: la qualità della classificazione dipende dalle informazioni disponibili. Le 13 diciture mancanti e gli importi ignoti sono conservati. La Tabella 8.4 confronta la dimensione e le proprietà delle due reti.

*Tabella 8.4 – Confronto con e senza prestiti identificati.*

| Metrica | Completa | Senza prestiti identificati |
|---|---:|---:|
| Club | 1.531 | 1.527 |
| Archi | 70.069 | 49.208 |
| Movimenti | 141.537 | 76.804 |
| Densità | 0,029913 | 0,021117 |
| Reciprocità | 0,626154 | 0,380954 |
| Clustering | 0,359267 | 0,280736 |
| Quota SCC | 0,975833 | 0,946300 |
| Comunità | 14 | 12 |
| Modularità | 0,629923 | 0,615412 |

La reciprocità diminuisce di 24,52 punti percentuali. La struttura è quindi sensibile all'inclusione dei prestiti identificati. Il confronto non identifica effetti causali e cambia anche l'insieme dei club attivi.

L'esclusione riduce i movimenti da 141.537 a 76.804 e il numero di archi da 70.069 a 49.208, ma comporta la perdita di soli quattro club attivi. Una relazione può rimanere presente anche se parte del suo peso è stata eliminata; perciò la riduzione degli archi non coincide con quella dei trasferimenti. La minore reciprocità è la variazione strutturale più evidente tra gli indicatori rappresentati. Il numero delle comunità si riduce da 14 a 12 e la quota della maggiore SCC scende dal 97,58% al 94,63%. I gruppi sono ricalcolati e non devono essere interpretati come una corrispondenza uno-a-uno tra le partizioni dei due scenari.

La Figura 8.3 confronta gli indicatori della rete completa (blu) e della rete dopo l'esclusione delle diciture di prestito (arancione). Le barre affiancate sono sulla stessa scala da zero a uno e i valori sono arrotondati a tre decimali. La reciprocità presenta la variazione maggiore: da 0,626 a 0,381. Il clustering orientato passa da 0,359 a 0,281, mentre la densità scende da 0,030 a 0,021. La modularità, al contrario, varia più modestamente, da 0,630 a 0,615. Il risultato è compatibile con il ruolo strutturale di movimenti che possono generare collegamenti in entrambe le direzioni; l'analisi non abbina però ogni prestito al relativo rientro e non identifica il meccanismo causale.

![Confronto prestiti](risultati/confronto_prestiti.png)

*Figura 8.3 – Sensibilità degli indicatori all'esclusione dei prestiti identificati.*

## 9. Conclusioni e limiti

### 9.1 Discussione dei risultati

La rete aggregata dei trasferimenti 2005–2024 comprende 1.531 società, 70.069 archi orientati e 141.537 movimenti. La densità del 2,99% coesiste con una componente fortemente connessa che comprende il 97,58% dei nodi, distanze medie contenute e una reciprocità del 62,62%. Le frequenze dei trasferimenti sono eterogenee: il 61,77% degli archi ha peso unitario.

Le centralità distinguono tre ruoli: Udinese per ampiezza delle relazioni e intermediazione strutturale, Genoa per intensità dei movimenti e PageRank pesato, Chelsea per eigenvector non pesata. Il 55-core comprende 291 club; la ricerca parziale delle clique individua un gruppo di 29 società senza certificare il massimo globale. Louvain identifica 14 comunità con modularità 0,6299 e il 71,93% dei movimenti interni. I raggruppamenti comprendono sia sistemi nazionali sia aggregazioni internazionali.

Le domande poste nell'introduzione trovano risposte complementari. In primo luogo, la rete osservata è sparsa rispetto alle relazioni teoricamente possibili ma ampiamente raggiungibile nella sua componente dominante. In secondo luogo, la centralità non è un concetto univoco: Udinese, Genoa e Chelsea emergono con criteri diversi, e i punteggi non devono essere usati come valutazioni sportive. In terzo luogo, il core massimo e la partizione in comunità rivelano una struttura coesa che convive con relazioni tra gruppi; l'attributo del paese contribuisce all'interpretazione senza essere un vincolo del modello. Infine, il confronto temporale e quello sui prestiti mostrano che le proprietà osservate dipendono dalla finestra e dalla definizione delle transazioni considerate.

### 9.2 Limitazioni metodologiche

I risultati dipendono dalla copertura della fonte: l’autore seleziona 50 campionati ed esclude osservazioni prive di informazioni essenziali, tra cui il valore di mercato. Non rappresentano dunque necessariamente tutti i trasferimenti mondiali. Il campo country indica il paese del campionato secondo il dizionario dell’autore, non necessariamente la sede geografica del club. Le etichette nazionali delle comunità vanno interpretate in questo senso. L’esclusione dei prestiti e rientri identificati riduce la reciprocità dal 62,62% al 38,10%; l’aggregazione ventennale non conserva la successione cronologica degli eventi. Le centralità non misurano il successo sportivo né dimostrano causalità. Louvain è euristico e l’enumerazione parziale delle clique dipende dall’ordine di visita. Il confronto quinquennale evidenzia maggiore densità e raggiungibilità della rete osservata; le ego network mostrano differenze locali tra i tre club selezionati. Non sono state valutate scelte alternative dei pesi né la stabilità di Louvain al variare del seed.

### 9.3 Riproducibilità e revisione finale

La pipeline utilizza gli otto script descritti nel README, nell'ordine: controllo del dataset, preprocessing, costruzione del GraphML, analisi strutturale, centralità, strutture e comunità, ego network e scenari. Il modulo `stile_grafici.py` definisce la configurazione condivisa delle figure e non introduce ulteriori algoritmi. L'ambiente di riferimento è Python 3.12.10 su Windows, con NetworkX 3.7, Pandas 3.1.2, Matplotlib 3.11.2, SciPy 1.18.1 e NumPy 2.5.5. Le versioni complete delle dipendenze sono fissate in `requirements.txt`. I dati originali e gli artefatti rigenerabili rimangono esclusi da Git, ma sono necessari alla riesecuzione delle fasi che li utilizzano.

La verifica originaria del 6 dicembre 2026 è stata eseguita da una copia separata del repository al commit `e3a9839`, con un nuovo ambiente virtuale e il solo CSV originale. Le dipendenze sono state installate da `requirements.txt` e `pip check` non ha rilevato incompatibilità. L'esecuzione sequenziale degli otto script, con `PYTHONHASHSEED=42`, è terminata in 2 minuti e 54,36 secondi, senza comprendere clonazione e installazione. Sei report su sette coincidevano nel confronto testuale; il report delle comunità differiva soltanto nella ricerca parziale delle clique (1.128 clique di dimensione 29 rispetto alle 1.944 originali, massimo osservato invariato). Non sono stati confrontati byte per byte tutti i CSV e PNG della prova originaria. Il tempo è indicativo e dipende dall'hardware. Nella revisione grafica successiva sono state rigenerate tutte le 18 figure sul dataset e sul grafo originali attraverso sei procedure isolate in cartelle temporanee. Gli hash SHA-256 iniziali e successivi confermano che il dataset, i CSV di preprocessing, il GraphML, i cinque CSV dei risultati e i sette report conservati sono rimasti identici. Le nuove esecuzioni hanno prodotto risultati coincidenti, fatta eccezione per l'ordine dell'enumerazione parziale delle clique, gestito come illustrato nella sezione 6.3. Non sono state introdotte nuove metriche, modifiche del preprocessing o dei parametri degli algoritmi.

Il confronto dei due inventari registra 49 file iniziali e 50 dopo la revisione grafica, senza duplicati SHA-256 né nomi ripetuti; l'unico nuovo file permanente della fase grafica è il modulo condiviso. La riscrittura della relazione integra le stesse figure e i risultati verificati, con una numerazione per capitolo. I sorgenti, gli artefatti e le istruzioni consentono di ricondurre ogni risultato alla relativa elaborazione. Una nuova esecuzione integrale finale nell'ambiente di consegna rimane distinta dalle verifiche per fase e deve essere conclusa prima della consegna ufficiale. Il repository è disponibile all’indirizzo https://github.com/DaniloLaPalombara/DataScience, nella cartella `progetto-2-football-transfer-network`.

## Riferimenti bibliografici
- Domenico Ursino, *Corso di Data Science – Parte IX: Social Network Analysis*, materiale didattico del corso (143 pagine PDF).
- Consegna ufficiale dei progetti del corso di Data Science.
- Tiago Cumetti, *Football Transfers Dataset (2005–2024)*, Zenodo, DOI: https://doi.org/10.5281/zenodo.17921143. Documentazione dell’autore: https://github.com/TiagoCumetti/football_transfers_dataset (consultata il 6 dicembre 2026). Il README dichiara licenza CC BY 4.0, 50 campionati nazionali, 41.734 calciatori e dati raccolti da Transfermarkt. La scheda Zenodo non è stata consultabile direttamente durante questa verifica.
- NetworkX, documentazione: https://networkx.org/documentation/stable/

- Tesine di esempio del corso, *Social Network Analysis della saga “Harry Potter” tramite la libreria NetworkX* e *Il Calcio come Rete Sociale*, A.A. 2024–2025 (riferimenti di struttura e metodologia).

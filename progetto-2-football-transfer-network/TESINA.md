# Football Transfer Network Analysis

Università Politecnica delle Marche – Corso di Data Science

Progetto 2 – Social Network Analysis

*Versione per revisione finale, 6 dicembre 2026*

## 1. Introduzione
La Social Network Analysis (SNA) studia le relazioni tra entità attraverso gli strumenti della teoria dei grafi. Nel mercato calcistico, il trasferimento di un calciatore stabilisce una relazione direzionale tra la società di provenienza e quella di destinazione. L'aggregazione di queste relazioni permette di studiare il mercato non soltanto attraverso le singole operazioni, ma anche attraverso la struttura complessiva delle connessioni tra società.

L'obiettivo del progetto è individuare le società maggiormente centrali, distinguere l'ampiezza delle loro relazioni dall'intensità dei trasferimenti e studiare le strutture e le comunità della rete. L'analisi è stata realizzata in Python mediante NetworkX, utilizzando una sola tipologia di nodi e una sola tipologia di archi.

## 2. Dataset
Il dataset selezionato è contenuto nel file `football_transfers_data.csv`, di dimensione pari a 60.222.838 byte. L'intestazione comprende 48 variabili, relative ai calciatori, alle società di provenienza e destinazione, ai campionati, alle informazioni temporali e alle caratteristiche economiche dei trasferimenti.

Per la costruzione della rete assumono particolare importanza gli identificativi delle società (`source_club_id`, `target_club_id`), accompagnati dalle rispettive denominazioni. I campi temporali e la chiave del trasferimento saranno utilizzati per i controlli di qualità. I primi record mostrano trasferimenti gratuiti, prestiti e rientri da prestiti: la loro gestione è descritta nella fase di preprocessing.

La fonte di acquisizione indicata è Zenodo (https://doi.org/10.5281/zenodo.17921143). La copertura temporale e il numero di osservazioni sono verificati nel seguito; la documentazione dell’autore conferma la provenienza da Transfermarkt e dichiara la licenza CC BY 4.0. Il nome locale del CSV differisce da quello indicato nel README; la corrispondenza dei conteggi è verificata, non quella dell’impronta digitale.

### 2.1 Analisi esplorativa
Il dataset comprende 141.538 osservazioni e 48 variabili, distribuite nei venti anni dal 2005 al 2024. Non sono presenti duplicati integrali né chiavi di trasferimento duplicate o mancanti. Gli identificativi delle società e le relative denominazioni sono completi. I soli campi con valori mancanti sono `fee` (13) e `fee_cleaned` (75.472, 53,32%). Poiché il peso degli archi rappresenta la frequenza dei trasferimenti, tali lacune non richiedono imputazione né eliminazione delle osservazioni.

La verifica degli identificativi ha rilevato 1.531 ID distinti, di cui 938 associati a più denominazioni; inoltre dieci denominazioni sono associate a più ID. Si utilizzano pertanto gli identificativi come chiavi dei nodi, evitando la frammentazione dovuta alle varianti dei nomi e la fusione dovuta alle omonimie.

### 2.2 Preprocessing
Sono state selezionate 14 variabili pertinenti. L'unico record escluso riguarda un movimento dalla società G. Bordeaux a FC Girondins Bordeaux, entrambe identificate dall'ID 40, nell'estate 2023. Tale osservazione genererebbe un autoarco e non rappresenta una relazione fra club distinti. Restano 141.537 trasferimenti, 1.531 ID e 70.069 coppie ordinate distinte. Per ciascun club viene selezionata la denominazione più frequente tra gli estremi delle osservazioni valide; le parità sono risolte privilegiando la lunghezza e quindi l'ordine alfabetico. Il file originale non viene modificato.

Sono mantenuti anche prestiti e rientri, poiché l'obiettivo è la mobilità tra società, non la sola compravendita. I controlli euristici non hanno segnalato entità non societarie o anomalie di codifica nelle denominazioni agli estremi, senza tuttavia garantire una validazione esaustiva.

### 2.3 Distribuzione dei trasferimenti

![Trasferimenti registrati per anno](risultati/trasferimenti_per_anno.png)

*Figura 1 – Numero di trasferimenti validi per anno.*

Il numero di osservazioni cresce da 3.862 nel 2005 a 8.241 nel 2024, raggiungendo il massimo nel 2022 (8.435). Nel 2020 si rileva una diminuzione rispetto al 2019. La distribuzione descrive i trasferimenti registrati nella fonte: non consente di separare l'evoluzione effettiva del mercato da eventuali variazioni nella copertura dei dati.

![Tipologie di trasferimento](risultati/tipologie_trasferimenti.png)

*Figura 2 – Distribuzione delle categorie ricavate dal campo fee.*

| Categoria | Numero |
|---|---:|
| Trasferimenti gratuiti | 40.987 |
| Altro / importo non classificato | 35.804 |
| Prestiti | 33.104 |
| Rientri da prestito | 31.629 |
| Mancante | 13 |
| Totale | 141.537 |

Prestiti e rientri costituiscono complessivamente il 45,74% delle osservazioni valide. Le categorie sono ricavate mediante regole testuali sul campo `fee`; la categoria residuale comprende anche valori economici ignoti e non può essere interpretata come insieme di sole cessioni a pagamento.

## 3. Costruzione della rete
La rete è rappresentata come un grafo orientato e pesato $G=(V,E,w)$, dove $V$ rappresenta le società calcistiche, $E$ le coppie ordinate di società collegate da almeno un trasferimento valido e $w(i,j)$ il numero di tali trasferimenti dalla società $i$ alla società $j$. Gli identificativi dei club consentono di distinguere le entità indipendentemente da eventuali variazioni nelle denominazioni, previa verifica della loro coerenza.

Il numero di archi rappresenta quindi il numero di relazioni direzionali distinte, mentre la somma dei pesi rappresenta il numero di trasferimenti inclusi nella rete. La scelta delle metriche terrà conto della differenza tra frequenza e distanza.

### 3.1 Implementazione e verifica
La rete è stata costruita con `nx.DiGraph`, aggregando i trasferimenti per coppia ordinata di identificativi. Ogni nodo possiede una denominazione rappresentativa (`nome`); ogni arco ha un peso intero positivo (`weight`). Il grafo è stato salvato in formato GraphML e riletto, verificando orientamento, attributi nodali e pesi degli archi.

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

## 4. Analisi delle proprietà strutturali
### 4.1 Dimensione e densità
La densità del grafo orientato privo di autoarchi è $D=m/[n(n-1)]$. Con 1.531 nodi e 70.069 archi, si ottiene 0,02991295 (2,99%). La rete è relativamente sparsa rispetto al grafo completo. La proiezione non orientata contiene 48.132 archi e ha densità 0,04109579.

### 4.2 Grado e intensità dei trasferimenti
Il grado entrante e quello uscente misurano il numero di società distinte rispettivamente di provenienza e destinazione; il grado totale è la loro somma e può contare due volte un vicino reciproco. La strength è invece la somma dei pesi degli archi incidenti nella direzione considerata.

| Statistica | Grado in | Grado out | Grado totale | Strength in | Strength out |
|---|---:|---:|---:|---:|---:|
| Media | 45,77 | 45,77 | 91,53 | 92,45 | 92,45 |
| Mediana | 34 | 31 | 66 | 60 | 56 |
| Deviazione standard campionaria | 39,78 | 43,22 | 82,58 | 94,49 | 101,70 |
| Massimo | 223 | 217 | 440 | 656 | 701 |

![Distribuzione dei gradi](risultati/distribuzione_gradi.png)

*Figura 3 – Distribuzione dei gradi entranti e uscenti.*

Le distribuzioni sono asimmetriche a destra, con numerose società a basso grado e pochi club molto connessi. L'Udinese Calcio presenta i massimi gradi entrante (223) e uscente (217), seguita per grado totale da SL Benfica (416) e Olympiacos (405). Il Genoa detiene invece le massime strength entrante (656) e uscente (701). I risultati distinguono l'ampiezza delle relazioni dall'intensità dei movimenti, che includono prestiti e rientri. La somma dei gradi entranti e quella degli uscenti coincidono entrambe con il numero di archi; le due somme delle strength coincidono con il numero di trasferimenti.

### 4.3 Distribuzione dei pesi
![Distribuzione dei pesi](risultati/distribuzione_pesi.png)

*Figura 4 – Frequenze dei pesi degli archi, asse verticale logaritmico.*

Il peso medio è 2,0200, la mediana è 1 e il massimo è 102. Sono presenti 43.281 archi di peso unitario (61,77%). I collegamenti più intensi sono NK Lokomotiva → GNK Dinamo Zagreb (102), GNK Dinamo Zagreb → NK Lokomotiva (87), Udinese Calcio → Watford FC (52) e Watford FC → Udinese Calcio (44). La concentrazione degli scambi suggerisce relazioni preferenziali, senza permettere di identificarne le cause. La forma della distribuzione non costituisce una prova di legge di potenza.

### 4.4 Componenti connesse e distanze
![Componenti fortemente connesse](risultati/componenti_forti.png)

*Figura 5 – Dimensioni delle componenti fortemente connesse, asse verticale logaritmico.*

L'unica WCC comprende tutti i 1.531 nodi. Le 38 SCC sono costituite da una componente dominante di 1.494 club (97,58%) e 37 componenti singole. Queste ultime non sono nodi isolati: tre club hanno grado entrante nullo e 34 grado uscente nullo, ma tutti hanno grado totale positivo. La raggiungibilità è strutturale, non cronologica.

| Ambito del calcolo | Nodi | Distanza media | Diametro |
|---|---:|---:|---:|
| Maggiore SCC orientata | 1.494 | 2,567993 | 6 |
| Proiezione non orientata della WCC | 1.531 | 2,409122 | 5 |

Le distanze minime sono calcolate esattamente tramite BFS senza pesi, poiché una frequenza non è una distanza. La maggiore SCC consente di considerare tutte le coppie ordinate al suo interno, escludendo le distanze da un nodo a se stesso. Il diametro è la massima distanza minima. Nella proiezione non orientata i cammini non devono rispettare il verso degli archi; il confronto è descrittivo, in quanto gli insiemi di nodi differiscono.

### 4.5 Reciprocità e clustering
La reciprocità è la quota di archi per cui esiste l'arco inverso. Si rilevano 43.874 archi reciproci, equivalenti a 21.937 coppie bidirezionali, e una reciprocità del 62,62%. L'inclusione dei prestiti e dei rientri potrebbe contribuire al risultato, ma non ne dimostra la causa.

Il clustering medio non pesato vale 0,359267 nel grafo orientato e 0,380584 nella proiezione non orientata. Quest'ultimo misura, per ogni nodo, la frazione di collegamenti esistenti tra i suoi vicini rispetto a quelli possibili, con valore zero per meno di due vicini; il risultato globale riportato è la media dei coefficienti locali. La variante orientata tiene conto delle configurazioni direzionali dei triangoli. La combinazione di distanze brevi e clustering apprezzabile motiva l'analisi delle strutture locali e delle comunità, ma non dimostra formalmente la proprietà small-world senza un confronto con reti di riferimento.

## 5. Misure di centralità

### 5.1 Impostazione metodologica
Le misure di centralità consentono di distinguere ruoli differenti nella rete dei trasferimenti. Il grafo orientato completo è utilizzato per grado, closeness, betweenness e PageRank. Per l'eigenvector si considera la maggiore componente fortemente connessa, di 1.494 nodi, ottenendo una soluzione positiva univoca a meno della normalizzazione. Le altre 37 società non ricevono un punteggio eigenvector in questa configurazione. Il peso è una frequenza di trasferimenti e non viene utilizzato come distanza.

### 5.2 Centralità di grado e strength
Le centralità entrante e uscente sono rispettivamente $k_i^{in}/(n-1)$ e $k_i^{out}/(n-1)$; la centrale di grado totale è la loro somma e può teoricamente superare uno in un grafo orientato. La strength è invece la somma dei pesi degli archi incidenti nella direzione considerata. Udinese occupa la prima posizione per grado entrante (223), uscente (217) e totale (440). Genoa domina per strength entrante (656) e uscente (701). Si distingue così l'ampiezza delle relazioni dall'intensità dei movimenti.

### 5.3 Closeness centrality
La closeness entrante è calcolata sui cammini minimi verso il nodo; quella uscente sul grafo con archi invertiti. Indicando con r il numero di altri nodi raggiungibili nella direzione considerata, la correzione Wasserman-Faust è $(r/(n-1))(r/\sum_j d_j)$, con valore zero se r=0. L'Udinese risulta prima in entrambe le configurazioni (0,49601748 e 0,50547459), evidenziando la propria vicinanza strutturale agli altri club.

![Closeness entrante e uscente](risultati/closeness.png)

*Figura 6 – Prime dieci società per closeness nelle due direzioni.*

### 5.4 Betweenness, eigenvector e PageRank
La betweenness somma, per le coppie ordinate di nodi distinti dal nodo osservato, la quota dei cammini minimi che lo attraversano, assegnando contributo nullo alle coppie non raggiungibili. È calcolata esattamente con l'algoritmo di Brandes e normalizzata per $(n-1)(n-2)$. L'Udinese è prima (0,01184202), seguita da CSKA-Sofia (0,01061107) e Red Star (0,00956471). La presenza di società dell'Europa orientale nelle prime posizioni motiva l'approfondimento delle comunità, senza dimostrare un ruolo effettivo nelle trattative.

L'eigenvector non pesata considera ricorsivamente la centralità dei predecessori, secondo $x_i=\lambda^{-1}\sum_j A_{ji}x_j$. Il Chelsea guida la graduatoria (0,10037812), seguito da Fulham e Benfica. Cinque club inglesi figurano nella top ten; Udinese è nona.

Il PageRank pesato distribuisce il punteggio lungo gli archi in proporzione ai pesi uscenti, con fattore di damping 0,85 e gestione standard dei nodi senza uscite. Genoa è primo (0,00321981), seguito da Udinese (0,00293559) e Olympiacos (0,00292978). Sette club italiani figurano nella top ten. Il confronto con eigenvector risente sia dei pesi sia della diversa formulazione e dell'insieme dei nodi considerato: non è un esperimento che isola l'effetto dei pesi.

![Centralità avanzate](risultati/centralita_avanzate.png)

*Figura 7 – Graduatorie di betweenness, eigenvector e PageRank pesato; le scale sono specifiche per ciascuna metrica.*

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

### 5.5 Confronto delle graduatorie
Il coefficiente di Spearman misura la concordanza monotona tra i ranghi. Il confronto è svolto sui 1.494 nodi con tutte le otto misure disponibili, senza ricalcolare le altre centralità sulla sola SCC.

![Correlazioni delle centralità](risultati/correlazioni_centralita.png)

*Figura 8 – Matrice di correlazione di Spearman sui nodi comuni.*

Tutte le correlazioni sono positive, comprese tra 0,7838 e 0,9935 escludendo la diagonale. Le relazioni più forti riguardano il grado totale e le sue componenti, anche per la loro dipendenza algebrica. Closeness entrante e uscente presentano correlazione 0,9612; betweenness e PageRank 0,9305. Eigenvector e betweenness presentano la correlazione minore (0,7838), pur mantenendo una forte associazione positiva. Le parità teoriche dei gradi devono essere lette sui conteggi interi, poiché l'aritmetica in virgola mobile può introdurre minime differenze nei ranghi.

### 5.6 Sintesi e limiti
Emergono tre profili: Udinese per ampiezza, vicinanza e intermediazione strutturale; Genoa per intensità dei movimenti e PageRank; Chelsea per centralità ricorsiva non pesata. Olympiacos compare nelle prime cinque posizioni di tutte le otto misure. La concordanza generale delle graduatorie non elimina le differenze tra le prime posizioni. Le misure descrivono il mercato rappresentato dal dataset, non la qualità sportiva, la ricchezza dei club o la causalità dei trasferimenti. Le verifiche sui CSV confermano la coerenza dei gradi, la normalizzazione e la matrice delle correlazioni.

## 6. Strutture locali e comunità

### 6.1 Censimento delle triadi
Il censimento esatto sul grafo orientato distingue 16 configurazioni di sottografi indotti da tre nodi. Su 596.929.245 terne, 528.027.345 sono di tipo 003, 35.352.256 di tipo 012 e 29.310.026 di tipo 102; le restanti 4.239.618 (0,71%) sono debolmente connesse.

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

![Triadi connesse](risultati/triadi.png)

*Figura 9 – Frequenze delle 13 configurazioni debolmente connesse.*

Le configurazioni 111U, 111D e 201, tutte contenenti almeno una diade reciproca, costituiscono il 62,10% delle triadi connesse. Le triadi 300 sono 127.305. Non è stato applicato un modello nullo: le frequenze non dimostrano una sovrarappresentazione statistica di motivi.

### 6.2 K-core
La decomposizione sulla proiezione non orientata individua un core massimo di ordine 55, con 291 nodi (19,01%) e 13.078 archi. Ogni nodo ha almeno 55 vicini all'interno del nucleo. La densità del nucleo è 0,30994, contro 0,04110 della proiezione completa.

![Distribuzione dei core number](risultati/distribuzione_core.png)

*Figura 10 – Distribuzione del core number.*

### 6.3 Clique
L'enumerazione delle clique massimali sulla proiezione non orientata è stata interrotta dopo 100.000 risultati. La maggiore dimensione osservata è 29; il limite superiore dato dalla degeneracy più uno è 56. Pertanto 29 ≤ ω(G) ≤ 56, senza certificazione del massimo globale. La clique osservata comprende 29 società del sistema calcistico inglese (incluso Cardiff City), con 406 coppie collegate. La ricerca è parziale e dipende dall'ordine di enumerazione: le frequenze delle clique osservate non sono stime rappresentative della rete.

### 6.4 Community detection
Louvain è applicato al grafo orientato e pesato con resolution=1 e seed=42. L'algoritmo ottimizza euristicamente la modularità, senza garanzia di ottimo globale. La partizione comprende 14 comunità, con modularità 0,62992280. I trasferimenti interni sono 101.806 (71,93%), quelli esterni 39.731 (28,07%).

| Comunità | Club | Paese più rappresentato | Quota | Paesi | Movimenti interni |
|---|---:|---|---:|---:|---:|
| C1 | 249 | Romania | 20.48% | 9 | 9007 |
| C2 | 156 | Norway | 36.54% | 6 | 5636 |
| C3 | 151 | England | 63.58% | 5 | 18853 |
| C4 | 146 | United States | 21.23% | 5 | 10139 |
| C5 | 144 | France | 44.44% | 5 | 7955 |
| C6 | 113 | Germany | 79.65% | 3 | 7823 |
| C7 | 93 | Poland | 38.71% | 5 | 4685 |
| C8 | 86 | Russia | 100.00% | 1 | 5415 |
| C9 | 83 | Italy | 98.80% | 2 | 11741 |
| C10 | 81 | Brazil | 51.85% | 3 | 5258 |
| C11 | 81 | Spain | 100.00% | 1 | 5935 |
| C12 | 63 | Ukraine | 63.49% | 3 | 2072 |
| C13 | 47 | Netherlands | 93.62% | 4 | 4634 |
| C14 | 38 | Switzerland | 100.00% | 1 | 2653 |

![Dimensione delle comunità](risultati/dimensione_comunita.png)

*Figura 11 – Dimensione delle 14 comunità; il paese indicato è quello più rappresentato, non necessariamente maggioritario.*

I paesi sono associati ai club a posteriori sulla base delle osservazioni del dataset; nessun club risulta senza paese o con più paesi osservati. La quota aggregata dei paesi più rappresentati è 838/1.531 = 54,74%. Russia, Spagna e Svizzera hanno comunità interamente nazionali; C9 include 82 club italiani e ND Gorica (Slovenia). C1 raggruppa 249 club di nove paesi, soprattutto dell'Europa orientale e balcanica. C4 comprende Stati Uniti e Uruguay (31 club ciascuno), Colombia (30), Messico (28) e Cile (26); l'etichetta Stati Uniti risolve una parità, non indica una maggioranza. La categoria geografica è quella riportata dal dataset, non una verifica indipendente.

![Flussi tra comunità](risultati/rete_comunita.png)

*Figura 12 – Visualizzazione aggregata delle comunità e dei 25 archi intercomunitari selezionati per peso. L'assenza di un arco nel grafico non implica assenza di trasferimenti.*

### 6.5 Collegamento con le centralità
Udinese, Genoa e Chelsea appartengono al 55-core; le prime due sono nella C9, Chelsea nella C3. Sette società della top 10 per betweenness appartengono alla C1: CSKA-Sofia, Red Star, Levski Sofia, Olympiacos, CFR Cluj, FC Dinamo 1948 e Partizan. Questo dato mostra una concentrazione di nodi con elevata intermediazione nella comunità, ma non dimostra che i loro cammini minimi attraversino prevalentemente confini comunitari. La partizione rivela la coesistenza di gruppi nazionali e regionali internazionali.

## 7. Approfondimenti comparativi

### 7.1 Ego network
Le tre società selezionate (Juventus, Real Madrid e Manchester City) sono confrontate mediante sottografi indotti dal nodo centrale e dall'unione dei suoi predecessori e successori. Le metriche riguardano tutti i vicini; le figure mostrano soltanto i 12 partner più frequenti, ordinati per somma dei pesi nelle due direzioni, con parità risolte per ID. Il colore distingue la comunità dell'ego dalle altre; lo spessore degli archi incidenti cresce con la frequenza, con normalizzazione separata per figura.

| Metrica | Juventus | Real Madrid | Man City |
|---|---:|---:|---:|
| Vicini distinti | 195 | 99 | 194 |
| Archi del sottografo | 8547 | 4006 | 9833 |
| Densità | 0,223626 | 0,404646 | 0,259926 |
| Densità tra vicini | 0,217235 | 0,396207 | 0,253913 |
| Vicini reciproci | 134 | 63 | 132 |
| Vicini della stessa comunità | 32,82% | 35,35% | 30,41% |
| Movimenti entranti / uscenti | 528 / 572 | 194 / 224 | 344 / 374 |

La Juventus presenta 1100 movimenti, contro 418 del Real Madrid e 718 del Manchester City. I partner più frequenti sono rispettivamente Genoa (49), Getafe (24) e Girona (32). Il Real Madrid ha meno vicini ma una rete locale più densa; la densità dipende anche dalla dimensione del sottografo. Tutti i 12 partner mostrati della Juventus appartengono alla stessa comunità, ma ciò vale solo per il 32,82% dei suoi vicini complessivi. I grafici non consentono di dedurre rapporti proprietari o causali.

![Ego network Juventus](risultati/ego_506.png)

*Figura 13 – Juventus e i 12 partner principali.*

![Ego network Real Madrid](risultati/ego_418.png)

*Figura 14 – Real Madrid e i 12 partner principali.*

![Ego network Manchester City](risultati/ego_281.png)

*Figura 15 – Manchester City e i 12 partner principali.*

### 7.2 Confronto delle reti quinquennali
Quattro grafi orientati e pesati sono ricostruiti separatamente, considerando i club attivi nel periodo. Le definizioni delle metriche sono quelle della rete completa; Louvain usa resolution 1 e seed 42, PageRank pesato usa alpha 0,85.

| Periodo | Club | Archi | Movimenti | Densità | Reciprocità | Clustering | Quota SCC | Comunità | Modularità |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2005–09 | 1022 | 17504 | 25352 | 0,016775 | 0,519081 | 0,221353 | 0,931507 | 14 | 0,653929 |
| 2010–14 | 1060 | 23093 | 35978 | 0,020572 | 0,558524 | 0,271695 | 0,969811 | 15 | 0,669416 |
| 2015–19 | 1041 | 26140 | 39666 | 0,024145 | 0,559296 | 0,267241 | 0,979827 | 12 | 0,629254 |
| 2020–24 | 1047 | 27746 | 40541 | 0,025335 | 0,564189 | 0,246305 | 0,987584 | 12 | 0,585594 |

La rete osservata diventa più densa e raggiungibile; la modularità diminuisce dopo il secondo periodo, suggerendo una separazione meno marcata dei gruppi, senza dimostrare maggiore internazionalizzazione. Le variazioni della copertura e dei club attivi limitano la comparabilità.

![Confronto temporale](risultati/confronto_temporale.png)

*Figura 16 – Indicatori strutturali nei quattro quinquenni.*

Per confrontare le posizioni PageRank si usa il rango relativo 100(n-r)/(n-1), con r rango decrescente medio in caso di parità e n numero di club attivi. Non è il punteggio PageRank.

| Club | 2005–09 | 2010–14 | 2015–19 | 2020–24 |
|---|---:|---:|---:|---:|
| Juventus | 98,43 | 99,53 | 99,81 | 89,39 |
| Real Madrid | 77,77 | 43,53 | 56,54 | 43,69 |
| Man City | 89,81 | 93,01 | 95,00 | 91,30 |

La Juventus scende nell'ultimo periodo, mentre il Manchester City mantiene ranghi relativamente elevati. Il Real Madrid mostra ranghi inferiori e più variabili; non si tratta di una misura del successo sportivo.

![Ranghi PageRank](risultati/pagerank_temporale.png)

*Figura 17 – Posizione relativa dei tre club.*

### 7.3 Sensibilità ai prestiti
Si escludono i movimenti la cui dicitura fee contiene loan, inclusi i rientri identificati; importi ignoti e non classificati restano. Sono rimossi 64.733 record (45,74%).

| Metrica | Completa | Senza prestiti identificati |
|---|---:|---:|
| Club | 1531 | 1527 |
| Archi | 70069 | 49208 |
| Movimenti | 141537 | 76804 |
| Densità | 0,029913 | 0,021117 |
| Reciprocità | 0,626154 | 0,380954 |
| Clustering | 0,359267 | 0,280736 |
| Quota SCC | 0,975833 | 0,946300 |
| Comunità | 14 | 12 |
| Modularità | 0,629923 | 0,615412 |

La reciprocità diminuisce di 24,52 punti percentuali; anche clustering e densità diminuiscono, mentre la modularità varia meno. La struttura è quindi sensibile all'inclusione dei prestiti identificati. Il confronto non identifica effetti causali e cambia anche l'insieme dei club attivi.

![Confronto prestiti](risultati/confronto_prestiti.png)

*Figura 18 – Sensibilità degli indicatori all'esclusione dei prestiti identificati.*

## 8. Conclusioni e limiti

La rete aggregata dei trasferimenti 2005–2024 comprende 1.531 società, 70.069 archi orientati e 141.537 movimenti. La densità del 2,99% coesiste con una componente fortemente connessa che comprende il 97,58% dei nodi, distanze medie contenute e una reciprocità del 62,62%. Le frequenze dei trasferimenti sono eterogenee: il 61,77% degli archi ha peso unitario.

Le centralità distinguono tre ruoli: Udinese per ampiezza delle relazioni e intermediazione strutturale, Genoa per intensità dei movimenti e PageRank pesato, Chelsea per eigenvector non pesata. Il 55-core comprende 291 club; la ricerca parziale delle clique individua un gruppo di 29 società senza certificare il massimo globale. Louvain identifica 14 comunità con modularità 0,6299 e il 71,93% dei movimenti interni. I raggruppamenti comprendono sia sistemi nazionali sia aggregazioni internazionali.

I risultati dipendono dalla copertura della fonte: l’autore seleziona 50 campionati ed esclude osservazioni prive di informazioni essenziali, tra cui il valore di mercato. Non rappresentano dunque necessariamente tutti i trasferimenti mondiali. Il campo country indica il paese del campionato secondo il dizionario dell’autore, non necessariamente la sede geografica del club. Le etichette nazionali delle comunità vanno interpretate in questo senso. L’esclusione dei prestiti e rientri identificati riduce la reciprocità dal 62,62% al 38,10%; l’aggregazione ventennale non conserva la successione cronologica degli eventi. Le centralità non misurano il successo sportivo né dimostrano causalità. Louvain è euristico e l’enumerazione parziale delle clique dipende dall’ordine di visita. Il confronto quinquennale evidenzia maggiore densità e raggiungibilità della rete osservata; le ego network mostrano differenze locali tra i tre club selezionati. Non sono state valutate scelte alternative dei pesi né la stabilità di Louvain al variare del seed.

## Riferimenti
- Domenico Ursino, *Corso di Data Science – Parte IX: Social Network Analysis*, A.A. 2025/2026.
- Consegna ufficiale dei progetti del corso di Data Science.
- Tiago Cumetti, *Football Transfers Dataset (2005–2024)*, Zenodo, DOI: https://doi.org/10.5281/zenodo.17921143. Documentazione dell’autore: https://github.com/TiagoCumetti/football_transfers_dataset (consultata il 6 dicembre 2026). Il README dichiara licenza CC BY 4.0, 50 campionati nazionali, 41.734 calciatori e dati raccolti da Transfermarkt. La scheda Zenodo non è stata consultabile direttamente durante questa verifica.
- NetworkX, documentazione: https://networkx.org/documentation/stable/

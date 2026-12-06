# Football Transfer Network Analysis

Università Politecnica delle Marche – Corso di Data Science

Progetto 2 – Social Network Analysis

*Bozza aggiornata dopo l’analisi strutturale, 6 dicembre 2026*

## 1. Introduzione
La Social Network Analysis (SNA) studia le relazioni tra entità attraverso gli strumenti della teoria dei grafi. Nel mercato calcistico, il trasferimento di un calciatore stabilisce una relazione direzionale tra la società di provenienza e quella di destinazione. L'aggregazione di queste relazioni permette di studiare il mercato non soltanto attraverso le singole operazioni, ma anche attraverso la struttura complessiva delle connessioni tra società.

L'obiettivo del progetto è individuare le società maggiormente centrali, distinguere l'ampiezza delle loro relazioni dall'intensità dei trasferimenti e studiare le strutture e le comunità della rete. L'analisi sarà realizzata in Python mediante NetworkX, utilizzando una sola tipologia di nodi e una sola tipologia di archi.

## 2. Dataset
Il dataset selezionato è contenuto nel file `football_transfers_data.csv`, di dimensione pari a 60.222.838 byte. L'intestazione comprende 48 variabili, relative ai calciatori, alle società di provenienza e destinazione, ai campionati, alle informazioni temporali e alle caratteristiche economiche dei trasferimenti.

Per la costruzione della rete assumono particolare importanza gli identificativi delle società (`source_club_id`, `target_club_id`), accompagnati dalle rispettive denominazioni. I campi temporali e la chiave del trasferimento saranno utilizzati per i controlli di qualità. I primi record mostrano trasferimenti gratuiti, prestiti e rientri da prestiti: la loro gestione è descritta nella fase di preprocessing.

La fonte di acquisizione indicata è Zenodo (https://doi.org/10.5281/zenodo.17921143). La copertura temporale e il numero di osservazioni sono verificati nel seguito; metadati bibliografici e licenza rimangono da confermare.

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

## Riferimenti preliminari
- Domenico Ursino, *Corso di Data Science – Parte IX: Social Network Analysis*, A.A. 2025/2026.
- Consegna ufficiale dei progetti del corso di Data Science.
- Dataset selezionato: https://doi.org/10.5281/zenodo.17921143 (metadati bibliografici da verificare).

I capitoli relativi a centralità, comunità e conclusioni saranno completati dopo le rispettive elaborazioni e verifiche. Le figure del capitolo 2 sono state controllate visivamente.

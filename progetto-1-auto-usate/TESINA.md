# Used Car Market Analysis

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

_Figura 2. Errore assoluto medio (MAE) in dollari per vendita sulle stesse 111.769 vendite di test. Le barre più corte indicano stime più vicine al prezzo effettivo. Gli importi nel grafico sono arrotondati al dollaro._

La riduzione maggiore dell’errore si osserva quando si passa dal prezzo mediano a una previsione che tiene conto dell’anno e della percorrenza del veicolo. Il MAE scende di 1.726,96 USD per vendita. Aggiungendo lo stato di conservazione, l’errore diminuisce di altri 277,42 USD, con un miglioramento del **5,23% rispetto alla regressione con due variabili**. Rispetto alla baseline, la riduzione complessiva è di **2.004,38 USD per vendita**.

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

_Figura 3. Percentuale delle vendite di ciascun gruppo nelle cinque fasce di prezzo. Le barre dello stesso colore sommano al 100%, salvo arrotondamenti. Le due barre affiancate permettono di confrontare auto più datate e auto più recenti all’interno della stessa fascia._

Il primo gruppo comprende auto tipicamente più datate e con maggiore percorrenza. Il secondo raccoglie circa due vendite su tre e presenta un anno mediano del modello più recente di sette anni, una lettura mediana del contachilometri inferiore e un punteggio mediano di conservazione più elevato.

Il prezzo mediano di vendita è di **4.500 USD nel primo gruppo e 15.400 USD nel secondo**, con una differenza di 10.900 USD. Il prezzo mediano del secondo gruppo è quindi circa 3,4 volte quello del primo. Questa differenza emerge anche se i gruppi sono stati formati utilizzando soltanto le caratteristiche dei veicoli.

## Serie temporale dei prezzi dei veicoli usati

Per studiare l’andamento dei prezzi nel tempo abbiamo utilizzato la serie mensile FRED `CUUR0000SETA02`, un indice dei prezzi al consumo di auto e camion usati negli Stati Uniti. Il dataset _Vehicle Sales Data_ descrive il prezzo in USD di ciascuna vendita. La serie FRED permette di osservare come cambia, mese dopo mese, il livello dei prezzi dell’intera categoria.

Il periodo osservato va da dicembre 1952 a ottobre 2026. La verifica delle date ha confermato che sono presenti tutti gli 887 mesi del periodo. Il valore dell’indice è disponibile per 881 mesi. I sei valori mancanti si concentrano nel 1968.

### Andamento dei prezzi rispetto a dicembre 1952

Per rendere intuitiva la lettura del grafico abbiamo preso dicembre 1952 come punto di partenza. Per ogni mese abbiamo diviso il valore dell’indice per quello iniziale, sottratto 1 e moltiplicato il risultato per 100. In questo modo dicembre 1952 corrisponde allo 0% e un valore di +100% indica che i prezzi sono raddoppiati rispetto a quel mese.

![Variazione percentuale dei prezzi di auto e camion usati negli Stati Uniti rispetto a dicembre 1952](risultati/serie_prezzi_fred.png)

_Figura 4. Variazione dei prezzi di auto e camion usati negli Stati Uniti rispetto a dicembre 1952. La linea tratteggiata indica il livello di partenza (0%). Le interruzioni nel 1968 corrispondono ai mesi per cui manca il valore dell’indice. Fonte: FRED, serie `CUUR0000SETA02`._

A ottobre 2026 l’indice è circa **6,4 volte quello di dicembre 1952**, con un aumento complessivo del **537%**. L’aumento non è stato uniforme. Il grafico mostra una forte crescita nei primi anni 2020, seguita da una diminuzione rispetto al picco.

### Variazioni dei prezzi rispetto all’anno precedente

Per individuare i periodi di maggiore aumento e diminuzione dei prezzi su base annua, abbiamo confrontato il valore dell’indice di ciascun mese con quello dello stesso mese dell’anno precedente. I primi 12 mesi non hanno un termine di confronto nella serie. Ciascuno dei sei valori mancanti del 1968 impedisce inoltre due confronti: quello relativo al mese stesso e quello relativo allo stesso mese del 1969. Abbiamo così ottenuto **863 confronti annuali validi**.

L’aumento più forte si è verificato tra **giugno 2020 e giugno 2021**, quando i prezzi di auto e camion usati negli Stati Uniti sono cresciuti del **45,24%**. In un solo anno il livello dei prezzi è quindi aumentato di quasi la metà. Il calo più forte si è registrato tra **aprile 1953 e aprile 1954**, con una diminuzione del **18,77%**.

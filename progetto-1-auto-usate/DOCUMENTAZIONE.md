# Documentazione del progetto 1 – Analisi del mercato delle auto usate

Questa documentazione descrive i dati, gli script Python, l’ordine di esecuzione e i risultati da ottenere per riprodurre le analisi di `TESINA.md`.

Il progetto comprende tre attività:

1. Stimare il prezzo di vendita di un veicolo usato mediante regressione.
2. Individuare gruppi di veicoli con caratteristiche simili mediante clustering.
3. Analizzare l’andamento mensile dei prezzi di auto e camion usati negli Stati Uniti.

Per le prime due attività abbiamo utilizzato le singole vendite del dataset _Vehicle Sales Data_. Per la terza abbiamo utilizzato la serie mensile FRED `CUUR0000SETA02`.

## 1. Ambiente e file del progetto

Abbiamo eseguito gli script con Python 3.12.10 nell’ambiente virtuale `.venv` della cartella `progetto-1-auto-usate`. Le librerie esterne utilizzate sono Matplotlib, NumPy e scikit-learn.

| File                                 | Funzione                                                                                               |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------ |
| `dati/archive.zip`                   | Archivio originale contenente `car_prices.csv`                                                         |
| `dati/vendite_filtrate.csv`          | Dataset generato da `prepara_vendite.py`, utilizzato per analisi esplorativa, regressione e clustering |
| `dati/CUUR0000SETA02.csv`            | Serie mensile FRED utilizzata per l’analisi temporale                                                  |
| `risultati/distribuzione_prezzi.png` | Istogramma dei prezzi di vendita, Figura 1 della tesina                                                |
| `risultati/errore_modelli.png`       | Confronto del MAE dei tre modelli sulle stesse vendite di test, Figura 2 della tesina                  |
| `risultati/prezzi_cluster.png`       | Percentuale delle vendite di ciascun cluster nelle cinque fasce di prezzo, Figura 3 della tesina       |
| `risultati/serie_prezzi_fred.png`    | Andamento percentuale dei prezzi rispetto a dicembre 1952, Figura 4 della tesina                       |
| `TESINA.md`                          | Presentazione degli obiettivi, dei metodi e dei risultati                                              |
| `DOCUMENTAZIONE.md`                  | Procedura per riprodurre il lavoro e controllarne i risultati                                          |

### Ordine di esecuzione

Eseguire i comandi da PowerShell, nella cartella `progetto-1-auto-usate`, con `.venv` già creato e i due file originali presenti in `dati/`.

```powershell
# Installa le dipendenze elencate nel progetto.
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Verifica che le tre librerie usate dagli script siano disponibili.
.\.venv\Scripts\python.exe -c "import matplotlib, numpy, sklearn; print('Dipendenze disponibili')"

# 1. Verifica l'archivio originale e genera il CSV filtrato.
.\.venv\Scripts\python.exe .\verifiche\verifica_dati.py
.\.venv\Scripts\python.exe .\preparazione\prepara_vendite.py

# 2. Analizza prezzi, percorrenza e stato di conservazione.
.\.venv\Scripts\python.exe .\analisi\analisi_prezzi.py
.\.venv\Scripts\python.exe .\analisi\analisi_odometer.py
.\.venv\Scripts\python.exe .\analisi\analisi_condition.py

# 3. Controlla i VIN, esegui le regressioni e confronta i cluster.
.\.venv\Scripts\python.exe .\verifiche\verifica_vin.py
.\.venv\Scripts\python.exe .\modelli\divisione_vin.py
.\.venv\Scripts\python.exe .\modelli\regressione_lineare.py
.\.venv\Scripts\python.exe .\modelli\clustering_auto.py

# 4. Analizza la serie temporale e genera il grafico FRED.
.\.venv\Scripts\python.exe .\serie_temporale\analisi_fred.py
```

`prepara_vendite.py` rigenera `dati/vendite_filtrate.csv` a ogni esecuzione. Gli script successivi dedicati alle vendite leggono questo file. `serie_temporale/analisi_fred.py` legge direttamente il CSV FRED e può essere eseguito indipendentemente dagli altri.

## 2. Verifica e preparazione delle vendite

### Controllo dell’archivio originale

`verifica_dati.py` legge `car_prices.csv` direttamente da `dati/archive.zip`, senza estrarlo. Il CSV contiene 16 colonne e 558.837 record, esclusa l’intestazione. Tutti i record hanno il numero di campi previsto.

La colonna con più celle vuote è `transmission`, con 65.352 valori mancanti, circa l’11,7% del totale. Il prezzo (`sellingprice`) e la data di vendita (`saledate`) mancano entrambi nelle stesse 12 righe. Restano quindi 558.825 vendite con entrambi i campi compilati. Il conteggio delle celle vuote viene effettuato per colonna: una singola vendita può contribuire al conteggio di più colonne.

### Record con indizi di disallineamento

Abbiamo individuato 26 record in cui `saledate` è composta soltanto da cifre. Tutti hanno 16 campi, ma nella colonna `state` compare una stringa di 17 caratteri compatibile con un VIN. In 22 casi la colonna `vin` contiene un tipo di cambio (`automatic` o `manual`), negli altri quattro è vuota.

Il record 408162 illustra il problema: `sellingprice` contiene `13200` e `saledate` contiene `16500`. Dal solo record non possiamo stabilire con certezza quale importo rappresenti il prezzo di vendita.

### Applicazione dei filtri

`prepara_vendite.py` esclude prima le righe con `sellingprice` vuoto e poi quelle con `saledate` composta soltanto da cifre. Sul dataset verificato, il secondo criterio individua i 26 record descritti sopra.

| Controllo                              |      Record |
| -------------------------------------- | ----------: |
| Letti dall’archivio originale          |     558.837 |
| Esclusi per prezzo mancante            |          12 |
| Esclusi per data numerica anomala      |          26 |
| Scritti in `dati/vendite_filtrate.csv` | **558.799** |

I due gruppi esclusi sono distinti. Il CSV filtrato conserva tutte le 16 colonne e l’archivio originale resta disponibile per riprodurre l’intera procedura.

## 3. Analisi dei prezzi di vendita

`analisi_prezzi.py` controlla la validità dei prezzi, esamina gli estremi, calcola le statistiche descrittive e salva l’istogramma in `risultati/distribuzione_prezzi.png`.

Tutti i 558.799 prezzi sono numerici, finiti e positivi. Il minimo è 1 USD e compare in quattro vendite. Il massimo è 230.000 USD e compare una sola volta, per una Ford Escape del 2014 con `mmr` pari a 22.800. Abbiamo conservato questi record perché i dati disponibili non consentono di ricostruire un eventuale prezzo sostitutivo.

| Statistica           | Prezzo (USD) |
| -------------------- | -----------: |
| Media                |    13.611,36 |
| Primo quartile       |        6.900 |
| Mediana              |       12.100 |
| Terzo quartile       |       18.200 |
| Scarto interquartile |       11.300 |

Lo script calcola la media e i quartili su tutte le 558.799 vendite. Per i quartili utilizza `statistics.quantiles(..., method="inclusive")`.

La Figura 1 mostra i prezzi inferiori a 50.000 USD in fasce di 2.000 USD. La barra più scura evidenzia la fascia più frequente, da **10.000 USD inclusi a 12.000 USD esclusi**, con **60.752 vendite**. La nota sotto il grafico riporta la percentuale di vendite rappresentate, il numero di vendite con prezzo pari o superiore a 50.000 USD e il prezzo massimo osservato. Il riferimento didattico per la scelta dell’istogramma è la Parte 3 del corso, pagine PDF 7–10.

## 4. Analisi della lettura del contachilometri

`analisi_odometer.py` distingue letture mancanti, non numeriche, non finite e negative. Delle 558.799 vendite filtrate, 94 hanno la cella vuota. Tutte le altre 558.705 letture sono numeriche, finite e positive. La mediana è 52.257.

Il minimo, pari a 1, compare in 1.315 vendite. Il massimo, pari a 999.999, compare in 72 vendite, mentre ciascuno dei nove valori distinti immediatamente inferiori compare una o due volte. Il significato di queste ripetizioni e l’unità di misura di `odometer` restano da confermare. Per questo la tesina usa la dicitura **lettura del contachilometri** e mantiene l’unità originale.

### Confronto con e senza le letture estreme

Lo script calcola il prezzo mediano nelle stesse quattro fasce, prima con tutte le letture disponibili e poi escludendo soltanto 1 e 999.999.

| Fascia di `odometer`        | Vendite con tutte le letture | Prezzo mediano (USD) | Vendite senza gli estremi | Prezzo mediano senza gli estremi (USD) |
| --------------------------- | ---------------------------: | -------------------: | ------------------------: | -------------------------------------: |
| Meno di 25.000              |                      118.461 |               18.400 |                   117.146 |                                 18.500 |
| Da 25.000 a meno di 50.000  |                      151.646 |               15.500 |                   151.646 |                                 15.500 |
| Da 50.000 a meno di 100.000 |                      151.329 |               10.400 |                   151.329 |                                 10.400 |
| Da 100.000 in su            |                      137.269 |                3.900 |                   137.197 |                                  3.900 |
| **Totale**                  |                  **558.705** |                      |               **557.318** |                                        |

L’unica variazione della mediana riguarda la prima fascia, con un aumento di 100 USD. Abbiamo mantenuto le letture estreme nella regressione e nel clustering. Il confronto effettuato misura il loro effetto sulle mediane per fascia; l’effetto sul MAE della regressione non è stato misurato separatamente.

## 5. Interpretazione dello stato di conservazione

`analisi_condition.py` conta i valori originali di `condition` e controlla la corrispondenza tra codici e punteggi. Sulle 558.799 vendite filtrate risultano 547.005 valori compilati, 11.794 celle vuote e 41 codici distinti.

Abbiamo adottato la seguente conversione:

| Codice originale             | Regola                         | Esempio    |
| ---------------------------- | ------------------------------ | ---------- |
| Da `1` a `5`                 | Manteniamo il valore intero    | `4` → 4,0  |
| Codice osservato a due cifre | Dividiamo per dieci            | `41` → 4,1 |
| Cella vuota                  | Conserviamo il valore mancante | —          |

La conversione produce tutti i 41 livelli da 1,0 a 5,0, a passi di 0,1. La scala è una convenzione inferita dai codici osservati. Il CSV filtrato conserva `condition` originale. Gli script della regressione e del clustering ricavano il punteggio durante la lettura dei dati. Nella tesina questo punteggio è indicato come `condition_score`.

## 6. VIN ripetuti e suddivisione dei dati

`verifica_vin.py` uniforma i VIN eliminando gli spazi esterni e convertendo le lettere in maiuscolo. Il controllo ha individuato 550.284 VIN distinti e nessun VIN vuoto. Gli 8.326 VIN presenti più volte riguardano complessivamente 16.841 vendite.

`divisione_vin.py` ordina i VIN distinti e li suddivide con `test_size=0.20` e `random_state=42`. Ogni vendita segue il gruppo del proprio VIN. In questo modo tutte le vendite dello stesso veicolo finiscono nello stesso insieme e il test valuta le previsioni su veicoli assenti dall’addestramento.

| Insieme       | VIN distinti |     Vendite |
| ------------- | -----------: | ----------: |
| Addestramento |      440.227 |     447.030 |
| Test          |      110.057 |     111.769 |
| Totale        |  **550.284** | **558.799** |

Il controllo sull’intersezione restituisce **0 VIN in comune**. Il VIN serve a costruire i gruppi di addestramento e test ed è escluso dai predittori. La funzione `dividi_vin` viene riutilizzata da `regressione_lineare.py`.

## 7. Baseline e regressioni lineari

`regressione_lineare.py` riproduce con una sola esecuzione i tre risultati presenti nella tesina. Tutti i modelli vengono valutati sulle stesse 111.769 vendite di test.

La baseline assegna a ogni vendita il prezzo mediano calcolato sulle 447.030 vendite di addestramento, pari a 12.100 USD. La prima regressione utilizza `year` e `odometer`. La seconda aggiunge il punteggio derivato da `condition`.

Per ciascuna regressione, `SimpleImputer(strategy="median")` calcola le mediane delle caratteristiche sui soli dati di addestramento. La pipeline applica questi valori anche al test. Il MAE è la media delle differenze assolute tra prezzi previsti e osservati, espressa in USD.

| Modello                        | MAE sul test (USD) | Riduzione rispetto alla baseline (USD) | Riduzione percentuale |
| ------------------------------ | -----------------: | -------------------------------------: | --------------------: |
| Baseline a prezzo mediano      |           7.026,64 |                                      — |                     — |
| Anno e percorrenza             |           5.299,68 |                               1.726,96 |                24,58% |
| Anno, percorrenza e condizione |           5.022,26 |                               2.004,38 |                28,53% |

L’aggiunta dello stato di conservazione riduce il MAE di **277,42 USD** rispetto alla regressione con due variabili, pari al **5,23%**. Questa percentuale usa come riferimento 5.299,68 USD, il MAE del modello precedente.

## 8. Clustering dei veicoli

`clustering_auto.py` usa una riga per vendita e tre caratteristiche: anno del modello, lettura del contachilometri e punteggio di conservazione. Il prezzo viene conservato separatamente e utilizzato per descrivere i gruppi dopo la loro formazione.

Il clustering ha uno scopo descrittivo e utilizza tutte le 558.799 vendite. Lo script sostituisce i valori mancanti con la mediana di ciascuna caratteristica e applica `StandardScaler`. La matrice ottenuta contiene 558.799 righe, tre colonne e zero valori mancanti.

### Confronto del numero di gruppi

Abbiamo applicato K-means a tutte le vendite per ciascun valore di `k` da 2 a 5, utilizzando `n_init=10` e `random_state=42`. Per confrontare le soluzioni, abbiamo calcolato la silhouette sullo stesso campione di 3.000 vendite, estratto senza reinserimento con seme 42.

| Numero di gruppi | Silhouette sul campione |
| ---------------: | ----------------------: |
|                2 |                   0,498 |
|                3 |                   0,377 |
|                4 |                   0,394 |
|                5 |                   0,377 |

Abbiamo scelto **2 gruppi**, la soluzione con il punteggio più alto tra quelle esaminate.

### Profili dei gruppi

Lo script descrive ciascun gruppo usando le mediane dei valori originali osservati. Per le caratteristiche con celle vuote il calcolo della mediana considera le letture effettivamente disponibili.

| Caratteristica                      | Gruppo 1 | Gruppo 2 |
| ----------------------------------- | -------: | -------: |
| Vendite                             |  186.412 |  372.387 |
| Quota delle vendite                 |    33,4% |    66,6% |
| Anno mediano del modello            |     2006 |     2013 |
| Lettura mediana del contachilometri |  119.307 |   35.109 |
| Condizione mediana                  |      2,5 |      4,0 |
| Prezzo mediano di vendita (USD)     |    4.500 |   15.400 |

Il secondo gruppo presenta un anno mediano più recente, una percorrenza mediana più bassa e una condizione mediana migliore. Il prezzo mediano supera di 10.900 USD quello del primo gruppo ed è circa 3,4 volte il suo valore.

## 9. Serie temporale FRED

`serie_temporale/analisi_fred.py` legge `dati/CUUR0000SETA02.csv`. La colonna `observation_date` contiene il mese osservato e `CUUR0000SETA02` contiene l’indice dei prezzi al consumo di auto e camion usati negli Stati Uniti.

### Continuità del calendario e valori mancanti

| Controllo                    | Risultato     |
| ---------------------------- | ------------- |
| Primo mese                   | Dicembre 1952 |
| Ultimo mese                  | Ottobre 2026  |
| Mesi presenti nel calendario | 887           |
| Mesi con indice disponibile  | 881           |
| Mesi con indice mancante     | 6             |
| Passaggi mensili irregolari  | 0             |

I sei valori mancanti riguardano marzo, giugno, luglio, agosto, ottobre e novembre 1968. Abbiamo conservato tutte le date per rispettare le distanze temporali. Ad esempio, febbraio e aprile 1968 distano due mesi anche se per marzo manca il valore dell’indice.

### Variazione rispetto a dicembre 1952

Per la Figura 4 lo script calcola, per ogni mese con indice disponibile:

```text
Variazione percentuale = (indice del mese / indice di dicembre 1952 - 1) × 100
```

Il punto di partenza vale 0%. Un valore di +100% indica che il livello dei prezzi è raddoppiato rispetto a dicembre 1952. A ottobre 2026 la variazione è circa **+537%**, corrispondente a un indice pari a circa **6,4 volte** quello iniziale.

Il grafico viene salvato in `risultati/serie_prezzi_fred.png`. I mesi con indice mancante sono rappresentati con `NaN`, così la linea si interrompe nei punti in cui manca l’osservazione.

### Variazione rispetto allo stesso mese dell’anno precedente

Per misurare la variazione annua, lo script confronta il valore di ciascun mese con quello di 12 mesi prima:

```text
Variazione annua percentuale = (indice del mese / indice di 12 mesi prima - 1) × 100
```

Dagli 887 mesi si ottengono 875 confronti potenziali. I sei valori mancanti impediscono sei confronti nel 1968 e altri sei negli stessi mesi del 1969. Restano **863 confronti annuali validi**.

| Risultato             | Periodo confrontato       | Variazione |
| --------------------- | ------------------------- | ---------: |
| Aumento annuo massimo | Giugno 2020 – giugno 2021 |    +45,24% |
| Calo annuo massimo    | Aprile 1953 – aprile 1954 |    −18,77% |

La Figura 4 e la variazione annua rispondono a due domande diverse. La figura mostra quanto sono cambiati i prezzi rispetto a un mese di partenza comune. Il confronto annuale individua i periodi in cui i prezzi sono cresciuti o diminuiti più rapidamente nell’arco di dodici mesi.

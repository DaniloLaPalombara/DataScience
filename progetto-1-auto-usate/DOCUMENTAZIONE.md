## Verifica iniziale del dataset delle vendite

Abbiamo eseguito `verifica_dati.py` con Python 3.12.10 nell’ambiente
virtuale del progetto. Lo script legge `dati/archive.zip` direttamente,
senza estrarlo. L’archivio contiene `car_prices.csv`.

Il CSV ha 16 colonne e 558.837 record, esclusa l’intestazione.
Tutti i record hanno lo stesso numero di campi dell’intestazione.
Il controllo successivo riguarda le celle vuote, in particolare
quelle di `sellingprice`, il prezzo da stimare con la regressione.

### Celle vuote nel dataset delle vendite

Su 558.837 record, la colonna con più celle vuote è `transmission`
(65.352, circa l’11,7%). Il prezzo di vendita (`sellingprice`) manca
in 12 record e la data di vendita (`saledate`) manca in 12 record.

I conteggi sono calcolati per colonna. Una vendita può avere più campi
vuoti, quindi sommare i conteggi non dà il numero di vendite incomplete.
In questa fase abbiamo conservato tutti i record.

Il controllo congiunto ha verificato che prezzo e data mancano nelle stesse
12 vendite. Restano 558.825 record con entrambi i campi compilati.
La validità dei valori deve ancora essere verificata.

### Controllo di coerenza delle vendite

Abbiamo individuato 26 record con una data di vendita composta soltanto
da cifre. Tutti hanno 16 campi, ma nella colonna `state` compare una
stringa di 17 caratteri compatibile con un VIN. In 22 casi la colonna
`vin` contiene un tipo di cambio, negli altri 4 è vuota.

Il record 408162 mostra la conseguenza per la regressione: `sellingprice`
contiene 13200 e `saledate` contiene 16500. Dal solo record non possiamo
stabilire con certezza quale importo rappresenti il prezzo di vendita.

Durante la preparazione dei dati per la regressione escluderemo i 26 record
con questi indizi di disallineamento e i 12 privi del prezzo di vendita.
I due gruppi sono distinti. Dopo questi due filtri il conteggio atteso è
di 558.799 record, prima degli ulteriori controlli. Il CSV originale è
stato conservato integralmente.

### Verifica iniziale della serie mensile FRED

Il file `CUUR0000SETA02.csv` contiene la data (`observation_date`) e
l’indice dei prezzi (`CUUR0000SETA02`). Per riprodurre il controllo,
eseguire `.\.venv\Scripts\python.exe .\verifica_fred.py` dalla cartella del progetto.

Abbiamo verificato che ciascuna data segue la precedente di un mese.
Il calendario comprende tutti gli 887 mesi da dicembre 1952 a ottobre
2026, in ordine e senza duplicati. L’indice è compilato per 881 mesi.
Le sei celle vuote corrispondono a marzo, giugno, luglio, agosto,
ottobre e novembre 1968.

In questa fase abbiamo conservato tutte le date. Eliminare le righe vuote
e trattare poi le osservazioni rimaste come equidistanti falserebbe
alcune distanze temporali. Per esempio, febbraio e aprile 1968
diventerebbero righe adiacenti pur distando due mesi.

### Applicazione dei due filtri alle vendite

Lo script `prepara_vendite.py` ha letto 558.837 record da `dati/archive.zip`.
Ha escluso 12 vendite prive di prezzo e 26 con data numerica e indizi di
disallineamento. Ha scritto le restanti 558.799 vendite in
`dati/vendite_filtrate.csv`, conservando tutte le 16 colonne.

Per riprodurre il passaggio dalla cartella del progetto:
`.\.venv\Scripts\python.exe .\prepara_vendite.py`

### Controllo dei prezzi di vendita

Nel dataset filtrato, tutti i 558.799 valori di `sellingprice` sono
numerici, finiti e positivi. Il minimo è 1 e compare in quattro vendite.
Il massimo è 230.000 e compare una sola volta, per una Ford Escape del
2014 con `mmr` pari a 22.800. Abbiamo conservato questi record: il
confronto segnala valori da approfondire, ma non fornisce un prezzo
sostitutivo verificabile.

### Riproduzione dell’analisi dei prezzi

Dalla cartella del progetto, con i dataset originali in `dati/` e
l’ambiente `.venv` già creato, eseguire in PowerShell:

```powershell
# Installa la versione di Matplotlib usata per la figura.
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Rigenera il CSV filtrato a partire dallo ZIP originale.
.\.venv\Scripts\python.exe .\prepara_vendite.py

# Calcola le statistiche e salva l’istogramma nella cartella risultati.
.\.venv\Scripts\python.exe .\analisi_prezzi.py
```

Sulle 558.799 vendite filtrate, la mediana è 12.100 e la media è
13.611,36. La metà centrale dei prezzi va da 6.900 a 18.200.
L’istogramma mostra una coda verso i prezzi elevati. Per la scelta
dell’istogramma si vedano le pagine PDF 7–10 della Parte 3 del corso.

### Controllo della variabile odometer

Delle 558.799 vendite filtrate, 94 hanno la lettura del contachilometri
vuota. Le altre 558.705 letture sono numeriche, finite e positive.
La mediana è 52.257. Il minimo, pari a 1, compare in 1.315 vendite.
Il massimo, pari a 999.999, compare in 72 vendite, mentre ciascuno
dei nove valori distinti immediatamente inferiori compare una o due volte.

Il significato delle ripetizioni agli estremi e l’unità di misura
restano da confermare. In questa fase abbiamo conservato i valori originali.

### Verifica dell’influenza delle letture estreme

Eseguire `.\.venv\Scripts\python.exe .\analisi_odometer.py` dopo aver
generato `dati/vendite_filtrate.csv`. Lo script confronta il prezzo
mediano nelle stesse quattro fasce, prima con tutte le 558.705 letture
presenti e poi escludendo le letture 1 e 999.999. Nel secondo confronto
restano 557.318 vendite. La variazione massima osservata nelle quattro
mediane è 100 e riguarda la prima fascia. Conserviamo le letture estreme
nell’analisi descrittiva e rimandiamo alla regressione la verifica del
loro effetto sulle stime del modello.

### Interpretazione di condition

Nelle 558.799 vendite filtrate, `condition` presenta 547.005 valori
compilati, 11.794 celle vuote e 41 codici distinti. Abbiamo adottato
una scala da 1,0 a 5,0: i codici da 1 a 5 rappresentano punteggi
interi, mentre quelli a due cifre rappresentano i decimi. Per esempio,
4 corrisponde a 4,0 e 41 a 4,1.

La scelta è motivata dalla struttura dei dati: la conversione produce
tutti e 41 i punteggi da 1,0 a 5,0 a passi di 0,1, senza salti né
sovrapposizioni. La scala è inferita dai codici osservati nel CSV.
Conserviamo il campo originale e useremo il punteggio derivato
`condition_score` nella regressione. Le celle vuote restano mancanti.

### VIN ripetuti e separazione tra addestramento e test

Eseguendo `verifica_vin.py` sulle 558.799 vendite filtrate abbiamo
trovato 550.284 VIN distinti e nessun VIN vuoto. Gli 8.326 VIN che
compaiono più volte riguardano complessivamente 16.841 righe.

Conserviamo le vendite con VIN ripetuto. Per valutare la regressione
su veicoli mai visti, assegneremo tutte le righe con lo stesso VIN
allo stesso gruppo. Il VIN servirà per suddividere i dati e sarà
escluso dalle variabili predittive. Dopo la divisione verificheremo
che il numero di VIN comuni ad addestramento e test sia zero.

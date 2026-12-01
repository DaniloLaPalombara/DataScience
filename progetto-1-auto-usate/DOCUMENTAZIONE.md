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

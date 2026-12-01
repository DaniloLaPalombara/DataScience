# Used Car Market Analysis

## Analisi preliminare dei dati di vendita

Per studiare il prezzo di vendita dei veicoli usati utilizziamo il dataset
Vehicle Sales Data. Il file contiene 558.837 record e 16 colonne. La variabile
che vogliamo stimare mediante regressione è `sellingprice`.

Tutti i record hanno il numero di campi previsto. Un controllo sul contenuto
ha tuttavia individuato 26 vendite in cui la data è composta soltanto da cifre
e la colonna dello stato contiene un codice compatibile con un identificativo
del veicolo (VIN). Questi indizi di disallineamento rendono incerta anche
l’interpretazione del prezzo. Altri 12 record sono privi sia del prezzo sia
della data di vendita.

Per la regressione prevediamo quindi di escludere questi due gruppi.
Il conteggio atteso dopo i due filtri è di 558.799 record.

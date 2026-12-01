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

Abbiamo escluso le 12 vendite prive di prezzo e i 26 record con indizi
di disallineamento. Dopo questi due filtri, il dataset utilizzato per
l’analisi esplorativa contiene 558.799 vendite.

## Serie temporale dei prezzi dei veicoli usati

Per studiare l’andamento dei prezzi utilizziamo la serie mensile FRED
CUUR0000SETA02, un indice dei prezzi al consumo di auto e camion usati
negli Stati Uniti. Il periodo osservato va da dicembre 1952 a ottobre 2026. La verifica delle date ha confermato una sequenza completa di
887 mesi. L’indice è disponibile per 881 mesi, con sei valori mancanti
nel 1968.

### Distribuzione dei prezzi di vendita

![Distribuzione dei prezzi di vendita dei veicoli usati](risultati/distribuzione_prezzi.png)

_Figura 1. Numero di vendite per fasce di prezzo di ampiezza 2.000.
La linea arancione indica la mediana e la linea nera tratteggiata la media._

La fascia più frequente comprende i prezzi da 10.000 a meno di 12.000.
La distribuzione presenta una lunga coda verso i prezzi elevati.
La media (13.611,36) supera la mediana (12.100), coerentemente con
l’asimmetria osservata. La metà centrale delle vendite si colloca tra
6.900 e 18.200, con uno scarto interquartile di 11.300.

### Relazione tra lettura del contachilometri e prezzo di vendita

Abbiamo raggruppato le 558.705 vendite con `odometer` disponibile in
quattro fasce di percorrenza e calcolato il prezzo mediano in ciascuna.
Le 94 vendite prive della lettura sono state escluse da questo confronto.

| Fascia di odometer          | Numero di vendite | Prezzo mediano |
| --------------------------- | ----------------: | -------------: |
| Meno di 25.000              |           118.461 |         18.400 |
| Da 25.000 a meno di 50.000  |           151.646 |         15.500 |
| Da 50.000 a meno di 100.000 |           151.329 |         10.400 |
| Da 100.000 in su            |           137.269 |          3.900 |

Il prezzo mediano diminuisce in tutte le fasce successive. Escludendo
le letture estreme 1 e 999.999, la mediana della prima fascia passa da
18.400 a 18.500 e le altre tre restano invariate. L’associazione osservata
può riflettere anche differenze di anno, marca e modello tra i gruppi.
Le soglie sono espresse nell’unità originale del dataset, ancora da confermare.

Per rappresentare lo stato del veicolo abbiamo ricavato la variabile
`condition_score` dai codici originali di `condition`. Abbiamo mantenuto
i valori interi da 1 a 5 e diviso per dieci i codici a due cifre.
Questa interpretazione ricostruisce una scala continua nei livelli
osservati, da 1,0 a 5,0 a passi di 0,1. Si tratta di una convenzione
inferita dalla distribuzione dei codici. Le 11.794 celle vuote sono
state mantenute come valori mancanti.

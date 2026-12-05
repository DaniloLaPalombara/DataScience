# Used Car Market Analysis

## 1. Obiettivi e dati

Il progetto studia il mercato delle automobili usate attraverso tre attività: regressione del prezzo di vendita, segmentazione dei veicoli mediante clustering e previsione di un indice mensile dei prezzi. La struttura segue la consegna del Progetto 1 e le due relazioni di esempio (studenti/S&P 500 e tennis/Apple). La regressione considera sia un modello autonomo sia un modello assistito dalla valutazione MMR. La serie FRED costituisce una fonte distinta dalle singole vendite.

Il dataset Vehicle Sales Data (`car_prices.csv`, nell'archivio `archive.zip`) contiene 558.837 record di vendite del 2014–2015 e 16 colonne. Ogni riga rappresenta una vendita, non necessariamente un veicolo distinto. Le variabili sono:

| Variabili | Significato |
|---|---|
| year, make, model, trim | Anno del modello, marca, modello, allestimento |
| body, transmission | Carrozzeria e trasmissione |
| vin, state | Identificativo del veicolo e Stato |
| condition, odometer | Condizioni e lettura del contachilometri |
| color, interior, seller | Colore, interni, venditore |
| mmr, sellingprice, saledate | Valutazione MMR, prezzo effettivo in USD e data di vendita |

### 1.1 Pulizia e controlli

Si escludono 12 record privi di prezzo e 26 record con data anomala costituita da cifre, compatibili con uno spostamento dei campi. Rimangono 558.799 vendite. Non si eliminano automaticamente i prezzi estremi: il minimo è 1 dollaro e il massimo 230.000 dollari. Si osservano 550.284 VIN distinti, senza valori mancanti; 8.326 VIN ricorrono più volte, per 16.841 vendite. Questi controlli motivano la suddivisione per VIN nella regressione.

La relazione presenta la versione consolidata degli esperimenti. Le prove intermedie di sviluppo e i dettagli della selezione degli iperparametri sono conservati nel branch `progetto1-versione-integrale` (commit `224faad`); non sono nuove analisi della versione di consegna. I risultati qui riportati provengono dalle esecuzioni effettive della versione integrale. La pipeline consolidata conserva le configurazioni iniziali e finali per riprodurre i confronti.

## 2. Analisi esplorativa

### 2.1 Prezzo

| Indicatore | USD |
|---|---:|
| Minimo | 1 |
| Primo quartile | 6.900 |
| Mediana | 12.100 |
| Media | 13.611,36 |
| Terzo quartile | 18.200 |
| Massimo | 230.000 |

La media supera la mediana: la distribuzione è asimmetrica a destra. La fascia 10–12 mila dollari è particolarmente frequente (60.752 vendite). Il grafico limita l'intervallo visualizzato per rendere leggibile la parte centrale, senza rimuovere i prezzi estremi dai dati.

![Distribuzione dei prezzi di vendita](risultati/distribuzione_prezzi.png)

### 2.2 Anno, percorrenza e condizioni

Gli anni dei modelli vanno dal 1982 al 2015. I modelli 2012–2014 rappresentano 281.541 vendite (50,38%). Il prezzo mediano cresce da 1.300 USD per l'anno 2000 a 21.500 USD per il 2015. Il confronto è trasversale e non misura la svalutazione nel tempo di uno stesso veicolo.

![Distribuzione degli anni dei modelli](risultati/distribuzione_anni.png)

![Prezzo mediano per anno](risultati/prezzo_mediano_per_anno.png)

Il contachilometri presenta 94 valori mancanti e 1.387 letture sospette (1.315 uguali a 1 e 72 uguali a 999999). Non si assume un'unità di misura non documentata. Il prezzo diminuisce al crescere della lettura:

| Fascia di percorrenza | Vendite | Prezzo mediano USD |
|---|---:|---:|
| Meno di 25.000 | 118.461 | 18.400 |
| 25.000–49.999 | 151.646 | 15.500 |
| 50.000–99.999 | 151.329 | 10.400 |
| Da 100.000 | 137.269 | 3.900 |

Escludendo le letture sospette la mediana della prima fascia è 18.500 USD. Per il modello predittivo queste letture saranno trattate come mancanti, conservando un indicatore dedicato.

I valori delle condizioni sono ricondotti alla scala 1–5 mantenendo i valori già nella scala e dividendo per dieci i codici a due cifre validi. Si ottengono 41 livelli, 547.005 valori presenti e 11.794 mancanti. La mediana è 3,6. I prezzi mediani passano da 1.700 USD per condizione 1 a 22.100 USD per condizione 5. Le vendite con condizione mancante hanno un prezzo mediano più basso (4.300 contro 12.300 USD), motivando un indicatore di mancanza.

![Distribuzione delle condizioni](risultati/distribuzione_condition.png)

![Prezzo mediano per condizione](risultati/prezzo_mediano_per_condition.png)

### 2.3 Marca, modello e carrozzeria

Tra le marche osservate Ford è la più frequente (93.996 vendite), seguita da Chevrolet e Nissan. Frequenza e prezzo sono informazioni distinte: tra marche con almeno 100 vendite, Bentley ha una mediana di 62.250 USD e Porsche di 41.000 USD. Queste frequenze descrivono il campione, non quote dell'intero mercato. Il modello Nissan Altima compare 19.349 volte; anche all'interno della stessa marca i prezzi possono essere molto diversi (Ford Explorer 22.100 USD, Focus 10.100 USD).

![Marche più vendute](risultati/marche_piu_vendute.png)

![Prezzo mediano per marca](risultati/prezzo_mediano_per_marca.png)

![Modelli più venduti](risultati/modelli_piu_venduti.png)

Sedan e SUV costituiscono le carrozzerie più frequenti (241.332 e 143.844 vendite). Le mediane sono 11.000 e 15.100 USD; per Mega Cab la mediana è 28.600 USD su 111 vendite. I boxplot descrivono la dispersione delle principali carrozzerie; l'eventuale omissione grafica dei punti estremi non implica la loro eliminazione dai dati.

![Carrozzerie più vendute](risultati/carrozzerie_piu_vendute.png)

![Prezzo mediano per carrozzeria](risultati/prezzo_mediano_per_carrozzeria.png)

![Distribuzione dei prezzi per carrozzeria](risultati/boxplot_prezzi_carrozzerie.png)

### 2.4 Correlazioni

Si confrontano le correlazioni lineari di Pearson e monotone di Spearman sulle 546.976 osservazioni complete per anno, percorrenza, condizione e prezzo. Il prezzo è positivamente associato all'anno e alle condizioni e negativamente alla percorrenza.

| Variabile | Pearson con prezzo | Spearman con prezzo |
|---|---:|---:|
| Anno | 0,5799 | 0,6695 |
| Percorrenza | −0,5782 | −0,6988 |
| Condizioni | 0,5388 | 0,6167 |

Anno e percorrenza sono a loro volta fortemente correlati (Pearson −0,7723). Le correlazioni non dimostrano causalità, ma orientano la scelta delle variabili.

![Matrice di Pearson](risultati/correlazione_pearson.png)

![Matrice di Spearman](risultati/correlazione_spearman.png)

![Confronto delle correlazioni con il prezzo](risultati/correlazioni_con_prezzo.png)

## 3. Regressione del prezzo

### 3.1 Metodologia e preprocessing

Il prezzo effettivo è la variabile target. Si studiano due configurazioni: AY, basata sulle caratteristiche del veicolo, e BO, che aggiunge la valutazione Manheim Market Report (MMR). Il MMR diretto costituisce un benchmark. Il momento di produzione della singola valutazione non è documentato nel dataset: BO è utilizzabile in pratica soltanto se il MMR è disponibile prima della vendita; non si esclude un rischio di leakage temporale. AY costituisce il modello autonomo principale.

La suddivisione casuale per VIN (seed 42, 80/20 sui VIN ordinati) evita che lo stesso veicolo appartenga a training e test. Si ottengono 447.030 vendite di 440.227 VIN nel training e 111.769 vendite di 110.057 VIN nel test, senza sovrapposizione. La cross-validation a cinque fold usa GroupKFold per VIN. Ogni fold contiene 89.406 vendite di validazione. Preprocessing, mediane, scaler e categorie vengono appresi sul sottoinsieme di addestramento. Il test era già stato consultato nelle prime regressioni preliminari: la valutazione conclusiva non è una validazione completamente indipendente. La suddivisione non è temporale.

Le otto variabili numeriche definitive sono:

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

### 3.2 Modelli e configurazioni

La regressione lineare stima una combinazione lineare delle feature; Ridge aggiunge una penalità L2 ai coefficienti. Decision Tree partiziona lo spazio delle feature per ridurre l'errore quadratico. Random Forest combina alberi costruiti su campioni e sottoinsiemi di feature; Gradient Boosting costruisce alberi in sequenza correggendo gli errori del modello precedente.

| Modello | Parametri iniziali | Finali AY | Finali BO |
|---|---|---|---|
| Linear Regression | tolleranza 10⁻⁶ | invariati | invariati |
| Ridge | alpha=1 | alpha=0,01 | alpha=100 |
| Decision Tree | depth=20, leaf=10, split=20 | depth=None, leaf=5, split=10 | depth=10, leaf=20, split=40 |
| Random Forest | 50 alberi, depth=20, leaf=10, split=20, features=0,3, samples=0,8 | 50, None, 5, 10, 0,5, 1 | 50, 15, 10, 20, 0,5, 0,8 |
| Gradient Boosting | 50 alberi, depth=4, leaf=10, split=20, features=0,3, subsample=0,5 | 250, 20, 5, 10, 0,5, 1 | 150, 12, 10, 20, 0,5, 0,5 |

Gradient Boosting usa learning rate 0,1; gli alberi usano random_state=42; Ridge usa lsqr, tolleranza 10⁻⁶ e massimo 10.000 iterazioni. Gli ordini finali sono quelli scelti mediante screening sul training, con alcune prove su due fold e validazione finale su cinque. Non si tratta di una ricerca esaustiva o di una nested cross-validation. Il codice di consegna riproduce le configurazioni congelate, non una nuova selezione.

### 3.3 Validazione e confronto

Per gli errori e_i = y_i − ŷ_i si calcolano MAE = media(|e_i|), RMSE = radice della media(e_i²) e R² = 1 − SSE/SST. MAE e RMSE sono espressi in dollari. Le previsioni OOF sono ottenute su osservazioni non usate per il fit del relativo fold; si aggregano tutte le previsioni prima di calcolare le metriche.

Le previsioni negative dei regressori lineari e di alcuni Gradient Boosting sono fisicamente incompatibili con i prezzi positivi. Si applica a tutti i regressori il clipping ŷ = max(1, ŷ). Poiché i prezzi osservati sono almeno 1 USD, questa trasformazione non aumenta l'errore assoluto o quadratico. Il valore minimo non garantisce da solo la plausibilità economica. Nella tabella il confronto fra configurazioni iniziali e ottimizzate usa le previsioni originali, prima del clipping.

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

![Confronto del MAE OOF dei regressori definitivi](risultati/regressione_oof_mae.png)

Gradient Boosting è il migliore per MAE nelle due configurazioni. Il clipping riduce soprattutto gli errori dei regressori lineari in AY; non modifica la graduatoria per MAE. La tabella successiva riporta le valutazioni con clipping e il benchmark MMR non modificato.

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

![Confronto del MAE sul test](risultati/regressione_test_mae.png)

### 3.4 Interpretazione degli errori

Gradient Boosting AY ottiene un MAE di 1.230,19 USD, mentre BO ottiene 901,06 USD. BO riduce il MAE del 26,75% rispetto ad AY e del 17,24% rispetto al MMR diretto. Ridge BO è un'alternativa economica in termini computazionali: il fit definitivo ha richiesto circa 2,08 secondi contro 321,34 del Gradient Boosting BO, nell'ambiente originale; il MAE è 959,51 USD. I tempi dipendono dall'hardware e non sono criteri di equivalenza numerica.

Il RMSE sul test aumenta rispetto alle OOF per tutti i regressori, pur con MAE generalmente stabile. La quota di errore quadratico concentrata nell'1% peggiore del test è 48,08% per GB AY e 46,92% per GB BO. La fascia da 50.000 USD (746 vendite nel test) contribuisce in modo importante all'aumento dell'errore quadratico. In questa fascia il MAE di GB BO è 3.603,06 USD contro 3.443,09 del MMR. L'analisi diagnostica non esclude queste vendite dalle metriche ufficiali e non modifica il modello dopo il test.

![MAE sul test per fascia di prezzo: Gradient Boosting e MMR](risultati/regressione_fasce_mae.png)

### 3.5 Interpretazione delle feature

I coefficienti delle regressioni lineari sono riferiti alle feature trasformate: ad esempio l'età di Linear Regression AY ha coefficiente −6.924,14, la percorrenza logaritmica −681,52 e la condizione +1.134,67. Non rappresentano variazioni in dollari per anno o unità di percorrenza originale; inoltre le feature derivate sono dipendenti. Le variabili categoriche non sono confrontate sommando indiscriminatamente migliaia di coefficienti.

![Coefficienti numerici AY](risultati/interpretazione_numeriche_AY.png)

![Coefficienti numerici BO](risultati/interpretazione_numeriche_BO.png)

Per i modelli ad albero si aggrega la riduzione normalizzata dell'impurità (MDI) per blocco. In AY il blocco numerico raccoglie circa il 51–53% dell'importanza. In Gradient Boosting BO, MMR raccoglie il 74,17% e le numeriche il 23,36%. MDI può privilegiare feature con molte possibili suddivisioni e non misura direttamente l'effetto sul prezzo.

![Importanze MDI AY](risultati/interpretazione_blocchi_mdi_AY.png)

![Importanze MDI BO](risultati/interpretazione_blocchi_mdi_BO.png)

La Permutation Importance dei Gradient Boosting misura l'aumento del MAE permutando gruppi di feature su 10.000 vendite del test, con cinque ripetizioni e seme 42. Si permutano insieme le numeriche e, separatamente, marca/modello/allestimento per limitare incoerenze interne.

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

![Permutation Importance AY](risultati/permutazione_importanza_AY.png)

![Permutation Importance BO](risultati/permutazione_importanza_BO.png)

Le due tecniche confermano l'importanza delle caratteristiche numeriche in AY e del MMR in BO. La permutazione può produrre combinazioni incoerenti tra gruppi correlati; non equivale alla rimozione e al riaddestramento di una feature e non dimostra causalità. Le differenze AY–BO includono anche gli iperparametri selezionati separatamente.

## 4. Clustering

### 4.1 Metodo e preprocessing

In coerenza con le tesine di esempio (studenti, capitolo 4; tennis, §§4.5–4.7), confrontiamo K-Means e DBSCAN mediante standardizzazione, PCA, metodo del gomito e silhouette. La consegna richiede il clustering, ma non prescrive un algoritmo specifico.

Usiamo tutte le 558.799 vendite per il preprocessing descrittivo. Le tre caratteristiche sono età (anno di vendita meno anno del modello), percorrenza e condizione normalizzata. Il prezzo non entra nel clustering. Le 1.387 percorrenze sospette (1 e 999999) sono trattate come mancanti, oltre alle 94 già mancanti. Imputiamo 1.481 percorrenze e 11.794 condizioni mediante mediana; l'età non presenta valori mancanti. Le mediane sono rispettivamente 3 anni, 52.401 unità originali del contachilometri e 3,6. StandardScaler produce media prossima a zero e deviazione standard unitaria. Non assumiamo un'unità di percorrenza non verificata.

La PCA spiega il 74,877% della varianza con PC1, il 18,082% con PC2 e il 7,041% con PC3. Le prime due componenti conservano il 92,959%; sono usate per visualizzare i gruppi, mentre gli algoritmi operano sulle tre feature standardizzate.

![Varianza spiegata dalla PCA](risultati/clustering_pca_varianza.png)

### 4.2 K-Means: scelta di k

K-Means viene addestrato sul dataset completo con n_init=10 e random_state=42. Si confrontano k da 1 a 6; la silhouette è calcolata sullo stesso campione casuale di 3.000 vendite e non è definita per k=1.

| k | WCSS | Silhouette |
|---:|---:|---:|
| 1 | 1676397.00 | — |
| 2 | 760580.07 | 0.498520 |
| 3 | 571742.35 | 0.371599 |
| 4 | 456595.91 | 0.393023 |
| 5 | 389582.37 | 0.375195 |
| 6 | 340755.63 | 0.300900 |

![Metodo del gomito](risultati/clustering_kmeans_elbow.png)

![Silhouette per k](risultati/clustering_kmeans_silhouette.png)

Il gomito e il massimo della silhouette (0,498520) indicano k=2 tra i candidati. La riduzione del WCSS da k=1 a k=2 è del 54,63%. I due gruppi sono descritti attraverso le mediane delle caratteristiche osservate, escludendo i mancanti e le percorrenze sospette; il prezzo è utilizzato soltanto a posteriori.

| Cluster | Vendite | Quota (%) | Età mediana | Percorrenza mediana | Condizione mediana | Prezzo mediano (USD) |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 186453 | 33.37 | 9.0 | 119636.0 | 2.5 | 4500.0 |
| 1 | 372346 | 66.63 | 2.0 | 35140.0 | 4.0 | 15400.0 |

![K-Means nel piano PCA](risultati/clustering_kmeans_pca.png)

Il cluster 0 contiene veicoli più datati, con maggiore percorrenza e condizioni inferiori; il cluster 1 contiene veicoli più recenti e meglio conservati. Il prezzo mediano del secondo è circa 3,42 volte quello del primo, pur non essendo stato utilizzato per formare i gruppi.

### 4.3 DBSCAN

Per contenere il costo di memoria usiamo un campione casuale senza reinserimento di 10.000 vendite (seme 42). Per min_samples=5 e 10, i candidati eps sono i quantili 90%, 95% e 98% delle distanze al vicino corrispondente, includendo il punto stesso. Non si tratta di una ricerca automatica del gomito. La silhouette esclude il rumore da un sottoinsieme fisso di 3.000 osservazioni.

![Distanze ordinate ai vicini](risultati/clustering_dbscan_kdistance.png)

| min_samples | eps | Cluster | Rumore (%) | Silhouette senza rumore | Gruppo maggiore (%) |
|---:|---:|---:|---:|---:|---:|
| 5 | 0.239538 | 47 | 7.07 | -0.147208 | 17.95 |
| 5 | 0.294559 | 7 | 3.30 | 0.113838 | 95.82 |
| 5 | 0.443894 | 7 | 1.23 | 0.207147 | 97.67 |
| 10 | 0.290773 | 2 | 6.25 | 0.363393 | 93.37 |
| 10 | 0.387504 | 4 | 2.75 | 0.223746 | 96.47 |
| 10 | 0.576364 | 2 | 1.10 | 0.323797 | 98.45 |

Selezioniamo m10_q90 (eps=0,29077280233992026, min_samples=10), che massimizza la silhouette tra le sei prove. La soluzione è fortemente sbilanciata.

| Gruppo | Vendite | Quota (%) | Età mediana | Percorrenza mediana | Condizione mediana | Prezzo mediano (USD) |
|---:|---:|---:|---:|---:|---:|---:|
| -1 | 625 | 6.25 | 11.0 | 161899.5 | 2.7 | 2800.0 |
| 0 | 9337 | 93.37 | 3.0 | 48415.0 | 3.6 | 12800.0 |
| 1 | 38 | 0.38 | 1.0 | 27051.0 | 1.0 | 8250.0 |

![DBSCAN nel piano PCA](risultati/clustering_dbscan_pca.png)

Il cluster 0 comprende il 93,37% del campione; il cluster 1 comprende 38 vendite di veicoli relativamente recenti ma con condizioni mediane pari a 1. Il rumore (-1) comprende 625 vendite, tipicamente più datate e con percorrenza elevata. Il rumore non è necessariamente un errore nei dati.

### 4.4 Confronto conclusivo

| Algoritmo | Silhouette sul campione di valutazione | Numero valutato | Silhouette sulle stesse osservazioni non rumorose |
|---|---:|---:|---:|
| K-Means | 0,513365 | 3000 | 0,520138 |
| DBSCAN | 0,363393 | 2794 | 0,363393 |

Il sottoinsieme comune contiene 2.794 vendite. K-Means è preferito per la maggiore silhouette e la segmentazione più interpretabile; il suo fit riguarda l'intero dataset, quello DBSCAN soltanto il campione, per cui il confronto non dimostra superiorità universale. Non è necessario introdurre HDBSCAN o ulteriori tecniche: la segmentazione risponde all'obiettivo descrittivo con due macrogruppi, senza implicare l'esistenza di due categorie naturali nettamente separate.


## 5. Serie temporali

Per studiare l’andamento dei prezzi nel tempo abbiamo utilizzato la serie mensile FRED `CUUR0000SETA02`, un indice dei prezzi al consumo di auto e camion usati negli Stati Uniti. Il dataset _Vehicle Sales Data_ descrive il prezzo in USD di ciascuna vendita. La serie FRED permette di osservare come cambia, mese dopo mese, il livello dei prezzi dell’intera categoria.

Il periodo osservato va da dicembre 1952 a ottobre 2026. La verifica delle date ha confermato che sono presenti tutti gli 887 mesi del periodo. Il valore dell’indice è disponibile per 881 mesi. I sei valori mancanti si concentrano nel 1968.

### 5.1 Andamento dei prezzi rispetto a dicembre 1952

Per rendere intuitiva la lettura del grafico abbiamo preso dicembre 1952 come punto di partenza. Per ogni mese abbiamo diviso il valore dell’indice per quello iniziale, sottratto 1 e moltiplicato il risultato per 100. In questo modo dicembre 1952 corrisponde allo 0% e un valore di +100% indica che i prezzi sono raddoppiati rispetto a quel mese.

![Variazione percentuale dei prezzi di auto e camion usati negli Stati Uniti rispetto a dicembre 1952](risultati/serie_prezzi_fred.png)

_Figura 32. Variazione dei prezzi di auto e camion usati negli Stati Uniti rispetto a dicembre 1952. La linea tratteggiata indica il livello di partenza (0%). Le interruzioni nel 1968 corrispondono ai mesi per cui manca il valore dell’indice. Fonte: FRED, serie `CUUR0000SETA02`._

A ottobre 2026 l’indice è circa **6,4 volte quello di dicembre 1952**, con un aumento complessivo del **537%**. L’aumento non è stato uniforme. Il grafico mostra una forte crescita nei primi anni 2020, seguita da una diminuzione rispetto al picco.

### Variazioni dei prezzi rispetto all’anno precedente

Per individuare i periodi di maggiore aumento e diminuzione dei prezzi su base annua, abbiamo confrontato il valore dell’indice di ciascun mese con quello dello stesso mese dell’anno precedente. I primi 12 mesi non hanno un termine di confronto nella serie. Ciascuno dei sei valori mancanti del 1968 impedisce inoltre due confronti: quello relativo al mese stesso e quello relativo allo stesso mese del 1969. Abbiamo così ottenuto **863 confronti annuali validi**.

L’aumento più forte si è verificato tra **giugno 2020 e giugno 2021**, quando i prezzi di auto e camion usati negli Stati Uniti sono cresciuti del **45,24%**. In un solo anno il livello dei prezzi è quindi aumentato di quasi la metà. Il calo più forte si è registrato tra **aprile 1953 e aprile 1954**, con una diminuzione del **18,77%**.

### 5.2 Analisi statistica e forecasting

L'analisi definitiva riprende la metodologia dei due esempi del Progetto 1 (`Classificazione_clustering_timeSeries.pdf` e `DescAnalysis_Class_Cluster_Forec.pdf`, capitolo 5 per il secondo), che confrontano modelli ARIMA e SARIMAX e valutano gli errori di previsione. Qui si usa SARIMA senza regressori esogeni, con periodicità mensile pari a 12. La serie è mantenuta nella versione già acquisita, senza aggiornarla.

#### Diagnostica del training

Il training va da dicembre 1952 a ottobre 2024 (863 mesi, 857 valori osservati); il test da novembre 2024 a ottobre 2026 (24 mesi, tutti osservati). Solo per STL, ADF, ACF e PACF si interpolano linearmente i sei mesi mancanti del 1968 all'interno del training, lasciando intatto il CSV originale. La decomposizione STL additiva robusta con periodo 12 evidenzia un trend di lungo periodo, oscillazioni stagionali e una maggiore variabilità dopo il 2020.

![Decomposizione STL del training](risultati/fred_stl.png)

Il test ADF con intercetta e selezione dei ritardi tramite AIC verifica l'ipotesi nulla di radice unitaria. Al livello del 5% non si rifiuta l'ipotesi sui livelli, mentre la si rifiuta sulle prime differenze.

| Serie | Statistica ADF | p-value | Ritardi | Osservazioni effettive |
|---|---:|---:|---:|---:|
| Livelli | -0,565060 | 0,878683 | 21 | 841 |
| Prima differenza | -5,431859 | 0,000002903 | 21 | 840 |

![Livelli e prima differenza](risultati/fred_differenziazione.png)

La prima differenziazione motiva d=1; non garantisce però la costanza della varianza. Le ACF e PACF delle differenze mostrano dipendenze ai primi ritardi e picchi dell'ACF a 12 e 24 mesi, motivando il confronto con una componente stagionale.

![ACF e PACF delle differenze mensili](risultati/fred_acf_pacf.png)

#### Selezione e diagnostica dei modelli

Si stimano quattro ARIMA senza deriva e tre estensioni stagionali del migliore ARIMA, mantenendo D=0. I sei valori mancanti rimangono nelle posizioni originali e sono gestiti dalla formulazione in spazio di stato. Tutti i sette fit convergono. La scelta avviene mediante il minimo AIC entro ciascuna famiglia, esclusivamente sul training.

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

| Modello | Ritardo | Q Ljung-Box | p-value |
|---|---:|---:|---:|
| ARIMA(3, 1, 0) | 12 | 76.106 | 9.55268e-13 |
| ARIMA(3, 1, 0) | 24 | 147.287 | 5.74804e-21 |
| SARIMA(3, 1, 0)x(1, 0, 1, 12) | 12 | 52.447 | 4.76572e-09 |
| SARIMA(3, 1, 0)x(1, 0, 1, 12) | 24 | 79.568 | 2.20746e-09 |

![Innovazioni standardizzate e ACF dei residui](risultati/fred_residui_modelli.png)

La componente stagionale attenua le autocorrelazioni ai ritardi 12 e 24, ma tutti i test rifiutano l'ipotesi nulla di assenza di autocorrelazione al 5%. La dinamica residua e la variabilità elevata dopo il 2020 limitano l'adeguatezza dei modelli e l'affidabilità degli intervalli di previsione. Non si procede a ulteriore tuning.

#### Valutazione delle previsioni

I modelli selezionati e il benchmark naïve (178,744 punti indice) prevedono tutti i 24 mesi del test a origine fissa, senza aggiornamenti con i valori osservati nel test. MAE e RMSE sono espressi in punti indice, MAPE in percentuale.

| Modello | MAE | RMSE | MAPE |
|---|---:|---:|---:|
| Naive | 4.604083 | 5.381695 | 2.493578% |
| ARIMA | 3.776326 | 4.573389 | 2.047293% |
| SARIMA | 3.122354 | 3.498420 | 1.703603% |

![Confronto delle previsioni sul test](risultati/fred_forecast_test.png)

SARIMA ottiene il MAE più basso, con una riduzione del 32,18% rispetto al naïve e del 17,32% rispetto ad ARIMA; il RMSE diminuisce del 34,99% rispetto al naïve. La componente stagionale riproduce meglio le oscillazioni, pur sottostimando il picco estivo del 2025 e sovrastimando alcuni mesi iniziali del 2026. Il test era già stato consultato nell'esperimento preliminare e viene ora utilizzato anche per scegliere il modello della proiezione; non costituisce una validazione indipendente del vincitore.

#### Proiezione illustrativa a dodici mesi

SARIMA viene ristimato una sola volta sull'intera serie (887 mesi, 881 osservati), mantenendo gli ordini selezionati. La proiezione da novembre 2026 a ottobre 2027 è riferita all'ultimo dato del dataset (180,768 a ottobre 2026), non a dati aggiornati successivamente.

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

![Proiezione SARIMA e intervalli di previsione](risultati/fred_forecast_futuro.png)

La proiezione puntuale raggiunge il minimo a febbraio 2027 (174,139) e il massimo a luglio (181,729); termina a ottobre 2027 a 178,443, circa l'1,29% sotto ottobre 2026. Gli intervalli nominali al 95% si ampliano con l'orizzonte; la loro copertura effettiva non è verificata e può risentire dei limiti dei residui. La previsione riguarda un indice aggregato dei prezzi, non il prezzo in dollari di un singolo veicolo.

Il confronto è circoscritto alle sette specificazioni e a un solo periodo di test: SARIMA è il migliore tra i modelli provati, non necessariamente in altri periodi. L'analisi si conclude qui, in linea con gli esempi e senza introdurre nuovi algoritmi.

## 6. Conclusioni

Il progetto mostra che le caratteristiche dei veicoli consentono una previsione del prezzo utile, con Gradient Boosting AY quale migliore regressore autonomo tra quelli confrontati. Il MMR migliora la previsione se disponibile prima della vendita; BO è pertanto un risultato condizionale. Gli errori estremi e la non indipendenza completa del test sono limiti da considerare. K-Means individua due macrosegmenti differenziati per età, percorrenza, condizioni e prezzo, con maggiore separazione rispetto al DBSCAN provato. Nella serie mensile FRED, SARIMA migliora la previsione rispetto al benchmark costante e ad ARIMA, ma l'autocorrelazione residua impedisce di considerare gli intervalli come una garanzia.

Le tre analisi rispondono a domande complementari: stima del prezzo individuale, descrizione dei segmenti di mercato e previsione dell'indice aggregato. I risultati descrivono i dataset e i periodi esaminati, non una validità universale dei modelli.

## Fonti e riproducibilità

- Vehicle Sales Data, archivio `archive.zip`, file `car_prices.csv` (snapshot utilizzato nel progetto).
- FRED/BLS, [CPI Used Cars and Trucks, CUUR0000SETA02](https://fred.stlouisfed.org/series/CUUR0000SETA02), snapshot fino a ottobre 2026.
- Manheim, [Manheim Market Report](https://site.manheim.com/tutorials/manheim-market-report-help).
- Materiale del corso Data Science UNIVPM, Parti 1–8 sulle serie temporali; consegna del Progetto 1; tesine `Classificazione_clustering_timeSeries.pdf` e `DescAnalysis_Class_Cluster_Forec.pdf`.
- Per eseguire il codice e consultare le tabelle complete: `DOCUMENTAZIONE.md` e `README.md`.

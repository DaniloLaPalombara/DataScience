# Used Car Market Analysis

## 1. Introduzione e obiettivi

Il progetto studia il mercato delle automobili usate attraverso tre attività: regressione del prezzo di vendita, segmentazione dei veicoli mediante clustering e previsione di un indice mensile dei prezzi. La struttura segue la consegna del Progetto 1 e le due relazioni di esempio (studenti/S&P 500 e tennis/Apple). La regressione considera sia un modello autonomo sia un modello assistito dalla valutazione MMR. La serie FRED costituisce una fonte distinta dalle singole vendite.

La prima domanda riguarda la possibilità di stimare il prezzo di vendita di una specifica automobile sulla base delle sue caratteristiche. La seconda riguarda la presenza di segmenti omogenei rispetto all’età, all’utilizzo e allo stato di conservazione. La terza considera l’evoluzione nel tempo del livello generale dei prezzi. Le tre domande si riferiscono a unità di analisi differenti e richiedono quindi procedure di valutazione differenti.

L’implementazione è in Python: NumPy e SciPy per le operazioni numeriche, scikit-learn per preprocessing, regressione e clustering, Matplotlib per i grafici, Statsmodels per i modelli statistici temporali e Joblib per gli artefatti di addestramento. L’ambiente di riferimento è Python 3.12.10 su Windows 11; le versioni esatte delle dipendenze sono conservate in requirements.txt. Il lavoro utilizza la configurazione consolidata e verificata sul dataset reale, senza introdurre ulteriori esperimenti.

La relazione presenta la versione consolidata degli esperimenti (branch progetto1-consegna, commit 7a5de5b). Le prove intermedie di sviluppo e i dettagli della selezione degli iperparametri sono conservati nel branch `progetto1-versione-integrale` (commit `224faad`); non sono nuove analisi della versione di consegna. I risultati qui riportati provengono dalle esecuzioni effettive della versione integrale. La pipeline consolidata conserva le configurazioni iniziali e finali per riprodurre i confronti.

Tutti i grafici della relazione sono elaborazioni sui dataset utilizzati nel progetto, salvo l’indicazione della fonte dell’indice FRED.

## 2. Dataset e preparazione dei dati

Il dataset Vehicle Sales Data (`car_prices.csv`, nell'archivio `archive.zip`) contiene 558.837 record di vendite del 2014–2015 e 16 colonne. Ogni riga rappresenta una vendita, non necessariamente un veicolo distinto. Le variabili sono:

| Variabili | Significato |
|---|---|
| year, make, model, trim | Anno del modello, marca, modello, allestimento |
| body, transmission | Carrozzeria e trasmissione |
| vin, state | Identificativo del veicolo e Stato |
| condition, odometer | Condizioni e lettura del contachilometri |
| color, interior, seller | Colore, interni, venditore |
| mmr, sellingprice, saledate | Valutazione MMR, prezzo effettivo in USD e data di vendita |

### 2.1 Qualità delle variabili

Prima del filtraggio, il controllo dei campi vuoti individua situazioni diverse per frequenza e significato. L'assenza del prezzo compromette direttamente il target della regressione, mentre l'assenza di una caratteristica può essere gestita durante il preprocessing. I conteggi seguenti provengono dal controllo dell'archivio originale, non dal dataset dopo la pulizia.

| Variabile | Celle vuote | Variabile | Celle vuote |
|---|---:|---|---:|
| year | 0 | condition | 11.820 |
| make | 10.301 | odometer | 94 |
| model | 10.399 | color | 749 |
| trim | 10.651 | interior | 749 |
| body | 13.195 | seller | 0 |
| transmission | 65.352 | mmr | 38 |
| vin | 4 | sellingprice | 12 |
| state | 0 | saledate | 12 |

La trasmissione è la variabile con più valori mancanti (circa l'11,7% dei record originari). I quattro VIN vuoti sono associati a righe con data anomala e vengono rimossi dal filtraggio. I dodici record senza prezzo sono anche privi della data di vendita. La presenza di valori mancanti è quindi descritta prima di scegliere le strategie di preprocessing, senza sostituire automaticamente i campi vuoti con zero.

### 2.2 Pulizia e controlli

La preparazione dei dati segue una procedura ETL (Extract, Transform, Load): l'archivio viene aperto, le righe vengono controllate e la versione filtrata viene salvata separatamente. La verifica del numero di campi è necessaria, ma non sufficiente: una riga può contenere 16 campi e avere comunque valori associati alle colonne sbagliate. È per questo che si controllano anche la struttura della data, la presenza del prezzo e la coerenza del VIN. Un esempio effettivo è il record Volkswagen Jetta in cui il valore automatic compare nel VIN, mentre un identificativo del veicolo compare nello Stato. Una data composta soltanto da cifre in questo contesto non è interpretabile come la normale data di vendita.

La scelta di escludere le 38 righe anomale evita di attribuire a una variabile valori che appartengono a un'altra. La percentuale rimossa è circa lo 0,0068% del dataset originale. Al contrario, una lettura sospetta del contachilometri o un punteggio mancante non impediscono di utilizzare tutte le altre informazioni della vendita: questi problemi vengono affrontati con trasformazioni mirate. Il VIN serve a identificare osservazioni dipendenti, non viene utilizzato come predittore. La vendita ripetuta dello stesso veicolo è infatti una possibilità reale e non deve essere confusa automaticamente con una duplicazione errata.

Si escludono 12 record privi di prezzo e 26 record con data anomala costituita da cifre, compatibili con uno spostamento dei campi. Rimangono 558.799 vendite. Non si eliminano automaticamente i prezzi estremi: il minimo è 1 dollaro e il massimo 230.000 dollari. Si osservano 550.284 VIN distinti, senza valori mancanti; 8.326 VIN ricorrono più volte, per 16.841 vendite. Questi controlli motivano la suddivisione per VIN nella regressione.

## 3. Analisi esplorativa

### 3.1 Prezzo

L'analisi descrittiva ha due funzioni complementari: comprendere la composizione del campione e individuare le criticità che possono influenzare il modello. Nel caso del prezzo, la media è sensibile agli estremi; la mediana, invece, separa le osservazioni ordinate in due metà ed è più robusta rispetto a una coda lunga. Il primo e il terzo quartile delimitano il 50% centrale delle osservazioni. La loro differenza, 11.300 USD, rappresenta lo scarto interquartile (IQR). La presenza di valori molto elevati rispetto alla mediana suggerisce di affiancare al MAE una metrica più sensibile agli errori di grande entità, quale il RMSE.

I prezzi estremi sono mantenuti nel dataset perché non è disponibile una verifica indipendente che consenta di distinguere con certezza una transazione eccezionale da un errore di registrazione. Questa scelta è prudente rispetto alla rimozione arbitraria, ma comporta una maggiore sensibilità delle metriche quadratiche e richiede di discutere gli errori nelle fasce più costose.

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

_Figura 1 – Distribuzione dei prezzi di vendita. La concentrazione nella parte centrale e la coda verso destra spiegano perché la mediana sia inferiore alla media. La finestra del grafico non rappresenta tutti gli estremi._


### 3.2 Anno, percorrenza e condizioni

L'anno del modello è un indicatore indiretto dell'età del veicolo. Poiché le vendite non avvengono tutte nello stesso momento, per la regressione si costruisce l'età a partire dall'anno di vendita. La percorrenza descrive invece l'intensità di utilizzo accumulata: due veicoli dello stesso anno possono avere letture molto diverse. La condizione fornisce un terzo punto di vista, legato allo stato di conservazione. Considerare congiuntamente queste tre variabili permette di rappresentare differenze che nessuna delle tre può spiegare da sola.

La relazione tra anno del modello e prezzo non deve essere interpretata come una curva di deprezzamento longitudinale. I veicoli appartenenti a ciascun anno differiscono anche per marca, modello, allestimento e caratteristiche non osservate. Le coorti più antiche sono inoltre poco rappresentate, quindi le mediane riferite a pochi veicoli sono meno informative di quelle delle coorti recenti.

Gli anni dei modelli vanno dal 1982 al 2015. I modelli 2012–2014 rappresentano 281.541 vendite (50,38%). Il prezzo mediano cresce da 1.300 USD per l'anno 2000 a 21.500 USD per il 2015. Il confronto è trasversale e non misura la svalutazione nel tempo di uno stesso veicolo.

![Distribuzione degli anni dei modelli](risultati/distribuzione_anni.png)

_Figura 2 – Distribuzione degli anni dei modelli. Le osservazioni si concentrano nei modelli più recenti; il confronto fra anni lontani deve considerare la differente numerosità delle coorti._


![Prezzo mediano per anno](risultati/prezzo_mediano_per_anno.png)

_Figura 3 – Prezzo mediano per anno. L’aumento della mediana negli anni recenti è coerente con il ruolo dell’età nella previsione, ma non misura il deprezzamento di un singolo esemplare._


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

_Figura 4 – Distribuzione delle condizioni. La distribuzione discreta sulla scala normalizzata mostra concentrazioni in alcuni punteggi, in particolare 1,9._


![Prezzo mediano per condizione](risultati/prezzo_mediano_per_condition.png)

_Figura 5 – Prezzo mediano per condizione. La crescita tendenziale della mediana suggerisce che una migliore condizione sia associata a un maggiore prezzo di vendita._


### 3.3 Marca, modello e carrozzeria

Le variabili nominali presentano una difficoltà diversa da quelle numeriche: non esiste un ordinamento naturale tra Ford, Toyota e BMW, né tra una berlina e un SUV. Prima di calcolare le frequenze si uniformano le forme testuali per evitare che differenze di maiuscole e minuscole generino categorie artificiali. La normalizzazione riduce le marche distinte da 96 a 66 e le carrozzerie da 86 a 45. La costruzione di coppie marca-modello evita inoltre di trattare come necessariamente equivalenti denominazioni uguali appartenenti a produttori differenti.

I confronti di prezzo utilizzano prevalentemente mediane e un numero minimo di osservazioni per le graduatorie delle categorie più costose. Una categoria rara può avere un prezzo tipico molto elevato semplicemente perché contiene pochi esemplari particolari. La soglia di 100 vendite adottata nei grafici descrittivi non coincide con la soglia 5 della codifica predittiva: la prima riguarda la leggibilità e la stabilità del confronto, la seconda il compromesso tra dimensionalità e informazione nel training.

Tra le marche osservate Ford è la più frequente (93.996 vendite), seguita da Chevrolet e Nissan. Frequenza e prezzo sono informazioni distinte: tra marche con almeno 100 vendite, Bentley ha una mediana di 62.250 USD e Porsche di 41.000 USD. Queste frequenze descrivono il campione, non quote dell'intero mercato. Il modello Nissan Altima compare 19.349 volte; anche all'interno della stessa marca i prezzi possono essere molto diversi (Ford Explorer 22.100 USD, Focus 10.100 USD).

![Marche più vendute](risultati/marche_piu_vendute.png)

_Figura 6 – Marche più vendute. Ford domina il campione per numerosità. Il grafico riguarda le vendite osservate e non le quote nazionali di mercato._


![Prezzo mediano per marca](risultati/prezzo_mediano_per_marca.png)

_Figura 7 – Prezzo mediano per marca. La graduatoria per mediana differisce da quella per frequenza; il confronto è limitato alle marche con almeno 100 vendite._


![Modelli più venduti](risultati/modelli_piu_venduti.png)

_Figura 8 – Modelli più venduti. La coppia marca-modello permette di distinguere versioni commerciali diverse; la Nissan Altima è la più rappresentata._


Sedan e SUV costituiscono le carrozzerie più frequenti (241.332 e 143.844 vendite). Le mediane sono 11.000 e 15.100 USD; per Mega Cab la mediana è 28.600 USD su 111 vendite. I boxplot descrivono la dispersione delle principali carrozzerie; l'eventuale omissione grafica dei punti estremi non implica la loro eliminazione dai dati.

![Carrozzerie più vendute](risultati/carrozzerie_piu_vendute.png)

_Figura 9 – Carrozzerie più vendute. Berlina e SUV costituiscono la maggior parte delle vendite con carrozzeria nota, mentre le categorie di nicchia sono poco rappresentate._


![Prezzo mediano per carrozzeria](risultati/prezzo_mediano_per_carrozzeria.png)

_Figura 10 – Prezzo mediano per carrozzeria. Le tipologie di carrozzeria differiscono per fascia di prezzo. La soglia di numerosità evita di basare il confronto sui gruppi più piccoli._


![Distribuzione dei prezzi per carrozzeria](risultati/boxplot_prezzi_carrozzerie.png)

_Figura 11 – Distribuzione dei prezzi per carrozzeria. Le scatole rappresentano l’intervallo interquartile e la linea interna la mediana. La dispersione differisce tra le carrozzerie; i punti estremi non visualizzati restano nei dati._


### 3.4 Correlazioni

Il coefficiente di Pearson è il rapporto tra covarianza e prodotto delle deviazioni standard: misura intensità e direzione dell'associazione lineare. Spearman si ottiene applicando Pearson ai ranghi, gestendo i valori uguali mediante ranghi medi; rileva anche associazioni monotone non lineari. Entrambi variano tra −1 e 1. Un valore vicino a zero non esclude una relazione non monotona.

L'uso delle stesse osservazioni complete rende confrontabili le due matrici. Nel nostro caso i valori assoluti di Spearman con il prezzo superano quelli di Pearson, coerentemente con relazioni monotone che non sono necessariamente lineari. La forte dipendenza tra anno e percorrenza suggerisce inoltre di non leggere un coefficiente di regressione come effetto isolato di una variabile senza considerare le altre. Le correlazioni costituiscono una guida esplorativa, non un criterio sufficiente per escludere un predittore.

Si confrontano le correlazioni lineari di Pearson e monotone di Spearman sulle 546.976 osservazioni complete per anno, percorrenza, condizione e prezzo. Il prezzo è positivamente associato all'anno e alle condizioni e negativamente alla percorrenza.

| Variabile | Pearson con prezzo | Spearman con prezzo |
|---|---:|---:|
| Anno | 0,5799 | 0,6695 |
| Percorrenza | −0,5782 | −0,6988 |
| Condizioni | 0,5388 | 0,6167 |

Anno e percorrenza sono a loro volta fortemente correlati (Pearson −0,7723). Le correlazioni non dimostrano causalità, ma orientano la scelta delle variabili.

![Matrice di Pearson](risultati/correlazione_pearson.png)

_Figura 12 – Matrice di Pearson. I segni delle correlazioni mostrano l’associazione positiva del prezzo con anno e condizione e negativa con percorrenza._


![Matrice di Spearman](risultati/correlazione_spearman.png)

_Figura 13 – Matrice di Spearman. Le relazioni monotone con il prezzo sono più marcate in valore assoluto di quelle lineari._


![Confronto delle correlazioni con il prezzo](risultati/correlazioni_con_prezzo.png)

_Figura 14 – Confronto delle correlazioni con il prezzo. Il confronto sintetizza il segno e l’intensità delle associazioni, senza attribuire loro un significato causale._


## 4. Feature engineering e preparazione alla regressione

### 4.1 Trasformazioni e codifica delle variabili

Una pipeline predittiva deve separare le trasformazioni applicate ai dati dal loro apprendimento. Ad esempio, la mediana con cui sostituire una percorrenza mancante viene calcolata sui soli esempi di training; per un nuovo veicolo si riutilizza quella stessa mediana. Se si utilizzassero anche i valori del test per determinarla, parte dell'informazione del test entrerebbe nella costruzione del modello. Lo stesso principio vale per la media, la deviazione standard, l'insieme delle categorie e la loro frequenza.

Le feature numeriche rappresentano sia caratteristiche originali sia trasformazioni motivate dall'analisi esplorativa. Il logaritmo log(1+x) comprime le letture di percorrenza molto elevate mantenendo l'ordinamento e permettendo di rappresentare relazioni non lineari. L'età al quadrato introduce una curvatura nel modello lineare; l'interazione età-condizione permette che l'associazione della condizione con il prezzo vari al variare dell'età. La centratura prima del quadrato e del prodotto riduce la dipendenza dovuta alla costruzione di queste feature, senza eliminare necessariamente la multicollinearità. La standardizzazione z=(x−μ)/σ rende confrontabile la scala numerica delle feature e in particolare rende più interpretabile la penalizzazione Ridge.

Per le categorie nominali il One-Hot Encoding crea indicatori binari di appartenenza. Una codifica intera arbitraria imporrebbe invece un ordine non giustificato. La rappresentazione sparsa CSR memorizza principalmente i valori non nulli, una scelta utile quando migliaia di colonne contengono quasi sempre zeri. Le categorie rare sono riunite in un gruppo comune per evitare colonne con pochissimi esempi. La rimozione della categoria di riferimento limita le dipendenze esatte tra indicatori; non implica che tutte le dipendenze tra marca, modello e allestimento scompaiano.

Il MMR è trattato in un secondo scenario per distinguere una stima indipendente da una che dispone già di una valutazione di mercato. Il confronto non costituisce una prova causale dell'effetto della singola variabile MMR, poiché i due scenari adottano anche configurazioni finali degli algoritmi selezionate separatamente.

Il prezzo effettivo è la variabile target. Si studiano due configurazioni: AY, basata sulle caratteristiche del veicolo, e BO, che aggiunge la valutazione Manheim Market Report (MMR). Il MMR diretto costituisce un benchmark. Il momento di produzione della singola valutazione non è documentato nel dataset: BO è utilizzabile in pratica soltanto se il MMR è disponibile prima della vendita; non si esclude un rischio di leakage temporale. AY costituisce il modello autonomo principale.

### 4.2 Suddivisione del campione e configurazioni definitive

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

## 5. Regressione del prezzo

### 5.1 Modelli e configurazioni

La regressione è un problema di apprendimento supervisionato in cui, a differenza della classificazione, l'output è un valore numerico continuo. Sia x il vettore delle feature trasformate e y il prezzo osservato. I cinque modelli scelti rappresentano tre famiglie: modelli lineari, alberi decisionali ed ensemble di alberi. Il loro confronto consente di valutare se la maggiore flessibilità dei modelli non lineari migliori effettivamente la previsione rispetto a una relazione additiva più semplice.

**Linear Regression.** Il modello assume una funzione della forma ŷ = β₀ + Σⱼ βⱼxⱼ. I coefficienti sono stimati minimizzando la somma dei quadrati dei residui. La linearità riguarda i coefficienti delle feature già trasformate: grazie alle feature quadratiche e alle interazioni, la relazione con le variabili originali non deve essere strettamente lineare. Nel nostro caso rappresenta il riferimento per misurare il beneficio di algoritmi più flessibili.

**Ridge.** La regressione Ridge minimizza la somma dei quadrati degli errori più αΣⱼβⱼ². Con α positivo la penalizzazione riduce l'ampiezza dei coefficienti, contenendo la sensibilità a variabili ridondanti e a categorie poco rappresentate. Un α eccessivo può però produrre underfitting. La scelta di valori distinti per AY e BO riflette la diversa struttura informativa dei due scenari.

**Decision Tree.** L'albero costruisce una successione di partizioni binarie, scegliendo feature e soglie in modo da ridurre l'impurità. Per la regressione con criterio squared_error, ogni foglia predice la media dei target delle osservazioni che vi arrivano. Una maggiore profondità permette di distinguere più combinazioni di caratteristiche, ma aumenta il rischio di adattarsi alle particolarità del training. I parametri max_depth, min_samples_leaf e min_samples_split controllano tale complessità.

**Random Forest.** Il bagging costruisce più alberi utilizzando campioni bootstrap; a ogni suddivisione si considera un sottoinsieme casuale delle feature. La previsione finale è la media delle previsioni degli alberi. La diversificazione riduce la correlazione tra gli errori dei singoli alberi e può contenere la varianza rispetto a un albero isolato. I 50 alberi adottati sono un compromesso sperimentale, non una scelta universalmente ottimale.

**Gradient Boosting.** A differenza della foresta, gli alberi sono aggiunti in sequenza. Con perdita quadratica, ogni nuovo albero apprende approssimativamente i residui della previsione corrente; l'aggiornamento è Fₘ(x)=Fₘ₋₁(x)+νhₘ(x), con ν=0,1. Il numero di alberi, la profondità, il numero minimo di esempi per foglia e il campionamento regolano capacità e costo. I modelli finali AY e BO usano rispettivamente 250 e 150 alberi. La scelta dei parametri deriva dalla fase sperimentale archiviata e non da una ricerca svolta dopo la valutazione finale.

| Modello | Parametri iniziali | Finali AY | Finali BO |
|---|---|---|---|
| Linear Regression | tolleranza 10⁻⁶ | invariati | invariati |
| Ridge | alpha=1 | alpha=0,01 | alpha=100 |
| Decision Tree | depth=20, leaf=10, split=20 | depth=None, leaf=5, split=10 | depth=10, leaf=20, split=40 |
| Random Forest | 50 alberi, depth=20, leaf=10, split=20, features=0,3, samples=0,8 | 50, None, 5, 10, 0,5, 1 | 50, 15, 10, 20, 0,5, 0,8 |
| Gradient Boosting | 50 alberi, depth=4, leaf=10, split=20, features=0,3, subsample=0,5 | 250, 20, 5, 10, 0,5, 1 | 150, 12, 10, 20, 0,5, 0,5 |

Gradient Boosting usa learning rate 0,1; gli alberi usano random_state=42; Ridge usa lsqr, tolleranza 10⁻⁶ e massimo 10.000 iterazioni. Gli ordini finali sono quelli scelti mediante screening sul training, con alcune prove su due fold e validazione finale su cinque. Non si tratta di una ricerca esaustiva o di una nested cross-validation. Il codice di consegna riproduce le configurazioni congelate, non una nuova selezione.

### 5.2 Validazione e confronto

La validazione è progettata a livello di veicolo e non di singola riga. Una divisione casuale delle vendite potrebbe mettere lo stesso VIN in training e test, facendo apparire più facile la previsione grazie a informazioni su un veicolo già osservato. I VIN distinti vengono divisi in due insiemi disgiunti, e la cross-validation GroupKFold mantiene questa separazione anche all'interno del training. Il test misura quindi la capacità di generalizzare a VIN non utilizzati nell'addestramento, ma non simula necessariamente una previsione in un periodo futuro.

In ciascuno dei cinque fold si addestra sui quattro blocchi rimanenti e si predice sul blocco escluso. Le previsioni out-of-fold (OOF) vengono ricomposte nell'ordine originario: ciascuna vendita del training dispone di una previsione da un modello che non l'ha osservata durante il fit. Il MAE globale non è un semplice indice di adattamento al training; resta comunque influenzato dalla selezione storica dei parametri sugli stessi fold.

Il MAE rappresenta l'ampiezza media dell'errore in dollari e tratta linearmente gli scostamenti. Il RMSE penalizza maggiormente gli errori grandi perché eleva gli scostamenti al quadrato prima di calcolare la media. R² confronta la somma dei quadrati degli errori con quella di un predittore costante pari alla media del target valutato. Un R² elevato non significa che ogni previsione sia vicina al valore reale; è utile leggerlo insieme a MAE, RMSE e analisi per fascia.

Formule utilizzate: MAE = (1/n) Σᵢ|yᵢ−ŷᵢ|; RMSE = √[(1/n) Σᵢ(yᵢ−ŷᵢ)²]; R² = 1 − Σᵢ(yᵢ−ŷᵢ)² / Σᵢ(yᵢ−ȳ)².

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

_Figura 15 – Confronto del MAE OOF dei regressori definitivi. Il confronto iniziale e finale mostra un forte miglioramento degli alberi e degli ensemble, soprattutto nello scenario autonomo AY._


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

_Figura 16 – Confronto del MAE sul test. Gradient Boosting ha il MAE minimo in entrambi gli scenari; il benchmark MMR è riportato nello scenario BO._


### 5.3 Interpretazione degli errori

Per valutare il comportamento dei modelli non è sufficiente stabilire quale abbia il MAE più basso. Due modelli con lo stesso MAE possono distribuire l'errore in modo molto diverso: uno può essere mediamente stabile ma produrre poche previsioni molto sbagliate, l'altro può avere scostamenti più uniformi. La differenza fra MAE e RMSE rende visibile il peso dei valori estremi.

Si confrontano le fasce di prezzo effettivo per individuare le aree in cui la previsione è più difficile. Questo raggruppamento utilizza un valore noto soltanto dopo la vendita, quindi serve alla diagnosi e non può essere trasformato direttamente in una procedura di selezione del regressore per una vendita futura. Il comportamento dei veicoli costosi va interpretato considerando anche la minore numerosità di questa parte del campione, non come dimostrazione di una particolare causa economica.

Gradient Boosting AY ottiene un MAE di 1.230,19 USD, mentre BO ottiene 901,06 USD. BO riduce il MAE del 26,75% rispetto ad AY e del 17,24% rispetto al MMR diretto. Ridge BO è un'alternativa economica in termini computazionali: il fit definitivo ha richiesto circa 2,08 secondi contro 321,34 del Gradient Boosting BO, nell'ambiente originale; il MAE è 959,51 USD. I tempi dipendono dall'hardware e non sono criteri di equivalenza numerica.

Il RMSE sul test aumenta rispetto alle OOF per tutti i regressori, pur con MAE generalmente stabile. La quota di errore quadratico concentrata nell'1% peggiore del test è 48,08% per GB AY e 46,92% per GB BO. La fascia da 50.000 USD (746 vendite nel test) contribuisce in modo importante all'aumento dell'errore quadratico. In questa fascia il MAE di GB BO è 3.603,06 USD contro 3.443,09 del MMR. L'analisi diagnostica non esclude queste vendite dalle metriche ufficiali e non modifica il modello dopo il test.

![MAE sul test per fascia di prezzo: Gradient Boosting e MMR](risultati/regressione_fasce_mae.png)

_Figura 17 – MAE sul test per fascia di prezzo: Gradient Boosting e MMR. Gli errori assoluti crescono nella fascia più costosa; il MMR diretto può risultare competitivo rispetto al boosting BO in quella fascia._


### 5.4 Interpretazione delle feature

La prestazione predittiva e l'interpretabilità rispondono a domande distinte. I coefficienti dei modelli lineari descrivono il contributo condizionale di una feature nella rappresentazione utilizzata, mentre le importanze degli alberi descrivono quanto le feature contribuiscono alle partizioni. Per le variabili numeriche standardizzate, un coefficiente si riferisce a una variazione di una deviazione standard della feature trasformata, a parità delle altre feature. Questa condizione può essere difficilmente realizzabile per variabili derivate dalla stessa grandezza.

La Mean Decrease in Impurity (MDI) somma le riduzioni di impurità associate alle suddivisioni, pesandole per il numero relativo di osservazioni. Per gli ensemble le importanze sono aggregate tra gli alberi e normalizzate. La somma per blocchi di feature permette di interpretare congiuntamente le colonne della codifica one-hot, ma può riflettere il numero di opportunità di suddivisione disponibili.

La permutation importance fornisce un punto di vista complementare, basato sulla variazione della prestazione su dati di valutazione: si confronta il MAE dopo il rimescolamento di un gruppo di colonne con il MAE originale, mantenendo invariato il modello. Un incremento elevato indica dipendenza predittiva da quel gruppo nella distribuzione esaminata. Le cinque ripetizioni riducono la dipendenza dal singolo rimescolamento; non rendono però i risultati una stima di causalità o di un effetto di intervento.

I coefficienti delle regressioni lineari sono riferiti alle feature trasformate: ad esempio l'età di Linear Regression AY ha coefficiente −6.924,14, la percorrenza logaritmica −681,52 e la condizione +1.134,67. Non rappresentano variazioni in dollari per anno o unità di percorrenza originale; inoltre le feature derivate sono dipendenti. Le variabili categoriche non sono confrontate sommando indiscriminatamente migliaia di coefficienti.

![Coefficienti numerici AY](risultati/interpretazione_numeriche_AY.png)

_Figura 18 – Coefficienti numerici AY. Il segno dei coefficienti dell’età e della percorrenza logaritmica è negativo; quello della condizione è positivo. Le grandezze si riferiscono alle feature trasformate._


![Coefficienti numerici BO](risultati/interpretazione_numeriche_BO.png)

_Figura 19 – Coefficienti numerici BO. La presenza del MMR modifica la ripartizione dei coefficienti e il contributo delle altre variabili._


Per i modelli ad albero si aggrega la riduzione normalizzata dell'impurità (MDI) per blocco. In AY il blocco numerico raccoglie circa il 51–53% dell'importanza. In Gradient Boosting BO, MMR raccoglie il 74,17% e le numeriche il 23,36%. MDI può privilegiare feature con molte possibili suddivisioni e non misura direttamente l'effetto sul prezzo.

![Importanze MDI AY](risultati/interpretazione_blocchi_mdi_AY.png)

_Figura 20 – Importanze MDI AY. Le caratteristiche numeriche costituiscono il blocco con maggiore MDI, seguite dalle informazioni sull’identità del veicolo e sulla carrozzeria._


![Importanze MDI BO](risultati/interpretazione_blocchi_mdi_BO.png)

_Figura 21 – Importanze MDI BO. Il MMR concentra una parte rilevante dell’importanza nei tre modelli ad albero, con ripartizioni differenti fra i modelli._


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

_Figura 22 – Permutation Importance AY. La permutazione delle variabili numeriche e dell’identità determina il maggior incremento del MAE del boosting autonomo._


![Permutation Importance BO](risultati/permutazione_importanza_BO.png)

_Figura 23 – Permutation Importance BO. Il MMR domina l’incremento del MAE dopo permutazione; la dipendenza da tale informazione rende essenziale verificarne la disponibilità prima della vendita._


Le due tecniche confermano l'importanza delle caratteristiche numeriche in AY e del MMR in BO. La permutazione può produrre combinazioni incoerenti tra gruppi correlati; non equivale alla rimozione e al riaddestramento di una feature e non dimostra causalità. Le differenze AY–BO includono anche gli iperparametri selezionati separatamente.

## 6. Clustering

### 6.1 Metodo e preprocessing

Il clustering è una tecnica di apprendimento non supervisionato: non si assegna a priori una classe ai veicoli e non si usa il prezzo come target. Si ricerca invece una struttura nei dati descritta mediante le somiglianze tra le caratteristiche. L'uso di età, percorrenza e condizioni consente di costruire gruppi interpretabili dal punto di vista fisico e poi di osservare se essi differiscono anche economicamente.

La distanza euclidea è sensibile alle scale di misura. Senza standardizzazione, una differenza di migliaia di unità del contachilometri dominerebbe una differenza di pochi anni o punti di condizione. Si applica quindi z=(x−μ)/σ separatamente alle tre variabili dopo l'imputazione. Qui le statistiche sono calcolate sull'intero dataset, perché l'obiettivo è descrittivo e non una valutazione supervisionata su dati futuri. L'imputazione mediana è robusta agli estremi, ma può creare concentrazioni artificiali nelle distribuzioni.

La Principal Component Analysis (PCA) individua combinazioni lineari ortogonali delle variabili standardizzate. La prima componente massimizza la varianza proiettata; le successive massimizzano la varianza residua con il vincolo di ortogonalità. La quota spiegata è il rapporto fra l'autovalore della componente e la somma degli autovalori. La visualizzazione bidimensionale conserva gran parte della variabilità, ma non tutta: per questo gli algoritmi vengono applicati nello spazio originale standardizzato a tre dimensioni.

In coerenza con le tesine di esempio (studenti, capitolo 4; tennis, §§4.5–4.7), confrontiamo K-Means e DBSCAN mediante standardizzazione, PCA, metodo del gomito e silhouette. La consegna richiede il clustering, ma non prescrive un algoritmo specifico.

Usiamo tutte le 558.799 vendite per il preprocessing descrittivo. Le tre caratteristiche sono età (anno di vendita meno anno del modello), percorrenza e condizione normalizzata. Il prezzo non entra nel clustering. Le 1.387 percorrenze sospette (1 e 999999) sono trattate come mancanti, oltre alle 94 già mancanti. Imputiamo 1.481 percorrenze e 11.794 condizioni mediante mediana; l'età non presenta valori mancanti. Le mediane sono rispettivamente 3 anni, 52.401 unità originali del contachilometri e 3,6. StandardScaler produce media prossima a zero e deviazione standard unitaria. Non assumiamo un'unità di percorrenza non verificata.

La PCA spiega il 74,877% della varianza con PC1, il 18,082% con PC2 e il 7,041% con PC3. Le prime due componenti conservano il 92,959%; sono usate per visualizzare i gruppi, mentre gli algoritmi operano sulle tre feature standardizzate.

![Varianza spiegata dalla PCA](risultati/clustering_pca_varianza.png)

_Figura 24 – Varianza spiegata dalla PCA. Le prime due componenti rappresentano il 92,959% della varianza e consentono una visualizzazione sintetica dei gruppi._


### 6.2 K-Means: scelta di k

K-Means suddivide le osservazioni in k gruppi minimizzando la somma delle distanze quadratiche dai rispettivi centroidi, WCSS = ΣⱼΣₓ∈Cⱼ‖x−μⱼ‖². L'algoritmo alterna l'assegnazione al centroide più vicino e l'aggiornamento dei centroidi mediante la media delle osservazioni assegnate. Poiché il risultato può dipendere dall'inizializzazione, si utilizzano dieci inizializzazioni e un seme fissato per la riproducibilità.

Il WCSS diminuisce necessariamente all'aumentare del numero dei gruppi: il suo valore minimo da solo non determina k. Il metodo del gomito ricerca una zona oltre la quale ulteriori gruppi producono un beneficio decrescente. La silhouette valuta invece la separazione relativa: per una osservazione, a è la distanza media dagli altri punti del proprio gruppo e b la minima distanza media da un altro gruppo; s=(b−a)/max(a,b). Valori prossimi a 1 indicano buona separazione, valori vicini a zero punti di confine, valori negativi possibili assegnazioni problematiche. Il massimo fra i candidati non dimostra l'esistenza di una partizione naturale univoca.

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

_Figura 25 – Metodo del gomito. La maggiore riduzione del WCSS si osserva fra uno e due gruppi, mentre i vantaggi successivi sono più contenuti._


![Silhouette per k](risultati/clustering_kmeans_silhouette.png)

_Figura 26 – Silhouette per k. La silhouette raggiunge il massimo per k=2 nel campione utilizzato per confrontare i candidati._


Il gomito e il massimo della silhouette (0,498520) indicano k=2 tra i candidati. La riduzione del WCSS da k=1 a k=2 è del 54,63%. I due gruppi sono descritti attraverso le mediane delle caratteristiche osservate, escludendo i mancanti e le percorrenze sospette; il prezzo è utilizzato soltanto a posteriori.

| Cluster | Vendite | Quota (%) | Età mediana | Percorrenza mediana | Condizione mediana | Prezzo mediano (USD) |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 186453 | 33.37 | 9.0 | 119636.0 | 2.5 | 4500.0 |
| 1 | 372346 | 66.63 | 2.0 | 35140.0 | 4.0 | 15400.0 |

![K-Means nel piano PCA](risultati/clustering_kmeans_pca.png)

_Figura 27 – K-Means nel piano PCA. La proiezione mostra due macrogruppi e i centroidi. Le bande riflettono anche la natura discreta delle feature; la proiezione non è lo spazio usato per il fit._


Il cluster 0 contiene veicoli più datati, con maggiore percorrenza e condizioni inferiori; il cluster 1 contiene veicoli più recenti e meglio conservati. Il prezzo mediano del secondo è circa 3,42 volte quello del primo, pur non essendo stato utilizzato per formare i gruppi.

### 6.3 DBSCAN

DBSCAN (Density-Based Spatial Clustering of Applications with Noise) costruisce gruppi a partire da regioni sufficientemente dense. Un punto è core se nel suo intorno di raggio eps si trovano almeno min_samples osservazioni, incluso il punto stesso. I punti raggiungibili tramite una catena di punti core possono appartenere allo stesso gruppo; un punto non core vicino a un core può essere un punto di bordo. I punti che non risultano assegnati sono etichettati come rumore.

A differenza di K-Means, DBSCAN non richiede di fissare direttamente il numero di gruppi e può rappresentare forme non sferiche. Tuttavia, se le densità locali sono differenti, un solo valore eps può unire regioni distinte oppure frammentare regioni meno dense. Nel nostro dataset la presenza di variabili discrete e valori imputati può produrre accumuli di punti. Si confrontano pertanto sei coppie di parametri senza introdurre nuovi algoritmi. Il campionamento rende il confronto computazionalmente più sostenibile, ma la struttura del campione non coincide necessariamente con quella del dataset completo.

Per contenere il costo di memoria usiamo un campione casuale senza reinserimento di 10.000 vendite (seme 42). Per min_samples=5 e 10, i candidati eps sono i quantili 90%, 95% e 98% delle distanze al vicino corrispondente, includendo il punto stesso. Non si tratta di una ricerca automatica del gomito. La silhouette esclude il rumore da un sottoinsieme fisso di 3.000 osservazioni.

![Distanze ordinate ai vicini](risultati/clustering_dbscan_kdistance.png)

_Figura 28 – Distanze ordinate ai vicini. Le distanze ordinate crescono rapidamente nella coda; i quantili scelti determinano i valori candidati di eps._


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

_Figura 29 – DBSCAN nel piano PCA. La soluzione selezionata presenta un gruppo dominante, un gruppo molto piccolo e punti di rumore; il rumore non equivale automaticamente a errori di registrazione._


Il cluster 0 comprende il 93,37% del campione; il cluster 1 comprende 38 vendite di veicoli relativamente recenti ma con condizioni mediane pari a 1. Il rumore (-1) comprende 625 vendite, tipicamente più datate e con percorrenza elevata. Il rumore non è necessariamente un errore nei dati.

### 6.4 Confronto conclusivo

Il confronto delle silhouette richiede attenzione: K-Means assegna ogni punto a un cluster, mentre DBSCAN può escludere osservazioni come rumore. Per evitare un confronto tra insiemi differenti si calcola anche la silhouette dei due algoritmi sulle stesse 2.794 osservazioni non rumorose. I gruppi non vengono riaddestrati su questo sottoinsieme: si confrontano le etichette già ottenute. Il risultato deve essere interpretato insieme alle numerosità e ai profili dei gruppi, poiché una metrica interna non misura direttamente l'utilità di una segmentazione per una decisione commerciale.

| Algoritmo | Silhouette sul campione di valutazione | Numero valutato | Silhouette sulle stesse osservazioni non rumorose |
|---|---:|---:|---:|
| K-Means | 0,513365 | 3000 | 0,520138 |
| DBSCAN | 0,363393 | 2794 | 0,363393 |

Il sottoinsieme comune contiene 2.794 vendite. K-Means è preferito per la maggiore silhouette e la segmentazione più interpretabile; il suo fit riguarda l'intero dataset, quello DBSCAN soltanto il campione, per cui il confronto non dimostra superiorità universale. La segmentazione risponde all'obiettivo descrittivo con due macrogruppi, senza implicare l'esistenza di due categorie naturali nettamente separate.


## 7. Serie temporali

Per studiare l’andamento dei prezzi nel tempo abbiamo utilizzato la serie mensile FRED `CUUR0000SETA02`, un indice dei prezzi al consumo di auto e camion usati negli Stati Uniti. Il dataset _Vehicle Sales Data_ descrive il prezzo in USD di ciascuna vendita. La serie FRED permette di osservare come cambia, mese dopo mese, il livello dei prezzi dell’intera categoria.

Il periodo osservato va da dicembre 1952 a ottobre 2026. La verifica delle date ha confermato che sono presenti tutti gli 887 mesi del periodo. Il valore dell’indice è disponibile per 881 mesi. I sei valori mancanti si concentrano nel 1968.

### 7.1 Andamento dei prezzi rispetto a dicembre 1952

Una serie temporale è una successione di osservazioni ordinate nel tempo; l'ordine è parte integrante dell'informazione. Il valore di un mese può dipendere dai mesi precedenti, per cui una suddivisione casuale analoga a quella della regressione sui veicoli non è appropriata. Qui si considera un indice mensile aggregato e si mantiene la distanza temporale costante. Le lacune del 1968 non sono mesi assenti dal calendario, ma mesi presenti con valore non osservato.

Il confronto con dicembre 1952 è una trasformazione relativa al primo valore della serie, distinta dalla base ufficiale dell'indice. Permette di leggere la crescita cumulata, mentre la variazione su dodici mesi confronta periodi omologhi dell'anno. Entrambe sono trasformazioni descrittive; per stimare ARIMA e SARIMA si utilizzano invece i livelli originali dell'indice.

Per rendere intuitiva la lettura del grafico abbiamo preso dicembre 1952 come punto di partenza. Per ogni mese abbiamo diviso il valore dell’indice per quello iniziale, sottratto 1 e moltiplicato il risultato per 100. In questo modo dicembre 1952 corrisponde allo 0% e un valore di +100% indica che i prezzi sono raddoppiati rispetto a quel mese.

![Variazione percentuale dei prezzi di auto e camion usati negli Stati Uniti rispetto a dicembre 1952](risultati/serie_prezzi_fred.png)

_Figura 30 – Variazione percentuale dei prezzi di auto e camion usati negli Stati Uniti rispetto a dicembre 1952. Variazione cumulata rispetto a dicembre 1952; le interruzioni nel 1968 corrispondono ai valori mancanti. Fonte: snapshot FRED/BLS CUUR0000SETA02._




A ottobre 2026 l’indice è circa **6,4 volte quello di dicembre 1952**, con un aumento complessivo del **537%**. L’aumento non è stato uniforme. Il grafico mostra una forte crescita nei primi anni 2020, seguita da una diminuzione rispetto al picco.

### 7.2 Variazioni dei prezzi rispetto all’anno precedente

Per individuare i periodi di maggiore aumento e diminuzione dei prezzi su base annua, abbiamo confrontato il valore dell’indice di ciascun mese con quello dello stesso mese dell’anno precedente. I primi 12 mesi non hanno un termine di confronto nella serie. Ciascuno dei sei valori mancanti del 1968 impedisce inoltre due confronti: quello relativo al mese stesso e quello relativo allo stesso mese del 1969. Abbiamo così ottenuto **863 confronti annuali validi**.

L’aumento più forte si è verificato tra **giugno 2020 e giugno 2021**, quando i prezzi di auto e camion usati negli Stati Uniti sono cresciuti del **45,24%**. In un solo anno il livello dei prezzi è quindi aumentato di quasi la metà. Il calo più forte si è registrato tra **aprile 1953 e aprile 1954**, con una diminuzione del **18,77%**.

### 7.3 Analisi statistica e forecasting

L'analisi definitiva riprende la metodologia dei due esempi del Progetto 1 (`Classificazione_clustering_timeSeries.pdf` e `DescAnalysis_Class_Cluster_Forec.pdf`, capitolo 5 per il secondo), che confrontano modelli ARIMA e SARIMAX e valutano gli errori di previsione. Qui si usa SARIMA senza regressori esogeni, con periodicità mensile pari a 12. La serie è mantenuta nella versione già acquisita, senza aggiornarla.

#### Diagnostica del training

La decomposizione additiva rappresenta la serie come yₜ=Tₜ+Sₜ+Rₜ, con trend, componente stagionale e residuo. STL utilizza regressioni locali per stimare tali componenti; l'opzione robusta limita l'influenza di osservazioni eccezionali. Con periodo 12 si ricercano oscillazioni ricorrenti all'interno dell'anno. La componente residua non equivale automaticamente agli errori di previsione di un modello ARIMA.

Secondo la metodologia presentata nelle Parti 3 e 5 del corso, la stazionarietà debole richiede media e varianza costanti e autocovarianza dipendente dal ritardo, non dall'istante. Il test Augmented Dickey-Fuller considera l'ipotesi nulla di radice unitaria. Una mancata reiezione non dimostra che la radice unitaria sia presente; la reiezione, a sua volta, non dimostra tutte le proprietà di stazionarietà. La differenza Δyₜ=yₜ−yₜ₋₁ è utilizzata per ridurre la persistenza dei livelli. L'ADF è calcolato sul solo training, con intercetta e selezione del numero di ritardi tramite AIC.

La funzione di autocorrelazione ACF misura la relazione fra la serie e la sua versione ritardata. La PACF misura l'associazione lineare a un dato ritardo dopo aver controllato i ritardi intermedi. Questi strumenti orientano la scelta di ordini autoregressivi e a media mobile; non identificano necessariamente in modo univoco un modello. La presenza di dipendenze a 12 e 24 mesi motiva l'esame della stagionalità annuale.

Il training va da dicembre 1952 a ottobre 2024 (863 mesi, 857 valori osservati); il test da novembre 2024 a ottobre 2026 (24 mesi, tutti osservati). Solo per STL, ADF, ACF e PACF si interpolano linearmente i sei mesi mancanti del 1968 all'interno del training, lasciando intatto il CSV originale. La decomposizione STL additiva robusta con periodo 12 evidenzia un trend di lungo periodo, oscillazioni stagionali e una maggiore variabilità dopo il 2020.

![Decomposizione STL del training](risultati/fred_stl.png)

_Figura 31 – Decomposizione STL del training. La decomposizione separa crescita di lungo periodo, oscillazioni stagionali e residuo, mostrando anche la maggiore variabilità nella parte recente._


Il test ADF con intercetta e selezione dei ritardi tramite AIC verifica l'ipotesi nulla di radice unitaria. Al livello del 5% non si rifiuta l'ipotesi sui livelli, mentre la si rifiuta sulle prime differenze.

| Serie | Statistica ADF | p-value | Ritardi | Osservazioni effettive |
|---|---:|---:|---:|---:|
| Livelli | -0,565060 | 0,878683 | 21 | 841 |
| Prima differenza | -5,431859 | 0,000002903 | 21 | 840 |

![Livelli e prima differenza](risultati/fred_differenziazione.png)

_Figura 32 – Livelli e prima differenza. Le differenze oscillano maggiormente attorno a un livello stabile rispetto alla serie originaria, ma la variabilità aumenta dopo il 2020._


La prima differenziazione motiva d=1; non garantisce però la costanza della varianza. Le ACF e PACF delle differenze mostrano dipendenze ai primi ritardi e picchi dell'ACF a 12 e 24 mesi, motivando il confronto con una componente stagionale.

![ACF e PACF delle differenze mensili](risultati/fred_acf_pacf.png)

_Figura 33 – ACF e PACF delle differenze mensili. La dipendenza a breve ritardo e i picchi stagionali dell’ACF motivano il confronto fra modelli ARIMA e SARIMA._


#### Selezione e diagnostica dei modelli

ARIMA(p,d,q) combina una parte autoregressiva (AR), una differenziazione di ordine d e una parte a media mobile (MA). Indicando con B l'operatore di ritardo, la forma sintetica senza deriva è φ(B)(1−B)ᵈyₜ=θ(B)εₜ. I parametri p e q specificano rispettivamente l'ordine dei termini autoregressivi e delle innovazioni passate. La scelta d=1 è motivata dal comportamento dell'ADF.

SARIMA(p,d,q)(P,D,Q)ₛ estende il modello tramite fattori autoregressivi e a media mobile ai ritardi stagionali e un eventuale differenziamento stagionale. Con s=12, P=1 rappresenta un termine autoregressivo stagionale e Q=1 una componente delle innovazioni al ritardo annuale. Le prove mantengono D=0: non si introduce una differenziazione stagionale ulteriore rispetto a quella ordinaria. Non si aggiungono regressori esogeni; si usa quindi SARIMA come caso particolare della famiglia SARIMAX.

L'AIC è definito come 2k−2 ln(L), dove k è il numero di parametri e L la verosimiglianza massimizzata. Il BIC sostituisce la penalizzazione 2k con k ln(n). Valori inferiori indicano un compromesso preferibile tra aderenza ai dati e complessità tra modelli stimati sulla stessa serie. La selezione AIC non sostituisce la verifica dei residui né la valutazione su dati successivi.

Il test di Ljung-Box valuta congiuntamente le autocorrelazioni fino a un ritardo h. La statistica Q=n(n+2)Σₖρ̂ₖ²/(n−k) è confrontata con una distribuzione chi-quadrato approssimata, con correzione per i parametri AR e MA stimati. Se il p-value è inferiore al livello di significatività, si rifiuta l'assenza di autocorrelazione congiunta. Un modello con AIC inferiore può comunque lasciare struttura nei residui: il nostro confronto evidenzia proprio questo limite.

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

_Figura 34 – Innovazioni standardizzate e ACF dei residui. La struttura residua si attenua con SARIMA ma non scompare, come confermato dal test di Ljung-Box._


La componente stagionale attenua le autocorrelazioni ai ritardi 12 e 24, ma tutti i test rifiutano l'ipotesi nulla di assenza di autocorrelazione al 5%. La dinamica residua e la variabilità elevata dopo il 2020 limitano l'adeguatezza dei modelli e l'affidabilità degli intervalli di previsione. Non si procede a ulteriore tuning.

#### Valutazione delle previsioni

La valutazione temporale usa un'origine fissa: tutti i valori di test vengono previsti a partire dall'ultimo mese del training, ottobre 2024. Ciò distingue l'esperimento da un aggiornamento mensile a un passo, che beneficerebbe di osservazioni reali aggiuntive durante il test. Il benchmark naïve mantiene costante l'ultimo livello osservato, senza stimare parametri.

Oltre a MAE e RMSE, misurati in punti dell'indice, si usa MAPE = (100/n) Σᵢ |(yᵢ−ŷᵢ)/yᵢ|. La misura percentuale facilita la lettura dell'errore relativo ai livelli osservati; sarebbe problematica per valori nulli o molto prossimi a zero. Il confronto sullo stesso periodo e alla stessa origine rende le tre strategie confrontabili entro il disegno sperimentale adottato.

I modelli selezionati e il benchmark naïve (178,744 punti indice) prevedono tutti i 24 mesi del test a origine fissa, senza aggiornamenti con i valori osservati nel test. MAE e RMSE sono espressi in punti indice, MAPE in percentuale.

| Modello | MAE | RMSE | MAPE |
|---|---:|---:|---:|
| Naive | 4.604083 | 5.381695 | 2.493578% |
| ARIMA | 3.776326 | 4.573389 | 2.047293% |
| SARIMA | 3.122354 | 3.498420 | 1.703603% |

![Confronto delle previsioni sul test](risultati/fred_forecast_test.png)

_Figura 35 – Confronto delle previsioni sul test. Il SARIMA segue meglio le oscillazioni, senza riprodurre completamente il picco del 2025 e il calo iniziale del 2026._


SARIMA ottiene il MAE più basso, con una riduzione del 32,18% rispetto al naïve e del 17,32% rispetto ad ARIMA; il RMSE diminuisce del 34,99% rispetto al naïve. La componente stagionale riproduce meglio le oscillazioni, pur sottostimando il picco estivo del 2025 e sovrastimando alcuni mesi iniziali del 2026. Il test era già stato consultato nell'esperimento preliminare e viene ora utilizzato anche per scegliere il modello della proiezione; non costituisce una validazione indipendente del vincitore.

#### Proiezione illustrativa a dodici mesi

Una volta scelto il modello con il miglior risultato sul periodo di valutazione, si ristima la medesima specificazione su tutte le osservazioni disponibili. Il risultato non è un nuovo test: si tratta di una previsione per mesi successivi al termine dello snapshot. Gli intervalli nominali al 95% riflettono l'incertezza di previsione secondo le ipotesi del modello. La loro ampiezza dipende dall'orizzonte e dalla propagazione delle innovazioni. Non vanno interpretati come una garanzia che tutti i valori futuri cadano entro i limiti, soprattutto alla luce delle autocorrelazioni residue significative.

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

_Figura 36 – Proiezione SARIMA e intervalli di previsione. La previsione puntuale e gli intervalli nominali al 95% si riferiscono allo snapshot disponibile fino a ottobre 2026; l’incertezza cresce lungo l’orizzonte._


La proiezione puntuale raggiunge il minimo a febbraio 2027 (174,139) e il massimo a luglio (181,729); termina a ottobre 2027 a 178,443, circa l'1,29% sotto ottobre 2026. Gli intervalli nominali al 95% si ampliano con l'orizzonte; la loro copertura effettiva non è verificata e può risentire dei limiti dei residui. La previsione riguarda un indice aggregato dei prezzi, non il prezzo in dollari di un singolo veicolo.

Il confronto è circoscritto alle sette specificazioni e a un solo periodo di test: SARIMA è il migliore tra i modelli provati, non necessariamente in altri periodi. Il risultato va interpretato come una proiezione condizionata alla storia osservata e alle ipotesi statistiche della specificazione selezionata.

## 8. Conclusioni e limitazioni

Il progetto mostra che le caratteristiche dei veicoli consentono una previsione del prezzo utile, con Gradient Boosting AY quale migliore regressore autonomo tra quelli confrontati. Il MMR migliora la previsione se disponibile prima della vendita; BO è pertanto un risultato condizionale. Gli errori estremi e la non indipendenza completa del test sono limiti da considerare. K-Means individua due macrosegmenti differenziati per età, percorrenza, condizioni e prezzo, con maggiore separazione rispetto al DBSCAN provato. Nella serie mensile FRED, SARIMA migliora la previsione rispetto al benchmark costante e ad ARIMA, ma l'autocorrelazione residua impedisce di considerare gli intervalli come una garanzia.

La verifica finale della versione consolidata ha confermato sul dataset reale l’identità delle quattro matrici sparse CSR e dell’ordine delle feature, le previsioni OOF definitive e le previsioni dei dieci regressori sul test; non ha richiesto nuovi fit. I riepiloghi iniziali OOF sono stati recuperati dallo storico. Le altre 17 operazioni di analisi, preparazione, clustering e forecasting sono state rieseguite con esito positivo. La procedura indipendente dal backup è disponibile nel codice, ma non è stata rieseguita integralmente sul dataset reale dopo la semplificazione.

Le tre analisi rispondono a domande complementari: stima del prezzo individuale, descrizione dei segmenti di mercato e previsione dell'indice aggregato. I risultati descrivono i dataset e i periodi esaminati, non una validità universale dei modelli.

## 9. Fonti e riproducibilità

- Vehicle Sales Data, archivio `archive.zip`, file `car_prices.csv` (snapshot utilizzato nel progetto).
- FRED/BLS, [CPI Used Cars and Trucks, CUUR0000SETA02](https://fred.stlouisfed.org/series/CUUR0000SETA02), snapshot fino a ottobre 2026.
- Manheim, [Manheim Market Report](https://site.manheim.com/tutorials/manheim-market-report-help).
- Materiale del corso Data Science UNIVPM, Parti 1–8 sulle serie temporali; consegna del Progetto 1; tesine `Classificazione_clustering_timeSeries.pdf` e `DescAnalysis_Class_Cluster_Forec.pdf`.
- Per eseguire il codice e consultare le tabelle complete: `DOCUMENTAZIONE.md` e `README.md`.

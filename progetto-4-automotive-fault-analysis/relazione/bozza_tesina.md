# Automotive Fault Analysis

## 1. Introduzione e obiettivi

Il progetto si propone di analizzare le segnalazioni di sicurezza relative ai veicoli raccolte dalla National Highway Traffic Safety Administration (NHTSA) nel periodo 2020–2024. L'obiettivo è svolgere due task di Natural Language Processing sullo stesso corpus preprocessato: la classificazione multiclasse single-label delle descrizioni e l'estrazione di informazioni rilevanti dal loro contenuto. La categoria registrata nel dataset costituisce il riferimento per la classificazione, non una diagnosi tecnica verificata. Particolare attenzione è rivolta alla presenza di riferimenti espliciti ai componenti, affinché il classificatore non si limiti a riconoscere il nome della categoria.

## 2. Dataset e analisi preliminare

La fonte dei dati è l'archivio NHTSA Consumer Complaints, accompagnato dal dizionario CMPL.txt (versione 30 aprile 2026). Lo snapshot analizzato contiene 418.884 record, 51 campi delimitati da tabulazioni e 291.999 identificativi ODINO distinti. La variabile CDESCR contiene la descrizione testuale, mentre COMPDESC identifica il componente associato alla segnalazione. Il periodo è determinato dalla data di ricezione LDATE, non dall'anno del modello del veicolo. La verifica della struttura non ha rilevato righe con un numero errato di campi, descrizioni vuote o CMPLID duplicati; due record presentano COMPDESC vuoto.

L'identificativo ODINO può ripetersi per componenti diversi. Prima della selezione delle categorie di interesse è stata quindi condotta un'analisi dei valori distinti di COMPDESC per ciascun ODINO: 88.185 identificativi presentano più valori distinti. Una simulazione dei filtri strutturali (un solo valore di categoria, tipo prodotto V, otto categorie esatte selezionate) restituisce 123.670 segnalazioni candidate. Tale insieme non costituisce ancora il corpus finale: devono essere definiti e applicati i filtri testuali, verificati i duplicati e analizzato il loro impatto sulle classi.

### 2.1 Distribuzione e qualità dei dati

L'audit è stato riprodotto nell'ambiente locale di sviluppo (Python 3.10.11, pandas 2.2.3), ottenendo gli stessi conteggi. La distribuzione dei record per anno di ricezione è la seguente.

| Anno | Record |
|---|---:|
| 2020 | 83.356 |
| 2021 | 69.128 |
| 2022 | 76.628 |
| 2023 | 91.757 |
| 2024 | 98.015 |
| Totale | 418.884 |

La simulazione dei filtri strutturali produce la seguente distribuzione delle otto categorie candidate.

| Categoria | Record originali | Segnalazioni candidate |
|---|---:|---:|
| ENGINE | 59.770 | 31.262 |
| ELECTRICAL SYSTEM | 48.954 | 16.642 |
| POWER TRAIN | 38.004 | 20.879 |
| STEERING | 28.889 | 17.234 |
| SERVICE BRAKES | 25.359 | 12.027 |
| AIR BAGS | 19.292 | 12.614 |
| FUEL/PROPULSION SYSTEM | 18.665 | 8.049 |
| SUSPENSION | 11.682 | 4.963 |
| Totale | 250.615 | 123.670 |

Il sottoinsieme candidato conserva il 29,52% dei record originali. La distribuzione è sbilanciata: ENGINE è circa 6,3 volte più numerosa di SUSPENSION. L'analisi preliminare delle lunghezze, basata sulla separazione per whitespace ASCII dei byte UTF-8, restituisce una media di 95,70 segmenti, una mediana di 82 e un intervallo da 1 a 430. Il controllo dei duplicati, effettuato ignorando le differenze di maiuscole e minuscole ASCII e gli spazi esterni, ha individuato 1.288 occorrenze eccedenti in 481 gruppi ripetuti. In 28 gruppi le etichette sono discordanti. Questi risultati motivano la successiva definizione di criteri di filtraggio e deduplicazione, senza anticipare le decisioni sul corpus finale.

Fonte: https://static.nhtsa.gov/odi/ffdd/cmpl/CMPL.txt

*Bozza iniziale, da aggiornare dopo la definizione del preprocessing. Nessun risultato predittivo ancora disponibile.*


### 2.2 Analisi sperimentale dei filtri testuali

Per valutare la qualità delle descrizioni è stata effettuata una simulazione di deduplicazione mediante una chiave normalizzata (Unicode NFKC, casefold, uniformazione dei trattini e degli spazi). Sono stati individuati 29 gruppi con etichette discordanti, comprendenti 296 record, e 1.062 occorrenze eccedenti nei gruppi con etichette coerenti. La base deduplicata comprende 122.312 descrizioni. Il testo originale resta inalterato in questa fase sperimentale.

Per verificare la presenza di riferimenti espliciti ai componenti sono stati confrontati due insiemi di espressioni regolari. Il livello A include nomi e varianti dirette; il livello B comprende anche alcuni sottocomponenti e sigle tecniche. Il criterio di esclusione è comune alle otto classi e non utilizza la vera etichetta della singola osservazione. Il 94,19% delle descrizioni STEERING, ad esempio, contiene il termine diretto della classe previsto dal dizionario A. Tale presenza evidenzia il rischio di scorciatoie lessicali, ma non costituisce una misura delle prestazioni di classificazione.

| Scenario | Descrizioni conservate |
|---|---:|
| Base deduplicata | 122.312 |
| Esclusione livello A | 30.236 |
| Esclusione livello B | 21.794 |
| A e almeno 10 segmenti | 28.426 |
| A e almeno 20 segmenti | 25.469 |
| A e almeno 30 segmenti | 22.698 |
| B e almeno 10 segmenti | 20.388 |
| B e almeno 20 segmenti | 18.096 |
| B e almeno 30 segmenti | 15.979 |

Le soglie di lunghezza sono basate su segmenti separati da whitespace, non su token linguistici. Il filtraggio comporta una perdita sostanziale di osservazioni e modifica la distribuzione delle classi. Ad esempio, lo scenario B con soglia 20 conserva 562 segnalazioni SERVICE BRAKES e 5.683 ELECTRICAL SYSTEM. Il dizionario è sperimentale e non esaustivo; le regole possono escludere menzioni incidentali o non riconoscere varianti. La scelta finale richiede una verifica qualitativa dei testi e della loro utilità per entrambi i task. Nessun risultato predittivo è ancora disponibile.

### 2.3 Validazione qualitativa dei criteri di filtraggio (in corso)

I conteggi dell'audit testuale sono stati riprodotti nell'ambiente locale. Il filtro sperimentale B con soglia minima di 20 segmenti conserva il 14,79% delle descrizioni deduplicate, con una riduzione disomogenea fra categorie. Per verificare la qualità del filtraggio è stato predisposto un campione di sviluppo stratificato di 128 descrizioni, comprendente per ogni categoria otto testi conservati da B, quattro esclusi soltanto da B e quattro esclusi da A. Una quota deterministica di identificativi è stata riservata prima della revisione qualitativa. La prima ispezione ha evidenziato varianti ortografiche non coperte dalle espressioni regolari, riferimenti tecnici residui, possibili ambiguità delle etichette e reclami amministrativi privi di sintomi specifici. Sono stati osservati anche testi che conservano informazioni utili per l'estrazione, quali sintomi, velocità e percorrenze. Queste evidenze qualitative motivano un'ulteriore verifica dei criteri prima della costruzione definitiva del corpus; non costituiscono una stima quantitativa dell'accuratezza del filtro.

### 2.4 Perfezionamento sperimentale del filtro

L'esecuzione locale dello script di campionamento ha confermato 128 descrizioni e 24.894 identificativi riservati alla futura valutazione. Sulla base della revisione preliminare dei testi di sviluppo sono state aggiunte al dizionario B alcune varianti ortografiche contestuali e denominazioni di sottocomponenti non riconosciute. L'analisi delle nuove regole è stata limitata alle 97.418 osservazioni di sviluppo, preservando la quota riservata. Con soglia minima di 20 segmenti, il filtro B conserva 14.362 descrizioni di sviluppo; l'estensione ne conserva 14.029, escludendone ulteriori 333. Questi valori non rappresentano il corpus finale. Le categorie sono ancora sbilanciate: ELECTRICAL SYSTEM comprende 4.478 osservazioni, SERVICE BRAKES 378.

Un secondo campione di sviluppo, distinto dal precedente, comprende 92 descrizioni. La revisione mirata di otto testi AIR BAGS conservati ha evidenziato sette testi privi di un chiaro malfunzionamento osservato e un testo con riferimento esplicito espresso mediante errori ortografici. Inoltre, 349 delle 507 descrizioni AIR BAGS residue contengono un riferimento lessicale a un richiamo; questo dato non misura la quota di reclami amministrativi. La gestione di tali segnalazioni richiede una scelta coerente con il task e con la necessità di preservare le otto classi. Le osservazioni qualitative non costituiscono una misura di accuratezza dei filtri. La definizione definitiva del corpus resta in corso; nessun risultato di classificazione o estrazione è ancora disponibile.

### 2.5 Costruzione del corpus comune

L'audit del filtro esteso è stato riprodotto nell'ambiente locale. Le regole adottate comprendono il dizionario B, le estensioni definite sullo sviluppo e le due varianti ortografiche airbage e aitbage osservate nella revisione qualitativa. È stata adottata una soglia di almeno 20 segmenti separati da spazi. I reclami relativi ai richiami sono stati mantenuti, poiché la categoria da predire si riferisce alla segnalazione registrata, non a una diagnosi accertata. Le stesse regole, indipendenti dall'etichetta, sono state applicate alla quota di sviluppo e a quella riservata. La separazione deterministica per identificativo è stata mantenuta invariata; gli audit iniziali precedevano tale separazione, mentre il perfezionamento delle espressioni regolari è stato limitato allo sviluppo.

| Fase | Sviluppo | Riservato | Totale |
|---|---:|---:|---:|
| Base deduplicata | 97.418 | 24.894 | 122.312 |
| Almeno 20 segmenti | 88.766 | 22.774 | 111.540 |
| Esclusione livello B | 14.362 | 3.734 | 18.096 |
| Esclusione aggiunte | 14.029 | 3.643 | 17.672 |
| Esclusione varianti finali | 14.028 | 3.643 | 17.671 |

Il corpus ottenuto contiene 17.671 descrizioni, pari al 14,45% della base deduplicata. La distribuzione delle categorie è ancora sbilanciata: ELECTRICAL SYSTEM conta 5.680 osservazioni, mentre SERVICE BRAKES ne conta 483. Entrambe le partizioni contengono tutte le otto classi. I risultati sono stati riprodotti anche nell'ambiente locale (Python 3.10.11, pandas 2.2.3).

| Categoria | Sviluppo | Riservato | Totale |
|---|---:|---:|---:|
| ENGINE | 3.529 | 940 | 4.469 |
| ELECTRICAL SYSTEM | 4.478 | 1.202 | 5.680 |
| POWER TRAIN | 2.815 | 727 | 3.542 |
| STEERING | 481 | 113 | 594 |
| SERVICE BRAKES | 378 | 105 | 483 |
| AIR BAGS | 506 | 127 | 633 |
| FUEL/PROPULSION SYSTEM | 949 | 228 | 1.177 |
| SUSPENSION | 892 | 201 | 1.093 |
| Totale | 14.028 | 3.643 | 17.671 |

Per garantire una base comune ai due task NLP, è stato generato un unico CSV contenente il testo normalizzato e i metadati identificativo, categoria e partizione. La normalizzazione comune comprende Unicode NFKC, casefold, uniformazione dei trattini e compattazione degli spazi. Sono stati conservati numeri, negazioni e punteggiatura utile all'estrazione delle informazioni. I controlli automatici confermano l'univocità degli identificativi e dei testi normalizzati, l'assenza di match con i pattern congelati e il rispetto della soglia minima; tali verifiche non garantiscono l'assenza assoluta di menzioni esplicite o di quasi duplicati. La revisione dei campioni è esplorativa, non costituisce una valutazione quantitativa dell'accuratezza del filtro. Il filtraggio introduce una distorsione di selezione e limita la generalizzabilità del corpus. Prima della modellazione sono ancora necessari controlli sulle descrizioni simili e sui possibili identificativi di richiamo; pertanto il corpus è consolidato rispetto alle regole lessicali, ma non ancora validato definitivamente per la valutazione predittiva.


### 2.6 Audit delle descrizioni simili e dei riferimenti a richiami

Il dataset `dataset_preprocessing.csv` è stato verificato anche nell'ambiente locale. Prima della modellazione è stato effettuato un controllo non supervisionato delle descrizioni simili utilizzando vettori binari di bigrammi di parole e similarità coseno. Le due soglie sperimentali sono 0,85 e 0,90. La rappresentazione è usata esclusivamente per l'audit, non per apprendere caratteristiche predittive dall'insieme riservato.

| Soglia | Coppie nello sviluppo | Coppie nel riservato | Coppie incrociate |
|---|---:|---:|---:|
| 0,85 | 34 | 3 | 20 |
| 0,90 | 13 | 1 | 10 |

Alla soglia 0,85 le 20 coppie incrociate coinvolgono 16 descrizioni di sviluppo e 9 riservate. Una revisione mirata di alcune coppie di sviluppo ha evidenziato testi quasi identici con variazioni di punteggiatura, frasi finali differenti e messaggi amministrativi standard. La similarità non implica necessariamente identità dell'incidente. Un ulteriore controllo mediante espressioni regolari sullo sviluppo ha identificato 398 testi con possibili codici di richiamo e 8 con marcatori espliciti di cancellazione. I codici potrebbero costituire scorciatoie lessicali, mentre i marcatori amministrativi possono indicare record da escludere. Il controllo è stato eseguito senza utilizzare i contenuti riservati per perfezionare le regole. I risultati non sono misure di accuratezza del filtro. Il dataset non è stato modificato dallo script di audit; la gestione definitiva delle somiglianze e dei codici precederà la modellazione.

### 2.7 Consolidamento del preprocessing

L'audit è stato riprodotto nell'ambiente locale. Per completare la preparazione del dataset si sono escluse le descrizioni contenenti marcatori espliciti di cancellazione e sostituiti i possibili codici NHTSA riconosciuti con un segnaposto uniforme (`recall_code`). La sostituzione conserva l'informazione relativa alla presenza di un codice, senza fornire al classificatore il suo identificativo specifico; le altre informazioni numeriche rimangono disponibili. Non sono state escluse in generale le segnalazioni relative a campagne di richiamo.

Con una soglia di similarità coseno di 0,85, applicata ai vettori binari di bigrammi, sono state individuate le coppie di descrizioni simili prima e dopo il mascheramento. Tutte le osservazioni coinvolte nell'unione di tali coppie sono state rimosse, indipendentemente dalla categoria e senza modificare la partizione di appartenenza dei record conservati. Questa scelta prudenziale può escludere anche descrizioni genuine e non costituisce una prova di identità degli incidenti.

| Fase | Sviluppo | Riservato | Totale |
|---|---:|---:|---:|
| Dataset intermedio | 14.028 | 3.643 | 17.671 |
| Esclusione marcatori di cancellazione | 14.020 | 3.641 | 17.661 |
| Esclusione osservazioni coinvolte in coppie simili | 13.974 | 3.629 | 17.603 |
| Verifica duplicati esatti e lunghezza minima | 13.974 | 3.629 | 17.603 |

Nel test dello script 07 sono stati mascherati 487 testi prima della rimozione delle coppie; le 46 coppie individuate coinvolgevano 58 osservazioni distinte. Il dataset consolidato contiene 17.603 segnalazioni e tutte le otto categorie in entrambe le partizioni. La verifica finale non ha individuato coppie con similarità pari o superiore a 0,85 secondo il metodo adottato. Il file `dataset_preprocessing.csv` è l'input comune dei due task NLP. Questi risultati sono stati ottenuti nell'ambiente di prova; la riproduzione locale dello script 07 deve ancora essere confermata. La valutazione futura riguarderà il dataset filtrato, non l'intera popolazione NHTSA; la deduplicazione non supervisionata coinvolge anche la partizione riservata e gli audit esplorativi iniziali precedevano la separazione. Permangono possibili riferimenti lessicali e somiglianze non riconosciuti. Non sono ancora disponibili risultati predittivi.

La riproduzione locale dello script 07 ha successivamente confermato tutti i risultati e i controlli sopra riportati.

## 3. Rappresentazione dei testi e protocollo sperimentale

L'insieme di sviluppo è stato suddiviso in training (11.179 segnalazioni) e validazione (2.795 segnalazioni) mediante uno split stratificato con seed 42. L'insieme riservato (3.629 segnalazioni) non è utilizzato per apprendere il vocabolario o selezionare i modelli. Le rappresentazioni adottate sono Bag of Words e TF-IDF, trattate nella Parte XII, slide 16–24. La prima rappresenta ogni documento mediante i conteggi dei termini; la seconda pondera questi conteggi in funzione della frequenza documentale, con IDF smussato e normalizzazione L2 secondo l'implementazione scikit-learn. Vocabolario e pesi IDF sono appresi esclusivamente sul training e applicati senza nuovo fit alla validazione.

Si utilizzano unigrammi di parola, conservando negazioni e numeri nella tokenizzazione e mantenendo i termini presenti in almeno due documenti del training. Non vengono rimossi stopword né applicati stemming o lemmatizzazione in questa configurazione iniziale. Il dataset testuale comune non viene modificato. La rappresentazione ignora l'ordine delle parole e può perdere informazioni legate a termini rari e contrazioni.

| Insieme | Documenti | Feature | Elementi non nulli | Sparsità (%) |
|---|---:|---:|---:|---:|
| Training | 11.179 | 9.229 | 600.688 | 99,4178 |
| Validazione | 2.795 | 9.229 | 145.674 | 99,4353 |

Nel test dello script 08, BoW e TF-IDF hanno prodotto matrici sparse con identico vocabolario e identico supporto non nullo, ma pesi differenti. Nessun vettore risulta vuoto. La verifica locale di questo script è ancora da effettuare. Le prestazioni predittive saranno confrontate nella fase successiva; queste statistiche non sono metriche di classificazione.


La riproduzione locale dello script 08 ha confermato tutti i risultati di rappresentazione.

## 4. Text Classification

### 4.1 Confronto iniziale

Si confrontano Multinomial Naive Bayes, regressione logistica e Support Vector Machine lineare (Parte XIII, slide 23–35), associando ciascun modello a BoW e TF-IDF. Si aggiunge una baseline che predice sempre la categoria maggioritaria nel training, ELECTRICAL SYSTEM. Le configurazioni iniziali non prevedono riequilibrio delle classi: alpha=1 per Naive Bayes, C=1 per regressione logistica e SVM. Il fit avviene soltanto sul training; la validazione serve per il confronto e non viene utilizzata per apprendere vocabolario o pesi. L'insieme riservato rimane escluso.

Per tenere conto dello sbilanciamento, si privilegia il Macro F1, media non pesata degli F1 delle otto categorie. Accuracy, precision e recall macro, F1 weighted e matrici di confusione completano il confronto.

| rappresentazione | modello | accuracy | precision_macro | recall_macro | f1_macro | f1_weighted |
| --- | --- | --- | --- | --- | --- | --- |
| TF-IDF | LinearSVC | 0.7338 | 0.6974 | 0.6266 | 0.6559 | 0.7294 |
| TF-IDF | LogisticRegression | 0.7281 | 0.7353 | 0.5775 | 0.6234 | 0.7181 |
| BoW | LogisticRegression | 0.6909 | 0.6286 | 0.5872 | 0.6058 | 0.6877 |
| BoW | LinearSVC | 0.6687 | 0.6019 | 0.5638 | 0.5808 | 0.6663 |
| BoW | MultinomialNB | 0.6791 | 0.6313 | 0.5699 | 0.5693 | 0.6803 |
| TF-IDF | MultinomialNB | 0.6036 | 0.4588 | 0.3023 | 0.2905 | 0.5380 |
| Nessuna | Baseline maggioritaria | 0.3188 | 0.0398 | 0.1250 | 0.0604 | 0.1541 |

La configurazione iniziale con Macro F1 più elevato è TF-IDF + LinearSVC. Il dettaglio per categoria mostra prestazioni disomogenee:

| categoria | precision | recall | f1-score | support |
| --- | --- | --- | --- | --- |
| AIR BAGS | 0.6044 | 0.5500 | 0.5759 | 100.0000 |
| ELECTRICAL SYSTEM | 0.7939 | 0.8474 | 0.8198 | 891.0000 |
| ENGINE | 0.7096 | 0.7741 | 0.7405 | 704.0000 |
| FUEL/PROPULSION SYSTEM | 0.6618 | 0.4762 | 0.5538 | 189.0000 |
| POWER TRAIN | 0.7047 | 0.7135 | 0.7091 | 562.0000 |
| SERVICE BRAKES | 0.6964 | 0.5132 | 0.5909 | 76.0000 |
| STEERING | 0.6087 | 0.4421 | 0.5122 | 95.0000 |
| SUSPENSION | 0.8000 | 0.6966 | 0.7447 | 178.0000 |

ELECTRICAL SYSTEM ha il maggiore F1, mentre STEERING ha il minore. La matrice di confusione mostra, fra gli altri errori, 80 casi POWER TRAIN classificati come ENGINE, 38 FUEL/PROPULSION SYSTEM classificati come ENGINE e 16 STEERING classificati come SUSPENSION. La sovrapposizione dei sintomi e lo sbilanciamento sono possibili spiegazioni da verificare; le label non costituiscono diagnosi meccaniche accertate. Naive Bayes beneficia maggiormente dei conteggi BoW in questa configurazione, ma non si generalizza tale risultato ad altre configurazioni.

I risultati della tabella provengono dall’esecuzione locale di 09, che ha confermato il migliore modello e tutte le configurazioni TF-IDF. Le due configurazioni BoW discriminative hanno mostrato lievi variazioni rispetto all’ambiente di prova, senza cambiare la graduatoria; la causa non è stata isolata. Sono metriche di validazione su una sola suddivisione, non risultati finali di test né una prova dell'assenza di riferimenti espliciti residui. La scelta del modello definitivo e la valutazione sull'insieme riservato saranno effettuate dopo un confronto circoscritto degli iperparametri. Il dataset comune non viene modificato.

### 4.2 Ottimizzazione degli iperparametri

Si confrontano 24 configurazioni TF-IDF (2 modelli: LinearSVC e LogisticRegression; ngram_range (1,1)/(1,2); class_weight None/balanced; C 0,1/1/10). Si riutilizza lo split 08 (11.179 training, 2.795 validazione) e si apprende il vettorizzatore solo sul training. Rimangono fissi gli altri parametri di 08/09. Il peso bilanciato è N/(K*N_i), non si ricampiona il dataset. C è inversamente associato alla regolarizzazione. Si seleziona il massimo Macro F1 tra le configurazioni senza avvisi di convergenza, con accuracy come criterio secondario e ordine deterministico del ciclo per ulteriore parità. Il test riservato resta escluso.

Nella prova in Python 3.13.5/scikit-learn 1.8.0 e nell’esecuzione locale del 14/12/2026 tutte le 24 prove si sono concluse senza avvisi di convergenza. Le tabelle riportano i valori locali di riferimento. I vocabolari hanno 9.229 feature (unigrammi) e 73.125 (unigrammi e bigrammi).

| modello | max_ngram | class_weight | C | accuracy | precision_macro | recall_macro | f1_macro | f1_weighted |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LogisticRegression | 2 | balanced | 10.0000 | 0.7338 | 0.6709 | 0.6595 | 0.6618 | 0.7332 |
| LinearSVC | 2 | balanced | 1.0000 | 0.7385 | 0.6692 | 0.6534 | 0.6589 | 0.7371 |
| LinearSVC | 1 | None | 1.0000 | 0.7338 | 0.6974 | 0.6266 | 0.6559 | 0.7294 |
| LinearSVC | 2 | balanced | 0.1000 | 0.7267 | 0.6373 | 0.6844 | 0.6502 | 0.7315 |
| LinearSVC | 1 | balanced | 1.0000 | 0.7306 | 0.6356 | 0.6681 | 0.6495 | 0.7331 |

La migliore configurazione nel test di sviluppo è LogisticRegression, TF-IDF (1,2), class_weight=balanced, C=10: macro F1 0,6618 e accuracy 0,7338; LinearSVC (1,2), balanced, C=1 segue con macro F1 0,6589 e accuracy 0,7385. Rispetto alla SVM iniziale (macro F1 0,6559), il guadagno è circa 0,59 punti percentuali. Macro recall da 0,6266 a 0,6595 (+3,29 punti); la precision macro scende da 0,6974 a 0,6709. La differenza è modesta; una sola validazione non dimostra superiorità generalizzabile e il vocabolario più ampio aumenta complessità. Migliorano soprattutto AIR BAGS e STEERING, mentre SERVICE BRAKES peggiora.

| categoria | precision | recall | f1-score | support |
| --- | --- | --- | --- | --- |
| AIR BAGS | 0.5333 | 0.7200 | 0.6128 | 100.0000 |
| ELECTRICAL SYSTEM | 0.8171 | 0.8272 | 0.8221 | 891.0000 |
| ENGINE | 0.7448 | 0.7628 | 0.7537 | 704.0000 |
| FUEL/PROPULSION SYSTEM | 0.5514 | 0.5397 | 0.5455 | 189.0000 |
| POWER TRAIN | 0.7151 | 0.6922 | 0.7034 | 562.0000 |
| SERVICE BRAKES | 0.6441 | 0.5000 | 0.5630 | 76.0000 |
| STEERING | 0.6024 | 0.5263 | 0.5618 | 95.0000 |
| SUSPENSION | 0.7590 | 0.7079 | 0.7326 | 178.0000 |

L'ispezione dei 15 coefficienti più alti per classe evidenzia associazioni plausibili (oil, coolant, stalled, deployed, wobble) ma anche riferimenti residui a componenti o varianti (breaks, steer, shocks, shifter) e termini di marca (hyundai). Non si può sostenere che il classificatore riconosca soltanto sintomi o che il filtro elimini tutti i riferimenti espliciti. I coefficienti non sono importanza causale. È necessario un controllo di sensibilità con mascheramento mirato sullo sviluppo prima del refit e del test, documentando la scelta senza consultare il test. Il dataset testuale comune rimane invariato in 10. I risultati dello script 10 sono stati confermati nel PC locale; quattro configurazioni LR presentano piccole differenze numeriche rispetto alla prova (causa non isolata). La graduatoria al vertice è invariata. Non sono metriche finali. La configurazione è provvisoria. Non si procede a ulteriore tuning indiscriminato.

### 4.3 Analisi di sensibilità ai riferimenti lessicali residui

Si esegue un'ablazione lessicale mirata dei termini residui osservati nei coefficienti dello script 10. Lo script 11 riusa gli stessi training (11.179) e validazione (2.795) e gli iperparametri selezionati localmente (LogisticRegression, TF-IDF unigrammi e bigrammi, C=10, class_weight=balanced). A: riferimento senza ulteriore mascheramento; B: stesso modello A con mascheramento dei termini solo in validazione; C: refit con rappresentazione mascherata sia in training sia in validazione. Le espressioni regolari sono applicate uniformemente, senza condizionare il mascheramento alla vera label. Il segnaposto è unico ed escluso dal vocabolario, inclusi i bigrammi che lo contengono, senza creare nuove adiacenze. Il CSV comune resta invariato; il mascheramento è una trasformazione specifica della rappresentazione per la classificazione. Il test riservato non viene vettorizzato né valutato. Il dizionario è fissato prima dell'esecuzione di 11 sulla base di osservazioni dello sviluppo, quindi l'ablazione è esplorativa, non una conferma indipendente.

Sono interessati 5.248 testi di training e 1.295 di validazione. L'esecuzione sul PC del gruppo ha confermato il quadro sperimentale; sono riportati i risultati locali, con lievi differenze rispetto alla prova (causa non isolata).

| scenario | feature | accuracy | precision_macro | recall_macro | f1_macro | f1_weighted | accuracy_sottoinsieme_mascherato | vettori_vuoti |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_riferimento | 73125 | 0.7338 | 0.6709 | 0.6595 | 0.6618 | 0.7332 | 0.8178 | 0 |
| B_sensibilita | 73125 | 0.6809 | 0.5920 | 0.5563 | 0.5644 | 0.6740 | 0.7035 | 0 |
| C_riaddestramento | 70836 | 0.6973 | 0.6135 | 0.5943 | 0.5995 | 0.6954 | 0.7467 | 0 |

F1 per classe:

| categoria | A_riferimento | B_sensibilita | C_riaddestramento |
| --- | --- | --- | --- |
| AIR BAGS | 0.6128 | 0.5424 | 0.5702 |
| ELECTRICAL SYSTEM | 0.8221 | 0.7894 | 0.8027 |
| ENGINE | 0.7537 | 0.7198 | 0.7287 |
| FUEL/PROPULSION SYSTEM | 0.5455 | 0.4012 | 0.4162 |
| POWER TRAIN | 0.7034 | 0.6385 | 0.6696 |
| SERVICE BRAKES | 0.5630 | 0.2569 | 0.4160 |
| STEERING | 0.5618 | 0.5083 | 0.4884 |
| SUSPENSION | 0.7326 | 0.6585 | 0.7045 |

Rispetto ad A, B perde circa 9,74 punti percentuali di Macro F1 e cambia 243 predizioni. C recupera circa 3,51 punti rispetto a B, ma rimane 6,23 punti sotto A. SERVICE BRAKES e FUEL/PROPULSION SYSTEM sono particolarmente sensibili. Le prestazioni C superano ampiamente la baseline maggioritaria, ma non dimostrano che il modello apprenda esclusivamente sintomi: restano indizi lessicali, marche, richiami, eventuali componenti non coperti dal dizionario. Alcuni termini mascherati sono ambigui (break, gas, motor) e informativi anche come sintomi; la perdita non misura una quota di leakage, né dimostra una relazione causale. Si sceglie C come modello principale dopo la conferma locale, prima di valutare il test, conservando A come riferimento sperimentale. Nessun ulteriore tuning previsto.

### 4.4 Valutazione finale del classificatore

Si riaddestra esclusivamente la configurazione C, scelta prima del test, su tutte le 13.974 descrizioni di sviluppo, incluse le precedenti 2.795 di validazione. LogisticRegression con C=10, class_weight=balanced, solver lbfgs, max_iter=2000 e random_state=42; TF-IDF unigrammi e bigrammi, min_df=2, IDF smussato, normalizzazione L2, stessa funzione di analisi mascherata usata nello studio di ablazione. Il vocabolario e l'IDF sono stimati solo sullo sviluppo, così come i coefficienti; le 3.629 descrizioni riservate vengono trasformate dopo il fit. La baseline predice la classe maggioritaria nello sviluppo (ELECTRICAL SYSTEM), senza adattarsi al test. Il CSV `dati/elaborati/dataset_preprocessing.csv` resta invariato. Non è previsto altro tuning dopo la valutazione finale.

Risultati finali, riprodotti anche nell’ambiente locale con Python 3.10.11, pandas 2.2.3 e scikit-learn 1.6.1:

| modello | accuracy | precision_macro | recall_macro | f1_macro | f1_weighted |
| --- | --- | --- | --- | --- | --- |
| Baseline maggioritaria | 0.3298 | 0.0412 | 0.1250 | 0.0620 | 0.1636 |
| C_riaddestramento | 0.7104 | 0.6129 | 0.6073 | 0.6037 | 0.7093 |

82.980 feature; zero vettori di test vuoti; 2.578 predizioni corrette, 1.051 errate su 3.629. Nessun avviso di convergenza. Il tempo di fit locale è 14,4639 s (dipendente dall’hardware).

Metriche per classe:

| categoria | precision | recall | f1-score | support |
| --- | --- | --- | --- | --- |
| AIR BAGS | 0.5111 | 0.7244 | 0.5993 | 127.0000 |
| ELECTRICAL SYSTEM | 0.8336 | 0.8037 | 0.8184 | 1197.0000 |
| ENGINE | 0.7401 | 0.7204 | 0.7301 | 937.0000 |
| FUEL/PROPULSION SYSTEM | 0.4533 | 0.4474 | 0.4503 | 228.0000 |
| POWER TRAIN | 0.6608 | 0.7248 | 0.6913 | 723.0000 |
| SERVICE BRAKES | 0.4615 | 0.2913 | 0.3571 | 103.0000 |
| STEERING | 0.5714 | 0.4248 | 0.4873 | 113.0000 |
| SUSPENSION | 0.6713 | 0.7214 | 0.6954 | 201.0000 |

Matrice di confusione (righe vere, colonne predette):

| vera | AIR BAGS | ELECTRICAL SYSTEM | ENGINE | FUEL/PROPULSION SYSTEM | POWER TRAIN | SERVICE BRAKES | STEERING | SUSPENSION |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AIR BAGS | 92 | 14 | 4 | 8 | 1 | 6 | 0 | 2 |
| ELECTRICAL SYSTEM | 18 | 962 | 82 | 31 | 81 | 12 | 6 | 5 |
| ENGINE | 16 | 69 | 675 | 43 | 116 | 5 | 4 | 9 |
| FUEL/PROPULSION SYSTEM | 26 | 24 | 41 | 102 | 27 | 4 | 0 | 4 |
| POWER TRAIN | 10 | 57 | 88 | 17 | 524 | 5 | 3 | 19 |
| SERVICE BRAKES | 11 | 11 | 9 | 13 | 20 | 30 | 2 | 7 |
| STEERING | 3 | 15 | 6 | 6 | 10 | 0 | 48 | 25 |
| SUSPENSION | 4 | 2 | 7 | 5 | 14 | 3 | 21 | 145 |

Il Macro F1 passa da 0,5995 (validazione C locale) a 0,6037 (test finale confermato localmente); l'accuracy da 0,6973 a 0,7104. La vicinanza delle metriche è compatibile con generalizzazione nella popolazione filtrata, non prova l'assenza di overfitting: sono partizioni diverse e il refit utilizza più dati. ELECTRICAL SYSTEM ottiene F1 0,8184, SERVICE BRAKES 0,3571 (30/103 riconosciute). Fra le principali confusioni: ENGINE → POWER TRAIN (116), POWER TRAIN → ENGINE (88), ELECTRICAL SYSTEM → ENGINE (82). Possibile sovrapposizione di sintomi e categorie NHTSA, sbilanciamento e perdita di indizi a seguito del filtraggio; le cause specifiche non sono dimostrate. La valutazione non si estende automaticamente a tutti i reclami NHTSA, a nuove annate o alla diagnosi meccanica reale. Il test è interno alla popolazione filtrata e ha partecipato ai controlli iniziali globali e alla deduplicazione; non è un campione esterno indipendente. L'ablazione è parziale e contiene parole ambigue. Il test non deve essere riutilizzato per scegliere altri modelli o dizionari.


### 4.5 Riproducibilità e organizzazione del codice

La pipeline è stata riorganizzata in quattro script Python, dedicati rispettivamente all’analisi esplorativa, al preprocessing, alla rappresentazione dei testi e alla classificazione. Sono stati condivisi i passaggi comuni, ridotte le letture ridondanti e separate la riproduzione degli esperimenti e la rigenerazione del modello finale. Il refactoring non ha comportato modifiche alle regole, alle partizioni o alla configurazione predittiva congelata. Nella verifica di equivalenza effettuata nell’ambiente di prova, il dataset preprocessato e i file delle metriche finali risultano identici e tutte le 3.629 predizioni sul test coincidono con quelle precedenti. Le prestazioni riportate nel paragrafo precedente sono quelle già confermate localmente. Anche nel successivo controllo su Windows il dataset rigenerato ha mantenuto lo stesso hash SHA-256 e il classificatore ha riprodotto le metriche e la matrice di confusione. Il confronto delle singole predizioni tra vecchia e nuova pipeline è stato effettuato nell’ambiente di prova, non sul PC Windows. La riorganizzazione non costituisce un nuovo esperimento di ottimizzazione predittiva.


La riproduzione locale degli esperimenti intermedi mediante il comando `python text_classification.py esperimenti` ha confermato le statistiche delle rappresentazioni, il confronto iniziale, la selezione degli iperparametri e lo studio di ablazione alla precisione riportata nelle tabelle. La configurazione ottimizzata conserva F1 macro 0,6618 e quella riaddestrata dopo mascheramento 0,5995. Il test riservato non è stato utilizzato durante questa verifica. Non è stato svolto un benchmark sistematico dei tempi.

L’analisi esplorativa riorganizzata è stata riprodotta anche sul PC del gruppo: i conteggi e gli scenari di filtraggio coincidono con quelli precedenti. I campioni di annotazione già presenti sono stati conservati e il dataset definitivo non è stato modificato.

Il caricamento del modello serializzato in un processo Python distinto è stato confermato anche nell'ambiente locale. La verifica funzionale della migrazione è completata; resta il controllo del caricamento dopo l'archiviazione degli script numerati.

L'archiviazione degli script numerati e il caricamento del modello dopo la migrazione sono stati confermati dal gruppo. Per la riproduzione delle visualizzazioni è disponibile lo script ausiliario `grafici_risultati.py`, che opera sui risultati già salvati senza modificare il modello. Le figure seguenti sono riferite ai file prodotti nell'ambiente locale; non sono nuovi esperimenti.

**Figure per il capitolo dataset/preprocessing** (da collocare nei rispettivi paragrafi nella stesura finale):

![Distribuzione percentuale delle otto classi tra i candidati e dopo il preprocessing](../risultati/grafici/distribuzione_classi.png)

![Riduzione delle segnalazioni univoche durante i filtri](../risultati/grafici/riduzione_dataset.png)

**Figure per il capitolo classificazione**:

![Confronto iniziale sulla validazione](../risultati/grafici/confronto_classificatori.png)

![Sei migliori configurazioni per Macro F1 sulla validazione](../risultati/grafici/ottimizzazione.png)

![Studio di ablazione sulla validazione](../risultati/grafici/ablazione.png)

![Matrice di confusione sul test: conteggi e percentuali per categoria reale](../risultati/grafici/matrice_confusione_finale.png)

![Precision, recall e F1-score per classe sul test](../risultati/grafici/metriche_per_classe.png)


## 5. Information Extraction

### 5.1 Obiettivo e tecnica

Il secondo task analizza direttamente le descrizioni del medesimo dataset preprocessato. Si vuole strutturare il contenuto informativo relativo alle condizioni di utilizzo del veicolo e ai sintomi citati nelle segnalazioni di sicurezza. Il metodo adottato è il template filling basato su regole, introdotto nella Parte XIV del corso (slide 3 e 9). I campi riguardano velocità esplicitamente riportate, chilometraggio accumulato e menzioni di sei concetti sintomatici: perdita di potenza, spegnimento, vibrazione, rumore, fumo, spia. Le espressioni regolari identificano quantità e unità; il chilometraggio richiede indizi contestuali per non confonderlo con una distanza di viaggio, un'autonomia o una soglia di garanzia. Le regole lessicali normalizzano varianti dei sintomi in codici comuni. Un documento può contenere più valori o nessun valore. I risultati sono menzioni testuali e non costituiscono diagnosi, né attestano che un sintomo negato o ipotetico si sia verificato. Le regole non utilizzano le categorie vere o predette.

### 5.2 Prima estrazione sullo sviluppo (copertura verificata)

| Campo | Documenti con almeno un valore | Copertura |
|---|---:|---:|
| Velocità | 1.609 | 11,51% |
| Chilometraggio | 2.650 | 18,96% |
| Sintomi | 4.093 | 29,29% |
| Almeno un campo | 5.620 | 40,22% |

Risultati della prima estrazione su 13.974 descrizioni di sviluppo, riprodotti integralmente nell’ambiente locale Windows il 15 dicembre 2026. I test sintetici e il controllo di invarianza SHA-256 del dataset sono stati superati; le 3.629 descrizioni riservate non sono state elaborate. La copertura non rappresenta la correttezza dell'estrazione; i campi possono coesistere. Verrà costruito un gold standard manuale con un campione pilota di 40 documenti per affinare le regole e un campione separato di valutazione di 80 documenti dopo il congelamento delle regole. Come indicato nella Parte XIV, slide 13, si utilizzeranno precision, recall e F1. Le annotazioni e la valutazione devono ancora essere svolte.


### Revisione del template e valutazione preliminare (pilota)

Dopo la revisione umana assistita delle 40 descrizioni di sviluppo, il template è stato esteso a quattro campi: velocità, chilometraggio, sintomi (13 codici) e richiamo amministrativo (binario). Il dizionario comprende perdita di potenza, spegnimento, vibrazione, rumore, fumo, spia, frenata anomala, instabilità del veicolo, malfunzionamento elettrico/elettronico, attivazione involontaria, odore anomalo, perdita/consumo anomalo di liquidi e cambio marcia anomalo. Le negazioni esplicite sono filtrate con euristiche locali; il riconoscimento di un sintomo non certifica un guasto. Il richiamo richiede indizi di difficoltà amministrativa, oltre alla menzione del richiamo. Il riferimento pilota per questo campo deriva dalle note (10 positivi), non da un'annotazione indipendente del testo.

Sul pilota, utilizzato per sviluppare le regole, il confronto di insiemi per documento produce 65 TP, 1 FP e 4 FN, precision micro 0,9848, recall micro 0,9420, F1 micro 0,9630. F1 per campo: velocità 1 (8 valori), chilometraggio 1 (6), sintomi 0,9663 (45), richiamo amministrativo 0,8889 (10). FUMO è assente dal gold. Alcune discrepanze dipendono da possibili incoerenze nelle annotazioni, conservate senza correzioni automatiche. Questi risultati non stimano le prestazioni su dati indipendenti; il test finale è ancora da effettuare. Un solo annotatore ha verificato il pilota, con supporto AI; non è disponibile accordo inter-annotatore. Il campione finale è stato annotato separatamente prima di applicare le regole, con la procedura descritta nel paragrafo 5.3.

La versione aggiornata, eseguita in ambiente di prova, trova almeno un campo in 7.044/13.974 descrizioni di sviluppo, di cui 1.619 con velocità, 2.661 con chilometraggio, 4.721 con sintomi e 1.175 con richiamo amministrativo. Le frequenze descrivono copertura automatica, non prevalenza reale. La partizione riservata non è stata elaborata dall'IE; il dataset comune resta invariato. Esecuzione locale successivamente confermata.


### 5.3 Protocollo della valutazione indipendente

L'esecuzione v2 è stata riprodotta sul PC Windows il 15 dicembre 2026, confermando integralmente i risultati di copertura e del pilota sopra riportati. Le regole sono state congelate senza ulteriori correzioni. Per la valutazione finale si estrae un campione casuale stratificato di 80 descrizioni (10 per categoria, seed 42) dalla partizione riservata, non utilizzata per lo sviluppo dell'IE. Il campione è bilanciato per categoria, pertanto le metriche aggregate descrivono tale campione e non la distribuzione naturale del corpus. La partizione è già stata utilizzata per il test del classificatore; l'indipendenza riguarda lo sviluppo delle regole IE. Il riferimento è stato prodotto a partire dai testi prima della valutazione automatica, con assistenza di una seconda chat AI e revisione da parte di un unico annotatore umano. Il richiamo amministrativo viene annotato secondo la definizione semantica, non dalla presenza della parola richiamo nelle note. Si confrontano insiemi di valori canonici per documento e campo, con SI come positivo del campo amministrativo. Si riportano TP, FP, FN, precision, recall e F1 per campo, per sintomo e micro-aggregati; denominatori nulli comportano metriche non definite. Nessun perfezionamento successivo sul campione finale. Le nuove modalità separano preparazione ed estrazione e verificano l'integrità dei file con hash e controlli di schema. Annotazione e valutazione finale sono state completate; i risultati sono riportati nel paragrafo seguente.


### 5.4 Risultati della valutazione finale

Il protocollo inizialmente prevedeva annotazione esclusivamente umana; in pratica, dopo una compilazione parziale autonoma, una seconda chat AI ha assistito la compilazione, senza che le fossero fornite le espressioni regolari o le predizioni dell'estrattore. L'utente ha confermato la revisione di tutte le 80 righe prima della valutazione. Non si tratta pertanto di un gold esclusivamente umano, né è disponibile una misura di accordo inter-annotatore. Quattro soglie numeriche sono state normalizzate prima del test nel formato puntuale ammesso dal codice, preservando la disuguaglianza nelle note: ODINO 11583001 (>50 mph), 11337333 (>272000 mi), 11544416 (<20000 mi), 11581312 (<30000 mi). Questa semplificazione perde l'informazione sulla disuguaglianza nel confronto automatico. Le 31 diciture DA DISCUTERE sono state rimosse su conferma dell'utente, lasciando le spiegazioni e i valori invariati. Nessuna modifica alle regole a seguito delle annotazioni finali.

La valutazione finale sul PC Windows ha elaborato gli 80 testi annotati, confermando l’invarianza SHA-256 del dataset comune.

| Campo | TP | FP | FN | Supporto | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Velocità | 11 | 0 | 2 | 13 | 1,0000 | 0,8462 | 0,9167 |
| Chilometraggio | 9 | 0 | 8 | 17 | 1,0000 | 0,5294 | 0,6923 |
| Sintomi | 30 | 7 | 45 | 75 | 0,8108 | 0,4000 | 0,5357 |
| Richiamo amministrativo | 6 | 1 | 9 | 15 | 0,8571 | 0,4000 | 0,5455 |
| Micro | 56 | 8 | 64 | 120 | 0,8750 | 0,4667 | 0,6087 |

La precision micro indica che 56 dei 64 valori estratti coincidono con il riferimento; il recall indica che 56 dei 120 valori di riferimento vengono recuperati. Il divario rispetto al pilota (precision 0,9848, recall 0,9420, F1 0,9630) è rispettivamente di -10,98, -47,53 e -35,43 punti percentuali, sulla base dei valori arrotondati. Il pilota è stato utilizzato per affinare le regole e non è un test indipendente; le composizioni dei campioni e la procedura di annotazione possono contribuire alle differenze. L'estrattore risulta più preciso che esaustivo. I sintomi contribuiscono a 45/64 FN (70,31%); velocità e chilometraggio non presentano FP nel campione, ma il supporto è ridotto. Le cause linguistiche specifiche delle discrepanze sono da verificare nei file individuali, non inferibili dalle sole metriche aggregate. I 60 errori per documento/campo non equivalgono a 60 documenti errati. Le metriche descrivono il campione bilanciato per categoria e non sono stime della popolazione naturale; il riferimento è assistito da AI, soggetto a errori interpretativi. La valutazione è indipendente dallo sviluppo delle regole IE, non dalla precedente classificazione della partizione. Non modificare le regole o il gold in funzione del test e non confrontare direttamente Micro F1 IE e Macro F1 di classificazione, poiché misurano compiti differenti.

### Analisi conclusiva degli errori (test finale)

I due CSV locali sono stati verificati con il gold congelato: 60 righe documento/campo con discrepanze, riferite a 53 documenti distinti su 80 (27 senza discrepanze rispetto ai quattro campi). Il conteggio delle righe è 2 velocità, 8 chilometraggio, 40 sintomi e 10 richiamo amministrativo; non equivale al numero dei valori FP/FN. Le metriche per sintomo sommano a 30 TP, 7 FP e 45 FN, coerenti con il riepilogo finale.

| Sintomo | TP | FP | FN | Supporto | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| PERDITA_POTENZA | 0 | 1 | 6 | 6 | 0,0000 | 0,0000 | 0,0000 |
| SPEGNIMENTO | 2 | 0 | 0 | 2 | 1,0000 | 1,0000 | 1,0000 |
| VIBRAZIONE | 6 | 3 | 0 | 6 | 0,6667 | 1,0000 | 0,8000 |
| RUMORE | 7 | 0 | 2 | 9 | 1,0000 | 0,7778 | 0,8750 |
| FUMO | 2 | 0 | 0 | 2 | 1,0000 | 1,0000 | 1,0000 |
| SPIA | 6 | 0 | 5 | 11 | 1,0000 | 0,5455 | 0,7059 |
| FRENATA_ANOMALA | 0 | 1 | 3 | 3 | 0,0000 | 0,0000 | 0,0000 |
| INSTABILITA_VEICOLO | 5 | 0 | 8 | 13 | 1,0000 | 0,3846 | 0,5556 |
| MALFUNZIONAMENTO_ELETTRICO | 0 | 1 | 11 | 11 | 0,0000 | 0,0000 | 0,0000 |
| ATTIVAZIONE_INVOLONTARIA | 0 | 0 | 3 | 3 | n.d. | 0,0000 | 0,0000 |
| ODORE_ANOMALO | 0 | 0 | 2 | 2 | n.d. | 0,0000 | 0,0000 |
| PERDITA_LIQUIDI | 1 | 1 | 2 | 3 | 0,5000 | 0,3333 | 0,4000 |
| CAMBIO_MARCIA_ANOMALO | 1 | 0 | 3 | 4 | 1,0000 | 0,2500 | 0,4000 |

La precision non è definita quando non vi sono predizioni positive. Fumo e spegnimento hanno F1 pari a 1 ma solo due occorrenze ciascuno. Cinque codici hanno F1 nullo; i falsi negativi per malfunzionamento elettrico (11), instabilità (8) e perdita di potenza (6) rappresentano 25/45 FN dei sintomi (55,56%).

L'esame dei testi e delle regex congelate evidenzia diverse cause: (i) velocità con unità sottintesa nel secondo intervallo e variante “miles an hour” non prevista; (ii) chilometraggio con numero in parole, errore ortografico “milage”, indicazione al momento del guasto o contesto di possesso troppo distante; (iii) sintomi espressi con formulazioni non coperte, come mancata accelerazione, quadro digitale spento, anomalie radio e telecamera, pedale spugnoso e odore di bruciato; (iv) mancati richiami amministrativi con ricambi in arretrato, appuntamenti cancellati o rimedio non disponibile; (v) differenze di perimetro semantico fra gold e regole. Tre FP di vibrazione derivano dal riconoscimento di “death wobble”, annotato nel gold come sola instabilità quando non si descrive separatamente il tremolio. Un FP di perdita liquidi deriva dal consumo d'olio senza perdita esplicita, incluso nelle regole ma non nel riferimento; un FP amministrativo riguarda una riparazione rifiutata per esclusione del veicolo dal richiamo. Quest'ultimo caso rivela una tensione fra la guida, che contempla l'esclusione contestata, e alcune annotazioni finali più restrittive. Il riferimento rimane invariato: si tratta di analisi post-test, non di correzione delle metriche. Le formulazioni citate sono frammenti minimali e non vengono pubblicati testi integrali o identificativi.

Le regole sono efficaci per riconoscere valori espliciti in formati previsti, ma non generalizzano bene alle parafrasi e ai contesti impliciti. Il risultato finale micro F1 0,6087 è la misura da riportare, non il valore del pilota 0,9630. In futuro si potrebbero ampliare le varianti linguistiche e definire in modo più rigoroso la distinzione tra sintomi correlati; ogni nuova versione richiederebbe una nuova valutazione su un campione indipendente, non un nuovo tuning su questi 80 testi.

Figure riproducibili: `risultati/grafici/ie_metriche_finali.png`, `ie_f1_per_sintomo.png`, `ie_confronto_pilota_test.png`, `ie_errori_per_campo.png`. Il comando `python grafici_risultati.py --ie` legge solo i tre CSV aggregati delle metriche e non modifica l'estrattore, il gold, il manifest, il dataset o le predizioni. Generazione verificata in ambiente di prova con CSV per sintomo fornito dall'utente e tabelle aggregate ricostruite dai risultati locali confermati; produzione sul PC da confermare.

### 5.5 Collegamento tra classificazione e informazioni estratte

Per caratterizzare le otto categorie automobilistiche con le informazioni del secondo task, si costruisce una matrice categoria–sintomo di dimensione 8 × 13 sul solo sviluppo (13.974 descrizioni). Le righe rappresentano le categorie NHTSA originali COMPDESC; le colonne i concetti riconosciuti dall'estrattore. Ogni cella contiene la quota percentuale dei documenti della categoria in cui il sintomo è riconosciuto almeno una volta, con denominatore pari al totale dei documenti di quella categoria, inclusi quelli senza sintomi. La normalizzazione permette un confronto descrittivo tra classi di diversa numerosità; il carattere multi-label implica che la somma delle percentuali per riga non debba essere 100%. Non si combinano le predizioni del classificatore con quelle dell'estrattore e non si misura una prestazione end-to-end. La matrice descrive ciò che il sistema riesce a riconoscere nel corpus filtrato, non la prevalenza dei guasti: in particolare il recall limitato del task IE può alterare i confronti. Figura prevista: `risultati/grafici/ie_sintomi_per_categoria.png`. Tabelle aggregate: `risultati/estrazione/sintomi_per_categoria_conteggi.csv` e `sintomi_per_categoria_percentuali.csv`. I valori reali e la discussione saranno inseriti dopo la generazione locale; nessuna modifica alle regole o ai risultati dei due test finali.

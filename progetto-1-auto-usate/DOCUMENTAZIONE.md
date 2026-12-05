# Documentazione del progetto 1 – Analisi del mercato delle auto usate

Questa documentazione descrive i dati, gli script Python, l’ordine di esecuzione e i risultati da ottenere per riprodurre le analisi di `TESINA.md`.

Il progetto comprende tre attività:

1. Stimare il prezzo di vendita di un veicolo usato mediante regressione.
2. Individuare gruppi di veicoli con caratteristiche simili mediante clustering.
3. Analizzare l’andamento mensile dei prezzi di auto e camion usati negli Stati Uniti.

Per le prime due attività abbiamo utilizzato le singole vendite del dataset _Vehicle Sales Data_. Per la terza abbiamo utilizzato la serie mensile FRED `CUUR0000SETA02`.

## 1. Ambiente e file del progetto

Gli script sono stati eseguiti con Python 3.12.10 nell’ambiente virtuale `.venv` della cartella `progetto-1-auto-usate`. Le dipendenze dirette, nelle versioni rilevate nell’ambiente di lavoro, sono elencate in `requirements.txt`.

### Librerie esterne

| Libreria     | Versione | Funzione                                                                                              |
| ------------ | -------- | ----------------------------------------------------------------------------------------------------- |
| Matplotlib   | 3.11.2   | Visualizzazione e salvataggio dei grafici                                                             |
| NumPy        | 2.5.5    | Elaborazione numerica e matrici                                                                       |
| PyShp        | 3.1.11   | Lettura degli Shapefile per le mappe tematiche                                                        |
| scikit-learn | 1.9.1    | Preparazione dei dati, regressione, clustering e metriche                                             |
| SciPy        | 1.18.1   | Calcolo scientifico, ranghi per la correlazione di Spearman e gestione delle matrici sparse CSR e CSC |
| joblib       | 1.6.0    | Persistenza dei checkpoint e degli snapshot dei modelli |
| statsmodels  | 0.15.0   | Modellazione e previsione della serie temporale                                                       |

### Inventario dei file

L’elenco comprende i dati, gli script e le 94 figure attualmente richiamate nella tesina. Le 33 figure originarie mantengono la numerazione già assegnata; le nuove figure del feature engineering e del confronto dei regressori saranno numerate al termine della revisione complessiva.

| File                                                  | Funzione                                                                                               |
| ----------------------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| `dati/archive.zip`                                    | Archivio originale contenente `car_prices.csv`                                                         |
| `dati/vendite_filtrate.csv`                           | Dataset generato da `prepara_vendite.py`, utilizzato per analisi esplorativa, regressione e clustering |
| `dati/CUUR0000SETA02.csv`                             | Serie mensile FRED utilizzata per l’analisi temporale                                                  |
| `dati/geografia/`                                     | Confini geografici ufficiali degli stati americani                                                     |
| `verifiche/verifica_dati.py`                          | Verifica dell’archivio originale                                                                       |
| `preparazione/prepara_vendite.py`                     | Generazione del CSV filtrato                                                                           |
| `analisi/analisi_prezzi.py`                           | Statistiche descrittive dei prezzi                                                                     |
| `analisi/analisi_odometer.py`                         | Analisi della percorrenza e dei prezzi                                                                 |
| `analisi/analisi_condition.py`                        | Normalizzazione e analisi della condizione                                                             |
| `analisi/analisi_anno.py`                             | Distribuzione degli anni dei modelli e prezzi                                                          |
| `analisi/analisi_marche.py`                           | Analisi delle marche e dei modelli                                                                     |
| `analisi/analisi_carrozzerie.py`                      | Analisi delle carrozzerie                                                                              |
| `analisi/analisi_trasmissione.py`                     | Analisi delle trasmissioni                                                                             |
| `analisi/analisi_geografica.py`                       | Analisi geografica delle vendite                                                                       |
| `analisi/mappe_geografiche.py`                        | Generazione delle mappe tematiche                                                                      |
| `analisi/analisi_multivariata.py`                     | Analisi multivariata delle caratteristiche                                                             |
| `analisi/analisi_correlazioni.py`                     | Correlazioni e approfondimento delle letture estreme                                                   |
| `verifiche/verifica_vin.py`                           | Verifica dei VIN ripetuti                                                                              |
| `modelli/divisione_vin.py`                            | Suddivisione riproducibile per VIN                                                                     |
| `modelli/regressione_lineare.py`                      | Baseline e regressioni lineari                                                                         |
| `modelli/clustering_auto.py`                          | Clustering K-means                                                                                     |
| `serie_temporale/analisi_fred.py`                     | Analisi descrittiva della serie FRED                                                                   |
| `serie_temporale/previsione_fred.py`                  | Previsione ARIMA della serie FRED                                                                      |
| `risultati/distribuzione_prezzi.png`                  | Istogramma dei prezzi di vendita (Figura 1)                                                            |
| `risultati/distribuzione_condition.png`               | Distribuzione dei punteggi di conservazione (Figura 2)                                                 |
| `risultati/prezzo_mediano_per_condition.png`          | Prezzo mediano per punteggio di conservazione (Figura 3)                                               |
| `risultati/distribuzione_anni.png`                    | Distribuzione delle vendite per anno del modello del veicolo (Figura 4)                                |
| `risultati/prezzo_mediano_per_anno.png`               | Prezzo mediano di vendita per anno del modello del veicolo (Figura 5)                                  |
| `risultati/marche_piu_vendute.png`                    | Le 15 marche maggiormente rappresentate nel dataset (Figura 6)                                         |
| `risultati/prezzo_mediano_per_marca.png`              | Confronto delle marche con prezzo mediano più elevato e almeno 100 vendite (Figura 7)                  |
| `risultati/modelli_piu_venduti.png`                   | Le 15 coppie marca-modello maggiormente rappresentate (Figura 8)                                       |
| `risultati/carrozzerie_piu_vendute.png`               | Le 15 tipologie di carrozzeria maggiormente rappresentate (Figura 9)                                   |
| `risultati/prezzo_mediano_per_carrozzeria.png`        | Confronto dei prezzi mediani delle carrozzerie con almeno 100 vendite (Figura 10)                      |
| `risultati/boxplot_prezzi_carrozzerie.png`            | Boxplot dei prezzi nelle dieci categorie di carrozzeria più frequenti (Figura 11)                      |
| `risultati/distribuzione_trasmissione.png`            | Distribuzione delle vendite per tipo di trasmissione (Figura 12)                                       |
| `risultati/boxplot_prezzi_trasmissione.png`           | Boxplot dei prezzi per tipo di trasmissione (Figura 13)                                                |
| `risultati/prezzo_trasmissione_per_anno.png`          | Confronto dei prezzi mediani di automatico e manuale per anno del modello (Figura 14)                  |
| `risultati/vendite_per_stato.png`                     | Distribuzione delle vendite nei 15 stati americani maggiormente rappresentati (Figura 15)              |
| `risultati/prezzo_mediano_per_stato.png`              | Confronto degli stati con prezzo mediano più elevato (Figura 16)                                       |
| `risultati/boxplot_prezzi_per_stato.png`              | Boxplot dei prezzi nei dieci stati più rappresentati (Figura 17)                                       |
| `risultati/mappa_vendite_usa.png`                     | Mappa coropletica del numero di vendite per stato (Figura 18)                                          |
| `risultati/mappa_prezzi_mediani_usa.png`              | Mappa coropletica dei prezzi mediani per stato (Figura 19)                                             |
| `risultati/scatter_anno_percorrenza.png`              | Diagramma a dispersione di anno e percorrenza (Figura 20)                                              |
| `risultati/boxplot_condizione_per_anno.png`           | Boxplot dello stato di conservazione per fascia di anno (Figura 21)                                    |
| `risultati/scatter_percorrenza_condizione.png`        | Diagramma a dispersione di percorrenza e condizione (Figura 22)                                        |
| `risultati/heatmap_prezzo_anno_percorrenza.png`       | Heatmap dei prezzi mediani per anno e percorrenza (Figura 23)                                          |
| `risultati/heatmap_prezzo_condizione_percorrenza.png` | Heatmap dei prezzi mediani per condizione e percorrenza (Figura 24)                                    |
| `risultati/correlazione_pearson.png`                  | Matrice di correlazione di Pearson (Figura 25)                                                         |
| `risultati/correlazione_spearman.png`                 | Matrice di correlazione di Spearman (Figura 26)                                                        |
| `risultati/correlazioni_con_prezzo.png`               | Confronto delle correlazioni delle feature con il prezzo (Figura 27)                                   |
| `risultati/verifica_percorrenze_basse.png`            | Analisi dei prezzi mediani dopo l'esclusione temporanea delle letture pari a 1 (Figura 28)             |
| `risultati/sensibilita_correlazioni_odometer.png`     | Analisi di sensibilità delle correlazioni alle letture estreme (Figura 29)                             |
| `feature_engineering/`                                | Script dedicati alla preparazione delle caratteristiche predittive                                     |
| `feature_engineering/gestione_percorrenze.py`         | Confronto delle strategie di trattamento delle percorrenze sospette mediante cross-validation          |
| `risultati/confronto_strategie_percorrenza.png`       | Confronto complessivo delle prestazioni delle strategie                                                |
| `risultati/errore_percorrenze_sospette.png`           | Confronto degli errori per tipo di lettura del contachilometri                                         |
| `feature_engineering/gestione_mancanti.py`            | Valutazione degli indicatori binari dei valori mancanti mediante cross-validation                      |
| `risultati/confronto_strategie_mancanti.png`          | Confronto delle prestazioni delle strategie di gestione dei valori mancanti                            |
| `risultati/errore_valori_mancanti.png`                | Confronto degli errori per disponibilità delle caratteristiche                                         |
| `risultati/errore_modelli.png`                        | Confronto del MAE dei tre modelli sulle stesse vendite di test (Figura 30)                             |
| `risultati/prezzi_cluster.png`                        | Percentuale delle vendite di ciascun cluster nelle cinque fasce di prezzo (Figura 31)                  |
| `feature_engineering/verifica_nuove_feature.py`       | Verifica preliminare dell'età, della percorrenza annua e della trasformazione logaritmica              |
| `feature_engineering/nuove_feature.py`                | Valutazione predittiva delle nuove caratteristiche numeriche mediante cross-validation                 |
| `risultati/prezzo_mediano_per_eta.png`                | Relazione tra età del veicolo e prezzo mediano di vendita                                              |
| `risultati/confronto_nuove_feature.png`               | Confronto delle metriche MAE e RMSE delle nuove configurazioni                                         |
| `risultati/miglioramento_nuove_feature.png`           | Riduzione del MAE rispetto alla configurazione di riferimento                                          |
| `feature_engineering/verifica_categoriche.py`         | Verifica preliminare delle variabili categoriche, della cardinalità e delle categorie rare             |
| `feature_engineering/codifica_categoriche.py`         | Confronto predittivo delle variabili categoriche mediante One-Hot Encoding                             |
| `feature_engineering/ottimizzazione_soglia.py`        | Ottimizzazione della frequenza minima delle categorie                                                  |
| `feature_engineering/verifica_stabilita_numerica.py`  | Confronto delle tolleranze numeriche e dei tempi di calcolo                                            |
| `risultati/confronto_variabili_categoriche.png`       | Confronto delle prestazioni delle strategie categoriche                                                |
| `risultati/miglioramento_variabili_categoriche.png`   | Contributo delle configurazioni categoriche alla riduzione del MAE                                     |
| `risultati/dimensionalita_one_hot.png`                | Dimensionalità delle caratteristiche dopo il One-Hot Encoding                                          |
| `risultati/confronto_soglie_categoriche.png`          | Prestazioni predittive per frequenza minima delle categorie                                            |
| `risultati/miglioramento_soglie_categoriche.png`      | Riduzione del MAE rispetto alla soglia di riferimento                                                  |
| `risultati/compromesso_soglie_categoriche.png`        | Compromesso tra accuratezza predittiva e dimensionalità                                                |
| `risultati/tempi_soglie_categoriche.png`              | Costo computazionale delle differenti frequenze minime                                                 |
| `feature_engineering/analisi_multicollinearita.py` | Analisi delle correlazioni, del VIF, del condizionamento e delle dipendenze categoriche |
| `feature_engineering/riduzione_multicollinearita_numerica.py` | Confronto delle rappresentazioni numeriche mediante centratura |
| `feature_engineering/riduzione_multicollinearita_categorica.py` | Confronto delle rappresentazioni categoriche alternative |
| `risultati/correlazione_feature_numeriche.png` | Matrice di correlazione delle otto caratteristiche numeriche |
| `risultati/vif_feature_numeriche.png` | Analisi della multicollinearità mediante VIF |
| `risultati/dipendenze_gerarchiche_categoriche.png` | Dipendenze gerarchiche tra marca, modello e allestimento |
| `risultati/confronto_vif_centratura.png` | Confronto dei VIF prima e dopo la centratura |
| `risultati/condizionamento_feature_centrate.png` | Confronto del condizionamento numerico |
| `risultati/prestazioni_feature_centrate.png` | Prestazioni predittive delle rappresentazioni numeriche alternative |
| `risultati/tempi_feature_centrate.png` | Costo computazionale delle rappresentazioni numeriche alternative |
| `risultati/prestazioni_riduzione_categoriche.png` | Prestazioni predittive delle rappresentazioni categoriche alternative |
| `risultati/dimensionalita_riduzione_categoriche.png` | Numero medio di caratteristiche dopo la riduzione categorica |
| `risultati/compromesso_riduzione_categoriche.png` | Compromesso tra accuratezza e dimensionalità |
| `risultati/tempi_riduzione_categoriche.png` | Costo computazionale delle rappresentazioni categoriche alternative |
| `risultati/errore_supporto_categorico.png` | Errori di previsione per supporto delle categorie di allestimento |
| `risultati/confronto_tolleranze_numeriche.png` | Effetto della tolleranza numerica sulle prestazioni |
| `risultati/tempi_tolleranze_numeriche.png` | Confronto del costo computazionale delle tolleranze |
| `feature_engineering/selezione_feature_numeriche.py` | Analisi di ablazione delle singole caratteristiche numeriche |
| `feature_engineering/selezione_feature_categoriche.py` | Analisi di ablazione dei singoli blocchi categorici |
| `risultati/prestazioni_selezione_numeriche.png` | Prestazioni predittive dopo la rimozione delle feature numeriche |
| `risultati/contributo_feature_numeriche.png` | Contributo predittivo marginale delle feature numeriche |
| `risultati/tempi_selezione_numeriche.png` | Costo computazionale della selezione numerica |
| `risultati/prestazioni_selezione_categoriche.png` | Prestazioni predittive dopo la rimozione dei blocchi categorici |
| `risultati/contributo_blocchi_categorici.png` | Contributo predittivo marginale dei blocchi categorici |
| `risultati/dimensionalita_selezione_categoriche.png` | Dimensionalità dopo la rimozione dei blocchi categorici |
| `risultati/compromesso_selezione_categoriche.png` | Compromesso tra accuratezza e dimensionalità |
| `risultati/tempi_selezione_categoriche.png` | Costo computazionale della selezione categorica |
| `feature_engineering/selezione_combinata.py` | Valutazione delle 16 combinazioni di rimozione delle caratteristiche candidate |
| `risultati/prestazioni_selezione_combinata.png` | Confronto delle prestazioni predittive delle configurazioni combinate |
| `risultati/variazione_mae_selezione_combinata.png` | Variazione del MAE rispetto alla configurazione di riferimento |
| `risultati/errori_sottogruppi_selezione_combinata.png` | Effetto della selezione combinata sui sottogruppi problematici |
| `risultati/negative_selezione_combinata.png` | Numero di previsioni negative delle configurazioni combinate |
| `risultati/dimensionalita_selezione_combinata.png` | Riduzione della dimensionalità delle configurazioni combinate |
| `risultati/tempi_selezione_combinata.png` | Confronto del costo computazionale |
| `risultati/risultati_selezione_combinata.csv` | Risultati numerici aggregati delle configurazioni |
| `risultati/sottogruppi_selezione_combinata.csv` | Risultati numerici relativi ai sottogruppi |
| `risultati/fold_selezione_combinata.csv` | Risultati numerici relativi ai singoli fold |
| `feature_engineering/analisi_mmr.py` | Analisi preliminare del MMR sul training set |
| `feature_engineering/confronto_mmr.py` | Confronto delle cinque strategie predittive MMR |
| `risultati/scatter_mmr_prezzo.png` | Relazione tra MMR e prezzo effettivo |
| `risultati/distribuzione_errori_mmr.png` | Distribuzione degli scostamenti tra prezzo e MMR |
| `risultati/errore_mmr_per_fascia.png` | MAE e RMSE del MMR diretto per fascia |
| `risultati/errore_relativo_mmr_per_fascia.png` | MAE relativo del MMR diretto per fascia |
| `risultati/prestazioni_confronto_mmr.png` | Confronto delle prestazioni predittive con e senza MMR |
| `risultati/miglioramento_confronto_mmr.png` | Riduzione del MAE rispetto al MMR diretto |
| `risultati/r2_confronto_mmr.png` | Coefficienti di determinazione OOF |
| `risultati/mae_fasce_confronto_mmr.png` | MAE per fascia di prezzo effettivo |
| `risultati/mae_relativo_fasce_confronto_mmr.png` | MAE relativo per fascia di prezzo effettivo |
| `risultati/negative_confronto_mmr.png` | Numero di previsioni negative |
| `risultati/coefficienti_confronto_mmr.png` | Stabilità del coefficiente MMR nei fold |
| `risultati/tempi_confronto_mmr.png` | Costo computazionale equivalente |
| `risultati/risultati_confronto_mmr.csv` | Metriche aggregate OOF |
| `risultati/fold_confronto_mmr.csv` | Metriche per fold |
| `risultati/fasce_confronto_mmr.csv` | Metriche per fascia di prezzo |
| `risultati/sottogruppi_confronto_mmr.csv` | Metriche per sottogruppo |
| `risultati/coefficienti_confronto_mmr.csv` | Coefficienti MMR per fold |
| `modelli/preprocessing.py` | Preparazione condivisa AY e BO |
| `modelli/verifica_preprocessing.py` | Controlli di dimensionalità, memoria e corrispondenza delle matrici |
| `modelli/valutazione.py` | Cross-validation, metriche OOF e salvataggio CSV |
| `modelli/confronto_regressori.py` | Riproduzione della regressione lineare |
| `modelli/regressione_ridge.py` | Valutazione Ridge |
| `modelli/regressione_albero.py` | Valutazione Decision Tree |
| `modelli/regressione_random_forest.py` | Valutazione Random Forest |
| `modelli/regressione_gradient_boosting.py` | Valutazione Gradient Boosting |
| `modelli/riepilogo_regressori.py` | Consolidamento CSV e generazione dei grafici senza addestramento |
| `risultati/risultati_regressione_riferimento.csv` | Metriche aggregate OOF (2 righe) |
| `risultati/fold_regressione_riferimento.csv` | Metriche dei fold (10 righe) |
| `risultati/risultati_regressione_ridge.csv` | Metriche aggregate OOF (2 righe) |
| `risultati/fold_regressione_ridge.csv` | Metriche dei fold (10 righe) |
| `risultati/risultati_regressione_albero.csv` | Metriche aggregate OOF (2 righe) |
| `risultati/fold_regressione_albero.csv` | Metriche dei fold (10 righe) |
| `risultati/risultati_regressione_random_forest.csv` | Metriche aggregate OOF (2 righe) |
| `risultati/fold_regressione_random_forest.csv` | Metriche dei fold (10 righe) |
| `risultati/risultati_regressione_gradient_boosting.csv` | Metriche aggregate OOF (2 righe) |
| `risultati/fold_regressione_gradient_boosting.csv` | Metriche dei fold (10 righe) |
| `risultati/confronto_lineare_ridge.csv` | Confronto con la lineare (2 righe) |
| `risultati/confronto_lineare_albero.csv` | Confronto con la lineare (2 righe) |
| `risultati/confronto_random_forest.csv` | Confronto con tre regressori (6 righe) |
| `risultati/confronto_gradient_boosting.csv` | Confronto con quattro regressori (8 righe) |
| `risultati/risultati_confronto_regressori.csv` | Riepilogo consolidato (10 righe, 21 colonne) |
| `risultati/fold_confronto_regressori.csv` | Riepilogo dei fold (50 righe, 20 colonne) |
| `risultati/delta_fold_confronto_regressori.csv` | Differenze appaiate (50 righe, 4 colonne) |
| `risultati/mae_confronto_regressori.png` | Confronto del MAE |
| `risultati/rmse_confronto_regressori.png` | Confronto del RMSE |
| `risultati/r2_confronto_regressori.png` | Coefficienti di determinazione |
| `risultati/negative_confronto_regressori.png` | Previsioni negative |
| `risultati/tempi_confronto_regressori.png` | Costo computazionale |
| `risultati/stabilita_confronto_regressori.png` | Variabilità del MAE |
| `risultati/mae_fold_regressori.png` | MAE nei cinque fold |
| `risultati/delta_mae_fold_regressori.png` | Differenze appaiate del MAE |
| `risultati/compromesso_regressori.png` | Compromesso accuratezza-tempo |
| `risultati/soglie_errore_regressori.png` | Percentuali entro soglie di errore |
| `risultati/serie_prezzi_fred.png` | Andamento percentuale dei prezzi rispetto a dicembre 1952 (Figura 32) |
| `risultati/previsione_fred.png` | Prezzi osservati e previsti rispetto a ottobre 2024 (Figura 33) |
| `requirements.txt` | Elenco delle dipendenze Python del progetto |
| `TESINA.md` | Presentazione degli obiettivi, dei metodi e dei risultati |
| `DOCUMENTAZIONE.md` | Procedura per riprodurre il lavoro e controllarne i risultati |

### Ordine di esecuzione

Eseguire i comandi da PowerShell, nella cartella `progetto-1-auto-usate`, con `.venv` già creato e i due file originali presenti in `dati/`. Per le mappe sono necessari anche gli Shapefile descritti nella sezione 5.6.

```powershell
# Accede alla cartella del progetto.
cd D:\DataScience\progetto-1-auto-usate

# Installa le dipendenze elencate nel progetto.
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Verifica la disponibilità delle librerie utilizzate.
.\.venv\Scripts\python.exe -c "import matplotlib, numpy, sklearn, statsmodels, shapefile, scipy; print('Dipendenze disponibili')"


# Controlla la compatibilità delle dipendenze.
.\.venv\Scripts\python.exe -m pip check

# 1. Verifica l'archivio originale e genera il CSV filtrato.
.\.venv\Scripts\python.exe .\verifiche\verifica_dati.py
.\.venv\Scripts\python.exe .\preparazione\prepara_vendite.py

# 2. Esegue l'analisi esplorativa delle vendite.

# Analizza la distribuzione dei prezzi.
.\.venv\Scripts\python.exe .\analisi\analisi_prezzi.py

# Studia la relazione tra percorrenza e prezzo.
.\.venv\Scripts\python.exe .\analisi\analisi_odometer.py

# Analizza lo stato di conservazione e il prezzo.
.\.venv\Scripts\python.exe .\analisi\analisi_condition.py

# Analizza gli anni dei modelli e i rispettivi prezzi.
.\.venv\Scripts\python.exe .\analisi\analisi_anno.py

# Analizza le marche e i modelli dei veicoli.
.\.venv\Scripts\python.exe .\analisi\analisi_marche.py

# Analizza le carrozzerie e le distribuzioni dei prezzi.
.\.venv\Scripts\python.exe .\analisi\analisi_carrozzerie.py

# Analizza la trasmissione e confronta i prezzi per anno.
.\.venv\Scripts\python.exe .\analisi\analisi_trasmissione.py

# Analizza la distribuzione geografica delle vendite e dei prezzi.
.\.venv\Scripts\python.exe .\analisi\analisi_geografica.py

# Genera le mappe tematiche (dati geografici da predisporre come in 5.6).
.\.venv\Scripts\python.exe .\analisi\mappe_geografiche.py

# Analizza congiuntamente le caratteristiche numeriche.
.\.venv\Scripts\python.exe .\analisi\analisi_multivariata.py

# Calcola le correlazioni e analizza le percorrenze estreme.
.\.venv\Scripts\python.exe .\analisi\analisi_correlazioni.py

# FEATURE ENGINEERING

# Confronta le strategie di gestione delle percorrenze sospette.
.\.venv\Scripts\python.exe .\feature_engineering\gestione_percorrenze.py

# Valuta gli indicatori binari dei valori mancanti.
.\.venv\Scripts\python.exe .\feature_engineering\gestione_mancanti.py

# Verifica preliminarmente le nuove caratteristiche numeriche.
.\.venv\Scripts\python.exe .\feature_engineering\verifica_nuove_feature.py

# Valuta il contributo predittivo delle nuove caratteristiche.
.\.venv\Scripts\python.exe .\feature_engineering\nuove_feature.py

# Verifica preliminarmente le variabili categoriche.
.\.venv\Scripts\python.exe .\feature_engineering\verifica_categoriche.py

# Confronta le strategie di codifica categorica.
.\.venv\Scripts\python.exe -u .\feature_engineering\codifica_categoriche.py

# Ottimizza la frequenza minima delle categorie.
.\.venv\Scripts\python.exe -u .\feature_engineering\ottimizzazione_soglia.py

# Verifica la sensibilità alla tolleranza numerica.
.\.venv\Scripts\python.exe -u .\feature_engineering\verifica_stabilita_numerica.py

# Analizza la multicollinearità delle caratteristiche numeriche e categoriche.
.\.venv\Scripts\python.exe .\feature_engineering\analisi_multicollinearita.py

# Confronta le rappresentazioni numeriche mediante centratura.
.\.venv\Scripts\python.exe -u .\feature_engineering\riduzione_multicollinearita_numerica.py

# Confronta le rappresentazioni categoriche alternative.
.\.venv\Scripts\python.exe -u .\feature_engineering\riduzione_multicollinearita_categorica.py

# Valuta il contributo delle singole caratteristiche numeriche.
.\.venv\Scripts\python.exe -u .\feature_engineering\selezione_feature_numeriche.py

# Valuta il contributo dei singoli blocchi categorici.
.\.venv\Scripts\python.exe -u .\feature_engineering\selezione_feature_categoriche.py

# Valuta tutte le combinazioni delle caratteristiche
# candidate alla rimozione.
.\.venv\Scripts\python.exe -u .\feature_engineering\selezione_combinata.py

# Analizza il MMR e confronta le strategie con e senza valutazione esterna.
.\.venv\Scripts\python.exe -u .\feature_engineering\analisi_mmr.py
.\.venv\Scripts\python.exe -u .\feature_engineering\confronto_mmr.py

# 3. Controlla i VIN, esegui le regressioni e confronta i cluster.
.\.venv\Scripts\python.exe .\verifiche\verifica_vin.py
.\.venv\Scripts\python.exe .\modelli\divisione_vin.py
.\.venv\Scripts\python.exe .\modelli\regressione_lineare.py

# Confronto iniziale dei regressori (fase 2.2).
.\.venv\Scripts\python.exe -u .\modelli\verifica_preprocessing.py
.\.venv\Scripts\python.exe -u .\modelli\confronto_regressori.py
.\.venv\Scripts\python.exe -u .\modelli\regressione_ridge.py
.\.venv\Scripts\python.exe -u .\modelli\regressione_albero.py
.\.venv\Scripts\python.exe -u .\modelli\regressione_random_forest.py
.\.venv\Scripts\python.exe -u .\modelli\regressione_gradient_boosting.py
.\.venv\Scripts\python.exe -u .\modelli\riepilogo_regressori.py

# Clustering preliminare.
.\.venv\Scripts\python.exe .\modelli\clustering_auto.py

# 4. Analizza la serie temporale ed esegui la previsione ARIMA.
.\.venv\Scripts\python.exe .\serie_temporale\analisi_fred.py
.\.venv\Scripts\python.exe .\serie_temporale\previsione_fred.py
```

`prepara_vendite.py` rigenera `dati/vendite_filtrate.csv` a ogni esecuzione. Gli script successivi dedicati alle vendite leggono questo file.

Gli script `serie_temporale/analisi_fred.py` e `serie_temporale/previsione_fred.py` leggono direttamente il CSV FRED e possono essere eseguiti indipendentemente dagli script dedicati alle singole vendite.

Lo script `regressione_lineare.py` restituisce sia il confronto complessivo dei modelli sia il confronto delle due regressioni per fascia di percorrenza. Non è quindi necessario eseguire uno script separato per quest’ultimo approfondimento.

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

La Figura 1 mostra i prezzi inferiori a 50.000 USD in fasce di 2.000 USD. La barra più scura evidenzia la fascia più frequente, da **10.000 USD inclusi a 12.000 USD esclusi**, con **60.752 vendite**. La nota sotto il grafico riporta la percentuale di vendite rappresentate, il numero di vendite con prezzo pari o superiore a 50.000 USD e il prezzo massimo osservato.

Il riferimento didattico per la scelta dell’istogramma è la Parte 3 del corso, pagine PDF 7–10.

## 4. Analisi della lettura del contachilometri

`analisi_odometer.py` distingue letture mancanti, non numeriche, non finite e negative. Delle 558.799 vendite filtrate, 94 hanno la cella vuota. Tutte le altre 558.705 letture sono numeriche, finite e positive. La mediana è 52.257.

Il minimo, pari a 1, compare in 1.315 vendite. Il massimo, pari a 999.999, compare in 72 vendite, mentre ciascuno dei nove valori distinti immediatamente inferiori compare una o due volte.

Il significato di queste ripetizioni e l’unità di misura di `odometer` restano da confermare. Per questo la tesina usa la dicitura **lettura del contachilometri** e mantiene l’unità originale.

### Confronto con e senza le letture estreme

Lo script calcola il prezzo mediano nelle stesse quattro fasce, prima con tutte le letture disponibili e poi escludendo soltanto 1 e 999.999.

| Fascia di `odometer`        | Vendite con tutte le letture | Prezzo mediano (USD) | Vendite senza gli estremi | Prezzo mediano senza gli estremi (USD) |
| --------------------------- | ---------------------------: | -------------------: | ------------------------: | -------------------------------------: |
| Meno di 25.000              |                      118.461 |               18.400 |                   117.146 |                                 18.500 |
| Da 25.000 a meno di 50.000  |                      151.646 |               15.500 |                   151.646 |                                 15.500 |
| Da 50.000 a meno di 100.000 |                      151.329 |               10.400 |                   151.329 |                                 10.400 |
| Da 100.000 in su            |                      137.269 |                3.900 |                   137.197 |                                  3.900 |
| **Totale**                  |                  **558.705** |                      |               **557.318** |                                        |

L’unica variazione della mediana riguarda la prima fascia, con un aumento di 100 USD. Abbiamo mantenuto le letture estreme nella regressione preliminare e nel clustering iniziale. Il successivo feature engineering valuta la loro imputazione e l’indicatore dedicato.

Il confronto effettuato misura il loro effetto sulle mediane per fascia; l’effetto sul MAE della regressione è approfondito nella successiva sezione dedicata al feature engineering.

## 5. Interpretazione dello stato di conservazione

`analisi_condition.py` conta i valori originali di `condition` e controlla la corrispondenza tra codici e punteggi. Sulle 558.799 vendite filtrate risultano 547.005 valori compilati, 11.794 celle vuote e 41 codici distinti.

Abbiamo adottato la seguente conversione:

| Codice originale             | Regola                         | Esempio    |
| ---------------------------- | ------------------------------ | ---------- |
| Da `1` a `5`                 | Manteniamo il valore intero    | `4` → 4,0  |
| Codice osservato a due cifre | Dividiamo per dieci            | `41` → 4,1 |
| Cella vuota                  | Conserviamo il valore mancante | —          |

La conversione produce tutti i 41 livelli da 1,0 a 5,0, a passi di 0,1. La scala è una convenzione inferita dai codici osservati.

Il CSV filtrato conserva `condition` originale. Gli script della regressione e del clustering ricavano il punteggio durante la lettura dei dati. Nella tesina questo punteggio è indicato come `condition_score`.

### Analisi descrittiva dello stato di conservazione

Lo script `analisi/analisi_condition.py` è stato ampliato per analizzare la distribuzione dei punteggi e la loro associazione con il prezzo di vendita.

Sono stati conservati tutti i controlli precedenti relativi alla conversione dei codici originali e alla completezza della scala da 1,0 a 5,0.

#### Esecuzione

Dalla cartella principale del progetto, eseguire:

```powershell
.\.venv\Scripts\python.exe .\analisi\analisi_condition.py
```

#### Procedura di elaborazione

Lo script utilizza:

- `csv.DictReader` per leggere il dataset filtrato;
- `Counter` per contare i codici originali e i punteggi;
- `defaultdict(list)` per raggruppare i prezzi per punteggio;
- `statistics.median()` per calcolare le mediane;
- Matplotlib per produrre i grafici.

Per ciascuno dei 41 livelli vengono calcolati il numero di vendite, la quota percentuale rispetto ai punteggi disponibili e il prezzo mediano.

Il punteggio medio viene ottenuto ponderando ciascun livello per il rispettivo numero di vendite.

La moda corrisponde al punteggio con il maggior numero di osservazioni.

#### Risultati delle statistiche descrittive

| Statistica                          | Risultato |
| ----------------------------------- | --------: |
| Vendite complessive                 |   558.799 |
| Punteggi disponibili                |   547.005 |
| Punteggi mancanti                   |    11.794 |
| Percentuale di valori mancanti      |     2,11% |
| Livelli distinti                    |        41 |
| Punteggio minimo                    |       1,0 |
| Punteggio massimo                   |       5,0 |
| Punteggio medio                     |      3,42 |
| Punteggio mediano                   |      3,60 |
| Punteggio più frequente             |      1,90 |
| Vendite del punteggio più frequente |    42.276 |
| Quota del punteggio più frequente   |     7,73% |

Le percentuali associate ai singoli punteggi vengono calcolate utilizzando come denominatore le 547.005 vendite con condizione disponibile.

#### Confronto tra i punteggi interi

| Punteggio | Vendite | Prezzo mediano (USD) |
| --------: | ------: | -------------------: |
|       1,0 |   7.364 |                1.700 |
|       2,0 |  20.790 |                3.700 |
|       3,0 |  10.802 |               11.700 |
|       4,0 |  19.922 |               16.500 |
|       5,0 |  11.222 |               22.100 |

Lo script riporta nel terminale i risultati completi relativi a tutti i 41 livelli e un riepilogo separato dei cinque punteggi interi.

#### Analisi dei valori mancanti

Durante la lettura del CSV, i prezzi vengono conservati in due liste distinte in base alla disponibilità del punteggio di conservazione.

| Gruppo                   | Vendite | Prezzo mediano (USD) |
| ------------------------ | ------: | -------------------: |
| Condizione disponibile   | 547.005 |               12.300 |
| Condizione mancante      |  11.794 |                4.300 |
| Differenza delle mediane |         |                8.000 |

La differenza percentuale rispetto al prezzo mediano delle vendite con condizione disponibile è:

```text
(12300 - 4300) / 12300 × 100 = 65,04%
```

L'analisi viene effettuata sui valori originali, senza imputare i punteggi mancanti.

#### Controlli di coerenza

Lo script utilizza istruzioni `assert` per verificare:

- la corrispondenza tra il totale delle vendite e la somma
  delle vendite con condizione disponibile e mancante;
- la corrispondenza tra la frequenza di ciascun punteggio
  e il numero di prezzi associati al relativo gruppo.

Il controllo complessivo restituisce:

```text
547005 + 11794 = 558799
```

#### Grafici prodotti

| File                                         | Contenuto                                                   |
| -------------------------------------------- | ----------------------------------------------------------- |
| `risultati/distribuzione_condition.png`      | Distribuzione delle vendite nei 41 livelli di conservazione |
| `risultati/prezzo_mediano_per_condition.png` | Prezzo mediano di vendita per punteggio di conservazione    |

Entrambi i grafici sono salvati con una risoluzione di 200 DPI.

Nel primo grafico viene utilizzato un diagramma a barre, con evidenziazione del punteggio maggiormente rappresentato.

Nel secondo grafico viene utilizzato un diagramma a dispersione. La dimensione di ciascun punto viene calcolata come:

```text
Dimensione = 20 + 150 × frequenza del punteggio / frequenza massima
```

La dimensione del punto rappresenta quindi, in modo crescente, la numerosità delle vendite associate al punteggio.

Non sono state introdotte nuove dipendenze esterne e il dataset filtrato non viene modificato.

#### Riferimenti didattici

Parte III – Serie Temporali – Exploratory Data Analysis, pagine PDF 2–5: statistiche descrittive, visualizzazione e operazioni di raggruppamento dei dati.

Parte VI – Serie Temporali – Generazione e selezione delle feature, pagine PDF 2–4: riferimento per il successivo approfondimento sulla rappresentazione dei valori mancanti.

## 5.1. Analisi dell’anno del modello

Lo script `analisi/analisi_anno.py` legge il dataset `dati/vendite_filtrate.csv` e analizza la distribuzione della variabile `year` e la sua associazione con il prezzo di vendita.

### Esecuzione dello script

Dalla cartella principale del progetto, eseguire:

```powershell
.\.venv\Scripts\python.exe .\analisi\analisi_anno.py
```

### Procedura di analisi

Lo script utilizza `csv.DictReader` per leggere il dataset e `defaultdict(list)` per raggruppare i prezzi di vendita in base all’anno del modello.

Per ciascuna vendita verifica che l’anno sia presente, intero e positivo. Gli eventuali valori mancanti o non validi secondo questi criteri vengono conteggiati separatamente.

Per ciascun anno vengono calcolati:

- numero di vendite;
- percentuale sul totale delle vendite con anno valido;
- prezzo mediano di vendita.

Il prezzo mediano viene calcolato mediante la funzione `statistics.median()`.

### Risultati dei controlli

| Controllo                       | Risultato |
| ------------------------------- | --------: |
| Vendite complessive             |   558.799 |
| Vendite con anno valido         |   558.799 |
| Anni mancanti                   |         0 |
| Anni non validi                 |         0 |
| Anno minimo osservato           |      1982 |
| Anno massimo osservato          |      2015 |
| Anni distinti                   |        34 |
| Anno più frequente              |      2012 |
| Vendite dell’anno più frequente |   102.313 |
| Quota dell’anno più frequente   |    18,31% |

La somma delle vendite raggruppate per anno coincide con il numero complessivo di vendite del dataset filtrato.

Lo script verifica questa corrispondenza mediante un’istruzione `assert`.

### Grafici prodotti

| File                                    | Contenuto                                      |
| --------------------------------------- | ---------------------------------------------- |
| `risultati/distribuzione_anni.png`      | Numero di vendite per anno del modello         |
| `risultati/prezzo_mediano_per_anno.png` | Prezzo mediano di vendita per anno del modello |

Entrambi i grafici vengono salvati mediante Matplotlib con una risoluzione di 200 DPI.

Nel primo grafico viene utilizzato un diagramma a barre che evidenzia con un colore più scuro l’anno maggiormente rappresentato.

Nel secondo viene utilizzato un diagramma a dispersione. I punti non vengono collegati da una linea, per distinguere il confronto tra anni dei modelli dall’analisi di una serie temporale delle vendite.

Non sono state introdotte nuove dipendenze esterne e il dataset filtrato non viene modificato.

### Riferimenti didattici

Parte III – Serie Temporali – Exploratory Data Analysis, pagine PDF 2–5.

Statistiche descrittive, visualizzazione dei dati e operazioni di raggruppamento (group-by).

## 5.2. Analisi delle marche e dei modelli

Lo script `analisi/analisi_marche.py` analizza le variabili categoriche `make` e `model` del dataset filtrato.

L’analisi comprende la verifica dei valori mancanti, la normalizzazione delle denominazioni, il calcolo delle frequenze e il confronto dei prezzi mediani.

### Esecuzione dello script

Dalla cartella principale del progetto, eseguire:

```powershell
.\.venv\Scripts\python.exe .\analisi\analisi_marche.py
```

### Parametri dell’analisi

| Parametro          | Valore | Funzione                                                                             |
| ------------------ | -----: | ------------------------------------------------------------------------------------ |
| `NUMERO_CATEGORIE` |     15 | Numero massimo di categorie rappresentate nei grafici                                |
| `MINIMO_VENDITE`   |    100 | Numero minimo di vendite per includere una marca nella classifica dei prezzi mediani |

Entrambi i parametri rappresentano scelte esplorative e possono essere modificati all’interno dello script.

La soglia minima di 100 vendite viene utilizzata soltanto per il confronto delle marche con prezzo mediano più elevato.

### Normalizzazione delle denominazioni

La funzione `normalizza_nome()` uniforma le denominazioni utilizzando le operazioni `split()`, `join()` e `lower()`.

La procedura comprende:

- eliminazione degli spazi esterni;
- eliminazione degli spazi interni ripetuti;
- conversione delle lettere in minuscolo.

Ad esempio:

| Denominazione originale | Denominazione normalizzata |
| ----------------------- | -------------------------- |
| `Ford`                  | `ford`                     |
| `BMW`                   | `bmw`                      |
| `Land Rover`            | `land rover`               |
| `Cruze`                 | `cruze`                    |
| `A4`                    | `a4`                       |

Le denominazioni originali vengono conservate in strutture di tipo `set` per individuare le categorie con differenti forme di scrittura.

La normalizzazione viene effettuata durante l’esecuzione dello script e non modifica il dataset `vendite_filtrate.csv`.

Non vengono effettuati accorpamenti automatici di denominazioni alternative o correzioni di eventuali errori di battitura.

### Strutture dati utilizzate

Lo script utilizza:

- `csv.DictReader` per leggere il dataset;
- `Counter` per calcolare le frequenze delle categorie;
- `defaultdict(list)` per raggruppare i prezzi;
- `defaultdict(set)` per conservare le denominazioni originali;
- `statistics.median()` per calcolare i prezzi mediani;
- Matplotlib per produrre i grafici.

I modelli vengono identificati attraverso una tupla contenente la marca e il modello.

Ad esempio:

```python
# Identifica un modello mediante la coppia marca-modello.
coppia = (marca, modello)
```

Questa rappresentazione evita di confondere modelli con la stessa denominazione appartenenti a marche differenti.

### Controllo dei valori mancanti

| Controllo                         | Risultato |
| --------------------------------- | --------: |
| Vendite complessive               |   558.799 |
| Marca disponibile                 |   548.498 |
| Marca mancante                    |    10.301 |
| Percentuale marca mancante        |     1,84% |
| Modello disponibile               |   548.400 |
| Modello mancante                  |    10.399 |
| Percentuale modello mancante      |     1,86% |
| Marca e modello entrambi mancanti |    10.301 |
| Coppie marca-modello complete     |   548.400 |
| Coppie marca-modello incomplete   |    10.399 |

Il numero di coppie incomplete viene calcolato evitando il doppio conteggio delle vendite in cui mancano entrambe le informazioni.

```text
Coppie incomplete = marche mancanti
                    + modelli mancanti
                    - entrambi mancanti

10301 + 10399 - 10301 = 10399
```

Lo script utilizza istruzioni `assert` per verificare la coerenza dei conteggi complessivi.

```text
548498 + 10301 = 558799

548400 + 10399 = 558799
```

### Risultati della normalizzazione

| Controllo                                   | Risultato |
| ------------------------------------------- | --------: |
| Marche originali distinte                   |        96 |
| Marche normalizzate distinte                |        66 |
| Marche con più forme di scrittura           |        30 |
| Nomi originali dei modelli distinti         |       973 |
| Nomi normalizzati dei modelli distinti      |       851 |
| Nomi dei modelli con più forme di scrittura |       122 |
| Coppie marca-modello distinte               |       893 |

Le categorie normalizzate vengono utilizzate per tutti i raggruppamenti successivi.

### Calcolo delle frequenze delle marche

Il metodo `Counter.most_common()` permette di individuare le marche maggiormente rappresentate.

Per ciascuna marca vengono calcolati il numero di vendite, la quota percentuale e il prezzo mediano.

La quota percentuale è calcolata come:

```text
Quota marca = vendite della marca
              / vendite con marca disponibile × 100
```

Il denominatore utilizzato è 548.498.

| Risultato                        | Valore     |
| -------------------------------- | ---------- |
| Marca maggiormente rappresentata | Ford       |
| Vendite Ford                     | 93.996     |
| Quota Ford                       | 17,14%     |
| Prezzo mediano Ford              | 13.500 USD |
| Vendite delle prime 15 marche    | 457.547    |
| Quota delle prime 15 marche      | 83,42%     |

### Confronto dei prezzi mediani per marca

Per ogni marca lo script verifica che il numero di vendite raggiunga la soglia `MINIMO_VENDITE`.

Le marche che soddisfano il criterio vengono ordinate per prezzo mediano decrescente.

| Controllo                    | Risultato |
| ---------------------------- | --------: |
| Marche complessive           |        66 |
| Soglia minima di vendite     |       100 |
| Marche ammesse al confronto  |        43 |
| Marche escluse dal confronto |        23 |

| Marca      | Vendite | Prezzo mediano (USD) |
| ---------- | ------: | -------------------: |
| Bentley    |     116 |               62.250 |
| Maserati   |     136 |               44.550 |
| Porsche    |   1.402 |               41.000 |
| Land Rover |   1.864 |               32.000 |
| RAM        |   4.574 |               24.400 |

Le esclusioni non comportano la rimozione delle rispettive vendite dal dataset filtrato.

### Analisi delle coppie marca-modello

La frequenza di ciascuna coppia viene calcolata considerando soltanto le vendite con entrambe le informazioni disponibili.

```text
Quota modello = vendite della coppia marca-modello
                / vendite con coppia completa × 100
```

Il denominatore utilizzato è 548.400.

| Marca e modello | Vendite | Quota (%) | Prezzo mediano (USD) |
| --------------- | ------: | --------: | -------------------: |
| Nissan Altima   |  19.349 |      3,53 |               12.100 |
| Ford F-150      |  14.479 |      2,64 |               19.000 |
| Ford Fusion     |  12.945 |      2,36 |               12.700 |
| Toyota Camry    |  12.549 |      2,29 |               12.700 |
| Ford Escape     |  11.893 |      2,17 |               14.900 |

Lo script riporta nel terminale i risultati relativi alle prime 15 coppie marca-modello.

### Grafici prodotti

| File                                     | Contenuto                                                        |
| ---------------------------------------- | ---------------------------------------------------------------- |
| `risultati/marche_piu_vendute.png`       | Le 15 marche maggiormente rappresentate                          |
| `risultati/prezzo_mediano_per_marca.png` | Le 15 marche con prezzo mediano più elevato e almeno 100 vendite |
| `risultati/modelli_piu_venduti.png`      | Le 15 coppie marca-modello maggiormente rappresentate            |

Tutti i grafici vengono creati attraverso la funzione `crea_grafico()`.

La funzione utilizza diagrammi a barre orizzontali per migliorare la leggibilità delle denominazioni.

Le categorie sono ordinate per valore decrescente. La prima categoria viene evidenziata con un colore più scuro e ogni barra riporta il rispettivo valore numerico.

I grafici vengono salvati con una risoluzione di 200 DPI.

Non sono state introdotte nuove dipendenze esterne e il dataset filtrato non viene modificato.

### Limiti e sviluppi successivi

La normalizzazione adottata riduce le categorie ridondanti dovute a differenze di scrittura, ma non garantisce la completa uniformità semantica delle denominazioni.

La presenza di 66 marche e 893 coppie marca-modello richiede una valutazione delle tecniche di codifica delle variabili categoriche prima del loro utilizzo nei modelli predittivi.

Le eventuali operazioni di raggruppamento delle categorie rare e di codifica saranno definite durante la preparazione delle feature.

Le trasformazioni che richiedono l’apprendimento delle categorie dovranno essere effettuate utilizzando soltanto i dati di addestramento.

## 5.3. Analisi delle tipologie di carrozzeria

Lo script `analisi/analisi_carrozzerie.py` analizza la variabile categorica `body` del dataset filtrato.

L’analisi comprende la normalizzazione delle denominazioni, il controllo dei valori mancanti, il calcolo delle statistiche descrittive, la rappresentazione delle distribuzioni mediante boxplot e l’individuazione degli outlier.

### Esecuzione dello script

Dalla cartella principale del progetto, eseguire:

```powershell
.\.venv\Scripts\python.exe .\analisi\analisi_carrozzerie.py
```

### Parametri dell’analisi

| Parametro                  | Valore | Funzione                                                        |
| -------------------------- | -----: | --------------------------------------------------------------- |
| `NUMERO_CATEGORIE`         |     15 | Numero massimo di categorie rappresentate nei diagrammi a barre |
| `NUMERO_CATEGORIE_BOXPLOT` |     10 | Numero massimo di categorie rappresentate nel boxplot           |
| `MINIMO_VENDITE`           |    100 | Soglia minima per il confronto dei prezzi mediani               |

Questi parametri rappresentano scelte esplorative finalizzate a mantenere leggibili i grafici e limitare i confronti basati su gruppi scarsamente rappresentati.

### Normalizzazione delle denominazioni

La funzione `normalizza_nome()` uniforma le categorie attraverso:

- eliminazione degli spazi esterni;
- eliminazione degli spazi interni ripetuti;
- conversione delle lettere in minuscolo.

Ad esempio, `SUV` e `suv` vengono ricondotti alla categoria `suv`.

| Controllo                            | Risultato |
| ------------------------------------ | --------: |
| Categorie originali                  |        86 |
| Categorie normalizzate               |        45 |
| Categorie con più forme di scrittura |        41 |
| Riduzione delle categorie            |    47,67% |

La normalizzazione non comprende accorpamenti semantici delle categorie.

Ad esempio, `regular cab` e `regular-cab` rimangono categorie distinte.

Anche le denominazioni specifiche come `g sedan`, `g coupe` e `cts wagon` rimangono separate dalle categorie generiche.

Lo script stampa l’elenco completo delle 45 categorie normalizzate per consentire la verifica delle denominazioni.

### Strutture dati utilizzate

Lo script utilizza:

- `csv.DictReader` per leggere il dataset;
- `Counter` per calcolare le frequenze;
- `defaultdict(list)` per raggruppare i prezzi;
- `defaultdict(set)` per conservare le denominazioni originali;
- `statistics.mean()` per calcolare la media;
- `statistics.median()` per calcolare la mediana;
- `statistics.quantiles()` per calcolare i quartili;
- Matplotlib per produrre i grafici.

### Controllo dei valori mancanti

| Controllo                      | Risultato |
| ------------------------------ | --------: |
| Vendite complessive            |   558.799 |
| Carrozzeria disponibile        |   545.604 |
| Carrozzeria mancante           |    13.195 |
| Percentuale di valori mancanti |     2,36% |

Lo script utilizza istruzioni `assert` per verificare la completezza dei conteggi.

```text
545604 + 13195 = 558799
```

Viene inoltre verificata la corrispondenza tra la frequenza di ciascuna categoria e il numero di prezzi associati al gruppo.

### Calcolo delle statistiche descrittive

La funzione `calcola_statistiche()` restituisce per ciascuna categoria:

- numero di vendite;
- prezzo minimo;
- prezzo massimo;
- prezzo medio;
- prezzo mediano;
- primo quartile;
- terzo quartile;
- scarto interquartile.

I quartili vengono calcolati mediante:

```python
# Calcola i quartili con il metodo inclusivo.
q1, q2, q3 = quantiles(
    prezzi,
    n=4,
    method="inclusive"
)
```

Il metodo è coerente con quello utilizzato durante l’analisi generale dei prezzi.

Per le categorie con una sola osservazione, tutti i quartili coincidono con il prezzo dell’unica vendita.

Lo scarto interquartile viene calcolato come:

```text
IQR = Q3 - Q1
```

### Risultati delle frequenze

| Risultato                        |  Valore |
| -------------------------------- | ------: |
| Vendite della categoria Sedan    | 241.332 |
| Vendite della categoria SUV      | 143.844 |
| Vendite complessive Sedan e SUV  | 385.176 |
| Quota complessiva Sedan e SUV    |  70,60% |
| Vendite delle prime 15 categorie | 537.433 |
| Quota delle prime 15 categorie   |  98,50% |

Le percentuali sono calcolate rispetto alle 545.604 vendite con carrozzeria disponibile.

### Confronto dei prezzi mediani

| Controllo                       | Risultato |
| ------------------------------- | --------: |
| Categorie normalizzate          |        45 |
| Soglia minima di vendite        |       100 |
| Categorie ammesse al confronto  |        28 |
| Categorie escluse dal confronto |        17 |

Le categorie ammesse vengono ordinate per prezzo mediano decrescente.

Le prime cinque categorie sono:

| Carrozzeria   | Vendite | Prezzo mediano (USD) |
| ------------- | ------: | -------------------: |
| Mega Cab      |     111 |               28.600 |
| CrewMax Cab   |     565 |               26.400 |
| G Convertible |     323 |               25.800 |
| Double Cab    |   1.601 |               24.100 |
| SuperCrew     |   9.033 |               23.300 |

La soglia minima non modifica il dataset e non comporta l’eliminazione delle vendite.

### Preparazione del boxplot

Per costruire il boxplot vengono selezionate le dieci categorie con il maggior numero di osservazioni.

Le categorie selezionate vengono successivamente ordinate per prezzo mediano decrescente.

Per ciascuna categoria viene utilizzato l’intero insieme dei prezzi osservati, senza effettuare campionamenti.

| Carrozzeria | Media (USD) | Mediana (USD) | Q1 (USD) | Q3 (USD) | IQR (USD) |
| ----------- | ----------: | ------------: | -------: | -------: | --------: |
| SuperCrew   |   22.098,39 |        23.300 |   15.700 |   27.900 |    12.200 |
| Crew Cab    |   21.649,05 |        21.200 |   13.400 |   28.300 |    14.900 |
| G Sedan     |   19.943,21 |        20.000 |   18.100 |   21.800 |     3.700 |
| SUV         |   16.115,92 |        15.100 |    8.100 |   22.000 |    13.900 |
| Convertible |   17.840,46 |        13.900 |    6.600 |   23.750 |    17.150 |
| Coupe       |   15.927,82 |        13.700 |    5.400 |   21.400 |    16.000 |
| Minivan     |   11.568,81 |        11.400 |    5.200 |   17.500 |    12.300 |
| Sedan       |   11.716,56 |        11.000 |    6.600 |   14.600 |     8.000 |
| Hatchback   |   10.045,73 |         9.900 |    6.700 |   12.600 |     5.900 |
| Wagon       |   10.124,68 |         8.800 |    3.700 |   14.300 |    10.600 |

Le etichette del grafico riportano anche il numero di osservazioni di ciascuna categoria.

### Individuazione degli outlier

Gli outlier vengono individuati separatamente per ciascuna delle dieci categorie selezionate per il boxplot.

Lo script applica la regola di Tukey:

```text
Limite inferiore = Q1 - 1,5 × IQR

Limite superiore = Q3 + 1,5 × IQR
```

Vengono conteggiati tutti i prezzi inferiori al limite inferiore oppure superiori al limite superiore.

| Carrozzeria | Vendite | Outlier | Quota (%) |
| ----------- | ------: | ------: | --------: |
| SuperCrew   |   9.033 |      76 |      0,84 |
| Crew Cab    |  16.394 |      53 |      0,32 |
| G Sedan     |   7.417 |      22 |      0,30 |
| SUV         | 143.844 |   2.319 |      1,61 |
| Convertible |  10.476 |     488 |      4,66 |
| Coupe       |  17.752 |     715 |      4,03 |
| Minivan     |  25.529 |       5 |      0,02 |
| Sedan       | 241.332 |  10.769 |      4,46 |
| Hatchback   |  26.237 |     686 |      2,61 |
| Wagon       |  16.128 |     182 |      1,13 |

Il boxplot viene generato utilizzando `ax.boxplot()` con i seguenti parametri:

| Parametro      | Valore         | Funzione                                     |
| -------------- | -------------- | -------------------------------------------- |
| `orientation`  | `"horizontal"` | Rappresentazione orizzontale                 |
| `patch_artist` | `True`         | Colorazione delle scatole                    |
| `showfliers`   | `False`        | Nasconde gli outlier nel grafico             |
| `whis`         | `1.5`          | Definisce i baffi secondo la regola di Tukey |

Gli outlier vengono nascosti esclusivamente nella rappresentazione grafica per migliorare la leggibilità delle distribuzioni.

Tutte le osservazioni rimangono incluse nel calcolo delle statistiche.

### Analisi dei valori mancanti

Durante la lettura del dataset, i prezzi vengono conservati separatamente in base alla disponibilità della carrozzeria.

| Gruppo                   | Vendite | Prezzo mediano (USD) |
| ------------------------ | ------: | -------------------: |
| Carrozzeria disponibile  | 545.604 |               12.250 |
| Carrozzeria mancante     |  13.195 |                5.500 |
| Differenza delle mediane |         |                6.750 |

La differenza percentuale rispetto al prezzo mediano delle vendite con carrozzeria disponibile è calcolata come:

```text
(12250 - 5500) / 12250 × 100 = 55,10%
```

L’analisi viene effettuata senza imputare i valori mancanti della carrozzeria.

### Grafici prodotti

| File                                           | Contenuto                                                           |
| ---------------------------------------------- | ------------------------------------------------------------------- |
| `risultati/carrozzerie_piu_vendute.png`        | Le 15 categorie di carrozzeria più frequenti                        |
| `risultati/prezzo_mediano_per_carrozzeria.png` | Le 15 categorie con prezzo mediano più elevato e almeno 100 vendite |
| `risultati/boxplot_prezzi_carrozzerie.png`     | Distribuzione dei prezzi nelle dieci categorie più frequenti        |

I primi due grafici vengono generati mediante la funzione `crea_grafico_barre()`.

Tutti i grafici vengono salvati con una risoluzione di 200 DPI.

Non sono state introdotte nuove dipendenze esterne e il dataset filtrato non viene modificato.

### Limiti e sviluppi successivi

La normalizzazione testuale non garantisce che tutte le categorie rappresentino tipologie di carrozzeria reciprocamente distinte.

Durante la preparazione delle feature verrà valutata la possibilità di costruire una variabile aggiuntiva denominata `body_group`, che raggruppi le denominazioni semanticamente simili.

Gli eventuali accorpamenti dovranno essere definiti e documentati prima dell’addestramento dei modelli predittivi.

Verrà inoltre valutata l’utilità predittiva dell’informazione relativa alla presenza o all’assenza della carrozzeria.

## 5.4. Analisi del tipo di trasmissione

Lo script `analisi/analisi_trasmissione.py` analizza la variabile categorica `transmission` del dataset filtrato.

L’analisi comprende la normalizzazione delle denominazioni, il controllo dei valori mancanti, il calcolo delle statistiche descrittive dei prezzi e il confronto dei tipi di cambio per anno del modello.

### Esecuzione dello script

Dalla cartella principale del progetto, eseguire:

```powershell
.\.venv\Scripts\python.exe .\analisi\analisi_trasmissione.py
```

### Parametri dell’analisi

| Parametro             | Valore | Funzione                                                                             |
| --------------------- | -----: | ------------------------------------------------------------------------------------ |
| `MINIMO_VENDITE_ANNO` |    100 | Numero minimo di vendite richiesto per ciascun tipo di cambio nel confronto per anno |

La soglia rappresenta una scelta esplorativa adottata per limitare i confronti basati su gruppi scarsamente rappresentati.

Non comporta l’eliminazione di vendite dal dataset filtrato.

### Normalizzazione delle denominazioni

La funzione `normalizza_nome()` uniforma le denominazioni attraverso la rimozione degli spazi esterni e interni ripetuti e la conversione in minuscolo.

| Controllo              | Risultato |
| ---------------------- | --------: |
| Categorie originali    |         2 |
| Categorie normalizzate |         2 |
| Categorie inattese     |         0 |

Le uniche denominazioni disponibili sono `automatic` e `manual`.

Le celle vuote vengono rappresentate internamente mediante la categoria `mancante`, senza modificare il CSV originale.

### Strutture dati utilizzate

Lo script utilizza:

- `csv.DictReader` per leggere il dataset;
- `Counter` per calcolare le frequenze;
- `defaultdict(list)` per raggruppare i prezzi;
- `defaultdict(set)` per conservare le denominazioni originali;
- `statistics.mean()` per calcolare la media;
- `statistics.median()` per calcolare la mediana;
- `statistics.quantiles()` per calcolare i quartili;
- Matplotlib per produrre i grafici.

### Controlli di coerenza

Lo script utilizza istruzioni `assert` per verificare:

- la corrispondenza tra le frequenze delle categorie
  e il numero complessivo di vendite;
- la completezza dei gruppi con dato disponibile
  e mancante;
- la corrispondenza tra il numero di osservazioni
  e i prezzi raggruppati per categoria.

| Controllo                      | Risultato |
| ------------------------------ | --------: |
| Vendite complessive            |   558.799 |
| Trasmissione disponibile       |   493.448 |
| Trasmissione mancante          |    65.351 |
| Percentuale di valori mancanti |    11,69% |

Il controllo complessivo restituisce:

```text
493448 + 65351 = 558799
```

### Distribuzione delle trasmissioni

| Trasmissione | Vendite | Quota sul totale (%) |
| ------------ | ------: | -------------------: |
| Automatico   | 475.904 |                85,17 |
| Manuale      |  17.544 |                 3,14 |
| Mancante     |  65.351 |                11,69 |

Lo script calcola anche le percentuali rispetto alle sole vendite con trasmissione disponibile.

```text
Quota automatico = 475904 / 493448 × 100 = 96,44%

Quota manuale = 17544 / 493448 × 100 = 3,56%
```

### Statistiche descrittive dei prezzi

La funzione `calcola_statistiche()` restituisce per ciascuna categoria il numero di vendite, la media, la mediana, il minimo, il massimo, il primo quartile, il terzo quartile e lo scarto interquartile.

I quartili vengono calcolati mediante `statistics.quantiles()` con il metodo inclusivo.

| Trasmissione | Media (USD) | Mediana (USD) | Q1 (USD) | Q3 (USD) | IQR (USD) |
| ------------ | ----------: | ------------: | -------: | -------: | --------: |
| Automatico   |   13.540,41 |        12.100 |    6.900 |   18.000 |    11.100 |
| Manuale      |   11.211,45 |         8.600 |    3.800 |   15.500 |    11.700 |
| Mancante     |   14.772,30 |        13.500 |    8.000 |   19.800 |    11.800 |

La differenza tra le mediane delle trasmissioni automatiche e manuali è calcolata come:

```text
Differenza = 12100 - 8600 = 3500 USD

Differenza percentuale = 3500 / 8600 × 100 = 40,70%
```

### Confronto per anno del modello

Durante la lettura del dataset, i prezzi delle vendite con cambio automatico e manuale vengono raggruppati mediante una tupla contenente l’anno del modello e il tipo di trasmissione.

```python
# Identifica il gruppo attraverso anno e trasmissione.
coppia = (anno, trasmissione)

# Conserva il prezzo nella lista del gruppo.
prezzi_per_anno[coppia].append(prezzo)
```

Per ciascun anno vengono recuperate separatamente le liste dei prezzi delle auto automatiche e manuali.

Gli anni vengono inclusi soltanto se entrambi i gruppi contengono almeno 100 vendite.

Per ogni anno confrontabile vengono calcolati:

- numero di vendite automatiche;
- numero di vendite manuali;
- prezzo mediano delle auto automatiche;
- prezzo mediano delle auto manuali;
- differenza tra le mediane.

La differenza è definita come:

```text
Differenza = mediana automatico - mediana manuale
```

Un valore positivo indica un prezzo mediano superiore per le auto automatiche, mentre un valore negativo indica un prezzo mediano superiore per le auto manuali.

| Controllo                             | Risultato |
| ------------------------------------- | --------: |
| Anni complessivi                      |        34 |
| Anni confrontabili                    |        19 |
| Anni esclusi dal confronto            |        15 |
| Primo anno confrontabile              |      1997 |
| Ultimo anno confrontabile             |      2015 |
| Anni con mediana automatico superiore |         6 |
| Anni con mediana manuale superiore    |        11 |
| Anni con mediane uguali               |         2 |

Lo script riporta nel terminale i risultati completi relativi ai 19 anni confrontabili.

La tesina presenta la tabella completa e l’interpretazione delle differenze osservate.

### Analisi dei valori mancanti

Durante la lettura del CSV, i prezzi vengono conservati in due liste distinte in base alla disponibilità della trasmissione.

| Gruppo                   | Vendite | Prezzo mediano (USD) |
| ------------------------ | ------: | -------------------: |
| Trasmissione disponibile | 493.448 |               12.000 |
| Trasmissione mancante    |  65.351 |               13.500 |

Il prezzo mediano delle vendite con trasmissione mancante supera di 1.500 USD quello delle vendite con trasmissione disponibile.

```text
Variazione percentuale = (13500 - 12000)
                         / 12000 × 100

Variazione percentuale = +12,50%
```

Nel terminale lo script esprime la differenza utilizzando l’ordine opposto, sottraendo la mediana delle vendite con dato mancante da quella delle vendite con dato disponibile.

Per questo motivo restituisce una differenza di -1.500 USD e una variazione del -12,50%, mantenendo come denominatore 12.000 USD. Invertendo il segno del confronto con lo stesso denominatore, il gruppo con dato mancante presenta una mediana superiore del 12,50%.

L’analisi viene effettuata senza imputare i valori mancanti.

### Grafici prodotti

| File                                         | Contenuto                                                                 |
| -------------------------------------------- | ------------------------------------------------------------------------- |
| `risultati/distribuzione_trasmissione.png`   | Distribuzione delle vendite per trasmissione, inclusi i valori mancanti   |
| `risultati/boxplot_prezzi_trasmissione.png`  | Confronto delle distribuzioni dei prezzi per trasmissione                 |
| `risultati/prezzo_trasmissione_per_anno.png` | Confronto dei prezzi mediani di automatico e manuale per anno del modello |

Il primo grafico utilizza un diagramma a barre e riporta il numero di vendite e la quota percentuale di ciascuna categoria.

Il secondo grafico utilizza boxplot orizzontali, ordinati per prezzo mediano decrescente.

I boxplot vengono generati con `whis=1.5` e `showfliers=False`.

Gli outlier non vengono visualizzati per migliorare la leggibilità, ma rimangono inclusi nel calcolo delle statistiche.

Il terzo grafico utilizza un diagramma a dispersione con colori e simboli differenti per i due tipi di cambio.

I punti non vengono collegati da linee, poiché rappresentano anni dei modelli e non date di vendita.

Tutti i grafici vengono salvati con una risoluzione di 200 DPI.

Non sono state introdotte nuove dipendenze esterne e il dataset filtrato non viene modificato.

### Limiti e sviluppi successivi

La distribuzione delle trasmissioni presenta un forte squilibrio tra cambio automatico e manuale.

Durante la regressione verrà valutata l’utilità predittiva della trasmissione e la qualità delle previsioni nelle differenti categorie.

Verrà inoltre considerata una categoria specifica per i valori mancanti.

Il confronto per anno del modello rappresenta un approfondimento descrittivo, ma non consente di isolare l’effetto causale della trasmissione sul prezzo di vendita.

## 5.5. Analisi geografica delle vendite

Lo script `analisi/analisi_geografica.py` analizza la variabile categorica `state` del dataset filtrato.

L’analisi comprende il controllo dei codici geografici, il calcolo delle frequenze, il confronto delle distribuzioni dei prezzi e l’analisi delle caratteristiche dei veicoli nelle diverse aree geografiche.

### Esecuzione dello script

Dalla cartella principale del progetto, eseguire:

```powershell
.\.venv\Scripts\python.exe .\analisi\analisi_geografica.py
```

### Parametri dell’analisi

| Parametro              | Valore | Funzione                                                    |
| ---------------------- | -----: | ----------------------------------------------------------- |
| `NUMERO_STATI`         |     15 | Numero massimo di stati rappresentati nei diagrammi a barre |
| `NUMERO_STATI_BOXPLOT` |     10 | Numero massimo di stati rappresentati nel boxplot           |
| `MINIMO_VENDITE`       |    100 | Soglia minima per il confronto dei prezzi mediani           |

Questi parametri rappresentano scelte esplorative coerenti con le precedenti analisi categoriche.

### Normalizzazione dei codici geografici

La funzione `normalizza_stato()` elimina gli spazi superflui e converte i codici in minuscolo.

Il dizionario `NOMI_STATI` associa i codici postali dei 50 stati americani e del Distretto di Columbia ai rispettivi nomi estesi.

La funzione `nome_stato()` restituisce il nome esteso quando il codice appartiene al dizionario.

Per i codici non riconosciuti restituisce invece il codice stesso in maiuscolo.

### Strutture dati utilizzate

Lo script utilizza:

- `csv.DictReader` per leggere il dataset;
- `Counter` per calcolare le frequenze dei codici;
- `defaultdict(list)` per raggruppare prezzi,
  anni e letture del contachilometri;
- `defaultdict(set)` per conservare le denominazioni originali;
- `statistics.mean()` per calcolare la media;
- `statistics.median()` per calcolare la mediana;
- `statistics.quantiles()` per calcolare i quartili;
- Matplotlib per produrre i grafici.

### Controlli di qualità e completezza

| Controllo                              | Risultato |
| -------------------------------------- | --------: |
| Vendite complessive                    |   558.799 |
| Codice disponibile                     |   558.799 |
| Codice mancante                        |         0 |
| Codici originali distinti              |        38 |
| Codici normalizzati distinti           |        38 |
| Codici riconosciuti dal dizionario USA |        33 |
| Vendite con codice riconosciuto        |   550.398 |
| Vendite con codice non riconosciuto    |     8.401 |
| Codici con più forme di scrittura      |         0 |

Lo script utilizza istruzioni `assert` per verificare la completezza dei conteggi e la corrispondenza tra le frequenze e i prezzi associati ai gruppi.

```text
550398 + 8401 = 558799
```

### Identificazione dei codici non riconosciuti

| Codice | Denominazione geografica | Vendite |
| ------ | ------------------------ | ------: |
| `on`   | Ontario                  |   3.442 |
| `pr`   | Porto Rico               |   2.725 |
| `qc`   | Québec                   |   1.245 |
| `ab`   | Alberta                  |     928 |
| `ns`   | Nuova Scozia             |      61 |

I codici non riconosciuti dal dizionario iniziale sono compatibili con le denominazioni standard di province canadesi e di Porto Rico.

Non vengono eliminati dal dataset.

Lo script comprende questi codici nelle statistiche generali riportate nel terminale, mentre i grafici considerano soltanto gli stati riconosciuti dal dizionario.

### Statistiche descrittive per area geografica

Per ciascun codice geografico disponibile la funzione `calcola_statistiche()` restituisce:

- numero di vendite;
- prezzo minimo e massimo;
- prezzo medio;
- prezzo mediano;
- primo quartile;
- terzo quartile;
- scarto interquartile.

I quartili vengono calcolati mediante `statistics.quantiles()` utilizzando il metodo inclusivo.

Le quote riportate nella tabella generale sono calcolate rispetto a tutte le vendite con codice geografico disponibile.

Il denominatore è pari a 558.799.

### Distribuzione delle vendite negli stati USA

Gli stati riconosciuti vengono ordinati per numero di vendite decrescente.

| Risultato                        |  Valore |
| -------------------------------- | ------: |
| Stati rappresentati              |      33 |
| Vendite negli stati USA          | 550.398 |
| Stato maggiormente rappresentato | Florida |
| Vendite Florida                  |  82.945 |
| Vendite California               |  73.148 |
| Vendite dei primi 15 stati       | 473.631 |
| Quota dei primi 15 stati         |  86,05% |

La quota dei primi 15 stati è calcolata rispetto alle sole vendite associate ai codici riconosciuti dal dizionario.

```text
473631 / 550398 × 100 = 86,05%
```

### Confronto dei prezzi mediani

Per essere incluso nel confronto, uno stato deve presentare almeno 100 vendite.

| Controllo              |   Risultato |
| ---------------------- | ----------: |
| Stati USA riconosciuti |          33 |
| Stati ammessi          |          31 |
| Stati esclusi          |           2 |
| Soglia minima          | 100 vendite |

Gli stati esclusi sono Oklahoma, con 72 vendite, e Alabama, con 26 vendite.

Le esclusioni non comportano la rimozione delle rispettive vendite dal dataset.

| Stato        | Vendite | Prezzo mediano (USD) |
| ------------ | ------: | -------------------: |
| Tennessee    |  20.895 |               16.000 |
| Colorado     |   7.775 |               14.500 |
| Pennsylvania |  53.907 |               14.200 |
| Michigan     |  15.511 |               13.900 |
| Illinois     |  23.478 |               13.900 |

Lo script riporta anche i cinque stati con prezzo mediano inferiore tra quelli che soddisfano la soglia.

### Confronto delle caratteristiche dei veicoli

Durante la lettura del dataset vengono raggruppati separatamente i prezzi, gli anni dei modelli e le letture del contachilometri per ciascun codice.

Per i 15 stati maggiormente rappresentati vengono calcolati:

- numero complessivo di vendite;
- anno mediano del modello;
- numero di letture del contachilometri disponibili;
- lettura mediana del contachilometri;
- prezzo mediano di vendita.

La funzione `mediana_o_mancante()` restituisce la mediana quando sono presenti osservazioni, oppure `None` quando il gruppo è vuoto.

Le letture mancanti del contachilometri non vengono sostituite mediante imputazione.

| Stato          | Vendite | Odometer disponibili | Anno mediano | Odometer mediano | Prezzo mediano (USD) |
| -------------- | ------: | -------------------: | -----------: | ---------------: | -------------------: |
| Florida        |  82.945 |               82.936 |         2012 |           45.925 |               12.500 |
| California     |  73.148 |               73.133 |         2012 |           53.435 |               12.200 |
| Pennsylvania   |  53.907 |               53.903 |         2012 |           40.658 |               14.200 |
| Texas          |  45.913 |               45.912 |         2011 |           59.942 |               11.700 |
| Georgia        |  34.750 |               34.747 |         2011 |           60.140 |               11.400 |
| New Jersey     |  27.784 |               27.782 |         2012 |           44.707 |               12.200 |
| Illinois       |  23.478 |               23.468 |         2012 |         34.824,5 |               13.900 |
| North Carolina |  21.845 |               21.844 |         2008 |           99.036 |                7.300 |
| Ohio           |  21.575 |               21.567 |         2012 |           48.559 |               12.500 |
| Tennessee      |  20.895 |               20.895 |         2012 |           37.754 |               16.000 |
| Missouri       |  16.013 |               16.011 |         2012 |           42.313 |               13.200 |
| Michigan       |  15.511 |               15.510 |         2012 |         51.181,5 |               13.900 |
| Nevada         |  12.685 |               12.683 |         2012 |           48.264 |               13.500 |
| Virginia       |  12.025 |               12.023 |         2008 |           96.996 |                6.800 |
| Maryland       |  11.157 |               11.155 |         2007 |           98.416 |                5.900 |

### Preparazione del boxplot geografico

Per costruire il boxplot vengono selezionati i dieci stati con il maggior numero di vendite.

Gli stati selezionati vengono successivamente ordinati per prezzo mediano decrescente.

Per ciascuno stato vengono utilizzati tutti i prezzi osservati, senza campionamento.

Il boxplot viene generato utilizzando `ax.boxplot()` con i seguenti parametri:

| Parametro      | Valore         | Funzione                                     |
| -------------- | -------------- | -------------------------------------------- |
| `orientation`  | `"horizontal"` | Rappresentazione orizzontale                 |
| `patch_artist` | `True`         | Colorazione delle scatole                    |
| `showfliers`   | `False`        | Nasconde gli outlier nel grafico             |
| `whis`         | `1.5`          | Definisce i baffi secondo la regola di Tukey |

Gli outlier non vengono visualizzati per migliorare la leggibilità del grafico, ma rimangono inclusi nelle statistiche.

### Grafici prodotti

| File                                     | Contenuto                                                  |
| ---------------------------------------- | ---------------------------------------------------------- |
| `risultati/vendite_per_stato.png`        | I 15 stati americani con più vendite                       |
| `risultati/prezzo_mediano_per_stato.png` | Stati con prezzo mediano più elevato e almeno 100 vendite  |
| `risultati/boxplot_prezzi_per_stato.png` | Distribuzione dei prezzi nei dieci stati più rappresentati |

I primi due grafici vengono realizzati mediante la funzione `crea_grafico_barre()`.

Tutti i grafici vengono salvati con una risoluzione di 200 DPI.

Non sono state introdotte nuove dipendenze esterne e il dataset filtrato non viene modificato.

### Limiti e sviluppi successivi

Il dataset comprende anche codici geografici riconducibili al Canada e a Porto Rico.

Il dizionario iniziale è limitato ai 50 stati americani e al Distretto di Columbia.

Una rappresentazione geografica completa richiederà quindi l’estensione delle denominazioni e una fonte cartografica adeguata.

Le differenze nei prezzi tra stati possono dipendere anche dalla composizione dei gruppi in termini di anno, percorrenza, marca, modello e stato di conservazione.

Durante la regressione verrà valutato il contributo predittivo della localizzazione congiuntamente alle altre caratteristiche.

## 5.6. Rappresentazione mediante mappe tematiche

Lo script `analisi/mappe_geografiche.py` realizza due mappe coropletiche relative alla distribuzione geografica delle vendite e dei prezzi mediani delle auto usate negli Stati Uniti.

### Fonte cartografica

I confini geografici provengono dai Cartographic Boundary Files del 2024 dello United States Census Bureau.

| Caratteristica       | Valore                      |
| -------------------- | --------------------------- |
| Fonte                | United States Census Bureau |
| Anno dei confini     | 2024                        |
| Scala cartografica   | 1:20.000.000                |
| Formato              | Shapefile                   |
| Archivio             | `cb_2024_us_state_20m.zip`  |
| Campo identificativo | `STUSPS`                    |

Indirizzo per il download:

https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_state_20m.zip

I dati geografici vengono conservati nella cartella `dati/geografia/`.

### Installazione della dipendenza cartografica

Per leggere i file in formato Shapefile viene utilizzata la libreria PyShp, importata in Python attraverso il modulo `shapefile`.

La dipendenza è inclusa in `requirements.txt` e viene installata nell’ambiente virtuale insieme alle altre librerie.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Scaricamento dei dati geografici

Dalla cartella principale del progetto, eseguire:

```powershell
# Crea la cartella dei dati geografici.
New-Item -ItemType Directory -Force -Path .\dati\geografia

# Scarica l'archivio geografico ufficiale.
Invoke-WebRequest -Uri "https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_state_20m.zip" -OutFile ".\dati\geografia\cb_2024_us_state_20m.zip"

# Estrae i file geografici.
Expand-Archive -Path ".\dati\geografia\cb_2024_us_state_20m.zip" -DestinationPath ".\dati\geografia" -Force
```

### Esecuzione dello script

```powershell
.\.venv\Scripts\python.exe .\analisi\mappe_geografiche.py
```

### Parametri dell’analisi

| Parametro              | Valore    | Funzione                                                             |
| ---------------------- | --------- | -------------------------------------------------------------------- |
| `MINIMO_VENDITE`       | 100       | Soglia minima per rappresentare il prezzo mediano                    |
| `CODICI_USA`           | 51 codici | Identifica i 50 stati americani e il Distretto di Columbia           |
| `COLORE_SENZA_DATI`    | `#E5E7EB` | Rappresenta le aree prive di osservazioni                            |
| `COLORE_INSUFFICIENTE` | `#D6B77A` | Rappresenta gli stati con meno di 100 vendite nella mappa dei prezzi |

### Librerie e strutture dati utilizzate

Lo script utilizza:

- `csv.DictReader` per leggere il dataset filtrato;
- `Counter` per calcolare le frequenze delle vendite;
- `defaultdict(list)` per raggruppare prezzi e geometrie;
- `statistics.median()` per calcolare i prezzi mediani;
- `shapefile.Reader()` per leggere i confini geografici;
- `matplotlib.patches.Polygon` per rappresentare i poligoni;
- `matplotlib.colors.Normalize` per normalizzare i valori;
- `ScalarMappable` per associare i valori ai colori;
- Matplotlib per creare e salvare le mappe.

### Lettura delle geometrie geografiche

La funzione `leggi_geometrie()` legge i record contenuti nello Shapefile.

Il campo `STUSPS` identifica il codice postale dello stato e permette di effettuare il collegamento con la variabile `state` del dataset delle vendite.

Ogni geometria può essere costituita da più parti, ad esempio in presenza di isole o territori separati.

Le parti vengono individuate utilizzando gli indici disponibili nell’attributo `shape.parts`.

I rispettivi punti geografici vengono conservati in un dizionario associato ai codici degli stati.

La funzione `disegna_stati()` costruisce i poligoni mediante Matplotlib e assegna a ciascuno il colore corrispondente al valore da rappresentare.

### Elaborazione dei dati delle vendite

Durante la lettura del dataset:

1. I codici geografici vengono convertiti in maiuscolo.
2. Vengono individuate le vendite associate ai codici USA.
3. Viene calcolata la frequenza di ciascuno stato.
4. I prezzi vengono raggruppati per stato.
5. Viene calcolato il prezzo mediano di ciascun gruppo.
6. Vengono conteggiate separatamente le aree non rappresentate.

Lo script non modifica il dataset filtrato.

### Controlli di coerenza

| Controllo                                         | Risultato |
| ------------------------------------------------- | --------: |
| Vendite complessive                               |   558.799 |
| Vendite rappresentate nella mappa delle frequenze |   550.398 |
| Vendite escluse per area geografica               |     8.401 |
| Percentuale rappresentata                         |    98,50% |
| Geometrie geografiche disponibili                 |        51 |
| Stati con almeno una vendita                      |        33 |
| Aree senza vendite, incluso DC                    |        18 |
| Stati con almeno 100 vendite                      |        31 |
| Stati con meno di 100 vendite                     |         2 |

La percentuale rappresentata viene calcolata come:

```text
550398 / 558799 × 100 = 98,50%
```

Lo script verifica inoltre che:

- la somma delle vendite rappresentate e non rappresentate
  coincida con il numero complessivo di vendite;
- tutti gli stati presenti nel dataset dispongano
  della corrispondente geometria geografica.

### Aree geografiche non rappresentate

| Codice | Area geografica | Vendite |
| ------ | --------------- | ------: |
| ON     | Ontario         |   3.442 |
| PR     | Porto Rico      |   2.725 |
| QC     | Québec          |   1.245 |
| AB     | Alberta         |     928 |
| NS     | Nuova Scozia    |      61 |
| Totale |                 |   8.401 |

Queste vendite rimangono nel dataset, ma non vengono rappresentate nelle mappe.

### Aree senza osservazioni

I codici USA privi di vendite sono:

```text
AK, AR, CT, DC, DE, IA, ID, KS, KY,
ME, MT, ND, NH, RI, SD, VT, WV, WY
```

Tali aree vengono rappresentate in grigio.

### Stati con numerosità insufficiente

Nella mappa dei prezzi mediani gli stati con meno di 100 vendite vengono rappresentati mediante un colore separato.

| Stato    | Numero di vendite |
| -------- | ----------------: |
| Alabama  |                26 |
| Oklahoma |                72 |

La soglia viene applicata soltanto alla rappresentazione del prezzo mediano.

Entrambi gli stati rimangono rappresentati mediante la scala cromatica nella mappa delle frequenze.

### Costruzione delle scale cromatiche

La funzione `crea_mappa()` utilizza due differenti scale cromatiche.

| Mappa             | Scala                  | Minimo della scala | Massimo della scala |
| ----------------- | ---------------------- | -----------------: | ------------------: |
| Numero di vendite | `Blues_personalizzata` |                  0 |              82.945 |
| Prezzi mediani    | `Greens`               |              0 USD |          16.000 USD |

Per la mappa delle frequenze viene utilizzata una versione personalizzata della scala `Blues`, ottenuta escludendo le tonalità più vicine al bianco.

Questa scelta permette di distinguere gli stati con poche osservazioni dallo sfondo e dalle aree prive di dati, mantenendo una normalizzazione lineare dei valori.

La normalizzazione dei valori viene effettuata mediante `Normalize()`.

La corrispondenza tra colori e valori viene mostrata attraverso una barra cromatica orizzontale.

### Organizzazione delle mappe

Gli stati contigui vengono rappresentati nell’area principale della figura.

Alaska e Hawaii vengono rappresentate in due riquadri separati.

Le mappe comprendono:

- titolo descrittivo;
- confini geografici degli stati;
- scala cromatica;
- legenda delle aree prive di osservazioni;
- legenda delle aree con numerosità insufficiente,
  quando applicabile;
- indicazione delle fonti utilizzate.

### Grafici prodotti

| File                                     | Contenuto                                      |
| ---------------------------------------- | ---------------------------------------------- |
| `risultati/mappa_vendite_usa.png`        | Distribuzione geografica del numero di vendite |
| `risultati/mappa_prezzi_mediani_usa.png` | Distribuzione geografica dei prezzi mediani    |

Entrambe le mappe vengono salvate con una risoluzione di 200 DPI.

### Limiti della rappresentazione

La rappresentazione utilizza coordinate geografiche con una correzione approssimata delle proporzioni longitudinali e latitudinali.

Non viene utilizzata una proiezione cartografica equivalente.

I riquadri di Alaska e Hawaii non sono rappresentati alla stessa scala della mappa principale.

Alcune porzioni periferiche delle isole possono risultare escluse dai limiti grafici adottati.

La rappresentazione è destinata esclusivamente all’analisi esplorativa dei dati.

## 5.7. Analisi multivariata delle caratteristiche

Lo script `analisi/analisi_multivariata.py` analizza congiuntamente le variabili numeriche `year`, `odometer`, `condition_score` e `sellingprice`.

L’analisi utilizza diagrammi a dispersione, boxplot e heatmap dei prezzi mediani.

### Esecuzione dello script

Dalla cartella principale del progetto, eseguire:

```powershell
.\.venv\Scripts\python.exe .\analisi\analisi_multivariata.py
```

### Parametri dell’analisi

| Parametro                    |  Valore | Funzione                                                           |
| ---------------------------- | ------: | ------------------------------------------------------------------ |
| `DIMENSIONE_CAMPIONE`        |  20.000 | Numero massimo di osservazioni negli scatter plot                  |
| `RANDOM_STATE`               |      42 | Seme casuale per la riproducibilità                                |
| `MINIMO_VENDITE`             |     100 | Soglia minima di osservazioni nelle celle delle heatmap            |
| `LIMITE_PERCORRENZA_GRAFICO` | 300.000 | Limite esclusivamente grafico della percorrenza negli scatter plot |

Il campionamento viene utilizzato esclusivamente per i diagrammi a dispersione.

Le statistiche descrittive, i boxplot e le heatmap utilizzano tutte le osservazioni valide.

### Librerie e strutture dati utilizzate

Lo script utilizza:

- `csv.DictReader` per leggere il dataset;
- `defaultdict(list)` per raggruppare le osservazioni;
- `statistics.median()` per calcolare le mediane;
- NumPy per rappresentare le variabili numeriche,
  individuare le osservazioni valide, effettuare
  il campionamento e costruire le matrici;
- Matplotlib per produrre scatter plot, boxplot
  e heatmap.

Non sono state introdotte nuove dipendenze esterne.

### Preparazione delle variabili

La funzione `numero_o_nan()` converte i campi numerici in valori di tipo `float`.

Le celle vuote vengono rappresentate mediante `np.nan`.

La funzione `converti_condition()` applica la convenzione di normalizzazione già verificata durante l’analisi dello stato di conservazione.

Le quattro variabili vengono successivamente convertite in array NumPy.

Lo script verifica attraverso istruzioni `assert`:

- la corrispondenza tra le dimensioni degli array;
- la disponibilità degli anni e dei prezzi;
- la validità dei punteggi di conservazione;
- la presenza di anni compresi tra 1982 e 2015;
- l’assenza di letture negative del contachilometri.

### Disponibilità delle osservazioni

| Variabile         | Disponibili | Mancanti |
| ----------------- | ----------: | -------: |
| `year`            |     558.799 |        0 |
| `odometer`        |     558.705 |       94 |
| `condition_score` |     547.005 |   11.794 |
| `sellingprice`    |     558.799 |        0 |

| Controllo                                  | Risultato |
| ------------------------------------------ | --------: |
| Vendite complessive                        |   558.799 |
| Vendite con tutte le variabili disponibili |   546.976 |
| Vendite con almeno un valore mancante      |    11.823 |
| Percentuale di osservazioni complete       |    97,88% |

La selezione delle osservazioni valide viene effettuata mediante maschere booleane costruite utilizzando `np.isfinite()`.

Per ciascuna rappresentazione vengono selezionate soltanto le osservazioni che dispongono delle variabili richieste.

Non vengono effettuate imputazioni.

### Definizione delle fasce

Gli intervalli sono chiusi a sinistra e aperti a destra.

La funzione `individua_fascia()` determina l’intervallo al quale appartiene ciascun valore.

#### Fasce di percorrenza

| Fascia          | Limite inferiore incluso | Limite superiore escluso |
| --------------- | -----------------------: | -----------------------: |
| 0-24.999        |                        0 |                   25.000 |
| 25.000-49.999   |                   25.000 |                   50.000 |
| 50.000-99.999   |                   50.000 |                  100.000 |
| 100.000 e oltre |                  100.000 |                 Infinito |

#### Fasce dell’anno del modello

| Fascia         | Limite inferiore incluso | Limite superiore escluso |
| -------------- | -----------------------: | -----------------------: |
| Prima del 2000 |                        0 |                     2000 |
| 2000-2004      |                     2000 |                     2005 |
| 2005-2009      |                     2005 |                     2010 |
| 2010-2012      |                     2010 |                     2013 |
| 2013-2015      |                     2013 |                     2016 |

#### Fasce dello stato di conservazione

| Fascia  | Limite inferiore incluso | Limite superiore escluso |
| ------- | -----------------------: | -----------------------: |
| 1,0-1,9 |                        1 |                        2 |
| 2,0-2,9 |                        2 |                        3 |
| 3,0-3,9 |                        3 |                        4 |
| 4,0-5,0 |                        4 |                      5,1 |

Il limite superiore dell’ultima fascia è pari a 5,1 per comprendere anche il punteggio massimo pari a 5,0.

### Diagrammi a dispersione

La funzione `crea_scatter()` seleziona le osservazioni con entrambe le variabili disponibili.

Il campionamento viene effettuato mediante `np.random.default_rng()` e il metodo `choice()` senza reinserimento.

```python
# Inizializza il generatore casuale riproducibile.
generatore = np.random.default_rng(RANDOM_STATE)

# Seleziona un campione senza reinserimento.
indici = generatore.choice(
    numero_validi,
    size=numero_campione,
    replace=False
)
```

| Analisi                  | Osservazioni valide | Osservazioni rappresentate |
| ------------------------ | ------------------: | -------------------------: |
| Anno e percorrenza       |             558.705 |                     20.000 |
| Percorrenza e condizione |             546.976 |                     20.000 |

I punti sono rappresentati con dimensione ridotta e trasparenza pari a 0,15 per limitare la sovrapposizione grafica.

I valori estremi della percorrenza non vengono eliminati.

La presenza di letture del contachilometri particolarmente elevate, fino a 999.999, riduce la leggibilità dei diagrammi a dispersione.

Per migliorare la rappresentazione della distribuzione principale è stato introdotto un limite grafico della percorrenza pari a 300.000.

Le osservazioni esterne ai limiti grafici vengono conteggiate e riportate nella didascalia.

Il limite non comporta l'eliminazione delle osservazioni dal dataset e non modifica le statistiche descrittive.

### Verifica della leggibilità degli scatter plot

La limitazione grafica della percorrenza a 300.000 ha permesso di migliorare la leggibilità dei diagrammi a dispersione.

| Grafico                  | Campione | Punti visibili | Punti fuori dai limiti | Percentuale visibile |
| ------------------------ | -------: | -------------: | ---------------------: | -------------------: |
| Anno e percorrenza       |   20.000 |         19.981 |                     19 |              99,905% |
| Percorrenza e condizione |   20.000 |         19.971 |                     29 |              99,855% |

In entrambi i grafici rimane visibile oltre il 99,8% delle osservazioni del campione.

La limitazione degli assi riguarda esclusivamente la rappresentazione grafica.

Nessuna osservazione viene eliminata dal dataset o esclusa dal calcolo delle statistiche.

### Boxplot della condizione per anno

La funzione `crea_boxplot_condizione()` raggruppa i punteggi di conservazione nelle cinque fasce dell’anno del modello.

Vengono utilizzate tutte le 547.005 osservazioni con anno e condizione disponibili.

| Fascia di anno | Vendite |   Q1 | Mediana |   Q3 |
| -------------- | ------: | ---: | ------: | ---: |
| Prima del 2000 |   8.714 | 1,90 |    2,00 | 2,30 |
| 2000-2004      |  48.218 | 1,90 |    2,30 | 2,90 |
| 2005-2009      | 126.272 | 2,10 |    2,80 | 3,50 |
| 2010-2012      | 175.917 | 3,00 |    3,70 | 4,20 |
| 2013-2015      | 187.884 | 3,50 |    4,10 | 4,50 |

I quartili vengono calcolati mediante `np.percentile()`.

A differenza dei boxplot dei prezzi, in questo caso viene utilizzato `showfliers=True`, poiché la variabile è limitata all’intervallo da 1 a 5.

### Costruzione delle heatmap

La funzione `crea_heatmap()` raggruppa le osservazioni secondo una combinazione di due fasce.

Per ciascuna combinazione vengono calcolati il numero di vendite e, se viene raggiunta la soglia minima, il prezzo mediano.

Vengono costruite due matrici NumPy:

- `matrice_conteggi`, contenente le frequenze;
- `matrice_mediane`, contenente i prezzi mediani.

Le celle prive di osservazioni o con numerosità insufficiente vengono rappresentate mediante `np.nan` nella matrice delle mediane.

Lo script verifica che la somma delle frequenze delle celle coincida con il numero complessivo di osservazioni valide.

```python
# Verifica la completezza del raggruppamento.
assert (
    matrice_conteggi.sum() == maschera.sum()
), "Errore nel raggruppamento della heatmap."
```

La rappresentazione grafica viene realizzata mediante `ax.imshow()` e la scala cromatica `Blues`.

Ogni cella riporta il prezzo mediano e il numero di osservazioni utilizzate.

### Heatmap prezzo, anno e percorrenza

| Controllo           | Risultato |
| ------------------- | --------: |
| Osservazioni valide |   558.705 |
| Numero di righe     |         5 |
| Numero di colonne   |         4 |
| Celle complessive   |        20 |
| Celle rappresentate |        20 |

#### Matrice delle frequenze

| Anno           | 0-24.999 | 25.000-49.999 | 50.000-99.999 | 100.000 e oltre |
| -------------- | -------: | ------------: | ------------: | --------------: |
| Prima del 2000 |      232 |           103 |           998 |           8.190 |
| 2000-2004      |      688 |           610 |         8.266 |          42.421 |
| 2005-2009      |    1.052 |         4.519 |        52.217 |          73.436 |
| 2010-2012      |   22.431 |        77.650 |        64.632 |          12.625 |
| 2013-2015      |   94.058 |        68.764 |        25.216 |             597 |

#### Matrice dei prezzi mediani (USD)

| Anno           | 0-24.999 | 25.000-49.999 | 50.000-99.999 | 100.000 e oltre |
| -------------- | -------: | ------------: | ------------: | --------------: |
| Prima del 2000 |      425 |         3.100 |         1.400 |             800 |
| 2000-2004      |    1.000 |         7.100 |         4.100 |           2.200 |
| 2005-2009      |   10.350 |        13.000 |         8.600 |           4.900 |
| 2010-2012      |   16.700 |        15.900 |        11.400 |           8.300 |
| 2013-2015      |   19.000 |        15.375 |        12.100 |          10.600 |

### Heatmap prezzo, condizione e percorrenza

| Controllo           | Risultato |
| ------------------- | --------: |
| Osservazioni valide |   546.976 |
| Numero di righe     |         4 |
| Numero di colonne   |         4 |
| Celle complessive   |        16 |
| Celle rappresentate |        16 |

#### Matrice delle frequenze

| Condizione | 0-24.999 | 25.000-49.999 | 50.000-99.999 | 100.000 e oltre |
| ---------- | -------: | ------------: | ------------: | --------------: |
| 1,0-1,9    |    2.840 |         4.023 |        11.951 |          32.102 |
| 2,0-2,9    |   10.423 |        22.261 |        41.643 |          58.146 |
| 3,0-3,9    |   24.727 |        55.186 |        60.792 |          31.768 |
| 4,0-5,0    |   79.817 |        69.319 |        34.067 |           7.911 |

#### Matrice dei prezzi mediani (USD)

| Condizione | 0-24.999 | 25.000-49.999 | 50.000-99.999 | 100.000 e oltre |
| ---------- | -------: | ------------: | ------------: | --------------: |
| 1,0-1,9    |    9.600 |        10.100 |         5.800 |           2.200 |
| 2,0-2,9    |   13.800 |        12.700 |         8.600 |           3.700 |
| 3,0-3,9    |   17.100 |        14.600 |        11.000 |           6.000 |
| 4,0-5,0    |   19.700 |        17.600 |        13.500 |           8.500 |

### Grafici prodotti

| File                                                  | Contenuto                                         |
| ----------------------------------------------------- | ------------------------------------------------- |
| `risultati/scatter_anno_percorrenza.png`              | Relazione tra anno e percorrenza                  |
| `risultati/boxplot_condizione_per_anno.png`           | Distribuzione della condizione per fascia di anno |
| `risultati/scatter_percorrenza_condizione.png`        | Relazione tra percorrenza e condizione            |
| `risultati/heatmap_prezzo_anno_percorrenza.png`       | Prezzo mediano per anno e percorrenza             |
| `risultati/heatmap_prezzo_condizione_percorrenza.png` | Prezzo mediano per condizione e percorrenza       |

Tutti i grafici vengono salvati con una risoluzione di 200 DPI.

### Limiti e sviluppi successivi

La suddivisione in fasce rappresenta una scelta metodologica esplorativa.

Gruppi differenti possono presentare caratteristiche non direttamente confrontabili.

Nelle fasce degli anni meno recenti sono state osservate mediane particolarmente basse per i veicoli con percorrenza inferiore a 25.000.

Una possibile spiegazione riguarda le letture anomale del contachilometri, ma tale ipotesi richiede ulteriori verifiche.

L’analisi multivariata è completata dal calcolo delle matrici di correlazione Pearson e Spearman, descritto nella sezione 5.8.

Il dataset filtrato non viene modificato.

## 5.8. Analisi delle correlazioni e delle percorrenze estreme

Lo script `analisi/analisi_correlazioni.py` calcola le matrici di correlazione di Pearson e Spearman e approfondisce la presenza delle letture estreme del contachilometri.

### Esecuzione dello script

Dalla cartella principale del progetto, eseguire:

```powershell
.\.venv\Scripts\python.exe .\analisi\analisi_correlazioni.py
```

### Parametri dell’analisi

| Parametro                     |  Valore | Funzione                              |
| ----------------------------- | ------: | ------------------------------------- |
| `PERCORRENZA_MINIMA_ANOMALA`  |       1 | Lettura minima sospetta               |
| `PERCORRENZA_MASSIMA_ANOMALA` | 999.999 | Lettura massima sospetta              |
| `LIMITE_PERCORRENZA_BASSA`    |  25.000 | Limite superiore della prima fascia   |
| `LIMITE_SECONDA_FASCIA`       |  50.000 | Limite superiore della seconda fascia |

Le fasce dell’anno del modello coincidono con quelle definite nell’analisi multivariata.

### Librerie utilizzate

Lo script utilizza:

- `csv.DictReader` per leggere il dataset;
- NumPy per costruire le matrici,
  selezionare le osservazioni e calcolare
  le correlazioni di Pearson;
- `scipy.stats.rankdata()` per calcolare
  i ranghi necessari alla correlazione
  di Spearman;
- Matplotlib per produrre i grafici.

SciPy, nella versione 1.18.1, era già presente nell’ambiente virtuale come dipendenza di altre librerie.

Poiché viene ora utilizzata direttamente dal codice, è stata aggiunta a `requirements.txt`.

### Riutilizzo del codice

Lo script importa le funzioni `numero_o_nan()` e `converti_condition()` dal modulo `analisi_multivariata`.

Questo permette di mantenere coerente la preparazione delle variabili numeriche ed evita la duplicazione del codice.

### Selezione delle osservazioni

Le variabili vengono organizzate in una matrice NumPy mediante `np.column_stack()`.

Ogni riga rappresenta una vendita, mentre le colonne rappresentano:

1. anno del modello;
2. percorrenza;
3. punteggio di conservazione;
4. prezzo di vendita.

La selezione delle osservazioni complete avviene mediante una maschera booleana.

```python
# Individua le righe con tutte le variabili disponibili.
maschera_complete = np.isfinite(dati).all(axis=1)

# Seleziona le osservazioni complete.
dati_completi = dati[maschera_complete]
```

| Controllo            | Risultato |
| -------------------- | --------: |
| Vendite complessive  |   558.799 |
| Vendite complete     |   546.976 |
| Vendite incomplete   |    11.823 |
| Percentuale completa |    97,88% |

Non viene effettuata alcuna imputazione.

### Calcolo della matrice di Pearson

La funzione `calcola_pearson()` utilizza `np.corrcoef()` con il parametro `rowvar=False`.

Questo parametro specifica che le variabili sono rappresentate dalle colonne.

| Variabile       |    year | odometer | condition_score | sellingprice |
| --------------- | ------: | -------: | --------------: | -----------: |
| year            |  1,0000 |  -0,7723 |          0,5513 |       0,5799 |
| odometer        | -0,7723 |   1,0000 |         -0,5389 |      -0,5782 |
| condition_score |  0,5513 |  -0,5389 |          1,0000 |       0,5388 |
| sellingprice    |  0,5799 |  -0,5782 |          0,5388 |       1,0000 |

### Calcolo della matrice di Spearman

La funzione `calcola_spearman()` trasforma ciascuna variabile nei rispettivi ranghi mediante `scipy.stats.rankdata()`.

Il parametro `method="average"` assegna il rango medio alle osservazioni che presentano lo stesso valore.

La matrice di Spearman viene quindi ottenuta calcolando la correlazione di Pearson sui ranghi.

| Variabile       |    year | odometer | condition_score | sellingprice |
| --------------- | ------: | -------: | --------------: | -----------: |
| year            |  1,0000 |  -0,8138 |          0,5454 |       0,6695 |
| odometer        | -0,8138 |   1,0000 |         -0,5648 |      -0,6988 |
| condition_score |  0,5454 |  -0,5648 |          1,0000 |       0,6167 |
| sellingprice    |  0,6695 |  -0,6988 |          0,6167 |       1,0000 |

### Controlli di coerenza delle matrici

La funzione `verifica_matrice()` utilizza istruzioni `assert` per verificare:

- dimensioni pari a 4 × 4;
- disponibilità di tutti i coefficienti;
- simmetria delle matrici;
- valori unitari sulla diagonale principale;
- coefficienti compresi tra -1 e +1,
  considerando la tolleranza numerica.

### Rappresentazione grafica delle correlazioni

Le matrici vengono rappresentate mediante heatmap generate attraverso `ax.imshow()`.

Entrambe utilizzano la scala cromatica divergente `RdBu_r` con limiti fissati a -1 e +1.

Il blu rappresenta le correlazioni negative, il rosso quelle positive e il bianco i coefficienti prossimi a zero.

I coefficienti vengono riportati nelle singole celle con tre cifre decimali.

### Analisi delle percorrenze estreme

La funzione `analizza_percorrenze_estreme()` utilizza l’intero dataset filtrato.

Per ciascuna delle due letture estreme calcola la frequenza, l’anno mediano, il prezzo mediano e la condizione mediana.

| Controllo                                 | Odometer = 1 | Odometer = 999.999 |
| ----------------------------------------- | -----------: | -----------------: |
| Vendite                                   |        1.315 |                 72 |
| Percentuale sulle percorrenze disponibili |      0,2354% |            0,0129% |
| Anno mediano                              |         2004 |               2006 |
| Prezzo mediano (USD)                      |        1.100 |              1.250 |
| Condizioni disponibili                    |        1.212 |                 71 |
| Condizione mediana                        |         2,00 |               1,90 |

### Distribuzione delle letture estreme per anno

| Fascia di anno | Odometer = 1 | Odometer = 999.999 |
| -------------- | -----------: | -----------------: |
| Prima del 2000 |          201 |                  6 |
| 2000-2004      |          558 |                 18 |
| 2005-2009      |          383 |                 31 |
| 2010-2012      |           91 |                  7 |
| 2013-2015      |           82 |                 10 |
| Totale         |        1.315 |                 72 |

### Verifica delle percorrenze basse

La funzione `analizza_percorrenze_basse()` costruisce tre gruppi di osservazioni per ciascuna fascia dell’anno del modello:

- percorrenza inferiore a 25.000;
- percorrenza inferiore a 25.000,
  escludendo temporaneamente il valore 1;
- percorrenza compresa tra 25.000 e 49.999.

#### Numerosità dei gruppi

| Fascia di anno | Prima fascia | Odometer = 1 | Senza valore 1 | Seconda fascia |
| -------------- | -----------: | -----------: | -------------: | -------------: |
| Prima del 2000 |          232 |          201 |             31 |            103 |
| 2000-2004      |          688 |          558 |            130 |            610 |
| 2005-2009      |        1.052 |          383 |            669 |          4.519 |
| 2010-2012      |       22.431 |           91 |         22.340 |         77.650 |
| 2013-2015      |       94.058 |           82 |         93.976 |         68.764 |

#### Prezzi mediani dei gruppi

| Fascia di anno | Mediana originale | Mediana senza 1 | Mediana seconda fascia |
| -------------- | ----------------: | --------------: | ---------------------: |
| Prima del 2000 |               425 |             600 |                  3.100 |
| 2000-2004      |             1.000 |          10.150 |                  7.100 |
| 2005-2009      |            10.350 |          17.800 |                 13.000 |
| 2010-2012      |            16.700 |          16.750 |                 15.900 |
| 2013-2015      |            19.000 |          19.000 |                 15.375 |

I prezzi sono espressi in USD.

La soglia minima di 100 osservazioni utilizzata nelle heatmap non viene applicata a questo approfondimento diagnostico.

Per questo motivo il risultato relativo alle 31 vendite precedenti al 2000 deve essere interpretato con cautela.

### Analisi di sensibilità

La funzione `analisi_sensibilita()` costruisce una matrice alternativa escludendo temporaneamente le osservazioni complete con percorrenza pari a 1 o 999.999.

```python
# Individua le osservazioni prive delle due letture estreme.
maschera = (
    (percorrenze != PERCORRENZA_MINIMA_ANOMALA)
    & (percorrenze != PERCORRENZA_MASSIMA_ANOMALA)
)

# Crea un insieme alternativo senza modificare quello originale.
dati_alternativi = dati_completi[maschera]
```

| Controllo                            | Risultato |
| ------------------------------------ | --------: |
| Osservazioni complete originali      |   546.976 |
| Osservazioni escluse temporaneamente |     1.283 |
| Osservazioni alternative             |   545.693 |

Delle 1.387 vendite complessive associate alle due letture estreme, 104 non dispongono dello stato di conservazione.

Per questo motivo vengono escluse temporaneamente soltanto 1.283 osservazioni dalla matrice dei casi completi.

### Matrice Pearson alternativa

| Variabile       |    year | odometer | condition_score | sellingprice |
| --------------- | ------: | -------: | --------------: | -----------: |
| year            |  1,0000 |  -0,7955 |          0,5497 |       0,5788 |
| odometer        | -0,7955 |   1,0000 |         -0,5531 |      -0,5929 |
| condition_score |  0,5497 |  -0,5531 |          1,0000 |       0,5372 |
| sellingprice    |  0,5788 |  -0,5929 |          0,5372 |       1,0000 |

### Matrice Spearman alternativa

| Variabile       |    year | odometer | condition_score | sellingprice |
| --------------- | ------: | -------: | --------------: | -----------: |
| year            |  1,0000 |  -0,8228 |          0,5441 |       0,6681 |
| odometer        | -0,8228 |   1,0000 |         -0,5727 |      -0,7084 |
| condition_score |  0,5441 |  -0,5727 |          1,0000 |       0,6151 |
| sellingprice    |  0,6681 |  -0,7084 |          0,6151 |       1,0000 |

### Variazioni dei coefficienti

La variazione viene calcolata sottraendo il coefficiente originale da quello alternativo.

| Coppia di variabili    | Delta Pearson | Delta Spearman |
| ---------------------- | ------------: | -------------: |
| Anno-Percorrenza       |       -0,0232 |        -0,0090 |
| Anno-Condizione        |       -0,0016 |        -0,0014 |
| Anno-Prezzo            |       -0,0011 |        -0,0013 |
| Percorrenza-Condizione |       -0,0142 |        -0,0079 |
| Percorrenza-Prezzo     |       -0,0147 |        -0,0096 |
| Condizione-Prezzo      |       -0,0016 |        -0,0017 |

Le variazioni vengono calcolate prima dell’arrotondamento dei coefficienti.

Per questo motivo alcune differenze possono non coincidere esattamente con la sottrazione dei valori arrotondati.

### Grafici prodotti

| File                                              | Contenuto                                           |
| ------------------------------------------------- | --------------------------------------------------- |
| `risultati/correlazione_pearson.png`              | Matrice di correlazione di Pearson                  |
| `risultati/correlazione_spearman.png`             | Matrice di correlazione di Spearman                 |
| `risultati/correlazioni_con_prezzo.png`           | Confronto delle correlazioni con il prezzo          |
| `risultati/verifica_percorrenze_basse.png`        | Confronto delle mediane senza letture pari a 1      |
| `risultati/sensibilita_correlazioni_odometer.png` | Sensibilità delle correlazioni alle letture estreme |

Tutti i grafici vengono salvati con una risoluzione di 200 DPI.

### Limiti e sviluppi successivi

L’analisi delle correlazioni considera soltanto le osservazioni complete.

Questa scelta garantisce la confrontabilità delle matrici, ma può introdurre una distorsione legata all’esclusione delle osservazioni incomplete.

Le correlazioni non dimostrano relazioni causali e non costituiscono da sole un criterio sufficiente per la selezione delle feature.

Le letture pari a 1 e 999.999 non sono state confermate come errori di registrazione.

La loro esclusione avviene soltanto a scopo esplorativo.

Durante il feature engineering verranno confrontate differenti strategie di trattamento dei valori sospetti.

Il dataset filtrato non viene modificato.

Con questo script si conclude la fase di analisi esplorativa dei dati delle vendite.

## Feature engineering

### Gestione delle percorrenze sospette

Lo script `feature_engineering/gestione_percorrenze.py`
confronta tre strategie di trattamento
delle letture sospette del contachilometri.

### Esecuzione dello script

Dalla cartella principale del progetto, eseguire:

```powershell
.\.venv\Scripts\python.exe .\feature_engineering\gestione_percorrenze.py
```

### Parametri dell’esperimento

| Parametro                      |  Valore | Funzione                              |
| ------------------------------ | ------: | ------------------------------------- |
| `NUMERO_FOLD`                  |       5 | Numero di fold della cross-validation |
| `PERCORRENZA_MINIMA_SOSPETTA`  |       1 | Lettura minima sospetta               |
| `PERCORRENZA_MASSIMA_SOSPETTA` | 999.999 | Lettura massima sospetta              |

### Librerie utilizzate

Lo script utilizza:

- `csv.DictReader` per leggere il dataset;
- `pathlib` per gestire i percorsi;
- `sys` per importare funzioni dagli altri moduli;
- NumPy per costruire e trasformare le matrici;
- `SimpleImputer` per imputare i valori mancanti;
- `LinearRegression` per la regressione lineare;
- `GroupKFold` per la cross-validation per VIN;
- `make_pipeline` per integrare imputazione e regressione;
- `mean_absolute_error` per calcolare il MAE;
- `mean_squared_error` per calcolare il MSE e il RMSE;
- `r2_score` per calcolare il coefficiente R²;
- Matplotlib per produrre i grafici.

Non sono state introdotte nuove dipendenze.

### Riutilizzo del codice

Lo script importa:

| Modulo                            | Funzioni                                 |
| --------------------------------- | ---------------------------------------- |
| `modelli/divisione_vin.py`        | `dividi_vin()`                           |
| `analisi/analisi_multivariata.py` | `numero_o_nan()`, `converti_condition()` |

Il riutilizzo garantisce coerenza
con la suddivisione dei dati e con
la normalizzazione della condizione
effettuate in precedenza.

### Suddivisione del dataset

| Controllo           | Risultato |
| ------------------- | --------: |
| Vendite complessive |   558.799 |
| VIN distinti        |   550.284 |
| VIN training        |   440.227 |
| VIN test            |   110.057 |
| Vendite training    |   447.030 |
| Vendite test        |   111.769 |
| VIN condivisi       |         0 |

La funzione `seleziona_training()`
riproduce la suddivisione precedente
e restituisce esclusivamente
le osservazioni del training set.

### Preparazione delle strategie

La funzione `prepara_strategia()`
costruisce una copia della matrice
originale delle caratteristiche.

| Strategia | Numero di feature | Trattamento                                             |
| --------- | ----------------: | ------------------------------------------------------- |
| A         |                 3 | Letture originali                                       |
| B         |                 3 | Letture sospette convertite in NaN                      |
| C         |                 4 | Letture sospette convertite in NaN e indicatore binario |

L’indicatore binario viene costruito
prima della sostituzione delle
letture sospette.

Le percorrenze originariamente mancanti
non vengono classificate come sospette.

### Caratteristiche del training set

| Controllo                                     | Risultato |
| --------------------------------------------- | --------: |
| Percorrenze pari a 1                          |     1.050 |
| Percorrenze pari a 999.999                    |        55 |
| Percorrenze sospette complessive              |     1.105 |
| Percorrenze mancanti originali                |        75 |
| Percorrenze da imputare nelle strategie B e C |     1.180 |

### Pipeline del modello

La funzione `crea_modello()` restituisce
la seguente pipeline:

```python
# Calcola la mediana esclusivamente sui dati
# di addestramento e addestra la regressione.
modello = make_pipeline(
    SimpleImputer(strategy="median"),
    LinearRegression()
)
```

L’imputazione non viene effettuata
preventivamente sull’intero dataset.

### Cross-validation per VIN

Le suddivisioni vengono costruite mediante
`GroupKFold(n_splits=5)`.

I fold vengono materializzati una sola volta
e riutilizzati per tutte le strategie.

Per ciascun fold viene verificata l’assenza
di VIN condivisi tra addestramento
e validazione.

| Parametro                           |  Valore |
| ----------------------------------- | ------: |
| Fold                                |       5 |
| Vendite di addestramento per fold   | 357.624 |
| Vendite di validazione per fold     |  89.406 |
| Modelli complessivamente addestrati |      15 |

### Risultati dei singoli fold

| Fold |    MAE A |    MAE B |    MAE C |   RMSE A |   RMSE B |   RMSE C |
| ---- | -------: | -------: | -------: | -------: | -------: | -------: |
| 1    | 4.999,08 | 4.992,57 | 4.992,54 | 7.300,56 | 7.278,08 | 7.278,06 |
| 2    | 4.995,61 | 4.991,85 | 4.991,83 | 7.315,37 | 7.299,19 | 7.299,18 |
| 3    | 4.997,49 | 4.993,93 | 4.993,91 | 7.308,60 | 7.291,00 | 7.290,98 |
| 4    | 5.004,89 | 4.999,69 | 4.999,66 | 7.359,66 | 7.340,74 | 7.340,71 |
| 5    | 5.002,48 | 5.000,14 | 5.000,12 | 7.315,60 | 7.300,45 | 7.300,43 |

| Fold |   R² A |   R² B |   R² C | Letture sospette in validazione |
| ---- | -----: | -----: | -----: | ------------------------------: |
| 1    | 0,4354 | 0,4389 | 0,4389 |                             233 |
| 2    | 0,4358 | 0,4383 | 0,4383 |                             189 |
| 3    | 0,4365 | 0,4392 | 0,4392 |                             212 |
| 4    | 0,4320 | 0,4349 | 0,4349 |                             251 |
| 5    | 0,4348 | 0,4371 | 0,4371 |                             220 |

### Previsioni out-of-fold

La funzione `valuta_strategia()` conserva
le previsioni di validazione nelle
posizioni originali delle osservazioni.

Viene verificato mediante istruzioni
`assert` che ciascuna osservazione:

- appartenga una sola volta alla validazione;
- riceva una previsione numerica valida.

Per ciascuna strategia vengono ottenute
447.030 previsioni out-of-fold.

### Metriche aggregate dei fold

| Metrica                  |        A |        B |        C |
| ------------------------ | -------: | -------: | -------: |
| MAE medio                | 4.999,91 | 4.995,63 | 4.995,61 |
| Deviazione standard MAE  |     3,36 |     3,56 |     3,56 |
| RMSE medio               | 7.319,96 | 7.301,89 | 7.301,87 |
| Deviazione standard RMSE |    20,60 |    21,00 |    20,99 |
| R² medio                 |   0,4349 |   0,4377 |   0,4377 |
| Deviazione standard R²   |   0,0016 |   0,0016 |   0,0016 |

Le deviazioni standard vengono calcolate
mediante `np.std()` con il parametro
predefinito `ddof=0`.

### Metriche complessive OOF

| Strategia | Feature |      MAE |     RMSE |     R² |
| --------- | ------: | -------: | -------: | -----: |
| A         |       3 | 4.999,91 | 7.319,99 | 0,4349 |
| B         |       3 | 4.995,63 | 7.301,92 | 0,4377 |
| C         |       4 | 4.995,61 | 7.301,90 | 0,4377 |

Le metriche complessive vengono calcolate
sull’insieme delle previsioni out-of-fold.

Poiché i cinque fold hanno la stessa
numerosità, il MAE medio coincide
con il MAE complessivo OOF.

Questa equivalenza non vale necessariamente
per RMSE e R².

### Metriche per tipo di percorrenza

| Gruppo             | Vendite training |     MAE A |    MAE B |    MAE C |
| ------------------ | ---------------: | --------: | -------: | -------: |
| Odometer = 1       |            1.050 |  7.225,68 | 5.500,37 | 5.489,24 |
| Odometer = 999.999 |               55 | 37.746,33 | 5.508,27 | 5.495,82 |
| Totale sospette    |            1.105 |  8.744,81 | 5.500,76 | 5.489,56 |
| Altre osservazioni |          445.925 |  4.990,63 | 4.994,38 | 4.994,39 |

Tutti i valori del MAE sono espressi in USD.

### Riduzione del MAE rispetto alla strategia A

| Strategia | Riduzione assoluta | Riduzione percentuale |
| --------- | -----------------: | --------------------: |
| B         |           4,28 USD |               0,0856% |
| C         |           4,30 USD |               0,0860% |

### Grafici prodotti

| File                                            | Contenuto                                      |
| ----------------------------------------------- | ---------------------------------------------- |
| `risultati/confronto_strategie_percorrenza.png` | Confronto complessivo di MAE e RMSE            |
| `risultati/errore_percorrenze_sospette.png`     | Confronto degli errori per tipo di percorrenza |

I grafici vengono salvati con una
risoluzione di 200 DPI.

### Controlli di coerenza

Lo script verifica:

- corrispondenza delle dimensioni degli array;
- disponibilità dei prezzi e dei VIN;
- numero complessivo di vendite;
- corrispondenza dei conteggi con l’EDA;
- riproduzione della suddivisione originale;
- assenza di VIN condivisi tra gli insiemi;
- assenza di VIN condivisi all’interno dei fold;
- copertura completa delle previsioni out-of-fold.

### Decisione metodologica

La strategia C viene adottata provvisoriamente
per i successivi esperimenti di feature engineering.

Il miglioramento rispetto alla strategia B
risulta trascurabile nella regressione lineare,
ma l’indicatore binario potrebbe risultare
utile per altri algoritmi predittivi.

### Limiti dell’esperimento

L’esperimento confronta le strategie
esclusivamente attraverso la regressione lineare.

Il gruppo delle letture pari a 999.999
comprende soltanto 55 osservazioni
nel training set.

Le prestazioni su questo sottogruppo
devono quindi essere interpretate
considerando la ridotta numerosità.

Il confronto non dimostra che le letture
sospette siano effettivamente errate.

Il test set non viene utilizzato per
la selezione delle strategie in questo
esperimento, ma era già stato consultato
nelle precedenti fasi del progetto.

Il dataset filtrato non viene modificato.

### Gestione dei valori mancanti

Lo script `feature_engineering/gestione_mancanti.py`
valuta il contributo degli indicatori binari
relativi alla disponibilità originaria
della percorrenza e dello stato di conservazione.

#### Esecuzione dello script

Dalla cartella principale del progetto, eseguire:

```powershell
.\.venv\Scripts\python.exe .\feature_engineering\gestione_mancanti.py
```

#### Riutilizzo del codice

Lo script importa dal modulo
`gestione_percorrenze.py`:

| Elemento               | Funzione                                            |
| ---------------------- | --------------------------------------------------- |
| `CARTELLA_PROGETTO`    | Percorso principale del progetto                    |
| `NUMERO_FOLD`          | Numero di fold                                      |
| `leggi_dataset()`      | Lettura delle caratteristiche, del target e dei VIN |
| `seleziona_training()` | Riproduzione della suddivisione per VIN             |
| `prepara_strategia()`  | Trattamento delle percorrenze sospette              |
| `crea_modello()`       | Costruzione della pipeline                          |
| `calcola_metriche()`   | Calcolo di MAE, RMSE e R²                           |
| `formato_migliaia()`   | Formattazione delle etichette numeriche             |

Non sono state introdotte nuove dipendenze.

#### Costruzione degli indicatori

La funzione `prepara_feature()`
costruisce gli indicatori binari
prima di applicare la strategia C.

```python
# Individua le percorrenze originariamente mancanti.
odometer_mancante = np.isnan(X[:, 1]).astype(float)

# Individua i punteggi di conservazione mancanti.
condition_mancante = np.isnan(X[:, 2]).astype(float)

# Applica il trattamento delle percorrenze sospette.
X_base = prepara_strategia(X, "C")
```

Le nuove caratteristiche vengono aggiunte
alla matrice mediante `np.column_stack()`.

| Strategia | Feature | Indicatori aggiuntivi                 |
| --------- | ------: | ------------------------------------- |
| D         |       4 | Nessuno                               |
| E         |       5 | condition_mancante                    |
| F         |       5 | odometer_mancante                     |
| G         |       6 | condition_mancante, odometer_mancante |

#### Individuazione dei gruppi

La funzione `individua_gruppi()`
costruisce quattro maschere booleane
reciprocamente esclusive.

Viene verificato mediante un'istruzione
`assert` che ciascuna osservazione
appartenga esattamente a un gruppo.

| Gruppo                    | Dataset completo | Training set |
| ------------------------- | ---------------: | -----------: |
| Entrambi disponibili      |          546.976 |      437.534 |
| Solo condizione mancante  |           11.729 |        9.421 |
| Solo percorrenza mancante |               29 |           22 |
| Entrambi mancanti         |               65 |           53 |
| Totale                    |          558.799 |      447.030 |

I gruppi sono definiti in base
ai valori originariamente mancanti.

Le letture sospette non vengono
classificate come originariamente mancanti.

#### Statistiche del training set

| Gruppo                    | Quota (%) | Prezzo mediano (USD) |
| ------------------------- | --------: | -------------------: |
| Entrambi disponibili      |   97,8758 |               12.300 |
| Solo condizione mancante  |    2,1075 |                4.400 |
| Solo percorrenza mancante |    0,0049 |                3.100 |
| Entrambi mancanti         |    0,0119 |                1.000 |

#### Procedura di validazione

La funzione `valuta_strategia()`
utilizza la stessa pipeline
del precedente esperimento:

```python
# Crea la pipeline di imputazione e regressione.
modello = crea_modello()
```

| Parametro              |  Valore |
| ---------------------- | ------: |
| Vendite training       | 447.030 |
| Fold                   |       5 |
| Addestramento per fold | 357.624 |
| Validazione per fold   |  89.406 |
| Strategie              |       4 |
| Modelli addestrati     |      20 |

Le suddivisioni vengono costruite
mediante `GroupKFold` e riutilizzate
per tutte le strategie.

Le statistiche di imputazione vengono
apprese esclusivamente sui dati
di addestramento di ciascun fold.

#### Risultati dei singoli fold

##### MAE (USD)

| Fold |        D |        E |        F |        G |
| ---- | -------: | -------: | -------: | -------: |
| 1    | 4.992,54 | 4.976,21 | 4.992,54 | 4.976,20 |
| 2    | 4.991,83 | 4.977,18 | 4.991,83 | 4.977,18 |
| 3    | 4.993,91 | 4.975,11 | 4.993,91 | 4.975,11 |
| 4    | 4.999,66 | 4.982,75 | 4.999,66 | 4.982,75 |
| 5    | 5.000,12 | 4.984,05 | 5.000,12 | 4.984,05 |

##### RMSE (USD)

| Fold |        D |        E |        F |        G |
| ---- | -------: | -------: | -------: | -------: |
| 1    | 7.278,06 | 7.269,04 | 7.278,06 | 7.269,04 |
| 2    | 7.299,18 | 7.290,68 | 7.299,18 | 7.290,68 |
| 3    | 7.290,98 | 7.279,84 | 7.290,98 | 7.279,83 |
| 4    | 7.340,71 | 7.329,49 | 7.340,71 | 7.329,49 |
| 5    | 7.300,43 | 7.291,95 | 7.300,43 | 7.291,94 |

##### Coefficiente R²

| Fold |      D |      E |      F |      G |
| ---- | -----: | -----: | -----: | -----: |
| 1    | 0,4389 | 0,4403 | 0,4389 | 0,4403 |
| 2    | 0,4383 | 0,4396 | 0,4383 | 0,4396 |
| 3    | 0,4392 | 0,4409 | 0,4392 | 0,4409 |
| 4    | 0,4349 | 0,4366 | 0,4349 | 0,4366 |
| 5    | 0,4371 | 0,4384 | 0,4371 | 0,4384 |

#### Metriche complessive OOF

| Strategia | Feature |      MAE |     RMSE |     R² | Dev. standard MAE |
| --------- | ------: | -------: | -------: | -----: | ----------------: |
| D         |       4 | 4.995,61 | 7.301,90 | 0,4377 |              3,56 |
| E         |       5 | 4.979,06 | 7.292,23 | 0,4392 |              3,63 |
| F         |       5 | 4.995,61 | 7.301,90 | 0,4377 |              3,56 |
| G         |       6 | 4.979,06 | 7.292,23 | 0,4392 |              3,63 |

La deviazione standard viene calcolata
mediante `np.std()` con `ddof=0`.

#### MAE dei gruppi disgiunti

| Gruppo                    | Vendite |        D |        E |        F |        G |
| ------------------------- | ------: | -------: | -------: | -------: | -------: |
| Entrambi disponibili      | 437.534 | 5.008,09 | 5.012,92 | 5.008,09 | 5.012,92 |
| Solo condizione mancante  |   9.421 | 4.396,51 | 3.399,45 | 4.396,51 | 3.399,43 |
| Solo percorrenza mancante |      22 | 4.934,87 | 4.970,81 | 4.934,89 | 4.961,37 |
| Entrambi mancanti         |      53 | 8.535,19 | 6.268,63 | 8.535,21 | 6.255,71 |

#### MAE dei gruppi aggregati

| Gruppo                    | Vendite |        D |        E |        F |        G |
| ------------------------- | ------: | -------: | -------: | -------: | -------: |
| Condizione mancante       |   9.474 | 4.419,66 | 3.415,50 | 4.419,66 | 3.415,41 |
| Percorrenza mancante      |      75 | 7.479,10 | 5.887,94 | 7.479,11 | 5.876,04 |
| Almeno un valore mancante |   9.496 | 4.420,85 | 3.419,10 | 4.420,85 | 3.418,99 |

Tutti i valori del MAE sono espressi in USD.

I gruppi aggregati possono sovrapporsi
e non devono essere sommati per
ricostruire il numero totale di vendite.

#### Controllo del MAE ponderato

Lo script verifica che il MAE complessivo
coincida con la media ponderata
dei MAE dei quattro gruppi disgiunti.

I pesi corrispondono alle rispettive
numerosità.

```python
# Ricostruisce il MAE complessivo.
mae_ponderato = sum(
    errori_gruppi[nome] * maschera.sum()
    for nome, maschera in gruppi_mancanti.items()
    if maschera.any()
) / len(y)

# Verifica la coerenza del risultato.
assert np.isclose(
    mae_ponderato,
    metriche_oof["mae"]
)
```

#### Controllo di riproducibilità

| Controllo                                      |    Risultato |
| ---------------------------------------------- | -----------: |
| MAE precedente strategia C                     | 4.995,61 USD |
| MAE attuale strategia D                        | 4.995,61 USD |
| Differenza rispetto al riferimento arrotondato |   0,0020 USD |
| Tolleranza del controllo                       |     0,02 USD |

Il controllo è stato superato.

#### Riduzione del MAE rispetto alla strategia D

| Strategia | Riduzione assoluta (USD) | Riduzione (%) |
| --------- | -----------------------: | ------------: |
| D         |                     0,00 |        0,0000 |
| E         |                    16,55 |        0,3314 |
| F         |                  Circa 0 |       Circa 0 |
| G         |                    16,55 |        0,3314 |

La strategia G presenta il MAE minimo
prima dell'arrotondamento.

#### Decisione metodologica

Viene adottata provvisoriamente
la strategia E, poiché presenta
prestazioni praticamente equivalenti
alla strategia G con una feature in meno.

Il modello contiene quindi:

1. year;
2. odometer trattato;
3. condition_score;
4. odometer_sospetto;
5. condition_mancante.

L'indicatore odometer_mancante
non viene selezionato in questa fase.

#### Grafici prodotti

| File                                         | Contenuto                                                 |
| -------------------------------------------- | --------------------------------------------------------- |
| `risultati/confronto_strategie_mancanti.png` | Confronto delle metriche MAE e RMSE                       |
| `risultati/errore_valori_mancanti.png`       | Confronto del MAE per disponibilità delle caratteristiche |

Entrambi i grafici vengono salvati
con una risoluzione di 200 DPI.

#### Controlli di coerenza

Lo script verifica:

- corrispondenza delle dimensioni degli array;
- disponibilità dei prezzi e dei VIN;
- coerenza dei conteggi con l'EDA;
- riproduzione della suddivisione per VIN;
- appartenenza univoca ai gruppi disgiunti;
- assenza di VIN condivisi nei fold;
- copertura completa delle previsioni OOF;
- corrispondenza del MAE ponderato;
- mancata modifica della matrice originale.

#### Limiti dell'esperimento

La valutazione riguarda esclusivamente
la regressione lineare.

I gruppi con percorrenza originariamente
mancante presentano numerosità molto ridotte.

Le metriche di questi sottogruppi
devono essere interpretate con cautela.

La scelta delle strategie si basa
sulle previsioni di cross-validation
del training set e non rappresenta
una valutazione definitiva sul test set.

Il test set era già stato consultato
nelle precedenti fasi del progetto.

In questo esperimento viene mantenuta
l'imputazione mediante mediana globale
appresa nel rispettivo fold.

Non viene sperimentata l'imputazione
condizionata all'anno del modello.

Il dataset filtrato non viene modificato.

### Creazione di nuove caratteristiche numeriche

Questa fase comprende due script:

- `feature_engineering/verifica_nuove_feature.py`;
- `feature_engineering/nuove_feature.py`.

Il primo verifica la costruzione delle caratteristiche
e ne analizza le proprietà statistiche.

Il secondo valuta il contributo predittivo
delle trasformazioni mediante cross-validation.

#### Esecuzione degli script

Dalla cartella principale del progetto, eseguire:

```powershell
# Verifica preliminare delle nuove caratteristiche.
.\.venv\Scripts\python.exe .\feature_engineering\verifica_nuove_feature.py

# Valutazione predittiva delle nuove caratteristiche.
.\.venv\Scripts\python.exe .\feature_engineering\nuove_feature.py
```

#### Librerie utilizzate

Gli script utilizzano:

- `csv` per la lettura del dataset;
- `re` per riconoscere il formato delle date;
- `datetime` per verificare la validità delle date;
- `collections.Counter` per il calcolo delle frequenze;
- NumPy per le operazioni sulle matrici;
- SimpleImputer per l'imputazione;
- FunctionTransformer per le trasformazioni;
- LinearRegression per la regressione;
- GroupKFold per la cross-validation;
- Matplotlib per le rappresentazioni grafiche.

Non sono state introdotte nuove dipendenze.

#### Estrazione dell'anno di vendita

La funzione `estrai_anno_vendita()` riconosce
le date in formato ISO e in formato testuale inglese.

Esempio del formato effettivamente osservato:

`Tue Dec 16 2014 12:30:00 GMT-0800 (PST)`

La funzione verifica la validità della componente
relativa alla data mediante datetime.

Eventuali formati non riconosciuti
generano un'eccezione ValueError.

Viene utilizzato l'anno riportato nella data
originale, senza conversione del fuso orario.

La funzione `leggi_anni_vendita()` verifica inoltre
che l'ordine dei VIN coincida con quello
ottenuto durante la lettura delle altre caratteristiche.

#### Riutilizzo del codice

| Modulo                      | Funzioni riutilizzate                                                                                 |
| --------------------------- | ----------------------------------------------------------------------------------------------------- |
| `gestione_percorrenze.py`   | leggi_dataset, seleziona_training, calcola_metriche, formato_migliaia, individua_percorrenze_sospette |
| `gestione_mancanti.py`      | prepara_feature                                                                                       |
| `verifica_nuove_feature.py` | leggi_anni_vendita                                                                                    |

#### Parametri dell'esperimento

| Parametro                             |              Valore |
| ------------------------------------- | ------------------: |
| NUMERO_FOLD                           |                   5 |
| MINIMO_VENDITE_GRAFICO                |                 100 |
| MAE_RIFERIMENTO_PRECEDENTE            |            4.979,06 |
| Denominatore minimo percorrenza annua |                   1 |
| Strategie                             | H, I, J, K, L, M, N |

#### Suddivisione del dataset

| Controllo           | Risultato |
| ------------------- | --------: |
| Vendite complessive |   558.799 |
| VIN distinti        |   550.284 |
| VIN training        |   440.227 |
| VIN test            |   110.057 |
| Vendite training    |   447.030 |
| Vendite test        |   111.769 |
| VIN condivisi       |         0 |

#### Verifica preliminare dell'età

| Statistica       |  Valore |
| ---------------- | ------: |
| Vendite nel 2014 |  43.062 |
| Vendite nel 2015 | 403.968 |
| Età minima       |      -1 |
| Età massima      |      33 |
| Età media        |    4,87 |
| Età mediana      |       3 |
| Primo quartile   |       2 |
| Terzo quartile   |       7 |
| Età negative     |     161 |
| Età nulle        |  11.542 |
| Età positive     | 435.327 |

Tutte le età negative derivano
dalla combinazione anno modello 2015
e anno di vendita 2014.

#### Distribuzione delle vendite per età

| Età | Vendite | Prezzo mediano (USD) |
| --- | ------: | -------------------: |
| -1  |     161 |               21.250 |
| 0   |  11.542 |               20.400 |
| 1   |  66.261 |               17.400 |
| 2   |  79.089 |               14.500 |
| 3   |  79.908 |               14.300 |
| 4   |  36.801 |               14.400 |
| 5   |  20.838 |               10.400 |
| 6   |  17.464 |                8.800 |
| 7   |  25.336 |                8.000 |
| 8   |  24.489 |                6.500 |
| 9   |  20.994 |                5.100 |
| 10  |  16.771 |                3.900 |
| 11  |  13.471 |                3.400 |
| 12  |  10.280 |                2.600 |
| 13  |   7.425 |                1.950 |
| 14  |   5.125 |                1.550 |
| 15  |   3.962 |                1.300 |
| 16  |   2.506 |                1.000 |
| 17  |   1.635 |                  900 |
| 18  |   1.162 |                  800 |
| 19  |     646 |                  650 |
| 20  |     496 |                  550 |
| 21  |     283 |                  500 |
| 22  |     156 |                  500 |
| 23  |      97 |                  500 |
| 24  |      50 |                  500 |
| 25  |      33 |                  400 |
| 26  |      10 |                  450 |
| 27  |      11 |                  900 |
| 28  |       5 |                  500 |
| 29  |       9 |                4.000 |
| 30  |       6 |                2.800 |
| 31  |       5 |                2.200 |
| 32  |       1 |                5.250 |
| 33  |       2 |               12.750 |

Nel grafico vengono rappresentate soltanto
le età con almeno 100 osservazioni.

#### Verifica della percorrenza annua

| Controllo                               | Risultato |
| --------------------------------------- | --------: |
| Percorrenze sospette                    |     1.105 |
| Percorrenze mancanti originali          |        75 |
| Percorrenze da imputare                 |     1.180 |
| Età non positive con percorrenza valida |    11.686 |
| Valori disponibili                      |   445.850 |
| Valori mancanti                         |     1.180 |

| Statistica    |     Valore |
| ------------- | ---------: |
| Minimo        |       0,12 |
| Media         |  16.122,73 |
| Percentile 25 |  10.240,00 |
| Percentile 50 |  14.036,50 |
| Percentile 75 |  19.809,32 |
| Percentile 95 |  33.338,00 |
| Percentile 99 |  45.457,34 |
| Massimo       | 223.459,00 |

| Soglia diagnostica | Vendite sopra la soglia |
| ------------------ | ----------------------: |
| 50.000             |                   2.856 |
| 100.000            |                      57 |
| 200.000            |                       3 |

Le statistiche preliminari sono calcolate
prima dell'imputazione.

#### Verifica della trasformazione logaritmica

| Statistica         |  Valore |
| ------------------ | ------: |
| Valori disponibili | 445.850 |
| Valori mancanti    |   1.180 |
| Minimo             |  1,0986 |
| Mediana            | 10,8677 |
| Massimo            | 13,7954 |

Non sono presenti valori infiniti.

#### Preparazione delle caratteristiche di base

La funzione `prepara_dati_base()` applica
la strategia E e aggiunge l'anno di vendita.

La matrice di ingresso della pipeline contiene:

1. year;
2. odometer trattato;
3. condition_score;
4. odometer_sospetto;
5. condition_mancante;
6. anno_vendita.

L'ultima colonna viene utilizzata
per costruire le feature derivate
e non viene fornita direttamente alla regressione.

| Controllo                          | Risultato |
| ---------------------------------- | --------: |
| Vendite training                   |   447.030 |
| Colonne prima delle trasformazioni |         6 |
| Percorrenze da imputare            |     1.180 |
| Condizioni da imputare             |     9.474 |

#### Costruzione delle nuove caratteristiche

La funzione `trasforma_feature()` viene eseguita
dopo l'imputazione all'interno della pipeline.

```python
# Calcola l'età approssimativa del veicolo.
eta = anno_vendita - anno_modello

# Calcola la percorrenza annua evitando
# divisioni per zero o per valori negativi.
percorrenza_annua = percorrenza / np.maximum(eta, 1)

# Calcola il logaritmo naturale della percorrenza.
log_odometer = np.log1p(percorrenza)

# Costruisce la trasformazione quadratica.
eta_quadrato = eta ** 2

# Costruisce l'interazione tra età e condizione.
eta_condizione = eta * condizione
```

La funzione verifica che tutte le caratteristiche
trasformate siano finite e che il numero
delle colonne coincida con quello previsto.

#### Composizione delle strategie

Gli indicatori `odometer_sospetto`
e `condition_mancante` e la variabile
`condition_score` sono presenti in tutte
le configurazioni.

| Strategia | Caratteristiche aggiuntive rispetto alle tre comuni                        | Totale |
| --------- | -------------------------------------------------------------------------- | -----: |
| H         | year, odometer                                                             |      5 |
| I         | eta_veicolo, odometer                                                      |      5 |
| J         | year, odometer, percorrenza_annua                                          |      6 |
| K         | year, log_odometer                                                         |      5 |
| L         | eta_veicolo, odometer, eta_quadrato                                        |      6 |
| M         | eta_veicolo, odometer, eta_condizione                                      |      6 |
| N         | eta_veicolo, log_odometer, percorrenza_annua, eta_quadrato, eta_condizione |      8 |

#### Pipeline del modello

La funzione `crea_pipeline()` restituisce:

```python
# Apprende le mediane sui dati di addestramento,
# costruisce le feature derivate e addestra il modello.
return make_pipeline(
    SimpleImputer(strategy="median"),

    FunctionTransformer(
        trasforma_feature,
        kw_args={"strategia": strategia},
        validate=True
    ),

    LinearRegression()
)
```

L'imputazione precede la trasformazione
per garantire la coerenza matematica
tra le caratteristiche imputate e quelle derivate.

#### Procedura di validazione

| Parametro                         |  Valore |
| --------------------------------- | ------: |
| Vendite training                  | 447.030 |
| Fold                              |       5 |
| Vendite di addestramento per fold | 357.624 |
| Vendite di validazione per fold   |  89.406 |
| Strategie                         |       7 |
| Modelli addestrati                |      35 |

Le suddivisioni vengono materializzate una sola volta
e riutilizzate per tutte le strategie.

Per ciascuna configurazione vengono ottenute
447.030 previsioni out-of-fold.

#### Risultati dei singoli fold

##### MAE (USD)

| Fold |        H |        I |        J |        K |        L |        M |        N |
| ---- | -------: | -------: | -------: | -------: | -------: | -------: | -------: |
| 1    | 4.976,21 | 4.979,58 | 4.933,90 | 4.869,90 | 4.946,64 | 4.918,62 | 4.806,43 |
| 2    | 4.977,18 | 4.978,80 | 4.935,25 | 4.877,47 | 4.947,50 | 4.918,07 | 4.812,02 |
| 3    | 4.975,11 | 4.976,63 | 4.934,71 | 4.875,66 | 4.943,84 | 4.915,28 | 4.809,93 |
| 4    | 4.982,75 | 4.984,99 | 4.941,84 | 4.883,23 | 4.951,44 | 4.924,77 | 4.819,77 |
| 5    | 4.984,05 | 4.986,66 | 4.945,44 | 4.886,79 | 4.951,27 | 4.924,64 | 4.821,96 |

##### RMSE (USD)

| Fold |        H |        I |        J |        K |        L |        M |        N |
| ---- | -------: | -------: | -------: | -------: | -------: | -------: | -------: |
| 1    | 7.269,04 | 7.272,61 | 7.231,69 | 7.204,28 | 7.253,18 | 7.236,30 | 7.169,32 |
| 2    | 7.290,68 | 7.292,69 | 7.249,19 | 7.218,32 | 7.272,97 | 7.254,28 | 7.180,86 |
| 3    | 7.279,84 | 7.281,11 | 7.242,22 | 7.223,10 | 7.260,78 | 7.242,45 | 7.178,46 |
| 4    | 7.329,49 | 7.331,78 | 7.291,57 | 7.269,01 | 7.310,28 | 7.294,06 | 7.226,15 |
| 5    | 7.291,95 | 7.294,25 | 7.256,58 | 7.238,16 | 7.272,16 | 7.255,48 | 7.193,99 |

##### Coefficiente R²

| Fold |      H |      I |      J |      K |      L |      M |      N |
| ---- | -----: | -----: | -----: | -----: | -----: | -----: | -----: |
| 1    | 0,4403 | 0,4397 | 0,4460 | 0,4502 | 0,4427 | 0,4453 | 0,4555 |
| 2    | 0,4396 | 0,4393 | 0,4460 | 0,4507 | 0,4423 | 0,4452 | 0,4564 |
| 3    | 0,4409 | 0,4407 | 0,4467 | 0,4496 | 0,4439 | 0,4467 | 0,4564 |
| 4    | 0,4366 | 0,4363 | 0,4424 | 0,4459 | 0,4396 | 0,4421 | 0,4524 |
| 5    | 0,4384 | 0,4381 | 0,4439 | 0,4467 | 0,4415 | 0,4440 | 0,4534 |

#### Metriche complessive OOF

| Strategia | Feature |      MAE |     RMSE |     R² | Dev. standard MAE |
| --------- | ------: | -------: | -------: | -----: | ----------------: |
| H         |       5 | 4.979,06 | 7.292,23 | 0,4392 |              3,63 |
| I         |       5 | 4.981,33 | 7.294,52 | 0,4388 |              3,83 |
| J         |       6 | 4.938,23 | 7.254,28 | 0,4450 |              4,58 |
| K         |       5 | 4.878,61 | 7.230,61 | 0,4486 |              5,90 |
| L         |       6 | 4.948,14 | 7.273,90 | 0,4420 |              2,89 |
| M         |       6 | 4.920,28 | 7.256,54 | 0,4447 |              3,79 |
| N         |       8 | 4.814,02 | 7.189,78 | 0,4548 |              5,91 |

La deviazione standard del MAE viene calcolata
mediante np.std() con ddof=0.

#### Previsioni negative per fold

| Fold   |      H |      I |      J |     K |      L |     M |     N |
| ------ | -----: | -----: | -----: | ----: | -----: | ----: | ----: |
| 1      |  2.749 |  2.734 |  2.744 | 1.545 |  2.014 | 1.850 |   819 |
| 2      |  2.708 |  2.715 |  2.700 | 1.493 |  2.022 | 1.832 |   810 |
| 3      |  2.774 |  2.782 |  2.763 | 1.540 |  2.102 | 1.872 |   857 |
| 4      |  2.685 |  2.685 |  2.682 | 1.478 |  2.045 | 1.853 |   825 |
| 5      |  2.791 |  2.786 |  2.787 | 1.549 |  2.087 | 1.922 |   875 |
| Totale | 13.707 | 13.702 | 13.676 | 7.605 | 10.270 | 9.329 | 4.186 |

#### Intervallo delle previsioni OOF

| Strategia | Minimo (USD) | Massimo (USD) | Negative (%) |
| --------- | -----------: | ------------: | -----------: |
| H         |   -45.499,85 |     24.213,15 |       3,0662 |
| I         |   -45.804,90 |     24.693,37 |       3,0651 |
| J         |   -35.052,39 |     26.056,24 |       3,0593 |
| K         |   -12.364,38 |     49.558,11 |       1,7012 |
| L         |   -37.094,21 |     25.948,03 |       2,2974 |
| M         |   -42.074,16 |     26.720,13 |       2,0869 |
| N         |   -18.076,76 |     37.488,91 |       0,9364 |

Le previsioni negative vengono conteggiate
senza applicare correzioni.

#### Riduzione del MAE rispetto a H

| Strategia | Riduzione (USD) | Riduzione (%) |
| --------- | --------------: | ------------: |
| H         |            0,00 |        0,0000 |
| I         |           -2,27 |       -0,0456 |
| J         |           40,83 |        0,8201 |
| K         |          100,45 |        2,0175 |
| L         |           30,92 |        0,6210 |
| M         |           58,78 |        1,1806 |
| N         |          165,04 |        3,3146 |

#### Controllo di riproducibilità

| Controllo                                      |    Risultato |
| ---------------------------------------------- | -----------: |
| MAE precedente E                               | 4.979,06 USD |
| MAE attuale H                                  | 4.979,06 USD |
| Differenza rispetto al riferimento arrotondato |   0,0011 USD |
| Tolleranza                                     |     0,02 USD |

Il controllo è stato superato.

#### Grafici prodotti

| File                                        | Contenuto                          |
| ------------------------------------------- | ---------------------------------- |
| `risultati/prezzo_mediano_per_eta.png`      | Relazione tra età e prezzo mediano |
| `risultati/confronto_nuove_feature.png`     | Confronto MAE e RMSE               |
| `risultati/miglioramento_nuove_feature.png` | Riduzione del MAE rispetto a H     |

I grafici vengono salvati a 200 DPI.

#### Controlli di coerenza

Gli script verificano:

- validità dei formati delle date;
- corrispondenza dell'ordine dei VIN;
- dimensioni delle matrici;
- disponibilità delle età calcolate;
- presenza delle 161 età negative e delle 11.542 età nulle;
- assenza di percorrenze negative;
- assenza di valori infiniti nelle trasformazioni;
- coerenza dei conteggi con gli esperimenti precedenti;
- numero delle caratteristiche prodotte;
- assenza di VIN condivisi nei fold;
- copertura completa delle previsioni OOF;
- riproducibilità della configurazione H;
- mancata modifica della matrice originale.

#### Decisione metodologica

La strategia N viene adottata provvisoriamente
come riferimento per le successive analisi.

La configurazione comprende otto caratteristiche.

La selezione definitiva verrà effettuata
considerando anche le variabili categoriche,
la multicollinearità e il confronto tra algoritmi.

#### Limiti dell'esperimento

L'età viene approssimata mediante
la differenza tra gli anni.

La percorrenza annua rappresenta
una stima dell'intensità di utilizzo.

Il denominatore minimo pari a 1
è una scelta metodologica convenzionale.

Le età negative vengono mantenute
in quanto compatibili con la commercializzazione
anticipata dei modelli, senza poter verificare
la causa per ciascun veicolo.

Le metriche OOF sono utilizzate
per confrontare e selezionare le configurazioni.

Non costituiscono una valutazione finale
indipendente della configurazione selezionata.

Il test set non viene utilizzato nel confronto,
ma era già stato consultato nelle fasi precedenti.

Il dataset filtrato non viene modificato.

### Codifica delle variabili categoriche

La fase comprende quattro script:

- `feature_engineering/verifica_categoriche.py`;
- `feature_engineering/codifica_categoriche.py`;
- `feature_engineering/ottimizzazione_soglia.py`;
- `feature_engineering/verifica_stabilita_numerica.py`.

Gli script vengono eseguiti nell'ordine indicato.

#### Esecuzione degli script

```powershell
# Verifica la cardinalità delle variabili categoriche.
.\.venv\Scripts\python.exe .\feature_engineering\verifica_categoriche.py

# Confronta le configurazioni categoriche.
.\.venv\Scripts\python.exe -u .\feature_engineering\codifica_categoriche.py

# Ottimizza la frequenza minima delle categorie.
.\.venv\Scripts\python.exe -u .\feature_engineering\ottimizzazione_soglia.py

# Verifica la sensibilità alla tolleranza numerica.
.\.venv\Scripts\python.exe -u .\feature_engineering\verifica_stabilita_numerica.py
```

Il parametro -u consente di visualizzare
immediatamente gli aggiornamenti nel terminale.

Non sono richieste nuove dipendenze.

#### Librerie e componenti utilizzati

| Componente          | Utilizzo                                |
| ------------------- | --------------------------------------- |
| csv                 | Lettura del dataset                     |
| collections.Counter | Conteggio delle categorie               |
| json                | Serializzazione delle categorie         |
| time.perf_counter   | Misurazione dei tempi                   |
| NumPy               | Gestione delle matrici                  |
| BaseEstimator       | Costruzione dell'encoder personalizzato |
| TransformerMixin    | Integrazione dell'encoder               |
| SimpleImputer       | Imputazione numerica                    |
| FunctionTransformer | Costruzione delle feature numeriche     |
| StandardScaler      | Standardizzazione                       |
| OneHotEncoder       | Codifica categorica                     |
| ColumnTransformer   | Combinazione dei preprocessori          |
| LinearRegression    | Regressione                             |
| GroupKFold          | Cross-validation per VIN                |
| Matplotlib          | Produzione dei grafici                  |

#### Suddivisione del dataset

| Controllo                         |  Valore |
| --------------------------------- | ------: |
| Vendite complessive               | 558.799 |
| VIN complessivi                   | 550.284 |
| VIN training                      | 440.227 |
| VIN test                          | 110.057 |
| Vendite training                  | 447.030 |
| Vendite test                      | 111.769 |
| VIN condivisi                     |       0 |
| Numero di fold                    |       5 |
| Vendite di addestramento per fold | 357.624 |
| Vendite di validazione per fold   |  89.406 |

La suddivisione viene recuperata mediante
le funzioni già sviluppate
negli esperimenti precedenti.

#### Script verifica_categoriche.py

Lo script effettua una verifica preliminare
delle variabili categoriche sul training set.

Non esegue il One-Hot Encoding
e non addestra modelli.

| Funzione                       | Descrizione                                                |
| ------------------------------ | ---------------------------------------------------------- |
| normalizza_categoria           | Rimuove gli spazi esterni e uniforma le maiuscole          |
| leggi_categoriche              | Legge le variabili categoriche e verifica l'ordine dei VIN |
| costruisci_categorie_composte  | Costruisce marca-modello e marca-modello-allestimento      |
| analizza_cardinalita           | Calcola categorie distinte e valori mancanti               |
| analizza_categorie_frequenti   | Mostra le categorie più rappresentate                      |
| analizza_categorie_rare        | Confronta le soglie diagnostiche                           |
| analizza_categorie_sconosciute | Verifica le categorie non osservate nei fold               |
| stima_dimensionalita           | Stima il numero di colonne e il costo delle matrici        |

Le celle vuote vengono rappresentate mediante None.

Le categorie composte vengono rappresentate
mediante tuple per evitare ambiguità
tra le denominazioni.

#### Cardinalità delle variabili

| Variabile          | Disponibili | Mancanti | Categorie |
| ------------------ | ----------: | -------: | --------: |
| make               |     438.858 |    8.172 |        65 |
| model              |     438.776 |    8.254 |       841 |
| body               |     436.539 |   10.491 |        45 |
| transmission       |     394.780 |   52.250 |         2 |
| state              |     447.030 |        0 |        38 |
| trim               |     438.582 |    8.448 |     1.827 |
| marca_modello      |     438.776 |    8.254 |       883 |
| marca_modello_trim |     438.500 |    8.530 |     3.965 |

#### Categorie rare

Le frequenze minime diagnostiche utilizzate
sono 5, 10, 20, 50 e 100.

Una categoria viene considerata rara
se la sua frequenza è strettamente inferiore
alla soglia considerata.

| Soglia | Coppie marca-modello rare | Vendite interessate (%) | Combinazioni marca-modello-trim rare | Vendite interessate (%) |
| ------ | ------------------------: | ----------------------: | -----------------------------------: | ----------------------: |
| 5      |                       159 |                  0,0711 |                                1.121 |                  0,5211 |
| 10     |                       230 |                  0,1789 |                                1.607 |                  1,2625 |
| 20     |                       297 |                  0,3952 |                                2.113 |                  2,8438 |
| 50     |                       417 |                  1,2881 |                                2.780 |                  7,6094 |
| 100    |                       500 |                  2,6098 |                                3.178 |                 14,0404 |

Le percentuali sono calcolate
sulle osservazioni con categoria disponibile.

#### Categorie sconosciute nella cross-validation

| Variabile          | Vendite con categorie sconosciute | Quota (%) |
| ------------------ | --------------------------------: | --------: |
| make               |                                 8 |    0,0018 |
| model              |                                63 |    0,0144 |
| body               |                                 2 |    0,0005 |
| transmission       |                                 0 |    0,0000 |
| state              |                                 0 |    0,0000 |
| trim               |                               283 |    0,0645 |
| marca_modello      |                                84 |    0,0191 |
| marca_modello_trim |                               545 |    0,1243 |

Le categorie sconosciute vengono individuate
confrontando le categorie disponibili
nella validazione con quelle osservate
nell'addestramento del rispettivo fold.

#### Stima della dimensionalità

| Soglia | Colonne complessive stimate | Memoria densa (GiB) |
| ------ | --------------------------: | ------------------: |
| 1      |                       5.012 |             16,6931 |
| 5      |                       3.722 |             12,3966 |
| 10     |                       3.162 |             10,5315 |
| 20     |                       2.578 |              8,5864 |
| 50     |                       1.781 |              5,9319 |
| 100    |                       1.294 |              4,3098 |

La memoria densa viene stimata mediante:

numero*righe * numero*colonne * 8 byte.

La memoria CSR viene stimata considerando:

- 8 byte per valore float64;
- 4 byte per indice di colonna;
- 4 byte per puntatore di riga.

La stima massima della memoria CSR
è pari a circa 73,33 MiB.

Le stime non comprendono le strutture
temporanee e la memoria dell'algoritmo.

La dimensionalità stimata sul training completo
può differire da quella effettiva dei singoli fold.

#### Script codifica_categoriche.py

Lo script confronta otto configurazioni
delle variabili categoriche.

La frequenza minima iniziale è pari a 20.

Vengono mantenute le otto feature numeriche
della strategia N.

#### Serializzazione delle categorie

La funzione serializza_categoria()
rappresenta le categorie mediante stringhe.

Le categorie realmente osservate vengono
serializzate mediante JSON
e precedute dal prefisso categoria:.

Sono riservate due etichette:

- **MANCANTE**;
- **RARA_O_SCONOSCIUTA**.

La serializzazione impedisce collisioni
tra le categorie originali
e le etichette riservate.

#### Encoder personalizzato

La classe EncoderCategorieRare eredita
da BaseEstimator e TransformerMixin.

| Metodo    | Operazione                                            |
| --------- | ----------------------------------------------------- |
| fit       | Apprende le categorie frequenti e la codifica One-Hot |
| raggruppa | Applica le regole di raggruppamento apprese           |
| transform | Produce la matrice sparsa delle categorie             |

Le categorie frequenti vengono individuate
esclusivamente sui dati di addestramento.

I valori mancanti non partecipano
al raggruppamento delle categorie rare.

Le categorie sconosciute vengono associate
alla categoria rara o sconosciuta.

L'encoder riserva sempre entrambe
le categorie speciali.

Qualora una categoria speciale non sia presente
nell'addestramento, il modello non può
apprenderne un effetto specifico.

OneHotEncoder utilizza:

- categories definite dall'encoder personalizzato;
- handle_unknown="ignore";
- sparse_output=True;
- dtype=np.float64.

#### Matrice di ingresso

La funzione prepara_matrice()
unisce le informazioni numeriche
e categoriche in una matrice di tipo object.

La matrice contiene 12 colonne:

1. year;
2. odometer trattato;
3. condition_score;
4. odometer_sospetto;
5. condition_mancante;
6. anno_vendita;
7. make;
8. marca_modello;
9. body;
10. transmission;
11. state;
12. marca_modello_trim.

Le prime sei colonne consentono di costruire
le otto feature numeriche della strategia N.

#### Pipeline numerica

```python
# Imputa i valori mancanti, costruisce le feature
# derivate e standardizza le caratteristiche numeriche.
return make_pipeline(
    SimpleImputer(strategy="median"),

    FunctionTransformer(
        trasforma_feature,
        kw_args={"strategia": "N"},
        validate=True
    ),

    StandardScaler()
)
```

#### Preprocessore complessivo

La funzione crea_preprocessore()
utilizza ColumnTransformer
per combinare i due rami.

Il parametro sparse_threshold è pari a 1.0.

Le colonne non selezionate vengono escluse
mediante remainder="drop".

Le configurazioni comprendenti variabili
categoriche vengono verificate
per assicurare che la matrice sia sparsa.

#### Configurazioni sperimentali

| Strategia | Variabili categoriche                                              |
| --------- | ------------------------------------------------------------------ |
| O         | Nessuna                                                            |
| P         | make                                                               |
| Q         | make, marca_modello                                                |
| R         | body                                                               |
| S         | transmission                                                       |
| T         | state                                                              |
| U         | make, marca_modello, body, transmission, state                     |
| V         | make, marca_modello, body, transmission, state, marca_modello_trim |

La regressione utilizzata nell'esperimento
iniziale è LinearRegression(tol=1e-8).

#### Metriche OOF delle configurazioni

| Strategia | Feature medie |      MAE |     RMSE |     R² |
| --------- | ------------: | -------: | -------: | -----: |
| O         |           8,0 | 4.814,02 | 7.189,78 | 0,4548 |
| P         |          55,0 | 4.071,55 | 5.975,57 | 0,6234 |
| Q         |         623,8 | 2.614,07 | 4.029,93 | 0,8287 |
| R         |          44,8 | 4.202,41 | 6.456,46 | 0,5604 |
| S         |          12,0 | 4.810,03 | 7.185,61 | 0,4555 |
| T         |          47,0 | 4.780,98 | 7.135,09 | 0,4631 |
| U         |         703,6 | 2.535,88 | 3.921,08 | 0,8378 |
| V         |       2.373,6 | 1.958,40 | 3.263,49 | 0,8877 |

MAE e RMSE sono espressi in USD.

#### Previsioni negative

| Strategia | Numero |
| --------- | -----: |
| O         |  4.186 |
| P         | 12.972 |
| Q         | 19.628 |
| R         | 12.654 |
| S         |  4.191 |
| T         |  5.251 |
| U         | 19.640 |
| V         | 12.354 |

Le previsioni negative vengono conteggiate
senza applicare correzioni.

#### Dettaglio della strategia V

| Fold | MAE (USD) |
| ---- | --------: |
| 1    |  1.960,30 |
| 2    |  1.953,68 |
| 3    |  1.958,91 |
| 4    |  1.962,90 |
| 5    |  1.956,20 |

| Statistica              |   Valore |
| ----------------------- | -------: |
| Feature minime          |    2.371 |
| Feature massime         |    2.378 |
| Feature medie           |  2.373,6 |
| Densità media           |  0,5898% |
| Deviazione standard MAE | 3,20 USD |

Il controllo di riproducibilità
della strategia O rispetto alla N
è stato superato.

#### Script ottimizzazione_soglia.py

Lo script riutilizza la preparazione
delle caratteristiche e la valutazione
implementate in codifica_categoriche.py.

La funzione prepara_training()
ricostruisce il medesimo training set.

La funzione valuta_soglia()
valuta la strategia V
con una specifica frequenza minima.

Il tempo viene misurato mediante perf_counter().

Le frequenze minime considerate sono:

1, 5, 10, 20, 50 e 100.

La soglia 20 viene valutata per prima
per verificare la riproducibilità
del precedente esperimento.

#### Controllo di riproducibilità della soglia 20

| Controllo                                      |       Valore |
| ---------------------------------------------- | -----------: |
| MAE precedente                                 | 1.958,40 USD |
| MAE riprodotto                                 | 1.958,40 USD |
| Differenza rispetto al riferimento arrotondato |   0,0014 USD |
| Tolleranza ammessa                             |     0,02 USD |
| Feature minime                                 |        2.371 |
| Feature massime                                |        2.378 |
| Feature medie                                  |      2.373,6 |

Il controllo è stato superato.

#### Risultati dell'ottimizzazione

| Soglia | Feature medie |      MAE |     RMSE |     R² | Negative | Tempo (s) |
| ------ | ------------: | -------: | -------: | -----: | -------: | --------: |
| 1      |       4.900,8 | 1.876,43 | 2.970,23 | 0,9070 |   10.766 |    269,29 |
| 5      |       3.554,2 | 1.891,50 | 3.036,52 | 0,9028 |   11.158 |    243,77 |
| 10     |       2.974,6 | 1.911,95 | 3.114,38 | 0,8977 |   11.519 |    208,32 |
| 20     |       2.373,6 | 1.958,40 | 3.263,49 | 0,8877 |   12.354 |    186,44 |
| 50     |       1.623,4 | 2.057,74 | 3.482,88 | 0,8721 |   14.071 |    122,07 |
| 100    |       1.155,6 | 2.209,78 | 3.749,60 | 0,8517 |   16.026 |    112,68 |

Sono state addestrate complessivamente
30 regressioni lineari.

Il tempo totale delle valutazioni
è pari a circa 1.142,58 secondi.

La soglia 1 produce il MAE minimo.

La soglia 5 viene selezionata
come compromesso tra accuratezza,
dimensionalità e costo computazionale.

#### Script verifica_stabilita_numerica.py

Lo script valuta la sensibilità
delle prestazioni alla tolleranza
del risolutore della regressione lineare.

| Parametro                 | Valore     |
| ------------------------- | ---------- |
| Strategia                 | V          |
| Frequenza minima          | 5          |
| Tolleranza di riferimento | 1e-8       |
| Tolleranze alternative    | 1e-6, 1e-4 |
| Fold                      | 5          |

La configurazione di riferimento
non viene nuovamente addestrata.

I risultati precedenti vengono conservati
nelle strutture RIFERIMENTO
e MAE_FOLD_RIFERIMENTO.

#### Riutilizzo del preprocessing

Per ciascun fold viene costruito
un unico preprocessore mediante:

```python
# Costruisce il preprocessore della strategia V
# utilizzando la frequenza minima selezionata.
preprocessore = crea_preprocessore(
    "V",
    5
)

# Apprende tutte le trasformazioni
# esclusivamente sui dati di addestramento.
X_train = preprocessore.fit_transform(
    X[indici_train]
)

# Trasforma le osservazioni di validazione
# utilizzando i parametri già appresi.
X_val = preprocessore.transform(
    X[indici_val]
)
```

Le stesse matrici vengono riutilizzate
per entrambe le tolleranze alternative.

Vengono eseguite cinque operazioni
complete di preprocessing
e dieci nuovi addestramenti.

#### Dimensionalità delle matrici

| Fold | Feature | Densità (%) | Preprocessing (s) |
| ---- | ------: | ----------: | ----------------: |
| 1    |   3.554 |      0,3939 |              2,00 |
| 2    |   3.554 |      0,3939 |              1,94 |
| 3    |   3.553 |      0,3940 |              1,91 |
| 4    |   3.557 |      0,3936 |              1,95 |
| 5    |   3.553 |      0,3940 |              1,94 |

La dimensionalità media è pari a 3.554,2.

Il controllo di coerenza con
il precedente esperimento è stato superato.

#### Risultati MAE dei singoli fold

| Fold |     1e-8 |     1e-6 |     1e-4 |
| ---- | -------: | -------: | -------: |
| 1    | 1.895,69 | 1.895,63 | 1.900,64 |
| 2    | 1.884,01 | 1.884,08 | 1.890,52 |
| 3    | 1.894,16 | 1.894,13 | 1.900,28 |
| 4    | 1.894,21 | 1.894,30 | 1.901,13 |
| 5    | 1.889,43 | 1.889,42 | 1.896,71 |

#### Risultati RMSE dei nuovi addestramenti

| Fold |     1e-6 |     1e-4 |
| ---- | -------: | -------: |
| 1    | 3.072,16 | 3.074,84 |
| 2    | 2.992,30 | 3.017,57 |
| 3    | 3.027,82 | 3.041,66 |
| 4    | 3.068,08 | 3.090,20 |
| 5    | 3.021,48 | 3.038,55 |

#### Risultati R² dei nuovi addestramenti

| Fold |   1e-6 |   1e-4 |
| ---- | -----: | -----: |
| 1    | 0,9000 | 0,8998 |
| 2    | 0,9056 | 0,9040 |
| 3    | 0,9033 | 0,9024 |
| 4    | 0,9013 | 0,8999 |
| 5    | 0,9036 | 0,9025 |

#### Previsioni negative per fold

| Fold   |   1e-6 |   1e-4 |
| ------ | -----: | -----: |
| 1      |  2.182 |  2.203 |
| 2      |  2.277 |  2.301 |
| 3      |  2.238 |  2.241 |
| 4      |  2.194 |  2.203 |
| 5      |  2.265 |  2.285 |
| Totale | 11.156 | 11.233 |

#### Metriche complessive OOF

| Tolleranza |      MAE |     RMSE |     R² | Dev. standard MAE | Negative |
| ---------- | -------: | -------: | -----: | ----------------: | -------: |
| 1e-8       | 1.891,50 | 3.036,52 | 0,9028 |              4,30 |   11.158 |
| 1e-6       | 1.891,51 | 3.036,52 | 0,9028 |              4,27 |   11.156 |
| 1e-4       | 1.897,86 | 3.052,68 | 0,9017 |              3,99 |   11.233 |

#### Intervallo delle previsioni

| Tolleranza | Prezzo minimo previsto | Prezzo massimo previsto |
| ---------- | ---------------------: | ----------------------: |
| 1e-6       |             -13.038,71 |              159.959,98 |
| 1e-4       |             -13.043,86 |              159.025,65 |

I valori sono espressi in USD.

#### Tempi di addestramento per fold

| Fold | 1e-6 (s) | 1e-4 (s) |
| ---- | -------: | -------: |
| 1    |    17,74 |     3,19 |
| 2    |    20,90 |     3,28 |
| 3    |    20,26 |     3,12 |
| 4    |    19,65 |     3,42 |
| 5    |    18,76 |     3,20 |

#### Tempi complessivi

| Operazione                             | 1e-6 (s) | 1e-4 (s) |
| -------------------------------------- | -------: | -------: |
| Preprocessing                          |     9,74 |     9,74 |
| Addestramento                          |    97,31 |    16,21 |
| Previsione                             |     0,01 |     0,01 |
| Totale stimato per esecuzione autonoma |   107,06 |    25,96 |

Il tempo effettivo complessivo
delle nuove valutazioni,
con preprocessing condiviso,
è pari a 124,31 secondi.

Il preprocessing viene conteggiato
per entrambe le configurazioni
nel confronto delle esecuzioni autonome,
ma viene materialmente effettuato
una sola volta per ciascun fold.

#### Confronto rispetto alla tolleranza 1e-8

| Tolleranza | Aumento MAE (USD) | Aumento MAE (%) | Risparmio tempo (%) |
| ---------- | ----------------: | --------------: | ------------------: |
| 1e-8       |              0,00 |          0,0000 |                0,00 |
| 1e-6       |              0,01 |          0,0006 |               56,08 |
| 1e-4       |              6,36 |          0,3360 |               89,35 |

Le percentuali vengono calcolate
utilizzando i risultati numerici
prima dell'arrotondamento per la stampa.

#### Grafici prodotti

| File                                                | Contenuto                                    |
| --------------------------------------------------- | -------------------------------------------- |
| `risultati/confronto_variabili_categoriche.png`     | Confronto delle metriche delle strategie O-V |
| `risultati/miglioramento_variabili_categoriche.png` | Riduzione del MAE rispetto a O               |
| `risultati/dimensionalita_one_hot.png`              | Numero medio di feature per strategia        |
| `risultati/confronto_soglie_categoriche.png`        | Confronto delle metriche per soglia          |
| `risultati/miglioramento_soglie_categoriche.png`    | Riduzione del MAE rispetto alla soglia 20    |
| `risultati/compromesso_soglie_categoriche.png`      | Relazione tra errore e dimensionalità        |
| `risultati/tempi_soglie_categoriche.png`            | Tempi di calcolo per soglia                  |
| `risultati/confronto_tolleranze_numeriche.png`      | Confronto delle metriche per tolleranza      |
| `risultati/tempi_tolleranze_numeriche.png`          | Tempi di calcolo per tolleranza              |

Tutti i grafici vengono salvati a 200 DPI.

#### Controlli di coerenza

Gli script verificano:

- corrispondenza dell'ordine dei VIN;
- numerosità del dataset;
- numerosità del training set;
- assenza di VIN condivisi tra i gruppi;
- corrispondenza delle dimensioni delle matrici;
- assenza di valori infiniti nelle feature;
- mantenimento della rappresentazione sparsa;
- copertura completa delle previsioni OOF;
- riproducibilità della strategia numerica N;
- riproducibilità della soglia 20;
- coerenza della dimensionalità con soglia 5.

#### Riepilogo degli addestramenti

| Esperimento                   | Modelli addestrati |
| ----------------------------- | -----------------: |
| Confronto delle strategie O-V |                 40 |
| Ottimizzazione delle soglie   |                 30 |
| Verifica delle tolleranze     |                 10 |
| Totale                        |                 80 |

#### Configurazione selezionata

| Parametro                       | Valore       |
| ------------------------------- | ------------ |
| Strategia                       | V            |
| Frequenza minima                | 5            |
| Tolleranza                      | 1e-6         |
| Feature numeriche               | 8            |
| Feature categoriche di ingresso | 6            |
| Feature complessive medie       | 3.554,2      |
| MAE OOF                         | 1.891,51 USD |
| RMSE OOF                        | 3.036,52 USD |
| R² OOF                          | 0,9028       |

La configurazione costituisce il riferimento
per le successive fasi di feature engineering.

Gli script precedenti mantengono
i parametri originari,
per preservare la riproducibilità
degli esperimenti già effettuati.

#### Limiti metodologici

Il confronto delle soglie e delle tolleranze
viene effettuato sul training set.

Le metriche OOF sono utilizzate
per la selezione delle configurazioni.

Il test set non viene utilizzato
nei presenti esperimenti,
ma era già stato consultato
nelle precedenti fasi del progetto.

Il confronto dei tempi è indicativo
e non costituisce un benchmark rigoroso.

La verifica delle tolleranze non certifica
formalmente la convergenza del risolutore.

Le dipendenze lineari tra feature numeriche
e categoriche saranno approfondite
nella successiva analisi della multicollinearità.

Il dataset filtrato non è stato modificato.

### Analisi e riduzione della multicollinearità

La fase di analisi e riduzione della multicollinearità comprende tre script:

- `feature_engineering/analisi_multicollinearita.py`
- `feature_engineering/riduzione_multicollinearita_numerica.py`
- `feature_engineering/riduzione_multicollinearita_categorica.py`

L'obiettivo consiste nell'individuare le dipendenze lineari tra le caratteristiche e valutare rappresentazioni alternative senza compromettere l'accuratezza predittiva.

#### Configurazione sperimentale

| Parametro                         | Valore                      |
| --------------------------------- | --------------------------- |
| Dataset                           | `dati/vendite_filtrate.csv` |
| Vendite complessive               | 558.799                     |
| Vendite training                  | 447.030                     |
| Vendite test                      | 111.769                     |
| VIN training                      | 440.227                     |
| VIN test                          | 110.057                     |
| VIN condivisi                     | 0                           |
| Validazione                       | GroupKFold                  |
| Numero di fold                    | 5                           |
| Vendite di addestramento per fold | 357.624                     |
| Vendite di validazione per fold   | 89.406                      |
| Frequenza minima delle categorie  | 5                           |
| Tolleranza numerica               | 1e-6                        |
| Modello                           | LinearRegression            |
| Metrica principale                | MAE OOF                     |

Il test set non viene utilizzato per confrontare o selezionare le rappresentazioni alternative.

#### Analisi della multicollinearità

Script:

`feature_engineering/analisi_multicollinearita.py`

Comando di esecuzione:

```powershell
# Esegue l'analisi diagnostica della multicollinearità.
.\.venv\Scripts\python.exe .\feature_engineering\analisi_multicollinearita.py
```

Il preprocessore della strategia V viene addestrato sull'intero training set per finalità diagnostiche.

La matrice ottenuta comprende:

| Indicatore                  |  Valore |
| --------------------------- | ------: |
| Osservazioni                | 447.030 |
| Caratteristiche numeriche   |       8 |
| Caratteristiche categoriche |   3.716 |
| Caratteristiche complessive |   3.724 |
| Densità della matrice       | 0,3759% |
| Colonne categoriche nulle   |       3 |

La matrice complessiva viene mantenuta in formato sparso.

Soltanto il blocco delle otto caratteristiche numeriche viene rappresentato in formato denso per effettuare le analisi diagnostiche.

Le operazioni comprendono:

1. Calcolo della matrice di correlazione di Pearson.
2. Individuazione delle coppie con correlazione assoluta almeno pari a 0,80.
3. Calcolo del VIF mediante otto regressioni ausiliarie.
4. Analisi dei valori singolari del blocco numerico.
5. Calcolo del rango e del numero di condizionamento.
6. Individuazione delle colonne categoriche completamente nulle.
7. Verifica delle dipendenze dei blocchi One-Hot rispetto all'intercetta.
8. Analisi delle dipendenze gerarchiche tra marca, modello e allestimento.

Il numero di condizionamento del blocco numerico standardizzato, comprendente l'intercetta, viene calcolato come rapporto tra il valore singolare massimo e quello minimo.

| Indicatore numerico        | Risultato |
| -------------------------- | --------: |
| Colonne inclusa intercetta |         9 |
| Rango                      |         9 |
| Numero di condizionamento  | 17,942772 |
| VIF massimo                |   62,5505 |
| VIF infiniti               |         0 |

Sono state individuate almeno nove dipendenze lineari esatte nella matrice complessiva comprendente l'intercetta.

Non viene calcolato il rango esatto della matrice complessiva.

#### Riduzione della multicollinearità numerica

Script:

`feature_engineering/riduzione_multicollinearita_numerica.py`

Comando di esecuzione:

```powershell
# Confronta le rappresentazioni numeriche alternative.
.\.venv\Scripts\python.exe -u .\feature_engineering\riduzione_multicollinearita_numerica.py
```

Configurazioni confrontate:

| Strategia | Trasformazione                            |
| --------- | ----------------------------------------- |
| W         | Rappresentazione numerica originale       |
| X         | Quadrato dell'età centrata                |
| Y         | Interazione tra età e condizione centrate |
| Z         | Quadrato centrato e interazione centrata  |

Il codice riutilizza le funzioni già implementate negli script di gestione delle percorrenze, preparazione del training, codifica categorica, generazione delle nuove caratteristiche e analisi della multicollinearità.

Le caratteristiche numeriche originali vengono recuperate mediante la trasformazione inversa dello StandardScaler già addestrato.

Prima della costruzione delle rappresentazioni alternative vengono verificati:

- La presenza delle otto caratteristiche numeriche.
- La validità dei valori recuperati.
- La corrispondenza del termine quadratico con il quadrato dell'età.
- La corrispondenza dell'interazione con il prodotto tra età e condizione.

Per ciascun fold viene eseguito un unico preprocessing iniziale.

Il blocco categorico viene mantenuto invariato e riutilizzato per tutte le rappresentazioni numeriche.

La centratura utilizza esclusivamente le medie dell'insieme di addestramento del fold.

La successiva standardizzazione viene appresa sul training e applicata alla validazione senza ricalcolare i parametri.

I blocchi numerici e categorici vengono uniti mediante matrici sparse CSR.

La strategia W recupera le metriche predittive dell'esperimento precedente, evitando un nuovo addestramento.

Sono stati addestrati 15 nuovi modelli predittivi, corrispondenti alle strategie X, Y e Z nei cinque fold.

Sono state inoltre effettuate 32 regressioni ausiliarie per il confronto dei VIF.

#### Risultati diagnostici della centratura

| Feature            |       W |       X |       Y |       Z |
| ------------------ | ------: | ------: | ------: | ------: |
| eta_veicolo        | 62,5505 | 30,2090 | 34,7604 | 12,4665 |
| log_odometer       |  7,3245 |  7,3245 |  7,3245 |  7,3245 |
| condition_score    |  3,7107 |  3,7107 |  1,5193 |  1,5193 |
| odometer_sospetto  |  1,0165 |  1,0165 |  1,0165 |  1,0165 |
| condition_mancante |  1,0784 |  1,0784 |  1,0784 |  1,0784 |
| percorrenza_annua  |  3,2418 |  3,2418 |  3,2418 |  3,2418 |
| eta_quadrato       | 19,7557 |  3,9913 | 19,7557 |  3,9913 |
| eta_condizione     | 12,1210 | 12,1210 |  1,8512 |  1,8512 |

| Strategia | VIF massimo | VIF ≥ 5 | VIF ≥ 10 | Condizionamento |
| --------- | ----------: | ------: | -------: | --------------: |
| W         |     62,5505 |       4 |        3 |         17,9428 |
| X         |     30,2090 |       3 |        2 |         11,9297 |
| Y         |     34,7604 |       3 |        2 |         13,6327 |
| Z         |     12,4665 |       2 |        1 |          8,1271 |

Il controllo di riproducibilità verifica che il VIF dell'età e il numero di condizionamento della configurazione W coincidano, entro la tolleranza prevista, con i risultati dell'analisi diagnostica precedente.

#### Risultati predittivi della centratura

| Strategia | Feature medie |  MAE OOF | RMSE OOF | R² OOF | Dev. MAE | Negative | Tempo (s) |
| --------- | ------------: | -------: | -------: | -----: | -------: | -------: | --------: |
| W         |       3.554,2 | 1.891,51 | 3.036,52 | 0,9028 |     4,27 |   11.156 |    107,06 |
| X         |       3.554,2 | 1.891,51 | 3.036,52 | 0,9028 |     4,27 |   11.155 |    110,35 |
| Y         |       3.554,2 | 1.891,51 | 3.036,52 | 0,9028 |     4,28 |   11.161 |    111,32 |
| Z         |       3.554,2 | 1.891,51 | 3.036,52 | 0,9028 |     4,28 |   11.154 |    109,96 |

MAE e RMSE sono espressi in USD.

Il numero medio di caratteristiche coincide con quello della configurazione precedente.

La strategia Z viene selezionata come rappresentazione numerica per gli esperimenti successivi.

Le medie utilizzate per costruire le caratteristiche centrate non vengono memorizzate come costanti della pipeline, ma vengono apprese separatamente durante ogni addestramento.

#### Riduzione della multicollinearità categorica

Script:

`feature_engineering/riduzione_multicollinearita_categorica.py`

Comando di esecuzione:

```powershell
# Confronta le rappresentazioni categoriche alternative.
.\.venv\Scripts\python.exe -u .\feature_engineering\riduzione_multicollinearita_categorica.py
```

Il codice mantiene la rappresentazione numerica Z e riutilizza il preprocessore categorico della strategia V.

| Strategia | Blocchi eliminati     | Colonne nulle eliminate | Categorie di riferimento eliminate |
| --------- | --------------------- | ----------------------- | ---------------------------------- |
| AA        | Nessuno               | No                      | No                                 |
| AB        | Nessuno               | Sì                      | Sì                                 |
| AC        | Marca                 | No                      | No                                 |
| AD        | Marca e marca-modello | No                      | No                                 |
| AE        | Marca e marca-modello | Sì                      | Sì                                 |

La selezione delle colonne viene effettuata direttamente sulla matrice sparsa.

Il codice individua i blocchi categorici mediante le categorie dell'encoder addestrato.

Per ciascun blocco:

1. Calcola le frequenze delle categorie sul training.
2. Individua le colonne completamente nulle.
3. Verifica che ciascuna osservazione di training abbia una sola categoria attiva.
4. Seleziona la categoria attiva più frequente come riferimento.
5. Determina gli indici delle colonne da mantenere.

Gli stessi indici vengono successivamente applicati alla matrice di validazione.

Non vengono apprese informazioni dalle osservazioni di validazione.

Le matrici categoriche vengono gestite in formato CSC per agevolare la selezione delle colonne. Le matrici finali utilizzate per addestrare la regressione vengono costruite in formato CSR.

#### Categorie di riferimento

Le categorie di riferimento sono risultate identiche nei cinque fold.

| Blocco             | Categoria di riferimento |
| ------------------ | ------------------------ |
| make               | ford                     |
| marca_modello      | nissan, altima           |
| body               | sedan                    |
| transmission       | automatic                |
| state              | fl                       |
| marca_modello_trim | nissan, altima, 2.5 s    |

In ciascun fold sono state individuate tre colonne categoriche nulle:

- Una nel blocco transmission.
- Due nel blocco state.

La strategia AB elimina complessivamente nove colonne in ogni fold.

Le categorie di riferimento e le colonne nulle vengono determinate automaticamente dal codice e non sono impostate come costanti.

#### Riutilizzo del preprocessing

Per contenere il costo computazionale viene eseguito un solo preprocessing completo per ciascun fold.

Il blocco numerico centrato e quello categorico vengono riutilizzati nelle quattro nuove configurazioni AB, AC, AD e AE.

La strategia AA recupera le metriche aggregate della precedente strategia Z.

Sono stati pertanto eseguiti:

| Operazione                           | Numero |
| ------------------------------------ | -----: |
| Fold                                 |      5 |
| Nuove strategie                      |      4 |
| Nuovi addestramenti                  |     20 |
| Operazioni complete di preprocessing |      5 |

Il tempo effettivo complessivo delle nuove valutazioni è stato pari a 299,99 secondi.

#### Risultati delle rappresentazioni categoriche

| Strategia | Feature medie | Eliminate |  MAE OOF | RMSE OOF | R² OOF | Dev. MAE | Negative | Tempo (s) |
| --------- | ------------: | --------: | -------: | -------: | -----: | -------: | -------: | --------: |
| AA        |       3.554,2 |         0 | 1.891,51 | 3.036,52 | 0,9028 |     4,28 |   11.154 |    109,96 |
| AB        |       3.545,2 |         9 | 1.891,52 | 3.036,56 | 0,9028 |     4,22 |   11.157 |    111,52 |
| AC        |       3.498,2 |        56 | 1.911,55 | 3.117,62 | 0,8975 |     5,48 |   11.439 |     99,05 |
| AD        |       2.795,6 |     758,6 | 1.949,22 | 3.276,86 | 0,8868 |     3,58 |   11.722 |     54,11 |
| AE        |       2.788,6 |     765,6 | 1.949,16 | 3.276,72 | 0,8868 |     3,58 |   11.719 |     67,00 |

MAE e RMSE sono espressi in USD.

| Strategia | Aumento MAE (%) | Riduzione feature (%) | Risparmio tempo (%) |
| --------- | --------------: | --------------------: | ------------------: |
| AA        |               0 |                     0 |                   0 |
| AB        |          0,0006 |                0,2532 |               -1,41 |
| AC        |          1,0596 |                1,5756 |                9,92 |
| AD        |          3,0508 |               21,3438 |               50,79 |
| AE        |          3,0476 |               21,5407 |               39,07 |

I tempi delle singole configurazioni rappresentano il costo equivalente di una valutazione autonoma, attribuendo a ciascuna strategia anche il preprocessing condiviso.

La somma dei tempi delle configurazioni non coincide pertanto con il tempo effettivo complessivo dell'esperimento.

#### Analisi degli errori per supporto categorico

Il supporto di ciascuna osservazione viene determinato mediante la frequenza della categoria codificata di marca-modello-allestimento nell'insieme di addestramento del fold.

La soglia diagnostica utilizzata è pari a 20.

| Gruppo                  | Vendite |
| ----------------------- | ------: |
| Supporto nullo          |       0 |
| Supporto da 1 a 20      |  14.550 |
| Supporto superiore a 20 | 432.480 |
| Totale                  | 447.030 |

| Strategia | MAE supporto 1–20 | MAE supporto superiore a 20 |
| --------- | ----------------: | --------------------------: |
| AB        |          1.706,07 |                    1.897,76 |
| AC        |          1.731,16 |                    1.917,62 |
| AD        |          1.726,21 |                    1.956,72 |
| AE        |          1.725,86 |                    1.956,67 |

Il supporto riguarda la categoria codificata dopo il raggruppamento delle categorie rare e non necessariamente la frequenza della denominazione originale.

AA non viene inclusa nell'analisi per supporto, poiché le sue previsioni OOF individuali non sono disponibili.

#### Controlli di coerenza

Durante gli esperimenti vengono verificati:

- La separazione dei VIN tra addestramento e validazione.
- La riproducibilità delle dimensioni della configurazione di riferimento.
- La corretta associazione delle colonne ai blocchi categorici.
- L'assenza di colonne duplicate nella selezione.
- La corrispondenza tra colonne eliminate e dimensionalità risultante.
- La coerenza delle matrici di training e validazione.
- La presenza di valori finiti nelle matrici.
- La presenza di previsioni finite.
- La validazione di ciascuna osservazione esattamente una volta.
- La completezza delle previsioni out-of-fold.
- La corretta suddivisione delle osservazioni per supporto categorico.

Il dataset filtrato non viene modificato.

#### Grafici prodotti

Tutti i grafici vengono salvati nella cartella `risultati/` a 200 DPI.

| File                                       | Contenuto                                               |
| ------------------------------------------ | ------------------------------------------------------- |
| `correlazione_feature_numeriche.png`       | Correlazioni delle feature numeriche                    |
| `vif_feature_numeriche.png`                | VIF delle feature numeriche                             |
| `dipendenze_gerarchiche_categoriche.png`   | Dipendenze tra marca, modello e allestimento            |
| `confronto_vif_centratura.png`             | Confronto dei VIF delle strategie W, X, Y e Z           |
| `condizionamento_feature_centrate.png`     | Confronto del condizionamento numerico                  |
| `prestazioni_feature_centrate.png`         | MAE e RMSE dopo la centratura                           |
| `tempi_feature_centrate.png`               | Costo computazionale delle rappresentazioni numeriche   |
| `prestazioni_riduzione_categoriche.png`    | MAE e RMSE delle strategie AA–AE                        |
| `dimensionalita_riduzione_categoriche.png` | Numero medio di feature                                 |
| `compromesso_riduzione_categoriche.png`    | Compromesso tra accuratezza e dimensionalità            |
| `tempi_riduzione_categoriche.png`          | Costo computazionale delle rappresentazioni categoriche |
| `errore_supporto_categorico.png`           | MAE per supporto delle categorie                        |

#### Dipendenze Python

Gli script utilizzano le librerie già presenti nell'ambiente virtuale del progetto.

In particolare, SciPy viene utilizzata direttamente per la costruzione, la selezione e la concatenazione delle matrici sparse.

La versione verificata nell'ambiente virtuale è:

`scipy==1.18.1`

Il controllo eseguito mediante `pip check` non ha evidenziato incompatibilità.

Non è stata necessaria l'installazione di nuove librerie.

#### Configurazione selezionata

La strategia AB viene selezionata come configurazione di riferimento per la successiva selezione delle caratteristiche.

La scelta utilizza una soglia progettuale di peggioramento massimo del MAE pari allo 0,5%, privilegiando l'accuratezza predittiva e la rimozione delle dipendenze lineari individuate all'interno dei blocchi One-Hot.

| Parametro                             | Configurazione  |
| ------------------------------------- | --------------- |
| Strategia numerica                    | Z               |
| Strategia categorica                  | AB              |
| Feature numeriche                     | 8               |
| Blocchi categorici                    | 6               |
| Codifica                              | One-Hot ridotta |
| Frequenza minima                      | 5               |
| Eliminazione colonne nulle            | Sì              |
| Eliminazione categorie di riferimento | Sì              |
| Tolleranza                            | 1e-6            |
| MAE OOF                               | 1.891,52 USD    |
| RMSE OOF                              | 3.036,56 USD    |
| R² OOF                                | 0,9028          |
| Feature medie                         | 3.545,2         |

#### Limiti e sviluppi successivi

La centratura riduce significativamente la multicollinearità numerica, ma non elimina tutte le dipendenze tra le caratteristiche.

La riduzione categorica elimina le colonne nulle e le dipendenze associate alla codifica completa dei singoli blocchi con intercetta, senza garantire il rango pieno della matrice complessiva.

La rimozione di interi blocchi gerarchici determina un peggioramento dell'accuratezza predittiva e non viene adottata nella configurazione di riferimento.

I confronti temporali sono indicativi e dipendono dall'ambiente di esecuzione.

Le prestazioni OOF sono utilizzate per la selezione delle configurazioni e non rappresentano una valutazione finale indipendente sul test set.

Rimane inoltre aperto il problema delle previsioni negative della regressione lineare.

La configurazione AB sarà utilizzata come riferimento per gli esperimenti successivi di selezione delle caratteristiche.

### 2.1.6. Selezione delle caratteristiche

La fase di Feature Selection è stata articolata in tre esperimenti:

1. Ablazione delle singole caratteristiche numeriche.
2. Ablazione dei singoli blocchi categorici.
3. Valutazione combinata delle caratteristiche candidate alla rimozione.

#### Configurazione sperimentale comune

| Parametro                         | Valore               |
| --------------------------------- | -------------------- |
| Dataset                           | vendite_filtrate.csv |
| Vendite complessive               | 558.799              |
| Vendite training                  | 447.030              |
| Vendite test                      | 111.769              |
| VIN training                      | 440.227              |
| VIN test                          | 110.057              |
| VIN condivisi                     | 0                    |
| Algoritmo                         | LinearRegression     |
| Validazione                       | GroupKFold           |
| Numero di fold                    | 5                    |
| Vendite di addestramento per fold | 357.624              |
| Vendite di validazione per fold   | 89.406               |
| Frequenza minima delle categorie  | 5                    |
| Tolleranza numerica               | 1e-6                 |
| Centratura numerica               | Strategia Z          |
| Codifica categorica               | Strategia AB         |
| Peggioramento massimo del MAE     | 0,5%                 |

La suddivisione delle vendite viene effettuata mantenendo separati i VIN appartenenti al training set e al test set.

Le operazioni di preprocessing vengono apprese utilizzando esclusivamente le osservazioni di addestramento del rispettivo fold.

Le configurazioni vengono confrontate attraverso le previsioni out-of-fold, senza utilizzare il test set per la selezione.

#### Ablazione delle caratteristiche numeriche

```powershell
# Valuta il contributo delle singole caratteristiche numeriche.
.\.venv\Scripts\python.exe -u .\feature_engineering\selezione_feature_numeriche.py
```

Sono state valutate nove configurazioni sperimentali, dalla strategia AF alla strategia AN.

La strategia AF rappresenta il riferimento AB ottenuto nella precedente fase.

Le altre otto configurazioni prevedono la rimozione di una singola caratteristica numerica.

| Strategia | Caratteristica rimossa          | MAE OOF (USD) | RMSE OOF (USD) |
| --------- | ------------------------------- | ------------: | -------------: |
| AF        | Nessuna                         |      1.891,52 |       3.036,56 |
| AG        | Età del veicolo                 |      2.124,61 |       3.467,11 |
| AH        | Logaritmo percorrenza           |      1.902,30 |       3.046,48 |
| AI        | Stato di conservazione          |      1.995,60 |       3.160,47 |
| AJ        | Indicatore percorrenza sospetta |      1.894,86 |       3.040,61 |
| AK        | Indicatore condizione mancante  |      1.901,37 |       3.047,29 |
| AL        | Percorrenza annua               |      1.925,63 |       3.085,28 |
| AM        | Età quadratica                  |      1.948,12 |       3.124,28 |
| AN        | Interazione età-condizione      |      1.891,99 |       3.044,51 |

Le caratteristiche individuate come candidate alla rimozione sono:

- indicatore delle percorrenze sospette;
- interazione età-condizione.

#### Ablazione dei blocchi categorici

```powershell
# Valuta il contributo dei singoli blocchi categorici.
.\.venv\Scripts\python.exe -u .\feature_engineering\selezione_feature_categoriche.py
```

Sono state valutate sette configurazioni, dalla strategia AO alla strategia AU.

La rimozione viene effettuata sulle colonne appartenenti a un intero blocco categorico dopo la codifica One-Hot.

| Strategia | Blocco rimosso             | MAE OOF (USD) | RMSE OOF (USD) |
| --------- | -------------------------- | ------------: | -------------: |
| AO        | Nessuno                    |      1.891,52 |       3.036,56 |
| AP        | Marca                      |      1.911,54 |       3.117,73 |
| AQ        | Marca-modello              |      1.913,78 |       3.114,38 |
| AR        | Carrozzeria                |      1.919,06 |       3.072,84 |
| AS        | Trasmissione               |      1.891,42 |       3.036,74 |
| AT        | Area geografica            |      1.900,73 |       3.044,25 |
| AU        | Marca-modello-allestimento |      2.509,84 |       3.801,90 |

I blocchi individuati come candidati alla rimozione sono:

- trasmissione;
- area geografica.

#### Selezione combinata

Script:

`feature_engineering/selezione_combinata.py`

Comando di esecuzione dalla cartella principale del progetto:

```powershell
# Valuta le sedici combinazioni delle caratteristiche candidate.
.\.venv\Scripts\python.exe -u .\feature_engineering\selezione_combinata.py
```

Le candidate sono P (indicatore percorrenze sospette), I (interazione età-condizione), T (trasmissione) e G (area geografica). Si valutano le 16 combinazioni, compreso il riferimento AV, sugli stessi cinque fold: 80 modelli e 7.152.480 previsioni OOF. Il preprocessing è condiviso all’interno di ciascun fold e appreso esclusivamente sul relativo sottoinsieme di addestramento. AV viene riaddestrato nella stessa esecuzione; la differenza dal riferimento storico è 0,0018 USD.

La soglia progettuale è pari a 0,5% di peggioramento del MAE rispetto ad AV, ossia 1.900,9794 USD utilizzando i valori non arrotondati.

| Strategia | Caratteristiche rimosse | MAE OOF (USD) | RMSE OOF (USD) | R² OOF | Variazione MAE (%) | Ammissibile |
| --------- | ----------------------- | ------------: | -------------: | -----: | -----------------: | ----------- |
| AV        | Nessuna                 |      1.891,52 |       3.036,56 | 0,9028 |             0,0000 | Sì          |
| AW        | P                       |      1.894,86 |       3.040,61 | 0,9025 |            +0,1763 | Sì          |
| AX        | I                       |      1.891,99 |       3.044,51 | 0,9022 |            +0,0249 | Sì          |
| AY        | T                       |      1.891,42 |       3.036,74 | 0,9027 |            -0,0054 | Sì          |
| AZ        | G                       |      1.900,73 |       3.044,25 | 0,9023 |            +0,4867 | Sì          |
| BA        | P + I                   |      1.895,13 |       3.048,15 | 0,9020 |            +0,1909 | Sì          |
| BB        | P + T                   |      1.894,73 |       3.040,75 | 0,9025 |            +0,1694 | Sì          |
| BC        | P + G                   |      1.904,08 |       3.048,36 | 0,9020 |            +0,6638 | No          |
| BD        | I + T                   |      1.891,88 |       3.044,65 | 0,9022 |            +0,0190 | Sì          |
| BE        | I + G                   |      1.901,19 |       3.052,14 | 0,9018 |            +0,5109 | No          |
| BF        | T + G                   |      1.900,51 |       3.044,31 | 0,9023 |            +0,4749 | Sì          |
| BG        | P + I + T               |      1.895,03 |       3.048,22 | 0,9020 |            +0,1853 | Sì          |
| BH        | P + I + G               |      1.904,32 |       3.055,78 | 0,9015 |            +0,6765 | No          |
| BI        | P + T + G               |      1.903,86 |       3.048,41 | 0,9020 |            +0,6522 | No          |
| BJ        | I + T + G               |      1.900,98 |       3.052,15 | 0,9018 |            +0,5000 | Sì          |
| BK        | P + I + T + G           |      1.904,13 |       3.055,84 | 0,9015 |            +0,6664 | No          |

| Metrica                               |       AV |       AY |       AZ |       BF |
| ------------------------------------- | -------: | -------: | -------: | -------: |
| MAE OOF (USD)                         | 1.891,52 | 1.891,42 | 1.900,73 | 1.900,51 |
| RMSE OOF (USD)                        | 3.036,56 | 3.036,74 | 3.044,25 | 3.044,31 |
| R² OOF                                |   0,9028 |   0,9027 |   0,9023 |   0,9023 |
| Numero medio di caratteristiche       |  3.545,2 |  3.543,2 |  3.508,2 |  3.506,2 |
| Previsioni negative                   |   11.157 |   11.172 |   11.081 |   11.098 |
| Tempo equivalente per cinque fold (s) |   110,75 |   108,80 |    99,50 |    95,64 |

La strategia AY (rimozione della sola trasmissione) viene selezionata: MAE 1.891,42 USD, RMSE 3.036,74 USD, R² 0,9027. Si conservano tutte le otto feature numeriche e cinque blocchi categorici. L’indicatore delle percorrenze sospette viene mantenuto perché la sua rimozione aumenta il MAE delle letture pari a 1 del 38,00% e quello delle letture pari a 999.999 del 97,05%. L’interazione viene mantenuta anche per limitare le previsioni negative; l’area geografica viene conservata per evitare il peggioramento sistematico del MAE.

#### File prodotti dalla selezione delle caratteristiche

| File | Contenuto |
| --- | --- |
| `risultati/prestazioni_selezione_numeriche.png` | Prestazioni predittive dopo la rimozione delle feature numeriche |
| `risultati/contributo_feature_numeriche.png` | Contributo predittivo marginale delle feature numeriche |
| `risultati/tempi_selezione_numeriche.png` | Costo computazionale della selezione numerica |
| `risultati/prestazioni_selezione_categoriche.png` | Prestazioni predittive dopo la rimozione dei blocchi categorici |
| `risultati/contributo_blocchi_categorici.png` | Contributo predittivo marginale dei blocchi categorici |
| `risultati/dimensionalita_selezione_categoriche.png` | Dimensionalità dopo la rimozione dei blocchi categorici |
| `risultati/compromesso_selezione_categoriche.png` | Compromesso tra accuratezza e dimensionalità |
| `risultati/tempi_selezione_categoriche.png` | Costo computazionale della selezione categorica |
| `risultati/prestazioni_selezione_combinata.png` | Confronto delle prestazioni predittive delle configurazioni combinate |
| `risultati/variazione_mae_selezione_combinata.png` | Variazione del MAE rispetto alla configurazione di riferimento |
| `risultati/errori_sottogruppi_selezione_combinata.png` | Effetto della selezione combinata sui sottogruppi problematici |
| `risultati/negative_selezione_combinata.png` | Numero di previsioni negative delle configurazioni combinate |
| `risultati/dimensionalita_selezione_combinata.png` | Riduzione della dimensionalità delle configurazioni combinate |
| `risultati/tempi_selezione_combinata.png` | Confronto del costo computazionale |
| `risultati/risultati_selezione_combinata.csv` | Risultati numerici aggregati delle configurazioni |
| `risultati/sottogruppi_selezione_combinata.csv` | Risultati numerici relativi ai sottogruppi |
| `risultati/fold_selezione_combinata.csv` | Risultati numerici relativi ai singoli fold |

Le metriche sono OOF sul training set, non una valutazione finale indipendente. Il test non è stato utilizzato per questi confronti, ma era già stato consultato nelle analisi preliminari. I sottogruppi possono sovrapporsi e quelli poco numerosi richiedono cautela. I tempi equivalenti dipendono dall’ambiente di esecuzione. Il dataset filtrato non viene modificato. La configurazione AY è il riferimento per la successiva valutazione separata di MMR.

### 2.1.7. Valutazione della variabile MMR

Il Manheim Market Report (MMR) è una valutazione del mercato automobilistico all’ingrosso. La documentazione ufficiale di Manheim descrive un sistema basato sulle transazioni storiche, con maggiore peso alle vendite recenti e aggiornamenti periodici; la guida agli acquirenti mostra che la valutazione può essere consultata nel contesto dell’asta. Queste fonti descrivono il servizio, ma non attestano quando siano stati estratti i valori MMR contenuti nel dataset delle vendite del 2014–2015. Non è quindi possibile escludere che la valutazione incorpori informazioni successive alla vendita da prevedere. La correlazione elevata, da sola, non dimostra data leakage. Il modello assistito viene considerato un esperimento condizionato alla disponibilità preventiva del MMR, non un risultato prospettico verificato.

#### Esecuzione

```powershell
# Analizza la qualità della valutazione MMR sul training set.
.\.venv\Scripts\python.exe -u .\feature_engineering\analisi_mmr.py

# Verifica la sintassi dello script di confronto.
.\.venv\Scripts\python.exe -m py_compile .\feature_engineering\confronto_mmr.py

# Confronta le cinque strategie mediante validazione per VIN.
.\.venv\Scripts\python.exe -u .\feature_engineering\confronto_mmr.py
```

L’analisi preliminare riguarda esclusivamente le 447.030 vendite del training set. Tutti i valori MMR sono positivi e finiti; non sono necessarie imputazioni in questo insieme. Il minimo è 25 USD, il massimo 182.000 USD, la media 13.768,40 USD e la mediana 12.250 USD. I prezzi effettivi hanno media 13.609,79 USD e mediana 12.100 USD. Pearson e Spearman sono rispettivamente 0,983992 e 0,979501.

Usando direttamente MMR come previsione, il MAE è 1.085,96 USD, il RMSE 1.744,80 USD e R² 0,967893. Definendo lo scostamento come prezzo effettivo meno MMR, la media è −158,61 USD e la mediana −50 USD: si osservano 208.988 sottostime, 229.062 sovrastime e 8.980 coincidenze. Il 63,43% delle vendite presenta uno scostamento assoluto non superiore a 1.000 USD e l’86,54% non superiore a 2.000 USD. I grafici limitano la visualizzazione ma non eliminano osservazioni dalle statistiche: 59 punti sono fuori scala nello scatter di 20.000 vendite e 1.192 nell’istogramma degli scostamenti.

#### Protocollo sperimentale

La suddivisione per VIN mantiene 440.227 VIN e 447.030 vendite in addestramento e 110.057 VIN e 111.769 vendite nel test, senza sovrapposizioni. La valutazione usa GroupKFold a cinque fold sul training set: 357.624 vendite per addestramento e 89.406 per validazione in ciascun fold. Le trasformazioni apprese dai dati sono stimate all’interno del fold di addestramento. La configurazione AY mantiene otto feature numeriche, cinque blocchi categorici, centratura Z, categorie di riferimento AB, frequenza minima 5 e tolleranza 10^-6. Il prezzo effettivo non viene impiegato come predittore; nel modello BP viene utilizzato solo per costruire il target di addestramento, pari a prezzo effettivo meno MMR.

Le cinque strategie sono BL (previsione uguale a MMR), BM (regressione lineare sul solo MMR con intercetta), BN (regressione autonoma AY riaddestrata), BO (AY con aggiunta di MMR come predittore) e BP (regressione AY sul residuo rispetto a MMR, sommando poi MMR alla previsione del residuo). In BL e BP il coefficiente del MMR è fissato a 1; in BM e BO viene stimato. Le metriche sono calcolate sulle previsioni out-of-fold (OOF) concatenate. Non viene applicato alcun limite inferiore alle previsioni. Il test non è utilizzato in questi esperimenti, ma era già stato consultato nelle regressioni preliminari: non costituisce un insieme completamente indipendente dalle scelte esplorative.

Il confronto ha effettuato 20 addestramenti (quattro modelli per cinque fold; BL non richiede addestramento), cinque operazioni complete di preprocessing AY e 2.235.150 previsioni OOF complessive. Il tempo effettivo registrato è 266,49 secondi. I tempi equivalenti attribuiscono il preprocessing condiviso a ogni strategia che lo utilizza e non vanno sommati per ottenere la durata effettiva.

| Strategia | Descrizione | MAE (USD) | RMSE (USD) | R² | Previsioni negative |
| --- | ---: | ---: | ---: | ---: | ---: |
| BL | MMR diretto | 1.085,96 | 1.744,80 | 0,967893 | 0 |
| BM | Regressione sul solo MMR | 1.090,50 | 1.735,35 | 0,968240 | 28 |
| BN | Configurazione AY senza MMR | 1.891,42 | 3.036,74 | 0,902743 | 11.172 |
| BO | AY + MMR | 967,77 | 1.531,95 | 0,975249 | 1.636 |
| BP | Correzione dei residui MMR | 971,19 | 1.542,54 | 0,974906 | 1.646 |

| Strategia | Feature medie | Dev. MAE (USD) | Tempo equivalente (s) | Errore medio con segno (USD) |
| --- | ---: | ---: | ---: | ---: |
| BL | 1,0 | 2,83 | 0,00 | -158,61 |
| BM | 1,0 | 2,54 | 0,22 | -0,00 |
| BN | 3.543,2 | 4,26 | 107,96 | 0,34 |
| BO | 3.544,2 | 1,67 | 93,93 | -0,10 |
| BP | 3.543,2 | 2,33 | 85,42 | -0,12 |

BO presenta il MAE minimo, 967,77 USD, con una riduzione di 118,19 USD (10,88%) rispetto a BL e di 923,65 USD (48,83%) rispetto a BN. BP migliora BL di circa 114,76 USD; BM riduce leggermente il RMSE ma aumenta il MAE di 4,54 USD rispetto al riferimento. BO è migliore in tutti e cinque i fold per MAE. La deviazione standard dei MAE dei fold è 1,67 USD per BO, 2,33 per BP e 2,83 per BL; questo misura la variabilità tra le suddivisioni, non l’incertezza della previsione su vendite future.

#### MAE per fold (USD)

| Fold | BL | BM | BN | BO | BP |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 1.082,46 | 1.086,88 | 1.895,50 | 966,88 | 970,00 |
| 2 | 1.089,09 | 1.092,66 | 1.883,94 | 967,75 | 972,25 |
| 3 | 1.083,10 | 1.088,43 | 1.894,28 | 965,22 | 967,18 |
| 4 | 1.089,12 | 1.093,69 | 1.893,93 | 968,94 | 973,29 |
| 5 | 1.086,02 | 1.090,85 | 1.889,47 | 970,07 | 973,24 |

#### MAE per fascia (USD)

| Fascia | Vendite | BL | BM | BN | BO | BP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Meno di 5.000 | 81.932 | 929,03 | 907,07 | 1.702,55 | 795,08 | 801,54 |
| 5.000 - 9.999 | 87.847 | 1.120,51 | 1.106,11 | 1.660,73 | 921,10 | 921,66 |
| 10.000 - 19.999 | 186.080 | 970,56 | 978,99 | 1.601,22 | 878,99 | 882,48 |
| 20.000 - 29.999 | 66.575 | 1.272,62 | 1.301,21 | 2.082,08 | 1.170,31 | 1.181,21 |
| 30.000 - 49.999 | 21.804 | 1.710,45 | 1.776,30 | 4.152,49 | 1.663,69 | 1.657,98 |
| 50.000 e oltre | 2.792 | 2.966,71 | 3.033,58 | 11.829,37 | 3.157,20 | 3.049,70 |

#### RMSE per fascia (USD)

| Fascia | Vendite | BL | BM | BN | BO | BP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Meno di 5.000 | 81.932 | 1.536,86 | 1.505,38 | 2.515,29 | 1.229,50 | 1.236,59 |
| 5.000 - 9.999 | 87.847 | 1.693,78 | 1.662,80 | 2.376,54 | 1.356,51 | 1.360,41 |
| 10.000 - 19.999 | 186.080 | 1.521,41 | 1.509,09 | 2.312,92 | 1.331,54 | 1.343,16 |
| 20.000 - 29.999 | 66.575 | 1.944,63 | 1.955,67 | 2.989,17 | 1.777,99 | 1.802,40 |
| 30.000 - 49.999 | 21.804 | 2.686,22 | 2.731,97 | 5.684,99 | 2.576,61 | 2.595,79 |
| 50.000 e oltre | 2.792 | 5.202,20 | 5.234,58 | 17.063,43 | 5.301,72 | 5.248,45 |

#### MAE relativo per fascia (%)

| Fascia | Vendite | BL | BM | BN | BO | BP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Meno di 5.000 | 81.932 | 36,42 | 35,56 | 66,75 | 31,17 | 31,42 |
| 5.000 - 9.999 | 87.847 | 14,70 | 14,51 | 21,79 | 12,09 | 12,09 |
| 10.000 - 19.999 | 186.080 | 6,83 | 6,89 | 11,27 | 6,18 | 6,21 |
| 20.000 - 29.999 | 66.575 | 5,32 | 5,44 | 8,70 | 4,89 | 4,94 |
| 30.000 - 49.999 | 21.804 | 4,75 | 4,93 | 11,52 | 4,62 | 4,60 |
| 50.000 e oltre | 2.792 | 4,56 | 4,66 | 18,18 | 4,85 | 4,69 |

#### MAE per sottogruppo (USD)

| Sottogruppo | Vendite | BL | BM | BN | BO | BP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Percorrenze sospette | 1.105 | 4.724,89 | 4.637,93 | 2.677,23 | 3.106,02 | 3.200,65 |
| Odometer = 1 | 1.050 | 4.855,44 | 4.765,25 | 2.710,73 | 3.084,34 | 3.170,40 |
| Odometer = 999999 | 55 | 2.232,73 | 2.207,18 | 2.037,75 | 3.520,02 | 3.778,07 |
| Altre percorrenze | 445.925 | 1.076,94 | 1.081,71 | 1.889,47 | 962,47 | 965,67 |
| Condizione mancante | 9.474 | 1.182,51 | 1.166,24 | 2.075,11 | 1.153,11 | 1.165,36 |
| Percorrenza mancante | 75 | 2.067,17 | 2.019,57 | 3.019,98 | 1.931,82 | 1.943,69 |
| Entrambi mancanti | 53 | 1.728,55 | 1.687,66 | 2.786,48 | 1.607,42 | 1.590,62 |
| Entrambi disponibili | 437.534 | 1.083,78 | 1.088,77 | 1.887,36 | 963,67 | 966,90 |

BO migliora il MMR diretto in cinque fasce su sei; sopra o pari a 50.000 USD BL resta migliore. Il MAE relativo è 100 × MAE / prezzo medio effettivo della fascia, non il MAPE. Le fasce di prezzo effettivo servono solo alla valutazione degli errori e non possono essere utilizzate per scegliere il modello al momento della previsione. I veicoli economici presentano errori relativi particolarmente elevati. Per le percorrenze sospette BN risulta più accurato dei modelli assistiti; il gruppo con lettura 999.999 contiene appena 55 vendite. I gruppi possono sovrapporsi e quelli poco numerosi non consentono conclusioni generali. Non è dimostrato che le letture anomale causino errori nella valutazione MMR.

Le previsioni negative sono 11.172 per BN e 1.636 per BO (1.632 nella fascia inferiore a 5.000 USD); il problema non è eliminato dall’aggiunta di MMR. La correzione delle previsioni negative dovrà essere valutata nella fase di confronto dei modelli, senza utilizzare il test per scegliere la strategia. Il coefficiente medio MMR di BM è circa 0,991 e quello di BO circa 0,936 sulla scala originale; a parità delle altre feature, un incremento di 1.000 USD del MMR è associato in BO a circa 936 USD di incremento previsto. Non è una quota di prezzo spiegato né una relazione causale.

#### File prodotti

| File | Contenuto |
| --- | --- |
| `feature_engineering/analisi_mmr.py` | Analisi preliminare del MMR sul training set |
| `feature_engineering/confronto_mmr.py` | Confronto delle cinque strategie predittive MMR |
| `risultati/scatter_mmr_prezzo.png` | Relazione tra MMR e prezzo effettivo |
| `risultati/distribuzione_errori_mmr.png` | Distribuzione degli scostamenti tra prezzo e MMR |
| `risultati/errore_mmr_per_fascia.png` | MAE e RMSE del MMR diretto per fascia |
| `risultati/errore_relativo_mmr_per_fascia.png` | MAE relativo del MMR diretto per fascia |
| `risultati/prestazioni_confronto_mmr.png` | Confronto delle prestazioni predittive con e senza MMR |
| `risultati/miglioramento_confronto_mmr.png` | Riduzione del MAE rispetto al MMR diretto |
| `risultati/r2_confronto_mmr.png` | Coefficienti di determinazione OOF |
| `risultati/mae_fasce_confronto_mmr.png` | MAE per fascia di prezzo effettivo |
| `risultati/mae_relativo_fasce_confronto_mmr.png` | MAE relativo per fascia di prezzo effettivo |
| `risultati/negative_confronto_mmr.png` | Numero di previsioni negative |
| `risultati/coefficienti_confronto_mmr.png` | Stabilità del coefficiente MMR nei fold |
| `risultati/tempi_confronto_mmr.png` | Costo computazionale equivalente |
| `risultati/risultati_confronto_mmr.csv` | Metriche aggregate OOF |
| `risultati/fold_confronto_mmr.csv` | Metriche per fold |
| `risultati/fasce_confronto_mmr.csv` | Metriche per fascia di prezzo |
| `risultati/sottogruppi_confronto_mmr.csv` | Metriche per sottogruppo |
| `risultati/coefficienti_confronto_mmr.csv` | Coefficienti MMR per fold |

I due script utilizzano l’ambiente già predisposto; non è prevista una nuova dipendenza per questo passaggio. I CSV conservano la precisione originale; i valori nelle tabelle sono arrotondati.

#### Configurazioni adottate

Si adottano due percorsi: **AY/BN come modello autonomo principale**, indipendente dal MMR, e **BO come modello assistito complementare**, utilizzabile in modo prospettico solo se la disponibilità preventiva del MMR sarà dimostrata. Il primo utilizza otto feature numeriche e cinque blocchi categorici; il secondo aggiunge MMR. Entrambi escludono la trasmissione. Le dimensionalità medie sono rispettivamente 3.543,2 e 3.544,2 colonne. La scelta riguarda la rappresentazione valutata mediante regressione lineare, non implica che sia ottimale per tutti gli algoritmi. Il confronto successivo tra algoritmi e l’ottimizzazione saranno condotti sul training set con validazione per VIN. Il dataset filtrato resta invariato.

#### Fonti esterne

- [Manheim, Manheim Market Report (MMR) Help](https://site.manheim.com/tutorials/manheim-market-report-help).
- [Manheim, Simulcast Buyer’s Guide](https://site.manheim.com/en/help/simulcast/simulcast_buyers_guide_en.html).
- [Manheim, How to Make Sense of Manheim Market Report (MMR) in a Volatile Market, 2 aprile 2020](https://press.manheim.com/2020-04-02-How-to-Make-Sense-of-Manheim-Market-Report-MMR-in-a-Volatile-Market).


## 6. VIN ripetuti e suddivisione dei dati

`verifica_vin.py` uniforma i VIN eliminando gli spazi esterni e convertendo le lettere in maiuscolo. Il controllo ha individuato 550.284 VIN distinti e nessun VIN vuoto. Gli 8.326 VIN presenti più volte riguardano complessivamente 16.841 vendite.

`divisione_vin.py` ordina i VIN distinti e li suddivide con `test_size=0.20` e `random_state=42`. Ogni vendita segue il gruppo del proprio VIN.

In questo modo tutte le vendite dello stesso veicolo finiscono nello stesso insieme e il test valuta le previsioni su veicoli assenti dall’addestramento.

| Insieme       | VIN distinti |     Vendite |
| ------------- | -----------: | ----------: |
| Addestramento |      440.227 |     447.030 |
| Test          |      110.057 |     111.769 |
| Totale        |  **550.284** | **558.799** |

Il controllo sull’intersezione restituisce **0 VIN in comune**. Il VIN serve a costruire i gruppi di addestramento e test ed è escluso dai predittori. La funzione `dividi_vin` viene riutilizzata da `regressione_lineare.py`.

## 7. Baseline e regressioni lineari

`regressione_lineare.py` riproduce con una sola esecuzione il confronto complessivo dei tre modelli e il confronto delle due regressioni per fascia di percorrenza. Tutti i modelli vengono valutati sulle stesse 111.769 vendite di test.

### Modello di riferimento

La baseline assegna a ogni vendita il prezzo mediano calcolato sulle 447.030 vendite di addestramento, pari a 12.100 USD.

La mediana è stata scelta perché minimizza l’errore assoluto medio tra tutte le possibili previsioni costanti sui dati di addestramento.

### Caratteristiche utilizzate nelle regressioni

La prima regressione utilizza due caratteristiche:

- `year`: anno del modello del veicolo;
- `odometer`: lettura del contachilometri.

La seconda regressione utilizza tre caratteristiche:

- `year`: anno del modello del veicolo;
- `odometer`: lettura del contachilometri;
- `condition_score`: punteggio derivato dallo stato di conservazione.

Entrambe le regressioni utilizzano `sellingprice` come variabile da prevedere.

### Gestione dei valori mancanti

Per ciascuna regressione, `SimpleImputer(strategy="median")` calcola le mediane delle caratteristiche sui soli dati di addestramento. La pipeline applica questi valori anche al test.

Questa procedura permette di mantenere tutte le vendite nel confronto senza utilizzare informazioni provenienti dal test durante la preparazione e l’addestramento dei modelli.

### Metrica di valutazione

Per confrontare i modelli utilizziamo il MAE (_Mean Absolute Error_), ossia l’errore assoluto medio.

```text
MAE = somma degli errori assoluti / numero di vendite
```

Per ogni vendita viene calcolata la differenza in valore assoluto tra il prezzo previsto e quello osservato. Successivamente viene calcolata la media di queste differenze.

Il MAE è espresso in USD per vendita. Un valore inferiore indica che, in media, le previsioni sono più vicine ai prezzi effettivi.

### Confronto complessivo dei modelli

| Modello                        | MAE sul test (USD) | Riduzione rispetto alla baseline (USD) | Riduzione percentuale |
| ------------------------------ | -----------------: | -------------------------------------: | --------------------: |
| Baseline a prezzo mediano      |           7.026,64 |                                      — |                     — |
| Anno e percorrenza             |           5.299,68 |                               1.726,96 |                24,58% |
| Anno, percorrenza e condizione |           5.022,26 |                               2.004,38 |                28,53% |

La riduzione rispetto alla baseline viene calcolata come:

```text
Riduzione assoluta = MAE baseline - MAE modello

Riduzione percentuale = (Riduzione assoluta / MAE baseline) × 100
```

L’aggiunta dello stato di conservazione riduce il MAE di **277,42 USD** rispetto alla regressione con due variabili, pari al **5,23%**. Questa percentuale usa come riferimento 5.299,68 USD, il MAE del modello precedente.

Lo script salva il grafico del confronto complessivo in `risultati/errore_modelli.png`, corrispondente alla Figura 30 della tesina.

### Confronto del MAE per fascia di percorrenza

Per approfondire il comportamento delle regressioni abbiamo suddiviso le vendite di test nelle stesse quattro fasce di percorrenza utilizzate durante l’analisi esplorativa.

Le fasce vengono definite utilizzando le letture originali del contachilometri, prima della sostituzione dei valori mancanti.

| Fascia                      | Criterio di appartenenza     |
| --------------------------- | ---------------------------- |
| Meno di 25.000              | `odometer < 25000`           |
| Da 25.000 a meno di 50.000  | `25000 <= odometer < 50000`  |
| Da 50.000 a meno di 100.000 | `50000 <= odometer < 100000` |
| Da 100.000 in su            | `odometer >= 100000`         |
| Contachilometri mancante    | `odometer` mancante          |

I casi con contachilometri mancante vengono considerati separatamente, evitando di assegnarli a una fascia sulla base del valore utilizzato per l’imputazione.

Il confronto utilizza le previsioni dei modelli già addestrati. Non vengono quindi addestrati nuovi modelli per ciascuna fascia.

Per ogni categoria lo script calcola:

- il numero di vendite appartenenti alla categoria;
- il MAE della regressione con anno e percorrenza;
- il MAE della regressione con anno, percorrenza e condizione;
- la riduzione del MAE ottenuta aggiungendo la condizione.

La riduzione viene calcolata come:

```text
Riduzione = MAE senza condizione - MAE con condizione
```

Un valore positivo indica un miglioramento del modello, mentre un valore negativo indica un aumento dell’errore.

### Risultati per fascia di percorrenza

| Fascia di `odometer`        |     Vendite | MAE senza condizione (USD) | MAE con condizione (USD) | Riduzione (USD) |
| --------------------------- | ----------: | -------------------------: | -----------------------: | --------------: |
| Meno di 25.000              |      23.610 |                   7.336,60 |                 7.093,90 |          242,69 |
| Da 25.000 a meno di 50.000  |      30.631 |                   5.990,89 |                 5.697,17 |          293,71 |
| Da 50.000 a meno di 100.000 |      30.119 |                   4.952,36 |                 4.562,16 |          390,19 |
| Da 100.000 in su            |      27.390 |                   3.151,47 |                 2.986,05 |          165,41 |
| Contachilometri mancante    |          19 |                   7.244,04 |                 7.387,61 |         -143,56 |
| **Totale**                  | **111.769** |               **5.299,68** |             **5.022,26** |      **277,42** |

Le riduzioni vengono calcolate prima dell’arrotondamento dei singoli MAE. Per questo motivo la sottrazione dei valori visualizzati nella tabella può produrre una differenza di un centesimo rispetto alla riduzione riportata.

L’aggiunta dello stato di conservazione riduce il MAE in tutte e quattro le fasce con contachilometri disponibile. Il miglioramento assoluto maggiore si osserva nella fascia da 50.000 a meno di 100.000, con una riduzione di **390,19 USD per vendita**.

Nelle 19 vendite con contachilometri mancante il MAE aumenta di 143,56 USD. Il numero ridotto di osservazioni non consente di generalizzare questo risultato.

### Verifica della completezza delle fasce

Il controllo finale restituisce:

```text
Totale vendite nelle fasce: 111769 su 111769
```

La somma delle cinque categorie è:

```text
23610 + 30631 + 30119 + 27390 + 19 = 111769
```

Tutte le vendite di test sono quindi rappresentate nel confronto.

Il MAE complessivo di ciascuna regressione corrisponde alla media dei MAE delle singole categorie ponderata per il rispettivo numero di vendite.

```text
MAE complessivo = somma (MAE categoria × vendite categoria)
                  / numero totale di vendite
```

Non sarebbe corretto calcolare la semplice media aritmetica dei cinque MAE, poiché le categorie contengono numeri differenti di osservazioni.

### Limiti del confronto per fascia

Il MAE diminuisce all’aumentare della fascia di percorrenza in entrambe le regressioni.

Tuttavia, durante l’analisi esplorativa abbiamo osservato che anche il prezzo mediano di vendita diminuisce all’aumentare della percorrenza. Un errore assoluto inferiore non implica quindi necessariamente una maggiore precisione rispetto al valore del veicolo.

Il confronto effettuato in questa fase misura l’errore in dollari per vendita, senza normalizzarlo rispetto al livello dei prezzi delle singole fasce.

### Limiti della validazione e sviluppi successivi

Il confronto delle regressioni è preliminare: l’EDA ha utilizzato l’intero dataset e il test per VIN è già stato consultato. Le successive strategie di trattamento dei dati, selezione delle feature e ottimizzazione dei modelli dovranno essere confrontate mediante validazione per gruppi di VIN sui dati di addestramento. L’imputazione, la codifica e le altre trasformazioni apprese dai dati devono essere stimate esclusivamente sulle porzioni di addestramento dei rispettivi fold. Il test già consultato non costituisce un insieme finale completamente indipendente dalle scelte esplorative.


### 2.2 – Confronto iniziale degli algoritmi di regressione

Il confronto iniziale mantiene le configurazioni AY (autonoma, senza MMR) e BO (assistita, con MMR), definite durante il feature engineering. AY comprende otto caratteristiche numeriche e cinque blocchi categorici, con soglia minima 5, centratura Z, codifica AB e rimozione della trasmissione; BO aggiunge MMR standardizzato. Manteniamo il medesimo preprocessing per garantire la comparabilità, senza assumere che sia ottimale per ciascun algoritmo.

La GroupKFold a cinque fold utilizza esclusivamente le 447.030 vendite del training (440.227 VIN distinti): 357.624 osservazioni di addestramento e 89.406 di validazione per fold, senza VIN condivisi. Le trasformazioni sono apprese solo sul training del fold. Ogni vendita riceve una previsione OOF per configurazione e algoritmo. Il test di 111.769 vendite non viene utilizzato in questa fase; era già stato consultato nelle regressioni preliminari, quindi non va descritto come completamente indipendente da tutte le scelte precedenti. Il MAE è il criterio primario; RMSE, R², stabilità, plausibilità economica e tempi completano il confronto.

### 2.2.1 – Centralizzazione del preprocessing

Il modulo `modelli/preprocessing.py` riutilizza le funzioni già sperimentate (`prepara_training`, `prepara_fold`, `seleziona_caratteristiche`, `costruisci_matrice`, `recupera_mmr`). AY è costruita una sola volta per fold; BO aggiunge la colonna MMR, scalata con `StandardScaler` appreso sul training. Le matrici sono conservate in formato CSR. `verifica_preprocessing.py` controlla copertura, separazione dei VIN, dimensioni, finitezza e corrispondenza esatta delle colonne AY con le prime colonne di BO.

| Fold | AY | BO |
| --- | --- | --- |
| 1 | 3.543 | 3.544 |
| 2 | 3.543 | 3.544 |
| 3 | 3.542 | 3.543 |
| 4 | 3.546 | 3.547 |
| 5 | 3.542 | 3.543 |
| Media | 3.543,2 | 3.544,2 |

Nel primo fold, AY occupa 51,28 MiB in CSR contro 9.666,91 MiB teorici in formato denso; BO 55,37 MiB contro 9.669,64 MiB. Le matrici di validazione occupano rispettivamente 12,82 e 13,85 MiB in CSR. Il risparmio per le matrici di addestramento è circa 99,47% e 99,43%. La densità è rispettivamente 0,3443% e 0,3724%. La memoria teorica densa è calcolata senza effettuare la conversione; la memoria CSR considera gli array `data`, `indices` e `indptr`, non l’intero processo Python. La verifica ha richiesto 14,83 s effettivi (tempi equivalenti AY 11,78 s, BO 12,13 s). Non sono stati addestrati modelli in questa verifica.

### 2.2.2 – Centralizzazione della valutazione e regressione lineare

`valutazione.py` clona ogni stimatore prima del fit, registra previsioni OOF nell’ordine originale, verifica copertura unitaria, calcola metriche sui singoli fold e sull’insieme OOF completo e salva i CSV. `confronto_regressori.py` verifica la riproducibilità delle prestazioni storiche: MAE 1.891,42 e 967,77 USD, RMSE 3.036,74 e 1.531,95 USD, R² 0,902743 e 0,975249, rispettivamente per AY e BO; anche le 11.172 e 1.636 previsioni negative coincidono. Le tolleranze di confronto sono 0,10 USD per MAE/RMSE, 0,000002 per R², 0,01 per le feature medie e zero per i conteggi negativi. I controlli sono stati superati. Non vengono corrette le previsioni negative.

La regressione lineare minimizza la somma dei quadrati dei residui; la tolleranza del solutore sparso resta 10⁻⁶. Questo esperimento riproduce il riferimento del feature engineering senza modificare il dataset.

### 2.2.3 – Ridge Regression

Ridge aggiunge alla somma dei quadrati dei residui la penalità L2 α × somma dei quadrati dei coefficienti (esclusa l’intercetta). La regolarizzazione può stabilizzare la stima in presenza di dipendenze tra caratteristiche, senza eliminare direttamente le colonne. Usiamo α=1 e il solutore LSQR compatibile con matrici sparse. In AY il MAE aumenta di 6,35 USD (+0,34%), mentre in BO diminuisce di 1,34 USD (−0,14%); la direzione è la stessa in tutti e cinque i fold. Il tempo equivalente diminuisce del 46,72% in AY e del 44,24% in BO. Il vantaggio principale osservato è computazionale. Il numero effettivo di iterazioni non è stato registrato e α non è ancora ottimizzato.

### 2.2.4 – Decision Tree Regressor

L’albero suddivide ricorsivamente le osservazioni secondo la riduzione dell’errore quadratico. La previsione è la media dei prezzi della foglia: con target positivi, le previsioni sono positive. La profondità è limitata a 20, con almeno 20 osservazioni per suddivisione e 10 per foglia (parametri effettivamente eseguiti). L’albero peggiora il MAE rispetto alla lineare in tutti i fold: +37,82% in AY e +6,73% in BO. BO migliora comunque il MMR diretto di circa il 4,89%. La codifica one-hot, i vincoli strutturali e la varianza dell’albero sono possibili spiegazioni, non cause dimostrate. La profondità effettiva, i nodi e le metriche sul training non sono stati registrati.

### 2.2.5 – Random Forest Regressor

La foresta aggrega la media delle previsioni di 50 alberi, costruiti su campioni bootstrap e con selezione casuale delle caratteristiche candidate. Manteniamo profondità 20, minimo 20 per suddivisione e 10 per foglia; ogni bootstrap estrae l’80% delle osservazioni del fold con reinserimento, `max_features=0.3`, `n_jobs=4`. La valutazione resta GroupKFold, non out-of-bag. Sono stati addestrati 500 alberi complessivamente. La foresta migliora l’albero singolo in AY (−2,94% MAE) e BO (−9,23%). In AY resta meno accurata della lineare; in BO raggiunge 937,53 USD, circa il 13,67% in meno del MMR diretto. Il RMSE BO è però maggiore di Ridge e della lineare. Le previsioni sono tutte positive senza clipping. Il costo equivalente BO è circa 14,5 volte quello di Ridge BO, per un miglioramento del MAE di circa il 2,99%.

### 2.2.6 – Gradient Boosting Regressor

Il boosting costruisce alberi sequenziali per approssimare il gradiente negativo della perdita; con perdita quadratica apprende i residui. La previsione viene aggiornata come F_m(x) = F_(m−1)(x) + η h_m(x). La configurazione iniziale usa 50 stadi, learning rate 0,1, profondità 4, subsample 0,5 e max_features 0,3. L’obiettivo era contenere il costo dopo l’esperimento con la foresta. Non è stato impiegato early stopping interno. Il MAE peggiora rispetto alla lineare di circa l’82,59% in AY e il 27,05% in BO; BO non supera il MMR diretto. La dispersione tra fold BO è elevata (67,93 USD). La perdita sul training osservata durante l’esecuzione continua a diminuire negli ultimi stadi riportati, ma non dimostra che aumentare gli stadi migliori la validazione. Non possiamo distinguere con certezza underfitting e overfitting. I risultati riguardano solo questa configurazione preliminare.

#### Parametri utilizzati

| Algoritmo | Parametri effettivi dell’esperimento |
| --- | --- |
| Linear Regression | `tol=1e-6`, intercetta attiva |
| Ridge | `alpha=1.0`, `solver="lsqr"`, `tol=1e-6`, `max_iter=10000`, intercetta attiva |
| Decision Tree | `criterion="squared_error"`, `splitter="best"`, `max_depth=20`, `min_samples_split=20`, `min_samples_leaf=10`, `max_features=None`, `random_state=42` |
| Random Forest | `n_estimators=50`, `criterion="squared_error"`, `max_depth=20`, `min_samples_split=20`, `min_samples_leaf=10`, `max_features=0.3`, `bootstrap=True`, `max_samples=0.8`, `n_jobs=4`, `random_state=42`, `oob_score=False` |
| Gradient Boosting | `n_estimators=50`, `loss="squared_error"`, `learning_rate=0.1`, `max_depth=4`, `min_samples_split=20`, `min_samples_leaf=10`, `subsample=0.5`, `max_features=0.3`, `random_state=42`, `verbose=1`, `n_iter_no_change=None` |

### 2.2.7 – Confronto complessivo dei regressori

`riepilogo_regressori.py` consolida i CSV a precisione completa senza nuovi addestramenti. Sono state verificate 10 configurazioni e 50 fold, per 50 modelli e 4.470.300 previsioni OOF complessive (non osservazioni distinte). Gli alberi addestrati sono 1.010: 10 singoli, 500 nella foresta e 500 nel boosting. Il MMR diretto BL (MAE 1.085,96 USD, RMSE 1.744,80 USD, R² 0,967893, zero negative) è un benchmark esterno ai cinque regressori, non un modello autonomo.


#### Configurazione AY

| Algoritmo | MAE (USD) | RMSE (USD) | R² | Dev. MAE (USD) | Negative | Tempo (s) |
| --- | --- | --- | --- | --- | --- | --- |
| Linear Regression | 1.891,42 | 3.036,74 | 0,902743 | 4,26 | 11.172 | 110,70 |
| Ridge Regression | 1.897,77 | 3.049,43 | 0,901928 | 3,56 | 11.310 | 58,98 |
| Decision Tree | 2.606,74 | 4.094,72 | 0,823171 | 11,38 | 0 | 88,85 |
| Random Forest | 2.530,06 | 3.982,22 | 0,832753 | 8,31 | 0 | 395,42 |
| Gradient Boosting | 3.453,45 | 5.228,52 | 0,711687 | 19,57 | 5 | 62,53 |


#### Configurazione BO

| Algoritmo | MAE (USD) | RMSE (USD) | R² | Dev. MAE (USD) | Negative | Tempo (s) |
| --- | --- | --- | --- | --- | --- | --- |
| Linear Regression | 967,77 | 1.531,95 | 0,975249 | 1,67 | 1.636 | 94,75 |
| Ridge Regression | 966,43 | 1.529,65 | 0,975323 | 1,76 | 1.604 | 52,83 |
| Decision Tree | 1.032,88 | 1.623,17 | 0,972213 | 2,33 | 0 | 251,82 |
| Random Forest | 937,53 | 1.589,44 | 0,973356 | 3,23 | 0 | 766,21 |
| Gradient Boosting | 1.229,53 | 1.843,37 | 0,964163 | 67,93 | 1 | 70,62 |

I tempi equivalenti sommano preprocessing, fit e previsione su cinque fold per configurazione; poiché AY e BO condividono parte del preprocessing, la somma non coincide con la durata effettiva. Le durate effettive osservate sono 195,98 s (lineare), 102,49 s (Ridge), 331,32 s (albero), 1.152,39 s (foresta), 123,70 s (boosting): totale 1.905,88 s, circa 31 minuti e 46 secondi. Sono misurazioni di singole esecuzioni e non benchmark ripetuti.

![Confronto del MAE](risultati/mae_confronto_regressori.png)

_Figura da numerare. Confronto del MAE. Il MAE privilegia la lineare in AY e la foresta in BO. La linea tratteggiata in BO indica il MMR diretto (BL)._

![Confronto del RMSE](risultati/rmse_confronto_regressori.png)

_Figura da numerare. Confronto del RMSE. Il RMSE penalizza maggiormente gli errori grandi: Ridge BO supera la foresta secondo questa metrica._

![Coefficienti di determinazione](risultati/r2_confronto_regressori.png)

_Figura da numerare. Coefficienti di determinazione. R² è coerente con il RMSE sullo stesso insieme di osservazioni; non costituisce una conferma indipendente._


**AY – MAE per fold (USD)**

| Fold | Linear Regression | Ridge Regression | Decision Tree | Random Forest | Gradient Boosting |
| --- | --- | --- | --- | --- | --- |
| 1 | 1.895,50 | 1.901,03 | 2.611,83 | 2.546,47 | 3.470,93 |
| 2 | 1.883,94 | 1.891,66 | 2.618,65 | 2.526,67 | 3.463,36 |
| 3 | 1.894,28 | 1.899,64 | 2.593,52 | 2.523,62 | 3.434,27 |
| 4 | 1.893,93 | 1.900,65 | 2.617,06 | 2.525,99 | 3.472,90 |
| 5 | 1.889,47 | 1.895,87 | 2.592,65 | 2.527,57 | 3.425,80 |


**BO – MAE per fold (USD)**

| Fold | Linear Regression | Ridge Regression | Decision Tree | Random Forest | Gradient Boosting |
| --- | --- | --- | --- | --- | --- |
| 1 | 966,88 | 965,74 | 1.029,62 | 934,08 | 1.195,19 |
| 2 | 967,75 | 966,27 | 1.032,40 | 935,15 | 1.205,42 |
| 3 | 965,22 | 963,71 | 1.032,40 | 935,97 | 1.345,11 |
| 4 | 968,94 | 967,49 | 1.036,89 | 942,80 | 1.257,18 |
| 5 | 970,07 | 968,97 | 1.033,10 | 939,63 | 1.144,74 |

![MAE nei cinque fold](risultati/mae_fold_regressori.png)

_Figura da numerare. MAE nei cinque fold. I fold non sono una sequenza temporale. Il boosting BO presenta il massimo errore nel terzo fold._

![Differenze appaiate del MAE](risultati/delta_mae_fold_regressori.png)

_Figura da numerare. Differenze appaiate del MAE. Delta = MAE del modello meno MAE della lineare nello stesso fold; valori negativi indicano miglioramento._

![Variabilità del MAE](risultati/stabilita_confronto_regressori.png)

_Figura da numerare. Variabilità del MAE. La deviazione standard descrive la dispersione fra cinque fold, non un intervallo di confidenza._

La lineare è prima per MAE in tutti i fold AY, la foresta in tutti i fold BO. Ridge BO è leggermente migliore della lineare in tutti i fold, ma la differenza è modesta. Il boosting BO ha la maggiore variabilità, con un MAE di 1.345,11 USD nel terzo fold e 1.144,74 USD nel quinto.

![Previsioni negative](risultati/negative_confronto_regressori.png)

_Figura da numerare. Previsioni negative. Albero e foresta non producono prezzi negativi; le scale dei due pannelli sono distinte._

| Algoritmo | AY (%) | BO (%) |
| --- | --- | --- |
| Linear Regression | 2,4992 | 0,3660 |
| Ridge Regression | 2,5300 | 0,3588 |
| Decision Tree | 0,0000 | 0,0000 |
| Random Forest | 0,0000 | 0,0000 |
| Gradient Boosting | 0,0011 | 0,0002 |

L’assenza di prezzi negativi non implica da sola maggiore accuratezza. La correzione dei prezzi negativi e l’eventuale trasformazione del target verranno confrontate in seguito, senza scegliere utilizzando il test.

| Algoritmo | Config. | Errore medio (USD) | Errore mediano (USD) | ≤500 (%) | ≤1.000 (%) | ≤2.000 (%) | ≤5.000 (%) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Linear Regression | AY | 0,34 | -37,32 | 21,63 | 40,76 | 68,11 | 93,67 |
| Ridge Regression | AY | -0,23 | -42,01 | 21,55 | 40,61 | 67,94 | 93,64 |
| Decision Tree | AY | 7,49 | -335,29 | 17,12 | 32,19 | 55,16 | 86,59 |
| Random Forest | AY | 16,38 | -455,47 | 16,28 | 31,05 | 54,76 | 88,25 |
| Gradient Boosting | AY | 2,78 | -1.015,74 | 10,10 | 20,33 | 40,15 | 80,01 |
| Linear Regression | BO | -0,10 | 18,53 | 38,75 | 66,29 | 89,69 | 98,90 |
| Ridge Regression | BO | -0,15 | 18,54 | 38,78 | 66,33 | 89,72 | 98,91 |
| Decision Tree | BO | -0,44 | -7,44 | 38,28 | 63,81 | 87,32 | 98,72 |
| Random Forest | BO | 0,32 | -23,70 | 42,04 | 68,27 | 89,91 | 98,92 |
| Gradient Boosting | BO | 0,11 | -88,80 | 29,72 | 54,65 | 82,80 | 98,34 |

![Percentuali entro soglie di errore](risultati/soglie_errore_regressori.png)

_Figura da numerare. Percentuali entro soglie di errore. Le quattro soglie sono discrete ed equidistanti graficamente, non numericamente. Le percentuali sono cumulative, non intervalli di confidenza._

Gli errori con segno sono definiti come prezzo effettivo meno prezzo previsto: valori negativi indicano sovrastima. Le percentuali entro soglia sono calcolate sulle 447.030 previsioni OOF per combinazione. Per BO la foresta raggiunge il 68,27% entro 1.000 USD, mentre il MMR diretto raggiunge il 63,43%. Il RMSE più alto della foresta rispetto a Ridge è compatibile con una maggiore incidenza di errori grandi, da verificare sui residui individuali.

![Costo computazionale](risultati/tempi_confronto_regressori.png)

_Figura da numerare. Costo computazionale. I tempi equivalenti includono preprocessing, addestramento e previsione; sono misure di singole esecuzioni._

![Compromesso accuratezza-tempo](risultati/compromesso_regressori.png)

_Figura da numerare. Compromesso accuratezza-tempo. L’asse dei tempi è logaritmico e le scale verticali sono separate._

La frontiera di Pareto rispetto a MAE e tempo equivalente comprende lineare e Ridge per AY, Ridge e Random Forest per BO. È un confronto limitato ai cinque algoritmi e ai parametri provati, senza includere la positività o il RMSE come obiettivi aggiuntivi. Ridge AY peggiora il MAE solo dello 0,34% rispetto alla lineare, quasi dimezzando il tempo. Random Forest BO minimizza il MAE ma Ridge BO minimizza il RMSE e il tempo. Nessuno di questi risultati stabilisce una superiorità universale.

AY rimane il percorso principale; BO è complementare e utilizzabile prospetticamente solo se si dimostrerà che MMR era disponibile prima della vendita. La separazione per VIN non risolve un eventuale leakage temporale. Gli iperparametri e la gestione delle previsioni negative saranno valutati nella fase 2.3 sul training, con ricerche mirate e salvataggi intermedi per contenere il costo. La fase 2.4 sarà dedicata alla valutazione finale sul test e la 2.5 all’interpretazione e agli errori. Le singole previsioni OOF non sono state salvate nei CSV di questa fase, quindi non è possibile ricostruire da essi la distribuzione completa dei residui o gli errori per fascia di prezzo. La deviazione standard tra fold non è una misura di significatività statistica; i fold condividono parte dei dati di addestramento.


#### Esecuzione e riproducibilità

Dalla cartella principale del progetto, con le dipendenze già installate e gli script di feature engineering disponibili:

```powershell
.\.venv\Scripts\python.exe -u .\modelli\verifica_preprocessing.py
.\.venv\Scripts\python.exe -u .\modelli\confronto_regressori.py
.\.venv\Scripts\python.exe -u .\modelli\regressione_ridge.py
.\.venv\Scripts\python.exe -u .\modelli\regressione_albero.py
.\.venv\Scripts\python.exe -u .\modelli\regressione_random_forest.py
.\.venv\Scripts\python.exe -u .\modelli\regressione_gradient_boosting.py
.\.venv\Scripts\python.exe -u .\modelli\riepilogo_regressori.py
```

`preprocessing.py` e `valutazione.py` sono moduli importati dagli script e non richiedono un’esecuzione autonoma. Il riepilogo richiede i CSV dei cinque esperimenti e quello del confronto MMR; può essere rilanciato senza riaddestramento. Gli esperimenti sono stati svolti separatamente per evitare di ripetere i fit già completati. Non sono state introdotte dipendenze ulteriori. I CSV originali conservano la precisione completa.

Il riepilogo verifica la presenza delle combinazioni, l’assenza di duplicati, la coerenza di MAE, RMSE, conteggi, deviazione standard e tempi tra aggregati e fold. Le differenze appaiate usano il riferimento lineare della stessa configurazione e dello stesso fold. Le metriche aggregate OOF non sono in generale la media delle metriche dei fold: in particolare RMSE si ricava dalla radice della media ponderata degli errori quadratici, non dalla media dei RMSE; R² viene calcolato sul target OOF complessivo. I fold hanno qui uguale numerosità.

#### Inventario della fase 2.2

| File | Funzione |
| --- | --- |
| `modelli/preprocessing.py` | Preparazione condivisa AY e BO |
| `modelli/verifica_preprocessing.py` | Controlli di dimensionalità, memoria e corrispondenza delle matrici |
| `modelli/valutazione.py` | Cross-validation, metriche OOF e salvataggio CSV |
| `modelli/confronto_regressori.py` | Riproduzione della regressione lineare |
| `modelli/regressione_ridge.py` | Valutazione Ridge |
| `modelli/regressione_albero.py` | Valutazione Decision Tree |
| `modelli/regressione_random_forest.py` | Valutazione Random Forest |
| `modelli/regressione_gradient_boosting.py` | Valutazione Gradient Boosting |
| `modelli/riepilogo_regressori.py` | Consolidamento CSV e generazione dei grafici senza addestramento |
| `risultati/risultati_regressione_riferimento.csv` | Metriche aggregate OOF (2 righe) |
| `risultati/fold_regressione_riferimento.csv` | Metriche dei fold (10 righe) |
| `risultati/risultati_regressione_ridge.csv` | Metriche aggregate OOF (2 righe) |
| `risultati/fold_regressione_ridge.csv` | Metriche dei fold (10 righe) |
| `risultati/risultati_regressione_albero.csv` | Metriche aggregate OOF (2 righe) |
| `risultati/fold_regressione_albero.csv` | Metriche dei fold (10 righe) |
| `risultati/risultati_regressione_random_forest.csv` | Metriche aggregate OOF (2 righe) |
| `risultati/fold_regressione_random_forest.csv` | Metriche dei fold (10 righe) |
| `risultati/risultati_regressione_gradient_boosting.csv` | Metriche aggregate OOF (2 righe) |
| `risultati/fold_regressione_gradient_boosting.csv` | Metriche dei fold (10 righe) |
| `risultati/confronto_lineare_ridge.csv` | Confronto con la lineare (2 righe) |
| `risultati/confronto_lineare_albero.csv` | Confronto con la lineare (2 righe) |
| `risultati/confronto_random_forest.csv` | Confronto con tre regressori (6 righe) |
| `risultati/confronto_gradient_boosting.csv` | Confronto con quattro regressori (8 righe) |
| `risultati/risultati_confronto_regressori.csv` | Riepilogo consolidato (10 righe, 21 colonne) |
| `risultati/fold_confronto_regressori.csv` | Riepilogo dei fold (50 righe, 20 colonne) |
| `risultati/delta_fold_confronto_regressori.csv` | Differenze appaiate (50 righe, 4 colonne) |
| `risultati/mae_confronto_regressori.png` | Confronto del MAE |
| `risultati/rmse_confronto_regressori.png` | Confronto del RMSE |
| `risultati/r2_confronto_regressori.png` | Coefficienti di determinazione |
| `risultati/negative_confronto_regressori.png` | Previsioni negative |
| `risultati/tempi_confronto_regressori.png` | Costo computazionale |
| `risultati/stabilita_confronto_regressori.png` | Variabilità del MAE |
| `risultati/mae_fold_regressori.png` | MAE nei cinque fold |
| `risultati/delta_mae_fold_regressori.png` | Differenze appaiate del MAE |
| `risultati/compromesso_regressori.png` | Compromesso accuratezza-tempo |
| `risultati/soglie_errore_regressori.png` | Percentuali entro soglie di errore |


### 2.3 – Ottimizzazione mirata degli iperparametri (prima parte)

Le configurazioni AY e BO mantengono il preprocessing della fase 2.2, rispettivamente senza e con MMR. La selezione avviene esclusivamente sulle 447.030 vendite del training, con GroupKFold per VIN. Il test di 111.769 vendite non entra in questi esperimenti; era stato tuttavia consultato nelle regressioni preliminari, quindi non va descritto come completamente indipendente da ogni scelta precedente. Il MAE è il criterio principale, integrato da RMSE, complessità, stabilità e costo. Le ricerche a due fold sono screening, non stime indipendenti né dimostrazioni di ottimalità globale.

#### 2.3.1 – Ridge Regression

La penalizzazione L2 limita l'ampiezza dei coefficienti senza imporne l'annullamento. Abbiamo confrontato alpha = 0,01; 0,1; 1; 10; 100; 1.000 su cinque fold, recuperando il riferimento alpha=1. Per BO abbiamo poi provato 20, 50, 200 e 500. Solver lsqr, tolleranza 1e-6, max_iter=10000 e intercetta invariati. La scelta AY è alpha=0,01: il vantaggio rispetto alla regressione lineare è marginale. Per BO scegliamo alpha=100: alpha=200 ha un MAE praticamente identico; alpha=50 presenta RMSE leggermente inferiore. La scelta non elimina le previsioni negative.


| configurazione | alpha | mae | rmse | negative | tempo_totale |
| --- | --- | --- | --- | --- | --- |
| AY | 0,01 | 1.891,39 | 3.036,54 | 11.169 | 108,38 |
| AY | 0,10 | 1.891,94 | 3.037,10 | 11.178 | 92,09 |
| AY | 1,00 | 1.897,77 | 3.049,43 | 11.310 | 58,98 |
| AY | 10,00 | 1.944,50 | 3.134,83 | 12.353 | 33,22 |
| AY | 100,00 | 2.188,64 | 3.633,97 | 15.550 | 20,59 |
| AY | 1.000,00 | 2.725,31 | 4.575,69 | 16.078 | 15,58 |
| BO | 0,01 | 967,74 | 1.531,87 | 1.636 | 97,94 |
| BO | 0,10 | 967,46 | 1.531,35 | 1.627 | 83,30 |
| BO | 1,00 | 966,43 | 1.529,65 | 1.604 | 52,83 |
| BO | 10,00 | 964,23 | 1.527,28 | 1.572 | 30,86 |
| BO | 100,00 | 962,37 | 1.526,77 | 1.575 | 20,13 |
| BO | 1.000,00 | 964,18 | 1.530,50 | 1.501 | 15,96 |


Affinamento BO (include riferimenti già calcolati):

| configurazione | alpha | mae | rmse | negative | tempo_totale |
| --- | --- | --- | --- | --- | --- |
| BO | 0,01 | 967,74 | 1.531,87 | 1.636 | 97,94 |
| BO | 0,10 | 967,46 | 1.531,35 | 1.627 | 83,30 |
| BO | 1,00 | 966,43 | 1.529,65 | 1.604 | 52,83 |
| BO | 10,00 | 964,23 | 1.527,28 | 1.572 | 30,86 |
| BO | 20,00 | 963,45 | 1.526,73 | 1.568 | 25,96 |
| BO | 50,00 | 962,67 | 1.526,51 | 1.568 | 22,29 |
| BO | 100,00 | 962,37 | 1.526,77 | 1.575 | 20,13 |
| BO | 200,00 | 962,37 | 1.527,39 | 1.567 | 18,27 |
| BO | 500,00 | 962,96 | 1.528,78 | 1.534 | 16,50 |
| BO | 1.000,00 | 964,18 | 1.530,50 | 1.501 | 15,96 |


![MAE della ricerca Ridge](risultati/mae_ottimizzazione_ridge.png)

![MAE dell’affinamento Ridge](risultati/mae_affinamento_ridge.png)

#### 2.3.2 – Decision Tree Regressor

Abbiamo studiato la profondità massima e successivamente la numerosità minima delle foglie. Screening sui primi due fold e completamento dei candidati sui cinque fold; i riferimenti già disponibili sono stati riutilizzati. La ricerca di profondità comprende 10, 15, 20, 30, 40 e None. Per AY scegliamo alberi senza limite esplicito di profondità, min_samples_leaf=5 e min_samples_split=10 (strategia B); per BO profondità 10, foglia minima 20 e split minimo 40 (strategia D). Criterio squared_error, splitter best, max_features=None e random_state=42 invariati. Per AY la foglia minima 2 produce RMSE inferiore ma MAE e gap maggiori rispetto a B. Per BO il beneficio della strategia D rispetto al riferimento della ricerca foglie è modesto. Entrambi gli alberi selezionati producono zero previsioni negative.


| configurazione | max_depth | mae | rmse | gap_mae | tempo_totale |
| --- | --- | --- | --- | --- | --- |
| AY | 20 | 2.606,74 | 4.094,72 | None | 88,85 |
| AY | 40 | 1.908,09 | 3.299,84 | 275,38 | 178,55 |
| AY | None | 1.747,78 | 3.156,90 | 356,48 | 239,01 |
| BO | 10 | 975,60 | 1.557,63 | 19,74 | 51,39 |
| BO | 15 | 994,26 | 1.585,58 | 92,86 | 145,83 |
| BO | 20 | 1.032,88 | 1.623,17 | None | 251,82 |

| configurazione | max_depth | min_samples_leaf | min_samples_split | mae | rmse | gap_mae | tempo_totale |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AY | None | 2 | 4 | 1.697,95 | 2.892,76 | 1.125,03 | 770,07 |
| AY | None | 5 | 10 | 1.679,74 | 2.912,88 | 593,51 | 340,45 |
| AY | None | 10 | 20 | 1.747,78 | 3.156,90 | 356,48 | 239,01 |
| BO | 10 | 10 | 20 | 975,60 | 1.557,63 | 19,74 | 51,39 |
| BO | 10 | 20 | 40 | 975,20 | 1.558,66 | 17,58 | 51,66 |
| BO | 10 | 50 | 100 | 975,84 | 1.566,36 | 14,83 | 51,73 |


Screening preliminari (due fold):

| configurazione | max_depth | fold_valutati | mae_medio | delta_vs_20 | finalista |
| --- | --- | --- | --- | --- | --- |
| AY | 10 | 2,00 | 3.545,67 | 930,43 | no |
| AY | 15 | 2,00 | 3.002,00 | 386,76 | no |
| AY | 20 | 2,00 | 2.615,24 | 0,00 | si |
| AY | 30 | 2,00 | 2.148,03 | -467,21 | no |
| AY | 40 | 2,00 | 1.922,11 | -693,13 | si |
| AY | None | 2,00 | 1.746,34 | -868,90 | si |
| BO | 10 | 2,00 | 974,57 | -56,44 | si |
| BO | 15 | 2,00 | 992,65 | -38,36 | si |
| BO | 20 | 2,00 | 1.031,01 | 0,00 | si |
| BO | 30 | 2,00 | 1.062,69 | 31,68 | no |
| BO | 40 | 2,00 | 1.065,10 | 34,08 | no |
| BO | None | 2,00 | 1.065,18 | 34,17 | no |

| configurazione | strategia | max_depth | min_samples_leaf | min_samples_split | fold_valutati | mae_medio | delta_vs_C | finalista |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AY | A | None | 2 | 4 | 2,00 | 1.704,19 | -42,15 | si |
| AY | B | None | 5 | 10 | 2,00 | 1.685,45 | -60,89 | si |
| AY | C | None | 10 | 20 | 2,00 | 1.746,34 | 0,00 | si |
| AY | D | None | 20 | 40 | 2,00 | 1.880,24 | 133,90 | no |
| AY | E | None | 50 | 100 | 2,00 | 2.170,98 | 424,64 | no |
| BO | A | 10 | 2 | 4 | 2,00 | 978,47 | 3,89 | no |
| BO | B | 10 | 5 | 10 | 2,00 | 975,79 | 1,22 | no |
| BO | C | 10 | 10 | 20 | 2,00 | 974,57 | 0,00 | si |
| BO | D | 10 | 20 | 40 | 2,00 | 974,50 | -0,08 | si |
| BO | E | 10 | 50 | 100 | 2,00 | 975,06 | 0,49 | si |
| BO | F | 5 | 10 | 20 | 2,00 | 1.171,89 | 197,32 | no |
| BO | G | 8 | 10 | 20 | 2,00 | 993,48 | 18,90 | no |


![Profondità e MAE](risultati/mae_profondita_albero.png)

![Dimensione minima delle foglie e MAE](risultati/mae_foglie_albero.png)

#### 2.3.3 – Random Forest Regressor

La ricerca è sequenziale: struttura, max_features, max_samples, numero di alberi e validazione completa. Le prime tre ricerche utilizzano 10 alberi e i primi due fold. Bootstrap con reinserimento, random_state=42 e n_jobs=4 rimangono invariati. Il parametro max_samples indica il numero di estrazioni, non il numero di osservazioni distinte.

**a) Struttura degli alberi.** Il riferimento R ha profondità 20, foglia minima 10 e split minimo 20. Si selezionano per il passaggio successivo AY B e C, BO R e F.


| configurazione | strategia | max_depth | min_samples_leaf | min_samples_split | mae | rmse | tempo_totale |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AY | R | 20 | 10 | 20 | 2.554,46 | 4.024,01 | 37,13 |
| AY | A | 40 | 10 | 20 | 1.881,07 | 3.293,55 | 69,39 |
| AY | B | None | 10 | 20 | 1.724,69 | 3.135,82 | 88,72 |
| AY | C | None | 5 | 10 | 1.559,78 | 2.748,35 | 121,92 |
| BO | R | 20 | 10 | 20 | 965,61 | 1.650,91 | 68,01 |
| BO | D | 10 | 10 | 20 | 1.177,16 | 1.964,48 | 16,59 |
| BO | E | 10 | 20 | 40 | 1.209,83 | 2.058,96 | 16,19 |
| BO | F | 15 | 10 | 20 | 999,08 | 1.663,23 | 40,53 |


**b.1) Campionamento delle feature.** La frazione 0,5 viene scelta per AY C e BO F. Per AY la frazione 1 migliora marginalmente il MAE ma peggiora RMSE, gap e costo rispetto a 0,5. Per BO F con 0,5 offre un compromesso migliore rispetto a R con 0,5.

| configurazione | strategia | max_features | mae | rmse | gap_mae | tempo_totale |
| --- | --- | --- | --- | --- | --- | --- |
| AY | B | 0,10 | 1.969,60 | 3.572,83 | 83,04 | 36,72 |
| AY | B | 0,30 | 1.724,69 | 3.135,82 | 144,93 | 88,72 |
| AY | B | 0,50 | 1.673,54 | 3.052,89 | 171,74 | 133,71 |
| AY | B | 1,00 | 1.667,41 | 3.059,81 | 204,51 | 232,02 |
| AY | C | 0,10 | 1.750,10 | 3.084,16 | 142,55 | 50,64 |
| AY | C | 0,30 | 1.559,78 | 2.748,35 | 246,12 | 121,92 |
| AY | C | 0,50 | 1.523,08 | 2.704,25 | 287,41 | 179,59 |
| AY | C | 1,00 | 1.517,39 | 2.716,94 | 330,23 | 311,97 |
| BO | R | 0,10 | 1.344,99 | 2.255,60 | 24,15 | 18,71 |
| BO | R | 0,30 | 965,61 | 1.650,91 | 65,27 | 68,01 |
| BO | R | 0,50 | 941,93 | 1.548,98 | 89,68 | 125,06 |
| BO | R | 1,00 | 946,05 | 1.531,81 | 107,61 | 246,06 |
| BO | F | 0,10 | 1.803,83 | 3.063,22 | 11,48 | 12,26 |
| BO | F | 0,30 | 999,08 | 1.663,23 | 36,15 | 40,53 |
| BO | F | 0,50 | 940,18 | 1.535,08 | 51,45 | 78,22 |
| BO | F | 1,00 | 942,63 | 1.528,77 | 62,58 | 158,71 |


**b.2) Campionamento delle osservazioni.** AY sceglie 1,0, che migliora entrambi i fold; BO conserva 0,8, pur avendo 1,0 un MAE medio inferiore di circa 0,99 USD: RMSE, costo e complessità favoriscono 0,8.

| configurazione | max_samples | mae | rmse | gap_mae | tempo_totale |
| --- | --- | --- | --- | --- | --- |
| AY | 0,50 | 1.607,33 | 2.881,29 | 217,65 | 130,70 |
| AY | 0,80 | 1.523,08 | 2.704,25 | 287,41 | 179,59 |
| AY | 1,00 | 1.489,92 | 2.656,26 | 319,63 | 208,67 |
| BO | 0,50 | 945,21 | 1.556,14 | 40,75 | 60,14 |
| BO | 0,80 | 940,18 | 1.535,08 | 51,45 | 78,22 |
| BO | 1,00 | 939,19 | 1.539,01 | 55,62 | 87,65 |


**c) Numero di alberi.** Con warm_start si costruiscono progressivamente 10, 20, 30 e 50 alberi sulla stessa matrice di training. In totale 200 alberi invece di 440 per gli addestramenti indipendenti, risparmio teorico del 54,55% sul numero di alberi (non necessariamente sul tempo). I miglioramenti marginali motivano l’arresto a 50; 100 non è stato sperimentato.

| configurazione | n_estimators | mae | rmse | gap_mae | tempo_totale |
| --- | --- | --- | --- | --- | --- |
| AY | 10 | 1.489,92 | 2.656,26 | 319,63 | 209,20 |
| AY | 20 | 1.468,07 | 2.609,74 | 321,29 | 412,05 |
| AY | 30 | 1.457,88 | 2.592,60 | 320,98 | 614,98 |
| AY | 50 | 1.449,21 | 2.570,46 | 320,58 | 975,12 |
| BO | 10 | 940,18 | 1.535,08 | 51,45 | 77,48 |
| BO | 20 | 934,64 | 1.531,26 | 50,96 | 147,57 |
| BO | 30 | 933,61 | 1.529,14 | 50,43 | 221,98 |
| BO | 50 | 930,73 | 1.525,41 | 50,22 | 352,10 |


![MAE dello screening strutturale](risultati/mae_struttura_random_forest.png)

![MAE al variare delle feature](risultati/mae_feature_random_forest.png)

![MAE al variare del campionamento](risultati/mae_samples_random_forest.png)

![MAE al variare del numero di alberi](risultati/mae_estimators_random_forest.png)

**d) Validazione completa.** Si recuperano i quattro modelli dei primi due fold dai checkpoint joblib, si ricalcolano le previsioni e si addestrano sei nuove foreste per i fold 3–5. La sessione dura 1.948,71 s. Le configurazioni sono AY C (max_depth=None, min_samples_leaf=5, min_samples_split=10, max_features=0,5, max_samples=1,0) e BO F (15, 10, 20, 0,5, 0,8). Entrambe hanno 50 alberi, squared_error, bootstrap=True, random_state=42, n_jobs=4, oob_score=False. La copertura OOF è completa secondo il terminale. Le metriche aggregate si riferiscono alle singole previsioni OOF, non alla media degli R² dei fold.


| configurazione | fold | mae | rmse | gap_mae | negative |
| --- | --- | --- | --- | --- | --- |
| AY | 1 | 1.448,49 | 2.589,00 | 322,60 | 0 |
| BO | 1 | 929,30 | 1.533,98 | 50,53 | 0 |
| AY | 2 | 1.449,93 | 2.551,79 | 318,55 | 0 |
| BO | 2 | 932,17 | 1.516,78 | 49,91 | 0 |
| AY | 3 | 1.451,83 | 2.508,93 | 323,88 | 0 |
| BO | 3 | 929,08 | 1.487,28 | 48,83 | 0 |
| AY | 4 | 1.455,02 | 2.554,96 | 322,74 | 0 |
| BO | 4 | 936,52 | 1.546,83 | 58,15 | 0 |
| AY | 5 | 1.449,61 | 2.547,36 | 322,57 | 0 |
| BO | 5 | 933,16 | 1.514,32 | 54,26 | 0 |


| configurazione | mae | rmse | r2 | negative | deviazione_mae | mae_training | gap_mae | tempo_totale |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AY | 1.450,98 | 2.550,54 | 0,931393 | 0 | 2,29 | 1.128,91 | 322,07 | 2.375,61 |
| BO | 932,05 | 1.519,97 | 0,975634 | 0 | 2,74 | 879,71 | 52,33 | 860,87 |


| configurazione | errore_medio | errore_mediano | entro_500 | entro_1000 | entro_2000 | entro_5000 |
| --- | --- | --- | --- | --- | --- | --- |
| AY | 23,21 | -116,91 | 31,09 | 53,97 | 78,68 | 96,04 |
| BO | -0,05 | -15,53 | 41,96 | 68,18 | 89,95 | 98,97 |


I valori delle soglie sono percentuali cumulative; l’errore con segno è prezzo effettivo meno previsto. Rispetto alla foresta iniziale AY riduce il MAE del 42,65% e BO dello 0,58%; il RMSE si riduce rispettivamente del 35,95% e 4,37%. AY ha un gap medio di 322,07 USD, BO di 52,33 USD. I gap non dimostrano assenza di overfitting. I tempi equivalenti includono preprocessing, fit e previsione, non diagnostica, e comprendono i fit storici; non coincidono con la durata della sessione. AY richiede circa sei volte il tempo iniziale. Il fit domina il costo: una revisione del preprocessing da sola non può eliminare il costo intrinseco della foresta.

![Confronto MAE iniziale e ottimizzato](risultati/mae_validazione_random_forest.png)

![Confronto RMSE](risultati/rmse_validazione_random_forest.png)

![Confronto tempi equivalenti](risultati/tempo_totale_validazione_random_forest.png)

![MAE nei cinque fold](risultati/mae_fold_validazione_random_forest.png)

![Training e validazione](risultati/gap_validazione_random_forest.png)

#### Bilancio provvisorio prima della revisione del codice

| Regressore | MAE AY (USD) | MAE BO (USD) |
| --- | ---: | ---: |
| Linear Regression | 1.891,42 | 967,77 |
| Ridge ottimizzata | 1.891,39 | 962,37 |
| Decision Tree ottimizzato | 1.679,74 | 975,20 |
| Random Forest ottimizzata | 1.450,98 | 932,05 |
| Gradient Boosting iniziale | 3.453,45 | 1.229,53 |

La Random Forest è il miglior modello per MAE tra quelli provati, non una scelta finale sul test. BO rimane complementare e condizionato alla disponibilità del MMR prima della vendita; la separazione per VIN non risolve eventuali problemi temporali del MMR. Prima di ottimizzare Gradient Boosting si prevede una revisione del codice su un ramo separato, con verifica di equivalenza, conservazione degli output storici e benchmark. Restano aperti Gradient Boosting, gestione delle previsioni negative, confronto finale, test, interpretazione, approfondimento del clustering e delle serie temporali.


#### Riproducibilità e inventario tecnico della fase 2.3

Eseguire da PowerShell nella radice del progetto con l’ambiente virtuale attivo. I comandi sono registrati per riproducibilità, non costituiscono un invito a ripetere gli esperimenti già completati. Conservare CSV e checkpoint originali; eventuali modifiche ai manifest o alle dipendenze possono invalidare il recupero.

```powershell
python -u .\modelli\ottimizzazione_ridge.py
python -u .\modelli\affinamento_ridge.py
python -u .\modelli\ottimizzazione_profondita_albero.py
python -u .\modelli\ottimizzazione_foglie_albero.py
python -u .\modelli\screening_struttura_random_forest.py
python -u .\modelli\screening_feature_random_forest.py
python -u .\modelli\screening_samples_random_forest.py
python -u .\modelli\screening_estimators_random_forest.py
python -u .\modelli\validazione_random_forest.py
```

La ricerca Ridge ha riutilizzato i risultati alpha=1; 70 nuovi fit in totale. Decision Tree: due screening e completamento candidati, 64 nuovi fit. Random Forest: struttura 16 fit, feature 24 nuovi fit, samples 8 nuovi fit, estimators 16 valutazioni progressive (200 alberi), validazione 6 nuovi fit (300 alberi) e 4 recuperi. I tempi effettivi non sono sommabili senza considerare recuperi, interruzioni e diagnostica; lo screening max_features è stato ripreso dopo un’interruzione.

I checkpoint della ricerca n_estimators conservano i modelli joblib e le metriche; la validazione usa checkpoint NPZ per previsioni e metriche. Non includere checkpoint pesanti nel commit o nello ZIP di revisione, ma conservarli localmente. Non caricare joblib da fonti non fidate. Per il refactoring conservare l’ordine delle righe, gli indici dei fold, le categorie di riferimento, le trasformazioni fit solo sul training e la semantica delle metriche. Non riutilizzare un modello con un preprocessing cambiato senza verifica.

| CSV disponibile (cartella risultati) | Righe | Colonne |
|---|---:|---:|
| `confronto_validazione_random_forest.csv` | 10 | 6 |
| `delta_estimators_random_forest.csv` | 16 | 6 |
| `delta_feature_random_forest.csv` | 32 | 7 |
| `delta_fold_affinamento_ridge.csv` | 50 | 5 |
| `delta_fold_foglie_albero.csv` | 30 | 6 |
| `delta_samples_random_forest.csv` | 12 | 7 |
| `delta_struttura_random_forest.csv` | 16 | 6 |
| `fold_affinamento_ridge.csv` | 50 | 23 |
| `fold_estimators_random_forest.csv` | 16 | 33 |
| `fold_feature_random_forest.csv` | 32 | 33 |
| `fold_foglie_albero.csv` | 42 | 30 |
| `fold_ottimizzazione_ridge.csv` | 60 | 23 |
| `fold_profondita_albero.csv` | 42 | 27 |
| `fold_samples_random_forest.csv` | 12 | 33 |
| `fold_struttura_random_forest.csv` | 16 | 32 |
| `fold_validazione_random_forest.csv` | 10 | 29 |
| `risultati_affinamento_ridge.csv` | 10 | 19 |
| `risultati_foglie_albero.csv` | 6 | 29 |
| `risultati_ottimizzazione_ridge.csv` | 12 | 19 |
| `risultati_profondita_albero.csv` | 6 | 26 |
| `risultati_validazione_random_forest.csv` | 2 | 24 |
| `screening_estimators_random_forest.csv` | 8 | 27 |
| `screening_feature_random_forest.csv` | 16 | 27 |
| `screening_foglie_albero.csv` | 12 | 9 |
| `screening_profondita_albero.csv` | 12 | 6 |
| `screening_samples_random_forest.csv` | 6 | 27 |
| `screening_struttura_random_forest.csv` | 8 | 26 |

I grafici della fase (nomi PNG nel progetto, copie WEBP disponibili per verifica):

- `risultati/delta_estimators_random_forest.png`
- `risultati/delta_feature_random_forest.png`
- `risultati/delta_fold_affinamento_ridge.png`
- `risultati/delta_fold_foglie_albero.png`
- `risultati/delta_samples_random_forest.png`
- `risultati/delta_struttura_random_forest.png`
- `risultati/foglie_feature_random_forest.png`
- `risultati/foglie_foglie_albero.png`
- `risultati/foglie_profondita_albero.png`
- `risultati/foglie_samples_random_forest.png`
- `risultati/foglie_struttura_random_forest.png`
- `risultati/gap_estimators_random_forest.png`
- `risultati/gap_feature_random_forest.png`
- `risultati/gap_foglie_albero.png`
- `risultati/gap_profondita_albero.png`
- `risultati/gap_samples_random_forest.png`
- `risultati/gap_struttura_random_forest.png`
- `risultati/gap_validazione_random_forest.png`
- `risultati/mae_affinamento_ridge.png`
- `risultati/mae_estimators_random_forest.png`
- `risultati/mae_feature_random_forest.png`
- `risultati/mae_foglie_albero.png`
- `risultati/mae_fold_validazione_random_forest.png`
- `risultati/mae_ottimizzazione_ridge.png`
- `risultati/mae_profondita_albero.png`
- `risultati/mae_samples_random_forest.png`
- `risultati/mae_struttura_random_forest.png`
- `risultati/mae_validazione_random_forest.png`
- `risultati/negative_affinamento_ridge.png`
- `risultati/negative_ottimizzazione_ridge.png`
- `risultati/rmse_affinamento_ridge.png`
- `risultati/rmse_estimators_random_forest.png`
- `risultati/rmse_feature_random_forest.png`
- `risultati/rmse_foglie_albero.png`
- `risultati/rmse_ottimizzazione_ridge.png`
- `risultati/rmse_profondita_albero.png`
- `risultati/rmse_samples_random_forest.png`
- `risultati/rmse_struttura_random_forest.png`
- `risultati/rmse_validazione_random_forest.png`
- `risultati/screening_foglie_albero.png`
- `risultati/screening_profondita_albero.png`
- `risultati/stabilita_affinamento_ridge.png`
- `risultati/stabilita_estimators_random_forest.png`
- `risultati/stabilita_ottimizzazione_ridge.png`
- `risultati/tempi_affinamento_ridge.png`
- `risultati/tempi_estimators_random_forest.png`
- `risultati/tempi_feature_random_forest.png`
- `risultati/tempi_foglie_albero.png`
- `risultati/tempi_ottimizzazione_ridge.png`
- `risultati/tempi_profondita_albero.png`
- `risultati/tempi_samples_random_forest.png`
- `risultati/tempi_struttura_random_forest.png`
- `risultati/tempo_totale_validazione_random_forest.png`

Le tabelle sono derivate dai CSV disponibili. Le previsioni individuali e i checkpoint effettivi sul PC non sono stati rieseguiti durante questo aggiornamento. Prima di ogni commit verificare git status e aggiungere soltanto i file pertinenti.


#### 2.3.4 – Gradient Boosting Regressor

La ricerca degli iperparametri è stata svolta sui fold 1 e 2 del training, separati per VIN (89.406 osservazioni di validazione per fold). AY usa le caratteristiche del veicolo; BO aggiunge MMR, la cui disponibilità prima della vendita non è accertata. Il test set non è stato usato in questa fase di selezione. Si è adottata una ricerca sequenziale, non una griglia cartesiana esaustiva, privilegiando il MAE e considerando RMSE, gap e costo computazionale.

##### 2.3.4.a.1 – Screening della profondità

| Config. | max_depth | MAE (USD) | RMSE (USD) | Gap MAE (USD) | Tempo equivalente (s) |
| --- | --- | --- | --- | --- | --- |
| AY | 4 | 3.467,15 | 5.246,87 | 2,59 | 25,10 |
| AY | 6 | 3.021,66 | 4.574,55 | 6,66 | 37,30 |
| AY | 8 | 2.686,53 | 4.089,90 | 12,88 | 55,19 |
| AY | 10 | 2.390,01 | 3.689,15 | 22,91 | 78,35 |
| BO | 4 | 1.200,31 | 1.814,86 | 1,99 | 27,63 |
| BO | 2 | 1.818,52 | 2.723,03 | -3,30 | 16,78 |
| BO | 6 | 1.029,29 | 1.617,81 | 6,08 | 48,57 |
| BO | 8 | 973,31 | 1.556,53 | 14,85 | 79,02 |

Scelta: AY: 10; BO: 8, da approfondire.

Fonte: `risultati/screening_struttura_gradient_boosting.csv`. I tempi sono equivalenti per due fold, non la durata effettiva di ogni sessione. Le righe di riferimento sono riutilizzate, quindi non sommare i tempi delle tabelle per stimare il costo della ricerca.

##### 2.3.4.a.2 – Affinamento della profondità

| Config. | max_depth | MAE (USD) | RMSE (USD) | Gap MAE (USD) | Tempo equivalente (s) |
| --- | --- | --- | --- | --- | --- |
| AY | 10 | 2.390,01 | 3.689,15 | 22,91 | 78,35 |
| AY | 12 | 2.185,71 | 3.432,69 | 36,02 | 103,92 |
| AY | 15 | 1.955,66 | 3.149,14 | 57,51 | 157,62 |
| AY | 20 | 1.715,33 | 2.876,77 | 94,64 | 238,82 |
| BO | 8 | 973,31 | 1.556,53 | 14,85 | 79,02 |
| BO | 10 | 940,51 | 1.519,64 | 26,16 | 125,86 |
| BO | 12 | 923,29 | 1.498,88 | 42,29 | 192,81 |
| BO | 15 | 914,25 | 1.491,47 | 76,21 | 310,40 |

Scelta: AY: 20; BO: 12, preferito a 15 per il costo inferiore.

Fonte: `risultati/screening_affinamento_profondita_gradient_boosting.csv`. I tempi sono equivalenti per due fold, non la durata effettiva di ogni sessione. Le righe di riferimento sono riutilizzate, quindi non sommare i tempi delle tabelle per stimare il costo della ricerca.

##### 2.3.4.a.3 – Dimensione delle foglie

| Config. | min_samples_leaf | min_samples_split | MAE (USD) | RMSE (USD) | Gap MAE (USD) | Tempo equivalente (s) |
| --- | --- | --- | --- | --- | --- | --- |
| AY | 10 | 20 | 1.715,33 | 2.876,77 | 94,64 | 238,82 |
| AY | 5 | 10 | 1.652,68 | 2.612,38 | 127,01 | 269,69 |
| AY | 20 | 40 | 1.789,54 | 3.047,33 | 65,33 | 205,95 |
| AY | 50 | 100 | 1.927,77 | 3.466,04 | 43,38 | 173,94 |
| BO | 10 | 20 | 923,29 | 1.498,88 | 42,29 | 192,81 |
| BO | 5 | 10 | 921,03 | 1.490,50 | 50,84 | 199,33 |
| BO | 20 | 40 | 924,84 | 1.505,44 | 35,80 | 186,62 |
| BO | 50 | 100 | 933,48 | 1.540,41 | 26,42 | 171,49 |

Scelta: AY: 5/10; BO: 10/20, per il beneficio marginale delle foglie più piccole.

Fonte: `risultati/screening_foglie_gradient_boosting.csv`. I tempi sono equivalenti per due fold, non la durata effettiva di ogni sessione. Le righe di riferimento sono riutilizzate, quindi non sommare i tempi delle tabelle per stimare il costo della ricerca.

##### 2.3.4.b.1 – Selezione delle feature per split

| Config. | max_features | MAE (USD) | RMSE (USD) | Gap MAE (USD) | Tempo equivalente (s) |
| --- | --- | --- | --- | --- | --- |
| AY | 0.3 | 1.652,68 | 2.612,38 | 127,01 | 269,69 |
| AY | 0.1 | 1.813,07 | 2.822,60 | 64,87 | 98,79 |
| AY | 0.5 | 1.611,41 | 2.552,87 | 148,08 | 397,92 |
| AY | 1.0 | 1.586,17 | 2.515,60 | 166,93 | 678,20 |
| BO | 0.3 | 923,29 | 1.498,88 | 42,29 | 192,81 |
| BO | 0.1 | 1.146,01 | 1.797,23 | 18,39 | 52,11 |
| BO | 0.5 | 910,17 | 1.478,21 | 53,25 | 340,47 |
| BO | 1.0 | 915,45 | 1.487,27 | 58,76 | 654,38 |

Scelta: 0,5 per entrambi: compromesso per AY, migliore MAE per BO.

Fonte: `risultati/screening_feature_gradient_boosting.csv`. I tempi sono equivalenti per due fold, non la durata effettiva di ogni sessione. Le righe di riferimento sono riutilizzate, quindi non sommare i tempi delle tabelle per stimare il costo della ricerca.

##### 2.3.4.b.2 – Campionamento delle osservazioni

| Config. | subsample | MAE (USD) | RMSE (USD) | Gap MAE (USD) | Tempo equivalente (s) |
| --- | --- | --- | --- | --- | --- |
| AY | 0.5 | 1.611,41 | 2.552,87 | 148,08 | 397,92 |
| AY | 0.8 | 1.558,29 | 2.468,17 | 199,99 | 537,93 |
| AY | 1.0 | 1.544,72 | 2.457,08 | 228,43 | 567,78 |
| BO | 0.5 | 910,17 | 1.478,21 | 53,25 | 340,47 |
| BO | 0.8 | 908,23 | 1.475,46 | 65,77 | 428,05 |
| BO | 1.0 | 908,34 | 1.477,11 | 73,49 | 424,51 |

Scelta: AY: 1,0; BO: 0,5, per il risparmio di tempo a fronte di una differenza minima di MAE.

Fonte: `risultati/screening_subsample_gradient_boosting.csv`. I tempi sono equivalenti per due fold, non la durata effettiva di ogni sessione. Le righe di riferimento sono riutilizzate, quindi non sommare i tempi delle tabelle per stimare il costo della ricerca.

##### 2.3.4.c.1 – Numero di alberi

| Config. | n_estimators | MAE (USD) | RMSE (USD) | Gap MAE (USD) | Tempo equivalente (s) |
| --- | --- | --- | --- | --- | --- |
| AY | 50 | 1.544,72 | 2.457,08 | 228,43 | 586,68 |
| AY | 75 | 1.414,90 | 2.289,32 | 253,12 | 718,05 |
| AY | 100 | 1.357,49 | 2.215,65 | 269,26 | 841,25 |
| AY | 150 | 1.295,88 | 2.140,11 | 294,55 | 1.076,35 |
| BO | 50 | 910,17 | 1.478,21 | 53,25 | 337,09 |
| BO | 75 | 904,30 | 1.471,72 | 56,71 | 392,17 |
| BO | 100 | 903,38 | 1.471,18 | 58,55 | 439,08 |
| BO | 150 | 901,55 | 1.469,00 | 61,66 | 529,04 |

Scelta: 150 alberi come riferimento per entrambi; miglioramento ancora significativo per AY.

Fonte: `risultati/screening_estimators_gradient_boosting.csv`. I tempi sono equivalenti per due fold, non la durata effettiva di ogni sessione. Le righe di riferimento sono riutilizzate, quindi non sommare i tempi delle tabelle per stimare il costo della ricerca.

##### 2.3.4.c.2.a – Learning rate 0,20

| Config. | learning_rate | n_estimators | MAE (USD) | RMSE (USD) | Gap MAE (USD) | Tempo equivalente (s) |
| --- | --- | --- | --- | --- | --- | --- |
| AY | 0.1 | 50 | 1.544,72 | 2.457,08 | 228,43 | 586,68 |
| AY | 0.1 | 75 | 1.414,90 | 2.289,32 | 253,12 | 718,05 |
| AY | 0.1 | 100 | 1.357,49 | 2.215,65 | 269,26 | 841,25 |
| AY | 0.1 | 150 | 1.295,88 | 2.140,11 | 294,55 | 1.076,35 |
| AY | 0.2 | 25 | 1.556,59 | 2.471,75 | 230,83 | 286,12 |
| AY | 0.2 | 50 | 1.384,12 | 2.250,06 | 276,56 | 412,31 |
| AY | 0.2 | 75 | 1.320,47 | 2.172,90 | 305,73 | 531,32 |
| BO | 0.1 | 50 | 910,17 | 1.478,21 | 53,25 | 337,09 |
| BO | 0.1 | 75 | 904,30 | 1.471,72 | 56,71 | 392,17 |
| BO | 0.1 | 100 | 903,38 | 1.471,18 | 58,55 | 439,08 |
| BO | 0.1 | 150 | 901,55 | 1.469,00 | 61,66 | 529,04 |
| BO | 0.2 | 25 | 921,16 | 1.493,51 | 52,18 | 165,00 |
| BO | 0.2 | 50 | 916,67 | 1.489,00 | 56,91 | 209,20 |
| BO | 0.2 | 75 | 914,88 | 1.485,99 | 61,03 | 253,70 |

Scelta: 0,20 non supera il riferimento 0,10 con 150 alberi.

Fonte: `risultati/screening_learning_rate_020_gradient_boosting.csv`. I tempi sono equivalenti per due fold, non la durata effettiva di ogni sessione. Le righe di riferimento sono riutilizzate, quindi non sommare i tempi delle tabelle per stimare il costo della ricerca.

##### 2.3.4.c.2.b – Learning rate 0,05

| Config. | learning_rate | n_estimators | MAE (USD) | RMSE (USD) | Gap MAE (USD) | Tempo equivalente (s) |
| --- | --- | --- | --- | --- | --- | --- |
| AY | 0.1 | 50 | 1.544,72 | 2.457,08 | 228,43 | 586,68 |
| AY | 0.1 | 75 | 1.414,90 | 2.289,32 | 253,12 | 718,05 |
| AY | 0.1 | 100 | 1.357,49 | 2.215,65 | 269,26 | 841,25 |
| AY | 0.1 | 150 | 1.295,88 | 2.140,11 | 294,55 | 1.076,35 |
| AY | 0.2 | 25 | 1.556,59 | 2.471,75 | 230,83 | 286,12 |
| AY | 0.2 | 50 | 1.384,12 | 2.250,06 | 276,56 | 412,31 |
| AY | 0.2 | 75 | 1.320,47 | 2.172,90 | 305,73 | 531,32 |
| AY | 0.05 | 100 | 1.536,01 | 2.442,29 | 223,70 | 1.176,36 |
| AY | 0.05 | 150 | 1.410,19 | 2.281,73 | 246,22 | 1.436,05 |
| AY | 0.05 | 200 | 1.346,18 | 2.200,45 | 263,78 | 1.684,22 |
| BO | 0.1 | 50 | 910,17 | 1.478,21 | 53,25 | 337,09 |
| BO | 0.1 | 75 | 904,30 | 1.471,72 | 56,71 | 392,17 |
| BO | 0.1 | 100 | 903,38 | 1.471,18 | 58,55 | 439,08 |
| BO | 0.1 | 150 | 901,55 | 1.469,00 | 61,66 | 529,04 |
| BO | 0.2 | 25 | 921,16 | 1.493,51 | 52,18 | 165,00 |
| BO | 0.2 | 50 | 916,67 | 1.489,00 | 56,91 | 209,20 |
| BO | 0.2 | 75 | 914,88 | 1.485,99 | 61,03 | 253,70 |
| BO | 0.05 | 100 | 907,53 | 1.478,34 | 54,98 | 666,32 |
| BO | 0.05 | 150 | 900,97 | 1.470,04 | 58,74 | 780,75 |
| BO | 0.05 | 200 | 899,21 | 1.467,43 | 60,66 | 878,44 |

Scelta: 0,10 mantenuto per entrambi: BO a 0,05/200 migliora di soli 2,34 USD ma richiede il 66% di tempo in più.

Fonte: `risultati/screening_learning_rate_005_gradient_boosting.csv`. I tempi sono equivalenti per due fold, non la durata effettiva di ogni sessione. Le righe di riferimento sono riutilizzate, quindi non sommare i tempi delle tabelle per stimare il costo della ricerca.

##### 2.3.4.c.3 – Affinamento conclusivo AY

| Config. | n_estimators | MAE (USD) | RMSE (USD) | Gap MAE (USD) | Tempo equivalente (s) |
| --- | --- | --- | --- | --- | --- |
| AY | 150 | 1.295,88 | 2.140,11 | 294,55 | 1.076,35 |
| AY | 200 | 1.261,97 | 2.100,01 | 314,19 | 1.307,93 |
| AY | 250 | 1.240,68 | 2.075,29 | 329,78 | 1.537,13 |

Scelta: AY: 250 alberi. Il beneficio marginale decresce; non si dimostra un ottimo assoluto.

Fonte: `risultati/screening_affinamento_estimators_gradient_boosting_AY.csv`. I tempi sono equivalenti per due fold, non la durata effettiva di ogni sessione. Le righe di riferimento sono riutilizzate, quindi non sommare i tempi delle tabelle per stimare il costo della ricerca.

##### 2.3.4.d – Validazione OOF completa

Sono stati fissati loss=squared_error, learning_rate=0,1, max_features=0,5 e random_state=42. AY usa profondità 20, leaf 5, split 10, subsample 1,0 e 250 alberi; BO profondità 12, leaf 10, split 20, subsample 0,5 e 150 alberi. I quattro modelli dei primi due fold sono recuperati; per i restanti tre fold per configurazione sono stati costruiti 1.200 nuovi alberi. Ogni configurazione copre 447.030 osservazioni OOF.

| Indicatore | AY | BO |
| --- | --- | --- |
| mae | 1.240,64 | 903,06 |
| rmse | 2.061,47 | 1.453,06 |
| r2 | 0,955181 | 0,977732 |
| negative | 78 | 4 |
| errore_medio | 14,59 | -0,21 |
| errore_mediano | -51,11 | -7,43 |
| entro_500 | 33,40 | 43,00 |
| entro_1000 | 57,89 | 69,39 |
| entro_2000 | 83,04 | 90,53 |
| entro_5000 | 97,59 | 99,05 |
| deviazione_mae | 2,52 | 1,93 |
| feature_medie | 3.543,20 | 3.544,20 |
| mae_training | 910,47 | 840,43 |
| gap_mae | 330,17 | 62,63 |
| foglie_medie_albero | 1.688,56 | 343,66 |
| profondita_media_albero | 20,00 | 12,00 |
| tempo_preprocessing | 12,16 | 12,52 |
| tempo_addestramento | 3.695,04 | 1.283,07 |
| tempo_previsione | 17,06 | 7,93 |
| tempo_diagnostica | 66,83 | 31,08 |
| tempo_totale | 3.724,26 | 1.303,53 |

| Fold | MAE AY | MAE BO |
| --- | --- | --- |
| 1 | 1.241,84 | 900,25 |
| 2 | 1.239,52 | 902,85 |
| 3 | 1.243,80 | 902,01 |
| 4 | 1.241,64 | 904,28 |
| 5 | 1.236,40 | 905,91 |

| Config. | Metrica | Iniziale | Ottimizzato | Variazione % |
| --- | --- | --- | --- | --- |
| AY | mae | 3.453,45 | 1.240,64 | -64,08 |
| AY | rmse | 5.228,52 | 2.061,47 | -60,57 |
| AY | r2 | 0,711687 | 0,955181 | 34,21 |
| AY | negative | 5,00 | 78,00 | 1.460,00 |
| AY | tempo_totale | 62,53 | 3.724,26 | 5.855,64 |
| BO | mae | 1.229,53 | 903,06 | -26,55 |
| BO | rmse | 1.843,37 | 1.453,06 | -21,17 |
| BO | r2 | 0,964163 | 0,977732 | 1,41 |
| BO | negative | 1,00 | 4,00 | 300,00 |
| BO | tempo_totale | 70,62 | 1.303,53 | 1.745,72 |

Il Gradient Boosting ottiene il MAE più basso dei cinque regressori valutati finora. Rispetto alla Random Forest (1.450,98 USD AY e 932,05 USD BO), il MAE cala rispettivamente del 14,50% e del 3,11%. BO migliora anche il benchmark MMR diretto (1.085,96 USD) del 16,84%. Il gap AY è maggiore di quello BO; la bassa dispersione tra fold non esclude overfitting. I primi due fold sono stati usati per il tuning e gli altri condividono parte dei dati di addestramento: la valutazione non è indipendente. Il test era stato consultato nelle regressioni preliminari, perciò non va descritto come completamente incontaminato. Le 78 previsioni negative AY e le 4 BO saranno analizzate nella fase 2.3.5.

Il costo equivalente è la somma di preprocessing, fit e previsione, senza diagnostica, e include i tempi storici dei modelli recuperati. Dai timestamp del PC si ricostruiscono circa 51 min 34 s per la sessione finale; non è disponibile il tempo effettivo stampato prima dello spegnimento. Le differenze temporali tra regressori non sono un benchmark controllato.

![Validazione Gradient Boosting – mae](risultati/mae_validazione_gradient_boosting.png)

![Validazione Gradient Boosting – rmse](risultati/rmse_validazione_gradient_boosting.png)

![Validazione Gradient Boosting – tempo_totale](risultati/tempo_totale_validazione_gradient_boosting.png)

![Validazione Gradient Boosting – mae_fold](risultati/mae_fold_validazione_gradient_boosting.png)

![Validazione Gradient Boosting – gap](risultati/gap_validazione_gradient_boosting.png)

##### Riproducibilità e checkpoint

Dalla cartella del progetto, con la venv Windows originale, eseguire nell’ordine seguente (gli script richiedono i risultati precedenti):

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py .\modelli\screening_struttura_gradient_boosting.py
& $py .\modelli\affinamento_profondita_gradient_boosting.py
& $py .\modelli\screening_foglie_gradient_boosting.py
& $py .\modelli\screening_feature_gradient_boosting.py
& $py .\modelli\screening_subsample_gradient_boosting.py
& $py .\modelli\screening_estimators_gradient_boosting.py --massimo 150
& $py .\modelli\screening_learning_rate_gradient_boosting.py
& $py .\modelli\screening_learning_rate_005_gradient_boosting.py
& $py .\modelli\affinamento_estimators_gradient_boosting_AY.py
& $py .\modelli\validazione_gradient_boosting.py
```

Il warm_start è applicato soltanto a parità di learning rate e degli altri parametri. La validazione verifica i riferimenti storici, gli indici e la copertura OOF esattamente una volta per osservazione. I nuovi checkpoint sono salvati atomicamente in `risultati/.cache_blocco2/checkpoint_validazione_gradient_boosting/`, con manifest e lock. Il file `oof.npz` contiene `indici`, `y`, `AY`, `BO`. Non eliminare i checkpoint locali e non aggiungerli a Git.

Verifica documentale: i tre CSV finali hanno rispettivamente 2×25, 10×33 e 10×6 righe/colonne; nessun valore mancante o duplicato. Sono stati controllati i fold, le dimensioni, MAE, RMSE e conteggio negativo aggregati. La presenza dei sei joblib, dei cinque PNG e di oof.npz è confermata dall’elenco PowerShell del 5 dicembre. L’integrità interna di oof.npz e dei joblib non è stata verificata in questo aggiornamento: effettuare un controllo in sola lettura prima di procedere. Non sono stati ripetuti fit.

#### 2.3.5 – Gestione delle previsioni negative

##### 2.3.5.a – Recupero e verifica delle previsioni OOF

Si riutilizzano le previsioni out-of-fold (OOF) dei cinque regressori sulle 447.030 vendite del training, con cinque fold per VIN (89.406 osservazioni di validazione ciascuno). Il test da 111.769 vendite non viene utilizzato in questa fase. I 31 archivi NPZ selezionati contengono le previsioni di Ridge, Decision Tree, Random Forest e Gradient Boosting; sono stati verificati gli indici dei 30 checkpoint per fold tramite SHA256, la copertura unitaria, l'assenza di valori non finiti e le metriche storiche. Il vettore dei prezzi reali del Gradient Boosting coincide byte per byte con quello ricaricato dal training. Per la regressione lineare sono stati effettuati solo dieci nuovi fit, con preprocessing condiviso e costruttore storico: MAE, RMSE, R² e numero di negative coincidono alla precisione visualizzata. Non è possibile verificare l'identità delle singole previsioni lineari con quelle storiche non archiviate.

Sono state salvate e rilette 4.470.300 previsioni originali (3.576.240 recuperate, 894.060 ricostruite) in un archivio locale unificato. Non sono stati ripetuti i fit degli altri quattro regressori. La verifica riguarda le previsioni NPZ e non certifica l'integrità di tutti i modelli joblib.

##### 2.3.5.b – Frequenza, profili e sovrapposizione

Le 25.634 previsioni negative sono conteggi di coppie osservazione-modello-configurazione, non di veicoli distinti. AY ne presenta 22.419 e BO 3.215. Le due regressioni lineari sono prive di vincoli sul segno, mentre gli alberi singoli e le foreste adottate prevedono medie di target positivi. Il boosting additivo può invece produrre valori negativi.

| Modello | Configurazione | Negative | Incidenza (%) | Minimo negativo ($) | Mediana negativa ($) |
|---|---|---:|---:|---:|---:|
| Linear Regression | AY | 11172 | 2.499161 | -13.030,16 | -1.117,56 |
| Linear Regression | BO | 1636 | 0.365971 | -5.059,63 | -324,47 |
| Ridge | AY | 11169 | 2.498490 | -13.031,04 | -1.119,11 |
| Ridge | BO | 1575 | 0.352325 | -5.026,66 | -296,12 |
| Decision Tree | AY | 0 | 0.000000 | — | — |
| Decision Tree | BO | 0 | 0.000000 | — | — |
| Random Forest | AY | 0 | 0.000000 | — | — |
| Random Forest | BO | 0 | 0.000000 | — | — |
| Gradient Boosting | AY | 78 | 0.017448 | -1.920,34 | -304,52 |
| Gradient Boosting | BO | 4 | 0.000895 | -773,34 | -431,83 |

Nella fascia [0, 5.000) USD (81.932 vendite), le negative AY sono 11.064 per Linear Regression (13,5039% della fascia), 11.061 per Ridge (13,5002%) e 78 per Gradient Boosting (0,0952%). In BO sono rispettivamente 1.632, 1.570 e 4 (1,9919%, 1,9162%, 0,0049%). Circa il 99% delle negative lineari AY e tutte quelle del boosting ricadono in questa fascia. Le poche negative lineari fuori fascia si concentrano sotto 20.000 USD.

Per Linear Regression AY, le mediane negative/non negative sono: prezzo 1.300/12.400 USD; età 13/3 anni; percorrenza valida 161.684/50.844 (unità originale non confermata); condition 2,0/3,6; MMR 1.500/12.500 USD. Ridge AY presenta un profilo simile. Per Gradient Boosting AY: prezzo 400/12.100 USD, età 14,5/3 anni, percorrenza valida 150.513/52.454,5, condition 1,0/3,6. Le statistiche sono calcolate sui valori validi prima dell'imputazione; i gruppi vuoti non hanno statistiche definite.

Fra le 78 negative del boosting AY, 50 (64,10%) presentano l'indicatore di percorrenza sospetta, contro lo 0,236% delle non negative. È un'associazione, non una dimostrazione di causalità o di efficacia dell'indicatore. Per BO le sole quattro negative non consentono generalizzazioni. Linear Regression e Ridge AY condividono 11.155 negative su un'unione di 11.186 (Jaccard 99,72%); in BO condividono 1.431 su 1.780 (80,39%). Il boosting AY condivide 54 negative con ciascuno dei due modelli lineari AY. Jaccard è lasciato indefinito quando l'unione è vuota.

![Frequenza negative AY](risultati/frequenza_previsioni_negative_AY.png)

![Frequenza negative BO](risultati/frequenza_previsioni_negative_BO.png)

![Negative per fascia AY](risultati/fasce_previsioni_negative_AY.png)

![Negative per fascia BO](risultati/fasce_previsioni_negative_BO.png)

##### 2.3.5.c – Valutazione del clipping

Si confrontano le previsioni originali con max(0, previsione) e max(1, previsione), senza nuovi fit. Il limite di 1 USD è il minimo osservato nel training. Per ogni prezzo reale y ≥ 1, la proiezione della previsione sull'intervallo [1, +∞) non aumenta l'errore assoluto né quadratico; quindi MAE e RMSE non possono peggiorare su questo dominio. Il test non viene utilizzato per scegliere la soglia.

| Modello | Config. | MAE originale ($) | MAE clipping 0 ($) | MAE clipping 1 ($) | RMSE clipping 1 ($) | R² clipping 1 | Modificate clipping 1 |
|---|---|---:|---:|---:|---:|---:|---:|
| Linear Regression | AY | 1.891,42 | 1.852,13 | 1.852,11 | 2.998,35 | 0.905186 | 11179 |
| Linear Regression | BO | 967,77 | 965,13 | 965,12 | 1.529,16 | 0.975339 | 1638 |
| Ridge | AY | 1.891,39 | 1.852,10 | 1.852,07 | 2.998,14 | 0.905200 | 11173 |
| Ridge | BO | 962,37 | 959,83 | 959,82 | 1.524,05 | 0.975503 | 1576 |
| Decision Tree | AY | 1.679,74 | 1.679,74 | 1.679,74 | 2.912,88 | 0.910515 | 0 |
| Decision Tree | BO | 975,20 | 975,20 | 975,20 | 1.558,66 | 0.974378 | 0 |
| Random Forest | AY | 1.450,98 | 1.450,98 | 1.450,98 | 2.550,54 | 0.931393 | 0 |
| Random Forest | BO | 932,05 | 932,05 | 932,05 | 1.519,97 | 0.975634 | 0 |
| Gradient Boosting | AY | 1.240,64 | 1.240,56 | 1.240,56 | 2.061,42 | 0.955183 | 78 |
| Gradient Boosting | BO | 903,06 | 903,06 | 903,06 | 1.453,06 | 0.977732 | 4 |

Il clipping a zero elimina tutte le 25.634 negative ma lascia altrettante previsioni non positive. Il clipping a uno modifica 25.648 previsioni, ossia le 25.634 negative più 14 previsioni già positive ma inferiori a 1 USD (7 Linear AY, 2 Linear BO, 4 Ridge AY, 1 Ridge BO), e lascia zero previsioni non positive. Il MAE dei modelli lineari AY diminuisce di circa 39 USD (2,08%); quello del boosting AY di 0,077699 USD, quello BO di 0,004346 USD. Decision Tree e Random Forest rimangono invariati. Il confronto delle 150 righe per fold conferma che nessuna delle 50 combinazioni modello-configurazione-fold peggiora MAE o RMSE con il clipping; le aggregazioni globali di MAE e RMSE coincidono con il riepilogo (scostamento massimo inferiore a 1e-10 USD).

![Beneficio clipping AY](risultati/beneficio_clipping_AY.png)

![Beneficio clipping BO](risultati/beneficio_clipping_BO.png)

##### 2.3.5.d–e – Scelta della correzione e limiti

Si seleziona il clipping a 1 USD per tutti i regressori, da applicare dopo la previsione anche nella successiva valutazione sul test. L'archivio OOF originale rimane invariato. La classifica OOF per MAE non cambia: Gradient Boosting è primo in AY (1.240,56 USD) e BO (903,06 USD), seguito da Random Forest. Un prezzo corretto a 1 USD non è necessariamente una stima economicamente realistica; la correzione soddisfa il vincolo di positività ma non risolve le cause degli errori. La soglia è valida per il dominio studiato, non per qualsiasi mercato. La trasformazione logaritmica del target non è stata sperimentata: resta uno sviluppo futuro e non si può concludere che sia inferiore. BO rimane condizionato alla disponibilità del MMR prima della vendita. I risultati sono OOF sul training, con fold già utilizzati nello screening e test consultato nelle analisi preliminari; non rappresentano una verifica completamente indipendente.

##### Riproducibilità tecnica della fase 2.3.5

Eseguire dalla cartella del progetto, con l'ambiente virtuale attivo:

```powershell
& .\.venv\Scripts\python.exe .\modelli\recupera_previsioni_oof.py
& .\.venv\Scripts\python.exe .\modelli\analisi_previsioni_negative.py
```

Il primo script rifiuta la sovrascrittura dell'archivio già presente (il controllo finale avviene dopo i fit); se l'archivio esiste ed è valido, eseguire soltanto il secondo script. Entrambi usano i moduli condivisi del progetto. Il recupero legge i checkpoint Ridge alpha 0.01 AY e 100 BO, Decision Tree AY_B e BO_D, Random Forest AY/BO fold 1–5 e Gradient Boosting OOF completo. Gli indici storici sono verificati con `HASH_FOLD`; il prezzo float64 ha SHA256 `3dbe1a5bf40f2aed67fb42e5fec7959c88ac03c5f4de5fd45a7b8682e3e54488`. Le metriche storiche dei modelli recuperati sono confrontate con tolleranza 1e-6; per Linear Regression MAE/RMSE 0,01 USD, R² 1e-6 e conteggi esatti. Il salvataggio NPZ usa file temporaneo, rilettura e sostituzione atomica.

Archivio locale ignorato da Git: `risultati/.cache_blocco2/previsioni_oof_unificate/oof.npz`. Contiene `indici`, `y`, `fold`, `mmr` e dieci vettori `lineare`, `ridge`, `albero`, `forest`, `gb` con suffisso `_AY` o `_BO`, tutti di lunghezza 447.030. Il secondo script verifica hash, allineamento dei target e MMR, fold, finitezza e conteggi storici. Usa `calcola_metriche`, confronta gli errori individuali, scrive i CSV atomicamente e genera sei grafici; non modifica l'archivio e non esegue fit.

| Output CSV | Righe dati | Colonne |
|---|---:|---:|
| `riepilogo_previsioni_negative.csv` | 10 | 11 |
| `profili_previsioni_negative.csv` | 140 | 11 |
| `fasce_previsioni_negative.csv` | 60 | 6 |
| `confronto_clipping.csv` | 30 | 17 |
| `fold_clipping.csv` | 150 | 15 |
| `sovrapposizione_previsioni_negative.csv` | 45 | 5 |

Sono stati ricevuti e verificati tutti i sei CSV e i sei grafici. Gli scostamenti massimi tra aggregazioni per fold e riepilogo sono circa 6,82e-13 USD per MAE e 4,55e-13 USD per RMSE; i conteggi coincidono. Le celle statistiche mancanti nei gruppi vuoti sono intenzionali. I grafici delle due configurazioni hanno assi verticali differenti: confrontare i valori numerici e non direttamente le altezze. Il clipping è applicato mediante `np.maximum(1.0, previsioni)`; non si salvano nuove previsioni corrette nell'archivio storico. Conservare i checkpoint in locale: non sono riproducibili dal solo clone senza gli addestramenti originari. I tempi di questa fase non sono stati misurati.

#### 2.3.6 – Confronto conclusivo dei regressori

La valutazione confronta cinque regressori su 447.030 vendite del training, con cinque fold raggruppati per VIN e clipping a 1 USD. Il benchmark MMR diretto è incluso in BO. Nessun nuovo fit e nessun accesso al test durante questa fase. I primi due fold hanno contribuito allo screening di alcuni iperparametri; questa non è una validazione indipendente o nested.

##### Accuratezza, stabilità e distribuzione degli errori

**AY**

| Modello | MAE | RMSE | R² | STD MAE | P90 | P95 |
| --- | --- | --- | --- | --- | --- | --- |
| Gradient Boosting | 1240.562517 | 2061.419594 | 0.955183 | 2.534633 | 2657.549156 | 3668.055618 |
| Random Forest | 1450.976695 | 2550.535566 | 0.931393 | 2.291894 | 3151.645466 | 4469.328767 |
| Decision Tree | 1679.739038 | 2912.877153 | 0.910515 | 6.325094 | 3711.111111 | 5287.500000 |
| Ridge | 1852.073062 | 2998.136511 | 0.905200 | 4.608530 | 3910.928311 | 5417.765062 |
| Linear Regression | 1852.107156 | 2998.351973 | 0.905186 | 4.609397 | 3910.957584 | 5417.955323 |

| Modello | Entro 500 (%) | Entro 1000 (%) | Entro 2000 (%) | Entro 5000 (%) | Errore medio | Errore mediano |
| --- | --- | --- | --- | --- | --- | --- |
| Gradient Boosting | 33.410957 | 57.898351 | 83.036038 | 97.586068 | 14.512886 | -51.112130 |
| Random Forest | 31.088741 | 53.970427 | 78.679954 | 96.041653 | 23.213263 | -116.911210 |
| Decision Tree | 28.412411 | 49.378118 | 73.937320 | 94.405745 | 16.727157 | -30.000000 |
| Ridge | 22.098069 | 41.574615 | 69.076125 | 94.028812 | -38.991531 | -37.357727 |
| Linear Regression | 22.100083 | 41.564996 | 69.078138 | 94.026575 | -38.972389 | -37.315124 |

**BO**

| Modello | MAE | RMSE | R² | STD MAE | P90 | P95 |
| --- | --- | --- | --- | --- | --- | --- |
| Gradient Boosting | 903.056087 | 1453.059977 | 0.977732 | 1.931028 | 1951.333371 | 2640.457193 |
| Random Forest | 932.047079 | 1519.971797 | 0.975634 | 2.744477 | 2004.265692 | 2713.926334 |
| Ridge | 959.823746 | 1524.049929 | 0.975503 | 1.813990 | 2010.637802 | 2716.205808 |
| Linear Regression | 965.122538 | 1529.161913 | 0.975339 | 1.635725 | 2020.999129 | 2725.047729 |
| Decision Tree | 975.204772 | 1558.659733 | 0.974378 | 3.003380 | 2088.956215 | 2831.402342 |
| MMR diretto | 1085.957723 | 1744.802845 | 0.967893 | 2.834076 | 2350.000000 | 3200.000000 |

| Modello | Entro 500 (%) | Entro 1000 (%) | Entro 2000 (%) | Entro 5000 (%) | Errore medio | Errore mediano |
| --- | --- | --- | --- | --- | --- | --- |
| Gradient Boosting | 43.003602 | 69.386842 | 90.526810 | 99.051965 | -0.212491 | -7.431168 |
| Random Forest | 41.958482 | 68.181330 | 89.954589 | 98.966065 | -0.052838 | -15.534786 |
| Ridge | 39.144353 | 66.669575 | 89.878308 | 98.917075 | -2.664014 | 19.043067 |
| Linear Regression | 38.903877 | 66.405834 | 89.768919 | 98.904324 | -2.746425 | 18.522906 |
| Decision Tree | 39.802698 | 66.342527 | 89.007002 | 98.862269 | -0.300113 | -23.753933 |
| MMR diretto | 39.156880 | 63.433103 | 86.542738 | 98.303693 | -158.613831 | -50.000000 |

Gradient Boosting è primo per MAE in tutti i fold e per MAE, RMSE e R² globali in entrambi gli scenari. Non è il più stabile in termini di deviazione standard assoluta: Random Forest in AY e Linear Regression in BO hanno dispersione inferiore. Gli errori con segno sono definiti come reale meno previsto.

##### Fasce di prezzo

**AY – MAE in USD**

| fascia | Decision Tree | Gradient Boosting | Linear Regression | Random Forest | Ridge |
| --- | --- | --- | --- | --- | --- |
| 0-5000 | 1127.583156 | 853.432046 | 1489.261341 | 1034.078127 | 1489.230115 |
| 5000-10000 | 1530.754929 | 1081.977450 | 1659.639492 | 1291.384960 | 1659.650354 |
| 10000-20000 | 1488.951101 | 1098.716229 | 1601.201985 | 1241.085049 | 1601.295754 |
| 20000-30000 | 2159.505810 | 1635.789449 | 2082.084117 | 1872.056867 | 2081.914267 |
| 30000-50000 | 3549.924397 | 2661.504059 | 4152.492436 | 3129.551490 | 4151.935292 |
| 50000-oltre | 9240.938071 | 6523.481980 | 11829.366277 | 9545.736202 | 11826.633580 |

**BO – MAE in USD**

| fascia | Decision Tree | Gradient Boosting | Linear Regression | MMR diretto | Random Forest | Ridge |
| --- | --- | --- | --- | --- | --- | --- |
| 0-5000 | 758.568059 | 694.828337 | 780.666879 | 929.032002 | 731.169861 | 774.759893 |
| 5000-10000 | 923.472606 | 858.132883 | 921.060301 | 1120.511765 | 886.914447 | 917.118952 |
| 10000-20000 | 883.739215 | 811.325161 | 878.985143 | 970.560555 | 838.306922 | 875.877883 |
| 20000-30000 | 1216.321252 | 1134.871024 | 1170.307752 | 1272.623537 | 1157.320685 | 1165.461495 |
| 30000-50000 | 1727.865124 | 1640.588101 | 1663.687982 | 1710.454366 | 1655.094095 | 1643.777023 |
| 50000-oltre | 3428.847135 | 3253.323888 | 3157.198530 | 2966.714542 | 3476.208743 | 3084.299081 |

Gradient Boosting AY è migliore in tutte le fasce; BO è migliore nelle prime cinque. Nella fascia da 50.000 USD (2.792 vendite, circa 0,62% del training) il MMR diretto è migliore di tutti i regressori BO. Le fasce sono definite dal prezzo reale, non disponibile in previsione: non possono essere utilizzate direttamente per scegliere un modello in produzione.

##### Contributo del MMR

| Modello | Riduzione MAE AY-BO | Riduzione % | BO migliore % | BO peggiore % | Pari % | Riduzione vs MMR |
| --- | --- | --- | --- | --- | --- | --- |
| Linear Regression | 886.984618 | 47.890567 | 70.238910 | 29.527325 | 0.233765 | 120.835185 |
| Ridge | 892.249316 | 48.175708 | 70.116994 | 29.670716 | 0.212290 | 126.133978 |
| Decision Tree | 704.534266 | 41.943079 | 64.248708 | 35.750397 | 0.000895 | 110.752951 |
| Random Forest | 518.929616 | 35.764159 | 63.178086 | 36.821914 | 0.000000 | 153.910644 |
| Gradient Boosting | 337.506431 | 27.205919 | 61.096123 | 38.903429 | 0.000447 | 182.901637 |

Il miglioramento globale di Gradient Boosting BO rispetto al MMR diretto è 182,90 USD (16,84%). BO migliora rispetto ad AY nel 61,10% delle osservazioni per Gradient Boosting, ma peggiora nel 38,90%. I due scenari hanno iperparametri ottimizzati separatamente: il confronto non isola causalmente il contributo della singola feature. BO è utilizzabile in previsione soltanto se MMR è disponibile prima della vendita; il dataset non certifica tale tempistica.

##### Costo computazionale e selezione

| Modello | Config. | Tempo equivalente (s) | Fit (s) | Predict (s) |
| --- | --- | --- | --- | --- |
| Linear Regression | AY | 110.698843 | 98.750252 | 0.011962 |
| Ridge | AY | 108.382540 | 96.532012 | 0.012571 |
| Decision Tree | AY | 340.448869 | 328.437188 | 0.188010 |
| Random Forest | AY | 2375.605539 | 2361.733506 | 2.298489 |
| Gradient Boosting | AY | 3724.261556 | 3695.041191 | 17.063921 |
| Linear Regression | BO | 94.752091 | 82.438648 | 0.013991 |
| Ridge | BO | 20.128172 | 7.921353 | 0.011537 |
| Decision Tree | BO | 51.655317 | 39.418388 | 0.062204 |
| Random Forest | BO | 860.868315 | 847.972397 | 0.978696 |
| Gradient Boosting | BO | 1303.525404 | 1283.072214 | 7.931710 |
| MMR diretto | BO | — | — | — |

I tempi sono storici, riferiti a cinque fold e sessioni differenti, non un benchmark controllato né tempi di un singolo fit finale. Il benchmark MMR non ha tempi misurati. Ridge BO è una valida alternativa economica: circa 20,13 s contro 1.303,53 s di Gradient Boosting, con MAE superiore di 56,77 USD. Si propone Gradient Boosting AY come modello autonomo principale e Gradient Boosting BO come modello assistito condizionale; Ridge BO come alternativa leggera. Per il confronto finale sul test si propone di mantenere tutti e cinque i regressori con parametri congelati e clipping uniforme, senza selezione successiva sul test. Il test era stato consultato nelle prime regressioni preliminari, quindi non è un holdout completamente incontaminato.

![Confronto finale mae AY](risultati/finale_mae_AY.png)

![Confronto finale rmse AY](risultati/finale_rmse_AY.png)

![Confronto finale r2 AY](risultati/finale_r2_AY.png)

![Confronto finale fold AY](risultati/finale_fold_AY.png)

![Confronto finale fasce AY](risultati/finale_fasce_AY.png)

![Confronto finale costo AY](risultati/finale_costo_AY.png)

![Confronto finale distribuzione AY](risultati/finale_distribuzione_AY.png)

![Confronto finale mae BO](risultati/finale_mae_BO.png)

![Confronto finale rmse BO](risultati/finale_rmse_BO.png)

![Confronto finale r2 BO](risultati/finale_r2_BO.png)

![Confronto finale fold BO](risultati/finale_fold_BO.png)

![Confronto finale fasce BO](risultati/finale_fasce_BO.png)

![Confronto finale costo BO](risultati/finale_costo_BO.png)

![Confronto finale distribuzione BO](risultati/finale_distribuzione_BO.png)

##### Riproducibilità tecnica della fase 2.3.6

Eseguire dalla directory del progetto:

```powershell
& .\.venv\Scripts\python.exe .\modelli\confronto_finale_regressori.py
```

Input: archivio locale `risultati/.cache_blocco2/previsioni_oof_unificate/oof.npz`, metriche di clipping e tempi storici. Output:

| CSV | Righe dati | Colonne |
|---|---:|---:|
| confronto_finale_regressori.csv | 11 | 19 |
| fold_finale_regressori.csv | 55 | 14 |
| fasce_finale_regressori.csv | 66 | 14 |
| contributo_mmr_finale.csv | 5 | 10 |

Verifica sui quattro CSV allegati: nessun duplicato; unici mancanti nelle tre colonne temporali del MMR diretto (non misurate). Le aggregazioni pesate per fold e fascia ricostruiscono MAE e RMSE globali con scarti inferiori a 1e-12 USD; ciascuna combinazione copre 447.030 osservazioni. I 14 grafici sono stati esaminati: nel grafico costo AY le etichette Ridge e Linear Regression si sovrappongono, e alcune etichette di Gradient Boosting oltrepassano gli assi. Difetto grafico, non numerico. Nessun fit eseguito in questa fase; l'archivio OOF resta locale.


### 2.4 – Valutazione finale sul test set

#### 2.4.a–b – Preparazione e preprocessing

La suddivisione storica per VIN è stata riprodotta: 447.030 vendite e 440.227 VIN nel training, 111.769 vendite e 110.057 VIN nel test, nessun VIN condiviso. Tutti i valori MMR del test sono finiti e positivi. Il preprocessing è appreso solo sul training completo e applicato al test; le matrici AY sono state confrontate esattamente con il percorso storico. AY contiene 3.713 feature (8 numeriche, 55 make, 725 marca-modello, 43 body, 37 state, 2.845 marca-modello-trim); BO aggiunge MMR standardizzato. AB elimina nove colonne e AY elimina le due colonne residue della trasmissione. L'aumento rispetto alla media dei fold (3.543,2 e 3.544,2) è coerente con la maggiore numerosità del training. Le quattro matrici CSR occupano rispettivamente 64,10, 16,03, 69,22 e 17,30 MiB. Preparazione e audit: 24,31 s.

#### 2.4.c–e – Addestramento definitivo

Dieci fit sul training completo, con iperparametri già selezionati, nessun nuovo tuning. Tutti i modelli sono stati salvati prima della valutazione. Clipping a 1 USD come stabilito in precedenza. Sessione effettiva 2.323,93 s. Il test era stato consultato nelle regressioni preliminari: non è un holdout completamente incontaminato; inoltre alcuni fold OOF erano usati per il tuning. BO è utilizzabile in previsione solo se MMR è disponibile prima della vendita, condizione non verificabile per ogni record.

| Modello | Config. | MAE OOF | MAE test | RMSE OOF | RMSE test | R² test | Fit (s) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Linear Regression | AY | 1.852,11 | 1.862,99 | 2.998,35 | 3.085,09 | 0,900867 | 24,20 |
| Ridge | AY | 1.852,07 | 1.862,96 | 2.998,14 | 3.085,11 | 0,900867 | 23,87 |
| Decision Tree | AY | 1.679,74 | 1.633,01 | 2.912,88 | 2.926,30 | 0,910809 | 90,79 |
| Random Forest | AY | 1.450,98 | 1.405,31 | 2.550,54 | 2.589,39 | 0,930165 | 655,71 |
| Gradient Boosting | AY | 1.240,56 | 1.230,19 | 2.061,42 | 2.166,49 | 0,951113 | 929,59 |
| Linear Regression | BO | 965,12 | 964,43 | 1.529,16 | 1.640,62 | 0,971965 | 20,42 |
| Ridge | BO | 959,82 | 959,51 | 1.524,05 | 1.636,73 | 0,972098 | 2,08 |
| Decision Tree | BO | 975,20 | 975,04 | 1.558,66 | 1.663,27 | 0,971186 | 9,98 |
| Random Forest | BO | 932,05 | 930,18 | 1.519,97 | 1.618,42 | 0,972719 | 225,60 |
| Gradient Boosting | BO | 903,06 | 901,06 | 1.453,06 | 1.566,80 | 0,974432 | 321,34 |
| MMR diretto | BO | 1.085,96 | 1.088,77 | 1.744,80 | 1.848,46 | 0,964412 | — |

#### 2.4.f–g – Generalizzazione e analisi degli errori

Gradient Boosting mantiene il miglior MAE, RMSE e R² in entrambe le configurazioni; la classifica MAE resta invariata. Il MAE scende in otto configurazioni su dieci, ma il RMSE cresce in tutte. I fit finali usano più osservazioni dei fit dei fold, quindi le differenze non isolano un singolo effetto. Ridge BO è un'alternativa veloce (2,08 s contro 321,34 s di fit, MAE superiore del 6,49%); i tempi sono misure di una singola sessione, non benchmark replicati.

| Fascia USD | N training | N test | % training | % test |
| --- | --- | --- | --- | --- |
| 0-5k | 81932 | 20412 | 18,33 | 18,26 |
| 5-10k | 87847 | 22067 | 19,65 | 19,74 |
| 10-20k | 186080 | 46626 | 41,63 | 41,72 |
| 20-30k | 66575 | 16514 | 14,89 | 14,78 |
| 30-50k | 21804 | 5404 | 4,88 | 4,83 |
| 50k+ | 2792 | 746 | 0,62 | 0,67 |

Le frequenze delle sei fasce sono simili. Non si può dedurre da questo l'identità delle distribuzioni delle altre variabili. Con MSE = somma dei contributi (n_k/n) MSE_k, la differenza test meno OOF è scomposta per fascia. La fascia da 50.000 USD domina l'incremento per tutti i regressori e MMR; le altre cinque fasce hanno contributi negativi per entrambi i Gradient Boosting.

| Fascia | Δ MSE AY (USD²) | Δ MSE BO (USD²) |
| --- | --- | --- |
| 0-5k | -12.008,98 | -7.843,96 |
| 5-10k | -39.258,10 | -10.182,65 |
| 10-20k | -237,57 | -686,17 |
| 20-30k | -41.933,09 | -18.791,70 |
| 30-50k | -14.701,04 | -10.870,77 |
| 50k+ | 552.382,00 | 391.843,44 |

| Modello | Insieme | P90 | P95 | P99 | Quota SSE top 1% (%) | RMSE senza top 1% |
| --- | --- | --- | --- | --- | --- | --- |
| Gradient Boosting AY | OOF | 2.657,55 | 3.668,06 | 7.227,45 | 41,09 | 1.590,17 |
| Gradient Boosting AY | test | 2.634,56 | 3.615,79 | 7.131,94 | 48,08 | 1.568,91 |
| Gradient Boosting BO | OOF | 1.951,33 | 2.640,46 | 4.906,50 | 37,92 | 1.150,66 |
| Gradient Boosting BO | test | 1.955,26 | 2.643,60 | 4.850,63 | 46,92 | 1.147,21 |
| MMR diretto BO | OOF | 2.350,00 | 3.200,00 | 6.200,00 | 36,29 | 1.399,72 |
| MMR diretto BO | test | 2.350,00 | 3.225,00 | 6.150,00 | 43,18 | 1.400,41 |

L'1% peggiore (1.118 vendite nel test per modello) concentra il 48,08% e 46,92% della SSE dei due GB. Il RMSE diagnostico senza tale quota diminuisce rispetto a OOF; non è una metrica ufficiale e nessuna vendita viene rimossa. I massimi errori assoluti superano 207.000 USD nel test per GB e MMR; non si è verificato se corrispondano alla stessa vendita o a un errore nei dati. La fascia alta comprende 746 vendite (0,67%) e rappresenta il 26,30% della SSE di GB AY e il 23,46% di GB BO. La scomposizione combina variazioni di frequenza e MSE interno alla fascia; non stabilisce un nesso causale.

| Fascia | MAE GB AY | MAE GB BO | MAE MMR |
| --- | --- | --- | --- |
| 0-5k | 845,61 | 684,90 | 930,18 |
| 5-10k | 1.059,05 | 849,30 | 1.109,08 |
| 10-20k | 1.090,56 | 809,40 | 971,50 |
| 20-30k | 1.616,09 | 1.136,49 | 1.284,89 |
| 30-50k | 2.597,32 | 1.627,30 | 1.692,34 |
| 50k+ | 7.095,51 | 3.603,06 | 3.443,09 |

I residui sono definiti come reale meno predetto. Per GB AY il residuo medio è +18,16 USD, mediano −48,40; per BO +2,88 e −7,49. Medie vicine a zero non escludono errori sistematici per sottogruppi: nelle fasce basse si osserva sovrastima media, nelle fasce alte sottostima media. I grafici hexbin mostrano tutte le vendite, con conteggi in scala logaritmica; gli estremi comprimono la zona centrale.

| Modello | Riduzione MAE AY→BO (%) | Riduzione vs MMR (%) | BO migliore di AY (%) | BO peggiore di AY (%) | BO migliore di MMR (%) |
| --- | --- | --- | --- | --- | --- |
| Linear Regression | 48,23 | 11,42 | 70,49 | 29,31 | 54,39 |
| Ridge | 48,50 | 11,87 | 70,30 | 29,52 | 54,77 |
| Decision Tree | 40,29 | 10,45 | 63,59 | 36,41 | 55,51 |
| Random Forest | 33,81 | 14,57 | 62,25 | 37,75 | 58,62 |
| Gradient Boosting | 26,75 | 17,24 | 60,85 | 39,15 | 59,35 |

GB BO migliora il MAE del MMR del 17,24%, ma non ogni vendita (59,35% di miglioramenti rispetto al benchmark). Nella fascia da 50.000 USD il suo MAE è superiore a MMR; Ridge BO ha MAE 3.436,53 USD, marginalmente inferiore a MMR. Non si cambia la selezione in base al test né si costruisce una regola basata sul prezzo reale, ignoto in previsione. AY e BO sono ottimizzati separatamente, dunque il confronto non isola causalmente il contributo di MMR. Si mantengono GB AY e GB BO come modelli selezionati e Ridge BO come alternativa a basso costo.

![concentrazione sse](risultati/test_finale_concentrazione_sse.png)

![costo AY](risultati/test_finale_costo_AY.png)

![costo BO](risultati/test_finale_costo_BO.png)

![delta mse AY](risultati/test_finale_delta_mse_AY.png)

![delta mse BO](risultati/test_finale_delta_mse_BO.png)

![distribuzione prezzi](risultati/test_finale_distribuzione_prezzi.png)

![fasce AY](risultati/test_finale_fasce_AY.png)

![fasce BO](risultati/test_finale_fasce_BO.png)

![mae AY](risultati/test_finale_mae_AY.png)

![mae BO](risultati/test_finale_mae_BO.png)

![reali predetti AY](risultati/test_finale_reali_predetti_AY.png)

![reali predetti BO](risultati/test_finale_reali_predetti_BO.png)

![residui AY](risultati/test_finale_residui_AY.png)

![residui BO](risultati/test_finale_residui_BO.png)

![rmse AY](risultati/test_finale_rmse_AY.png)

![rmse BO](risultati/test_finale_rmse_BO.png)


#### 2.4.h – Riproducibilità e archiviazione

Eseguire dalla radice del progetto con l'ambiente virtuale attivo:

```powershell
& .\.venv\Scripts\python.exe .\modelli\prepara_test_finale.py
& .\.venv\Scripts\python.exe .\modelli\valutazione_test_finale.py
& .\.venv\Scripts\python.exe .\modelli\analisi_test_finale.py
```

La preparazione conserva matrici, dati, manifest e preprocessore in `risultati/.cache_blocco2/preparazione_test_finale/`. I dieci modelli Joblib e `previsioni_test.npz` sono in `risultati/.cache_blocco2/checkpoint_test_finale/`. Conservare queste cartelle localmente e non includerle in Git. I checkpoint completi consentono la ripresa senza ripetere i fit già completati. L'analisi usa gli archivi OOF e test in sola lettura, senza nuovi fit. Il CSV `risultati_test_finale.csv` contiene 21 righe (10 originali, 10 clipping, 1 benchmark).

| CSV | Righe dati | Colonne |
| --- | --- | --- |
| confronto_oof_test.csv | 11 | 40 |
| fasce_oof_test.csv | 132 | 11 |
| code_errori_oof_test.csv | 22 | 13 |
| distribuzione_prezzi_oof_test.csv | 12 | 6 |
| contributo_mmr_test.csv | 5 | 10 |

Audit dei CSV ricevuti: zero righe duplicate; aggregazione ponderata MAE e quadratica RMSE dalle fasce coerente entro 7e-13 USD; somma dei contributi Δ MSE coerente entro 1e-9 USD². Verificata la presenza dei 16 grafici. Non sono stati ricalcolati i risultati direttamente dagli NPZ locali in questa sessione. I grafici mantengono gli estremi e non costituiscono prova di anomalie del dato. Le analisi per fascia utilizzano prezzi reali solo a fini diagnostici.

### 2.5 – Interpretazione dei modelli

#### 2.5.1–3 – Coefficienti, importanza MDI e aggregazione per blocco

Sono stati recuperati i dieci regressori definitivi, senza nuovi addestramenti. Le configurazioni AY e BO contengono rispettivamente 3.713 e 3.714 feature. Per i modelli lineari si analizzano i coefficienti; per gli alberi si utilizzano le importanze normalizzate basate sulla riduzione dell’impurità (MDI). Le quote dei coefficienti assoluti dipendono dalla scala, dalla codifica e dalla numerosità delle colonne e non rappresentano quote di capacità predittiva confrontabili con MDI.

**Configurazione AY: quote MDI per blocco (%)**

| Blocco | Decision Tree | Random Forest | Gradient Boosting |
|---|---:|---:|---:|
| numeriche | 52,54 | 52,35 | 51,05 |
| make | 18,93 | 18,65 | 18,95 |
| marca_modello | 13,82 | 13,57 | 14,87 |
| body | 10,97 | 10,68 | 9,87 |
| state | 0,28 | 0,33 | 0,38 |
| marca_modello_trim | 3,46 | 4,42 | 4,88 |

**Configurazione BO: quote MDI per blocco (%)**

| Blocco | Decision Tree | Random Forest | Gradient Boosting |
|---|---:|---:|---:|
| numeriche | 0,79 | 20,42 | 23,36 |
| make | 0,00 | 1,28 | 1,09 |
| marca_modello | 0,00 | 0,34 | 0,61 |
| body | 0,00 | 0,37 | 0,46 |
| state | 0,01 | 0,04 | 0,13 |
| marca_modello_trim | 0,00 | 0,11 | 0,17 |
| mmr | 99,20 | 77,44 | 74,17 |

Nel Gradient Boosting AY prevalgono le feature numeriche (51,05% MDI), in particolare età, logaritmo della percorrenza e condizioni. In BO il MMR rappresenta il 74,17% MDI, mentre le numeriche conservano il 23,36%. MDI può favorire variabili con numerosi punti di suddivisione e risente delle dipendenze tra feature.

**Coefficienti numerici (USD per unità della feature trasformata)**

| Feature | Linear AY | Ridge AY | Linear BO | Ridge BO |
|---|---:|---:|---:|---:|
| eta_veicolo | -6924,14 | -6924,19 | 105,70 | 236,93 |
| log_odometer | -681,52 | -681,84 | 101,30 | 117,48 |
| condition_score | 1134,67 | 1134,67 | 952,42 | 946,24 |
| odometer_sospetto | -158,08 | -158,09 | -182,78 | -183,05 |
| condition_mancante | -270,60 | -270,55 | -136,63 | -132,97 |
| percorrenza_annua | -1062,92 | -1062,89 | -84,97 | -66,58 |
| eta_quadrato | 1720,55 | 1720,27 | -94,46 | -129,05 |
| eta_condizione | -302,44 | -302,61 | -161,22 | -160,80 |
| mmr | — | — | 9041,24 | 9227,85 |

I coefficienti dell’età e della percorrenza cambiano segno in BO. Questo non implica un’inversione del loro effetto economico: si tratta di associazioni condizionate alle altre feature trasformate, incluso MMR. Età, quadrato e interazione devono essere considerati congiuntamente.

#### 2.5.4 – Permutation importance raggruppata

Si utilizza un campione casuale comune di 10.000 vendite del test, senza reinserimento, seed 42. Per ogni gruppo si effettuano cinque permutazioni delle righe, con gli stessi ordini per AY e BO. Le otto numeriche derivate sono permutate insieme, così come le colonne di marca, modello e allestimento. Carrozzeria, Stato e MMR costituiscono gruppi separati. Le matrici rimangono sparse; le previsioni applicano il clipping a 1 USD già stabilito. L’importanza è la differenza tra MAE permutato e MAE di riferimento.

| Configurazione | Gruppo | MAE base | Incremento medio MAE | Dev. standard | Minimo | Massimo |
|---|---|---:|---:|---:|---:|---:|
| AY | numeriche | 1217,79 | 6892,70 | 62,96 | 6799,43 | 6970,97 |
| AY | identita_veicolo | 1217,79 | 4013,37 | 56,31 | 3921,25 | 4073,27 |
| AY | carrozzeria | 1217,79 | 1895,04 | 22,24 | 1855,38 | 1907,17 |
| AY | stato | 1217,79 | 60,16 | 3,71 | 55,85 | 63,65 |
| BO | numeriche | 889,18 | 948,63 | 14,37 | 932,11 | 970,29 |
| BO | identita_veicolo | 889,18 | 64,02 | 4,46 | 56,16 | 67,10 |
| BO | carrozzeria | 889,18 | 18,64 | 1,35 | 16,83 | 20,00 |
| BO | stato | 889,18 | 48,63 | 2,77 | 45,55 | 51,81 |
| BO | mmr | 889,18 | 8014,76 | 60,12 | 7909,75 | 8058,08 |

Tutte le 45 permutazioni aumentano il MAE. In AY il gruppo numerico è il più importante, seguito dall’identità del veicolo e dalla carrozzeria. In BO prevale MMR; le caratteristiche numeriche restano rilevanti. La graduatoria dei gruppi principali è coerente con MDI. La permutazione può creare combinazioni incoerenti tra gruppi, anche se preserva le dipendenze interne. Le deviazioni standard campionarie (ddof=1) descrivono la variabilità delle cinque ripetizioni, non intervalli di confidenza. Le importanze non sono additive, non sono effetti causali e non equivalgono a eliminare una feature e riaddestrare il modello.

#### 2.5.5–7 – Sintesi interpretativa e conclusioni della regressione

Per mantenere equilibrato il progetto si conclude l’interpretazione con coefficienti, MDI e permutation importance, senza ulteriori PDP o ottimizzazioni. Il Gradient Boosting AY è il modello autonomo selezionato (MAE test 1.230,19 USD); il Gradient Boosting BO è il modello assistito selezionato (901,06 USD), subordinatamente alla disponibilità del MMR prima della vendita. Ridge BO è un’alternativa a basso costo (959,51 USD). Il test è separato per VIN ma era stato consultato nelle regressioni preliminari; non è un holdout completamente incontaminato. Le analisi interpretative sul test sono descrittive e non comportano modifiche ai modelli.

Grafici dell’interpretazione:

![interpretazione blocchi coefficienti AY](risultati/interpretazione_blocchi_coefficienti_AY.png)

![interpretazione blocchi coefficienti BO](risultati/interpretazione_blocchi_coefficienti_BO.png)

![interpretazione blocchi mdi AY](risultati/interpretazione_blocchi_mdi_AY.png)

![interpretazione blocchi mdi BO](risultati/interpretazione_blocchi_mdi_BO.png)

![interpretazione numeriche AY](risultati/interpretazione_numeriche_AY.png)

![interpretazione numeriche BO](risultati/interpretazione_numeriche_BO.png)

![permutazione importanza AY](risultati/permutazione_importanza_AY.png)

![permutazione importanza BO](risultati/permutazione_importanza_BO.png)


#### Riproducibilità tecnica della fase 2.5

Eseguire dalla radice del progetto, con l'ambiente virtuale Windows:

```powershell
& .\.venv\Scripts\python.exe .\modelli\interpretazione_importanze.py
& .\.venv\Scripts\python.exe .\modelli\interpretazione_permutazione.py
```

Gli script riutilizzano i checkpoint finali e il preprocessore in `risultati/.cache_blocco2/`. Non effettuano fit. Lo script di permutazione verifica la ricetta del manifest e la coincidenza delle previsioni base con quelle salvate sul campione; utilizza matrici CSR e ricompone le colonne nel loro ordine originale. Gli archivi dei modelli restano in sola lettura e non devono essere pubblicati su Git.

| CSV | Righe dati | Colonne |
|---|---:|---:|
| `interpretazione_feature.csv` | 37135 | 10 |
| `interpretazione_blocchi.csv` | 65 | 7 |
| `permutazione_ripetizioni.csv` | 45 | 8 |
| `permutazione_importanza.csv` | 9 | 10 |

Le medie, deviazioni standard, minimi e massimi della permutazione sono stati ricalcolati dai CSV ricevuti; scostamento massimo inferiore a 4e-13 USD. I due PNG della permutazione sono stati verificati come file immagine integri. Non sono stati ricaricati i modelli reali nell'ambiente di verifica esterno.

## 8. Clustering dei veicoli

`clustering_auto.py` usa una riga per vendita e tre caratteristiche: anno del modello, lettura del contachilometri e punteggio di conservazione. Il prezzo viene conservato separatamente e utilizzato per descrivere i gruppi dopo la loro formazione.

Il clustering ha uno scopo descrittivo e utilizza tutte le 558.799 vendite. Lo script sostituisce i valori mancanti con la mediana di ciascuna caratteristica e applica `StandardScaler`.

La matrice ottenuta contiene 558.799 righe, tre colonne e zero valori mancanti.

### Confronto del numero di gruppi

Abbiamo applicato K-means a tutte le vendite per ciascun valore di `k` da 2 a 5, utilizzando `n_init=10` e `random_state=42`.

Per confrontare le soluzioni, abbiamo calcolato la silhouette sullo stesso campione di 3.000 vendite, estratto senza reinserimento con seme 42.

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

Lo script salva il grafico della distribuzione dei prezzi nei due gruppi in `risultati/prezzi_cluster.png`, corrispondente alla Figura 31 della tesina.

### Clustering definitivo: K-Means e DBSCAN

L'esperimento preliminare sopra riportato è conservato come storico; i risultati definitivi sono quelli di questa sezione. In coerenza con le tesine di esempio (studenti, capitolo 4; tennis, §§4.5–4.7), confrontiamo K-Means e DBSCAN mediante standardizzazione, PCA, metodo del gomito e silhouette. La consegna richiede il clustering, ma non prescrive un algoritmo specifico.

Usiamo tutte le 558.799 vendite per il preprocessing descrittivo. Le tre caratteristiche sono età (anno di vendita meno anno del modello), percorrenza e condizione normalizzata. Il prezzo non entra nel clustering. Le 1.387 percorrenze sospette (1 e 999999) sono trattate come mancanti, oltre alle 94 già mancanti. Imputiamo 1.481 percorrenze e 11.794 condizioni mediante mediana; l'età non presenta valori mancanti. Le mediane sono rispettivamente 3 anni, 52.401 unità originali del contachilometri e 3,6. StandardScaler produce media prossima a zero e deviazione standard unitaria. Non assumiamo un'unità di percorrenza non verificata.

La PCA spiega il 74,877% della varianza con PC1, il 18,082% con PC2 e il 7,041% con PC3. Le prime due componenti conservano il 92,959%; sono usate per visualizzare i gruppi, mentre gli algoritmi operano sulle tre feature standardizzate.

![Varianza spiegata dalla PCA](risultati/clustering_pca_varianza.png)

#### K-Means: scelta di k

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

#### DBSCAN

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

#### Confronto conclusivo

| Algoritmo | Silhouette sul campione di valutazione | Numero valutato | Silhouette sulle stesse osservazioni non rumorose |
|---|---:|---:|---:|
| K-Means | 0,513365 | 3000 | 0,520138 |
| DBSCAN | 0,363393 | 2794 | 0,363393 |

Il sottoinsieme comune contiene 2.794 vendite. K-Means è preferito per la maggiore silhouette e la segmentazione più interpretabile; il suo fit riguarda l'intero dataset, quello DBSCAN soltanto il campione, per cui il confronto non dimostra superiorità universale. Non è necessario introdurre HDBSCAN o ulteriori tecniche: la segmentazione risponde all'obiettivo descrittivo con due macrogruppi, senza implicare l'esistenza di due categorie naturali nettamente separate.

### Riproduzione dell'esperimento definitivo

Eseguire dalla cartella del progetto, nell'ambiente virtuale:

```powershell
.\.venv\Scripts\python.exe .\modelli\clustering_kmeans.py
.\.venv\Scripts\python.exe .\modelli\clustering_dbscan.py
.\.venv\Scripts\python.exe .\modelli\clustering_conclusioni.py
```

Il primo script esegue PCA e ricerca di k; il secondo ripete soltanto il fit K-Means selezionato, genera i profili e valuta sei configurazioni DBSCAN; il terzo riutilizza le assegnazioni nella cache e non addestra nuovi modelli di clustering. La standardizzazione viene ricostruita con le stesse regole. La cache `risultati/.cache_blocco2/clustering/dbscan_candidati.npz` conserva indici, sottoinsieme di valutazione, etichette K-Means, proiezione PCA e le sei assegnazioni DBSCAN. Rimane locale, esclusa da Git.

Output pubblici (tutti sotto `risultati/`):

- `clustering_pca_varianza.csv`
- `clustering_kmeans_confronto.csv`
- `clustering_kmeans_profili.csv`
- `clustering_dbscan_confronto.csv`
- `clustering_dbscan_profili.csv`
- `clustering_confronto_finale.csv`
- `clustering_pca_varianza.png`
- `clustering_kmeans_elbow.png`
- `clustering_kmeans_silhouette.png`
- `clustering_kmeans_pca.png`
- `clustering_dbscan_kdistance.png`
- `clustering_dbscan_pca.png`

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

I sei valori mancanti riguardano marzo, giugno, luglio, agosto, ottobre e novembre 1968.

Abbiamo conservato tutte le date per rispettare le distanze temporali. Ad esempio, febbraio e aprile 1968 distano due mesi anche se per marzo manca il valore dell’indice.

### Variazione rispetto a dicembre 1952

Per la Figura 32 lo script calcola, per ogni mese con indice disponibile:

```text
Variazione percentuale = (indice del mese / indice di dicembre 1952 - 1) × 100
```

Il punto di partenza vale 0%. Un valore di +100% indica che il livello dei prezzi è raddoppiato rispetto a dicembre 1952.

A ottobre 2026 la variazione è circa **+537%**, corrispondente a un indice pari a circa **6,4 volte** quello iniziale.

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

La Figura 32 e la variazione annua rispondono a due domande diverse. La figura mostra quanto sono cambiati i prezzi rispetto a un mese di partenza comune. Il confronto annuale individua i periodi in cui i prezzi sono cresciuti o diminuiti più rapidamente nell’arco di dodici mesi.

### Previsione della serie FRED e riproduzione della Figura 33

Dalla cartella del progetto, eseguire in PowerShell:

```powershell
.\.venv\Scripts\python.exe .\serie_temporale\previsione_fred.py
```

Lo script legge `dati/CUUR0000SETA02.csv` e salva la Figura 33 in `risultati/previsione_fred.png`. Per stimare il modello ARIMA utilizza la libreria Python `statsmodels`.

### Suddivisione cronologica della serie

Abbiamo diviso la serie in ordine cronologico. L’addestramento comprende 863 mesi di calendario, da dicembre 1952 a ottobre 2024. I sei valori mancanti del 1968 restano nelle rispettive posizioni.

Il test comprende i 24 mesi da novembre 2024 a ottobre 2026, tutti con un valore osservato.

| Insieme       | Periodo                          | Mesi di calendario | Valori disponibili |
| ------------- | -------------------------------- | -----------------: | -----------------: |
| Addestramento | Dicembre 1952 – ottobre 2024     |                863 |                857 |
| Test          | Novembre 2024 – ottobre 2026     |                 24 |                 24 |
| **Totale**    | **Dicembre 1952 – ottobre 2026** |            **887** |            **881** |

Abbiamo prodotto entrambe le previsioni utilizzando solo i dati disponibili fino a ottobre 2024.

### Previsione di riferimento

La previsione di riferimento assegna a tutti i mesi di test l’ultimo valore osservato dell’indice nel periodo di addestramento, pari a 178,744.

La previsione ipotizza quindi che il livello dei prezzi resti invariato per tutti i 24 mesi successivi.

### Modello ARIMA

Per il secondo modello abbiamo esaminato le variazioni mensili nel periodo di addestramento.

La correlazione tra variazioni di due mesi consecutivi è risultata pari a +0,594 su 850 coppie disponibili. Questo risultato ha motivato la prova di un ARIMA(1,1,0) senza deriva.

I tre parametri del modello indicano:

- `p = 1`: un termine autoregressivo;
- `d = 1`: una differenziazione della serie;
- `q = 0`: nessun termine a media mobile.

Il modello tiene quindi conto della relazione tra la variazione dell’indice in un mese e quella del mese precedente.

### Valutazione delle previsioni

Per confrontare i due modelli utilizziamo il MAE calcolato sui 24 mesi di test.

In questo caso l’errore non è espresso in dollari, come nella regressione delle singole vendite, ma in punti indice.

| Previsione                                  | Errore assoluto medio sui 24 mesi di test |
| ------------------------------------------- | ----------------------------------------: |
| Prezzi invariati al livello di ottobre 2024 |                        4,604 punti indice |
| ARIMA(1,1,0) senza deriva                   |                        4,004 punti indice |

Sul periodo di test, ARIMA ha ridotto l’errore medio di 0,600 punti indice, pari al 13,0% rispetto alla previsione di riferimento.

Il risultato riguarda il periodo di test considerato e non garantisce che ARIMA ottenga lo stesso miglioramento in altri intervalli temporali.

### Rappresentazione grafica delle previsioni

Per facilitare la lettura della Figura 33, lo script esprime ciascun valore osservato o previsto come variazione percentuale rispetto a ottobre 2024.

Il calcolo è:

```text
Variazione percentuale = 100 × (valore del mese / 178,744 − 1)
```

La linea sullo 0% rappresenta quindi la previsione a prezzi invariati.

Il grafico permette di confrontare:

- l’andamento effettivamente osservato nei 24 mesi di test;
- la previsione ottenuta mediante ARIMA;
- la previsione di riferimento a prezzi invariati.

La trasformazione percentuale viene utilizzata per rendere intuitiva la lettura del grafico, mentre il MAE viene calcolato utilizzando i valori dell’indice nella scala originale.


### Analisi statistica e forecasting definitivo

La previsione precedente con ARIMA(1,1,0) costituisce un esperimento preliminare. L'analisi definitiva riprende la metodologia dei due esempi del Progetto 1 (`Classificazione_clustering_timeSeries.pdf` e `DescAnalysis_Class_Cluster_Forec.pdf`, capitolo 5 per il secondo), che confrontano modelli ARIMA e SARIMAX e valutano gli errori di previsione. Qui si usa SARIMA senza regressori esogeni, con periodicità mensile pari a 12. La serie è mantenuta nella versione già acquisita, senza aggiornarla.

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


#### Riproduzione dell'esperimento definitivo

Eseguire dalla cartella del progetto, nell'ordine:

```powershell
.\.venv\Scripts\python.exe .\serie_temporale\diagnostica_fred.py
.\.venv\Scripts\python.exe .\serie_temporale\modelli_fred.py
.\.venv\Scripts\python.exe .\serie_temporale\forecasting_fred.py
```

I tre script riusano `leggi_serie` e `verifica_calendario` da `analisi_fred.py`. La diagnostica usa `STL(period=12, robust=True)`, `adfuller(regression='c', autolag='AIC')`, ACF e PACF fino a 24 ritardi (PACF `ywm`). La stima usa `statsmodels.tsa.arima.model.ARIMA`, `trend='n'`, `enforce_stationarity=True`, `enforce_invertibility=True`, `maxiter=100`. I risultati convergenti selezionati sono salvati in `risultati/.cache_blocco2/fred_modelli/` (`arima.pkl`, `sarima.pkl`, `manifest.json`). Il forecasting controlla hash SHA256 del training, versione Statsmodels, lunghezza, ordini, dati del modello e AIC prima di usare i checkpoint. Non pubblicare la cache; caricare solo pickle di provenienza fidata. La ristima conclusiva conserva gli ordini e verifica la convergenza.

| Script | CSV prodotti (righe dati) | Grafici PNG |
|---|---|---|
| diagnostica_fred.py | fred_adf.csv (2) | fred_stl, fred_differenziazione, fred_acf_pacf |
| modelli_fred.py | fred_confronto_modelli.csv (7), fred_ljung_box.csv (4) | fred_residui_modelli |
| forecasting_fred.py | fred_metriche_test.csv (3), fred_previsioni_test.csv (24), fred_previsioni_future.csv (12) | fred_forecast_test, fred_forecast_futuro |

I nove valori delle metriche sono stati ricalcolati a partire dalle 24 righe del CSV delle previsioni e coincidono entro 10^-12. Sono stati verificati il calendario dei 24 mesi di test e dei 12 mesi di proiezione, e l'inclusione di ogni previsione puntuale nei rispettivi limiti. Non è stato ripetuto il fit locale dei modelli. Il FutureWarning di adfuller osservato nell'ambiente Statsmodels 0.15.0 non impedisce l'esecuzione; un futuro aggiornamento della libreria potrebbe richiedere un adattamento dell'interfaccia.

## Riproducibilità del preprocessing AY e BO

Le istruzioni per verificare le matrici fold per fold, la cache e i checkpoint storici sono in [REGISTRO_BLOCCO2.md](REGISTRO_BLOCCO2.md).

## 10. Revisione del codice e verifica della riproducibilità (4 dicembre 2026)

Dopo l’ottimizzazione della Random Forest e prima di quella del Gradient Boosting, abbiamo separato gli interventi computazionali da quelli strutturali. Non sono stati modificati i criteri di selezione delle feature, i parametri dei regressori o i risultati storici. Le configurazioni AY (autonoma) e BO (assistita da MMR) rimangono distinte.

### Architettura e utilizzo

- `feature_engineering/lettura_training.py`: lettura unificata del training, con impronta SHA-256 del CSV.
- `modelli/fold_vin.py`, `modelli/metriche.py`: fold e metriche comuni.
- `modelli/preprocessing.py`, `modelli/cache_fold.py`: matrici per fold, cache in `.cache_auto/matrici`; chiavi legate a dati, indici, codice e ambiente; scaler MMR conservato. Per un nuovo esperimento usare `carica_training(includi_mmr=True)` e `valuta_modelli(dati, modelli)` da `modelli/valutazione.py`; per un singolo fold usare `prepara_fold_dati(dati, train, val)`, oppure `cartella_cache=False` per disattivare la persistenza.
- `modelli/archivio.py`: salvataggi atomici, manifest, lock e snapshot distinti per numero di alberi; nuovi checkpoint in `risultati/.cache_blocco2`. I checkpoint storici non sono migrati automaticamente e restano separati. Cache e checkpoint sono esclusi da Git.
- `analisi/utilita_analisi.py`, `feature_engineering/utilita_esperimenti.py`: formattazione, statistiche, grafici, matrici, inizializzazione e aggregazione OOF, fit/predict e motore comune per la selezione delle feature. Le procedure con differenze metodologiche rimangono specifiche.

I registri [Blocco 2](REGISTRO_BLOCCO2.md), [A-B](REGISTRO_REFACTORING_AB.md), [B-C](REGISTRO_REFACTORING_BC.md), [D](REGISTRO_REFACTORING_D.md) ed [E](REGISTRO_REFACTORING_E.md) documentano le modifiche e i test. I conteggi seguenti sono riferiti agli archivi verificati, prima dell’aggiunta dello script di benchmark e della documentazione finale. Sono righe fisiche Python, comprese righe vuote e commenti; per codice operativo si intende il totale esclusa la cartella `verifiche`.

| Versione | Righe complessive | Righe operative | Righe di verifica |
|---|---:|---:|---:|
| Originale | 39161 | 38989 | 172 |
| Blocco 2 | 39111 | 38718 | 393 |
| A-B | 38905 | 38289 | 616 |
| B-C | 38490 | 37700 | 790 |
| D | 37973 | 36944 | 1029 |
| E | 37794 | 36664 | 1130 |

Riduzione finale: 2325 righe operative (5,96%) e 1367 complessive (3,49%); 53 → 66 script. L’obiettivo indicativo del 20% non è stato raggiunto. Non si sono rimossi controlli o commenti utili per perseguire un conteggio arbitrario.

### Verifiche

Nell’ambiente Windows di riferimento (Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, scikit-learn 1.9.1, joblib 1.6.0) sono stati superati: 3 test sintetici del Blocco 2; 34 funzioni e uno script A-B; 6 riepiloghi e 10 grafici B-C; 10 cicli D con 315 fit/predict sintetici per versione (630 totali); 11 script EDA e 29 file grafici E. Il Blocco F ha confrontato il codice originale con E sul CSV reale: 447030 vendite di training, 111769 di test, zero VIN condivisi. La suite ha restituito codice 0 e `OK: dati, indici, CSR ordinate, scaler e cache.` Le dimensioni AY nei cinque fold sono 3543, 3543, 3542, 3546, 3542; BO aggiunge una colonna. La suite verifica anche contenuto CSR, indici ordinati, scaler MMR, rilettura della cache e i dieci NPZ storici passati come argomento. Gli hash dei fold Linux dell’audit differivano da quelli Windows: la causa specifica non è stata isolata, perciò il confronto storico usa Windows come riferimento. Nessun fit storico è stato ripetuto; i test sintetici non dimostrano l’equivalenza di tutti i possibili input o di ogni previsione storica.

### Benchmark finale

Due sessioni sullo stesso ambiente Windows, tre repliche ciascuna e due processi consecutivi per scenario; ordine degli scenari ruotato. Le misurazioni non includono il fit dei regressori. I valori sono mediane per replica secondo lo script di benchmark; le mediane delle singole operazioni non sono necessariamente additive. SHA-256 del CSV in entrambe le sessioni: `a9f66b29f89d6c9a949fa29faa0c386fbd6bb5ae00e8bebe65847e22a2e68cd2`.

| Metrica | Originale | E senza cache | E cache fredda | E cache calda |
|---|---:|---:|---:|---:|
| Caricamento (s) | 18,30 | 11,34 | 11,26 | 11,25 |
| Generazione fold (s) | 1,02 | 1,00 | 0,99 | 1,00 |
| Matrici (s) | 12,18 | 12,35 | 25,26 | 1,56 |
| Lavoro (s) | 31,53 | 24,71 | 37,55 | 13,85 |
| Processo (s) | 34,49 | 27,59 | 40,34 | 16,74 |
| Picco RAM (MiB) | 848,87 | 1063,10 | 1062,26 | 890,30 |

La cache occupa circa 137,51 MiB (144186883 byte). Rispetto all’originale, il caricamento senza cache richiede il 38,04% di tempo in meno, le matrici da cache calda l’87,17% in meno e il processo a cache calda il 51,45% in meno. La RAM aumenta del 25,24% senza cache e del 4,88% con cache calda. Il costo iniziale della cache è recuperato, secondo una proiezione delle mediane, dal terzo esperimento consecutivo rispetto al codice ottimizzato senza cache, purché le chiavi rimangano compatibili. Il terzo esperimento non è stato misurato direttamente.

| Due processi consecutivi | Benchmark Blocco 2 (s) | Benchmark E (s) |
|---|---:|---:|
| Originale | 69,13 | 68,97 |
| Senza cache | 55,35 | 55,18 |
| Con cache (fredda + calda) | 57,12 | 57,15 |

Il tempo di preparazione matrici calde è 1,57 s nel Blocco 2 e 1,56 s in E; il processo caldo passa da 16,70 a 16,74 s. Non si osservano differenze sostanziali fra le due versioni ottimizzate in queste misurazioni; non è stato effettuato un test statistico di equivalenza delle prestazioni. Non è dimostrata un’accelerazione del fit, né una riduzione del picco RAM durante l’addestramento.

I CSV e gli ambienti delle due sessioni sono conservati in `risultati/benchmark_refactoring/blocco2/` e `risultati/benchmark_refactoring/finale/`. I grafici allegati alle sessioni sono conservati in formato WebP come ricevuti. Per ripetere il benchmark utilizzare lo script `verifiche/benchmark_blocco4.py` (copia dello script già usato su Windows), con `--originale` riferito allo ZIP originale, `--ottimizzato` alla cartella da misurare, `--csv` al CSV filtrato, `--output` a una nuova cartella, `--repliche 3 --esperimenti 2`. Conservare gli archivi intermedi fuori dal repository per ripetere i test che richiedono `--riferimento`.

![Preparazione delle matrici](risultati/benchmark_refactoring/finale/matrici_s.webp)

![Due processi consecutivi](risultati/benchmark_refactoring/finale/sequenza_processi_s.webp)

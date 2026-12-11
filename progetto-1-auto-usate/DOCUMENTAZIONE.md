# Documentazione tecnica – Used Car Market Analysis

## 1. Versione e finalità

La versione di consegna consolida gli esperimenti eseguiti nel progetto originale fino al commit `224faad74bef8687dfb50f7fdfdfb6039ad9120d`, conservato nel branch `progetto1-versione-integrale`. Gli esperimenti intermedi di selezione delle feature e degli iperparametri sono documentati nella versione integrale. Qui vengono riprodotti il confronto iniziale/finale e i risultati definitivi: non si dichiara di rieseguire la ricerca storica dei parametri.

Il progetto comprende analisi descrittiva, regressione, clustering e forecasting. La relazione `TESINA.md` descrive tutte le analisi mantenute. I file dati e gli artefatti di addestramento sono esclusi da Git. I CSV e PNG inclusi provengono dai risultati storici, con aggregazioni e grafici della regressione ridotti a partire da quelle tabelle. Il codice consolidato è stato confrontato con il preprocessing originale su tre piccoli dataset sintetici, con identità delle matrici CSR e dei nomi delle feature. La pipeline di regressione è stata esercitata su dati sintetici con ensemble più piccoli. La verifica sull'intero dataset reale resta distinta da questi controlli.

## 2. Ambiente e input

Ambiente originale: Windows 11, Python 3.12.10, librerie nelle versioni di `requirements.txt`. Usare lo stesso ambiente per verificare gli artefatti storici; versioni differenti possono alterare l'ordine dei fold, le soluzioni numeriche e la compatibilità dei modelli serializzati.

| File locale in `dati/` | Contenuto |
|---|---|
| `archive.zip` | Vehicle Sales Data; contiene `car_prices.csv` |
| `vendite_filtrate.csv` | Prodotto da `preparazione/prepara_vendite.py`, 558.799 vendite |
| `CUUR0000SETA02.csv` | Snapshot mensile FRED fino a ottobre 2026 |

Non aggiornare automaticamente la serie FRED durante la riproduzione. SHA256 storico del CSV filtrato: `a9f66b29f89d6c9a949fa29faa0c386fbd6bb5ae00e8bebe65847e22a2e68cd2`. Il file filtrato viene prodotto senza riscrivere l'archivio originale.

## 3. Corrispondenza tra relazione e codice

| Sezione TESINA | Script da eseguire | Moduli di supporto |
|---|---|---|
| 1. Dati | `verifiche/verifica_dati.py`, `preparazione/prepara_vendite.py`, `verifiche/verifica_vin.py` | — |
| 2. Prezzo | `analisi/analisi_prezzi.py` | `analisi/utilita_analisi.py` |
| 2. Anno, percorrenza, condizioni | `analisi/analisi_anno.py`, `analisi/analisi_odometer.py`, `analisi/analisi_condition.py` | `analisi/utilita_analisi.py` |
| 2. Marca e carrozzeria | `analisi/analisi_marche.py`, `analisi/analisi_carrozzerie.py` | `analisi/utilita_analisi.py` |
| 2. Correlazioni | `analisi/analisi_correlazioni.py` | `analisi/utilita_analisi.py` |
| 3. Regressione | `modelli/regressione.py` | `feature_engineering/preprocessing_auto.py`, `modelli/regressori.py`, `modelli/valutazione.py`, `modelli/interpretazione.py` |
| 4. Clustering | `modelli/clustering_kmeans.py`, `modelli/clustering_dbscan.py`, `modelli/clustering_conclusioni.py` | preprocessing condiviso e funzioni di K-Means |
| 5. Serie temporali | `serie_temporale/analisi_fred.py`, `serie_temporale/diagnostica_fred.py`, `serie_temporale/modelli_fred.py`, `serie_temporale/forecasting_fred.py` | funzioni comuni di lettura e stima |

I 23 sorgenti Python comprendono 5 moduli di supporto e 18 script di ingresso. I moduli di supporto non sono ulteriori esperimenti. Consultare `README.md` per la sequenza operativa.

## 4. Regressione

### 4.1 Preprocessing consolidato

`preprocessing_auto.py` legge le caratteristiche necessarie, normalizza condizioni e categorie, calcola l'età dalla data di vendita e gestisce le percorrenze sospette. `dividi` applica la divisione 80/20 sui VIN distinti ordinati, con random_state=42. `prepara` apprende mediane, scaler numerico, centratura, codifiche e selezione delle colonne esclusivamente sul training ricevuto; restituisce le matrici sparse CSR AY/BO e lo stato del preprocessing. La colonna MMR standardizzata viene aggiunta per ultima in BO. La configurazione definitiva, descritta nel §3.1 della tesina, è mantenuta identica alla configurazione storica.

`regressori.py` è l'unico punto in cui sono definite le configurazioni iniziali e finali. I parametri sono fissati a quelli realmente utilizzati; non viene introdotta una nuova grid search. `valutazione.py` contiene le metriche, le aggregazioni OOF e test e la diagnostica essenziale. `interpretazione.py` estrae coefficienti numerici e MDI per blocchi e implementa la permutazione raggruppata dei due Gradient Boosting (campione 10.000, cinque ripetizioni, seed 42). Nessuna tecnica di interpretazione cambia gli iperparametri.

### 4.2 Due modalità di esecuzione

**Verifica con backup storico, senza nuovi fit dei regressori:**

```powershell
& $py .\modelli\regressione.py --riusa-storico 'D:\backup-progetto1-integrale-20261205'
```

Il backup deve essere quello generato prima della semplificazione, con i vecchi sorgenti, dataset, CSV, modelli e checkpoint. Non caricare file Joblib di provenienza sconosciuta. La modalità di verifica ricalcola il preprocessing e confronta:

- SHA256 del dataset e manifest dei checkpoint storici, inclusi ambiente, input e sorgenti originali;
- indici di training/test, target, MMR, quattro matrici CSR (forma, tipi, valori, indici, puntatori) e ordine delle feature;
- assegnazioni dei fold e allineamento delle previsioni OOF definitive;
- parametri e dimensionalità dei dieci modelli finali, previsioni originali e con clipping sul test;
- otto tabelle della regressione, con tolleranze numeriche; non si confrontano i tempi di esecuzione.

I riepiloghi OOF iniziali vengono letti dallo storico perché le relative previsioni individuali non sono tutte disponibili. La modalità non ricrea gli esperimenti di tuning e non li considera verificati. In caso di discordanza solleva un errore, senza addestrare automaticamente nuovi regressori. I risultati storici non vengono sovrascritti. A verifica conclusa scrive `risultati/.cache_consegna/verifica_regressione.json`.

**Riproduzione senza backup, con addestramenti:**

```powershell
& $py .\modelli\regressione.py --riproduci
```

Calcola cinque fold per i cinque regressori nei due scenari, con confronto iniziale e ottimizzato: 90 fit OOF (Linear Regression ha parametri invariati e viene riutilizzata), più dieci fit sul training completo. Le configurazioni iniziali sono valutate senza clipping, quelle finali sia con sia senza clipping a 1. Il benchmark MMR non richiede addestramento. I modelli finali e le previsioni vengono salvati in `risultati/.cache_consegna/`. Le tabelle e i nove grafici della regressione vengono rigenerati. Non eseguire questa modalità per il semplice controllo di compatibilità: comporta un costo computazionale importante. La riproduzione dipende dalle versioni delle librerie e dai dati; le durate non sono invarianti.

### 4.3 Risultati conservati

| CSV | Righe dati | Significato |
|---|---:|---|
| `regressione_oof.csv` | 31 | 10 iniziali, 20 finali (originale/clipping), 1 benchmark |
| `risultati_test_finale.csv` | 21 | 10 modelli, due strategie, MMR diretto |
| `fasce_oof_test.csv` | 36 | Sei fasce per GB AY, GB BO e MMR su OOF e test |
| `code_errori_oof_test.csv` | 6 | Percentili e concentrazione degli errori estremi |
| `interpretazione_coefficienti.csv` | 34 | Otto o nove coefficienti numerici per regressore lineare |
| `interpretazione_blocchi.csv` | 39 | MDI per blocco dei tre modelli ad albero in AY e BO |
| `permutazione_importanza.csv` | 9 | Statistiche dei gruppi permutati |
| `permutazione_ripetizioni.csv` | 45 | Cinque ripetizioni per ciascun gruppo/scenario |

I grafici `regressione_oof_mae`, `regressione_test_mae`, `regressione_fasce_mae`, `interpretazione_numeriche_AY/BO`, `interpretazione_blocchi_mdi_AY/BO`, `permutazione_importanza_AY/BO` sono tutti richiamati nella relazione. Il segno del residuo è reale meno previsto. Il confronto per fascia usa il prezzo effettivo e ha finalità diagnostica, non costituisce una regola di scelta del regressore in produzione.

## 5. Clustering

Si usano età, percorrenza e condizione, mediana per i mancanti, StandardScaler e PCA per visualizzare. K-Means opera sul dataset completo; si valutano k=1–6 e silhouette sul campione di 3.000. DBSCAN opera su 10.000 vendite, con sei configurazioni e campione comune di valutazione. `clustering_conclusioni.py` usa gli artefatti locali generati da DBSCAN senza un nuovo fit di clustering. La cache `risultati/.cache_blocco2/clustering/` è ignorata da Git.

I sei CSV conservati sono `clustering_pca_varianza`, `clustering_kmeans_confronto`, `clustering_kmeans_profili`, `clustering_dbscan_confronto`, `clustering_dbscan_profili`, `clustering_confronto_finale`. I sei grafici corrispondenti (PCA, elbow, silhouette, k-distance e visualizzazioni dei gruppi) sono riportati nel capitolo 4. Il confronto sul sottoinsieme non rumoroso contiene 2.794 vendite.

## 6. Serie temporali

Lettura e controllo della regolarità mensile in `analisi_fred.py`; analisi STL, ADF, ACF e PACF in `diagnostica_fred.py`. Solo nella diagnostica si interpolano i sei mancanti del 1968. I modelli stimati da `modelli_fred.py` conservano i mancanti in posizione e li gestiscono in spazio di stato. Si seleziona il minimo AIC fra quattro ARIMA e tre estensioni SARIMA sul training. I due modelli vengono salvati in `risultati/.cache_blocco2/fred_modelli/`. `forecasting_fred.py` li carica, calcola le previsioni a origine fissa sul test e ristima il vincitore sulla serie completa per la proiezione illustrativa.

I sei CSV `fred_adf`, `fred_confronto_modelli`, `fred_ljung_box`, `fred_metriche_test`, `fred_previsioni_test`, `fred_previsioni_future` e i sette grafici (serie originale e sei grafici diagnostici/predittivi) sono spiegati nel capitolo 5. Non si aggiungono altri modelli o tentativi di tuning. Si conserva il limite di autocorrelazione residua e il fatto che il test era stato consultato precedentemente.

## 7. Limiti della verifica e archivio storico

La versione di consegna non contiene gli esperimenti eliminati, i registri di refactoring, i grafici ripetitivi né i checkpoint intermedi. La versione integrale conserva la storia sperimentale, utile per documentare come sono stati scelti gli iperparametri e le feature. Non è necessario ripeterla per riprodurre le configurazioni selezionate. Gli script di analisi esplorativa, clustering e FRED conservati derivano da quelli già eseguiti; l'esecuzione integrale del nuovo repository sui dati reali non è sostituita dai test sintetici. La relazione conserva i limiti relativi al MMR, alla selezione sul training, alla consultazione preliminare dei test, alle dimensioni diverse dei campioni di clustering e alla diagnostica dei residui temporali.

## Revisione finale del progetto - 11 dicembre 2026

### Revisione grafica
- Introduzione del modulo condiviso stile_grafici.py.
- Aggiornamento dei 36 grafici.
- Palette cromatica coerente.
- Titoli, sottotitoli, metriche e annotazioni esplicative.
- Verifica dei 20 CSV originali.
- Nessuna modifica ai risultati scientifici.
- Nessun nuovo addestramento dei regressori.

### Revisione della tesina
- Riorganizzazione secondo le tesine di esempio.
- Approfondimento delle spiegazioni teoriche e metodologiche.
- Interpretazione discorsiva dei 36 grafici.
- Impaginazione accademica di 55 pagine.
- Conservazione di una sola versione Word e PDF in relazione/.

### Pulizia della struttura
- Archiviazione esterna dei checkpoint storici.
- Rimozione delle versioni ridondanti della tesina.
- Conservazione dei modelli definitivi e delle cache necessarie.
- Riduzione dei file censiti da 464 a 118.
- Riduzione dello spazio censito da 1432,72 a 501,70 MiB.
- Nessun duplicato esatto non vuoto rilevato.

La versione scientifica del progetto rimane invariata.

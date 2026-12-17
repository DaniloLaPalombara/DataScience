# Automotive Fault Analysis

**Progetto 4 – Data Science**

Analisi delle segnalazioni di sicurezza automobilistica NHTSA (2020–2024), sviluppata in Python con pandas, scikit-learn e Matplotlib.

Il progetto comprende due task NLP applicati allo stesso dataset di 17.603 descrizioni:

- **Text Classification:** classificazione delle segnalazioni in otto categorie automobilistiche.
- **Information Extraction:** estrazione di velocità, chilometraggio, sintomi e problemi amministrativi relativi ai richiami.

<<<<<<< HEAD
Il repository privato contiene il codice, i dati necessari all'esecuzione, i campioni annotati, i risultati e i grafici. Il modello addestrato, l'ambiente virtuale e gli altri file generati sono esclusi da Git. Per le scelte metodologiche e l'analisi dei risultati si rimanda alla relazione del progetto, consegnata separatamente.
=======
Il repository contiene il codice, i dati necessari all'esecuzione, i campioni annotati, i risultati e i grafici. Il modello addestrato, l'ambiente virtuale e gli altri file generati sono esclusi da Git. Per le scelte metodologiche e l'analisi dei risultati si rimanda alla [relazione del progetto](relazione/bozza_tesina.md).
>>>>>>> 390dda0ce556a899dd7d67c335ec202c2eb5448a

## Avvio rapido su Windows

### 1. Download del progetto

Sono necessari Git, Python 3.10 (versione utilizzata: 3.10.11), PowerShell e l'accesso al repository privato.

```powershell
git clone https://github.com/DaniloLaPalombara/DataScience.git DataScience-Test
cd .\DataScience-Test\progetto-4-automotive-fault-analysis
```

Se il repository è già stato scaricato, aprire direttamente la cartella `progetto-4-automotive-fault-analysis`.

### 2. Installazione delle dipendenze (solo al primo avvio)

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Non è necessario attivare manualmente l'ambiente virtuale.

### 3. Dataset

Il dataset originale proviene dalla [NHTSA](https://www.nhtsa.gov/nhtsa-datasets-and-apis) ed è già incluso in `dati/originali/`. Non occorre estrarre lo ZIP o scaricare altri dati.

Il file `dati/elaborati/dataset_preprocessing.csv` è pronto per entrambi i task: 13.974 descrizioni di sviluppo e 3.629 riservate alla valutazione.

### 4. Text Classification

```powershell
.\.venv\Scripts\python.exe text_classification.py tutto
```

Il comando esegue il confronto dei classificatori, l'ottimizzazione, lo studio di ablazione e la valutazione finale. Il modello viene salvato in `dati/modelli/` e le metriche in `risultati/classificazione/`.

Per eseguire soltanto l'addestramento e la valutazione del modello finale, utilizzare `finale` al posto di `tutto`.

### 5. Information Extraction

```powershell
.\.venv\Scripts\python.exe information_extraction.py
.\.venv\Scripts\python.exe information_extraction.py prepara_test
.\.venv\Scripts\python.exe information_extraction.py valuta_test
```

I comandi eseguono l'estrazione sullo sviluppo, la valutazione pilota, la verifica del campione finale e la valutazione sulle 80 descrizioni annotate. Le metriche vengono salvate in `risultati/estrazione/`.

I campioni annotati di riferimento e il manifest sono già inclusi. Non modificare il dataset preprocessato, le annotazioni, lo script IE o il manifest utilizzati per la valutazione.

### 6. Generazione dei grafici

```powershell
.\.venv\Scripts\python.exe grafici_risultati.py --tutti
```

Il comando genera i 12 grafici in `risultati/grafici/` a partire dai risultati aggregati già presenti nel repository. Le tabelle in `risultati/dataset/` riportano i conteggi della preparazione dei dati. Non è necessario ripetere gli esperimenti per rigenerare le figure.

Per generare solo i grafici del dataset e della classificazione, omettere il parametro `--tutti`; per quelli dell'estrazione usare `--ie` e per il grafico dei sintomi per categoria usare `--congiunta`.

## Riproduzione del preprocessing (facoltativa)

Per ripetere anche la preparazione dei dati originali, conservare prima una copia del dataset preprocessato incluso nel repository.

```powershell
.\.venv\Scripts\python.exe analisi_dataset.py
.\.venv\Scripts\python.exe preprocessing.py
```

Il preprocessing riscrive il CSV. Se il suo hash SHA-256 differisce da quello nel manifest, ripristinare il CSV originale prima della valutazione IE. Non modificare il manifest. Il file `.gitattributes` preserva i terminatori di riga dei file verificati.

## Risultati

I risultati e i grafici sono già consultabili senza rieseguire gli esperimenti.

| Task | Metrica | Risultato |
|---|---|---:|
| Text Classification | Accuracy | 71,04% |
| Text Classification | Macro F1-score | 60,37% |
| Information Extraction | Precision micro | 87,50% |
| Information Extraction | Recall micro | 46,67% |
| Information Extraction | F1-score micro | 60,87% |

- [Riepiloghi del dataset](risultati/dataset/)
- [Risultati della classificazione](risultati/classificazione/)
- [Risultati dell'estrazione](risultati/estrazione/)
- [Grafici](risultati/grafici/)

La valutazione dell'Information Extraction utilizza un campione di riferimento di 80 descrizioni, annotato con assistenza AI e revisionato congiuntamente da due persone. Le impronte di integrità sono riportate nel [riepilogo della valutazione finale IE](risultati/estrazione/riepilogo_ie_finale.json).

# Automotive Fault Analysis

**Progetto 4 – Data Science**

Analisi delle segnalazioni di sicurezza automobilistica NHTSA (2020–2024), sviluppata in Python con pandas, scikit-learn e Matplotlib.

Il progetto comprende due task NLP applicati allo stesso dataset di 17.603 descrizioni:

<<<<<<< HEAD
- **Text Classification:** classificazione delle segnalazioni in otto categorie automobilistiche.
- **Information Extraction:** estrazione di velocità, chilometraggio, sintomi e problemi amministrativi relativi ai richiami.

Il repository contiene il codice, i dati necessari all'esecuzione, i campioni annotati, i risultati e i grafici. Il modello addestrato, l'ambiente virtuale e gli altri file generati sono esclusi da Git. Per le scelte metodologiche e l'analisi dei risultati si rimanda alla [relazione del progetto](relazione/bozza_tesina.md).
=======
Il repository contiene il codice sorgente, i dati originali, il dataset preprocessato, i campioni annotati necessari alla riproduzione, i risultati aggregati e i 12 grafici finali. Il modello addestrato, l'ambiente virtuale e gli altri dati derivati sono esclusi da Git. Per l'analisi dei dati, le scelte metodologiche e la discussione dei risultati si rimanda alla [relazione del progetto](relazione/bozza_tesina.md).
>>>>>>> b320a5b23c0f1228733c41c0bf074561445fc0b6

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

<<<<<<< HEAD
Il dataset originale proviene dalla [NHTSA](https://www.nhtsa.gov/nhtsa-datasets-and-apis) ed è già incluso in `dati/originali/`. Non occorre estrarre lo ZIP o scaricare altri dati.

Il file `dati/elaborati/dataset_preprocessing.csv` è pronto per entrambi i task: 13.974 descrizioni di sviluppo e 3.629 riservate alla valutazione.
=======
Il dataset proviene dalla sezione [Datasets and APIs della NHTSA](https://www.nhtsa.gov/nhtsa-datasets-and-apis). Per riprodurre gli esperimenti utilizzare la copia originale impiegata nel progetto.

I file necessari sono già inclusi nel repository privato:

```text
dati/
├── originali/
│   ├── COMPLAINTS_RECEIVED_2020-2024.zip
│   └── CMPL.txt
├── validazione_filtri.csv
├── validazione_filtri_estesi.csv
└── elaborati/
    ├── dataset_preprocessing.csv
    ├── annotazioni_ie_pilota.csv
    ├── annotazioni_ie_finale.csv
    └── manifest_ie_finale.json
```

Lo ZIP NHTSA deve rimanere compresso. Il dataset preprocessato è già pronto per entrambi i task: contiene 17.603 descrizioni, di cui 13.974 di sviluppo e 3.629 riservate alla valutazione.

Per verificare le copie, eseguire:

```powershell
Get-FileHash .\dati\originali\COMPLAINTS_RECEIVED_2020-2024.zip -Algorithm SHA256
Get-FileHash .\dati\elaborati\dataset_preprocessing.csv -Algorithm SHA256
Get-FileHash .\information_extraction.py -Algorithm SHA256
Get-FileHash .\dati\elaborati\annotazioni_ie_finale.csv -Algorithm SHA256
```

| File | SHA-256 atteso |
|---|---|
| ZIP NHTSA | `f1f746d06e27b8388786bc13078fef80445dc77e1d819a1f9c9337d7ea9fe76f` |
| Dataset preprocessato | `5935a241d278c65329659d149e2eb21de8b496264a0db0d79be445f2901091b4` |
| Script IE | `de414821034ce6769ff1194dc860c0afdc4042590d46b7166ce29368f18f0527` |
| Gold Standard finale | `45b3f72cd5b50fa504814e4900c8a4e0151478134d6d41e7ddd3d30414fc9913` |


**Facoltativo – riproduzione della preparazione dei dati:** per rieseguire l'analisi esplorativa e il preprocessing, conservare prima una copia del CSV congelato, quindi eseguire:

```powershell
.\.venv\Scripts\python.exe analisi_dataset.py
.\.venv\Scripts\python.exe preprocessing.py
```

Il preprocessing riscrive `dati/elaborati/dataset_preprocessing.csv`. Confrontarne l'impronta SHA-256 con quella riportata sopra; se differisce, non modificare il manifest e ripristinare il CSV congelato prima della valutazione IE. Non occorre rieseguire il preprocessing per utilizzare il dataset già incluso.
>>>>>>> b320a5b23c0f1228733c41c0bf074561445fc0b6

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

I Gold Standard e il manifest sono già inclusi. Non modificare il dataset preprocessato, le annotazioni, lo script IE o il manifest utilizzati per la valutazione.

### 6. Generazione dei grafici

```powershell
.\.venv\Scripts\python.exe grafici_risultati.py
.\.venv\Scripts\python.exe grafici_risultati.py --ie
.\.venv\Scripts\python.exe grafici_risultati.py --congiunta
```

I 12 grafici vengono salvati in `risultati/grafici/`.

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

- [Risultati della classificazione](risultati/classificazione/)
- [Risultati dell'estrazione](risultati/estrazione/)
- [Grafici](risultati/grafici/)
- [Documentazione tecnica](DOCUMENTAZIONE.md)

La valutazione IE utilizza un Gold Standard annotato con assistenza AI e revisionato da un annotatore umano. Le impronte di integrità sono riportate nella documentazione tecnica e nel [riepilogo della valutazione finale IE](risultati/estrazione/riepilogo_ie_finale.json).

# Automotive Fault Analysis

**Progetto 4 – Data Science**

Analisi delle segnalazioni di sicurezza automobilistica della National Highway Traffic Safety Administration (NHTSA) relative al periodo 2020–2024, sviluppata in Python con pandas, scikit-learn e Matplotlib.

Il progetto comprende due task di Natural Language Processing (NLP) applicati allo stesso dataset preprocessato di 17.603 descrizioni: Text Classification, per individuare la categoria automobilistica della segnalazione, e Information Extraction, per estrarre velocità, chilometraggio, sintomi e problemi amministrativi relativi ai richiami. Il sistema analizza le segnalazioni e non effettua diagnosi dei guasti.

Il repository privato contiene il codice sorgente, i dati originali, il dataset preprocessato, i campioni annotati necessari alla riproduzione, i risultati aggregati e i 12 grafici finali. Il modello addestrato, l'ambiente virtuale e gli altri dati derivati sono esclusi da Git. L'accesso ai dati è riservato ai destinatari autorizzati. Per l'analisi dei dati, le scelte metodologiche e la discussione dei risultati si rimanda alla [relazione del progetto](relazione/bozza_tesina.md).

## Avvio rapido su Windows

### 1. Prerequisiti e download

Sono necessari Git, Python 3.10 (versione utilizzata: 3.10.11), PowerShell e una connessione Internet per scaricare il progetto e le dipendenze.

```powershell
git --version
py -3.10 --version
```

Aprire PowerShell nella cartella in cui si desidera scaricare il repository:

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

L'ultimo comando deve restituire `No broken requirements found.`. Non è necessario attivare manualmente l'ambiente virtuale.

### 3. Preparazione del dataset

Il dataset proviene dalla sezione [Datasets and APIs della NHTSA](https://www.nhtsa.gov/nhtsa-datasets-and-apis). Per riprodurre gli esperimenti utilizzare la copia originale impiegata nel progetto, non un nuovo download della banca dati, che viene aggiornata nel tempo.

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

Per verificare le copie congelate, eseguire:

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

Le descrizioni libere possono contenere informazioni identificative: mantenere il repository privato e limitare l'accesso ai destinatari autorizzati. Non pubblicare i dati senza le opportune verifiche e autorizzazioni.

**Facoltativo – riproduzione della preparazione dei dati:** per rieseguire l'analisi esplorativa e il preprocessing, conservare prima una copia del CSV congelato, quindi eseguire:

```powershell
.\.venv\Scripts\python.exe analisi_dataset.py
.\.venv\Scripts\python.exe preprocessing.py
```

Il preprocessing riscrive `dati/elaborati/dataset_preprocessing.csv`. Confrontarne l'impronta SHA-256 con quella riportata sopra; se differisce, non modificare il manifest e ripristinare il CSV congelato prima della valutazione IE. Non occorre rieseguire il preprocessing per utilizzare il dataset già incluso.

### 4. Text Classification

```powershell
.\.venv\Scripts\python.exe text_classification.py tutto
```

Il comando esegue il confronto dei classificatori, l'ottimizzazione degli iperparametri, lo studio di ablazione e la valutazione finale. Al termine, il modello viene salvato in `dati/modelli/classificatore_finale.joblib` e le metriche in `risultati/classificazione/`.

Per eseguire soltanto l'addestramento della configurazione finale e la relativa valutazione, utilizzare la modalità `finale` al posto di `tutto`.

### 5. Information Extraction

```powershell
.\.venv\Scripts\python.exe information_extraction.py
```

Il comando estrae le informazioni dalle 13.974 descrizioni di sviluppo. Non richiede l'addestramento di un modello. La valutazione pilota viene eseguita se il relativo file di annotazioni è completo.

Per riprodurre le metriche storiche dell'Information Extraction, conservare i seguenti file già inclusi in `dati/elaborati/`:

- `annotazioni_ie_pilota.csv`
- `annotazioni_ie_finale.csv`
- `manifest_ie_finale.json`

Dopo il comando di sviluppo, eseguire:

```powershell
.\.venv\Scripts\python.exe information_extraction.py prepara_test
.\.venv\Scripts\python.exe information_extraction.py valuta_test
```

Il test finale utilizza 80 descrizioni annotate (10 per categoria). Il manifest verifica l'integrità del dataset, dello script e della selezione del campione; conservare i file originali senza modificarne il contenuto o i terminatori di riga. La procedura è riferita a Windows e alle versioni delle dipendenze indicate. Il file `.gitattributes` impedisce la conversione automatica dei terminatori di riga dei dati e dello script IE da parte di Git. Un diverso ambiente di rigenerazione del dataset può comunque produrre hash differenti. Non modificare il manifest per aggirare il controllo. In assenza del Gold Standard originale, `prepara_test` crea un campione da annotare secondo le [istruzioni di annotazione](relazione/istruzioni_annotazione_ie.md), ma questo non riproduce automaticamente la valutazione storica.

### 6. Generazione dei grafici

Dopo aver eseguito le fasi precedenti, è possibile rigenerare tutti i grafici:

```powershell
.\.venv\Scripts\python.exe grafici_risultati.py
.\.venv\Scripts\python.exe grafici_risultati.py --ie
.\.venv\Scripts\python.exe grafici_risultati.py --congiunta
```

I 12 grafici vengono salvati in `risultati/grafici/`. L'ultimo comando produce anche due tabelle aggregate dei sintomi riconosciuti per categoria automobilistica. La generazione dei grafici non riaddestra il classificatore e non modifica le regole di estrazione.

## Consultazione dei risultati

I risultati finali sono già disponibili nel repository e possono essere consultati senza installare le dipendenze o ripetere gli esperimenti.

| Task | Metrica | Risultato |
|---|---|---:|
| Text Classification | Accuracy | 71,04% |
| Text Classification | Macro F1-score | 60,37% |
| Information Extraction | Precision micro | 87,50% |
| Information Extraction | Recall micro | 46,67% |
| Information Extraction | F1-score micro | 60,87% |

- [Risultati della Text Classification](risultati/classificazione/)
- [Risultati dell'Information Extraction](risultati/estrazione/)
- [Grafici](risultati/grafici/)
- [Documentazione tecnica](DOCUMENTAZIONE.md)

Le metriche di classificazione sono calcolate sulle 3.629 descrizioni riservate; quelle di estrazione sulle 80 descrizioni del Gold Standard, annotato con assistenza AI e revisionato da un annotatore umano. Per il significato delle metriche e i limiti sperimentali si rimanda alla relazione.

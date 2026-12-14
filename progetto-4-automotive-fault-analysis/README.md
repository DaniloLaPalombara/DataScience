# Progetto 4 – Automotive Fault Analysis

Analisi delle segnalazioni di sicurezza automobilistica NHTSA 2020–2024. Text Classification completata; Information Extraction sospesa per la riorganizzazione del codice. Il progetto classifica la categoria registrata, non diagnostica guasti.

## Ambiente e dati

Python 3.10.11, pandas 2.2.3, scikit-learn 1.6.1 (ambiente locale). Matplotlib 3.10.8 per i grafici facoltativi. Fonte: https://www.nhtsa.gov/nhtsa-datasets-and-apis; tracciato: https://static.nhtsa.gov/odi/ffdd/cmpl/CMPL.txt. Utilizzare lo snapshot originale del gruppo, non un nuovo download. Collocare `COMPLAINTS_RECEIVED_2020-2024.zip` e `CMPL.txt` in `dati/originali/`. Non estrarre lo ZIP.

## Migrazione dalla versione numerata

1. Conservare una copia degli script 01–12, dei documenti, dei risultati, del CSV finale e del modello precedente fuori dal repository. Non eliminare ancora i file numerati. Se esiste già uno script 13, lasciarlo intatto e non eseguirlo. I documenti di questo pacchetto partono dalla versione 16, precedente al Task 2.
2. Copiare i quattro nuovi script nella radice del progetto e aggiornare README, DOCUMENTAZIONE e bozza tesina. Non sostituire né cancellare `dati/`, `.venv/`, `risultati/` o `.gitignore`.
3. Con `.venv` attivo, confrontare l'hash del CSV prima e dopo la rigenerazione. Eseguire il refit finale. Solo dopo verifica di equivalenza, rimuovere gli script 01–12 dal progetto attivo e mantenere il backup. Il vecchio joblib dipende dagli script numerati: usare il nuovo joblib dopo la migrazione.

```powershell
Get-FileHash .\dati\elaborati\dataset_preprocessing.csv
python preprocessing.py
Get-FileHash .\dati\elaborati\dataset_preprocessing.csv
python text_classification.py finale
```

Il CSV deve contenere 17.603 segnalazioni, 13.974 di sviluppo e 3.629 di test. Valori di riferimento finali: 82.980 feature, accuracy 0,7104, macro F1 0,6037, 2.578 predizioni corrette, 1.051 errate. Verificare anche la matrice di confusione rispetto alla copia precedente. L'hash va confrontato sullo stesso PC: i terminatori di riga possono differire tra sistemi operativi.

## Riproduzione completa da zero

```powershell
python -m pip install -r requirements.txt
python analisi_dataset.py
python preprocessing.py --audit
python text_classification.py tutto
```

`analisi_dataset.py` riproduce gli audit iniziali e i campioni senza sovrascrivere eventuali annotazioni esistenti. `preprocessing.py` genera direttamente `dati/elaborati/dataset_preprocessing.csv`; l'opzione `--audit` riproduce anche il controllo storico intermedio. `rappresentazione_testi.py` può essere eseguito autonomamente per ottenere le statistiche BoW e TF-IDF; non serve lanciarlo separatamente in modalità `tutto` o `esperimenti`.

- `python text_classification.py esperimenti`: confronto iniziale, griglia e ablazione sul solo sviluppo; nessun uso del test per la selezione.
- `python text_classification.py finale`: rigenera la configurazione congelata senza ripetere gli esperimenti, salva modello e metriche finali. È la modalità predefinita.
- `python text_classification.py tutto`: riproduce entrambe le fasi. Se la selezione differisce da quella storica, lo script si ferma prima del test. Non scegliere nuovi parametri in base al test.

I CSV diagnostici restano in `dati/elaborati/`, le metriche aggregate in `risultati/classificazione/`, il modello in `dati/modelli/classificatore_finale.joblib`. Non pubblicare dati, testi, modelli o ambienti virtuali su GitHub. Conservare `.gitignore` con `/dati/` e `/.venv/`; verificare lo staging prima dei commit. Caricare joblib solo da fonti fidate. I risultati intermedi possono variare leggermente per librerie/solutori; conservare i risultati storici documentati. Il Task 2 rimane sospeso.

## Visualizzazione dei risultati

Dopo aver prodotto il dataset e i CSV degli esperimenti, eseguire:

```powershell
python -m pip install -r requirements.txt
python grafici_risultati.py
```

Lo script ausiliario legge i risultati già disponibili e lo ZIP originale per i conteggi iniziali. Genera sette PNG in `risultati/grafici/`, senza addestrare modelli né modificare CSV o joblib. Utilizzare nella relazione i grafici del proprio ambiente locale. La migrazione dei quattro moduli e il caricamento del nuovo modello sono stati confermati dal gruppo; mantenere il backup esterno degli script storici.

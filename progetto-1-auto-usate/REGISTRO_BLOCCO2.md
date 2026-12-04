# Blocco 2 · Preparazione e verifica dei modelli

Base di confronto: progetto-1-revisione.zip. L’ambiente di riferimento è quello Windows del Blocco 1. I comandi di verifica utilizzano solo il preprocessing e le previsioni già salvate.

| Area | Modifica |
| --- | --- |
| Lettura del training | `feature_engineering/lettura_training.py` legge insieme dati numerici, categorie, VIN, target e MMR opzionale. Calcola SHA-256 durante la lettura. Mantiene ordine e selezione delle righe. La singola lettura riguarda la costruzione del training per esecuzione. Il controllo dei manifest può leggere separatamente i byte del CSV. |
| Fold e metriche | `modelli/fold_vin.py` e `modelli/metriche.py` espongono il GroupKFold originale e le metriche usate nella valutazione. |
| Cache per fold | `modelli/preprocessing.py` e `cache_fold.py` condividono AY e BO in `.cache_auto/matrici`. La chiave comprende il dataset, l’ordine delle posizioni di training e dei due sottoinsiemi, la richiesta MMR, il codice e l’ambiente. La cache conserva anche lo scaler MMR. |
| Checkpoint | `modelli/archivio.py` gestisce manifest, validazione degli indici e pubblicazione atomica di NPZ, snapshot joblib e CSV dei risultati nei percorsi integrati. Le nuove esecuzioni usano `risultati/.cache_blocco2`. Gli snapshot incrementali delle foreste distinguono il numero di alberi. Il lock impedisce due scrittori concorrenti dello stesso esperimento. |
| Esperimenti successivi | Per un nuovo regressore, incluso Gradient Boosting, usare `dati = carica_training(includi_mmr=True)` da preprocessing e `valuta_modelli(dati, modelli)` da valutazione. Per controllare direttamente un fold usare `prepara_fold_dati(dati, train, val)`; con `cartella_cache=False` si calcolano le stesse trasformazioni senza persistenza. |

I tempi di preprocessing registrati nella cache sono quelli della costruzione a freddo. I CSV e le figure storiche forniti nello ZIP restano gli originali. I checkpoint privati sul PC si possono verificare in sola lettura. La migrazione automatica dei vecchi checkpoint nella nuova cartella è esclusa. Per la verifica usare i due comandi sotto: avviare gli script di esperimento può invece avviare addestramenti.

## Verifica su Windows

Estrarre il progetto in una cartella separata e aprire PowerShell in quella cartella. Specificare il percorso dello ZIP originale già utilizzato per l’audit.

```powershell
$repo = 'D:\DataScience\progetto-1-auto-usate'
$py = Join-Path $repo '.venv\Scripts\python.exe'
$originale = Join-Path $env:USERPROFILE 'Downloads\progetto-1-revisione.zip'
& $py .\verifiche\test_blocco2.py
& $py .\verifiche\equivalenza_blocco2.py --originale $originale --csv "$repo\dati\vendite_filtrate.csv" --checkpoint-storici "$repo\risultati\checkpoint_validazione_random_forest"
```

Il secondo comando verifica l’ambiente, gli hash storici e tutte e cinque le partizioni. Per ciascuna confronta dati grezzi, matrici di training e validazione, formato, dimensioni, tipi e impronte byte per byte di indptr, indices e data, parametri dello scaler, cache fredda e rilettura. Il codice storico e quello nuovo vengono caricati in processi separati. Le quattro matrici di ciascun fold sono confrontate tramite firme SHA-256. I dieci NPZ locali sono verificati per identità ordinata degli indici, configurazione, fold e metriche delle previsioni. Si può specificare una cartella diversa se gli NPZ sono stati archiviati altrove. Le cache del test sono temporanee. Per diagnosticare un errore su un solo fold aggiungere, per esempio, `--fold 3`.

Il parametro opzionale `--confronto-locale` serve al solo confronto relativo nell’ambiente di sviluppo. Per la verifica storica Windows usare il comando riportato sopra.

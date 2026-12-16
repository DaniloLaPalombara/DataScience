# Progetto 4 – Automotive Fault Analysis

Analisi delle segnalazioni di sicurezza automobilistica NHTSA 2020–2024 mediante Text Classification e Information Extraction. Il progetto classifica la categoria registrata e riconosce informazioni nel testo: non diagnostica guasti. Entrambi i task sono stati valutati sul corpus comune preprocessato.

## Ambiente e organizzazione

Ambiente locale verificato: Python 3.10.11, pandas 2.2.3, scikit-learn 1.6.1, Matplotlib 3.10.8 (grafici). Usare `requirements.txt` nel venv del progetto. Fonte: https://www.nhtsa.gov/nhtsa-datasets-and-apis; tracciato: https://static.nhtsa.gov/odi/ffdd/cmpl/CMPL.txt. Utilizzare lo snapshot originale, non un nuovo download, collocando `COMPLAINTS_RECEIVED_2020-2024.zip` e `CMPL.txt` in `dati/originali/`. Non estrarre lo ZIP.

| Modulo | Funzione |
|---|---|
| `analisi_dataset.py` | EDA, analisi dei filtri e campioni diagnostici |
| `preprocessing.py` | Corpus definitivo e controlli |
| `rappresentazione_testi.py` | Rappresentazioni BoW/TF-IDF e mascheramento |
| `text_classification.py` | Esperimenti, ablazione e classificatore finale |
| `information_extraction.py` | Template Filling basato su regole, pilota e test |
| `grafici_risultati.py` | Visualizzazione e analisi aggregata |

`DOCUMENTAZIONE.md` conserva lo storico delle decisioni e verifiche. La relazione è in `relazione/bozza_tesina.md`; il protocollo di annotazione è in `relazione/istruzioni_annotazione_ie.md`.

## Riproduzione della classificazione

Da terminale PowerShell nella cartella del progetto, con `.venv` attivo:

```powershell
python -m pip install -r requirements.txt
python analisi_dataset.py
python preprocessing.py --audit
python text_classification.py tutto
```

Il dataset deve contenere 17.603 segnalazioni (13.974 sviluppo, 3.629 riservate). Confrontare gli hash del dataset sullo stesso sistema operativo; i terminatori di riga possono differire tra sistemi. Non rigenerare il dataset o modificare le regole soltanto per ricreare i grafici.

- `python text_classification.py esperimenti`: confronto iniziale, griglia e ablazione sul solo sviluppo.
- `python text_classification.py finale`: refit della configurazione congelata e valutazione finale; modalità predefinita.
- `python text_classification.py tutto`: entrambe le fasi; se la selezione differisce da quella storica, lo script si ferma prima del test.
- `python rappresentazione_testi.py`: statistiche BoW/TF-IDF, esecuzione autonoma facoltativa.

Risultati storici sul test: accuracy 0,7104, macro F1 0,6037 (2.578 corrette, 1.051 errate). I risultati possono variare con versioni diverse delle librerie. Il nuovo modello joblib richiede il modulo `rappresentazione_testi.py`; caricare soltanto modelli provenienti da fonti fidate.

## Information Extraction

La versione congelata riconosce velocità, chilometraggio, 13 sintomi e richiami amministrativi. Usa lo stesso CSV finale, senza modificarlo.

```powershell
python information_extraction.py
python information_extraction.py prepara_test
```

Il primo comando estrae informazioni sullo sviluppo, preserva le annotazioni del pilota e valuta le 40 righe solo se tutte verificate. Il secondo prepara il campione stratificato riservato (80 testi, 10 per categoria, seed 42) senza estrazioni, preserva eventuali annotazioni esistenti e verifica il manifest. Conservare il gold definitivo, il manifest e il codice dell'estrattore invariati. Per riprodurre le metriche storiche servono le annotazioni effettivamente utilizzate, non basta il clone del repository.

```powershell
python information_extraction.py valuta_test
```

Eseguire soltanto con gold completo e manifest coerente. Le regole sono state perfezionate sul pilota e non modificate dopo il test finale. Il gold è stato compilato con assistenza AI e revisionato da un unico annotatore umano prima della valutazione. Risultati finali: 56 TP, 8 FP, 64 FN, precision micro 0,8750, recall micro 0,4667, F1 micro 0,6087. Il campione è bilanciato per categoria e non rappresenta la distribuzione naturale; le metriche sono indipendenti dallo sviluppo delle regole IE, non dalla precedente classificazione della partizione riservata.

## Grafici e analisi congiunta

```powershell
python grafici_risultati.py
python grafici_risultati.py --ie
python grafici_risultati.py --congiunta
```

Il primo comando produce sette grafici di EDA/classificazione, leggendo anche lo ZIP originale per i conteggi iniziali. Il secondo produce quattro grafici IE dalle metriche aggregate. Il terzo legge le estrazioni di sviluppo già salvate e i soli metadati del dataset, controlla ID/categorie e copertura e produce `risultati/grafici/ie_sintomi_per_categoria.png`, oltre ai due CSV aggregati `sintomi_per_categoria_conteggi.csv` e `sintomi_per_categoria_percentuali.csv` in `risultati/estrazione/`. Le percentuali sono calcolate entro categoria NHTSA registrata (non predetta); un documento può avere più sintomi. Le frequenze riconosciute automaticamente non sono stime della prevalenza dei guasti. Nessuno di questi comandi addestra un modello o riesegue l'estrattore; l'analisi congiunta non modifica il manifest o le metriche.

## Conservazione e Git

- Mantenere in locale `dati/` (originali, corpus, campioni, gold, manifest, estrazioni, errori individuali, modello), `.venv/`, cache e credenziali. Conservare una copia esterna sicura dei gold e del manifest: non sono ricostruibili automaticamente nella forma annotata.
- Conservare nel repository codice, documentazione, requisiti, grafici e risultati aggregati controllati. `riepilogo_ie_finale.json` contiene impronte e parametri, non testi o ID in chiaro.
- Verificare che `.gitignore` escluda `/dati/`, `/.venv/`, cache e credenziali, che non vi siano dati già tracciati, e controllare il contenuto dei termini lessicali prima della pubblicazione. Non pubblicare termini potenzialmente identificativi o descrizioni individuali.
- Conservare gli script storici e i log di verifica intermedi nel backup esterno, senza cancellare i risultati riproducibili o i riferimenti di annotazione. Non alterare `information_extraction.py` dopo il congelamento; il manifest ne verifica l'hash.
- Verificare lo staging dell'intero repository prima del commit: gli altri progetti devono rimanere esclusi.


### Revisione dei commenti

I cinque moduli non congelati sono stati revisionati per migliorare la leggibilità, senza cambiare la logica. Il file `information_extraction.py` resta identico alla versione della valutazione finale: il manifest controlla anche commenti e terminatori di riga. La versione 32 di `DOCUMENTAZIONE.md` descrive i blocchi di questo modulo e le verifiche di equivalenza.

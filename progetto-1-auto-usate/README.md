# Used Car Market Analysis

Progetto 1 – Data Science. Studio del mercato delle auto usate mediante regressione, clustering e analisi di serie temporali.

- `TESINA.md`: relazione accademica, risultati e interpretazione dei grafici.
- `DOCUMENTAZIONE.md`: corrispondenza tra codice e relazione, metodologie, verifica e riproducibilità.
- `risultati/`: tabelle e grafici essenziali della relazione.

## Avvio

Usare Python 3.12.10 e le versioni delle librerie specificate in `requirements.txt`. Inserire in `dati/` l'archivio Vehicle Sales Data (`archive.zip`, contenente `car_prices.csv`) e il CSV FRED `CUUR0000SETA02.csv` dello snapshot fino a ottobre 2026. Non sostituire i dati con una versione aggiornata se si vogliono riprodurre i risultati.

Da PowerShell, nella cartella del progetto, creare l'ambiente soltanto se non esiste:

```powershell
python -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r requirements.txt
```

## Ordine di esecuzione

Preparazione e analisi esplorativa:

```powershell
& $py .\verifiche\verifica_dati.py
& $py .\preparazione\prepara_vendite.py
& $py .\verifiche\verifica_vin.py
& $py .\analisi\analisi_prezzi.py
& $py .\analisi\analisi_anno.py
& $py .\analisi\analisi_odometer.py
& $py .\analisi\analisi_condition.py
& $py .\analisi\analisi_marche.py
& $py .\analisi\analisi_carrozzerie.py
& $py .\analisi\analisi_correlazioni.py
```

Regressione: scegliere **una sola** modalità. La prima verifica i risultati con il backup integrale locale, senza nuovi fit di regressione. La seconda riproduce le valutazioni a partire dai dati, con 90 fit di cross-validation e 10 fit definitivi; non ripete gli esperimenti storici di tuning.

```powershell
# Verifica dei risultati storici (richiede il proprio backup integrale).
& $py .\modelli\regressione.py --riusa-storico 'D:\backup-progetto1-integrale-20261205'
# Alternativa indipendente dal backup: riproduzione con addestramenti.
# & $py .\modelli\regressione.py --riproduci
```

Clustering e serie temporali:

```powershell
& $py .\modelli\clustering_kmeans.py
& $py .\modelli\clustering_dbscan.py
& $py .\modelli\clustering_conclusioni.py
& $py .\serie_temporale\analisi_fred.py
& $py .\serie_temporale\diagnostica_fred.py
& $py .\serie_temporale\modelli_fred.py
& $py .\serie_temporale\forecasting_fred.py
```

I moduli di supporto sono importati dagli script principali, non sono ulteriori esperimenti. Le configurazioni e le trasformazioni finali sono fissate prima del confronto conclusivo; la ricerca storica dei parametri è conservata nel branch `progetto1-versione-integrale` (commit `224faad`). I risultati inclusi derivano dagli esperimenti originali; consultare la documentazione per distinguere verifica, riproduzione e limiti metodologici. Dati, ambiente virtuale e cache rimangono in locale.

## Relazione del progetto

- [Tesina in formato PDF](relazione/Tesina_Progetto1.pdf)
- [Tesina in formato Word](relazione/Tesina_Progetto1.docx)

# Football Transfer Network Analysis

Progetto 2 del corso di Data Science – Social Network Analysis (UNIVPM).

## Obiettivo
Analizzare la rete dei trasferimenti calcistici, rappresentando le società come nodi e i trasferimenti come archi orientati aggregati, pesati per frequenza.

## Dati
Il file richiesto è `dati/football_transfers_data.csv`. Link di acquisizione indicato durante la selezione: https://doi.org/10.5281/zenodo.17921143 (metadati e licenza da verificare). Il CSV originale non è versionato. La copia locale verificata misura 60.222.838 byte.

## Ambiente
Windows, PowerShell, Python 3.12.10, NetworkX 3.7, Pandas 3.1.2, Matplotlib 3.11.2, SciPy 1.18.1. Le dipendenze complete sono in `requirements.txt`.

Dalla cartella del progetto:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

L'attivazione è facoltativa; per attivare in PowerShell, se necessario, usare `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process` e poi `.\.venv\Scripts\Activate.ps1`.

## Struttura
- `dati/`: dataset originale e dati preparati.
- `preparazione/`: verifica e preprocessing.
- `rete/`: costruzione del grafo.
- `analisi/`: metriche e visualizzazioni.
- `risultati/`: tabelle e grafici essenziali.
- `DOCUMENTAZIONE.md`: dettagli tecnici.
- `TESINA.md`: relazione accademica in sviluppo.

## Esecuzione e risultati
Configurazione iniziale verificata il 6 dicembre 2026. Non sono ancora disponibili script di analisi o risultati riprodotti. L'ordine di esecuzione sarà aggiornato dopo la verifica di ogni fase.

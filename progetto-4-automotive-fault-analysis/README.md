# Progetto 4 – Automotive Fault Analysis

Progetto universitario Data Science: classificazione multiclasse e Information Extraction sulle segnalazioni NHTSA 2020–2024. Stato: audit iniziale.

## Dati e avvio

Fonte: https://www.nhtsa.gov/nhtsa-datasets-and-apis (sezione Complaints); tracciato ufficiale: https://static.nhtsa.gov/odi/ffdd/cmpl/CMPL.txt. Usare lo snapshot fornito al gruppo: l'archivio pubblico può essere aggiornato. Vedere DOCUMENTAZIONE.md per SHA-256 e conteggi di riferimento.

1. Creare `dati/originali/` e copiarvi `CMPL.txt` e `COMPLAINTS_RECEIVED_2020-2024.zip` (rinominare la copia se il nome termina in `(1).zip`). Non estrarre lo ZIP.
2. Dal terminale nella cartella del progetto, con l'interprete Python dedicato al progetto 4 attivo, eseguire:

```powershell
python -m pip install -r requirements.txt
python 01_analisi_dataset.py
```

Lo script legge lo ZIP, verifica il tracciato, stampa statistiche e simula i filtri strutturali. Non salva un corpus filtrato. Non caricare i dati su GitHub. Istruzioni per il corpus finale da completare nelle fasi successive.

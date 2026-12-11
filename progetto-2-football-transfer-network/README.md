# Football Transfer Network Analysis

Progetto 2 del corso di Data Science – Social Network Analysis (UNIVPM).

## Obiettivo
Analizzare la rete dei trasferimenti calcistici, rappresentando le società come nodi e i trasferimenti come archi orientati aggregati, pesati per frequenza.

## Dati
Il file richiesto è `dati/football_transfers_data.csv`. Link di acquisizione indicato durante la selezione: https://doi.org/10.5281/zenodo.17921143 (licenza CC BY 4.0 dichiarata nel README dell’autore). Il CSV originale non è versionato. La copia locale verificata misura 60.222.838 byte.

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
- `TESINA.md`: sorgente della relazione accademica.
- `stile_grafici.py`: configurazione condivisa delle 18 figure.
- `relazione/`: relazione definitiva in formato Word e PDF.

## Esecuzione e risultati
Dalla cartella del progetto, dopo aver collocato il CSV originale in `dati/`:

```powershell
.\.venv\Scripts\python.exe .\preparazione\verifica_dataset.py
.\.venv\Scripts\python.exe .\preparazione\prepara_dataset.py
.\.venv\Scripts\python.exe .\rete\costruisci_grafo.py
.\.venv\Scripts\python.exe .\analisi\analizza_struttura.py
.\.venv\Scripts\python.exe .\analisi\analizza_centralita.py
.\.venv\Scripts\python.exe .\analisi\analizza_comunita.py
.\.venv\Scripts\python.exe .\analisi\analizza_ego.py
.\.venv\Scripts\python.exe .\analisi\analizza_scenari.py
```

Il primo script genera `risultati/verifica_dataset.txt`; il secondo genera `dati/trasferimenti_puliti.csv`, `dati/club.csv` e due grafici in `risultati/`. I CSV derivati sono rigenerabili e restano esclusi dal versionamento.

Risultati verificati il 6 dicembre 2026: 141.538 record originali, 141.537 validi, 1.531 ID di club e 70.069 coppie orientate distinte dopo l'esclusione di un autoarco. Il grafo definitivo è stato costruito e verificato: 1 WCC, 38 SCC, pesi da 1 a 102, nessun autoarco. Lo script salva `rete/rete_trasferimenti.graphml` (rigenerabile, escluso da Git) e `risultati/verifica_grafo.txt`. L’analisi strutturale produce `risultati/analisi_strutturale.txt`, `metriche_strutturali_club.csv` e tre PNG (`distribuzione_gradi`, `distribuzione_pesi`, `componenti_forti`). Risultati: densità 0,02991295, maggiore SCC di 1.494 nodi, distanza media orientata 2,567993, diametro 6, reciprocità 0,626154 e clustering orientato medio 0,359267.

L’analisi delle centralità genera `risultati/centralita_club.csv`, `risultati/correlazioni_centralita.csv`, `risultati/analisi_centralita.txt` e tre figure (`closeness.png`, `centralita_avanzate.png`, `correlazioni_centralita.png`). Udinese prima per grado, closeness e betweenness; Genoa primo per PageRank pesato e Chelsea primo per eigenvector non pesata sulla maggiore SCC.

L'analisi delle strutture e comunità genera `analisi_comunita.txt`, `strutture_club.csv`, `sintesi_comunita.csv` e quattro figure in `risultati/`. Risultati: 14 comunità, modularità 0,62992280, core massimo 55, maggiore clique osservata 29 (ricerca parziale), 71,93% dei trasferimenti interni alle comunità. Le ego network di Juventus, Real Madrid e Manchester City producono `analisi_ego.txt` e tre figure (`ego_506.png`, `ego_418.png`, `ego_281.png`). Il confronto quinquennale e la sensibilità ai prestiti producono `analisi_scenari.txt`, `confronto_temporale.png`, `pagerank_temporale.png` e `confronto_prestiti.png`. La reciprocità scende dal 62,62% al 38,10% escludendo i prestiti identificati. La pipeline originaria è stata verificata in ambiente separato; durante la revisione grafica tutte le sei elaborazioni interessate sono state rieseguite in cartelle temporanee. I CSV e i report conservati sono invariati (SHA-256); la ricerca parziale delle clique può restituire gruppi differenti e non certifica il massimo globale. La verifica integrale della versione revisionata è un controllo conclusivo distinto.

## Fonte e attribuzione
Tiago Cumetti, *Football Transfers Dataset (2005–2024)*, Zenodo, DOI: https://doi.org/10.5281/zenodo.17921143. Documentazione dell’autore: https://github.com/TiagoCumetti/football_transfers_dataset (consultata il 6 dicembre 2026). Il README dichiara licenza CC BY 4.0, 50 campionati nazionali, 41.734 calciatori e dati raccolti da Transfermarkt. La scheda Zenodo non è stata consultabile direttamente durante questa verifica.
I dati originali e i derivati rigenerabili restano esclusi dal versionamento.

## Relazione del progetto

- [Tesina in formato PDF](relazione/Tesina_Progetto2.pdf)
- [Tesina in formato Word](relazione/Tesina_Progetto2.docx)

La relazione contiene le 18 figure rigenerate e le relative interpretazioni. I grafici usano il modulo condiviso `stile_grafici.py`, senza nuove dipendenze. Non modificare la sequenza di esecuzione, perché alcuni script leggono artefatti prodotti dai precedenti.

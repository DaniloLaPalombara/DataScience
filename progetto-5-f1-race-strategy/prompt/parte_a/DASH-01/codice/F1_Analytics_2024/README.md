# Formula 1 Performance Analytics — Stagione 2024

Applicazione didattica di **analisi esplorativa** per confrontare piloti e scuderie di Formula 1. Usa **Pandas**, **Streamlit** e **Plotly**; non richiede API, account o connessione a Internet dopo l'installazione.

## Struttura

```text
F1_Analytics_2024/
├── app.py                 # Interfaccia Streamlit, filtri e grafici Plotly
├── analisi.py             # Caricamento, join, controlli e aggregazioni Pandas
├── verifica_progetto.py   # Controlli ripetibili sulla correttezza dei risultati
├── requirements.txt       # Dipendenze Python
├── README.md              # Guida e note metodologiche
├── .streamlit/
│   └── config.toml        # Tema scuro rosso F1
└── dati/
    ├── gare.csv           # 24 GP con round e data
    ├── piloti.csv         # 24 piloti
    ├── risultati.csv      # 599 righe: 479 GP, 120 Sprint
    └── scuderie.csv       # 10 scuderie
```

## Requisiti

- Python 3.10+ (consigliato Python 3.12)
- Terminale (ad esempio in VS Code)

## Avvio in Windows / VS Code

Aprire **la cartella `F1_Analytics_2024`** in VS Code. Nel terminale PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python verifica_progetto.py
python -m streamlit run app.py
```

Se Python 3.12 non e' installato ma esiste un'altra versione compatibile, sostituire `py -3.12` con `python`.

Se PowerShell impedisce l'attivazione, evitare di modificare le policy ed eseguire direttamente:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe verifica_progetto.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Streamlit mostra nel terminale un indirizzo locale, generalmente **http://localhost:8501**. Per interrompere l'app, premere **Ctrl+C** nel terminale.

## Dashboard 1: piloti

- Classifica piloti e punti nel periodo selezionato
- Vittorie, podi e ritiri (solo Gran Premi)
- Istogramma punti per pilota
- Linee dei punti cumulati per round
- Confronto vittorie/podi e distribuzione dei piazzamenti
- Dettaglio gara per gara del pilota scelto

## Dashboard 2: scuderie

- Classifica costruttori con punti, vittorie, podi e ritiri
- Confronto dei punti per team
- Andamento cronologico dei punti cumulati
- Confronto dei punti fra compagni di squadra (anche piloti sostituti)

## Criteri di calcolo

1. Il filtro laterale restringe **entrambe** le dashboard allo stesso intervallo di round (inclusi).
2. **Punti** = somma della colonna `points` dei risultati GP e SPRINT. I valori vuoti contribuiscono 0 alle somme, ma non vengono sovrascritti nel CSV originale.
3. **Vittoria** = GP con `positionNumber == 1`; **podio** = GP con `positionNumber` in {1, 2, 3}; **DNF** = GP con `positionText == 'DNF'`.
4. **Distribuzione dei piazzamenti**: considera soltanto i GP con posizione numerica valida; esclude i DNF/DNS/DSQ senza posizione.
5. **Punti cumulati**: progressiva dei punti ottenuti nei round *selezionati*, quindi riparte da zero se il filtro inizia dopo il round 1.
6. **Campionato**: le classifiche sono ricostruite dai CSV, non vengono interrogate fonti esterne né ricalcolati eventuali punti ufficiali mancanti.
7. Con classifica piloti e costruttori si intendono **classifiche per punti registrati nei file** (non si applicano tutti i criteri regolamentari di spareggio FIA).

## Verifica dati e limitazioni

I quattro file contengono 24 gare, 24 piloti, 10 team e 599 risultati (GP + Sprint). Tutti i riferimenti tra file sono risolti. La tabella risultati include valori mancanti in `points`, `positionNumber`, `gridPositionNumber`, ecc.; sono trattati secondo il tipo di misura, senza inventare piazzamenti.

Il progetto fa **analisi descrittiva/esplorativa**: non include classificazione, regressione, clustering o previsioni temporali. Se dovesse essere usato come tesina universitaria che richiede anche task di machine learning, questi andrebbero sviluppati separatamente.

## Pipeline di analisi

1. Importazione CSV con `pd.read_csv`.
2. Verifica delle chiavi e unione mediante `merge`.
3. Conversione delle date e dei campi numerici.
4. Selezione dei round e creazione delle metriche mediante `groupby` e `agg`.
5. Visualizzazione tramite Streamlit e grafici Plotly.

Il codice contiene commenti per facilitare la discussione durante la presentazione.

## **Formula 1 Performance Analytics — Stagione 2024**

Ho analizzato i quattro CSV allegati. I dati sono adatti a realizzare un'applicazione di analisi esplorativa delle prestazioni, con due dashboard dedicate rispettivamente ai piloti e alle scuderie.

Gran Premi

# **24**

Piloti

# **24**

Scuderie

# **10**

Il dataset `risultati.csv` contiene **599 risultati**, suddivisi in 479 risultati di Gran Premio e 120 di Sprint, distribuiti su 6 weekend Sprint.

Ho verificato anche le relazioni tra i file: tutti gli identificativi di piloti, scuderie e gare presenti nei risultati hanno una corrispondenza nelle rispettive tabelle.

L'applicazione distinguerà i punti dei Gran Premi da quelli delle Sprint, evitando di confondere le vittorie nelle due tipologie di gara. Inoltre, gestirà correttamente i valori mancanti e i risultati DNF, DNS e DSQ.

## **Progetto Python completo**

**Formula1_Analytics_2024.zip**

Codice Python, 4 CSV originali, tema grafico, guida all'installazione e script di verifica.

Scarica il progetto completo⁠

L'applicazione è organizzata in due dashboard.

**Dashboard piloti**

Classifica, punti, vittorie, podi, ritiri e distribuzione dei piazzamenti, con confronto tra piloti e andamento cumulato durante la stagione.

**Dashboard scuderie**

Classifica costruttori, confronto dei punti, evoluzione del campionato e analisi dei contributi dei compagni di squadra.

## **Come avviare l'applicazione**

Estrai lo ZIP, apri la cartella `F1_Analytics_2024` in VS Code e usa il terminale PowerShell.

**1. Crea e attiva l'ambiente virtuale**

```
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**2. Installa le librerie**

```
python -m pip install -r requirements.txt
```

**3. Verifica i dati**

```
python verifica_progetto.py
```

**4. Avvia la dashboard**

```
python -m streamlit run app.py
```

L'applicazione sarà normalmente accessibile all'indirizzo `http://localhost:8501`.

## **Struttura dei file**

| File                     | Funzione                              |
| ------------------------ | ------------------------------------- |
| `app.py`                 | Dashboard Streamlit e grafici Plotly  |
| `analisi.py`             | Elaborazione e statistiche con Pandas |
| `verifica_progetto.py`   | Controlli automatici dei dati         |
| `requirements.txt`       | Librerie necessarie                   |
| `README.md`              | Istruzioni e metodologia              |
| `dati/`                  | I quattro CSV originali               |
| `.streamlit/config.toml` | Tema scuro con accenti rossi          |

## **Verifiche effettuate**

Ho eseguito lo script di controllo sui dati reali: sono stati verificati i collegamenti tra le tabelle, le aggregazioni, il filtro per round e la coerenza dei punti tra piloti e scuderie.

I risultati riproducono, tra gli altri, i 437 punti di Max Verstappen e i 666 punti della McLaren.

**Nota sui test:** il codice Python è stato compilato e i calcoli sono stati verificati. Non ho potuto eseguire un test visivo dell'interfaccia perché Streamlit non è installato nell'ambiente di verifica.

Per il progetto universitario, questa versione costituisce una buona base di _Exploratory Data Analysis_. Non include ancora modelli di machine learning o forecasting: se deve soddisfare anche quei requisiti della prima tesina del corso, saranno necessarie ulteriori analisi.

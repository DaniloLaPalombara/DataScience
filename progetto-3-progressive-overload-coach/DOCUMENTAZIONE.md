# Progetto 3 – Progressive Overload Coach

## 1 dicembre 2026 – Configurazione e sviluppo del backend

### 1. Analisi del dataset

Abbiamo analizzato il CSV contenente lo storico degli allenamenti esportato da Elevate.

| Caratteristica | Risultato |
|---|---:|
| Serie di allenamento | 1.170 |
| Colonne | 10 |
| Utenti | 1 |
| Giornate di allenamento | 117 |
| Esercizi distinti | 68 |
| Periodo | 30/03/2026 – 23/11/2026 |
| Duplicati | 0 |
| Carichi mancanti | 51 |
| Righe cardio con unità non chiare | 11 |
| Serie con zero ripetizioni | 6 |

Abbiamo conservato il CSV originale senza modificarlo, inserendolo nella cartella `dati/privati/`, esclusa da GitHub.

### 2. Configurazione dell'ambiente

Abbiamo installato e configurato:

- Python 3.10.11;
- Rasa 3.6.21;
- Rasa SDK 3.6.2;
- Git 2.56.1;
- Ambiente virtuale `.venv`.

Abbiamo clonato il repository condiviso e creato la cartella `progetto-3-progressive-overload-coach`.

**Comandi principali:**

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install "rasa==3.6.21"
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m rasa init
```

Abbiamo inizializzato Rasa, addestrato il modello dimostrativo e verificato il corretto funzionamento attraverso una prima conversazione.

Abbiamo inoltre configurato `requirements.txt` e `.gitignore`.

### 3. Sviluppo del backend

Abbiamo creato il file `database.py`, utilizzando SQLite e le librerie standard di Python.

Sono state create due tabelle:

- `workouts`: registrazioni degli allenamenti;
- `goals`: obiettivi personali.

Abbiamo importato il CSV nel database `allenamenti.db` e implementato progressivamente le seguenti funzioni:

| Funzione | Operazione |
|---|---|
| `create_database()` | Creazione delle tabelle |
| `import_workouts()` | Importazione senza duplicati |
| `verify_database()` | Verifica dei dati importati |
| `get_exercises()` | Recupero degli esercizi |
| `get_history()` | Consultazione dello storico |
| `get_last_workout()` | Recupero dell'ultimo allenamento |
| `get_personal_record()` | Ricerca dei record personali |
| `get_progress()` | Calcolo degli indicatori giornalieri |
| `calculate_variation()` | Calcolo delle variazioni |
| `compare_progress()` | Confronto delle prestazioni |
| `save_workout()` | Registrazione di nuovi allenamenti |
| `save_goal()` | Registrazione degli obiettivi |
| `get_goal()` | Monitoraggio degli obiettivi |
| `suggest_weight()` | Suggerimento dei carichi |

Abbiamo aggiunto alcune funzioni di formattazione per rendere leggibili i risultati durante i test da terminale.

### 4. Problemi riscontrati

- **Incompatibilità con Python 3.12:** risolta installando Python 3.10.
- **Blocco di `rasa.exe`:** risolto utilizzando `python -m rasa`, senza modificare le protezioni di Windows.
- **Avviso SQLAlchemy:** non bloccante, nessuna modifica effettuata.
- **Denominazioni degli esercizi:** utilizzati i nomi esatti presenti nel database. I sinonimi verranno gestiti successivamente.
- **Record personali:** modificata la funzione per distinguere i record con carico da quelli senza carico riportato.
- **Dati mancanti e anomalie:** gestiti durante le interrogazioni e i calcoli.

### 5. Test effettuati

Abbiamo verificato manualmente ogni funzionalità tramite PowerShell. Per le operazioni di scrittura abbiamo utilizzato copie temporanee del database, evitando di alterare lo storico originale.

Abbiamo verificato anche la sintassi del file:

```powershell
.\.venv\Scripts\python.exe -m py_compile database.py
```

Il controllo è stato superato senza errori.

### 6. Stato del lavoro

**Completato:**

- Analisi del dataset.
- Configurazione dell'ambiente.
- Inizializzazione di Rasa.
- Implementazione del backend SQLite.
- Test manuali delle funzionalità.

**Prossime attività:**

- Creazione del dataset conversazionale.
- Definizione di intent, entità, slot, form, stories e rules.
- Sviluppo delle custom actions.
- Integrazione, addestramento e valutazione del chatbot.

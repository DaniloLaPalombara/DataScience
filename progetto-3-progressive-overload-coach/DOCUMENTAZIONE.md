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

## Giorno 2 – 02/12/2026

### Attività svolte

- Sincronizzazione del repository GitHub.
- Definizione degli intent, delle entità e degli slot.
- Configurazione della pipeline NLU di Rasa.
- Creazione del dataset di addestramento in lingua italiana.
- Implementazione della normalizzazione degli esercizi e della
  gestione delle denominazioni ambigue.
- Configurazione iniziale di domain.yml, rules.yml e stories.yml.
- Validazione dei dati di addestramento.

### Addestramento dei modelli NLU

Sono state sviluppate quattro versioni del modello:

- V1: addestramento iniziale e individuazione degli errori
  nel riconoscimento delle entità numeriche.
- V2: aggiunta di 60 esempi di addestramento.
  L'intervento non ha risolto gli errori numerici osservati.
- V3: introduzione delle espressioni regolari per distinguere
  peso, serie, ripetizioni e numero di sessioni.
- V4: personalizzazione del tokenizer, estensione delle
  espressioni regolari e aggiunta di 28 esempi per le
  notazioni abbreviate.

### Risultati

- V2: 3 entità numeriche corrette su 9 nei tre test comuni.
- V3: 9 entità numeriche corrette su 9 negli stessi test.
- V4: superamento dei quattro test sulle notazioni abbreviate
  e degli otto test di regressione.

Il modello V4 è stato selezionato come riferimento per
le successive fasi di sviluppo.

I risultati riguardano test preliminari di sviluppo.
La valutazione su un dataset indipendente verrà effettuata
successivamente.

## Giorno 4 – 07/12/2026

### Attività svolte

- Analisi delle criticità nella gestione delle interruzioni durante i form.
- Individuazione degli errori di classificazione tra gli intent `log_workout` e `set_goal`.
- Ampliamento del dataset NLU con 30 nuovi esempi di addestramento.
- Addestramento e confronto delle versioni del modello.
- Protezione delle mappature degli slot durante la compilazione dei form.
- Introduzione delle regole di interruzione e ripresa dei form.
- Implementazione del fallback progressivo su tre livelli attraverso la custom action `ActionHandleFallback`.
- Gestione degli intent isolati in assenza di operazioni attive.
- Ampliamento delle stories conversazionali da 3 a 8.
- Introduzione dei pulsanti interattivi per il menu principale, l'assistenza, le conferme e la selezione degli esercizi ambigui.

### File modificati

- `data/nlu.yml`
- `domain.yml`
- `data/rules.yml`
- `data/stories.yml`
- `actions/actions.py`

### Risultati dei test

| Test | Risultato |
|---|---|
| Classificazione NLU prima della correzione | 8/10 |
| Classificazione NLU dopo la correzione | 10/10 |
| Classificazione di nuove formulazioni | 7/8 |
| Protezione e ripresa dei form | 6/6 |
| Fallback progressivo controllato | 6/6 |
| Stories conversazionali | 5/5 |
| Pulsanti interattivi | 7/7 |

I risultati si riferiscono ai test effettuati durante lo sviluppo e non costituiscono una valutazione indipendente del modello.

### Stato del progetto

Versione attuale: `coach_v13`.

Tutte le modifiche funzionali previste per la quarta giornata sono state implementate e sottoposte a test mirati.

### Criticità riscontrate

- Alcuni messaggi incomprensibili vengono ancora classificati erroneamente come intent validi.
- L'interazione con i pulsanti attraverso il terminale risulta poco intuitiva.
- La visualizzazione e il comportamento dei pulsanti su Telegram devono ancora essere verificati.

### Attività rimandate alla quinta giornata

- Test di regressione complessivi.
- Verifica dell'integrità dei database.
- Integrazione con Telegram.
- Valutazione e miglioramento dell'interfaccia conversazionale.
- Verifica della sicurezza dell'accesso e delle conferme tramite pulsanti.

## Giorno 5 – 09/12/2026

### Attività svolte

- Sincronizzazione del repository GitHub.
- Esecuzione dei test di regressione delle otto funzionalità principali del modello V13.
- Verifica dell'integrità dei database SQLite e della protezione dei dati privati.
- Creazione del bot Telegram Progressive Overload Coach tramite BotFather.
- Implementazione del connettore Telegram personalizzato.
- Introduzione dell'autenticazione del webhook mediante codice segreto.
- Implementazione del controllo degli utenti autorizzati.
- Configurazione del tunnel HTTPS mediante ngrok.
- Collegamento del modello V13 a Telegram.
- Miglioramento della disposizione dei pulsanti sui dispositivi mobili.
- Introduzione del controllo delle conferme scadute e dei pulsanti già utilizzati.
- Esecuzione dei test funzionali e di sicurezza attraverso Telegram.

### File creati e modificati

- `telegram_channel.py`: nuovo connettore Telegram personalizzato.
- `credentials.yml`: configurazione locale del canale Telegram, esclusa dal repository.

### Risultati dei test

| Test | Risultato |
|---|---|
| Regressione V13 | 8/8 |
| Sicurezza del connettore | 7/7 |
| Sicurezza delle conferme | 6/6 |
| Funzionalità su Telegram | 11/11 |
| Accesso da account non autorizzato | 1/1 |
| Totale | 33/33 |

### Verifica dei database

| Indicatore | Database originale | Database di test |
|---|---|---|
| Serie registrate | 1170 | 1182 |
| Obiettivi | 0 | 9 |
| Integrità | OK | OK |

### Stato del progetto

Versione attuale: `coach_v13`.

Il chatbot è funzionante sia attraverso il terminale sia attraverso Telegram. Tutte le otto funzionalità principali sono state verificate.

### Limiti riscontrati

- La formattazione dei messaggi può essere ulteriormente migliorata.
- Il funzionamento tramite Telegram dipende dalla disponibilità dei server locali e del tunnel ngrok.
- La gestione delle conferme utilizza una memoria temporanea.
- I controlli di sicurezza effettuati riguardano gli scenari di test previsti e non costituiscono una verifica esaustiva.

### Attività successive

- Implementazione dei test automatici.
- Costruzione di un dataset di valutazione NLU indipendente.
- Valutazione quantitativa del riconoscimento degli intent e delle entità.
- Analisi degli errori e confronto delle prestazioni.
- Preparazione dei risultati per la tesina.

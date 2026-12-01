# Progetto 3 – Progressive Overload Coach

## 1 dicembre 2026 – Progettazione e configurazione

### 1. Obiettivo del progetto

Realizzare un chatbot Rasa per registrare allenamenti, consultare lo storico, monitorare i progressi, cercare record personali, gestire obiettivi e suggerire carichi. Il professore ha approvato il progetto richiedendo diversi intent e gli altri componenti di Rasa.

Abbiamo consultato la consegna, le slide della Parte 15 (I chatbot, in particolare la sezione su Rasa) e gli esempi di tesina. A differenza di FitBot, il nostro chatbot si concentrerà sulle prestazioni registrate, non sulla generazione di schede o diete.

### 2. Analisi dei dati

Abbiamo esaminato il CSV `elevate_workout_history(1).csv`:

| Caratteristica | Risultato |
|---|---:|
| Righe (singole serie) | 1.170 |
| Colonne | 10 |
| Utenti | 1 |
| Giornate di allenamento | 117 |
| Esercizi distinti | 68 |
| Periodo | 30/03/2026 – 23/11/2026 |
| Righe duplicate | 0 |
| Carichi mancanti | 51 |
| Righe cardio con unità non chiare | 11 |
| Serie con zero ripetizioni | 6 |

Ogni riga rappresenta una serie e contiene, tra gli altri campi, data, esercizio, numero della serie, peso e ripetizioni. Non abbiamo modificato il CSV. Abbiamo proposto di conservarlo in locale e importarlo successivamente in SQLite, senza sostituire i carichi mancanti con zero.

Lo storico servirà alle azioni del chatbot; il dataset conversazionale per addestrare Rasa sarà creato separatamente.

### 3. Ambiente di sviluppo configurato

| Strumento | Versione |
|---|---|
| Python | 3.10.11 |
| Rasa Open Source | 3.6.21 |
| Rasa SDK | 3.6.2 |
| Git | 2.56.1.windows.1 |
| Editor / terminale | VS Code / PowerShell esterno |

Abbiamo installato Python 3.10 perché Rasa 3.6 non supporta Python 3.12, mantenendo le altre versioni. Abbiamo installato Git, clonato il repository condiviso e creato la cartella `progetto-3-progressive-overload-coach` con un ambiente virtuale `.venv` dedicato.

Repository: https://github.com/DaniloLaPalombara/DataScience

Comandi principali utilizzati nella cartella del progetto:

```powershell
# Crea l'ambiente virtuale e installa Rasa
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install "rasa==3.6.21"

# Verifica dipendenze e versione
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m rasa --version

# Inizializza il chatbot dimostrativo (già eseguito)
.\.venv\Scripts\python.exe -m rasa init
```

Il controllo delle dipendenze ha restituito `No broken requirements found.`. Windows ha bloccato `rasa.exe` tramite un criterio di controllo delle applicazioni; l'avvio con `python -m rasa` ha funzionato senza modificare le protezioni, da utilizzare se consentito dalle politiche del PC. La causa specifica del blocco non è stata accertata. È comparso anche un avviso non bloccante relativo a SQLAlchemy 2.0; non abbiamo modificato la dipendenza.

### 4. Primo chatbot funzionante

Rasa ha generato i file iniziali e addestrato il modello dimostrativo. Abbiamo verificato la presenza dei seguenti file:

| File | Funzione |
|---|---|
| `config.yml` | Configura NLU e politiche di dialogo |
| `domain.yml` | Definisce intent, entità, slot, risposte, form e azioni |
| `data/nlu.yml` | Contiene le frasi di addestramento NLU |
| `data/stories.yml` | Contiene esempi di percorsi conversazionali |
| `data/rules.yml` | Definisce regole di dialogo |
| `actions/actions.py` | Contiene le azioni personalizzate Python |
| `endpoints.yml`, `credentials.yml` | Configurano servizi e canali |
| `tests/test_stories.yml` | Contiene test conversazionali |
| `models/` | Contiene i modelli addestrati |

Primo test effettivamente eseguito:

```text
Utente: hello
Bot: Hey! How are you?
```

Il test conferma che il chatbot dimostrativo si avvia e risponde, non che il coach sia già implementato o valutato. Non abbiamo ancora analizzato nel dettaglio la configurazione generata.

### 5. Git e prossima attività

Abbiamo creato e verificato il `.gitignore`: ambiente virtuale, cache, modelli, storico personale, database locali e credenziali sono esclusi. Il salvataggio di `requirements.txt`, le ulteriori esclusioni per i risultati locali e il primo commit/push sono ancora da confermare.

Prossimo passo: creare il database SQLite e importare lo storico, poi progettare il dataset conversazionale e le funzionalità del coach.

Per l'orale, oggi è importante capire la differenza tra dati degli allenamenti e dati NLU, perché usiamo un ambiente virtuale, il ruolo dei file Rasa e perché il primo test non costituisce una valutazione completa.

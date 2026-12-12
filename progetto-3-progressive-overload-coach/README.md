# Progressive Overload Coach — V14

Progetto 3 di Data Science, Università Politecnica delle Marche — A.A. 2026/2027.

Chatbot in lingua italiana per registrare allenamenti, consultare storico e record, analizzare progressi, impostare e monitorare obiettivi e ricevere suggerimenti euristici sul carico. La registrazione permette anche di aggiungere nuovi esercizi. Il progetto usa Rasa, Python e SQLite.

## Avvio locale (Windows, PowerShell)

La modalità da terminale consente di provare le funzionalità applicative senza Telegram, BotFather o ngrok. Non riproduce l'interfaccia grafica e i controlli specifici di Telegram. Tutti i comandi vanno eseguiti dalla cartella principale del progetto (quella che contiene `database.py` e `config.yml`).

### 1. Ambiente virtuale

Requisito: Python 3.10 (versione utilizzata nello sviluppo: 3.10.11). Il file `requirements.txt` contiene le versioni dell'ambiente Windows utilizzato per Rasa 3.6.21 e Rasa SDK 3.6.2.

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Non eseguire `rasa init`: il progetto contiene già i file di configurazione e addestramento.

### 2. Dataset e database

Creare la cartella seguente, se non esiste:

```powershell
New-Item -ItemType Directory -Force .\dati\privati
```

Collocare nella cartella `dati/privati/` il CSV dello storico autorizzato per la consegna, con il nome esatto `elevate_workout_history.csv`. Il file deve mantenere le dieci colonne previste dal progetto. Il CSV originale è associato a un identificativo pseudonimo; non è incluso nel pacchetto sorgente privo di dati personali.

Nella **prima finestra PowerShell**, impostare un database dedicato alle dimostrazioni e inizializzarlo:

```powershell
$env:WORKOUT_DB_PATH = Join-Path (Get-Location).Path 'dati\privati\allenamenti_demo.db'
.\.venv\Scripts\python.exe database.py
```

Il programma crea le tabelle `workouts` e `goals`, importa il CSV e stampa un riepilogo. Con una copia dello storico originale e un nuovo database si ottengono 1.170 serie, 117 giornate, 68 esercizi, 51 carichi mancanti e 6 serie con zero ripetizioni. Un database già utilizzato per le prove può contenere registrazioni ulteriori. L'importazione non duplica le serie sulla chiave composta, ma non elimina eventuali dati già salvati.

### 3. Modello Rasa

Se viene fornito il modello già addestrato, collocare `coach_v14.tar.gz` in `models/`. In alternativa generarlo dalla cartella del progetto:

```powershell
.\.venv\Scripts\python.exe -m rasa data validate
.\.venv\Scripts\python.exe -m rasa train --fixed-model-name coach_v14
```

L'addestramento usa `config.yml`, `domain.yml` e i file nella cartella `data/`. Il CSV delle prestazioni è invece interrogato a runtime, non è il dataset di addestramento NLU. Un nuovo addestramento può produrre predizioni non perfettamente identiche a quelle documentate nella relazione.

### 4. Avvio dei due processi

Nella **prima finestra PowerShell** (la stessa in cui è stato configurato il database), avviare l'action server:

```powershell
.\.venv\Scripts\python.exe -m rasa run actions
```

Lasciare la finestra attiva. In una **seconda finestra PowerShell**, dalla stessa cartella del progetto, avviare la conversazione:

```powershell
.\.venv\Scripts\python.exe -m rasa shell --model .\models\coach_v14.tar.gz --endpoints endpoints.yml --connector cmdline
```

L'action server accede al database selezionato e ascolta sulla porta 5055, come indicato in `endpoints.yml`. Non occorrono credenziali Telegram per questa modalità.

### 5. Esempi di interazione

Digitare una richiesta per volta. In caso di informazioni mancanti, rispondere alle domande del chatbot. Per confermare un riepilogo digitare `confermo`; per annullarlo digitare `annulla`.

- `Ciao`
- `Mostrami le ultime 3 giornate di Low Row`
- `Qual è il mio record di trazioni?`
- `Mostrami i progressi di Low Row`
- `Che peso mi consigli per il Face Pull?`
- `Oggi ho fatto 3x10 con 50 kg di Low Row` (confermare solo per registrare nel database dimostrativo).
- `Voglio raggiungere 100 kg per 10 ripetizioni di Low Row`
- `Mostrami gli obiettivi di Low Row`
- `Voglio registrare un allenamento`, quindi `nuovo: Curl concentrato al cavo` (se non già presente), indicare il gruppo muscolare e completare la registrazione. Il nome diventa disponibile nelle consultazioni solo dopo il salvataggio.

Per terminare, premere `Ctrl+C` nelle due finestre. Per ripartire dallo storico iniziale, selezionare un nuovo nome per il database dimostrativo e rieseguire `database.py` prima di avviare l'action server.

## Modalità Telegram

La configurazione del connettore personalizzato e del tunnel HTTPS è illustrata nel capitolo 6 della relazione. Richiede un token del proprio bot, identificativi autorizzati e un segreto del webhook, da configurare localmente; tali valori non sono distribuiti. Per l'uso del bot già esistente durante la presentazione, gli studenti devono avviare i server e autorizzare l'account del docente.

## Repository di lavoro

https://github.com/DaniloLaPalombara/DataScience

Il repository può avere accesso limitato. Il pacchetto sorgente comprende la configurazione e il codice V14 necessari per l'avvio locale; non contiene ambiente virtuale, credenziali, database privati, modello addestrato né il CSV personale.

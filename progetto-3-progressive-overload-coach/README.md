# Progressive Overload Coach

**Progetto 3 – Data Science**

Chatbot in lingua italiana per la registrazione degli allenamenti e il monitoraggio dei progressi, sviluppato con Rasa, Python e SQLite.

La versione finale **V14** comprende il codice sorgente, il dataset originale e il modello già addestrato, mentre i database locali, l'ambiente virtuale e le credenziali Telegram sono esclusi da Git. Per la descrizione del progetto, l'analisi dei dati, le scelte implementative, la configurazione Telegram e i test effettuati, si rimanda alla [tesina in PDF](relazione/Relazione%20progetto%203.pdf).

## Avvio rapido su Windows

La procedura è stata collaudata su un secondo PC mediante clonazione del repository e installazione in un nuovo ambiente virtuale. Non sono necessari Telegram, ngrok, credenziali o un nuovo addestramento.

### 1. Prerequisiti e download

Sono necessari Git, Python 3.10 (versione utilizzata: 3.10.11), PowerShell e una connessione Internet per scaricare il progetto e le dipendenze.

```powershell
git --version
py -3.10 --version
```

Aprire PowerShell nella cartella in cui si desidera scaricare il repository:

```powershell
git clone https://github.com/DaniloLaPalombara/DataScience.git DataScience-Test
cd .\DataScience-Test\progetto-3-progressive-overload-coach
```

Se il repository è già stato scaricato, aprire direttamente la cartella `progetto-3-progressive-overload-coach`.

### 2. Installazione delle dipendenze (solo al primo avvio)

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

L'ultimo comando deve restituire `No broken requirements found.`. Non è necessario attivare manualmente l'ambiente virtuale né eseguire `rasa init` o `rasa train`.

### 3. PowerShell 1 – Database e action server

Dalla cartella del progetto, impostare il percorso del database locale e importare lo storico:

```powershell
$env:WORKOUT_DB_PATH = Join-Path (Get-Location).Path 'dati\privati\allenamenti_demo.db'
.\.venv\Scripts\python.exe database.py
```

Alla prima inizializzazione, il database deve contenere 1.170 serie.

Nella **stessa finestra** avviare l'action server:

```powershell
.\.venv\Scripts\python.exe -m rasa run actions
```

Lasciare la finestra aperta. La porta 5055 deve essere disponibile.

### 4. PowerShell 2 – Avvio del chatbot

Aprire una seconda finestra PowerShell nella stessa cartella del progetto:

```powershell
.\.venv\Scripts\python.exe -m rasa shell --model .\models\coach_v14.tar.gz --endpoints endpoints.yml --connector cmdline
```

Attendere il prompt e digitare `Ciao` per iniziare la conversazione.

## Prova del chatbot

Per una verifica rapida si possono utilizzare le seguenti richieste:

- `Mostrami lo storico di Low Row`
- `Che peso mi consigli per il Face Pull?`
- `Oggi ho fatto 3x10 con 50 kg di Low Row`

Rispondere alle eventuali domande e digitare `confermo` al riepilogo per salvare, oppure `annulla` per interrompere l'operazione. Nel terminale si utilizzano risposte testuali anziché i pulsanti di Telegram.

Gli scenari completi sono illustrati nel capitolo 7 della relazione.

## Chiusura, riavvio e ripristino

- **Chiusura:** premere `Ctrl+C` nella finestra del chatbot e poi in quella dell'action server.
- **Riavvio:** ripetere i passaggi 3 e 4. Le registrazioni e gli obiettivi rimangono nel database locale; il CSV originale non viene modificato.
- **Ripristino dello storico iniziale:** dopo aver chiuso entrambi i processi, ripetere il passaggio 3 utilizzando un nuovo nome di database, ad esempio `allenamenti_demo_2.db`, quindi eseguire il passaggio 4. Il database precedente rimane disponibile.

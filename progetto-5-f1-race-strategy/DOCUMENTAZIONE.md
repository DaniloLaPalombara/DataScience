# Documentazione tecnica – Progetto 5

**Parte A | Aggiornamento del 18/12/2026 | Immagini DASH-IMG-04a/b/c/d.2; software DASH-05c**

Le Specifiche Learn sono state fornite dall’operatore ([testo](prompt/CONSEGNA_GENERATIVE_AI.md)). Le quattro immagini sono l’output principale richiesto; il software descritto di seguito è uno sviluppo complementare già realizzato. Il riferimento tecnico DASH-05c resta valido per il solo software, che non è stato modificato nella revisione delle immagini. Le precedenti versioni Word/PDF sono storiche al 11 dicembre e non includono ancora DASH-IMG.

## Guida alla documentazione

Questa documentazione conserva le decisioni, i requisiti, le procedure tecniche e lo storico delle iterazioni. La [relazione accademica](TESINA_PARTE_A.md) approfondisce le motivazioni e i risultati; il [README](README.md) contiene le istruzioni essenziali di utilizzo. Il [registro dei prompt](prompt/REGISTRO_PROMPT_A.md) documenta le singole richieste e le relative valutazioni. Le sezioni storiche descrivono lo stato raggiunto nella fase indicata: previsioni, politiche di esclusione e versioni allora definitive non rappresentano necessariamente lo stato corrente.

## Riferimento tecnico corrente

La versione DASH-05c è stata integrata nel worktree `D:/DataScience-revisione-progetto5` sul branch `progetto5-sviluppo`, partendo dal commit `8d5ccad`. La modifica applicativa riguarda soltanto `confronti()` in `parte_a_dashboard/dashboard_piloti.py`. Il sistema rimane un modello relazionale realizzato tramite CSV e join Pandas, non un DBMS SQL; non richiede servizi generativi a runtime. Le responsabilità della Persona B e la relazione comune `TESINA.md` sono preservate.

### Requisiti operativi

Il sistema deve presentare due dashboard della stagione 2024, consentire selezioni per intervallo di round e sessioni, mostrare profili e confronti, conservare i valori mancanti non imputabili e attribuire i punti alla scuderia effettivamente rappresentata nella sessione. Il caricamento controlla chiavi e tipi, utilizza join molti-a-uno e verifica la conservazione del numero di risultati. Le immagini locali sono facoltative per il funzionamento, con segnaposto in caso di assenza. La separazione fra logica analitica e presentazione permette di intervenire sul layout senza alterare gli aggregati.

### Indicatori e convenzioni implementative

| Indicatore | Definizione nel periodo filtrato |
|---|---|
| Punti totali | Somma di `points` delle sessioni selezionate, vuoti interpretati come zero |
| Vittorie GP | Conteggio delle posizioni finali numeriche pari a 1 nei GP |
| Podi GP | Conteggio delle posizioni finali numeriche da 1 a 3 nei GP; per la scuderia sono podi individuali |
| Pole position GP | Conteggio dei flag `polePosition` veri nei GP |
| Posizione media GP | Media delle sole posizioni finali numeriche disponibili nei GP |
| Ritiri GP | Conteggio dei risultati con `positionText = DNF` nei GP |
| Posizione scuderia | Ranking competitivo per punti sull'intero insieme filtrato (1, 2, 2, 4), senza spareggi FIA |
| Contributo individuale | Punti del pilota per la scuderia divisi per i punti di quella scuderia, moltiplicati per 100; non definito se il denominatore è zero |

I KPI specifici dei GP non sono applicabili se sono selezionate soltanto Sprint o se il gruppo non contiene GP. L'arrotondamento è di presentazione. La cumulata parte da zero all'inizio dell'intervallo, ordinando le Sprint prima dei GP nel medesimo weekend; un soggetto assente in una sessione non aggiunge punti, senza inventare un risultato. Il grafico partenza-arrivo utilizza soltanto coppie numeriche disponibili nei GP.

### Riproducibilità e controlli locali

Dalla cartella del progetto, con Python 3.12.10 disponibile, usare:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m compileall -q parte_a_dashboard
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe parte_a_dashboard/verifica_kpi.py
.\.venv\Scripts\python.exe -m streamlit run parte_a_dashboard/app.py
```

Nel worktree di revisione è stato riutilizzato l'interprete dell'ambiente originale, `D:/DataScience/progetto-5-f1-race-strategy/.venv/Scripts/python.exe`, senza reinstallare librerie. Per rigenerare i CSV a partire dalla fonte, occorre invece disporre dell'archivio F1DB originale in `dati/originali/` e seguire [FONTE_DATI.md](dati/FONTE_DATI.md). Lo script `verifica_dati.py` scrive i CSV elaborati: per una semplice verifica dei KPI non serve eseguirlo. La release esatta di F1DB non è stata identificata; l'archivio originale è documentato mediante SHA-256.

---

# Percorso di sviluppo e decisioni storiche

## 1. Obiettivi del progetto

Il progetto analizza l'applicazione del Prompt Engineering
alla generazione di dashboard e di software Python
nel dominio della Formula 1.

## 2. Organizzazione del lavoro

- Persona A: schema E-R e dashboard.
- Persona B: simulatore Python con interfaccia grafica.

## 3. Configurazione dell'ambiente

- Data di inizializzazione: 06/12/2026.
- Sistema operativo: Windows.
- Ambiente di sviluppo: Visual Studio Code.
- Python: 3.12.10.
- Git: 2.55.0.windows.3.
- Branch: progetto5-sviluppo.
- Ambiente virtuale: .venv.

### Problemi riscontrati

PowerShell impediva l'esecuzione dello script Activate.ps1
a causa della politica di esecuzione degli script.

### Soluzione adottata

Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force

La modifica riguarda esclusivamente il processo PowerShell
corrente.

### Verifiche effettuate

- Attivazione dell'ambiente virtuale riuscita.
- Percorso dell'interprete Python verificato.
- Esclusione della cartella .venv dal versionamento verificata.

## 4. Dataset

### 4.1 Selezione della fonte

E' stato selezionato F1DB, un database contenente
informazioni storiche sulla Formula 1.

La stagione 2024 e' stata scelta per lavorare su
un campionato completo e mantenere il progetto
proporzionato agli obiettivi del Prompt Engineering.

### 4.2 Struttura dei dati originali

L'archivio contiene 47 file CSV.

Sono stati utilizzati otto file relativi a piloti,
scuderie, gare, risultati e classifiche.

### 4.3 Preparazione dei dati

Lo script parte_a_dashboard/verifica_dati.py
utilizza esclusivamente la libreria standard Python.

Le operazioni effettuate comprendono:

- Lettura dei CSV originali.
- Selezione della stagione 2024.
- Verifica delle chiavi identificative.
- Verifica dell'integrita' referenziale.
- Analisi dei valori mancanti.
- Unione dei risultati GP e Sprint.
- Verifica dei punti rispetto alle classifiche F1DB.
- Esportazione dei CSV elaborati.

La chiave univoca dei risultati elaborati e':

(raceId, driverId, sessionType)

### 4.4 Gestione dei valori mancanti

I valori mancanti vengono conservati nei file esportati.

Durante le aggregazioni, i punti mancanti sono
considerati pari a zero.

Le posizioni finali mancanti non vengono sostituite
con zero, poiche' possono corrispondere a stati
quali DNF, DNS e DSQ.

I pit stop mancanti nelle Sprint non vengono
interpretati automaticamente come zero.

### 4.5 Risultati delle verifiche

- Piloti: 24.
- Scuderie: 10.
- Gran Premi: 24.
- Sprint: 6.
- Risultati GP: 479.
- Risultati Sprint: 120.
- Risultati complessivi: 599.
- Punti GP: 2443.
- Punti Sprint: 216.
- Punti complessivi: 2659.
- Integrita' referenziale: verificata.
- Classifica piloti: 24/24 corrispondenze.
- Classifica scuderie: 10/10 corrispondenze.

La verifica riguarda la coerenza interna di F1DB
e non costituisce una validazione indipendente
rispetto alle classifiche ufficiali FIA.

### 4.6 File elaborati

- piloti.csv
- scuderie.csv
- gare.csv
- risultati.csv
- classifica_piloti.csv
- classifica_scuderie.csv

Dimensione complessiva: 42705 byte.

### 4.7 Riproducibilita'

L'esecuzione dello script sul computer della Persona A
ha confermato tutti i risultati attesi.

La provenienza e la licenza dei dati sono documentate
nel file dati/FONTE_DATI.md.

I dati originali sono esclusi dal versionamento.
I CSV elaborati sono conservati nel repository.

### 4.8 Ruolo dell'intelligenza artificiale

Lo script di preparazione e verifica e' stato generato
con il supporto dell'intelligenza artificiale.

Questa attivita' costituisce una fase preparatoria,
distinta dagli esperimenti formali di Prompt Engineering
relativi allo schema E-R e alle dashboard.


## 5. Schema E-R

### 5.1 Struttura definitiva

Lo schema ER-03 comprende tre entita fondamentali:

- PILOTA.
- SCUDERIA.
- GARA.

E una entita associativa:

- RISULTATO.

Il modello comprende complessivamente 30 attributi
e tre relazioni binarie di tipo 1:N.

Le cardinalita delle entita fondamentali sono (0,N).
Le cardinalita di RISULTATO sono (1,1).

### 5.2 Chiavi primarie

- PILOTA: id.
- SCUDERIA: id.
- GARA: id.
- RISULTATO: (raceId, driverId, sessionType).

### 5.3 Chiavi esterne

- RISULTATO.raceId -> GARA.id.
- RISULTATO.driverId -> PILOTA.id.
- RISULTATO.constructorId -> SCUDERIA.id.

### 5.4 Esperimenti di Prompt Engineering

Sono state effettuate tre iterazioni:

- ER-01: zero-shot prompting.
- ER-02: contestualizzazione e specificita.
- ER-03: raffinamento mediante feedback correttivo.

La valutazione ha evidenziato un passaggio da
4 criteri soddisfatti su 8 a 8 criteri su 8.

Il registro dettagliato e' disponibile in:

prompt/REGISTRO_PROMPT_A.md

### 5.5 Validazione definitiva

Le verifiche eseguite sul dataset elaborato hanno
prodotto i seguenti risultati:

- Attributi obbligatori mancanti: 0.
- Round duplicati: 0.
- Weekend con Sprint: 6.
- Weekend con risultati Sprint: 6.
- Coerenza delle Sprint: verificata.
- Dominio year: 2024.
- Dominio sessionType: GP, SPRINT.
- Attributi complessivi: 30.
- Integrita referenziale: verificata.
- Unicita della chiave composta: verificata.

### 5.6 Diagrammi definitivi

I diagrammi concettuale e relazionale sono conservati
nella cartella risultati/schema_er.

Sono rielaborazioni grafiche dello schema ER-03,
distinte dagli output originali degli esperimenti.

### 5.7 Regole per le dashboard

- Punti mancanti interpretati come zero nelle aggregazioni.
- Altri valori mancanti conservati.
- Pole position, giri veloci e pit stop analizzati nei GP.
- Distinzione tra risultati GP e SPRINT.
- Statistiche aggregate calcolate dinamicamente.
- Scuderia associata alla singola prestazione del pilota.


## 6. Dashboard

Alla fase iniziale la dashboard era da sviluppare. Lo sviluppo successivo è descritto nelle sezioni seguenti; la versione corrente è DASH-05c.

## 7. Simulatore Python

Contributo assegnato alla Persona B; il suo stato corrente non è oggetto della revisione della Parte A.



## Requisiti grafici iniziali delle dashboard (storico)

Le dashboard devono integrare:

- 24 fotografie dei piloti della stagione 2024.
- 10 loghi delle scuderie.
- 10 immagini delle monoposto della stagione 2024.

Le immagini vengono archiviate localmente nelle
cartelle assets/drivers, assets/constructors e assets/cars.

I nomi dei file corrispondono agli identificativi F1DB.

Le immagini devono aggiornarsi dinamicamente in base
ai filtri applicati dall'utente.

Nel caso di piloti associati a piu scuderie,
le immagini delle monoposto devono essere coerenti
con le scuderie rappresentate nel periodo selezionato.

L'assenza di un'immagine non deve impedire
il funzionamento della dashboard.

Le fonti, gli autori e le licenze delle immagini
devono essere documentati.

Le immagini hanno una funzione esclusivamente visiva
e non intervengono nel calcolo delle metriche.


## Progettazione delle dashboard - Fase 3

### Tecnologie utilizzate

- Python 3.12.10.
- Pandas 3.1.2.
- Streamlit 1.68.0.
- Plotly 7.2.0.

### Dashboard piloti

Indicatori:
- Punti totali.
- Vittorie GP.
- Podi GP.
- Pole position GP.
- Posizione media di arrivo GP.
- Ritiri GP (DNF).

Grafici:
- Classifica per punti.
- Andamento cumulativo dei punti.
- Posizioni di partenza e arrivo.
- Distribuzione dei punti GP e Sprint.
- Confronto tra piloti.

### Dashboard scuderie

Indicatori:
- Punti totali.
- Posizione nella classifica per punti.
- Vittorie GP.
- Podi GP.
- Pole position GP.
- Ritiri GP (DNF).

Grafici:
- Classifica per punti.
- Andamento cumulativo dei punti.
- Contributo individuale dei piloti.
- Distribuzione dei punti GP e Sprint.
- Confronto tra scuderie.

### Filtri

- Selezione multipla di piloti o scuderie.
- Intervallo di round.
- GP, SPRINT oppure entrambe le sessioni.

I KPI esclusivi dei GP risultano non applicabili
quando vengono selezionate solamente le Sprint.

Le parita di punti ricevono la stessa posizione
nella classifica dinamica per punti.

In assenza di risultati viene mostrato un messaggio
informativo.

### Validazione numerica indipendente

Lo script parte_a_dashboard/verifica_kpi.py
calcola i KPI mediante la libreria standard Python,
senza utilizzare Pandas.

I risultati sono conservati nel file:

risultati/kpi_riferimento.txt

Il controllo e' stato eseguito sul computer
della Persona A con esito positivo.

### Criteri di valutazione degli output generativi

V1 - Eseguibilita del codice.
V2 - Compatibilita con i CSV.
V3 - Correttezza numerica dei KPI.
V4 - Gestione GP e Sprint.
V5 - Gestione dei valori mancanti.
V6 - Funzionamento dei filtri.
V7 - Completezza dei grafici.
V8 - Chiarezza e usabilita dell'interfaccia.
V9 - Leggibilita e commenti del codice.
V10 - Semplicita implementativa.

La valutazione utilizza tre livelli:
soddisfatto, parzialmente soddisfatto,
non soddisfatto.

### Integrazione grafica prevista nella fase 3 (storico)

Sono previste 44 immagini:
- 24 fotografie dei piloti.
- 10 loghi delle scuderie.
- 10 immagini delle monoposto 2024.

Si privilegiano immagini con sfondo trasparente,
inquadrature e proporzioni uniformi.

Le immagini non devono alterare i soggetti originali.

Gli assets grafici non ancora autorizzati alla
redistribuzione sono esclusi dal versionamento.

L'applicazione deve funzionare anche senza immagini.

L'acquisizione delle immagini non e' ancora completata.


---

# Sviluppo sperimentale delle dashboard

## Obiettivo

Realizzare due dashboard interattive per analizzare
le prestazioni dei piloti e delle scuderie di Formula 1
durante la stagione 2024.

Lo sviluppo e stato condotto mediante tecniche
di Prompt Engineering, utilizzando GPT-6 Medium
per la generazione del codice.

## Tecnologie utilizzate

- Python 3.12.10
- Pandas 3.1.2
- Streamlit 1.68.0
- Plotly 7.2.0
- Visual Studio Code
- Git e GitHub

## Esperimenti di generazione del codice

| Esperimento | Tecnica | Soddisfatti | Parziali |
|---|---|---:|---:|
| DASH-01 | Zero-shot prompting | 5 | 5 |
| DASH-02 | Contestualizzazione | 9 | 1 |
| DASH-03 | Feedback iterativo | 9 | 1 |
| DASH-03b | Feedback correttivo | 9 | 1 |
| DASH-04 | Ottimizzazione grafica | 10 | 0 |

I prompt, le risposte e le valutazioni sono
conservati nella cartella prompt/parte_a.

Alla data di questa fase la versione integrata derivava da DASH-04; sono seguite DASH-05, DASH-05b e DASH-05c.

## Architettura dell'applicazione

L'applicazione e suddivisa in quattro moduli:

### app.py

Punto di ingresso dell'applicazione.
Gestisce la navigazione, i filtri globali
e gli indicatori generali.

### gestione_dati.py

Gestisce il caricamento dei CSV, le relazioni
tra le tabelle, i filtri, le aggregazioni,
le classifiche e il calcolo degli indicatori.

### dashboard_piloti.py

Gestisce i profili dei piloti, le classifiche,
i grafici comparativi e le funzioni grafiche
condivise con la dashboard scuderie.

### dashboard_scuderie.py

Gestisce i profili delle scuderie,
le classifiche, i confronti e i contributi
individuali dei piloti.

## Funzionalita della dashboard piloti

- Profilo individuale.
- Classifica generale.
- Confronti multipli.
- Punti totali.
- Vittorie GP.
- Podi GP.
- Pole position GP.
- Posizione media GP.
- Ritiri GP.
- Andamento cumulativo dei punti.
- Distribuzione dei punti GP e Sprint.
- Confronto tra posizione di partenza e arrivo.
- Gestione dei piloti multi-scuderia.

## Funzionalita della dashboard scuderie

- Profilo individuale.
- Classifica generale.
- Confronti multipli.
- Punti totali.
- Posizione nella classifica per punti.
- Vittorie GP.
- Podi GP.
- Pole position GP.
- Ritiri GP.
- Andamento cumulativo dei punti.
- Distribuzione dei punti GP e Sprint.
- Contributi individuali dei piloti.

## Filtri

Le dashboard consentono di selezionare:

- Intervallo dei round.
- Gran Premi.
- Sprint.
- Entrambe le tipologie di sessione.
- Pilota o scuderia del profilo.
- Soggetti aggiuntivi per i confronti.

Il soggetto del profilo viene incluso
automaticamente nei confronti multipli.

Le classifiche generali sono indipendenti
dalla selezione dei soggetti da confrontare.

## Convenzioni analitiche

I punti mancanti vengono interpretati come zero
esclusivamente durante le aggregazioni.

Le posizioni medie vengono calcolate utilizzando
le posizioni numeriche disponibili dei GP.

I KPI specifici dei GP risultano non disponibili
quando vengono selezionate soltanto le Sprint.

Le classifiche adottano un ordinamento per punti
con posizioni competitive in caso di parita,
senza replicare i criteri ufficiali di spareggio FIA.

I contributi dei piloti vengono attribuiti
alla scuderia effettivamente rappresentata
nella singola sessione.

Le percentuali dei contributi non sono definite
quando la scuderia ha ottenuto zero punti.

---

# Preparazione degli assets grafici

## Composizione

Sono stati predisposti 64 assets:

- 20 bandiere nazionali.
- 10 loghi delle scuderie.
- 10 rappresentazioni delle monoposto.
- 24 ritratti dei piloti.

## Bandiere

Fonte: Flagpedia.
Formato PNG.
Identificativi coerenti con F1DB.

## Loghi

Fonte archivio: SportsDataverse SDV Assets.
Fonte originale indicata: Formula1.com.

Sono state selezionate le varianti del 2024
destinate agli sfondi scuri.

Gli SVG scaricati sono stati verificati
mediante SHA-256 e convertiti in PNG
di dimensioni 400 x 400 pixel.

Sono stati utilizzati resvg-py e Pillow
per la preparazione delle immagini.

## Immagini originali

Sono state scaricate 10 immagini delle monoposto
e 24 immagini dei piloti dal repository:

https://github.com/toUpperCase78/formula1-datasets

Le immagini sono state controllate mediante
dimensione del file, hash Git Blob e validazione PNG.

Gli originali presentavano sfondi opachi.

L'analisi di immagini campione ha evidenziato
la presenza di elementi grafici promozionali.

Si e quindi scelto di utilizzare rappresentazioni
sintetiche generate tramite intelligenza artificiale.

## Generazione delle monoposto

Le rappresentazioni definitive adottano:

- Vista laterale.
- Orientamento verso destra.
- Sfondo sfumato nei colori della livrea.
- Assenza prevista dei numeri dei piloti.
- Stile grafico uniforme.

## Generazione dei ritratti

I ritratti adottano:

- Inquadrature prevalentemente frontali.
- Tute ispirate alla stagione 2024.
- Sfondi coordinati con i colori delle scuderie.
- Loghi delle scuderie sullo sfondo.

Durante la generazione sono stati osservati
soggetti duplicati, associazioni errate
e somiglianze non sempre soddisfacenti.

Il feedback umano ha guidato le correzioni
e la selezione degli output definitivi.

## Limitazioni degli assets

Le immagini generate sono rappresentazioni
illustrative e non fotografie ufficiali.

La precisione dei volti, delle livree
e degli sponsor non e garantita.

Gli assets non vengono utilizzati
per il calcolo degli indicatori.

I diritti di redistribuzione dei loghi
e delle immagini contenenti marchi
non sono stati verificati definitivamente.

---

# Validazione della Parte A al 06/12/2026

Data: 06/12/2026

## Controlli di integrazione

- Copia dei quattro moduli definitivi.
- Corrispondenza SHA-256 dei quattro moduli.
- Presenza di tutti i 64 assets.
- Compilazione dei moduli Python.
- Verifica delle dipendenze mediante pip check.
- Esecuzione dello script indipendente verifica_kpi.py.
- Avvio dell'applicazione Streamlit.
- Test funzionali e grafici confermati dall'operatore.

## Valori numerici di riferimento

| Indicatore | Valore |
|---|---:|
| Weekend | 24 |
| Sessioni GP | 24 |
| Sessioni Sprint | 6 |
| Piloti | 24 |
| Scuderie | 10 |
| Risultati GP | 479 |
| Risultati Sprint | 120 |
| Risultati complessivi | 599 |
| Punti GP | 2443 |
| Punti Sprint | 216 |
| Punti complessivi | 2659 |

## Casi di test

| Caso | Risultati | Punti |
|---|---:|---:|
| Round 1 | 20 | 102 |
| Round 1-6 | 159 | 683 |
| Solo Sprint | 120 | 216 |

## Gestione delle versioni

La versione originale DASH-03 è stata inizialmente sovrascritta durante le successive ottimizzazioni e successivamente ripristinata nell’archivio sperimentale.

La versione definitiva e stata archiviata
nella cartella DASH-04.

Il codice intermedio DASH-03b non e stato
conservato come versione autonoma.

I quattro moduli definitivi sono stati integrati
nella cartella principale parte_a_dashboard.

## Comando di avvio

python -m streamlit run parte_a_dashboard/app.py

## Considerazioni metodologiche

La valutazione degli esperimenti e qualitativa.

Gli esperimenti sono sequenziali e non indipendenti.

Non e possibile attribuire quantitativamente
il miglioramento a una singola tecnica di prompting.

La valutazione finale positiva riguarda
i criteri progettuali definiti e i test effettuati,
non una garanzia di assenza assoluta di errori.


## Aggiornamento del 09/12/2026 - DASH-05

### Motivazione

L'utilizzo dell'applicazione DASH-04 ha evidenziato
ulteriori possibilita di miglioramento dell'esperienza
utente, pur in presenza di risultati analitici corretti.

### Intervento

Sono stati modificati esclusivamente:

- parte_a_dashboard/app.py
- parte_a_dashboard/dashboard_piloti.py
- parte_a_dashboard/dashboard_scuderie.py

La nuova versione introduce:

- Navigazione mediante pulsanti.
- Selezione dei round attraverso menu descrittivi.
- Ripristino dei filtri globali.
- Rendering della sola sezione attiva.
- Persistenza delle selezioni mediante session_state.
- Localizzazione italiana dei motivi di ritiro.
- Formattazione delle tabelle e delle pole position.

I CSV, gli assets, le dipendenze e il modulo analitico
gestione_dati.py non sono stati modificati da DASH-05.

### Validazione finale

Il collaudo locale e stato completato dall'utente.

La compilazione Python non ha restituito errori.
Il controllo pip check non ha rilevato incompatibilita.

Il verificatore indipendente ha confermato:

- Verstappen: 437 punti, 9 vittorie, 14 podi, 8 pole.
- McLaren: 666 punti, 6 vittorie, 21 podi, 8 pole.
- Bearman: 6 punti Ferrari e 1 punto Haas.
- Round 1: 20 risultati e 102 punti.
- Round 1-6: 159 risultati e 683 punti.
- Sprint: 120 risultati e 216 punti.

### Conservazione degli esperimenti

Sono stati recuperati e archiviati screenshot delle
versioni DASH-02, DASH-03, DASH-04 e DASH-05.

DASH-03b rimane documentato mediante prompt, output
e valutazione, senza screenshot dedicati attribuibili
con certezza a tale versione.

DASH-05 costituiva la versione definitiva della Parte A al 09/12/2026.


## Aggiornamento del 11/12/2026 - DASH-05b

L'utilizzo della versione DASH-05 ha evidenziato alcune
criticita residue nella presentazione grafica.

Sono stati effettuati i seguenti interventi:

- Centratura del nome della scuderia sopra il logo.
- Allineamento del blocco nome-logo alla monoposto.
- Eliminazione della descrizione superflua.
- Formattazione dei tooltip numerici.
- Sostituzione del logo Ferrari con lo stemma a colori.

Il modello ha soddisfatto tre dei quattro requisiti
specifici. Il logo e stato acquisito separatamente
mediante ricerca assistita e intervento dell'operatore.

Il collaudo locale e la verifica numerica indipendente
hanno confermato il mantenimento dei risultati precedenti.

Nessuna modifica ai CSV, alle formule dei KPI o alle
dipendenze dell'applicazione.

La raccolta grafica continua a comprendere 64 assets.

DASH-05b costituiva la versione definitiva prima della revisione incrementale DASH-05c.


## Aggiornamento del repository - 11/12/2026

Per favorire la riproducibilita e la condivisione
del progetto universitario, si e deciso di includere
nel repository tutti gli assets grafici finali:

- 24 ritratti dei piloti.
- 10 rappresentazioni delle monoposto.
- 10 loghi delle scuderie.
- 20 bandiere.

Sono inclusi anche i 17 screenshot sperimentali
e gli assets delle versioni archiviate.

La precedente politica di esclusione delle immagini
e quindi superata per questi materiali.

Sono state individuate dieci immagini duplicate
nella sottocartella assets/cars/cars/.
Dopo aver verificato la loro identita tramite SHA-256,
la sottocartella e stata eliminata.

Restano escluse le immagini originali utilizzate
come riferimento, gli archivi ZIP, i dataset originali,
l'ambiente virtuale e i file temporanei.

Le fonti e le limitazioni relative ai diritti
di redistribuzione rimangono documentate.


---

# Revisione conclusiva di Persona A – 11/12/2026

## Obiettivi e perimetro

La revisione ha valorizzato il percorso di Prompt Engineering, uniformato la relazione allo stile del Progetto 1 (commit `1be58a8`) e migliorato la leggibilità delle figure. Non è stato avviato un nuovo sviluppo analitico. Il worktree separato ha consentito di lasciare inalterate le modifiche locali del Progetto 2 sul branch `main`, gli stash e gli altri worktree.

## Audit della versione di partenza

L'archivio Git di Persona A relativo a `8d5ccad` contiene 425 file; il suo SHA-256 è `a9f19af78a2d6285201b5a595a5ae1dc5732cb507632470b838bb01d4e32b4a3`. Sono stati confrontati i quattro moduli applicativi con DASH-05b, esaminati gli schemi, i CSV e gli esperimenti, e controllate le copie storiche dei dati. Le 24 copie dei quattro CSV operativi sono risultate identiche ai rispettivi riferimenti. Nell'audit, svolto con Python 3.13.5 e Pandas 2.2.3, sono stati esaminati sei scenari di filtro: 162 gruppi pilota/scuderia e sei indicatori per gruppo, per 972 confronti con un ricalcolo separato mediante la libreria standard. Questi controlli sono riportati nella relazione; non equivalgono a un collaudo completo del browser. L'operatore ha poi confermato l'avvio di Streamlit nel worktree dedicato.

| Scenario | Risultati | Punti |
|---|---:|---:|
| Stagione completa | 599 | 2659 |
| Round 1 | 20 | 102 |
| Round 1–6 | 159 | 683 |
| Solo Sprint | 120 | 216 |
| Solo GP | 479 | 2443 |
| Solo Sprint, round 3 | 0 | 0 |

## Conservazione dei dati e codifica del riferimento

Dopo l'integrazione di DASH-05c, i comandi `git diff 8d5ccad -- dati/`, `git diff 8d5ccad -- parte_a_dashboard/gestione_dati.py` e `git diff 8d5ccad -- requirements.txt` non hanno restituito differenze. Il verificatore indipendente restituisce gli stessi risultati per tutti i 24 piloti, le 10 scuderie e i casi di test. Il file `risultati/kpi_riferimento.txt` è stato rigenerato in UTF-8 senza BOM: sono stati corretti Pérez e Hülkenberg nelle quattro righe interessate. Il confronto delle 56 righe, normalizzando esclusivamente BOM, terminatori di riga e le due grafie errate, conferma l'identità integrale del contenuto numerico e testuale residuo.

SHA-256 dei CSV elaborati dell'archivio di partenza (hash dei byte esportati da Git; eventuali terminatori CRLF del checkout Windows possono cambiare gli hash fisici senza modificare il contenuto):

| File | SHA-256 |
|---|---|
| `piloti.csv` | `29ff12cbc5104b96dbc78791c310bbe6696f17d01c6b6a4b7e990a4c4eb36eef` |
| `scuderie.csv` | `1870ae04b254ff1955344c2f1216e5c09ec4a526e1d206d7cff776bbbb26b1ea` |
| `gare.csv` | `78902af7322a245ef34e463f5e5b794fb6716871ebb8cd715e6c579d881cd23d` |
| `risultati.csv` | `920d0c628e382c9c51b7cc66f12100f05b042ef3d3b0924323c44406e7fca1af` |
| `classifica_piloti.csv` | `b368f199c2ed9dcb19856f358b336a7453d551d2ebdc93cf61a0fa5ea1ee4b80` |
| `classifica_scuderie.csv` | `00305f3a5a41f04c4ea3b1c9b61b6fbfc36022c5fc1c56a0e78578bb0963259e` |

## Schemi accademici e revisione grafica

I due schemi definitivi derivati da ER-03 sono stati ridisegnati in PNG e SVG con il suffisso `_accademico`, nella cartella `risultati/schema_er/`. Sono rimasti invariati tre entità fondamentali, una associativa, tre relazioni 1:N, 30 attributi e tutte le chiavi. Le figure originali e gli output sperimentali sono preservati. La nuova disposizione e le legende migliorano la leggibilità nella relazione A4; non introducono modifiche al modello dati.

La dashboard è stata esaminata mediante nove schermate DASH-05b (profili, classifiche, confronti, cumulata, GP/Sprint, partenza-arrivo e contributi). Sono emersi tre miglioramenti circoscritti: etichette numeriche nei confronti, etichette sulle barre GP/Sprint e simboli distintivi nel grafico a dispersione. L'identità scura, i colori delle scuderie, le schede, le immagini e i filtri sono rimasti invariati.

## DASH-05c – Prompt Engineering e implementazione

Il prompt effettivamente inviato delimita il compito alla presentazione grafica: «NON devi modificare calcoli, dataset, KPI, filtri, struttura logica o comportamento dell’app.» Il modello ha restituito un solo modulo, `dashboard_piloti.py`. La funzione `confronti()` è condivisa dalle due dashboard; non è quindi necessario modificare `dashboard_scuderie.py`.

Le modifiche utilizzano `texttemplate`, `textposition='outside'`, font chiaro e `cliponaxis=False` per rendere leggibili i valori anche nelle schermate statiche. I conteggi sono interi, la posizione media è formattata a due decimali. I colori delle sessioni restano GP `#A78BFA` e Sprint `#FBBF24`. Sono disponibili 24 simboli di marker, assegnati alle tracce presenti; rimangono invariati i dati, la diagonale e l'asse verticale invertito. Il collaudo locale mostra Verstappen e Pérez distinti mediante cerchi e quadrati nonostante il colore comune.

I tre requisiti specifici sono soddisfatti nelle schermate esaminate. Il modello dichiara 72 grafici verificati e serializzati in ambiente simulato con Pandas 2.2.3 e Plotly 6.5.2: tale dichiarazione è distinta dal rendering effettivamente osservato e dalle verifiche indipendenti. Non si assegna a DASH-05c un nuovo punteggio 10/10 V1–V10 senza ripetere l'intera rubrica. La configurazione del modello nell'ultimo esperimento non è stata verificata separatamente.

Dopo l'integrazione il terminale conferma compilazione senza errori, `pip check` positivo, verificatore KPI invariato e diff circoscritto alla funzione `confronti()`. Non sono state introdotte dipendenze. Non è dimostrata l'assenza di sovrapposizioni delle etichette in tutte le selezioni possibili.

Materiale: [prompt](prompt/parte_a/DASH-05c/prompt.txt), [output](prompt/parte_a/DASH-05c/output.md), [valutazione](prompt/parte_a/DASH-05c/valutazione.md), snapshot in `prompt/parte_a/DASH-05c/codice/` e quattro screenshot nella medesima cartella dell'esperimento. Le nove schermate precedenti sono in `risultati/screenshot_revisione/`. I profili e le classifiche DASH-05b, non modificati da DASH-05c, rimangono utilizzabili nella relazione indicando la versione di acquisizione.

## Relazione e archivio sperimentale

La [relazione di Persona A](TESINA_PARTE_A.md) è stata riorganizzata in nove capitoli, con teoria contestualizzata, estratti autentici, spiegazioni degli indicatori, figure numerate e valutazione critica. Le versioni [Word](relazione/Tesina_Progetto5_ParteA.docx) e [PDF](relazione/Tesina_Progetto5_ParteA.pdf) riprendono l'impaginazione del Progetto 1. La relazione comune non è stata sovrascritta. Il percorso comprende tre esperimenti E-R, otto dashboard e due percorsi di generazione delle immagini; questi ultimi sono documentati mediante riepiloghi e non mediante tutte le richieste integrali. Le valutazioni sono qualitative e sequenziali, non misure di accuratezza generale né confronti causali fra tecniche.

Sono stati rilevati duplicati esatti nell'archivio di partenza (425 file, 165 contenuti distinti, 79 gruppi di file identici, 260 copie aggiuntive, di cui 239 non vuote). Le copie degli snapshot hanno utilità sperimentale e sono conservate. Non si propone alcuna eliminazione di file versionati in questa revisione; l'inventario locale dei file non versionati resta distinto dall'audit Git. Gli asset finali sono 64, gli screenshot sperimentali e di revisione complessivamente 30 (17 precedenti, 9 DASH-05b e 4 DASH-05c), senza contare i ritagli derivati per la relazione. La provenienza dei marchi e le limitazioni di redistribuzione restano documentate.

## Stato e verifiche ancora aperte

La revisione tecnica e grafica della Parte A è completata nei casi verificati; i documenti accademici sono predisposti. Restano da verificare la consegna dettagliata del docente su Learn, i dati mancanti del frontespizio, l'inventario locale e il commit/push della revisione. Il completamento della Parte A non certifica il completamento del simulatore, l'integrazione di gruppo o la conformità definitiva alla consegna. Nessuna modifica alla Parte B è prevista in questa revisione.


## Integrazione DASH-IMG

## Generazione diretta delle dashboard – 18/12/2026

Il testo dell'annuncio Learn, fornito dall'operatore ([trascrizione](prompt/CONSEGNA_GENERATIVE_AI.md)), richiede immagini di dashboard per ciascuna entità. Il lavoro precedente resta documentato quale approfondimento software complementare (DASH-05c). La Parte A non attribuisce a sé i risultati del simulatore, di competenza della Persona B.

La chat sperimentale separata, esterna al progetto Data Science, è stata utilizzata per le nove richieste DASH-IMG: piattaforma ChatGPT, modalità Instant concordata (configurazione esatta e backend di generazione immagini non verificati indipendentemente). Sono conservate 16 immagini ricevute in formato WebP, senza modifica dei pixel da parte di questa revisione, con hash e nomi di provenienza nel [manifest ](prompt/parte_a/DASH-IMG_MANIFEST.tsv). Si tratta delle copie condivise nella chat di valutazione, non di un export nativo completo della chat sperimentale. I prompt ufficiali sono riportati dai messaggi di progettazione e dai testi disponibili; eventuali differenze di formattazione rispetto al messaggio inviato non sono verificate. Le risposte testuali sono riportate solo quando fornite; il resto degli output è costituito dalle immagini.

### Rubrica qualitativa I1–I8

| Criterio | IMG-01 | IMG-02 | IMG-03 | IMG-04 finale |
|---|---|---|---|---|
| I1 Coerenza con lo schema E-R | P | P | P | S |
| I2 Copertura delle entità | S | S | S | S |
| I3 Pertinenza KPI | P | P | P | S |
| I4 Correttezza delle informazioni | N | N | N | S |
| I5 Adeguatezza grafici | P | P | P | P |
| I6 Leggibilità | S | S | P | S |
| I7 Qualità e coerenza grafica | S | S | S | S |
| I8 Formato richiesto (quattro immagini distinte) | S | S | N | S |
| Totale S/P/N | 4/3/1 | 4/3/1 | 2/4/2 | 7/1/0 |

I1–I8 sono riferiti all'insieme delle immagini di ogni fase; IMG-03 e IMG-04 sono attribuiti retrospettivamente sulla base delle immagini osservate. IMG-04 finale comprende 04a, 04b, 04c e 04d.2; le richieste individuali sono valutate separatamente sui requisiti specifici, non conteggiate come quattro esperimenti da otto criteri. I4 S significa corrispondenza dei dati richiesti e verificati nei casi osservati; non certifica ogni dettaglio grafico/fotografico. I5 resta P per l'asse comune di due grandezze differenti nella dashboard RISULTATO. Le immagini non sono dashboard funzionanti.

### Sequenza degli esperimenti

| ID | Tecnica | Output | Decisione |
|---|---|---:|---|
| [DASH-IMG-01 ](prompt/parte_a/DASH-IMG-01/valutazione.md) | Zero-shot contestualizzato con diagrammi | 4 | Feedback su schema, attributi, numeri |
| [DASH-IMG-02 ](prompt/parte_a/DASH-IMG-02/valutazione.md) | Feedback correttivo | 4 | Introdurre CSV reali |
| [DASH-IMG-03 ](prompt/parte_a/DASH-IMG-03/valutazione.md) | Contestualizzazione con CSV | 2 | Una immagine corretta per PILOTA e un collage errato; scomporre |
| [DASH-IMG-04a ](prompt/parte_a/DASH-IMG-04a/valutazione.md) | Una dashboard, KPI espliciti | 1 | PILOTA approvata, 15/15 valori |
| [DASH-IMG-04b ](prompt/parte_a/DASH-IMG-04b/valutazione.md) | Una dashboard, KPI espliciti | 1 | SCUDERIA approvata, 17/17 valori |
| [DASH-IMG-04c ](prompt/parte_a/DASH-IMG-04c/valutazione.md) | Una dashboard, valori espliciti | 1 | GARA approvata, Top 10 corretta, nessuna Sprint |
| [DASH-IMG-04d ](prompt/parte_a/DASH-IMG-04d/valutazione.md) | Una dashboard, valori e record espliciti | 1 | KPI e record corretti, riquadro tecnico da sostituire |
| [DASH-IMG-04d.1 ](prompt/parte_a/DASH-IMG-04d.1/valutazione.md) | Feedback di pertinenza | 1 | Disponibilità dei punti corretta |
| [DASH-IMG-04d.2 ](prompt/parte_a/DASH-IMG-04d.2/valutazione.md) | Feedback di usabilità | 1 | Tabella con nomi leggibili; approvazione RISULTATO |

Totale: 9 richieste, 16 immagini (il collage è un solo file). I [valori di riferimento verificati ](prompt/parte_a/DASH-IMG_RIFERIMENTI.md) consentono il confronto con le immagini. Le fasi sono sequenziali e non indipendenti; la scomposizione del compito e l'esplicitazione dei valori sono introdotte insieme, non si misura l'effetto causale separato. Le immagini non vengono ricostruite o ritoccate retroattivamente.

## Verifica di riproducibilità del 18/12/2026

L'archivio originale f1db-csv.zip (4.517.704 byte) è incluso nel repository in dati/originali/.

Il suo SHA-256 coincide con quello registrato al momento dell'acquisizione.

Lo script verifica_dati.py è stato eseguito in una directory temporanea, senza modificare i CSV già presenti nel progetto.

Risultati:
- Integrità referenziale e unicità delle chiavi verificate.
- Classifica piloti: 24/24 corrispondenze.
- Classifica scuderie: 10/10 corrispondenze.
- Sei CSV rigenerati identici byte per byte.
- 479 risultati GP e 120 risultati Sprint.
- 2.443 punti GP e 216 punti Sprint.

La verifica dimostra la riproducibilità della trasformazione a partire dall'archivio conservato, non una certificazione indipendente della fonte.


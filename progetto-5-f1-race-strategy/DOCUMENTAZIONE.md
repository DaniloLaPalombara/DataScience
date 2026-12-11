# Documentazione tecnica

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

Da sviluppare.

## 7. Simulatore Python

Da sviluppare a cura della Persona B.



## Requisiti grafici delle dashboard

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

### Integrazione grafica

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

La versione definitiva deriva da DASH-04.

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

# Validazione finale della Parte A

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

La versione originale DASH-03 e stata inizialmente
sovrascritta durante le successive ottimizzazioni.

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

DASH-05 costituisce la versione definitiva attuale
della Parte A.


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

DASH-05b costituisce la versione definitiva attuale
dell'applicazione della Parte A.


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


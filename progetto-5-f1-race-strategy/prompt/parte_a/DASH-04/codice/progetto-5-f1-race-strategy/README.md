# FORMULA 1 ANALYTICS — Stagione 2024 | Versione 3.0

Applicazione universitaria per l'analisi descrittiva delle prestazioni di piloti e scuderie. La versione 3 migliora il layout senza modificare il modulo numerico della versione 2. Nessun database, servizio esterno o modello di machine learning.

## Avvio in Windows / VS Code

Aprire `progetto-5-f1-race-strategy` come cartella di lavoro. Se la v2 funziona già, mantenere il suo ambiente virtuale e attivarlo:

```powershell
.\.venv\Scripts\Activate.ps1
python --version
python -m pip show pandas streamlit plotly
python -m streamlit run parte_a_dashboard/app.py
```

Aprire l'indirizzo locale indicato dal terminale (normalmente `http://localhost:8501`). Terminare con Ctrl+C. Eseguire il comando dalla root per caricare `.streamlit/config.toml`.

Per una nuova installazione, creare prima l'ambiente con `py -3.12 -m venv .venv`, attivarlo e installare `python -m pip install -r requirements.txt`. Il progetto richiede Python 3.12.10, Pandas 3.1.2, Streamlit 1.68.0 e Plotly 7.2.0, come richiesto. Non sostituire le versioni già funzionanti senza necessità. La disponibilità dei pacchetti nelle versioni richieste non è stata verificata in questo ambiente.

### Aggiornare una versione 2 già funzionante

Estrarre lo ZIP in una cartella temporanea. Copiare nella root del progetto esistente i quattro moduli Python, `.streamlit/config.toml`, `README.md` e `BANDIERE.md`; creare `assets/flags/` se non esiste. Conservare il proprio ambiente virtuale, i CSV, gli assets eventualmente già raccolti e gli script indipendenti di verifica. Lo ZIP è autonomo e contiene copie identiche dei CSV, ma non è necessario sostituire i CSV esistenti. Non contiene nuovi script di verifica che possano sovrascrivere quelli dell'utente.

## Struttura

```
progetto-5-f1-race-strategy/
  parte_a_dashboard/
    app.py
    gestione_dati.py
    dashboard_piloti.py
    dashboard_scuderie.py
  dati/elaborati/
    gare.csv
    piloti.csv
    scuderie.csv
    risultati.csv
  assets/
    drivers/
    constructors/
    cars/
    flags/
  .streamlit/config.toml
  requirements.txt
  README.md
  BANDIERE.md
```

## Come usare l'interfaccia

La barra laterale seleziona la dashboard e applica i filtri globali: intervallo inclusivo di round e sessioni GP, Sprint o entrambe. Il riepilogo generale conta i weekend (raceId distinti), i piloti, le scuderie e i punti assegnati nel sottoinsieme; il numero di sessioni (raceId, sessionType distinti) compare separatamente. A stagione intera, i dati contengono 24 weekend e 30 sessioni.

Le dashboard sono divise in tre schede: Profilo individuale (predefinita), Classifica generale e Confronti multipli. I due selettori sono affiancati e indipendenti. Il profilo determina solo i KPI e i risultati individuali. Il confronto multiplo determina solo i grafici comparativi. La classifica generale è sempre calcolata sui risultati dei filtri globali, non sui selettori individuali.

Il profilo pilota include foto, paese in italiano, bandiera, scuderie e monoposto pertinenti, sei KPI e dettaglio delle gare. Il profilo scuderia include logo, paese e bandiera, monoposto, sei KPI e una scheda per ciascun pilota presente nel periodo, con foto, paese, punti e percentuale. La tabella e il grafico dei contributi restano disponibili. La scheda confronto conserva l'indicatore selezionabile, la cumulata, la distribuzione GP/Sprint e (per i piloti) lo scatter partenza/arrivo. Le tabelle mantengono gli stati distinti DNF, DNS, DSQ e i valori mancanti.

## Moduli e funzioni

- `app.py`: configurazione wide, CSS condiviso, intestazione, cache, filtri, riepilogo generale, navigazione.
- `gestione_dati.py`: identico byte per byte alla versione 2. `carica_dati` controlla chiavi e cardinalità, converte tipi e integra i dati; `filtra` seleziona round/sessioni; `indicatori`, `classifica`, `cumulata`, `distribuzione`, `contributi`, `colori` calcolano KPI, ranking competitivo, serie temporali, contributi e palette.
- `dashboard_piloti.py`: profilo pilota e componenti comuni. `asset` legge PNG locali e li incorpora come data URI; `immagine` crea un riquadro a proporzioni controllate; `paese` traduce l'identificativo e mostra la bandiera se presente; `squadra` accosta logo e monoposto; `schede` usa una griglia CSS adattiva; `panoramica`, `selezioni`, `confronti`, `grafico`, `tabella`, `dettaglio` gestiscono le visualizzazioni.
- `dashboard_scuderie.py`: profilo team e schede piloti; `scheda_pilota` usa i contributi già calcolati dal modulo dati, senza ricalcolarli. Le barre percentuali sono elementi grafici HTML/CSS, mentre tutti i grafici interattivi sono Plotly.

## Regole conservate

PILOTA, SCUDERIA, GARA hanno PK id. RISULTATO ha PK composta (raceId, driverId, sessionType) e FK raceId, driverId, constructorId. Ogni join è many-to-one e il numero di righe viene verificato. Il team deriva da ogni risultato e non dall'anagrafica del pilota.

I punti mancanti diventano zero solo nelle aggregazioni. Vittorie e podi GP derivano dalla posizione numerica; pole GP dal booleano; ritiri GP da DNF; media GP dai risultati numerici. KPI GP senza risultati GP = N/D. Le posizioni mancanti non sono zeri; i pit stop Sprint mancanti sono conservati. Giri gara = distanza effettiva del GP, non della Sprint. Ranking competitivo 1, 2, 2, 4, senza regole di spareggio FIA. La cumulata parte da zero, procede Sprint prima del GP e non include round precedenti. Contributi per constructorId effettivo; percentuale N/D quando il totale scuderia è zero. Bearman mantiene i due team se pertinenti al filtro.

## Assets locali (64 PNG previsti)

- 24 foto: `assets/drivers/{driverId}.png`.
- 10 loghi: `assets/constructors/{constructorId}.png`.
- 10 monoposto: `assets/cars/{constructorId}.png`.
- 20 bandiere: `assets/flags/{nationalityCountryId o countryId}.png` (elenco in BANDIERE.md).

Esempi: `max-verstappen.png`, `red-bull.png`, `netherlands.png`. Identificativi F1DB esatti, rispettare maiuscole/minuscole. Preferire PNG trasparenti, fotografie uniformi, loghi centrati, monoposto laterali 2024; bandiere rettangolari. Le immagini sono contenute nei riquadri senza ritaglio intenzionale o distorsione (`object-fit: contain`); le bandiere hanno un riquadro di 28 × 18 px. Le cartelle sono vuote salvo .gitkeep. Nessuna immagine scaricata o generata. In assenza delle immagini si vedono segnaposti testuali e nomi dei paesi. Per file che non hanno firma PNG valida si usa il segnaposto; non viene effettuata una decodifica completa preventiva dei PNG. È consigliato utilizzare immagini già ottimizzate per il web per ridurre il peso del markup.

## Differenze rispetto alla v2

Intestazione ripristinata, quattro KPI globali e conteggio separato delle sessioni; larghezza fluida, margini ridotti, schede di navigazione per limitare lo scroll, grafici a barre con altezza proporzionale al numero di soggetti, profili compatti, KPI colorati in base alla scuderia (neutri per piloti multi-team), bandiere PNG, nazionalità italiane, schede contributo integrate, assi e intestazioni in italiano, linee cumulative con tratteggi per distinguere compagni. Nessuna modifica alle formule, al modulo dati, ai CSV, al tema scuro di base o alle dipendenze.

## Verifiche svolte e limiti

Ambiente effettivo di verifica: Python 3.13.5, Pandas 2.2.3, Plotly 6.5.2; Streamlit non installato. Compilazione dei quattro moduli. Confronto byte per byte di `gestione_dati.py` e quattro CSV. Confronto dei dataframe v2/v3 su 7 intervalli × 3 scelte di sessione × 2 entità = 42 combinazioni, comprese selezioni senza risultati: classifiche e relativi KPI, distribuzione, cumulata (quando non vuota), totale punti, N/D Sprint, ranking e contributi (21 filtri). Conservazione dei 311 punti mancanti e dei 120 pit stop Sprint mancanti. Verificati due team di Bearman, colore neutro e percentuali N/D per team a zero punti nelle Sprint. Verificata la corrispondenza tra le 20 bandiere e i paesi dei risultati e delle anagrafiche CSV. Verificato riepilogo completo: 24 weekend, 24 piloti, 10 scuderie, 2659 punti, 30 sessioni.

Simulazione delle chiamate UI con un sostituto minimale di Streamlit, senza rendering: esecuzione dei due moduli dashboard su stagione, Sprint, filtri senza risultati e confronti vuoti; profilo Bearman, tutte le 10 scuderie e un team con zero punti nelle Sprint. Serializzati 85 grafici Plotly. Controllati i segnaposti e il markup dei profili. Questo non è un test end-to-end: avvio Streamlit, comportamento reale dei widget, rendering dei PNG e del CSS, layout su risoluzioni diverse e compatibilità esatta con le versioni richieste non sono stati verificati. La v2 è stata validata dall'utente sul suo computer; la v3 richiede ancora una prova visiva locale. Il progetto è descrittivo e non dimostra causalità o strategie ottimali.

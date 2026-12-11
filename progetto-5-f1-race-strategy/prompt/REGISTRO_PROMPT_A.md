# Registro dei prompt - Parte A

## Metodologia

Gli esperimenti vengono condotti in una conversazione
separata da quella utilizzata per lo sviluppo del progetto.

Gli output sono valutati secondo otto criteri qualitativi
definiti prima dell'esecuzione degli esperimenti.

## Modello generativo

- Piattaforma: ChatGPT.
- Modello specifico: GPT-6.
- Modalita di ragionamento: Medium.
- Data degli esperimenti: 06/12/2026.

## ER-01 - Zero-shot prompting

### Obiettivo

Generare uno schema E-R partendo da una richiesta generale.

### Risultato

- 5 entita.
- Gestione corretta dei cambi di scuderia.
- Introduzione dell'entita associativa RISULTATO.
- Mancata rappresentazione delle Sprint.
- Attributi non completamente aderenti al dataset.

### Valutazione

- Soddisfatti: 4/8.
- Parzialmente soddisfatti: 3/8.
- Non soddisfatti: 1/8.

### Decisione

Contestualizzare il prompt fornendo la struttura
effettiva dei dati e i requisiti progettuali.

## ER-02 - Contestualizzazione

### Obiettivo

Adattare lo schema E-R al dataset F1DB 2024.

### Tecniche

- Fornitura del contesto.
- Specificita delle istruzioni.
- Raffinamento iterativo.

### Risultato

- 3 entita fondamentali.
- 1 entita associativa.
- Eliminazione dell'entita STAGIONE.
- Identificazione autonoma della chiave composta.
- Corretta rappresentazione delle Sprint.
- Attributi corrispondenti ai CSV.

### Criticita residue

- Codifica delle sessioni non corrispondente ai CSV.
- Interpretazione dei punti mancanti.
- Descrizione imprecisa di GARA.laps.
- Gestione delle metriche non disponibili nelle Sprint.

### Valutazione

- Soddisfatti: 6/8.
- Parzialmente soddisfatti: 2/8.
- Non soddisfatti: 0/8.

### Decisione

Fornire un feedback correttivo basato sulle verifiche
effettuate sul dataset.

## ER-03 - Feedback correttivo

### Obiettivo

Correggere le imprecisioni residue mantenendo
invariata la struttura concettuale.

### Tecniche

- Raffinamento iterativo.
- Feedback umano.
- Specificazione dei vincoli.

### Risultato

- 3 entita fondamentali.
- 1 entita associativa.
- 3 relazioni binarie.
- 30 attributi.
- Codifica corretta delle sessioni.
- Gestione corretta dei punti mancanti.
- Correzione del significato di GARA.laps.
- Limitazione delle metriche GP alle sessioni pertinenti.

### Valutazione

- Soddisfatti: 8/8.
- Parzialmente soddisfatti: 0/8.
- Non soddisfatti: 0/8.

### Decisione

Adottare ER-03 come schema definitivo.

## Confronto complessivo

| Esperimento | Soddisfatti | Parziali | Non soddisfatti |
|---|---:|---:|---:|
| ER-01 | 4 | 3 | 1 |
| ER-02 | 6 | 2 | 0 |
| ER-03 | 8 | 0 | 0 |

## Limiti metodologici

La valutazione e' qualitativa e riferita ai criteri
definiti per questo specifico progetto.

Gli esperimenti sono sequenziali e non indipendenti.

Non e' possibile isolare il contributo individuale
di ogni modifica apportata ai prompt.

La chiave composta e' stata individuata autonomamente
dal modello in ER-02.

Le correzioni semantiche di ER-03 derivano invece
dal feedback fornito dal gruppo.

## Conservazione degli esperimenti

I prompt integrali e gli output originali sono da
conservare nelle cartelle dei rispettivi esperimenti.

I diagrammi definitivi costituiscono rielaborazioni
grafiche dello schema validato e non devono essere
confusi con gli output originali.


## Griglia di valutazione comparativa

Legenda:
S = Soddisfatto
P = Parzialmente soddisfatto
N = Non soddisfatto

| Criterio | ER-01 | ER-02 | ER-03 |
|---|---|---|---|
| C1 - Pertinenza delle entita | S | S | S |
| C2 - Attributi e identificativi | P | P | S |
| C3 - Correttezza delle relazioni | S | S | S |
| C4 - Correttezza delle cardinalita | S | S | S |
| C5 - Rappresentazione GP e Sprint | N | S | S |
| C6 - Cambi di scuderia | S | S | S |
| C7 - Coerenza con il dataset | P | P | S |
| C8 - Semplicita dello schema | P | S | S |

## Evidenze sperimentali

Per ciascun esperimento sono conservati:

- prompt.txt: istruzioni originali.
- output.md: risposta integrale del modello.
- schema.png: diagramma originale generato dal modello.

Le evidenze sono disponibili nelle cartelle:

- prompt/parte_a/ER-01
- prompt/parte_a/ER-02
- prompt/parte_a/ER-03

Il modello utilizzato per tutti gli esperimenti e'
GPT-6 con livello di ragionamento Medium.


---

# Esperimenti di generazione delle dashboard

Data: 06/12/2026
Modello: GPT-6 Medium
Strumenti: Python, Pandas, Streamlit, Plotly

## Metodologia sperimentale

Gli esperimenti sono stati svolti mediante richieste
progressivamente piu dettagliate e feedback iterativo.

Il codice generato e stato sottoposto a verifiche
numeriche e funzionali, confrontando i risultati
con lo script indipendente verifica_kpi.py.

## Criteri di valutazione

- V1: Eseguibilita del codice.
- V2: Compatibilita con i CSV.
- V3: Correttezza e completezza dei KPI.
- V4: Gestione dei GP e delle Sprint.
- V5: Gestione dei valori mancanti.
- V6: Funzionamento dei filtri.
- V7: Completezza dei grafici.
- V8: Chiarezza e usabilita.
- V9: Leggibilita e commenti del codice.
- V10: Semplicita della soluzione.

## DASH-01 - Zero-shot prompting

Richiesta iniziale generica di generazione
di due dashboard.

Risultato:
- Applicazione funzionante.
- Calcoli principali corretti.
- Funzionalita analitiche incomplete.
- Filtri e grafici migliorabili.

Valutazione: 5 soddisfatti, 5 parziali.

## DASH-02 - Contestualizzazione

Introduzione dello schema dei dati, delle formule,
dei vincoli tecnici e dei requisiti funzionali.

Risultato:
- KPI completi.
- Gestione distinta di GP e Sprint.
- Supporto ai piloti multi-scuderia.
- Filtri e confronti multipli.
- Predisposizione degli assets grafici.

Valutazione: 9 soddisfatti, 1 parziale.

## DASH-03 - Feedback iterativo

Utilizzo degli screenshot della versione precedente
per migliorare l'organizzazione dell'interfaccia.

Risultato:
- Navigazione in tre schede.
- Profili individuali integrati.
- Quattro KPI generali dinamici.
- Supporto alle bandiere nazionali.
- Traduzione delle nazionalita.
- Miglioramento della disposizione dei grafici.

Valutazione: 9 soddisfatti, 1 parziale.

## DASH-03b - Feedback correttivo mirato

Correzione di due criticita rilevate durante
l'esecuzione locale.

Risultato:
- Inclusione automatica del profilo nei confronti.
- Eliminazione dei duplicati.
- GP rappresentati in viola.
- Sprint rappresentate in giallo ambra.

Valutazione: 9 soddisfatti, 1 parziale.

Il codice intermedio non e stato conservato
come versione autonoma.

## DASH-04 - Ottimizzazione grafica finale

Feedback basato sugli screenshot della dashboard
completa dei 64 assets.

Risultato:
- Ritratti ingranditi.
- Loghi e monoposto maggiormente visibili.
- Disposizione adattiva dei KPI.
- Conservazione delle funzionalita analitiche.

Valutazione finale: 10 soddisfatti, 0 parziali.

I test locali sono stati confermati dall'operatore.

## Tabella comparativa

| Esperimento | Soddisfatti | Parziali | Non soddisfatti |
|---|---:|---:|---:|
| DASH-01 | 5 | 5 | 0 |
| DASH-02 | 9 | 1 | 0 |
| DASH-03 | 9 | 1 | 0 |
| DASH-03b | 9 | 1 | 0 |
| DASH-04 | 10 | 0 | 0 |

## Generazione delle immagini

### IMG-01 - Monoposto

Generazione di dieci rappresentazioni sintetiche
delle monoposto della stagione 2024.

Tecnica: feedback iterativo.

Principali correzioni:
- Vista laterale.
- Orientamento verso destra.
- Sfondo sfumato nei colori della livrea.
- Eliminazione dei numeri dei piloti.
- Gestione delle generazioni duplicate.

### IMG-02 - Ritratti dei piloti

Generazione di 24 ritratti sintetici.

Tecnica: generazione mediante esempio stilistico
e feedback iterativo.

Principali correzioni:
- Uniformazione delle inquadrature.
- Correzione dei soggetti duplicati.
- Correzione delle associazioni pilota-scuderia.
- Introduzione dei loghi sullo sfondo.

## Considerazioni metodologiche

La maggiore specificita delle richieste e il feedback
umano hanno contribuito al miglioramento degli output.

La valutazione e qualitativa e non rappresenta
una misura statistica dell'accuratezza del modello.

Gli esperimenti sono sequenziali e non indipendenti.
Non consentono di isolare quantitativamente
l'effetto delle singole tecniche di prompting.

Le immagini generate possono contenere imprecisioni
nei volti, nelle livree e negli sponsor.

Gli assets grafici hanno finalita illustrative
e non intervengono nei calcoli analitici.


## DASH-05 - Ottimizzazione dell'interfaccia e dell'esperienza utente

- Data: 09/12/2026.
- Modello: GPT-6 Medium.
- Versione di partenza: DASH-04.
- Tecnica: feedback iterativo basato sull'utilizzo reale.
- Input: codice DASH-04, screenshot e requisiti correttivi.
- Output: tre moduli Python aggiornati.

### Obiettivo

Migliorare la leggibilita delle tabelle, la localizzazione
e l'organizzazione dei controlli, preservando la logica
analitica gia validata.

### Metodologia

Prima prototipazione nella chat di progetto, seguita
dalla formulazione di un prompt ufficiale nella chat
sperimentale, utilizzando DASH-04 come base.

### Risultato

- Traduzione dei 19 motivi di ritiro.
- Gestione grafica dei valori mancanti.
- Formattazione numerica.
- Pole position testuali.
- Navigazione mediante pulsanti.
- Selettori contestuali alle sezioni.
- Persistenza delle selezioni.
- Nuovi filtri temporali e pulsante di ripristino.

### Valutazione

V1-V10: tutti soddisfatti.

Il modello ha dichiarato 88 passaggi simulati
dell'interfaccia e 163 grafici Plotly serializzati.

Il collaudo locale e la successiva esecuzione del
verificatore indipendente hanno confermato il mantenimento
dei risultati numerici di riferimento.

La valutazione e qualitativa, non statistica.

### Limitazioni

Possibile ordinamento lessicografico delle colonne
numeriche convertite in testo per mostrare i trattini.
Nessuna misurazione quantitativa delle prestazioni.

### Materiale archiviato

- parte_a/DASH-05/prompt.txt
- parte_a/DASH-05/output.md
- parte_a/DASH-05/valutazione.md
- parte_a/DASH-05/codice/
- parte_a/DASH-05/dashboard_scuderie.png
- parte_a/DASH-05/dashboard_confronti_piloti.png

Versione approvata e integrata nel progetto principale.


## DASH-05b - Rifiniture grafiche finali

- Data: 11/12/2026.
- Modello: GPT-6 Medium.
- Versione di partenza: DASH-05.
- Tecnica: feedback iterativo correttivo.
- Input: tre moduli Python e screenshot delle criticita.
- Output: tre moduli Python aggiornati.

### Requisiti

1. Allineamento del nome e del logo della scuderia.
2. Eliminazione della descrizione superflua.
3. Formattazione dei tooltip con massimo due decimali.
4. Sostituzione del logo Ferrari monocromatico.

### Risultato sperimentale

Tre requisiti su quattro soddisfatti dal modello.

Il logo Ferrari non e stato reperito dal modello ed e
stato acquisito mediante una successiva ricerca assistita
e convertito in PNG dall'operatore.

Risultato finale dopo supervisione umana: 4/4.

### Validazione

Collaudo locale completato.
Compilazione Python senza errori.
Nessuna incompatibilita rilevata da pip check.
Risultati del verificatore indipendente invariati.

Modifiche ai tre moduli principali:
33 righe aggiunte e 15 rimosse.

### Materiale archiviato

- parte_a/DASH-05b/prompt.txt
- parte_a/DASH-05b/output.md
- parte_a/DASH-05b/valutazione.md
- parte_a/DASH-05b/codice/
- parte_a/DASH-05b/dashboard_allineamento_scuderia.png
- parte_a/DASH-05b/dashboard_contributi_piloti.png
- parte_a/DASH-05b/dashboard_logo_ferrari.png

Versione approvata e integrata nel progetto principale.


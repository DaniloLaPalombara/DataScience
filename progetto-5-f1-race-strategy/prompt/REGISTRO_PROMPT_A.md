# Registro dei prompt - Parte A

**Aggiornamento 18/12/2026:** il percorso principale richiesto è ora la generazione diretta di quattro dashboard, descritta nella nuova sezione finale. Le sezioni precedenti conservano lo storico del software e degli asset.

## Stato del registro – 11/12/2026

Il percorso documentato comprende 3 esperimenti E-R, 8 esperimenti dashboard e 2 percorsi di generazione grafica. La versione integrata corrente è DASH-05c. Le sezioni seguenti conservano i risultati storici; i criteri C1–C8 riguardano il modello E-R, V1–V10 le dashboard fino a DASH-05b. DASH-05c ha una valutazione specifica distinta. La configurazione GPT-6 Medium è documentata per gli esperimenti testuali fino a DASH-05b, non verificata separatamente per DASH-05c.

## Metodologia E-R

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
| DASH-05 | 10 | 0 | 0 |
| DASH-05b (versione integrata) | 10 | 0 | 0 |

DASH-05b: l'output generativo soddisfa 3 dei 4 requisiti correttivi specifici; il quarto è completato con intervento umano. DASH-05c è valutato separatamente su tre requisiti, senza attribuzione retroattiva di un punteggio V1–V10.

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



## DASH-05c – Revisione grafica incrementale

- Data: 11/12/2026.
- Versione di partenza: DASH-05b (commit di audit `8d5ccad`).
- Modello: ChatGPT; configurazione specifica non verificata separatamente.
- Tecnica: feedback visivo, raffinamento iterativo e specificazione dei vincoli.

### Obiettivo e contesto

La revisione accademica ha evidenziato la necessità di leggere direttamente i valori delle barre anche negli screenshot statici e di distinguere i piloti con lo stesso colore di scuderia nel grafico partenza-arrivo. Il prompt richiede esplicitamente di mantenere invariati dati, KPI, filtri, logica e funzionalità. Il nome inizialmente proposto DASH-06 è stato sostituito da DASH-05c, denominazione dell'output sperimentale. I file originali sono stati recuperati dalla directory iniziale e copiati nel worktree di revisione.

### Estratto autentico del prompt

> NON devi modificare calcoli, dataset, KPI, filtri, struttura logica o comportamento dell’app.
>
> Devi fare SOLO una revisione grafica mirata.

Il prompt completo è in `parte_a/DASH-05c/prompt.txt`.

### Risultato e valutazione

| Requisito specifico | Esito nei casi osservati |
|---|---|
| Etichette numeriche nei confronti multipli | Soddisfatto |
| Etichette numeriche GP/Sprint | Soddisfatto |
| Marcatori distintivi nel grafico partenza-arrivo | Soddisfatto |

Il modello ha restituito un solo file, `dashboard_piloti.py`, modificando la funzione condivisa `confronti()`. I colori, la diagonale e l'orientamento degli assi rimangono invariati. Sono previsti 24 simboli, con dimensione aumentata dei punti. La formattazione dei conteggi è intera, quella della posizione media a due decimali. L'output dichiara 72 grafici serializzati mediante simulazione Streamlit (Pandas 2.2.3, Plotly 6.5.2); non si tratta di 72 test indipendenti nel browser.

### Verifica e decisione

Quattro schermate reali confermano le etichette dei confronti e delle sessioni, nonché la distinzione cerchio/quadrato fra Verstappen e Pérez. Il diff dopo l'integrazione riguarda esclusivamente `confronti()`; compilazione e `pip check` non hanno mostrato errori e il verificatore KPI ha restituito i valori precedenti. Nessuna differenza Git per `dati/`, `gestione_dati.py` e `requirements.txt` rispetto a `8d5ccad`. La versione viene approvata per i tre requisiti specifici nei casi osservati. La leggibilità con tutti i soggetti contemporaneamente non è stata dimostrata; non viene attribuito un nuovo 10/10 V1–V10.

### Materiale archiviato

- `parte_a/DASH-05c/prompt.txt` e `output.md`: testi originali recuperati.
- `parte_a/DASH-05c/valutazione.md`: valutazione specifica.
- `parte_a/DASH-05c/codice/`: snapshot sperimentale.
- `parte_a/DASH-05c/01_confronto_piloti.png`, `02_marcatori_red_bull.png`, `03_confronto_scuderie.png`, `04_grafici_scuderie.png`: collaudo visivo.

La versione DASH-05c è integrata nell'applicazione principale del worktree di revisione. Le precedenti versioni e gli output originali vengono conservati. La nuova relazione di Persona A è separata dalla relazione comune; la Parte B non è coinvolta.


## Generazione diretta delle dashboard – 18/12/2026

Il testo dell'annuncio Learn, fornito dall'operatore ([trascrizione](CONSEGNA_GENERATIVE_AI.md)), richiede immagini di dashboard per ciascuna entità. Il lavoro precedente resta documentato quale approfondimento software complementare (DASH-05c). La Parte A non attribuisce a sé i risultati del simulatore, di competenza della Persona B.

La chat sperimentale separata, esterna al progetto Data Science, è stata utilizzata per le nove richieste DASH-IMG: piattaforma ChatGPT, modalità Instant concordata (configurazione esatta e backend di generazione immagini non verificati indipendentemente). Sono conservate 16 immagini ricevute in formato WebP, senza modifica dei pixel da parte di questa revisione, con hash e nomi di provenienza nel [manifest](parte_a/DASH-IMG_MANIFEST.tsv). Si tratta delle copie condivise nella chat di valutazione, non di un export nativo completo della chat sperimentale. I prompt ufficiali sono riportati dai messaggi di progettazione e dai testi disponibili; eventuali differenze di formattazione rispetto al messaggio inviato non sono verificate. Le risposte testuali sono riportate solo quando fornite; il resto degli output è costituito dalle immagini.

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
| [DASH-IMG-01](parte_a/DASH-IMG-01/valutazione.md) | Zero-shot contestualizzato con diagrammi | 4 | Feedback su schema, attributi, numeri |
| [DASH-IMG-02](parte_a/DASH-IMG-02/valutazione.md) | Feedback correttivo | 4 | Introdurre CSV reali |
| [DASH-IMG-03](parte_a/DASH-IMG-03/valutazione.md) | Contestualizzazione con CSV | 2 | Una immagine corretta per PILOTA e un collage errato; scomporre |
| [DASH-IMG-04a](parte_a/DASH-IMG-04a/valutazione.md) | Una dashboard, KPI espliciti | 1 | PILOTA approvata, 15/15 valori |
| [DASH-IMG-04b](parte_a/DASH-IMG-04b/valutazione.md) | Una dashboard, KPI espliciti | 1 | SCUDERIA approvata, 17/17 valori |
| [DASH-IMG-04c](parte_a/DASH-IMG-04c/valutazione.md) | Una dashboard, valori espliciti | 1 | GARA approvata, Top 10 corretta, nessuna Sprint |
| [DASH-IMG-04d](parte_a/DASH-IMG-04d/valutazione.md) | Una dashboard, valori e record espliciti | 1 | KPI e record corretti, riquadro tecnico da sostituire |
| [DASH-IMG-04d.1](parte_a/DASH-IMG-04d.1/valutazione.md) | Feedback di pertinenza | 1 | Disponibilità dei punti corretta |
| [DASH-IMG-04d.2](parte_a/DASH-IMG-04d.2/valutazione.md) | Feedback di usabilità | 1 | Tabella con nomi leggibili; approvazione RISULTATO |

Totale: 9 richieste, 16 immagini (il collage è un solo file). I [valori di riferimento verificati](parte_a/DASH-IMG_RIFERIMENTI.md) consentono il confronto con le immagini. Le fasi sono sequenziali e non indipendenti; la scomposizione del compito e l'esplicitazione dei valori sono introdotte insieme, non si misura l'effetto causale separato. Le immagini non vengono ricostruite o ritoccate retroattivamente.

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


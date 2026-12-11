# Valutazione DASH-05

**Data:** 09/12/2026

**Modello:** GPT-6 Medium

**Tecnica:** Prompt Engineering iterativo basato sul feedback dell'utente.

**Versione di partenza:** DASH-04.

## Obiettivo

Migliorare l'usabilità e la leggibilità delle dashboard senza alterare la logica analitica precedentemente validata.

## Metodologia

Le criticità sono state individuate durante l'utilizzo reale dell'applicazione.

Una prima fase di prototipazione è stata svolta nella chat di progetto. Successivamente è stato formulato un prompt completo, eseguito nella chat sperimentale utilizzando il codice originale di DASH-04.

L'output generato è stato archiviato separatamente e sottoposto a collaudo locale.

## Miglioramenti ottenuti

- Traduzione dei 19 motivi di ritiro.
- Rappresentazione dei valori mancanti mediante trattini.
- Visualizzazione dei punti mancanti come zero.
- Eliminazione dei decimali superflui.
- Rappresentazione testuale delle pole position.
- Navigazione mediante pulsanti.
- Selettori contestuali alle sezioni.
- Conservazione delle selezioni durante la navigazione.
- Selezione dei round mediante numero e nome del GP.
- Ripristino automatico dei filtri.
- Rendering della sola sezione attiva.

## Valutazione

| Criterio                    | Esito       |
| --------------------------- | ----------- |
| V1 - Eseguibilità           | Soddisfatto |
| V2 - Compatibilità dati     | Soddisfatto |
| V3 - Correttezza KPI        | Soddisfatto |
| V4 - Gestione GP e Sprint   | Soddisfatto |
| V5 - Valori mancanti        | Soddisfatto |
| V6 - Filtri                 | Soddisfatto |
| V7 - Grafici                | Soddisfatto |
| V8 - Usabilità              | Soddisfatto |
| V9 - Leggibilità del codice | Soddisfatto |
| V10 - Semplicità            | Soddisfatto |

**Risultato:** 10 soddisfatti, 0 parzialmente soddisfatti, 0 non soddisfatti.

## Verifiche

Il modello ha dichiarato di aver effettuato 88 passaggi simulati dell'interfaccia, serializzato 163 grafici Plotly e verificato la copertura dei 19 motivi di ritiro.

Tali verifiche simulate sono distinte dal successivo collaudo reale dell'applicazione, completato dall'utente nel proprio ambiente locale.

Gli screenshot archiviati documentano la nuova barra laterale, il profilo della scuderia McLaren e la sezione dei confronti multipli.

## Limitazioni

Le colonne numeriche convertite in testo per rappresentare i valori mancanti possono presentare un ordinamento lessicografico.

Non sono state effettuate misurazioni quantitative delle prestazioni dell'interfaccia.

La valutazione rimane qualitativa e riferita ai requisiti del progetto.

## Conclusioni

DASH-05 dimostra come il feedback umano successivo all'utilizzo del software possa guidare ulteriori iterazioni di Prompt Engineering, migliorando l'esperienza utente senza modificare le funzionalità analitiche esistenti.

La versione è approvata per l'integrazione nel progetto principale.

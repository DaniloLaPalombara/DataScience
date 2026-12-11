# Valutazione DASH-05c

**Data:** 11/12/2026

**Versione di partenza:** DASH-05b

**Tecnica:** raffinamento iterativo mediante feedback visivo e specificazione dei vincoli.

## Obiettivo

Migliorare la leggibilità delle visualizzazioni interattive e delle relative rappresentazioni statiche destinate alla relazione accademica, mantenendo invariati i dati, gli indicatori, le funzionalità e l'identità grafica dell'applicazione.

## Valutazione dei requisiti specifici

| Requisito                                                     | Esito       |
| ------------------------------------------------------------- | ----------- |
| Etichette numeriche nei grafici dei confronti multipli        | Soddisfatto |
| Etichette numeriche nella distribuzione dei punti GP e Sprint | Soddisfatto |
| Marcatori distintivi nel grafico partenza-arrivo              | Soddisfatto |

Tutti e tre i requisiti specifici sono stati soddisfatti nelle schermate esaminate.

## Modifiche implementate

È stato modificato esclusivamente il modulo dashboard_piloti.py, intervenendo sulla funzione confronti(), condivisa dalle dashboard dei piloti e delle scuderie.

Le etichette numeriche sono state aggiunte mediante le proprietà native di Plotly, senza modificare i valori analitici sottostanti.

Nel grafico a dispersione sono stati introdotti simboli distintivi per separare visivamente anche piloti appartenenti alla medesima scuderia.

Non sono state introdotte nuove dipendenze.

## Verifica dell'output generativo

Il modello ha dichiarato di aver verificato e serializzato 72 grafici utilizzando Pandas 2.2.3, Plotly 6.5.2 e una simulazione delle chiamate Streamlit.

Tali controlli sono distinti dalle verifiche indipendenti e dal successivo collaudo visivo effettuato dall'operatore.

## Collaudo locale

Le schermate acquisite durante il collaudo confermano:

- Presenza delle etichette numeriche nei confronti.
- Conservazione della palette GP e Sprint.
- Conservazione dei punteggi di riferimento.
- Presenza di marcatori circolari e quadrati per Verstappen e Pérez.
- Conservazione della diagonale di riferimento.
- Conservazione dell'orientamento dell'asse verticale.
- Conservazione dell'identità grafica dell'applicazione.

## Risultati numerici osservati

| Soggetto        | Punti totali |  GP | Sprint |
| --------------- | -----------: | --: | -----: |
| Max Verstappen  |          437 | 399 |     38 |
| Lando Norris    |          374 | 344 |     30 |
| Charles Leclerc |          356 | 327 |     29 |
| Sergio Pérez    |          152 | 138 |     14 |
| McLaren         |          666 | 609 |     57 |
| Ferrari         |          652 | 595 |     57 |
| Red Bull        |          589 | 537 |     52 |

I valori osservati coincidono con i risultati precedentemente validati.

## Limitazioni

Le schermate documentano confronti con un numero limitato di soggetti. Non dimostrano l'assenza di sovrapposizioni delle etichette in tutte le possibili configurazioni.

La conservazione complessiva dei risultati analitici deve essere verificata anche dopo l'integrazione nel progetto principale.

## Conclusioni

L'esperimento evidenzia l'utilità di un prompt circoscritto, basato su criticità visive effettivamente osservate e accompagnato da vincoli espliciti di conservazione delle funzionalità.

Il risultato costituisce un miglioramento incrementale della versione DASH-05b, non una riprogettazione dell'applicazione.

La versione viene approvata dal punto di vista grafico per la successiva integrazione e validazione conclusiva.

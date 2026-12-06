# Football Transfer Network Analysis

Università Politecnica delle Marche – Corso di Data Science

Progetto 2 – Social Network Analysis

*Bozza iniziale, 6 dicembre 2026*

## 1. Introduzione
La Social Network Analysis (SNA) studia le relazioni tra entità attraverso gli strumenti della teoria dei grafi. Nel mercato calcistico, il trasferimento di un calciatore stabilisce una relazione direzionale tra la società di provenienza e quella di destinazione. L'aggregazione di queste relazioni permette di studiare il mercato non soltanto attraverso le singole operazioni, ma anche attraverso la struttura complessiva delle connessioni tra società.

L'obiettivo del progetto è individuare le società maggiormente centrali, distinguere l'ampiezza delle loro relazioni dall'intensità dei trasferimenti e studiare le strutture e le comunità della rete. L'analisi sarà realizzata in Python mediante NetworkX, utilizzando una sola tipologia di nodi e una sola tipologia di archi.

## 2. Dataset
Il dataset selezionato è contenuto nel file `football_transfers_data.csv`, di dimensione pari a 60.222.838 byte. L'intestazione comprende 48 variabili, relative ai calciatori, alle società di provenienza e destinazione, ai campionati, alle informazioni temporali e alle caratteristiche economiche dei trasferimenti.

Per la costruzione della rete assumono particolare importanza gli identificativi delle società (`source_club_id`, `target_club_id`), accompagnati dalle rispettive denominazioni. I campi temporali e la chiave del trasferimento saranno utilizzati per i controlli di qualità. I primi record mostrano trasferimenti gratuiti, prestiti e rientri da prestiti: la loro gestione sarà definita nella fase di preprocessing.

La fonte di acquisizione indicata è Zenodo (https://doi.org/10.5281/zenodo.17921143). La descrizione completa della fonte, la copertura temporale, il numero di osservazioni e la licenza saranno verificati prima di consolidare il capitolo.

## 3. Metodologia proposta
La rete sarà rappresentata come un grafo orientato e pesato $G=(V,E,w)$, dove $V$ rappresenta le società calcistiche, $E$ le coppie ordinate di società collegate da almeno un trasferimento valido e $w(i,j)$ il numero di tali trasferimenti dalla società $i$ alla società $j$. Gli identificativi dei club consentiranno di distinguere le entità indipendentemente da eventuali variazioni nelle denominazioni, previa verifica della loro coerenza.

Il numero di archi rappresenta quindi il numero di relazioni direzionali distinte, mentre la somma dei pesi rappresenta il numero di trasferimenti inclusi nella rete. La scelta delle metriche terrà conto della differenza tra frequenza e distanza.

## Riferimenti preliminari
- Domenico Ursino, *Corso di Data Science – Parte IX: Social Network Analysis*, A.A. 2025/2026.
- Consegna ufficiale dei progetti del corso di Data Science.
- Dataset selezionato: https://doi.org/10.5281/zenodo.17921143 (metadati bibliografici da verificare).

I capitoli relativi a preprocessing, risultati strutturali, centralità, comunità e conclusioni saranno completati dopo le rispettive elaborazioni e verifiche.

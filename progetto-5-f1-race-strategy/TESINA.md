# F1 Race Strategy & Performance Analyzer

## Progetto 5 - Prompt Engineering

Universita Politecnica delle Marche

Corso di Data Science

## 1. Introduzione

## 2. Obiettivi del progetto

## 3. Fondamenti teorici

### 3.1 Generative AI

### 3.2 Large Language Models

### 3.3 Prompt Engineering

### 3.4 Valutazione degli output generativi

## 4. Parte A - Schema E-R e dashboard

### 4.1 Descrizione del dataset

Per la realizzazione della Parte A del progetto e' stato
selezionato F1DB (Open Source Formula 1 Database), una
fonte di dati strutturati relativa alla storia della
Formula 1.

L'analisi e' stata circoscritta alla stagione 2024,
in modo da utilizzare un campionato completo e
mantenere la complessita' del progetto coerente
con i suoi obiettivi principali.

A partire dai file originali sono state selezionate
le informazioni relative ai piloti, alle scuderie,
alle gare e ai rispettivi risultati.

Il dataset elaborato comprende 24 piloti, 10 scuderie,
24 Gran Premi e 6 gare Sprint, per un totale di 599
osservazioni, di cui 479 relative ai Gran Premi e
120 alle Sprint.

I risultati delle due tipologie di gara sono stati
integrati mediante un attributo identificativo della
sessione, mantenendo la distinzione tra GP e Sprint.

Particolare attenzione e' stata dedicata alla gestione
dei valori mancanti. L'assenza di una posizione finale
numerica puo' infatti dipendere da un ritiro, da una
mancata partenza o da una squalifica.

Una sostituzione indiscriminata dei valori mancanti
con zero avrebbe alterato il significato delle
statistiche prodotte dalle dashboard.

La correttezza delle aggregazioni dei punti e' stata
verificata confrontando i risultati ottenuti con le
classifiche finali presenti nella stessa fonte.

Sono state riscontrate 24 corrispondenze su 24 per
i piloti e 10 su 10 per le scuderie.

Tale verifica garantisce la coerenza interna delle
aggregazioni rispetto ai dati di riferimento utilizzati.

Il dataset cosi' ottenuto rappresenta la base per
la progettazione dello schema E-R e per gli esperimenti
di generazione delle dashboard mediante Prompt
Engineering.

Fonte: https://github.com/f1db/f1db


### 4.2 Progettazione dello schema E-R

### 4.3 Definizione delle dashboard

### 4.4 Tecniche di Prompt Engineering

### 4.5 Evoluzione dei prompt

### 4.6 Valutazione degli output

### 4.7 Risultati finali

## 5. Parte B - Simulatore di strategie di gara

### 5.1 Requisiti del software

### 5.2 Modello matematico

### 5.3 Generazione del codice

### 5.4 Interfaccia grafica

### 5.5 Evoluzione dei prompt

### 5.6 Test e validazione

### 5.7 Risultati delle simulazioni

## 6. Limiti del progetto

## 7. Conclusioni

## 8. Bibliografia e sitografia


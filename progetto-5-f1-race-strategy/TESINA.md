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

La progettazione dello schema Entita-Relazione
e' stata affrontata attraverso un processo iterativo
di Prompt Engineering.

L'obiettivo non era soltanto ottenere un modello
concettuale corretto, ma anche valutare l'influenza
della formulazione delle istruzioni sulla qualita
degli output generativi.

Sono stati realizzati tre esperimenti sequenziali.

Nel primo esperimento, denominato ER-01, e' stato
utilizzato un prompt zero-shot contenente una
descrizione generale dell'obiettivo.

Il modello ha prodotto uno schema composto da cinque
entita, individuando correttamente piloti, scuderie,
gare e risultati.

Tuttavia, la soluzione non rappresentava le Sprint
e introduceva alcuni attributi non presenti nei dati
elaborati.

Nel secondo esperimento, ER-02, il prompt e' stato
arricchito con la struttura effettiva dei CSV,
i requisiti applicativi e i vincoli progettuali.

Il modello ha eliminato l'entita STAGIONE e ha
individuato autonomamente una chiave composta
in grado di distinguere i risultati dei Gran Premi
da quelli delle Sprint.

Sono rimaste alcune imprecisioni relative alla
codifica delle sessioni, al significato degli
attributi e alla gestione dei valori mancanti.

Nel terzo esperimento, ER-03, sono state comunicate
al modello le criticita riscontrate mediante la
verifica dei dati.

Il feedback correttivo ha permesso di ottenere
uno schema coerente con i requisiti stabiliti.

Il modello definitivo comprende tre entita
fondamentali, PILOTA, SCUDERIA e GARA, e una
entita associativa, RISULTATO.

Quest'ultima rappresenta la prestazione di un
pilota, per una determinata scuderia, durante
una specifica sessione di gara.

L'identificativo composto e' costituito dagli
attributi raceId, driverId e sessionType.

La presenza dell'attributo sessionType permette
di distinguere un Gran Premio dalla relativa Sprint.

L'associazione della scuderia al singolo risultato
consente inoltre di rappresentare correttamente
eventuali cambi di squadra durante la stagione.

![Schema E-R concettuale](risultati/schema_er/schema_concettuale.png)

![Schema relazionale](risultati/schema_er/schema_relazionale.png)

Lo schema e' stato verificato rispetto ai dati
effettivamente disponibili, controllando unicita
degli identificativi, integrita referenziale,
attributi obbligatori e coerenza delle Sprint.

### Valutazione degli esperimenti E-R

| Esperimento | Soddisfatti | Parziali | Non soddisfatti |
|---|---:|---:|---:|
| ER-01 | 4 | 3 | 1 |
| ER-02 | 6 | 2 | 0 |
| ER-03 | 8 | 0 | 0 |

Gli esperimenti evidenziano come la progressiva
introduzione del contesto e del feedback umano
abbia migliorato l'aderenza degli output ai
requisiti del progetto.

La valutazione e' di natura qualitativa e non
rappresenta una misura generale dell'accuratezza
del modello generativo.

Inoltre, trattandosi di esperimenti sequenziali,
non e' possibile isolare il contributo delle
singole modifiche apportate ai prompt.

Il processo conferma l'importanza della verifica
umana nella progettazione assistita dalla
Generative AI.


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



### Progettazione delle dashboard e validazione preliminare

Prima della generazione del codice mediante
Prompt Engineering sono stati definiti i requisiti
funzionali e grafici delle due dashboard.

La prima dashboard e' dedicata alle prestazioni
dei piloti, mentre la seconda analizza i risultati
delle scuderie e il contributo dei singoli piloti.

Per entrambe sono previsti filtri interattivi,
indicatori prestazionali e grafici comparativi.

Sono state selezionate le librerie Pandas,
Streamlit e Plotly, rispettivamente per
l'elaborazione dei dati, la realizzazione
dell'interfaccia e la visualizzazione interattiva.

Prima della generazione delle dashboard e' stato
realizzato uno script indipendente di verifica
numerica basato sulla libreria standard Python.

Questo approccio permette di confrontare i risultati
prodotti dal codice generato dall'AI con valori
di riferimento ottenuti attraverso una diversa
implementazione.

Sono stati inoltre stabiliti dieci criteri
qualitativi di valutazione, riguardanti la
correttezza, la funzionalita, la completezza
e la leggibilita del software generato.

Dal punto di vista grafico si prevede l'integrazione
delle fotografie dei piloti, dei loghi delle
scuderie e delle immagini delle monoposto 2024.

L'acquisizione delle immagini e la verifica dei
relativi diritti di riutilizzo costituiscono
attivita ancora da completare.


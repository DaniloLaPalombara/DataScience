# **Formula 1 Performance Analytics 2024 — Versione 2.0**

Ho realizzato la seconda versione dell'applicazione, riorganizzando il codice secondo la struttura richiesta e migliorando la gestione dei dati, i filtri, le classifiche, i profili individuali e i confronti interattivi.

Il progetto mantiene esclusivamente Python, Pandas, Streamlit e Plotly come tecnologie principali, senza introdurre database, servizi esterni o modelli di machine learning.

## **1. Download del progetto**

## **Formula1_Analytics_2024_v2.zip**

Progetto completo · Codice commentato in italiano · CSV originali · Configurazione · Documentazione

Scarica la versione 2.0 completa⁠

### **Download dei singoli file**

Se preferisci integrare direttamente i file nel progetto che hai già sul computer, puoi scaricarli singolarmente.

| File                    | Download |
| ----------------------- | -------- |
| `app.py`                | Scarica⁠ |
| `gestione_dati.py`      | Scarica⁠ |
| `dashboard_piloti.py`   | Scarica⁠ |
| `dashboard_scuderie.py` | Scarica⁠ |
| `config.toml`           | Scarica⁠ |
| `requirements.txt`      | Scarica⁠ |
| `README.md`             | Scarica⁠ |

## **2. Struttura del progetto**

Ho rispettato l'organizzazione delle directory che hai specificato.

**progetto-5-f1-race-strategy/**

**parte_a_dashboard/**

app.py

gestione_dati.py

dashboard_piloti.py

dashboard_scuderie.py

**dati/**

elaborati/

gare.csv

piloti.csv

scuderie.csv

risultati.csv

**assets/**

drivers/

constructors/

cars/

**.streamlit/**

config.toml

requirements.txt

README.md

I CSV inclusi nello ZIP sono copie identiche degli originali. Non ho modificato o sovrascritto gli script indipendenti di verifica della versione precedente.

## **3. Organizzazione logica dell'applicazione**

L'architettura separa l'elaborazione dei dati dall'interfaccia grafica, rendendo il progetto più facile da comprendere, modificare e spiegare durante l'esame.

| Modulo                  | Responsabilità                                                 |
| ----------------------- | -------------------------------------------------------------- |
| `app.py`                | Avvio, navigazione, filtri globali e configurazione grafica    |
| `gestione_dati.py`      | Caricamento, validazione, elaborazione e aggregazione dei dati |
| `dashboard_piloti.py`   | Dashboard piloti e componenti grafici condivisi                |
| `dashboard_scuderie.py` | Dashboard scuderie e contributi individuali                    |

## **4. Schema E-R implementato**

Lo schema E-R richiesto viene rispettato anche durante l'integrazione dei quattro CSV.

La chiave primaria composta di RISULTATO è:

```
["raceId", "driverId", "sessionType"]
```

I join utilizzano il parametro Pandas:

```
validate="many_to_one"
```

Questo consente di controllare che ogni risultato abbia una sola corrispondenza nelle rispettive tabelle anagrafiche, evitando moltiplicazioni accidentali delle righe.

Un pilota non viene associato permanentemente a una scuderia.

### **Caso concreto: Oliver Bearman**

Durante l'analisi dei CSV è emerso che Bearman ha rappresentato sia Ferrari sia Haas.

### **Oliver Bearman — Contributi nella stagione 2024**

# **7 punti totali**

Ferrari

**6 punti**

Haas

**1 punto**

Valori calcolati direttamente dai CSV allegati.

La nuova applicazione attribuisce correttamente questi punti alle rispettive scuderie e prevede la visualizzazione di entrambi i loghi e delle rispettive monoposto nel profilo del pilota.

## **5. Design delle dashboard**

Ho mantenuto il tema scuro, con accenti rossi e colori distintivi delle scuderie.

**Palette grafica generale**

Sfondo

\#101218

Schede

\#1C2029

Accento

\#E10600

Testo

\#F1F3F5

**Palette indicativa delle scuderie 2024**

Ferrari

Red Bull

McLaren

Mercedes

Aston Martin

Alpine

Williams

RB

Haas

Kick Sauber

Per i piloti che hanno rappresentato più scuderie nell'intervallo selezionato viene utilizzato un colore neutro, evitando attribuzioni arbitrarie.

### **Dashboard piloti**

Di seguito una rappresentazione indicativa dell'organizzazione dei KPI, non uno screenshot dell'applicazione eseguita.

## **F1 PERFORMANCE ANALYTICS**

2024 / DRIVER PERFORMANCE

Asset locale

PROFILO PILOTA

# **Max Verstappen**

Red Bull Racing

Nazionalità: Paesi Bassi

Punti totali

# **437**

Vittorie GP

# **9**

Podi GP

# **14**

Pole position GP

# **8**

Posizione media GP

# **—**

Ritiri GP

# **1**

#### **Sezioni di analisi**

Classifica per punti

Andamento cumulativo

Confronto partenza e arrivo

Distribuzione GP e Sprint

Confronto multiplo dei piloti

Anteprima concettuale del layout. Nell'app tutti i valori vengono calcolati dinamicamente.

### **Dashboard scuderie**

## **F1 PERFORMANCE ANALYTICS**

2024 / CONSTRUCTOR PERFORMANCE

PROFILO SCUDERIA

# **McLaren**

Stagione 2024

Monoposto 2024

Punti totali

# **666**

Posizione per punti

# **1°**

Vittorie GP

# **6**

Podi GP

# **21**

Pole position GP

# **8**

Ritiri GP

# **0**

#### **Contributi individuali**

Lando Norris

374 pt

56.16% dei punti della scuderia

Oscar Piastri

292 pt

43.84% dei punti della scuderia

Anteprima concettuale del layout.

## **6. Principali funzioni di elaborazione**

Tutte le funzioni principali sono contenute in `gestione_dati.py`, che può essere utilizzato anche indipendentemente da Streamlit.

| Funzione          | Descrizione                                                       |
| ----------------- | ----------------------------------------------------------------- |
| `carica_dati()`   | Legge i CSV, verifica le chiavi e costruisce il dataset integrato |
| `filtra()`        | Seleziona round e tipologie di sessione                           |
| `indicatori()`    | Calcola dinamicamente i KPI                                       |
| `classifica()`    | Genera la classifica competitiva per punti                        |
| `cumulata()`      | Calcola l'evoluzione cronologica dei punti                        |
| `distribuzione()` | Separa i punti GP da quelli Sprint                                |
| `contributi()`    | Calcola punti e percentuali individuali per scuderia              |
| `colori()`        | Assegna i colori ai soggetti analizzati                           |
| `colonne()`       | Identifica le colonne da utilizzare in funzione dell'entità       |

### **Gestione dei KPI**

| Indicatore          | Criterio di calcolo                        |
| ------------------- | ------------------------------------------ |
| Punti totali        | Somma dei punti delle sessioni selezionate |
| Vittorie GP         | `positionNumber == 1` nei GP               |
| Podi GP             | `positionNumber` compreso tra 1 e 3 nei GP |
| Pole position GP    | `polePosition == True` nei GP              |
| Posizione media GP  | Media delle posizioni numeriche nei GP     |
| Ritiri GP           | `positionText == "DNF"` nei GP             |
| Posizione per punti | Ranking competitivo decrescente            |

I valori mancanti vengono conservati nel dataset. Solamente nelle aggregazioni dei punti vengono trattati come zero.

I KPI GP non disponibili vengono visualizzati come **N/D**, anche quando sono selezionate esclusivamente le Sprint.

### **Classifica competitiva**

Per gestire le parità viene utilizzata questa istruzione:

```
t["Posizione"] = t["Punti totali"].rank(    method="min",    ascending=False).astype("Int64")
```

Esempio illustrativo:

| Posizione | Pilota   | Punti |
| --------- | -------- | ----- |
| 1         | Pilota A | 100   |
| 2         | Pilota B | 80    |
| 2         | Pilota C | 80    |
| 4         | Pilota D | 50    |

La classifica generale dipende esclusivamente dai filtri temporali e di sessione, non dalle selezioni individuali dei profili o dei confronti.

### **Andamento cumulativo**

La nuova implementazione separa GP e Sprint anche quando appartengono allo stesso round.

Pilota A

Pilota B

Esempio illustrativo del funzionamento della cumulata.

Se l'utente seleziona un intervallo a partire dal round 5, i punti dei primi quattro round non vengono inclusi. La cumulata parte esplicitamente da zero e conserva il totale raggiunto anche quando un pilota non partecipa a una sessione successiva.

## **7. Gestione delle 44 immagini**

# **24**

**Fotografie piloti**

assets/drivers/

# **10**

**Loghi scuderie**

assets/constructors/

# **10**

**Monoposto**

assets/cars/

Le directory sono già predisposte nello ZIP. Non ho scaricato, generato o inserito immagini artificiali.

La funzione `immagine()` costruisce automaticamente il percorso a partire dall'identificativo presente nei CSV:

```
percorso = ASSETS / tipo / f"{ident}.png"
```

Se l'immagine non esiste, viene visualizzato un segnaposto.

Max Verstappen

Immagine non disponibile

Red Bull

Immagine non disponibile

Monoposto 2024

Immagine non disponibile

Non è necessario aspettare l'acquisizione delle immagini per utilizzare il progetto.

## **8. Differenze rispetto alla prima versione**

| Caratteristica         | Versione 1            | Versione 2                           |
| ---------------------- | --------------------- | ------------------------------------ |
| Architettura           | Due moduli principali | Quattro moduli dedicati              |
| Tema                   | Scuro                 | Scuro con schede KPI uniformi        |
| Schema E-R             | Integrazione di base  | Controlli espliciti sulle chiavi     |
| Filtro round           | Presente              | Presente                             |
| Filtro GP/Sprint       | Non completo          | Dedicato                             |
| Pole position          | Non presente nei KPI  | Presente                             |
| Classifica competitiva | Non esplicita         | Ranking 1, 2, 2, 4                   |
| Profili individuali    | Essenziali            | Estesi                               |
| Fotografie piloti      | Assenti               | Supportate                           |
| Loghi scuderie         | Assenti               | Supportati                           |
| Monoposto              | Assenti               | Supportate                           |
| Piloti multi-scuderia  | Gestione di base      | Profili e colori dedicati            |
| Cumulata               | Per round             | Per singola sessione                 |
| Contributi dei piloti  | Punti assoluti        | Punti e percentuale                  |
| KPI non disponibili    | Gestione parziale     | N/D esplicito                        |
| Percorsi               | Relativi              | Relativi alla root tramite `pathlib` |

## **9. Procedura di esecuzione in VS Code**

Dal momento che la prima versione funziona già sul tuo computer, puoi mantenere l'ambiente virtuale esistente, se contiene le versioni richieste.

### **Passaggio 1 — Apri la cartella principale**

In VS Code seleziona:

```
File → Apri cartella → progetto-5-f1-race-strategy
```

### **Passaggio 2 — Attiva l'ambiente virtuale**

Se è già presente:

```
.\.venv\Scripts\Activate.ps1
```

Altrimenti crealo:

```
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### **Passaggio 3 — Controlla le versioni**

```
python --version
python -m pip show pandas streamlit plotly
```

Le versioni richieste sono:

| Tecnologia | Versione |
| ---------- | -------- |
| Python     | 3.12.10  |
| Pandas     | 3.1.2    |
| Streamlit  | 1.68.0   |
| Plotly     | 7.2.0    |

Il file `requirements.txt` contiene esattamente:

```
pandas==3.1.2
streamlit==1.68.0
plotly==7.2.0
```

Se necessario, installa le dipendenze:

```
python -m pip install -r requirements.txt
```

### **Passaggio 4 — Avvia l'applicazione**

Dalla directory principale del progetto:

```
python -m streamlit run parte_a_dashboard/app.py
```

Apri quindi [http://localhost:8501](http://localhost:8501?utm_source=chatgpt.com).

È importante avviare Streamlit dalla directory principale affinché venga caricata correttamente la configurazione del tema.

## **10. Verifiche effettivamente eseguite**

Ho eseguito i controlli sui quattro CSV reali, non su dati simulati.

Risultati elaborati

# **599**

Combinazioni di filtri testate

# **24**

Risultati duplicati

# **0**

Compilazione dei quattro file Python

Validazione delle chiavi primarie

Validazione della chiave primaria composta

Controllo delle chiavi esterne

Conservazione dei 599 risultati dopo i join

Conservazione dei 311 valori mancanti dei punti

Conservazione dei 120 pit stop mancanti delle Sprint

Conversione degli attributi booleani

Calcolo delle 24 pole position GP

Gestione distinta degli stati DNF, DNS e DSQ

Gestione di Bearman come pilota multi-scuderia

Classifica competitiva per punti

KPI GP non disponibili durante le Sprint

Cumulata iniziale uguale a zero

Ordine cronologico Sprint-GP

Coerenza dei punti cumulativi finali

Percentuali dei contributi individuali

Gestione delle percentuali con denominatore zero

Serializzazione dei grafici Plotly base a barre e linee

Identità dei quattro CSV rispetto agli originali

Integrità dell'archivio ZIP

Sono stati inoltre verificati alcuni risultati prestazionali di riferimento.

Primo pilota per punti

**Max Verstappen**

# **437 pt**

Prima scuderia per punti

**McLaren**

# **666 pt**

### **Stati dei risultati conservati**

DNF

46

DNS

3

DSQ

2

Conteggio nell'intero dataset, comprendente GP e Sprint.

## **11. Limitazioni e verifiche non effettuate**

Per rispettare la tua richiesta di non dichiarare controlli che non sono stati realmente eseguiti, preciso che l'ambiente a mia disposizione contiene versioni differenti da quelle del tuo progetto.

| Tecnologia | Ambiente di verifica |
| ---------- | -------------------- |
| Python     | 3.13.5               |
| Pandas     | 2.2.3                |
| Plotly     | 6.5.2                |
| Streamlit  | Non installato       |

Avvio effettivo dell'applicazione Streamlit

Verifica visiva delle due dashboard

Interazione effettiva con tutti i widget

Rendering delle 44 immagini reali

Compatibilità con le versioni esatte richieste

Disponibilità delle versioni richieste nei repository dei pacchetti

Il codice è completo e la parte di elaborazione dati ha superato i controlli effettuati. La verifica end-to-end dell'interfaccia rimane da eseguire sul tuo ambiente.

Le principali decisioni progettuali che ho preso autonomamente sono l'utilizzo del grigio neutro per i piloti multi-scuderia, l'inserimento di un punto iniziale a zero nelle cumulate e la condivisione delle funzioni grafiche tra le dashboard per evitare duplicazioni di codice.

Ho mantenuto il progetto volutamente semplice, senza aggiungere ulteriori livelli di astrazione o funzionalità estranee all'obiettivo universitario.

**Scarica Formula 1 Performance Analytics 2024 — Versione 2.0⁠**

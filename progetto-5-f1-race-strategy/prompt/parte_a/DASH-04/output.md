# **Formula 1 Analytics — Aggiornamento 3.2**

Ho effettuato l'ultima ottimizzazione grafica partendo dalla versione 3.1. Sono stati modificati **soltanto due file Python**, senza intervenire sulla logica di elaborazione dei dati.

## **1. Download dei file modificati**

**app.py**

Dimensioni delle immagini, layout dei profili e griglie adattive CSS.

Scarica app.py⁠

**dashboard_piloti.py**

Aggiornamento della funzione condivisa per la visualizzazione dei KPI.

Scarica dashboard_piloti.py⁠

Sostituisci entrambi i file nella cartella `parte_a_dashboard/`.

Non è necessario sostituire `dashboard_scuderie.py`, perché utilizza già i componenti grafici condivisi. Non devi modificare gli assets, reinstallare librerie o aggiornare altri file.

## **2. Modifiche grafiche**

### **Dimensioni delle immagini**

| Elemento                         | Versione 3.1 | Versione 3.2         |
| -------------------------------- | ------------ | -------------------- |
| Ritratto principale del pilota   | 155 px       | **250 px**           |
| Logo nel profilo pilota          | 65 px        | **110 px**           |
| Logo nel profilo scuderia        | 65 px        | **180 px**           |
| Monoposto                        | 100 px       | **180 px**           |
| Ritratto nelle schede contributi | 105 px       | **160 px**           |
| Larghezza massima monoposto      | 480 px       | **100% disponibile** |
| Arrotondamento immagini          | Assente      | 8 px                 |
| Bandiere                         | 28 × 18 px   | Invariate            |

Le dimensioni indicate rappresentano quelle massime dei riquadri. Le immagini mantengono le proprie proporzioni originali mediante `object-fit: contain`, senza ritagli o deformazioni.

### **Dashboard piloti**

- Ritratto principale più grande e maggiormente valorizzato.
- Logo della scuderia più visibile.
- Monoposto più grande, senza il precedente limite di larghezza di 480 px.
- Distribuzione adattiva degli elementi del profilo.
- Schede delle scuderie affiancate quando lo spazio lo consente, oppure sovrapposte ordinatamente nel caso di piloti come Oliver Bearman.

### **Dashboard scuderie**

- Logo principale sensibilmente ingrandito.
- Maggiore spazio dedicato alla monoposto.
- Ritratti dei piloti più grandi nelle schede dei contributi.
- Disposizione adattiva delle schede, anche in presenza di tre o più piloti.
- Conservazione di bandiere, punti, percentuali, barre dei contributi, tabella e grafico.

## **3. Nuova griglia adattiva dei KPI**

Ho sostituito la precedente griglia automatica con una griglia che ammette esclusivamente configurazioni equilibrate.

Le soglie dipendono dalla **larghezza effettivamente disponibile nell'area dei contenuti**, considerando quindi anche la presenza della barra laterale.

### **Simulazione della nuova griglia**

Larghezza disponibile

**560 px**

Area strettaArea larga

### **McLaren**

2 colonne × 3 righe

Punti totali

# **666**

Posizione per punti

# **1**

Vittorie GP

# **6**

Podi GP

# **21**

Pole position GP

# **8**

Ritiri GP

# **0**

Simulazione illustrativa: sposta il cursore per osservare la disposizione dei sei indicatori.

| Larghezza disponibile | Colonne | Righe |
| --------------------- | ------- | ----- |
| Da 960 px             | 6       | 1     |
| Da 580 a 959 px       | 3       | 2     |
| Da 340 a 579 px       | 2       | 3     |
| Inferiore a 340 px    | 1       | 6     |

La disposizione sbilanciata **5+1 non è più prevista**.

Le quattro schede riepilogative generali mantengono una griglia adattiva separata.

## **4. Funzionalità conservate**

Formule e calcolo dei KPI

Classifiche competitive

Filtri temporali e di sessione

Inclusione automatica del profilo nei confronti

Eliminazione delle duplicazioni nei confronti

Tre schede di navigazione per dashboard

Gestione dei piloti multi-scuderia

Contributi individuali e relative percentuali

Fotografie, monoposto, loghi e bandiere

Segnaposto per gli assets mancanti

Tema scuro e colori dinamici delle scuderie

Dipendenze e versioni delle librerie

Palette delle sessioni invariata

**GP**

\#A78BFA

**Sprint**

\#FBBF24

## **5. Verifiche effettivamente eseguite**

File compilati

# **2/2**

Grafici serializzati

# **482**

Larghezze testate nel browser

# **9**

| Verifica                                                | Esito    |
| ------------------------------------------------------- | -------- |
| Compilazione dei file Python                            | Superata |
| Confronto strutturale con il codice 3.1                 | Superata |
| Simulazione dei profili dei piloti e delle scuderie     | Superata |
| Modalità GP, Sprint ed entrambe                         | Superata |
| Inclusione automatica nei confronti                     | Superata |
| Palette GP e Sprint                                     | Superata |
| Profilo multi-scuderia di Bearman                       | Superata |
| Profilo Haas con più di due piloti                      | Superata |
| Gestione degli assets mancanti                          | Superata |
| Griglia adattiva dei KPI                                | Superata |
| Conservazione delle proporzioni delle immagini di prova | Superata |

### **Verifica grafica tramite Chromium**

Questa volta ho potuto eseguire anche un test effettivo del markup HTML e del CSS nel browser Chromium, indipendentemente da Streamlit.

280 px

1 colonne&#x20;

340 px

2 colonne&#x20;

580 px

3 colonne&#x20;

900 px

3 colonne&#x20;

960 px

6 colonne&#x20;

1200 px

6 colonne&#x20;

Il confronto strutturale del codice Python ha inoltre confermato che:

- In `app.py` è cambiato esclusivamente il blocco CSS.
- In `dashboard_piloti.py` è cambiata esclusivamente la funzione grafica `schede()`.

## **6. Limitazioni delle verifiche**

Non ho a disposizione i tuoi 64 assets originali, pertanto i test sulle proporzioni sono stati effettuati utilizzando gli screenshot forniti come immagini di prova in memoria, senza modificare o generare assets.

Streamlit non è installato nell'ambiente di verifica. I test funzionali sono stati quindi eseguiti simulando i widget, mentre i test CSS sono stati effettuati direttamente in Chromium.

Rimane da verificare la resa definitiva dell'interfaccia con Streamlit e con tutte le immagini presenti sul tuo computer.

Per avviare la versione aggiornata utilizza il consueto comando:

```
python -m streamlit run parte_a_dashboard/app.py
```

**Nessuna modifica ai dati, agli assets, alle dipendenze o alle funzionalità analitiche.**

# **DASH-05 — Ottimizzazione dell'interfaccia e dell'esperienza utente**

Ho completato l'aggiornamento utilizzando **esclusivamente i file contenuti in&#x20;**`DASH-04_base.zip`**&#x20;come base di sviluppo**, senza incorporare eventuali modifiche preliminari mostrate negli screenshot.

Sono stati modificati soltanto i tre moduli Python previsti.

## **1. Download dell'aggiornamento**

## **DASH-05.zip**

3 file Python completi · Codice commentato in italiano

Scarica DASH-05.zip⁠

L'archivio contiene esclusivamente:

**app.py**

Barra laterale, navigazione e filtri globali.

**dashboard_piloti.py**

Formattazione delle tabelle, localizzazione, stato dei widget e dashboard piloti.

**dashboard_scuderie.py**

Navigazione delle scuderie e formattazione dei contributi individuali.

Non è stato rigenerato l'intero progetto.

## **2. Modifiche alle tabelle**

Ho introdotto una funzione condivisa, `prepara_tabella()`, che crea una copia del DataFrame ed esegue tutte le trasformazioni necessarie esclusivamente per la visualizzazione.

| Valore o indicatore          | DASH-04             | DASH-05           |
| ---------------------------- | ------------------- | ----------------- |
| Punti mancanti nei risultati | None                | 0                 |
| Posizione di partenza        | 2.000000            | 2                 |
| Posizione di arrivo mancante | None                | —                 |
| Giri pilota                  | 56.000000           | 56                |
| Pit stop mancanti            | None                | —                 |
| Pole ottenuta                | Casella selezionata | **POLE** in viola |
| Pole non ottenuta            | Casella vuota       | —                 |
| Motivo del ritiro            | Collision           | Collisione        |
| Posizione media              | Decimali variabili  | Due decimali      |
| Percentuali                  | Decimali variabili  | Due decimali + %  |
| DNF, DNS, DSQ                | Sigle originali     | Sigle originali   |

### **Esempio della nuova rappresentazione**

**Risultati dettagliati — Nico Hülkenberg**

| Round | Gran Premio  | Sessione | Arrivo | Stato | Punti | Pit stop |
| ----- | ------------ | -------- | ------ | ----- | ----- | -------- |
| 1     | Bahrain      | GP       | 16     | 16    | 0     | 3        |
| 2     | Saudi Arabia | GP       | 10     | 10    | 1     | 1        |
| 3     | Australia    | GP       | 9      | 9     | 2     | 2        |
| 4     | Japan        | GP       | 11     | 11    | 0     | 3        |
| 5     | China        | SPRINT   | 19     | 19    | 0     | —        |
| 5     | China        | GP       | 10     | 10    | 1     | 2        |
| 6     | Miami        | SPRINT   | 7      | 7     | 2     | —        |
| 8     | Monaco       | GP       | —      | DNF   | 0     | 0        |

— = dato non disponibile o non applicabile. Punti mancanti visualizzati come zero.

Rappresentazione illustrativa delle modifiche, non screenshot dell'applicazione aggiornata.

### **Pole position**

La colonna booleana viene trasformata in una colonna testuale esclusivamente nella copia destinata alla tabella.

| Sessione | Condizione        | Partenza | Pole position |
| -------- | ----------------- | -------- | ------------- |
| GP       | Pole ottenuta     | 1        | **POLE**      |
| GP       | Pole non ottenuta | 2        | —             |
| SPRINT   | Non applicabile   | 1        | —             |

Per applicare il colore `#A78BFA` e il grassetto viene utilizzato Pandas Styler, senza introdurre nuove dipendenze esplicite.

Il calcolo delle pole position rimane invariato in `gestione_dati.py`.

### **Traduzione dei motivi di ritiro**

19 motivi su 19 verificati

Ho inserito esattamente il dizionario italiano fornito nella richiesta e verificato che copra tutti i motivi presenti nei CSV allegati.

Se in futuro dovesse comparire un motivo non riconosciuto, il programma conserverà il testo originale.

### **Ordinamento numerico delle tabelle**

Ho adottato una soluzione che preserva l'ordinamento numerico dove possibile.

- Le colonne numeriche prive di valori mancanti mantengono il proprio tipo numerico.
- Le colonne numeriche contenenti valori mancanti vengono convertite in testo nella sola copia di visualizzazione, per garantire la rappresentazione mediante il trattino.
- Le colonne delle percentuali e delle posizioni medie utilizzano due decimali.

**Limitazione tecnica:** nelle colonne convertite in testo, l'ordinamento tramite intestazione potrebbe essere lessicografico anziché numerico. Ho preferito questa soluzione perché la personalizzazione del segnaposto delle celle numeriche nulle mediante Styler non è stata verificata nella versione Streamlit richiesta.

I DataFrame analitici conservano integralmente tipi e valori originali.

## **3. Riorganizzazione delle sezioni**

Ho sostituito `st.tabs()` con `st.segmented_control()` e una struttura condizionale.

La differenza fondamentale è che adesso viene eseguito il codice della sola sezione attiva.

PilotiScuderie

# **Piloti · Prestazioni 2024**

Profilo individualeClassifica generaleConfronti multipli

Soggetto di riferimentoOliver Bearman

Piloti aggiuntivi da confrontare

Oliver Bearman

Max Verstappen

Lando Norris

Charles Leclerc

Oscar Piastri

Indicatore da confrontarePunti totali

**Soggetti inclusi nei grafici**

Oliver Bearman

Riferimento

Max Verstappen

Lando Norris

Simulazione interattiva della nuova organizzazione. Puoi cambiare profilo, passare ai confronti e tornare indietro per osservare il comportamento previsto.

| Controllo                 | Profilo | Classifica | Confronti |
| ------------------------- | ------- | ---------- | --------- |
| Selettore individuale     |         | —          |           |
| Selettore aggiuntivi      | —       | —          |           |
| Indicatore da confrontare | —       | —          |           |
| Profilo grafico e KPI     |         | —          | —         |
| Classifica generale       | —       |            | —         |
| Grafici comparativi       | —       | —          |           |

Questa modifica elimina i controlli superflui e riduce anche la quantità di grafici e componenti che Streamlit deve costruire a ogni aggiornamento.

## **4. Nuova barra laterale**

La barra laterale è stata riprogettata utilizzando esclusivamente componenti nativi Streamlit, integrati con il CSS già presente in `app.py`.

# **F1 ANALYTICS**

STAGIONE 2024

DASHBOARDPilotiScuderie

## **Filtri globali**

TIPO DI SESSIONEEntrambe le sessioniSolo GPSolo Sprint

Dal round1 · Bahrain

Al round24 · Abu Dhabi

Round compresi nell'intervallo: 24 Ripristina filtri

Fonte: F1DB · CSV locali · stagione 2024

Anteprima interattiva del comportamento della barra laterale.

Nell'applicazione effettiva, i nomi dei Gran Premi e i numeri dei round sono ricavati direttamente dal dataset integrato, senza utilizzare un calendario inserito manualmente.

Quando viene selezionato un round iniziale superiore al precedente round finale, quest'ultimo viene automaticamente aggiornato. Inoltre, il menu del round finale contiene soltanto le opzioni valide.

Il pulsante **Ripristina filtri** modifica esclusivamente l'intervallo temporale e il tipo di sessione, senza cambiare dashboard o sezione attiva.

## **5. Nuova gestione dello stato dell'interfaccia**

Uno degli aspetti principali dell'aggiornamento riguarda il comportamento di `st.session_state`.

Streamlit può eliminare automaticamente lo stato associato a un widget quando questo non viene più visualizzato. Per evitare che il cambio di sezione comporti la perdita delle selezioni, ho distinto le chiavi permanenti dalle chiavi temporanee dei widget.

Esempi delle chiavi utilizzate:

| Chiave permanente    | Chiave del widget            |
| -------------------- | ---------------------------- |
| `pilota_profilo`     | `_widget_pilota_profilo`     |
| `pilota_confronto`   | `_widget_pilota_confronto`   |
| `pilota_metrica`     | `_widget_pilota_metrica`     |
| `scuderia_profilo`   | `_widget_scuderia_profilo`   |
| `scuderia_confronto` | `_widget_scuderia_confronto` |
| `scuderia_metrica`   | `_widget_scuderia_metrica`   |

### **Funzioni introdotte**

| Funzione                 | Responsabilità                                     |
| ------------------------ | -------------------------------------------------- |
| `salva_scelta()`         | Salva il valore del widget nella chiave permanente |
| `scelta_persistente()`   | Ripristina e valida le selezioni                   |
| `normalizza_selezioni()` | Rimuove le selezioni non più disponibili           |
| `sezione_attiva()`       | Gestisce la navigazione tra le tre sezioni         |
| `barra_laterale()`       | Costruisce i controlli globali                     |
| `ripristina_filtri()`    | Ripristina i valori iniziali dei filtri            |
| `aggiorna_inizio()`      | Garantisce la validità dell'intervallo             |
| `vista_dettaglio()`      | Prepara la localizzazione dei risultati            |
| `prepara_tabella()`      | Gestisce tipi numerici e valori mancanti           |

Il soggetto di riferimento è condiviso tra profilo individuale e confronti multipli. Le selezioni aggiuntive rimangono memorizzate anche quando il relativo widget non è visibile.

L'inclusione automatica senza duplicazioni continua a utilizzare:

```
list(dict.fromkeys([profilo, *aggiuntivi]))
```

Non è stato introdotto alcun componente JavaScript esterno.

## **6. Verifiche effettivamente eseguite**

File compilati

# **3/3**

Passaggi simulati dell'interfaccia

# **88**

Grafici Plotly serializzati

# **163**

Traduzioni verificate

# **19/19**

CSV modificati

# **0/4**

Pole GP riconosciute

# **24**

### **6.1 Verifiche numeriche sui CSV originali**

Tutti i valori di riferimento forniti nella richiesta sono stati ricalcolati sui dati contenuti in DASH-04.

| Indicatore            | Atteso | Ottenuto | Esito |
| --------------------- | ------ | -------- | ----- |
| Weekend               | 24     | 24       |       |
| Piloti                | 24     | 24       |       |
| Scuderie              | 10     | 10       |       |
| Risultati individuali | 599    | 599      |       |
| Punti complessivi     | 2.659  | 2.659    |       |
| Punti GP              | 2.443  | 2.443    |       |
| Punti Sprint          | 216    | 216      |       |

| Indicatore              | Atteso | Ottenuto |
| ----------------------- | ------ | -------- |
| Verstappen — Punti      | 437    | 437      |
| Verstappen — Vittorie   | 9      | 9        |
| Verstappen — Podi       | 14     | 14       |
| Verstappen — Pole       | 8      | 8        |
| McLaren — Punti         | 666    | 666      |
| McLaren — Vittorie      | 6      | 6        |
| McLaren — Podi          | 21     | 21       |
| McLaren — Pole          | 8      | 8        |
| Bearman — Punti Ferrari | 6      | 6        |
| Bearman — Punti Haas    | 1      | 1        |

Tutti i valori coincidono con quelli attesi.

### **6.2 Verifiche sulle tabelle**

Rappresentazione di None, NaN, pd.NA e stringhe vuote mediante trattino

Punti mancanti rappresentati come zero

Conservazione dei valori mancanti nel DataFrame originale

Posizioni finali mancanti rappresentate mediante trattino

Pit stop Sprint rappresentati mediante trattino

Conservazione distinta di DNF, DNS e DSQ

Traduzione dei 19 motivi di ritiro

Conservazione dei motivi non riconosciuti

Riconoscimento delle 24 pole position GP

Nessuna scritta POLE nelle Sprint

Generazione dello stile viola e grassetto mediante Pandas Styler

Formattazione degli interi e dei decimali

Percentuali mancanti per scuderie con zero punti

Ho inoltre confrontato il DataFrame originale prima e dopo le trasformazioni di visualizzazione, verificando che fosse rimasto identico.

### **6.3 Verifiche simulate dello stato dei widget**

Ho utilizzato un sostituto minimale di Streamlit che simula le callback, i rieseguimenti dell'applicazione e la rimozione delle chiavi dei widget non visualizzati.

| Verifica                                         | Esito simulazione |
| ------------------------------------------------ | ----------------- |
| Identificativi univoci dei widget                | Superata          |
| Conservazione del profilo durante la navigazione | Superata          |
| Conservazione delle selezioni aggiuntive         | Superata          |
| Conservazione dell'indicatore selezionato        | Superata          |
| Cambio dashboard e ritorno                       | Superata          |
| Selezioni non più disponibili                    | Superata          |
| Ripristino dei filtri                            | Superata          |
| Intervalli temporali validi                      | Superata          |
| Filtri senza risultati                           | Superata          |
| Controlli assenti nella classifica               | Superata          |
| Selettore aggiuntivi assente nel profilo         | Superata          |
| Inclusione automatica del riferimento            | Superata          |
| Eliminazione dei duplicati                       | Superata          |
| Selezione multipla vuota                         | Superata          |

### **6.4 Controllo delle regressioni**

Ho verificato anche la conservazione dei grafici, delle classifiche competitive, dei contributi individuali, delle cumulate con partenza da zero e della gestione dei profili multi-scuderia.

Il confronto strutturale con il codice originale ha confermato che le funzioni dedicate alle immagini, ai paesi, alle schede KPI e alla configurazione grafica Plotly sono rimaste invariate.

**GP**

\#A78BFA

**Sprint**

\#FBBF24

Anche la palette delle sessioni è stata verificata durante la serializzazione dei grafici.

**Il modulo&#x20;**`gestione_dati.py`**&#x20;e i quattro CSV sono rimasti identici byte per byte ai file contenuti nello ZIP originale.**

## **7. Limitazioni tecniche delle verifiche**

L'ambiente utilizzato per effettuare i controlli dispone delle seguenti versioni:

| Tecnologia | Versione del progetto | Ambiente di verifica |
| ---------- | --------------------- | -------------------- |
| Python     | 3.12.10               | 3.13.5               |
| Pandas     | 3.1.2                 | 2.2.3                |
| Streamlit  | 1.68.0                | Non installato       |
| Plotly     | 7.2.0                 | 6.5.2                |

Non ho modificato le dipendenze del progetto.

Restano da verificare mediante esecuzione locale:

- Il comportamento effettivo di `st.session_state` durante le interazioni nel browser.
- La visualizzazione del colore e del grassetto delle celle POLE in Streamlit.
- La resa cromatica dei pulsanti attivi della barra laterale.
- La compatibilità effettiva con le versioni esatte delle librerie richieste.
- La resa dei profili con tutti i 64 assets reali, non presenti nello ZIP allegato.

Gli 88 passaggi dell'interfaccia sono stati **test simulati, non esecuzioni reali nel browser**. Le verifiche numeriche, la compilazione Python, le trasformazioni Pandas e la serializzazione dei grafici Plotly sono invece state effettivamente eseguite.

## **8. Installazione e verifica locale**

Scarica DASH-05.zip⁠, estrai i tre file e sostituiscili nella cartella:

```
progetto-5-f1-race-strategy/
└── parte_a_dashboard/
    ├── app.py                 ← Sostituire
    ├── dashboard_piloti.py    ← Sostituire
    ├── dashboard_scuderie.py  ← Sostituire
    └── gestione_dati.py      ← Conservare
```

Non modificare gli assets, i CSV, la configurazione Streamlit o l'ambiente virtuale.

Avvia l'applicazione come di consueto:

```
.\.venv\Scripts\Activate.ps1
python -m streamlit run parte_a_dashboard/app.py
```

### **Checklist di collaudo DASH-05**

Puoi utilizzare questa checklist per documentare il prossimo esperimento di Prompt Engineering.

## **0 / 19 verifiche**

Collaudo locale nel browser

# **0%**

T01

Avvio corretto dell'applicazione

T02

Pulsanti Piloti e Scuderie funzionanti

T03

Colori dei pulsanti GP, Sprint ed entrambe le sessioni

T04

Menu round con numero e nome del GP

T05

Impossibilità di selezionare intervalli non validi

T06

Ripristino dei filtri senza cambio sezione

T07

Assenza del selettore aggiuntivi nel profilo

T08

Assenza dei selettori nella classifica

T09

Persistenza del profilo passando ai confronti

T10

Persistenza dei soggetti aggiuntivi

T11

Inclusione automatica di Oliver Bearman

T12

Gestione di selezioni non più disponibili

T13

Visualizzazione dei trattini e dei punti zero

T14

Scritta POLE viola e in grassetto

T15

Motivi di ritiro tradotti

T16

Numeri interi e percentuali formattate

T17

Conservazione dei profili e dei 64 assets

T18

Conservazione di tutti i grafici

T19

Corrispondenza dei KPI con DASH-04

&#x20;Copia esiti del collaudo

Azzera

## **9. Risultato dell'esperimento di Prompt Engineering**

DASH-05 rappresenta un'evoluzione orientata all'usabilità, non all'introduzione di nuove funzionalità analitiche.

| Problema emerso dall'utilizzo reale | Intervento                                   |
| ----------------------------------- | -------------------------------------------- |
| Valori None poco comprensibili      | Formattazione delle copie di visualizzazione |
| Decimali superflui                  | Formati numerici dedicati                    |
| Motivi di ritiro in inglese         | Localizzazione italiana                      |
| Caselle booleane delle pole         | Indicazione testuale POLE                    |
| Controlli visibili inutilmente      | Rendering della sola sezione attiva          |
| Possibile perdita delle selezioni   | Stato permanente separato dai widget         |
| Slider poco preciso                 | Menu dei round con nome del GP               |
| Radio button poco caratterizzanti   | Pulsanti nativi con colori distintivi        |
| Ripristino manuale dei filtri       | Pulsante dedicato                            |

L'aggiornamento ha superato le verifiche numeriche e le simulazioni effettuate, preservando la logica analitica di DASH-04. Il collaudo locale costituisce l'ultima fase necessaria per validare definitivamente il miglioramento dell'esperienza utente.

# **DASH-05c – Revisione grafica incrementale**

Ho applicato i tre miglioramenti richiesti utilizzando come base la versione **DASH-05b**, senza modificare la logica analitica dell'applicazione.

## **1. Download del file aggiornato**

**dashboard_piloti.py**

File Python completo, aggiornato e commentato in italiano.

Scarica dashboard_piloti.py⁠

È stato necessario modificare soltanto questo file, poiché `dashboard_scuderie.py` utilizza già la funzione condivisa `confronti()`.

Entrambe le dashboard beneficiano quindi automaticamente delle modifiche.

## **2. Modifiche grafiche effettuate**

Le seguenti anteprime sono illustrative e utilizzano valori di riferimento della stagione 2024. Non sono screenshot dell'applicazione eseguita.

### **Confronti multipli**

Ho aggiunto le etichette numeriche sopra le barre, utilizzando un colore chiaro per garantire il contrasto con lo sfondo scuro.

### **Confronto — Punti totali**

La modifica riguarda tutti gli indicatori selezionabili nei confronti.

| Indicatore         | Formato |
| ------------------ | ------- |
| Punti totali       | 437     |
| Vittorie GP        | 9       |
| Podi GP            | 14      |
| Pole position GP   | 8       |
| Ritiri GP          | 1       |
| Posizione media GP | 2,96    |

I valori analitici originali non vengono arrotondati: viene modificata esclusivamente la loro rappresentazione grafica.

### **Distribuzione punti GP e Sprint**

Ho aggiunto le etichette numeriche anche alle barre raggruppate delle sessioni, mantenendo la palette già approvata.

### **Distribuzione punti GP e Sprint**

GP

Sprint

Valori illustrativi della disposizione delle etichette.

Sono stati mantenuti:

- GP: viola `#A78BFA`.
- Sprint: ambra `#FBBF24`.
- Barre raggruppate.
- Valori interi.
- Tooltip già formattati in DASH-05b.
- Ordinamento e dati originali.

### **Marcatori distintivi nel grafico partenza e arrivo**

Ho aggiunto simboli differenti alle tracce dei piloti, oltre ai rispettivi colori.

### **Partenza e arrivo nei GP**

Verstappen

Norris

Leclerc

Distribuzione dei punti puramente illustrativa del nuovo sistema di marcatori.

Ho predisposto 24 simboli distintivi, sufficienti anche nel caso in cui vengano selezionati tutti i piloti della stagione.

La diagonale di riferimento e l'orientamento invertito dell'asse verticale sono rimasti invariati. Non sono state modificate le coordinate dei punti o la selezione dei risultati validi.

## **3. File e funzioni interessate**

| File                    | Stato      |
| ----------------------- | ---------- |
| `dashboard_piloti.py`   | Modificato |
| `dashboard_scuderie.py` | Invariato  |
| `app.py`                | Invariato  |
| `gestione_dati.py`      | Invariato  |
| CSV                     | Invariati  |
| Assets                  | Invariati  |
| Dipendenze              | Invariate  |

All'interno di `dashboard_piloti.py` è stata modificata **esclusivamente la funzione&#x20;**`confronti()`.

Per le etichette numeriche vengono utilizzate proprietà native di Plotly:

```
fig.update_traces(    texttemplate='%{y:.0f}',    textposition='outside',    textfont=dict(color='#F1F3F5', size=13),    cliponaxis=False)
```

Per la posizione media viene utilizzato il formato `'%{y:.2f}'`.

Non sono state introdotte nuove librerie.

## **4. Verifiche effettivamente eseguite**

File modificati

# **1**

Funzioni modificate

# **1**

Grafici verificati e serializzati

# **72**

| Verifica                                         | Esito    |
| ------------------------------------------------ | -------- |
| Compilazione Python                              | Superata |
| Confronto strutturale con DASH-05b               | Superata |
| Conservazione dei dati dei grafici               | Superata |
| Conservazione dell'ordinamento                   | Superata |
| Conservazione dei colori                         | Superata |
| Conservazione dei tooltip precedenti             | Superata |
| Conservazione della diagonale                    | Superata |
| Conservazione dell'orientamento degli assi       | Superata |
| Distinzione dei simboli anche con tutti i piloti | Superata |
| Modalità GP, Sprint ed entrambe                  | Superata |
| Identità del DataFrame prima e dopo i test       | Superata |
| Punti complessivi della stagione: 2659           | Superata |

Ho confrontato i grafici prodotti dalla versione DASH-05b con quelli della nuova versione, utilizzando i CSV reali.

**Limitazioni:** i test sono stati eseguiti con Pandas 2.2.3, Plotly 6.5.2 e una simulazione delle chiamate Streamlit. Non ho verificato il rendering effettivo nel browser. In particolare, la leggibilità e l'eventuale sovrapposizione delle etichette quando vengono selezionati molti soggetti richiedono un controllo visivo locale.

## **5. Installazione e collaudo locale**

Sostituisci esclusivamente il file:

```
parte_a_dashboard/dashboard_piloti.py
```

Avvia normalmente l'applicazione:

```
python -m streamlit run parte_a_dashboard/app.py
```

## **Checklist DASH-05c**

0/10 completati

Valori sulle barre del confronto piloti

Valori sulle barre del confronto scuderie

Posizione media con due decimali

Valori sulle barre GP e Sprint dei piloti

Valori sulle barre GP e Sprint delle scuderie

Palette GP e Sprint invariata

Marcatori differenti nel grafico partenza-arrivo

Diagonale e orientamento degli assi invariati

Leggibilità con selezioni multiple numerose

Assenza di regressioni rispetto a DASH-05b

&#x20;Copia esiti del collaudo

**Scarica il file completo aggiornato — dashboard_piloti.py⁠**

Non è necessario sostituire altri file o reinstallare le dipendenze.

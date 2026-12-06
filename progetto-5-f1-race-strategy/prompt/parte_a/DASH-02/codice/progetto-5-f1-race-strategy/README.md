# F1 Performance Analytics 2024 — versione 2

Applicazione universitaria di analisi descrittiva dei risultati F1 2024. Nessun database, servizio esterno o modello ML.

## Avvio (Windows / VS Code)

Aprire la cartella `progetto-5-f1-race-strategy` come workspace. Dal terminale PowerShell nella directory principale:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
python -m pip install -r requirements.txt
python -m streamlit run parte_a_dashboard/app.py
```

Il comando `python --version` deve riportare 3.12.10. Se si dispone già dell'ambiente richiesto, attivarlo senza ricrearlo. Il file requirements contiene esattamente le versioni richieste (Pandas 3.1.2, Streamlit 1.68.0, Plotly 7.2.0); la loro disponibilità e compatibilità non sono state verificate in questo ambiente. Aprire l'indirizzo locale indicato dal terminale (normalmente http://localhost:8501). Avviare dalla root affinché Streamlit legga `.streamlit/config.toml`. Arrestare con Ctrl+C.

Se si integra la versione 2 nel progetto esistente, copiare i quattro script in `parte_a_dashboard`, la configurazione e il README; conservare gli script indipendenti di verifica e i propri CSV. Lo ZIP contiene copie byte per byte dei quattro CSV forniti, utili per un avvio autonomo. Non contiene né sostituisce gli script di verifica precedenti.

## Struttura

```
progetto-5-f1-race-strategy/
  parte_a_dashboard/
    app.py
    gestione_dati.py
    dashboard_piloti.py
    dashboard_scuderie.py
  dati/elaborati/ (gare.csv, piloti.csv, risultati.csv, scuderie.csv)
  assets/drivers/
  assets/constructors/
  assets/cars/
  .streamlit/config.toml
  requirements.txt
  README.md
```

## Schema e funzioni

PILOTA, SCUDERIA e GARA hanno chiave primaria `id`. RISULTATO ha chiave primaria (`raceId`, `driverId`, `sessionType`) e tre chiavi esterne verso le anagrafiche. Ogni join è many-to-one e il numero di righe viene verificato. Il team viene sempre ricavato dal risultato, non dall'anagrafica del pilota.

- `carica_dati`: lettura, validazione chiavi, conversione booleana e numerica, join, ordinamento Sprint prima di GP. I giri della gara (`giri_gara`) sono separati dai giri del pilota (`laps`).
- `filtra`: intervallo inclusivo di round e sessioni.
- `indicatori`: somme dei punti, vittorie e podi GP, pole GP tramite booleano, posizione media GP sui valori numerici, DNF GP. KPI GP senza risultati GP = N/D. I valori mancanti originari restano tali, salvo gli zeri nelle aggregazioni dei punti.
- `classifica`: classifica competitiva con rank(method='min'), senza spareggi FIA. Tutti i soggetti con almeno un risultato nel periodo/sessioni selezionati.
- `cumulata`: inizia a zero, aggiunge i punti per sessione e conserva il totale anche se il soggetto non partecipa a una sessione. Non importa punti precedenti all'intervallo. Lo zero della griglia di aggregazione non è un risultato artificiale.
- `contributi`: punti e percentuale di ciascun pilota per la specifica scuderia; denominatore nullo = N/D.
- `dashboard_piloti`: profilo, immagini, sei KPI, classifica, confronto multiplo, cumulata, distribuzione GP/Sprint e scatter partenza/arrivo. Contiene anche le funzioni grafiche comuni.
- `dashboard_scuderie`: profilo del team, piloti presenti nei risultati filtrati, sei KPI, contributi e confronti.
- `app`: configurazione pagina, cache dei dati, filtri comuni e navigazione.

Le selezioni dei profili e dei confronti non modificano la classifica generale. Il confronto partenza/arrivo esclude coordinate mancanti; una posizione media più bassa indica un piazzamento migliore. La tabella dettagliata mantiene DNF, DNS, DSQ e i pit stop mancanti delle Sprint. I colori sono una palette indicativa 2024; i piloti multi-scuderia sono grigio neutro. Nomi e nazionalità derivano dai CSV (le nazionalità sono visualizzate tramite etichetta del paese originale).

## Assets locali

Inserire 24 fotografie, 10 loghi e 10 monoposto PNG, denominati esattamente come gli id nei CSV: `assets/drivers/max-verstappen.png`, `assets/constructors/red-bull.png`, `assets/cars/red-bull.png`. Le cartelle contengono solo .gitkeep. Nessuna immagine è stata scaricata o generata. In assenza di asset si visualizza una scheda con simbolo e nome. L'app non richiede connessioni a servizi esterni per i dati o le immagini.

## Differenze rispetto alla versione 1

Quattro moduli, percorsi relativi alla root, schema E-R esplicito, filtri sessione, pole position, N/D per KPI GP senza GP, ranking competitivo, cumulata distinta per sessione, profili e asset locali, contributi percentuali, gestione piloti multi-team, maggiore separazione tra calcolo e interfaccia. Nessun valore prestazionale predefinito.

## Verifiche effettive e limiti

Ambiente di verifica: Python 3.13.5, Pandas 2.2.3, Plotly 6.5.2; Streamlit assente. Compilazione dei quattro moduli riuscita. Caricamento dei 599 risultati senza perdita, 311 punti mancanti preservati, 120 pit stop Sprint mancanti preservati, stati DNF/DNS/DSQ invariati, 24 pole, Bearman con due team. Copie CSV identiche byte per byte. Verificate 24 combinazioni (due entità, quattro intervalli, tre scelte sessione): somme, ranking competitivo, N/D Sprint, cumulata iniziale/finale e ordine sessioni, percentuali contributi e serializzazione dei grafici base a barre e linee. Verificati 437 punti Verstappen e 666 McLaren; Bearman 6 Ferrari e 1 Haas. Non verificati: avvio Streamlit, interazione dei widget, rendering visivo e immagini effettive, compatibilità con le versioni esatte richieste. Nessuna pretesa di classifica FIA ufficiale. L'app è descrittiva e non inferisce causalità o strategia ottimale.

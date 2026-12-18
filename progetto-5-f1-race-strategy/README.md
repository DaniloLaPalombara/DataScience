# F1 Race Strategy & Performance Analyzer

**Progetto 5 – Data Science | Università Politecnica delle Marche**

Il progetto studia l'impiego della Generative AI mediante due casi d'uso: **generazione diretta di immagini di dashboard contestualizzate da uno schema E-R (Parte A)** e generazione di un software con interfaccia grafica (Parte B). Per la Parte A si utilizzano i dati F1DB della stagione 2024. Quattro immagini statiche rappresentano PILOTA, SCUDERIA, GARA e RISULTATO; nove richieste iterative e i relativi output sono conservati nel registro. Due dashboard Streamlit funzionanti sviluppate in precedenza (DASH-05c) costituiscono un approfondimento complementare.

## Dashboard generate direttamente (risultato principale Parte A)

- [PILOTA — Max Verstappen](prompt/parte_a/DASH-IMG-04a/dashboard_pilota.webp)
- [SCUDERIA — Red Bull Racing](prompt/parte_a/DASH-IMG-04b/dashboard_scuderia.webp)
- [GARA — Gran Premio d'Italia](prompt/parte_a/DASH-IMG-04c/dashboard_gara.webp)
- [RISULTATO — Stagione 2024](prompt/parte_a/DASH-IMG-04d.2/dashboard_risultato.webp)

[Annuncio specifico Learn (testo fornito)](prompt/CONSEGNA_GENERATIVE_AI.md) · [Registro sperimentale](prompt/REGISTRO_PROMPT_A.md) · [Riferimenti numerici](prompt/parte_a/DASH-IMG_RIFERIMENTI.md).

Le immagini sono prototipi statici, non interrogazioni live del dataset. La validazione riguarda i valori osservati; permane un limite nel grafico RISULTATO che confronta grandezze diverse su un unico asse.

## Organizzazione del lavoro

| Contributo | Responsabilità | Stato |
|---|---|---|
| Persona A | Modello E-R e relazionale, preparazione dei dati, KPI, dashboard e valutazione dei prompt | Immagini approvate il 18/12/2026; software DASH-05c complementare |
| Persona B | Simulatore Python con interfaccia grafica e verifica delle strategie | Contributo separato, non trattato in questa revisione |

Il completamento della Parte A non implica il completamento dell'intero Progetto 5.

## Dataset e approfondimento software

I CSV elaborati contengono 24 piloti, 10 scuderie, 24 weekend (24 GP e 6 Sprint) e 599 risultati individuali. L'applicazione offre profili, classifiche, confronti multipli, punti cumulativi, distribuzione GP/Sprint, analisi partenza-arrivo e contributi dei piloti alle scuderie. I filtri globali delimitano l'intervallo dei round e il tipo di sessione. Le classifiche adottano un ranking competitivo per punti, senza gli spareggi ufficiali FIA.

Fonte: [F1DB](https://github.com/f1db/f1db), dati CC BY 4.0; dettagli e provenienza in [FONTE_DATI.md](dati/FONTE_DATI.md).

## Installazione e avvio dell’applicazione complementare

Ambiente validato durante lo sviluppo: Windows, Python 3.12.10, Pandas 3.1.2, Streamlit 1.68.0, Plotly 7.2.0. I comandi seguenti partono dalla cartella `progetto-5-f1-race-strategy` del branch contenente il progetto.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run parte_a_dashboard/app.py
```

Aprire http://localhost:8501 nel browser (oppure l'indirizzo indicato da Streamlit). Se l'ambiente esiste già, non occorre ricrearlo. L'avvio diretto dell'interprete evita di modificare la politica di esecuzione PowerShell. I CSV elaborati e gli asset sono già nel repository; non è necessario scaricare i dati originali per utilizzare la dashboard.

Per ripetere il controllo indipendente dei KPI:

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe parte_a_dashboard/verifica_kpi.py
```

## Struttura del progetto

```text
progetto-5-f1-race-strategy/
├── parte_a_dashboard/     # applicazione, preparazione e verificatori
├── parte_b_simulatore/    # contributo di Persona B
├── dati/                  # fonte e CSV elaborati
├── assets/                # 64 immagini e documentazione delle fonti
├── prompt/                # registro, prompt, output e versioni sperimentali
├── risultati/             # schemi, KPI e screenshot della revisione
├── relazione/             # Word, PDF e figure della Parte A
├── TESINA_PARTE_A.md      # relazione accademica della Parte A
├── TESINA.md              # relazione comune, preservata
└── DOCUMENTAZIONE.md      # documentazione tecnica e storico
```

## Anteprima dell’applicazione complementare

![Profilo di Max Verstappen, schermata acquisita in DASH-05b; profili invariati in DASH-05c.](relazione/figure/profilo_verstappen_ritaglio.png)

## Relazione e materiale sperimentale

- [Relazione accademica aggiornata – Markdown](TESINA_PARTE_A.md). Versioni storiche precedenti alla generazione diretta: [Markdown DASH-05c](TESINA_PARTE_A_DASH-05c.md), [PDF](relazione/Tesina_Progetto5_ParteA.pdf) e [Word](relazione/Tesina_Progetto5_ParteA.docx), da non confondere con la revisione del 18/12/2026.
- [Documentazione tecnica](DOCUMENTAZIONE.md) e [registro dei prompt](prompt/REGISTRO_PROMPT_A.md).
- [Esperimento DASH-05c](prompt/parte_a/DASH-05c/valutazione.md), ultima revisione grafica del software.
- [Schema concettuale](risultati/schema_er/schema_concettuale_accademico.svg) e [schema relazionale](risultati/schema_er/schema_relazionale_accademico.svg).

I 64 asset comprendono 20 bandiere, 10 loghi, 10 monoposto e 24 ritratti. Ritratti e monoposto sono rappresentazioni illustrative generate con IA, non fotografie ufficiali. Le fonti sono documentate in `assets/`; i diritti di redistribuzione di alcuni materiali non sono stati definitivamente accertati. L'applicazione dispone di segnaposto per immagini mancanti.

## Rigenerazione del dataset

L'archivio originale F1DB è incluso in dati/originali/f1db-csv.zip.

Per estrarre i dati ed eseguire il controllo:

    Expand-Archive -Path ".\dati\originali\f1db-csv.zip" -DestinationPath ".\dati\originali" -Force
    python parte_a_dashboard/verifica_dati.py

La procedura è stata verificata il 18 dicembre 2026 in una directory temporanea. Tutti e sei i CSV rigenerati sono identici byte per byte a quelli pubblicati.


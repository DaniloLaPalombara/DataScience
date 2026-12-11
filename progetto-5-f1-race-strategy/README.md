# F1 Race Strategy & Performance Analyzer

**Progetto 5 – Data Science | Università Politecnica delle Marche**

Il progetto studia l'impiego della Generative AI e del Prompt Engineering nella progettazione di un sistema di analisi delle prestazioni di Formula 1 e di un simulatore di strategie di gara. La Parte A utilizza i dati F1DB della stagione 2024: due dashboard interattive consentono di consultare profili, classifiche e confronti fra piloti e scuderie. L'IA supporta la progettazione e la generazione del codice; l'applicazione non richiede un servizio di IA durante l'esecuzione.

## Organizzazione del lavoro

| Contributo | Responsabilità | Stato |
|---|---|---|
| Persona A | Modello E-R e relazionale, preparazione dei dati, KPI, dashboard e valutazione dei prompt | DASH-05c, revisione dell'11/12/2026 |
| Persona B | Simulatore Python con interfaccia grafica e verifica delle strategie | Contributo separato, non trattato in questa revisione |

Il completamento della Parte A non implica il completamento dell'intero Progetto 5.

## Dataset e funzionalità

I CSV elaborati contengono 24 piloti, 10 scuderie, 24 weekend (24 GP e 6 Sprint) e 599 risultati individuali. L'applicazione offre profili, classifiche, confronti multipli, punti cumulativi, distribuzione GP/Sprint, analisi partenza-arrivo e contributi dei piloti alle scuderie. I filtri globali delimitano l'intervallo dei round e il tipo di sessione. Le classifiche adottano un ranking competitivo per punti, senza gli spareggi ufficiali FIA.

Fonte: [F1DB](https://github.com/f1db/f1db), dati CC BY 4.0; dettagli e provenienza in [FONTE_DATI.md](dati/FONTE_DATI.md).

## Installazione e avvio della Parte A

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

## Anteprima

![Profilo di Max Verstappen, schermata acquisita in DASH-05b; profili invariati in DASH-05c.](relazione/figure/profilo_verstappen_ritaglio.png)

## Relazione e materiale sperimentale

- [Relazione accademica PDF – Persona A](relazione/Tesina_Progetto5_ParteA.pdf) · [Word](relazione/Tesina_Progetto5_ParteA.docx) · [Markdown](TESINA_PARTE_A.md).
- [Documentazione tecnica](DOCUMENTAZIONE.md) e [registro dei prompt](prompt/REGISTRO_PROMPT_A.md).
- [Esperimento DASH-05c](prompt/parte_a/DASH-05c/valutazione.md), ultima revisione grafica.
- [Schema concettuale](risultati/schema_er/schema_concettuale_accademico.svg) e [schema relazionale](risultati/schema_er/schema_relazionale_accademico.svg).

I 64 asset comprendono 20 bandiere, 10 loghi, 10 monoposto e 24 ritratti. Ritratti e monoposto sono rappresentazioni illustrative generate con IA, non fotografie ufficiali. Le fonti sono documentate in `assets/`; i diritti di redistribuzione di alcuni materiali non sono stati definitivamente accertati. L'applicazione dispone di segnaposto per immagini mancanti.

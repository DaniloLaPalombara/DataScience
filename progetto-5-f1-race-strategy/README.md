# F1 Race Strategy & Performance Analyzer

## Progetto 5 - Data Science

Universita Politecnica delle Marche

## Obiettivo

Applicare tecniche di Prompt Engineering alla generazione
di dashboard e allo sviluppo di un simulatore di strategie
di gara di Formula 1.

## Parte A - Schema E-R e dashboard

- Progettazione dello schema E-R.
- Generazione di dashboard mediante Prompt Engineering.
- Verifica e valutazione degli output generati.

## Parte B - Simulatore Python

- Generazione di un software con interfaccia grafica.
- Simulazione e confronto delle strategie di gara.
- Verifica del funzionamento e dei risultati.

## Ambiente di sviluppo

- Windows
- Visual Studio Code
- Python 3.12.10
- Git
- Ambiente virtuale dedicato

## Stato del progetto

- 06/12/2026: inizializzazione del progetto.

---

## Avvio della Parte A - Formula 1 Analytics

### Requisiti

- Python 3.12.10
- Pandas 3.1.2
- Streamlit 1.68.0
- Plotly 7.2.0

### Configurazione dell'ambiente

Dalla cartella principale del progetto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Se l'ambiente virtuale esiste gia, non e necessario
ricrearlo.

### Avvio dell'applicazione

```powershell
python -m streamlit run parte_a_dashboard/app.py
```

Indirizzo locale:

http://localhost:8501

### Verifica indipendente dei KPI

```powershell
python parte_a_dashboard/verifica_kpi.py
```

### Dashboard disponibili

- Analisi delle prestazioni dei piloti.
- Analisi delle prestazioni delle scuderie.

Entrambe utilizzano i dati della stagione 2024.

### Dataset

Fonte: F1DB.

Il dataset elaborato comprende:

- 24 piloti.
- 10 scuderie.
- 24 weekend di gara.
- 24 Gran Premi.
- 6 Sprint.
- 599 risultati individuali.

### Assets grafici

La configurazione locale completa comprende 64 immagini:

- 20 bandiere nazionali.
- 10 loghi delle scuderie.
- 10 rappresentazioni delle monoposto.
- 24 ritratti dei piloti.

Il repository comprende tutti i 64 assets grafici e gli screenshot sperimentali. I diritti di redistribuzione di alcuni materiali non sono stati definitivamente accertati.

L'applicazione gestisce gli assets mancanti mediante
segnaposto.

Le rappresentazioni dei piloti e delle monoposto
sono state generate tramite IA e hanno finalita
esclusivamente illustrative.

### Versione definitiva

La Parte A utilizza il codice derivato
dall'esperimento DASH-04.

I prompt, le risposte e le valutazioni sono
disponibili nella cartella prompt.

Ulteriori informazioni sono disponibili in:

- DOCUMENTAZIONE.md
- TESINA.md
- prompt/REGISTRO_PROMPT_A.md


## Utilizzo dei marchi

Il progetto ha finalita universitarie, didattiche e non commerciali.

I loghi e i marchi appartengono ai rispettivi titolari.
Il progetto non e affiliato, sponsorizzato o approvato
dalla Formula 1 o dalle scuderie rappresentate.

I ritratti dei piloti e le rappresentazioni delle monoposto
sono immagini illustrative generate mediante IA.

La presenza degli assets nel repository non implica
una licenza di redistribuzione dei marchi.

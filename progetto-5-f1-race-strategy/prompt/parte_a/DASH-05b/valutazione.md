# Valutazione DASH-05b

**Data:** 11/12/2026

**Modello:** GPT-6 Medium

**Versione di partenza:** DASH-05

**Tecnica:** feedback iterativo correttivo.

## Obiettivo

Perfezionare alcuni aspetti grafici dell'applicazione senza modificare le funzionalità analitiche precedentemente validate.

## Risultati sperimentali

| Requisito                        | Output del modello | Risultato finale |
| -------------------------------- | ------------------ | ---------------- |
| Allineamento nome-logo-monoposto | Soddisfatto        | Soddisfatto      |
| Eliminazione della descrizione   | Soddisfatto        | Soddisfatto      |
| Formattazione dei tooltip        | Soddisfatto        | Soddisfatto      |
| Sostituzione del logo Ferrari    | Non soddisfatto    | Soddisfatto      |

Il prompt ha soddisfatto tre dei quattro requisiti specifici.

Il quarto requisito è stato completato mediante una successiva ricerca assistita e l'intervento dell'operatore.

## Modifiche al codice

Sono stati modificati tre moduli:

- app.py
- dashboard_piloti.py
- dashboard_scuderie.py

Il confronto Git rispetto a DASH-05 evidenzia 33 righe aggiunte e 15 rimosse nei tre moduli principali.

Le modifiche riguardano il CSS, la struttura HTML dei profili e la formattazione dei tooltip Plotly.

## Logo Ferrari

Il modello non è riuscito a reperire un file originale verificabile.

Lo stemma a colori è stato successivamente acquisito da Brandlogos e convertito da SVG a PNG mediante resvg-py e Pillow, mantenendo le proporzioni originali e uno sfondo trasparente di 400 × 400 pixel.

Il file è stato sostituito esclusivamente nella versione DASH-05b e successivamente integrato nell'applicazione principale.

## Validazione

Il modello ha dichiarato di aver compilato i tre moduli, serializzato 28 grafici Plotly e verificato il layout HTML/CSS isolato in Chromium a cinque larghezze differenti.

Questi controlli sono distinti dal collaudo effettivo dell'applicazione Streamlit, completato dall'operatore sul proprio computer.

Dopo l'integrazione nel progetto principale sono stati eseguiti:

- Compilazione Python.
- Controllo delle dipendenze mediante pip check.
- Esecuzione del verificatore indipendente dei KPI.
- Controllo delle modifiche tramite Git.

I risultati numerici coincidono con quelli delle versioni precedenti.

## Valutazione conclusiva

- Output generativo: 3 requisiti specifici soddisfatti su 4.
- Risultato dopo la supervisione umana: 4 requisiti soddisfatti su 4.
- Criteri generali V1–V10: mantenuti soddisfatti nella versione integrata, sulla base del collaudo locale e delle verifiche disponibili.

## Limitazioni

Non sono state effettuate misurazioni quantitative delle prestazioni.

Lo screenshot del grafico dei contributi non mostra il tooltip aperto; la correttezza della sua visualizzazione è stata confermata dall'operatore durante il collaudo.

I diritti di redistribuzione del logo Ferrari non sono stati definitivamente accertati. Il file, inizialmente escluso dal versionamento, è stato successivamente incluso nel repository per finalità didattiche.

## Conclusioni

DASH-05b evidenzia il ruolo della supervisione umana nel completamento degli output generativi.

La mancata acquisizione del logo da parte del modello non è stata nascosta nella valutazione sperimentale, ma risolta attraverso un intervento successivo.

La versione finale viene approvata per l'utilizzo nel progetto principale.

# Registro del refactoring E – Analisi esplorativa

Riferimento: `progetto-auto-refactoring-d.zip` (SHA-256 `edee465ba662aff1e908c2cd9cf73240097f98890d1a0aeb9747a668c1a9237a`). Intervento limitato alle analisi EDA e a un nuovo test di equivalenza.

## Modifiche

- `normalizza_condition`: conserva la conversione originale, il valore mancante distinto (None oppure NaN) e i messaggi di errore dei due chiamanti.
- `calcola_statistiche`: riutilizzata per le carrozzerie, con adattatore per conservare l'ordine originale delle chiavi.
- `crea_grafico_barre`: riutilizzata anche dall'analisi geografica.
- `boxplot_prezzi_categorie`: condivisa da carrozzerie e stati, senza cambiare selezione dei dati, colori, scala, note e trattamento grafico degli outlier.
- `salva_figura`: centralizza salvataggio e chiusura, preservando DPI e opzioni di ciascun chiamante.
- I cicli di lettura, raggruppamento e trattamento dei mancanti restano specifici quando differiscono. Nessuna modifica alle procedure di fit o ai checkpoint.

| File | Prima | Dopo | Delta |
|---|---:|---:|---:|
| `analisi/analisi_anno.py` | 321 | 314 | -7 |
| `analisi/analisi_carrozzerie.py` | 729 | 624 | -105 |
| `analisi/analisi_condition.py` | 647 | 614 | -33 |
| `analisi/analisi_correlazioni.py` | 1338 | 1318 | -20 |
| `analisi/analisi_geografica.py` | 902 | 741 | -161 |
| `analisi/analisi_multivariata.py` | 1114 | 1070 | -44 |
| `analisi/analisi_prezzi.py` | 167 | 171 | +4 |
| `analisi/analisi_trasmissione.py` | 881 | 865 | -16 |
| `analisi/mappe_geografiche.py` | 725 | 722 | -3 |
| `analisi/utilita_analisi.py` | 153 | 258 | +105 |
| `verifiche/test_refactoring_e.py` | 0 | 101 | +101 |

## Conteggi

| Cartella | D | E |
|---|---:|---:|
| analisi | 7737 | 7457 |
| feature_engineering | 20534 | 20534 |
| modelli | 8208 | 8208 |
| preparazione | 64 | 64 |
| serie_temporale | 401 | 401 |
| verifiche | 1029 | 1130 |
| Totale | 37973 | 37794 |

Operative: 36944 → 36664 (−280). Totali: −179 incluse le nuove verifiche. Rispetto all'originale: −2325 righe operative (−5,96%), −1367 totali (−3,49%). Conteggio fisico delle righe Python, comprensivo di commenti e righe vuote.

## Verifiche eseguite in Linux

Tutti i 66 script analizzati sintatticamente. I 273 file preesistenti non modificati sono identici byte per byte al Blocco D, inclusi dati, risultati storici, documenti e modelli. Test EDA su 6000 vendite sintetiche, con mancanti, valori estremi e geometrie geografiche reali incluse negli archivi: 11 script per versione, stdout normalizzato esclusivamente per la radice temporanea, 29 file prodotti per versione con nomi e SHA-256 identici.

```text
OK analisi_anno.py: stdout e 2 file identici
OK analisi_carrozzerie.py: stdout e 3 file identici
OK analisi_condition.py: stdout e 2 file identici
OK analisi_correlazioni.py: stdout e 5 file identici
OK analisi_geografica.py: stdout e 3 file identici
OK analisi_marche.py: stdout e 3 file identici
OK analisi_multivariata.py: stdout e 5 file identici
OK analisi_odometer.py: stdout e 0 file identici
OK analisi_prezzi.py: stdout e 1 file identici
OK analisi_trasmissione.py: stdout e 3 file identici
OK mappe_geografiche.py: stdout e 2 file identici
OK: analisi EDA equivalenti; 29 file confrontati. Nessun fit.
```

Test di regressione: 3 test del Blocco 2; 34 funzioni e uno script A-B; 6 riepiloghi e 10 grafici B-C; 10 cicli D con 315 fit sintetici per versione. Tutti superati. Nessun fit sul dataset storico. Controlli aggiuntivi sulla conversione condition: mancanti, interi, decimali, codici invalidi e messaggi d'errore.

Ambiente Linux: NumPy 2.3.5, SciPy 1.17.0, Matplotlib 3.10.8, pyshp 2.3.1. I confronti sono relativi allo stesso ambiente, non confronti di PNG fra Linux e Windows.

## Verifica su Windows

Estrarre lo ZIP E in una cartella separata; usare l'interprete della venv del progetto originale. Dalla radice della copia E:

```powershell
$repo = 'D:\DataScience\progetto-1-auto-usate'
$download = Join-Path $env:USERPROFILE 'Downloads'
$py = Join-Path $repo '.venv\Scripts\python.exe'
& $py .\verifiche\test_refactoring_e.py --riferimento "$download\progetto-auto-refactoring-d.zip"
if ($LASTEXITCODE -ne 0) { throw 'Test E falliti' }
```

I test lavorano esclusivamente in directory temporanee. Non integrano file nel repository. La verifica completa delle matrici sul CSV reale, il benchmark finale e l'integrazione Git restano da effettuare. Non è stato perseguito un obiettivo rigido di riduzione delle righe: restano procedure specifiche da mantenere per leggibilità e correttezza.

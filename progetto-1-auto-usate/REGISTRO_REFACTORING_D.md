# Refactoring D – Motore comune degli esperimenti

Riferimento: `progetto-auto-refactoring-bc.zip`, già verificato su Windows con i test sintetici B-C. La nuova versione resta separata dal repository e dai checkpoint locali.

## Modifiche

- `valuta_selezioni`: unico ciclo di validazione per selezione numerica, categorica e combinata. Mantiene l'ordine dei fold e delle strategie, il preprocessing condiviso per fold, la creazione di un nuovo regressore a ogni strategia, i controlli dimensionali, la registrazione delle previsioni OOF e il costo equivalente. Le funzioni locali conservano le specifiche regole di selezione e le stampe descrittive.
- `fit_predict_cronometrati`: misura separatamente fit e predict e riceve la fabbrica del modello e il target; il recupero del target resta dentro il tratto cronometrato quando previsto. Riutilizzata nelle selezioni, nelle riduzioni di multicollinearità e nel confronto MMR.
- `intestazione_fold`, `verifica_vin_disgiunti`, `registra_oof_fold`, `accumula_tempi_fold`, `mostra_errori_fold`: condividono controlli, registrazione e presentazione del fold mantenendo i campi specifici di ciascun esperimento.
- `inizializza_predizioni_oof`, `registra_validazione_oof`, `metriche_oof_complete`: condividono le strutture, la scrittura degli indici e il controllo della copertura nei quattro esperimenti con una strategia alla volta.
- I cicli specifici della multicollinearità e del MMR rimangono distinti: centratura, selezione categorica, supporto dei sottogruppi, benchmark MMR diretto, coefficienti e correzione dei residui non sono stati fusi forzatamente. Le firme degli script di ingresso restano invariate.
- Nessuna modifica alle ricette di preprocessing, ai parametri scientifici, agli script di modellazione o alla cache. Sono stati modificati file sorgente che possono partecipare alle impronte della cache: non riutilizzare forzatamente chiavi di versioni precedenti.

## Righe Python fisiche

| File | B-C | D | Delta |
|---|---:|---:|---:|
| `feature_engineering/codifica_categoriche.py` | 1438 | 1417 | -21 |
| `feature_engineering/confronto_mmr.py` | 2348 | 2284 | -64 |
| `feature_engineering/gestione_mancanti.py` | 1068 | 1042 | -26 |
| `feature_engineering/gestione_percorrenze.py` | 1220 | 1181 | -39 |
| `feature_engineering/nuove_feature.py` | 1220 | 1197 | -23 |
| `feature_engineering/riduzione_multicollinearita_categorica.py` | 1708 | 1624 | -84 |
| `feature_engineering/riduzione_multicollinearita_numerica.py` | 1540 | 1472 | -68 |
| `feature_engineering/selezione_combinata.py` | 1982 | 1809 | -173 |
| `feature_engineering/selezione_feature_categoriche.py` | 1572 | 1367 | -205 |
| `feature_engineering/selezione_feature_numeriche.py` | 1245 | 1055 | -190 |
| `feature_engineering/utilita_esperimenti.py` | 188 | 325 | +137 |
| `verifiche/test_refactoring_d.py` | 0 | 239 | +239 |

| Cartella | Originale | Blocco 2 | A-B | B-C | D |
|---|---:|---:|---:|---:|---:|
| analisi | 7840 | 7840 | 7737 | 7737 | 7737 |
| feature_engineering | 22358 | 22205 | 21879 | 21290 | 20534 |
| modelli | 8326 | 8208 | 8208 | 8208 | 8208 |
| preparazione | 64 | 64 | 64 | 64 | 64 |
| serie_temporale | 401 | 401 | 401 | 401 | 401 |
| verifiche | 172 | 393 | 616 | 790 | 1029 |
| Totale | 39161 | 39111 | 38905 | 38490 | 37973 |

Riduzione rispetto a B-C: 756 righe operative (893 rimosse dagli esperimenti, 137 aggiunte al modulo condiviso), 239 nuove righe di test, 517 righe complessive in meno. Rispetto all'originale: 2045 righe operative in meno (5,25%), 1188 complessive in meno (3,03%). Il conteggio esclude le cartelle di cache e i file non Python; le righe operative sono quelle fuori dalla cartella `verifiche`, inclusi i commenti utili.

## Verifiche svolte

Ambiente Linux: Python 3.13.5, numpy 2.3.5, scipy 1.17.0, scikit-learn 1.8.0, matplotlib 3.10.8. Due processi separati e un thread BLAS nel test D; stesso ambiente per entrambe le versioni, non è una verifica delle versioni Windows.

- Test Blocco 2: 3/3 superati.
- Test A-B rispetto al Blocco 2: 34 funzioni e uno script equivalenti sui casi sintetici.
- Test B-C rispetto ad A-B: sei riepiloghi e dieci grafici equivalenti.
- Test D rispetto a B-C: dieci cicli completi, 1000 vendite sintetiche, 50 VIN ripetuti, cinque fold GroupKFold (800/200 vendite). Tutte le strategie sono state confrontate; 315 fit reali su dati sintetici per versione (630 in totale), oltre al benchmark BL senza fit. Sono stati confrontati tipi, ordine, valori, parametri dei regressori, firme delle matrici sparse (indptr, indices, data), input dei fit/predict, target, previsioni, risultati e terminale. I controlli VIN condiviso hanno rifiutato il fold errato prima di chiamare fit in tutti e dieci gli esperimenti. Il test adegua soltanto le tre dimensionalità storiche attese alla struttura del dataset sintetico (32 colonne originali V, 23 AB), senza cambiare soglie o iperparametri. Per i tempi utilizza un cronometro simulato, non misura le prestazioni.
- Sintassi di tutti i 65 script Python verificata con AST.
- Tutti i 270 file preesistenti non modificati sono identici byte per byte alla versione B-C; fra questi dati inclusi, risultati, tesina, documentazione, requisiti, gitignore, modelli e registri precedenti. Nessun file rimosso. I checkpoint privati non sono inclusi né modificati.

Non sono stati eseguiti fit sui dati storici, né il nuovo confronto sul CSV reale Windows. L'equivalenza completa del preprocessing AY/BO nel proprio ambiente storico deve essere confermata prima dell'integrazione. Non è stato svolto un nuovo benchmark di prestazioni o memoria. Le modifiche sono state circoscritte alla semplificazione sicura, non a una riduzione arbitraria del 20%.

## Verifica Windows

Estrarre `progetto-auto-refactoring-d.zip` in una cartella nuova, usare l'ambiente virtuale originale e tenere disponibile lo ZIP B-C:

```powershell
$repo = 'D:\DataScience\progetto-1-auto-usate'
$download = Join-Path $env:USERPROFILE 'Downloads'
$py = Join-Path $repo '.venv\Scripts\python.exe'
$copia = Join-Path $download 'auto-refactoring-d'
if (Test-Path $copia) { throw 'Usare una nuova cartella di estrazione' }
Expand-Archive -LiteralPath "$download\progetto-auto-refactoring-d.zip" -DestinationPath $copia
Set-Location $copia
& $py .\verifiche\test_refactoring_d.py --riferimento "$download\progetto-auto-refactoring-bc.zip"
if ($LASTEXITCODE -ne 0) { throw 'Test D falliti' }
```

Atteso: `OK: 10 cicli equivalenti, 315 fit sintetici per versione. Nessun fit storico.`

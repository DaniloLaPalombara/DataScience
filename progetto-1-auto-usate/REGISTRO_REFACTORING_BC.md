# Refactoring B/C – Aggregazione OOF e grafici condivisi

Riferimento: `progetto-auto-refactoring-ab.zip`, già verificato su Windows con i test sintetici. Il presente intervento è una copia separata, non modifica il repository originale né i suoi checkpoint.

## Intervento

Sei funzioni `calcola_riepilogo`, cinque `grafico_prestazioni` e cinque `grafico_tempi` condividono ora quattro procedure in `feature_engineering/utilita_esperimenti.py`: `base_riepilogo_oof`, `tempo_equivalente_oof`, `barre_prestazioni`, `barre_tempi`. Le funzioni di ingresso conservano le firme storiche. Restano negli script i riferimenti, i controlli dimensionali, i campi specifici MMR e sottogruppi, le etichette, i titoli, le note metodologiche e i percorsi dei grafici. La somma dei tempi mantiene l'ordine degli addendi. I riepiloghi preservano tipi numerici e ordine delle chiavi. Le funzioni di valutazione e addestramento non sono state modificate: il motore comune dei cicli sperimentali è rinviato al prossimo intervento.

## Conteggi delle righe fisiche Python

| File modificato | A-B | B-C | Delta |
|---|---:|---:|---:|
| `feature_engineering/selezione_combinata.py` | 2118 | 1982 | -136 |
| `feature_engineering/selezione_feature_categoriche.py` | 1703 | 1572 | -131 |
| `feature_engineering/selezione_feature_numeriche.py` | 1376 | 1245 | -131 |
| `feature_engineering/confronto_mmr.py` | 2471 | 2348 | -123 |
| `feature_engineering/riduzione_multicollinearita_categorica.py` | 1829 | 1708 | -121 |
| `feature_engineering/riduzione_multicollinearita_numerica.py` | 1564 | 1540 | -24 |
| `feature_engineering/utilita_esperimenti.py` | 111 | 188 | +77 |
| `verifiche/test_refactoring_bc.py` | 0 | 174 | +174 |

| Cartella | Originale (misura Windows fornita) | Blocco 2 | A-B | B-C |
|---|---:|---:|---:|---:|
| analisi | 7840 | 7840 | 7737 | 7737 |
| feature_engineering | 22358 | 22205 | 21879 | 21290 |
| modelli | 8326 | 8208 | 8208 | 8208 |
| preparazione | 64 | 64 | 64 | 64 |
| serie_temporale | 401 | 401 | 401 | 401 |
| verifiche | 172 | 393 | 616 | 790 |
| Totale | 39161 | 39111 | 38905 | 38490 |
| Escluse verifiche | 38989 | 38718 | 38289 | 37700 |

Gli script Python passano da 63 a 64, per l'aggiunta del test. Le righe non vuote passano da 30296 a 30017; le righe non vuote che non iniziano con `#` passano da 24551 a 24300 (conteggio approssimativo, include docstring e continuazioni). Rispetto all'A-B: -589 righe operative, +174 righe di verifica, -415 complessive. Rispetto all'originale: -1289 righe operative (-3,31%), -671 complessive (-1,71%).

## Test eseguiti in Linux

Ambiente: Python 3.13.5, numpy 2.3.5, scipy 1.17.0, scikit-learn 1.8.0, matplotlib 3.10.8. Non è l'ambiente Windows di riferimento. Tutti i 64 script sono sintatticamente validi in questo ambiente. Confronto AST: negli script sperimentali sono cambiate soltanto le 16 funzioni indicate e gli import dei quattro helper; nessun altro corpo di funzione o configurazione globale è stato modificato. `test_blocco2.py`: 3 test superati. `test_refactoring_ab.py` rispetto al Blocco 2: 34 funzioni e uno script equivalenti sui casi sintetici. `test_refactoring_bc.py` rispetto all'A-B: 6 aggregazioni e 10 grafici equivalenti. Il nuovo test confronta firme, tipi, valori numerici esatti, ordine dei campi, mancata modifica degli input, rifiuto di copertura incompleta/duplicata e predizioni non finite; verifica anche dimensionalità e gruppi vuoti ove previsti. PNG confrontati tramite SHA-256, prodotti in cartelle temporanee, stesso ambiente per entrambe le versioni. Nessun fit di regressori, nessun accesso ai checkpoint storici, nessun benchmark nuovo. Restano da eseguire il nuovo test in Windows e il confronto completo sul dataset reale prima dell'integrazione.

Tutti i 279 file dell'A-B sono presenti; solo 7 sorgenti Python sono cambiati. I file storici di risultati, dati, tesina, documentazione e quattro modifiche locali sono identici byte per byte rispetto all'A-B. Si aggiungono soltanto il test B-C e questo registro. Non riutilizzare manifest/cache nuovi creati con un'altra ricetta: gli hash dei sorgenti transitivi cambiano anche se le matrici restano identiche.

## Verifica Windows

Estrarre il nuovo archivio in una cartella separata. Usare l'ambiente virtuale del repository originale. Eseguire senza `-O`:

```powershell
$repo = 'D:\DataScience\progetto-1-auto-usate'
$download = Join-Path $env:USERPROFILE 'Downloads'
$py = Join-Path $repo '.venv\Scripts\python.exe'
$copia = Join-Path $download 'auto-refactoring-bc'
if (Test-Path $copia) { throw 'Usare una nuova cartella di estrazione' }
Expand-Archive -LiteralPath "$download\progetto-auto-refactoring-bc.zip" -DestinationPath $copia
Set-Location $copia
& $py .\verifiche\test_refactoring_bc.py --riferimento "$download\progetto-auto-refactoring-ab.zip"
if ($LASTEXITCODE -ne 0) { throw 'Test B-C falliti' }
```

Esito atteso: `OK: 6 riepiloghi OOF e 10 grafici equivalenti. Nessun fit.`

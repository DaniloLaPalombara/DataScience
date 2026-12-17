# F1 Race Strategy Simulator

Versione **SIM-05**. Applicazione didattica in Python e Streamlit per confrontare **due strategie di gara**. Il file `gare.csv` incluso contiene, secondo il dataset F1DB fornito per il progetto, i 24 Gran Premi della stagione 2024. L’applicazione è predisposta per la cartella `parte_b_simulatore` del progetto condiviso e preferisce il CSV della Parte A, quando disponibile. L'applicazione usa **il numero di giri del CSV** per lo scenario storico e mostra il nome, il round e la data del Gran Premio. Non usa telemetria o API esterne: passo gara, offset, degrado, perdita ai box e risultati della simulazione sono **ipotetici**.

## Inserimento nel progetto condiviso

Estrai l'archivio ZIP e inserisci la cartella `parte_b_simulatore` nella radice del progetto condiviso, senza sovrascrivere o modificare la Parte A:

```text
progetto_condiviso/
├── dati/
│   └── elaborati/
│       └── gare.csv              # Parte A: lettura preferenziale, in sola lettura
└── parte_b_simulatore/
    ├── app.py
    ├── simulazione.py
    ├── gare.py
    ├── esportazione.py
    ├── analisi.py                # Distacco cumulativo e sensibilità
    ├── grafici.py                # Grafici Matplotlib conservati
    ├── grafici_interattivi.py    # Grafici Plotly e timeline stint
    ├── ottimizzazione.py         # Ricerca esaustiva con formula chiusa
    ├── .streamlit/config.toml    # Tema scuro locale
    ├── circuiti.py               # Selezione layout storico verificato
    ├── assets/circuits/          # 24 SVG originali, manifest, attribuzione e licenza
    ├── gare.csv                  # Copia locale per uso autonomo
    ├── requirements.txt          # Dipendenze della sola Parte B
    ├── test_simulazione.py
    ├── test_gare.py
    ├── test_esportazione.py
    ├── test_app.py
    ├── test_analisi.py
    ├── test_grafici.py
    ├── test_circuiti.py
    ├── test_grafici_interattivi.py
    ├── test_ottimizzazione.py
    ├── test_app_sim05.py
    └── README.md
```

Il caricamento risolve i percorsi a partire dalla posizione di `gare.py`, non dalla cartella del terminale. Prima tenta `../dati/elaborati/gare.csv`; se non esiste, usa `gare.csv` della Parte B. Se il CSV condiviso è presente ma illeggibile o non valido, viene indicato un avviso esplicito e si usa la copia locale. Se anche la copia locale non è utilizzabile, rimane disponibile lo scenario personalizzato. Tutti i CSV di input sono aperti esclusivamente in lettura; la fonte effettiva compare nell'interfaccia e nell'esportazione.

## Avvio in Windows con VS Code / PowerShell

1. Apri la cartella `parte_b_simulatore` in VS Code (oppure estraila e usala autonomamente senza la Parte A).
2. Apri un terminale PowerShell nella cartella (dove si trova `app.py`). È consigliato Python 3.10 o successivo.
3. Crea un ambiente virtuale e installa le dipendenze. Se possiedi già `.venv` dalla versione precedente, non ricrearlo: esegui comunque il comando di installazione, perché SIM-05 aggiunge Plotly.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

4. Avvia il programma:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

**Avvia Streamlit dalla cartella `parte_b_simulatore`**, in modo che legga il tema scuro contenuto in `.streamlit/config.toml`. Si aprirà il browser, normalmente all'indirizzo `http://localhost:8501`. Per interrompere il server, premi `Ctrl+C` nel terminale. Non è necessario attivare manualmente l'ambiente virtuale.

Su macOS/Linux, usa `python3 -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt` e `.venv/bin/python -m streamlit run app.py`.

## Utilizzo

- Nella scheda scenario in alto scegli `Scenario personalizzato` (predefinito) o un Gran Premio del 2024. Nel primo caso imposta manualmente il numero di giri; nel secondo il numero di giri è impostato automaticamente dal CSV e non è modificabile. Per modificare la distanza usa lo scenario personalizzato.
- Nella scheda **Configurazione**, sotto **Parametri ipotetici**, scegli passo base in secondi, perdita ai box, offset e degrado delle mescole Soft, Medium e Hard. Questi parametri non provengono dal CSV.
- Per ciascuna strategia seleziona il numero di pit stop, il giro **al termine del quale** effettuare ogni sosta e la mescola per ogni stint.
- Le soste devono essere in ordine crescente, distinte e comprese tra 1 e N−1. L'app mostra subito eventuali errori di configurazione. Il numero di soste, i giri delle soste e le mescole configurate restano invariati durante la modifica del numero di giri o il cambio del Gran Premio. Se una sosta non rientra nella nuova distanza, l'app conserva tutte le scelte, segnala la sosta incompatibile e sospende il confronto finché non viene corretta oppure si seleziona nuovamente una durata compatibile. Lo scenario personalizzato conserva l'ultimo numero di giri impostato nella sessione. Le impostazioni persistono durante la sessione Streamlit, non dopo la chiusura dell'app.
- In **Risultati** confronta tempi totali, vincitore, vantaggio, numero di soste, tempo perso ai box, timeline degli stint (barre proporzionali ai giri) e composizione del tempo totale. I rombi sulla timeline indicano i pit stop; le durate delle mescole sono mostrate nel segmento quando c'è spazio e sono sempre disponibili anche al passaggio del mouse e nelle descrizioni sotto il grafico.
- In **Analisi** confronta passo in pista, distacco cumulativo e sensibilità. Le mescole sono rosso (Soft), giallo (Medium), grigio chiaro (Hard); A è continua, B tratteggiata. Le legende separano i significati dei colori e degli stili. Gli stint di un giro sono evidenziati con cerchio (A) o quadrato (B). I marcatori X identificano i pit stop al termine del giro. Le linee sono separate tra stint anche quando la mescola è identica, in modo da non confondere i cambi di set.
- Nel Gran Premio storico viene mostrato lo SVG del circuito nella configurazione usata nel 2024. Lo scenario personalizzato non ha un circuito associato; un asset mancante o non verificabile viene segnalato senza interrompere i calcoli.
- Il grafico del distacco cumulativo mostra T_B − T_A, inclusi i pit stop: positivo = A in vantaggio, negativo = B in vantaggio, zero = parità.
- L’analisi di sensibilità mostra i tempi totali al variare della perdita ai box nell’intervallo 0–120 s per sosta (lo stesso intervallo del controllo originale), senza variare gli altri parametri. Il punto di equilibrio, se presente, è evidenziato.
- Nella scheda **Risultati**, espandi il dettaglio giro per giro e premi **Esporta risultati CSV**. La tabella a schermo mantiene le stesse colonne della versione precedente; il file scaricato contiene anche tutti i parametri necessari a riprodurre la simulazione.

- In **Ottimizzazione** scegli il massimo di 0, 1 o 2 pit stop, poi premi **Trova la strategia migliore**. La ricerca non altera A/B; solo il pulsante esplicito **Applica alla Strategia A/B** copia il risultato nella strategia scelta. Se cambiano i parametri della ricerca, il risultato precedente non è più applicabile e occorre ripetere la ricerca. È possibile ottimizzare anche se una strategia manuale è incompatibile, ma il confronto con essa non viene mostrato.

## Dipendenze SIM-05

`requirements.txt` mantiene Streamlit, pandas e Matplotlib. Aggiunge unicamente **Plotly** (`plotly>=5.18,<7`) per grafici interattivi, tooltip, zoom, timeline e confronto dei tempi. I grafici originali e i test Matplotlib rimangono nel modulo `grafici.py`; il software usa le nuove visualizzazioni in `grafici_interattivi.py`. I grafici Plotly sono renderizzati da Streamlit utilizzando i dati locali; non è necessario accedere a servizi esterni durante l'esecuzione. Il tema locale non richiede font remoti o asset aggiuntivi.

## Dati storici e ipotesi

La copia locale `gare.csv` è invariata rispetto al file fornito, proveniente dal dataset F1DB 2024. Il campo `laps` del CSV effettivamente utilizzato (Parte A oppure copia locale) è l'unico dato storico utilizzato come input quantitativo del modello; nome, anno, round e data identificano lo scenario. I parametri prestazionali restano ipotetici.

Le dipendenze in `requirements.txt` riguardano **esclusivamente il simulatore (Parte B)**. Non vengono installate, importate o modificate dipendenze della Parte A. Il simulatore può essere eseguito in un ambiente virtuale autonomo.

## Modello matematico e ipotesi (invariato)

Per il giro i:

`tempo_pista(i) = passo_base + offset_mescola + degrado_mescola × eta_gomma(i)`

Il passo base rappresenta una Medium nuova. L'offset (secondi) è la differenza iniziale rispetto alla Medium. Il degrado (secondi per giro) aumenta linearmente il tempo; l'età è il numero di giri già percorsi dal set e parte da 0.

`tempo_totale = somma dei tempi in pista + numero_pit_stop × perdita_per_pit_stop`

Il pit stop viene contabilizzato nel giro al termine del quale si effettua. Il giro successivo parte con pneumatici nuovi e degrado accumulato nullo. La perdita per sosta è costante; entrambi i piloti teorici hanno gli stessi parametri di base. Il grafico mostra il passo in pista, escludendo il tempo perso ai box per rendere leggibile il degrado.

### Valori iniziali di esempio (non reali)

| Mescola | Offset iniziale (s) | Degrado (s/giro) |
|---|---:|---:|
| Soft | -0.50 | 0.100 |
| Medium | 0.00 | 0.060 |
| Hard | +0.50 | 0.035 |

Con passo base di 90 secondi, una Soft nuova ha tempo stimato 89,5 s; il suo secondo giro vale 89,6 s. Quando si cambia set, l'età torna a zero.

Il modello non rappresenta traffico, condizioni atmosferiche, carburante, usura non lineare, safety car, incidenti, warm-up delle gomme o regolamenti sportivi. Ammette fino a cinque soste, compresa la strategia senza pit stop. L'obiettivo è confrontare scenari semplificati e non prevedere una gara reale.

## Grafici e verifica SIM-04

Il distacco al giro i è `cumulativo_B(i) − cumulativo_A(i)` e parte da zero al giro 0. I cumulativi del modello comprendono già le perdite ai box. Il distacco finale coincide con la differenza dei tempi totali.

La sensibilità non cambia il modello: se `x` è la perdita per sosta, `T_A(x) = pista_A + n_A × x` e `T_B(x) = pista_B + n_B × x`. Le rette sono calcolate analiticamente nell’intervallo 0–120 s. Se `n_A ≠ n_B`, il punto di equilibrio è `x = (pista_B − pista_A)/(n_A − n_B)`, mostrato soltanto quando appartiene all’intervallo. Se i numeri di soste sono uguali, le rette coincidono quando i tempi in pista sono uguali; altrimenti sono parallele e la strategia con tempo in pista minore è sempre più veloce.

Riferimento Italy (53 giri): passo base 90 s, parametri delle mescole predefiniti; A Medium-Hard, pit stop dopo il 28° giro; B Soft-Medium-Hard, pit stop dopo il 19° e 38° giro. Tempi in pista A 4815,680 s e B 4799,035 s; equilibrio 16,645 s/sosta. Con 22 s/sosta, A totalizza 4837,680 s e B 4843,035 s: A è più veloce di 5,355 s. Valori modellati, non tempi reali.

## Ottimizzazione automatica SIM-05

Per uno stint lungo `L` giri, con età dello pneumatico iniziale pari a zero, la somma del degrado è `d × (0 + 1 + … + L−1)`. La formula chiusa è quindi:

`T_stint(L, m) = L × (passo_base + offset_m) + degrado_m × L × (L−1) / 2`

Il tempo della strategia è la somma dei tempi dei propri stint più `numero_soste × perdita_box`. Per ogni numero di soste `k` da 0 al massimo scelto (limitato a N−1 per garantire stint non vuoti), l'ottimizzatore scorre:

1. Tutte le combinazioni crescenti di `k` giri di sosta nell'intervallo 1…N−1.
2. Tutti i prodotti cartesiani di Soft, Medium e Hard per i `k+1` stint. Anche due stint consecutivi sulla stessa mescola sono ammessi: la sosta monta un nuovo set e azzera il degrado.
3. Tutti i candidati, nessun campionamento o casualità. I tempi degli stint vengono precalcolati per ogni mescola e durata, evitando simulazioni giro per giro per ogni combinazione.

Il numero di strategie valutate è:

`somma per k = 0…min(K,N−1) di C(N−1,k) × 3^(k+1)`.

In parità numerica entro 10⁻⁹ secondi, si preferisce un minor numero di pit stop, poi la sequenza lessicograficamente minore delle posizioni di sosta, quindi la sequenza delle mescole nell'ordine Soft, Medium, Hard. L'ordine di scansione implementa tale criterio deterministico. Il candidato vincente è simulato una sola volta con `simula_strategia`, verificando l'accordo fra formula chiusa e tempo totale con tolleranza assoluta 10⁻⁷ s e mostrando il dettaglio del modello originale.

### Verifica degli esempi richiesti

Scenario personalizzato di 3 giri, passo base 90 s, offset e degrado predefiniti e massimo 2 soste. Sono valutate 3 + 2×9 + 1×27 = **48 strategie** in entrambi i casi.

| Perdita per sosta | Mescole | Soste dopo i giri | Tempo totale | Candidati |
|---|---|---|---:|---:|
| 22 s | Soft (3 giri) | Nessuna | 268,800 s | 48 |
| 0 s | Soft → Soft → Soft (1 giro ciascuno) | 1, 2 | 268,500 s | 48 |

Il risultato è ottimale **soltanto** per il modello semplificato, i parametri inseriti e lo spazio esplorato. Una strategia manuale A/B con più soste del massimo scelto può essere più rapida dell'ottimo nel sottoinsieme esplorato. Non è necessariamente conforme ai regolamenti sportivi reali (per esempio sono consentite strategie su una sola mescola e senza soste). Non vengono aggiunte variabili di traffico, safety car, carburante, meteo o telemetria.

## Asset circuiti

Gli asset locali sono 24 SVG reali del repository F1DB, attribuiti a F1DB / Jules Roy, licenza CC BY 4.0. Il manifest in `assets/circuits/manifest.json` collega ciascun Gran Premio del 2024 al `circuitId`, al `circuitLayoutId` letto dai file storici `race.yml`, agli URL effettivamente verificati e agli hash di integrità. Per i dettagli e il testo originale della licenza consultare `assets/circuits/ATTRIBUZIONE.md` e `assets/circuits/LICENSE-F1DB.txt`. I tracciati vengono letti localmente, senza uso di Internet a runtime; non sono generate immagini sostitutive.

## Esportazione CSV riproducibile

Il file scaricato conserva tutte le colonne del dettaglio giro per giro: strategia, giro, mescola, età della gomma, passo in pista, pit stop, perdita ai box nel giro, tempo giro totale e cumulativo. A queste aggiunge:

| Campo | Significato |
|---|---|
| `Scenario` | Gran Premio selezionato oppure Scenario personalizzato |
| `Origine numero di giri` | Storico F1DB 2024 oppure Personalizzato |
| `Fonte numero di giri` | Percorso relativo del CSV effettivo oppure Impostato dall'utente |
| `Numero di giri` | Distanza realmente utilizzata dalla simulazione |
| `Passo base (s/giro)` | Input comune di riferimento |
| `Offset {mescola} (s)` | Un campo per ognuna delle tre mescole |
| `Degrado {mescola} (s/giro)` | Un campo per ognuna delle tre mescole |
| `Perdita per pit stop (s)` | Input configurato, distinto dalla perdita nel singolo giro |
| `Numero di pit stop` | Numero di soste della strategia |
| `Giri pit stop (dopo il giro)` | Sequenza dei giri di sosta, separati da `;`; vuota se non ci sono soste |
| `Mescole per stint` | Sequenza ordinata delle mescole, separata da `;` |

I parametri comuni sono ripetuti in ogni riga; i parametri strategici sono ripetuti nelle righe della propria strategia. Il CSV utilizza virgole come separatori di colonna e codifica UTF-8 con BOM, con punto come separatore decimale. I tempi di output conservano i tre decimali della tabella precedente, mentre gli input numerici non vengono arrotondati prima dell'esportazione.

Per riprodurre una strategia, è sufficiente prendere una riga di quella strategia dal CSV e usare `Numero di giri`, `Passo base (s/giro)`, i tre offset/degradi, `Giri pit stop (dopo il giro)`, `Mescole per stint` e `Perdita per pit stop (s)` come argomenti del modello `simula_strategia`. Non è necessario accedere nuovamente al CSV storico, perché la distanza utilizzata è già registrata.

## Struttura

- `app.py`: interfaccia Streamlit a quattro schede, configurazione delle strategie e risultati.
- `simulazione.py`: modello numerico e validazione degli input, indipendenti dall'interfaccia.
- `gare.py`: lettura e validazione del dataset F1DB 2024, con priorità alla fonte della Parte A e ripiego locale.
- `esportazione.py`: tabella di dettaglio invariata e generazione del CSV con tutti gli input.
- `gare.csv`: dataset originale fornito, 24 Gran Premi.
- `requirements.txt`: dipendenze autonome della Parte B.
- `test_simulazione.py`: test automatici del modello matematico invariato.
- `test_gare.py`: test di caricamento, precedenza della Parte A, ripiego locale e sola lettura.
- `test_esportazione.py`: test di riproducibilità autonoma del CSV.
- `test_app.py`: test di regressione dell'interfaccia tramite Streamlit AppTest.
- `analisi.py`, `grafici.py`, `circuiti.py`: nuove funzioni modulari, senza modifiche a `simulazione.py`.
- `test_analisi.py`, `test_grafici.py`, `test_circuiti.py`: test delle nuove funzionalità.
- `assets/circuits/`: SVG locali, manifest di provenienza, attribuzione e licenza.
- `grafici_interattivi.py`: cinque grafici Plotly, senza alterare `grafici.py`.
- `ottimizzazione.py`: formula chiusa, enumerazione esaustiva e verifica finale indipendente con il modello.
- `test_ottimizzazione.py`, `test_grafici_interattivi.py`, `test_app_sim05.py`: nuove verifiche automatiche SIM-05.
- `.streamlit/config.toml`: tema scuro motorsport locale.

Dopo avere installato le dipendenze, esegui tutti i test dalla cartella del progetto con `.\.venv\Scripts\python.exe -m unittest -v` su Windows, oppure `.venv/bin/python -m unittest -v` su macOS/Linux.

Sono mantenuti tutti i test della versione precedente. I test numerici aggiunti confrontano esplicitamente i tempi ottenuti con i due riferimenti forniti:

- **Esempio 1**: 3 giri Soft a 89,5; 89,6; 89,7 s; totale 268,8 s.
- **Esempio 2**: 4 giri Soft-Hard a 89,5; 89,6; 90,5; 90,535 s; totale in pista 360,135 s, perdita ai box 22 s, totale 382,135 s, età 0, 1, 0, 1.

I test di esportazione ricostruiscono le strategie utilizzando esclusivamente gli input presenti nel CSV, eseguono di nuovo il modello invariato e confrontano esattamente i risultati numerici prima dell’arrotondamento per la visualizzazione. I test di regressione verificano in particolare il cambio da 57 a 58 giri (tre pit stop mantenuti), il passaggio da Bahrain ad Australia, il caso di una gara più corta con soste incompatibili, il ritorno allo scenario personalizzato, la conservazione degli stint e i casi senza soste o con soste non ordinate. Il test iniziale verifica anche che i tempi della versione precedente siano invariati.

I test SIM-04 verificano anche il caso Italy, il segno del distacco includendo le soste, l’equilibrio interno/agli estremi o assente, le rette parallele/coincidenti, i colori e stili delle linee, gli stint di un giro, tutti i layout storici e la gestione delle immagini assenti. I 27 test SIM-03 sono mantenuti.

SIM-05 mantiene integralmente i **41 test SIM-04** e aggiunge **17 test** (58 complessivi): esempi di ottimizzazione, conteggio combinatorio, verifica contro un oracolo giro per giro, parità e casi limite, chiamata singola al modello originale, dati/stili/hover dei grafici Plotly, ricerca con strategie manuali incompatibili, invalidazione dell’ottimo obsoleto e applicazione esplicita a una sola strategia.

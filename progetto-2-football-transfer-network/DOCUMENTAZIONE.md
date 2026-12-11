# Documentazione tecnica – Football Transfer Network Analysis

## 1. Obiettivi e requisiti
Progetto 2 di Data Science: analisi esplorativa di un dataset e applicazione di Social Network Analysis tramite NetworkX. Una sola tipologia di nodi (società calcistiche) e archi (trasferimenti); esclusione di reti multiplex. Budget indicativo: 25–30 ore.

## 2. Riferimenti e piano
Consegna-progetti.txt; Parte IX – Social Network Analysis, prof. Domenico Ursino; tesine di esempio del Progetto 2. Riferimenti teorici iniziali: slide 27–33 (grafo e grado), 39–45 (distanze), 53–71 (centralità), 72–74 (componenti e clustering), 75–94 (triadi e clique). Verificare i riferimenti puntuali prima della stesura definitiva.

## 3. Configurazione verificata (06/12/2026)
- Repository: `D:\DataScience`, remoto `https://github.com/DaniloLaPalombara/DataScience.git`.
- Cartella: `progetto-2-football-transfer-network`.
- Python 3.12.10; Git 2.55.0.windows.3; VS Code 1.149.0 x64.
- Venv dedicata: `.venv`; percorso dell'interprete verificato.
- Dipendenze dirette: pandas 3.1.2, networkx 3.7, matplotlib 3.11.2, scipy 1.18.1; numpy 2.5.5 installato come dipendenza. Versioni complete in requirements.txt; pip check senza conflitti.
- Problema: PowerShell impediva l'esecuzione di Activate.ps1. Risolto con RemoteSigned limitato alla sessione (`-Scope Process`). Nessuna modifica permanente necessaria.
- Git: esclusione di `.venv/` e CSV verificata con `git check-ignore -v`. Il dataset originale non viene pubblicato.

## 4. Dataset: osservazioni iniziali
File `dati/football_transfers_data.csv`, 60.222.838 byte (57,43 MiB). L'intestazione contiene 48 colonne. Link di acquisizione indicato: https://doi.org/10.5281/zenodo.17921143; autore, licenza, copertura e provenienza da verificare con i metadati originali.

Campi principali: source_club_id, target_club_id, source_club, target_club, source_country, target_country, source_league, target_league, player_id, transfer_key, year, season, fee. Nei primi cinque record compaiono trasferimenti gratuiti, prestiti e rientri. Alcuni caratteri sono visualizzati in forma anomala nel terminale; verificare la codifica leggendo il file in Python prima di correggere dati.

Valori preliminari da riprodurre: 1.531 nodi, 70.069 archi, una componente debolmente connessa. Il controllo successivo è riportato nella sezione 8.

## 5. Modellazione proposta
Grafo `nx.DiGraph()` con ID dei club come chiavi e nomi come attributi. Un arco orientato dalla provenienza alla destinazione; peso pari al numero di trasferimenti validi aggregati. Controllare identità dei club, duplicati, chiavi mancanti, autoarchi, eventuali entità non societarie e coerenza dei metadati. Prestiti e rientri sono inclusi, coerentemente con lo studio della mobilità. Per i cammini minimi usare inizialmente distanze non pesate: la frequenza non è direttamente una distanza. Distinguere componenti forti e deboli e dichiarare eventuali proiezioni non orientate.

## 6. Roadmap
- [x] Definizione preliminare degli obiettivi e delle metodologie.
- [x] Verifica ambiente, dipendenze, presenza CSV e regole Git.
- [x] Salvataggio documenti iniziali e commit di configurazione (a037a64).
- [x] Analisi esplorativa e preprocessing: risultati numerici e controllo visivo PNG verificati; commit e0b576b.
- [x] Costruzione e verifica del grafo (esecuzione locale e rilettura GraphML).
- [x] Proprietà strutturali: gradi, densità, componenti, distanze, reciprocità, clustering.
- [x] Centralità: grado, closeness, betweenness, eigenvector, PageRank.
- [x] Triadi, clique, k-core e comunità.
- [x] Ego network, confronto temporale e sensibilità ai prestiti.
- [ ] Revisione tesina, riproducibilità e orale.

Le integrazioni concordate sono concluse; non sono previste ulteriori analisi. Evitare configurazioni ridondanti; non introdurre approfondimenti significativi senza approvazione.

## 7. Riproducibilità e orale
Seguire i comandi del README. Prima dei commit aggiungere esplicitamente i file del Progetto 2 e controllare lo staging. Per l'orale: saper distinguere nodi, archi, pesi, numero di trasferimenti e numero di relazioni, grado entrante e uscente, componente debole e forte. Le altre metriche saranno documentate dopo l'implementazione.

## 8. Analisi esplorativa e preprocessing (06/12/2026)
Esecuzioni locali comunicate dall'utente: `preparazione/verifica_dataset.py` e `preparazione/prepara_dataset.py`. Il primo legge il CSV in UTF-8-sig e produce un report diagnostico; il secondo seleziona 14 colonne, valida le chiavi e gli estremi, elimina gli autoarchi, costruisce l'anagrafica dei club e genera due grafici.

- 141.538 record, 48 colonne, anni 2005–2024 senza anni mancanti; nessun duplicato integrale né chiave ripetuta o mancante.
- Mancanti: fee 13, fee_cleaned 75.472. Nessuna imputazione o esclusione per informazioni economiche: il peso è la frequenza.
- 1.531 ID di club; 938 ID con più nomi, 10 nomi associati a più ID. ID trattati come stringhe. Nome rappresentativo: più frequente tra entrambi gli estremi dei record validi, poi lunghezza decrescente e ordine alfabetico.
- Nessuna possibile entità non societaria segnalata dal controllo euristico; non equivale a verifica esaustiva. Nessuna anomalia di codifica segnalata per source_club e target_club; current_club e last_club contengono sequenze sospette e non sono usate.
- Grafo diagnostico: 70.070 archi, 1 WCC, 38 SCC, un self-loop. Rimosso esclusivamente il record 1041958_2023_s_40_40 (G. Bordeaux → FC Girondins Bordeaux, ID 40, estate 2023).
- Dopo pulizia: 141.537 record, 1.531 ID, 70.069 coppie orientate, somma frequenze 141.537, nessun self-loop. I conteggi per anno e per categoria sommano entrambi a 141.537.
- Tipologie: gratuiti 40.987; prestiti 33.104; rientri 31.629; altro/importo non classificato 35.804; mancanti 13. La classificazione è euristica, non una certificazione del tipo contrattuale.
- Correzione tecnica: `set_xticks` e `tick_params` separati per la rotazione delle etichette; nuova esecuzione conclusa senza errori.

Output: `dati/trasferimenti_puliti.csv` (20.569.249 byte), `dati/club.csv` (28.926 byte), `risultati/verifica_dataset.txt`, `risultati/trasferimenti_per_anno.png`, `risultati/tipologie_trasferimenti.png`. I PNG sono stati controllati visivamente. Entrambi i CSV derivati sono esclusi da Git perché riproducibili e in attesa di verifica della licenza.

## 9. Costruzione e verifica della rete (06/12/2026)
Lo script `rete/costruisci_grafo.py` carica gli estremi dei trasferimenti validi e l'anagrafica, controlla valori mancanti, duplicati degli ID anagrafici, assenza di autoarchi e coincidenza degli insiemi di ID. Aggrega le coppie ordinate mediante `groupby().size()` e crea un `nx.DiGraph` con ID stringa, attributo nodale `nome` e peso intero `weight`.

Risultati dell'esecuzione locale: 1.531 nodi, 70.069 archi, somma pesi 141.537, zero autoarchi, una WCC, 38 SCC, peso minimo 1 e massimo 102. La rilettura del GraphML ha preservato orientamento, attributi nodali e pesi di tutte le coppie ordinate. File generato: `rete/rete_trasferimenti.graphml` (5.725.586 byte); report: `risultati/verifica_grafo.txt`. Il GraphML è rigenerabile ed è escluso da Git in attesa della verifica della licenza.

## 10. Analisi strutturale (06/12/2026)
Commit della costruzione del grafo: `24e73c2`, pubblicato su main. Lo script `analisi/analizza_struttura.py` legge il GraphML e calcola gradi, strength, componenti, reciprocità, clustering non pesato e distanze esatte tramite BFS. Le distanze orientate si riferiscono alla maggiore SCC; quelle non orientate alla proiezione dell’intera WCC. Le frequenze non vengono trattate come distanze.

- Densità orientata 0,02991295; proiezione non orientata con 48.132 archi e densità 0,04109579.
- 43.281 archi con peso unitario (61,77%); peso medio 2,0200, mediano 1, massimo 102.
- 1 WCC, 38 SCC: 1.494 nodi nella maggiore (97,58%), 37 componenti singole. Tre nodi hanno in-degree zero e 34 out-degree zero; nessun isolato.
- Distanza media e diametro maggiore SCC: 2,567993 e 6; proiezione non orientata: 2,409122 e 5. Le popolazioni non coincidono.
- 43.874 archi reciproci, 21.937 coppie bidirezionali; reciprocità 0,626154. Clustering medio orientato 0,359267 e non orientato 0,380584.
- Verifica indipendente del CSV allegato: 1.531 righe, 9 colonne, ID univoci, nessun mancante; grado totale uguale alla somma dei gradi entrante e uscente per ogni nodo. Somme dei gradi in/out pari ciascuna a 70.069; somme delle strength in/out pari ciascuna a 141.537; medie dei clustering coerenti con il report.
- Udinese: grado in 223, out 217, totale 440. Genoa: strength in 656, out 701. Arco massimo NK Lokomotiva → GNK Dinamo Zagreb (102), inverso 87.
- Output: `risultati/analisi_strutturale.txt`, `risultati/metriche_strutturali_club.csv`, `risultati/distribuzione_gradi.png`, `risultati/distribuzione_pesi.png`, `risultati/componenti_forti.png`. Tre grafici controllati visivamente. Il CSV delle metriche per club è rigenerabile: se ne propone l’esclusione da Git in attesa della verifica della licenza; conservare report e grafici aggregati secondo il criterio già adottato.

## 11. Misure di centralità (06/12/2026)
Commit della fase strutturale: `89f8331`, pubblicato su main. Lo script `analisi/analizza_centralita.py` carica GraphML e CSV strutturale, verifica ID, gradi e strength, normalizza i gradi per n−1 e calcola closeness entrante e uscente con correzione Wasserman-Faust (grafo inverso per la seconda), betweenness esatta normalizzata non pesata, eigenvector non pesata sulla maggiore SCC (max_iter=5000, tol=1e-10) e PageRank pesato sul grafo completo (alpha=0,85, max_iter=1000, tol=1e-12).

- Validazione indipendente del CSV: 1.531 righe, 17 colonne, 1.531 ID distinti, 37 valori mancanti esclusivamente per eigenvector, nessuna centralità negativa, somma PageRank e norma euclidea eigenvector unitarie entro precisione numerica. Le nove colonne strutturali coincidono con il CSV precedente; normalizzazione verificata.
- Spearman sulle otto centralità e sui 1.494 nodi comuni: matrice 8×8 ricalcolata esattamente con lettura CSV `float_precision="round_trip"`. Con parser standard scostamento massimo 0,00007567, legato alla precisione e ai ranghi. La somma in virgola mobile delle centralità di grado può anche distinguere numericamente gradi totali teoricamente uguali: le differenze minime non cambiano le conclusioni, ma le parità vanno interpretate sul grado intero.
- Udinese prima per degree in/out/totale (0,14575163; 0,14183007; 0,28758170), closeness in/out (0,49601748; 0,50547459) e betweenness (0,01184202). Chelsea primo per eigenvector (0,10037812), Genoa primo per PageRank (0,00321981). Olympiacos nelle prime cinque posizioni di tutte le otto graduatorie.
- Output: `centralita_club.csv`, `correlazioni_centralita.csv`, `analisi_centralita.txt`, `closeness.png`, `centralita_avanzate.png`, `correlazioni_centralita.png`, tutti in `risultati/`. Grafici controllati visivamente; curare la leggibilità della figura a tre pannelli nell'impaginazione finale. Escludere il CSV per club, conservare matrice aggregata, report e figure.

## 12. Strutture e comunità – fase 7
- Script `analisi/analizza_comunita.py`: censimento esatto delle 16 triadi sul grafo orientato, core_number e clique sulla proiezione non orientata, Louvain orientato e pesato (resolution=1, seed=42).
- Triadi: 596.929.245 totali, 4.239.618 debolmente connesse; somma delle frequenze verificata. Core massimo 55, 291 nodi, 13.078 archi.
- Clique: 100.000 massimali esaminate, distribuzione delle frequenze verificata; maggiore dimensione osservata 29, limite superiore 56, massimo globale non certificato. Risultati parziali non rappresentativi.
- Louvain: 14 comunità, modularità 0,62992280, 101.806 trasferimenti interni e 39.731 esterni. Quota aggregata dei paesi prevalenti 838/1531; C4 presenta parità Stati Uniti/Uruguay.
- Controlli sui CSV: 1.531 ID distinti, cinque colonne in strutture_club.csv, nessun mancante, 291 core number pari a 55; dimensioni e composizione geografica di tutte le comunità coerenti con sintesi_comunita.csv; somma trasferimenti interni coerente con report.
- Output in risultati/: analisi_comunita.txt, strutture_club.csv, sintesi_comunita.csv, triadi.png, distribuzione_core.png, dimensione_comunita.png, rete_comunita.png. Il grafico aggregato mostra solo 25 archi; i nodi apparentemente isolati non sono necessariamente isolati nella rete aggregata completa.
- Escludere strutture_club.csv da Git; conservare sintesi aggregata, report e figure. Corretto spazio finale superfluo nel README.

## 13. Prossimo passo
Revisione e completamento della tesina, verifica della fonte e della licenza, test di riproducibilità. Non sono stati ricalcolati indipendentemente modularità, clique o core sul GraphML reale; sono stati verificati report, CSV e grafici.

## 14. Revisione finale – fase 8
Tiago Cumetti, *Football Transfers Dataset (2005–2024)*, Zenodo, DOI: https://doi.org/10.5281/zenodo.17921143. Documentazione dell’autore: https://github.com/TiagoCumetti/football_transfers_dataset (consultata il 6 dicembre 2026). Il README dichiara licenza CC BY 4.0, 50 campionati nazionali, 41.734 calciatori e dati raccolti da Transfermarkt. La scheda Zenodo non è stata consultabile direttamente durante questa verifica.
Il campo country indica il paese del campionato. La verifica di riproducibilità in ambiente separato resta da eseguire. La ricerca parziale delle clique può variare con l’ordine di enumerazione e il seed di hash Python; non è richiesta identità byte per byte dei report o PNG.

## 15. Integrazioni comparative (06/12/2026)
Commit delle centralità `f4613a1`; commit strutture e comunità `efa76cb`. Dopo il confronto con le tesine di esempio sono stati aggiunti soltanto due script, senza nuove dipendenze.

- `analisi/analizza_ego.py`: legge GraphML e `risultati/strutture_club.csv` (richiede quindi l'esecuzione di analizza_comunita.py). Ego ID 506, 418, 281; sottografo indotto da ego e vicini entranti/uscenti; figure limitate ai 12 partner per peso totale. Output `analisi_ego.txt`, `ego_506.png`, `ego_418.png`, `ego_281.png`.
- `analisi/analizza_scenari.py`: legge il CSV pulito, verifica nodi e pesi contro GraphML, ricostruisce quattro grafi quinquennali e uno scenario senza diciture fee contenenti loan; mantiene i fee ignoti. Louvain orientato pesato seed 42 resolution 1, PageRank alpha 0,85, rango relativo con parità medie. Output `analisi_scenari.txt`, `confronto_temporale.png`, `pagerank_temporale.png`, `confronto_prestiti.png`.
- Esecuzioni locali concluse senza errori; report e sei grafici controllati. I quattro periodi conservano 141.537 movimenti; lo scenario ridotto ne conserva 76.804. Reciprocità 0,626154 → 0,380954. Nessun nuovo CSV. Le metriche non sono state ricalcolate indipendentemente sul GraphML reale.
- Pipeline definitiva: gli otto script nell'ordine riportato nel README. Verifica da clone pulito ancora da eseguire; confrontare report numerici tenendo conto delle possibili variazioni di enumerazione delle clique e delle partizioni euristiche.

## 16. Verifica di riproducibilità originaria (06/12/2026)
La pipeline degli otto script è stata eseguita da una copia separata del repository con il solo CSV originale e le dipendenze fissate. Tempo rilevato nell'ambiente locale: 2 min 54 s. Sei report su sette coincidevano; la differenza riguardava l'ordine dell'enumerazione parziale delle clique. Non equivale a verifica byte per byte di tutti i PNG o a certificazione della clique massima. Questa sezione aggiorna lo stato storico delle verifiche rimaste aperte nei paragrafi precedenti.

## 17. Revisione grafica e documentale (11/12/2026)
La revisione ha aggiornato esclusivamente la presentazione delle elaborazioni scientifiche già svolte. Sono stati modificati `preparazione/prepara_dataset.py`, `analisi/analizza_struttura.py`, `analisi/analizza_centralita.py`, `analisi/analizza_comunita.py`, `analisi/analizza_ego.py` e `analisi/analizza_scenari.py`. Il nuovo modulo `stile_grafici.py` contiene palette, configurazione Matplotlib, titoli, note, formattazione e salvataggio a 220 dpi. Nessuna nuova dipendenza o metrica. `preparazione/verifica_dataset.py`, `rete/costruisci_grafo.py` e `requirements.txt` sono invariati.

Le 18 figure sono state rigenerate in sei fasi in cartelle temporanee sul computer del gruppo, con backup fuori dal repository e installazione condizionata al confronto dei risultati. Le figure includono titoli contestuali, legende, annotazioni e note metodologiche. Le graduatorie delle centralità sono disposte verticalmente; le comunità mantengono colori coerenti nelle due figure; gli ego network distinguono archi entranti/uscenti e usano una scala comune degli spessori; gli indicatori degli scenari sono rappresentati su scale comparabili.

### Controlli scientifici
- Fase 1: i due CSV preparati e tutti i conteggi sono risultati identici byte per byte.
- Fase 2: CSV strutturale e report identici; GraphML invariato.
- Fase 3: due CSV e report delle centralità identici.
- Fase 4: due CSV identici e report identico fuori dalla sezione clique. Il primo tentativo si è fermato perché la dimensione maggiore osservata era 30 anziché 29. Il controllo successivo valida completezza e massimalità delle clique riportate, coerenza del numero di clique esaminate e limite teorico, senza richiedere identità dell'enumerazione parziale. Nell'esecuzione conclusiva sono state validate le clique di 29 nodi originale e rigenerata. La clique di 30 nodi del primo tentativo non è stata verificata indipendentemente; non si assume un nuovo limite inferiore certificato. Il report originale è rimasto invariato.
- Fase 5: report degli ego network identico.
- Fase 6: report degli scenari identico.
- Il confronto degli inventari pre/post-grafici conferma l'identità degli hash dei dataset, del GraphML, dei cinque CSV delle analisi e dei sette report. Il nuovo archivio documentale contiene 46 file (sono esclusi i tre file in `dati/` e il GraphML); i file omessi sono stati confrontati tramite i manifest locali, non ricalcolati in ambiente remoto.

### Struttura e relazione
Inventario iniziale: 49 file, 96.263.342 byte. Dopo la revisione grafica: 50 file, 98.662.276 byte, 42 versionati, 7 ignorati, 1 non versionato (`stile_grafici.py`). Nessun duplicato esatto SHA-256 o nome ripetuto rilevato. L'ambiente virtuale e le cache rigenerabili sono esclusi. Non è stata necessaria alcuna eliminazione o archiviazione di esperimenti storici. Restano una sola tesina Word e una sola PDF nella cartella `relazione/`.

La relazione Markdown, Word e PDF è stata riorganizzata in nove capitoli, con numerazione delle figure e delle tabelle per capitolo, spiegazioni teoriche integrate, commenti specifici alle 18 figure e limiti delle interpretazioni. La tipografia riprende il PDF definitivo del Progetto 1 al commit `1be58a8` (Liberation Serif); il frontespizio conserva lo stemma e i dati istituzionali di riferimento, lasciando non compilati componenti e anno accademico. I documenti sostituiscono le versioni precedenti senza creare duplicati. README aggiornato con la struttura e il modulo condiviso; l'ordine degli otto script è invariato.

### Verifiche ancora aperte
Eseguire l'inventario dopo l'installazione documentale, la prova finale integrale in ambiente separato e la verifica Git prima del commit/push. Confermare frontespizio e approvazione del dataset; la scheda Zenodo non è stata consultata direttamente nella verifica originaria. Non considerare i risultati parziali delle clique un censimento esaustivo. Non modificare i file degli altri progetti e non aggiungere dataset voluminosi al repository.

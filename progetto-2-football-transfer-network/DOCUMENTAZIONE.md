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
- [ ] Proprietà strutturali: gradi, densità, componenti, distanze, reciprocità, clustering.
- [ ] Centralità: grado, closeness, betweenness, eigenvector, PageRank.
- [ ] Triadi, clique, k-core e comunità, previa verifica di fattibilità e utilità.
- [ ] Revisione tesina, riproducibilità e orale.

Analisi temporali, ego-network e omofilia restano facoltative. Evitare configurazioni ridondanti; non introdurre approfondimenti significativi senza approvazione.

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

Risultati dell'esecuzione locale: 1.531 nodi, 70.069 archi, somma pesi 141.537, zero autoarchi, una WCC, 38 SCC, peso minimo 1 e massimo 102. La rilettura del GraphML ha preservato orientamento, attributi nodali e pesi di tutte le coppie ordinate. File generato: `rete/rete_trasferimenti.graphml` (5.725.586 byte); report: `risultati/verifica_grafo.txt`. Il GraphML è rigenerabile e viene proposto per l'esclusione da Git in attesa della verifica della licenza.

## 10. Prossimo passo
Consolidare il commit della Fase 4 e analizzare proprietà strutturali, componenti, distanze, reciprocità e clustering. Metadati e licenza ancora da confermare.

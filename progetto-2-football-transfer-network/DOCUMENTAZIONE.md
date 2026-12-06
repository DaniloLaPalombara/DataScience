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

Valori preliminari da riprodurre: 1.531 nodi, 70.069 archi, una componente debolmente connessa. Non sono risultati verificati in questa fase.

## 5. Modellazione proposta
Grafo `nx.DiGraph()` con ID dei club come chiavi e nomi come attributi. Un arco orientato dalla provenienza alla destinazione; peso pari al numero di trasferimenti validi aggregati. Controllare identità dei club, duplicati, chiavi mancanti, autoarchi, eventuali entità non societarie e coerenza dei metadati. L'inclusione di prestiti e rientri è proposta, non ancora definitiva. Per i cammini minimi usare inizialmente distanze non pesate: la frequenza non è direttamente una distanza. Distinguere componenti forti e deboli e dichiarare eventuali proiezioni non orientate.

## 6. Roadmap
- [x] Definizione preliminare degli obiettivi e delle metodologie.
- [x] Verifica ambiente, dipendenze, presenza CSV e regole Git.
- [ ] Salvataggio documenti iniziali e commit di configurazione.
- [ ] Analisi esplorativa e preprocessing.
- [ ] Costruzione e verifica del grafo.
- [ ] Proprietà strutturali: gradi, densità, componenti, distanze, reciprocità, clustering.
- [ ] Centralità: grado, closeness, betweenness, eigenvector, PageRank.
- [ ] Triadi, clique, k-core e comunità, previa verifica di fattibilità e utilità.
- [ ] Revisione tesina, riproducibilità e orale.

Analisi temporali, ego-network e omofilia restano facoltative. Evitare configurazioni ridondanti; non introdurre approfondimenti significativi senza approvazione.

## 7. Riproducibilità e orale
Seguire i comandi del README. Prima dei commit aggiungere esplicitamente i file del Progetto 2 e controllare lo staging. Per l'orale: saper distinguere nodi, archi, pesi, numero di trasferimenti e numero di relazioni, grado entrante e uscente, componente debole e forte. Le altre metriche saranno documentate dopo l'implementazione.

## 8. Prossimo passo
Verificare il CSV con uno script dedicato senza alterarlo. Nessun risultato scientifico definitivo è stato ancora ottenuto.

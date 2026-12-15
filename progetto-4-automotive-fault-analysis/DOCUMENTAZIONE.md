# Progetto 4 – Automotive Fault Analysis

## Registro di sviluppo

- 13/12/2026 – Fase 2: audit eseguito sul PC del gruppo con Python 3.10.11 e pandas 2.2.3; tutti i conteggi di riferimento riprodotti. Primo commit ancora da verificare.

- 13/12/2026 – Fase 1: avvio autorizzato dall'utente (approvazione, dataset, repository e ambiente dichiarati pronti). Consultate la consegna, le due tesine di esempio 2024/2025 e le sezioni pertinenti delle slide; verificato il dizionario ufficiale NHTSA. Nessun dato effettivo ancora analizzato.
- Responsabile principale: Persona B. Budget: 35–45 ore, obiettivo 40 ore. Sviluppo in Python e VS Code, nel piano comune di tre settimane (massimo quattro).

## 1. Obiettivi e requisiti

Classificare segnalazioni di sicurezza automobilistica NHTSA ricevute nel periodo 2020–2024 (criterio temporale proposto: LDATE, da verificare sul file). Usare CDESCR come input testuale e COMPDESC come etichetta, secondo la proposta sottoposta al docente. Classificazione multiclasse single-label sulle otto classi ENGINE, ELECTRICAL SYSTEM, POWER TRAIN, STEERING, SERVICE BRAKES, AIR BAGS, FUEL/PROPULSION SYSTEM, SUSPENSION. Escludere segnalazioni associate a più categorie, descrizioni con riferimenti espliciti ai componenti, testi troppo brevi e duplicati. Verificare che il modello non si limiti al riconoscimento del nome della categoria. Usare lo stesso corpus finale preprocessato per Text Classification e Information Extraction; eventuali trasformazioni specifiche non devono cambiare le osservazioni condivise.

Il modello predice la categoria registrata, non certifica un guasto né la sua causa. La consegna richiede almeno un task per ciascuna delle due famiglie NLP, descrizione/analisi esplorativa e approvazione preventiva del dataset.

## 2. Dataset e variabili

Fonte primaria: https://static.nhtsa.gov/odi/ffdd/cmpl/CMPL.txt (consultata il 13/12/2026; versione dichiarata 30/04/2026). Il dizionario descrive file delimitati da tab e date YYYYMMDD; il formato aggiornato prevede 51 campi, con gli ultimi due aggiunti nel 2026. Non si presume che la copia locale abbia tale versione.

| Campo | Posizione NHTSA (da 1) | Significato / uso |
|---|---:|---|
| CMPLID | 1 | Identificativo del record, aggiornabile; controllo integrità |
| ODINO | 2 | Riferimento segnalazione, ripetibile per più componenti; raggruppamento |
| YEARTXT | 6 | Anno modello del veicolo, non anno della segnalazione |
| FAILDATE | 8 | Data dell'incidente |
| COMPDESC | 12 | Descrizione del componente; label proposta |
| LDATE | 17 | Data ricezione segnalazione; criterio temporale proposto |
| CDESCR | 20 | Descrizione della segnalazione; unico input del classificatore |
| PROD_TYPE | 46 | Tipo prodotto; V indica veicoli, da controllare |

Nome file, formato effettivo, data di download, checksum, codifica, colonne, numerosità e distribuzione: da rilevare. La fonte distingue file complessivo e archivi quinquennali per data di ricezione. I dati possono essere aggiornati nel tempo: registrare la versione locale.

## 3. Materiale didattico ed esempi

- Consegna-progetti.txt: NLP con almeno un task di classificazione e uno di estrazione; esempi da valutare criticamente.
- Parte X, slide 7–8: distinzione fra classificazione ed estrazione.
- Parte XI, slide 3–6: pipeline; 7–12 acquisizione; 13–14 ripulitura; 15–32 preprocessing; 33–37 feature engineering; 38–48 modeling; 49–55 valutazione.
- Parte XII, slide 16–19: Bag of Words; 20–24: TF-IDF.
- Parte XIII, slide 4–5: multiclasse e multilabel; 14–16 pipeline; 23–29 Naive Bayes; 30–32 regressione logistica; 33–35 SVM; 59–62 interpretazione.
- Parte XIV, slide 3 e 7–9: estrazione con pattern e famiglie IE; 14–16 Keyphrase Extraction; 17–24 NER.
- Archivio Progetto 4 - esempio-20261110.zip: `nlp.pdf` (Sentiment140, Word2Vec, BiLSTM, analisi descrittiva, valutazione) e `NLP.pdf` (social network, WordCloud, sentiment analysis, FastText). Riferimenti strutturali, non prescrizioni. WordCloud da sola non è il task IE che intendiamo progettare.

Le tecniche citate sono presenti nelle slide, ma non costituiscono ancora scelte definitive di implementazione.

## 4. Analisi preliminare e filtraggio

Proposta: verificare struttura e campione; verificare periodo e tipo prodotto; analizzare tutte le categorie per ODINO prima di selezionare le otto classi; escludere segnalazioni con più categorie anche se solo una è tra le otto; controllare eventuali valori composti e sottocategorie prima di stabilire una normalizzazione. Misurare dati mancanti, duplicati esatti e descrizioni simili, anche con label discordanti. Definire un dizionario motivato di termini espliciti, uguale per tutte le classi e indipendente dalla vera label del singolo record; controllare falsi positivi e perdita di dati per classe. Soglia minima di lunghezza da definire con analisi dei dati. Conservare negazioni, numeri e unità utili all'IE nel corpus comune. L'ordine esecutivo preciso sarà definito dopo l'ispezione del file.

| Fase | Record / segnalazioni | Esclusi | Note |
|---|---|---|---|
| File originale | Da misurare | — | Distinguere righe e ODINO unici |
| Periodo e prodotto | Da misurare | Da misurare | |
| Single-label e 8 classi | Da misurare | Da misurare | Controllare le categorie esterne |
| Testi mancanti, duplicati e troppo brevi | Da misurare | Da misurare | Registrare separatamente ogni filtro |
| Riferimenti espliciti ai componenti | Da misurare | Da misurare | Distribuzione per classe |
| Corpus finale | Da misurare | — | Identificativi unici e versione condivisa |

## 5. Pipeline, classificazione e Information Extraction

Da implementare. Ipotesi da valutare: BoW/TF-IDF, baseline e classificatori tradizionali trattati nel corso; split senza sovrapposizioni di segnalazioni o duplicati, apprendimento del vocabolario e dei pesi solo sul training set. Valutazione candidata: accuracy, precision, recall, F1 per classe e macro-F1, matrice di confusione. Per IE, studiare estrazione di keyphrase e/o entità/pattern (ad es. velocità, condizioni di guida, sintomi), sulla base del corpus effettivo; definire un riferimento annotato per la valutazione quando necessario. Non usare COMPDESC o metadati come input del classificatore; per IE estrarre dal testo e non semplicemente copiare campi già strutturati.

## 6. Problemi, alternative e limiti

- ODINO ripetibile: filtrare prima le classi può nascondere la natura multilabel.
- Label esplicite: scorciatoia lessicale, non necessariamente leakage in senso stretto; un filtro dipendente dalla vera label potrebbe introdurre distorsioni. Verificare termini indiretti e boilerplate senza cancellare sintomi utili.
- Duplicati e split: rischio di stime ottimistiche; evitare che descrizioni identiche o quasi identiche attraversino train e test.
- Sbilanciamento: quantificare la perdita per classe; non riequilibrare il test set artificialmente.
- Label potenzialmente rumorose; i reclami non equivalgono a diagnosi verificate né consentono di stimare tassi reali di guasto della flotta.
- I risultati sul corpus filtrato non si generalizzano automaticamente a tutte le segnalazioni NHTSA.

## 7. Risultati

Nessun esperimento di classificazione o Information Extraction eseguito. Le prime numerosità osservate sono riportate nella sezione 11.

## 8. Riproducibilità e Git

Repository: https://github.com/DaniloLaPalombara/DataScience. Cartella indipendente del progetto, nome da confermare in base alla struttura esistente. Conservare dati originali e derivati in locale, esclusi da Git, così come ambiente virtuale e credenziali. Versionare codice, documentazione, dipendenze e risultati leggeri non sensibili. Registrare URL effettivo di download, data, hash e istruzioni di ricostruzione. Nessuna modifica remota effettuata. Comandi e versione Python effettiva da documentare al setup.

## 9. Preparazione orale – entrambi i componenti

Fase 1: distinguere Text Classification da Information Extraction, record da segnalazione, classi multiple da classificazione multiclasse single-label, anno modello da data di ricezione, label registrata da diagnosi. Spiegare perché l'analisi di ODINO deve precedere la selezione delle classi e perché il corpus comune deve conservare informazioni utili a entrambi i task.

## 10. Prossimo passo

Verificare struttura del repository e nome/formato del dataset locale. Ispezionare il file senza filtri, senza alterare dati originali, e registrare la prima analisi quantitativa. Tesina da avviare in parallelo con i primi risultati verificati; nessun capitolo definitivo ancora redatto.


## 11. Fase 1 – Ispezione dei file effettivi (13/12/2026)

File ricevuti: `CMPL.txt` (dizionario, aggiornato al 30/04/2026) e `COMPLAINTS_RECEIVED_2020-2024(1).zip`. Lo ZIP contiene un solo file `COMPLAINTS_RECEIVED_2020-2024.txt` (326.692.830 byte non compressi; archivio 75.874.966 byte).
SHA-256 dello ZIP: `f1f746d06e27b8388786bc13078fef80445dc77e1d819a1f9c9337d7ea9fe76f`.
Data di download originale non comunicata. Fonte di acquisizione da registrare; non confondere la data della documentazione con quella dello snapshot.

### Verifiche effettivamente eseguite

Lettura integrale in streaming dallo ZIP, separazione per TAB, rimozione dei soli terminatori CR/LF, controllo del numero di campi e decodifica UTF-8 rigorosa. Tutte le 418.884 righe hanno 51 campi e sono decodificabili in UTF-8. Il file non ha intestazione. Le posizioni (a partire da 1) di CMPLID, ODINO, COMPDESC, LDATE, CDESCR e PROD_TYPE sono rispettivamente 1, 2, 12, 17, 20 e 46. CMPLID è univoco. Nessun ODINO vuoto, nessuna descrizione vuota o di soli spazi; due record con COMPDESC vuoto. LDATE minimo 20200101, massimo 20241231.

| Anno di ricezione | Record |
|---|---:|
| 2020 | 83.356 |
| 2021 | 69.128 |
| 2022 | 76.628 |
| 2023 | 91.757 |
| 2024 | 98.015 |
| Totale | 418.884 |

Tipi prodotto: V 413.239; T 3.091; E 1.696; C 851; vuoto 7. Sono conteggi di righe, non di reclami unici. PROD_TYPE=V è un filtro candidato coerente con il dominio automobilistico, non prova che siano esclusivamente autovetture.

### Simulazione preliminare dei filtri strutturali (nessun corpus finale salvato)

Raggruppamento sull'intero file per ODINO, conteggio dei valori distinti esatti di COMPDESC (includendo anche il valore vuoto). Non effettuata aggregazione di sottocategorie.

| Passaggio simulato | Record | ODINO distinti |
|---|---:|---:|
| Originale | 418.884 | 291.999 |
| Un solo valore distinto di COMPDESC | 206.023 | 203.814 |
| Ulteriore selezione PROD_TYPE=V | 202.894 | 202.894 |
| Ulteriore selezione delle otto label esatte | 123.670 | 123.670 |

88.185 ODINO hanno più valori distinti di COMPDESC (30,20% circa). 2.162 ODINO con un solo valore distinto sono associati a più righe nel file originale. I due record con label vuota non appartengono alle otto classi. Prima di filtrare definitivamente occorrerà verificare la semantica delle categorie, i gruppi con prodotti diversi e il trattamento dei valori mancanti. La sequenza sopra è una simulazione proposta, non una scelta definitiva approvata. ENGINE AND ENGINE COOLING è un valore distinto da ENGINE: non aggregato.

| Label | Record originali (tutti i prodotti) | Candidati dopo simulazione |
|---|---:|---:|
| ENGINE | 59.770 | 31.262 |
| ELECTRICAL SYSTEM | 48.954 | 16.642 |
| POWER TRAIN | 38.004 | 20.879 |
| STEERING | 28.889 | 17.234 |
| SERVICE BRAKES | 25.359 | 12.027 |
| AIR BAGS | 19.292 | 12.614 |
| FUEL/PROPULSION SYSTEM | 18.665 | 8.049 |
| SUSPENSION | 11.682 | 4.963 |
| Totale | 250.615 | 123.670 |

### Prime criticità

Nel sottoinsieme candidato: 1.288 righe eccedenti rispetto alle descrizioni distinte, con 481 gruppi ripetuti e 28 gruppi che presentano più label. Metodo preliminare: strip e lowercase ASCII sui byte originali, hash BLAKE2b a 128 bit; nessuna normalizzazione interna degli spazi e nessun confronto semantico. Da verificare con normalizzazione Unicode e controlli dei testi prima della rimozione definitiva.
Lunghezza per parole separate da whitespace: minimo 1, mediana 82, media 95,70, massimo 430; percentili 5 e 10 pari a 12 e 21 parole. Soglia minima non ancora scelta. Rapporto tra classe più numerosa e meno numerosa circa 6,3:1, prima del filtraggio lessicale. Non è stato applicato alcun filtro per termini espliciti, né calcolata alcuna metrica predittiva.

### Riproducibilità e prossimo passo

Le verifiche sono state eseguite sui file caricati in chat con Python e pandas, senza modificare il file originale. Non è stato ancora creato o eseguito uno script nel repository locale dell'utente. Confermare il percorso della cartella del progetto e lo stato Git, poi implementare lo script di importazione e audit riproducibile, registrare i conteggi ed eseguire il commit dei soli file leggeri. Il dataset e i testi delle segnalazioni restano locali. Conservare negazioni, numeri e unità per entrambi i task. Progettare i filtri lessicali prima della valutazione finale, senza utilizzare il test per ottimizzarli.

Per l'orale: spiegare lo schema TAB e le 51 colonne, perché una riga non equivale a una segnalazione, perché LDATE e YEARTXT sono diversi, perché il filtro sulle categorie va dopo il raggruppamento, come distinguere descrizioni duplicate con label coerente da quelle discordanti e perché il corpus candidato non coincide con quello finale.

## 12. Configurazione e script riproducibile (13/12/2026)

Dallo screenshot dell'Explorer VS Code risulta che il repository usa nomi `progetto-N-nome` e, nel progetto 3, cartelle `dati` e `relazione`. Si propone `progetto-4-automotive-fault-analysis`, con script inizialmente nella radice, `dati/originali/` per lo ZIP e il dizionario, `relazione/` per la tesina. `.gitignore` locale esclude tutti i dati e gli ambienti virtuali. Non utilizzare l'ambiente Rasa del progetto 3.

Creati localmente `01_analisi_dataset.py`, `README.md`, `requirements.txt` (pandas 2.2.3, versione verificata nell'ambiente di prova), `.gitignore`. Lo script legge l'archivio senza estrarlo, verifica ogni riga e importa in un DataFrame le sei colonne necessarie. Interrompe l'esecuzione se ci sono righe malformate o non decodificabili, per non ignorare dati silenziosamente. Stampa statistiche di integrità, date, tipi prodotto, categorie per ODINO, simulazione dei filtri strutturali, lunghezze e duplicati. Per i duplicati usa direttamente la chiave testuale in byte con strip e lowercase ASCII, senza hashing, replicando il criterio della sezione 11. Le date non valide o mancanti sono zero.

Test eseguito sull'intero ZIP caricato dall'utente, con pandas 2.2.3: completato senza errori; tutti i conteggi della sezione 11 riprodotti. Nessun dataset finale salvato. Nessuna modifica al repository remoto o agli altri progetti. La versione Python locale dell'utente e l'esecuzione in VS Code restano da verificare. Per riprodurre, copiare lo ZIP e CMPL.txt in `dati/originali/`, rinominare lo ZIP `COMPLAINTS_RECEIVED_2020-2024.zip`, installare le dipendenze nell'ambiente dedicato ed eseguire `python 01_analisi_dataset.py`. Il codice non applica ancora filtri testuali e non addestra modelli.

Concetti per l'orale: acquisizione e controllo qualità (Parte XI, slide 3–12), rappresentazione tabellare delle segnalazioni, chiavi e raggruppamento ODINO, classificazione multiclasse vs multilabel (Parte XIII, slide 4–5), conteggi di duplicati e conflitti. Prossimo passo: verificare l'esecuzione locale e poi analizzare le espressioni esplicite delle label per definire un filtro motivato e comune a tutti i testi.

## 13. Verifica dell'ambiente locale (13/12/2026)

L'utente ha confermato la creazione della cartella del progetto in VS Code e ha eseguito il comando di verifica dell'interprete e di pandas. Output comunicato: Python 3.10.11, Windows 64 bit (AMD64), pandas 2.2.3; l'eseguibile appartiene a `progetto-4-automotive-fault-analysis/.venv/Scripts/python.exe`. L'ambiente dedicato è dunque verificato per l'interprete e la dipendenza iniziale. Non occorre aggiornare Python per questa fase.

Durante l'attivazione PowerShell ha restituito `PSSecurityException` / `UnauthorizedAccess` perché l'esecuzione di script era disabilitata. È stato indicato `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` prima di ripetere `.\\.venv\\Scripts\\Activate.ps1`: la modifica vale soltanto per la sessione corrente. In alternativa è possibile invocare direttamente `.\\.venv\\Scripts\\python.exe` senza attivazione. Non è stato verificato quale alternativa sia stata effettivamente utilizzata dall'utente; il percorso dell'interprete conferma comunque l'ambiente corretto.

Prossimo passo: controllare che lo ZIP e CMPL.txt siano in `dati/originali/`, quindi eseguire `python 01_analisi_dataset.py` e confrontare l'output con i conteggi della sezione 11. L'esecuzione locale dello script e il primo commit non sono ancora confermati. Nessuna nuova libreria necessaria, nessun filtro definitivo applicato.

Per l'orale: saper distinguere ambiente virtuale e interprete di sistema, comprendere il ruolo di requirements.txt nella riproducibilità e spiegare perché i dati originali e .venv non devono essere versionati su Git.


## 14. Fase 2 – Analisi esplorativa riprodotta sul PC del gruppo (13/12/2026)

L'utente ha eseguito `python 01_analisi_dataset.py` nel terminale PowerShell di VS Code, con `.venv` attivo. L'output comunicato conferma tutti i risultati delle sezioni 11–12: 418.884 record, 291.999 ODINO distinti, 88.185 ODINO con più valori di categoria, 2.162 ODINO ripetuti con un solo valore, 206.023 record dopo il controllo single-label, 202.894 veicoli e 123.670 candidati (tutti con ODINO univoco). Nessun errore di lettura o data non valida; due COMPDESC vuoti. Distribuzioni per anno, tipo prodotto e classe identiche ai conteggi precedenti. L'intervallo di LDATE è 01/01/2020–31/12/2024. Il sottoinsieme candidato rappresenta il 29,52% dei record originali, non il 29,52% dei reclami distinti.

Lunghezze preliminari: media 95,696005; deviazione standard campionaria 71,148667; minimo 1; percentile 5 = 12; percentile 10 = 21; mediana 82; massimo 430. Il codice conta segmenti separati da whitespace ASCII sui byte UTF-8, non token linguistici. I duplicati sono verificati con strip e lowercase ASCII sui byte: 1.288 occorrenze eccedenti, 481 gruppi ripetuti, 28 gruppi con label discordanti. I gruppi non equivalgono a singoli record; non è ancora stabilito quanti record verranno rimossi per i conflitti. Nessun dataset finale salvato.

### Interpretazione, scelte e limiti

- L'audit raggruppa prima tutte le categorie per ODINO, poi simula il filtro `PROD_TYPE=V` e le otto classi esatte. La selezione dei veicoli resta una scelta metodologica da consolidare; non identifica esclusivamente autovetture. Il valore vuoto di COMPDESC è incluso nel conteggio dei valori distinti e non è una categoria valida per il task finale.
- Il codice usa indici di colonna ricavati manualmente da CMPL.txt, non interpreta automaticamente il dizionario. Legge il file dallo ZIP, crea un DataFrame e interrompe l'esecuzione se rileva errori strutturali o di codifica. La corrispondenza dei conteggi è verificata dall'output locale comunicato; non è stato confrontato l'hash del file locale.
- Sbilanciamento iniziale: ENGINE 31.262 vs SUSPENSION 4.963, rapporto circa 6,3:1. Non è stato applicato alcun riequilibrio.
- Prossimo passo: audit lessicale non distruttivo delle menzioni esplicite delle otto classi e delle loro varianti. Proposta da verificare: usare regole comuni, indipendenti dalla vera label del singolo record; misurare la copertura e la perdita per classe, controllare esempi di falsi positivi e negativi e distinguere nomi di componenti da sintomi. Nessuna soglia di lunghezza o lista di termini definitiva. Conservare negazioni, numeri e unità utili all'Information Extraction. Definire le regole prima della valutazione finale; eventuali affinamenti guidati dalle etichette o dalle prestazioni devono usare solo dati di sviluppo, non il test.
- Duplicati: proporre una normalizzazione Unicode e degli spazi, verificare i conflitti prima di mantenere un rappresentante; ricontrollare duplicati dopo le trasformazioni. I quasi duplicati non sono ancora stati analizzati.

### Riproducibilità e prossimo commit

Dal terminale con `.venv` attivo: `python 01_analisi_dataset.py`. La verifica locale è conclusa. Aggiornare DOCUMENTAZIONE.md e relazione/bozza_tesina.md, poi controllare `git status --short`, aggiungere solo i file del progetto 4, verificare `git diff --cached --name-only` e fare commit se non sono presenti file estranei, dataset o ambienti virtuali. Messaggio suggerito: `Progetto 4: setup e analisi esplorativa NHTSA`. Nessun commit o push risulta ancora confermato.

### Per l'orale (entrambi)

Saper spiegare: lettura dello ZIP e tracciato TAB; significato delle sei colonne utilizzate; differenza fra CMPLID e ODINO; raggruppamento e nunique; perché il controllo multilabel precede la selezione delle classi; differenza fra record e reclami distinti; interpretazione di percentili, sbilanciamento e duplicati discordanti; differenza tra conteggio preliminare di parole e tokenizzazione. Riferimenti: Parte XI, slide 3–12 (pipeline e acquisizione); Parte XIII, slide 4–5 (multiclasse e multilabel). Nessun modello addestrato e nessuna metrica predittiva disponibile.


## 15. Fase 3 – Audit sperimentale dei filtri testuali (13/12/2026)

Creato `02_analisi_label_esplicite.py`, da collocare accanto allo script 01. Riutilizza `carica_dataset()` mediante importlib.import_module, senza modificare il precedente script. Dipendenze invariate (pandas e libreria standard). Eseguito sull'intero ZIP originale nell'ambiente di prova (Python 3.13.5, pandas 2.2.3); esecuzione locale del gruppo ancora da confermare. Nessun dataset finale salvato e nessun modello addestrato.

### Normalizzazione e deduplicazione simulata

Si replica la selezione strutturale già verificata. La chiave di confronto usa Unicode NFKC, casefold, uniformazione dei trattini Unicode e degli spazi (split/join). Il testo originale non viene sovrascritto. Non vengono eliminati numeri, unità, punteggiatura in generale o negazioni. Si escludono tutti i record dei gruppi con label discordanti; per quelli coerenti si mantiene il primo ODINO in ordine lessicografico. Risultato: 29 gruppi discordanti (296 record), 1.062 copie coerenti eccedenti, 122.312 descrizioni rimanenti. Nessun testo vuoto dopo normalizzazione. Il cambiamento rispetto ai 28 gruppi precedenti dipende dalla chiave più ampia. Non è un confronto semantico; i quasi duplicati restano da verificare. Ricontrollare duplicati anche dopo la rappresentazione/preprocessing successivi.

### Audit delle menzioni esplicite

Il dizionario A contiene nomi diretti e varianti delle otto classi, incluse alcune forme vicine a sintomi (es. braking). B include A e aggiunge nomi di sottocomponenti e sigle. I dizionari sono proposte non esaustive, non una tassonomia ufficiale: la loro definizione integrale è nello script. Le regex usano confini di parola, alternative, plurali e separatori opzionali. Una regola comune a tutte le categorie scarta un testo se contiene qualsiasi termine del livello scelto; la label vera non determina l'esito del filtro. Il conteggio delle menzioni associate alla propria categoria è solo diagnostico. Non dimostra che il modello utilizzi tali termini e non misura da solo data leakage. I riferimenti espliciti sono possibili scorciatoie lessicali; il leakage tra train/test è un problema distinto.

Riferimenti didattici: Parte XI, slide 8 (regex ed euristiche); Parte XIV, slide 3 (pattern per informazioni strutturate); Parte XIII, slide 4–5 (classificazione multiclasse). NFKC/casefold, deduplicazione e dizionari specifici del dominio sono scelte implementative del progetto, non attribuite alle slide come prescrizioni.

### Risultati riproducibili

Output effettivo dello script 02:

```text
Righe con numero errato di campi: 0
Righe non decodificabili in UTF-8: 0

=== 1. DEDUPLICAZIONE SIMULATA ===
Candidati: 123670
Testi vuoti dopo normalizzazione: 0
Gruppi discordanti: 29
Record in gruppi discordanti: 296
Duplicati coerenti eccedenti: 1062
                        Prima   Dopo
COMPDESC                            
ENGINE                  31262  31047
ELECTRICAL SYSTEM       16642  16470
POWER TRAIN             20879  20788
STEERING                17234  17170
SERVICE BRAKES          12027  11975
AIR BAGS                12614  11972
FUEL/PROPULSION SYSTEM   8049   8023
SUSPENSION               4963   4867
Base deduplicata: 122312

=== 2. MENZIONI ESPLICITE ===
                          Base  Senza A  Senza B
COMPDESC                                        
ENGINE                   31047     6855     5630
ELECTRICAL SYSTEM        16470    10170     6618
POWER TRAIN              20788     5429     4169
STEERING                 17170      889      758
SERVICE BRAKES           11975     1631      710
AIR BAGS                 11972      941      896
FUEL/PROPULSION SYSTEM    8023     1946     1494
SUSPENSION                4867     2375     1519
TOTALE                  122312    30236    21794
Menzioni A: 92076 Menzioni B: 100518

Menzioni dirette della propria categoria (solo diagnostica):
ENGINE: 23089/31047 (74.37%)
ELECTRICAL SYSTEM: 3574/16470 (21.70%)
POWER TRAIN: 13367/20788 (64.30%)
STEERING: 16172/17170 (94.19%)
SERVICE BRAKES: 10200/11975 (85.18%)
AIR BAGS: 11004/11972 (91.91%)
FUEL/PROPULSION SYSTEM: 5341/8023 (66.57%)
SUSPENSION: 1870/4867 (38.42%)

=== 3. SOGLIE DI LUNGHEZZA ===
                          Base    >=10    >=20    >=30
COMPDESC                                              
ENGINE                   31047   30005   28315   26687
ELECTRICAL SYSTEM        16470   16014   14995   13826
POWER TRAIN              20788   20295   19310   18309
STEERING                 17170   16695   15717   14630
SERVICE BRAKES           11975   11600   10868   10114
AIR BAGS                 11972   11546   10712    9890
FUEL/PROPULSION SYSTEM    8023    7724    7151    6551
SUSPENSION                4867    4739    4472    4207
TOTALE                  122312  118618  111540  104214

=== 4. SCENARI COMBINATI ===
                          Base   A+10   A+20   A+30   B+10   B+20   B+30
COMPDESC                                                                
ENGINE                   31047   6250   5482   4876   5130   4483   3971
ELECTRICAL SYSTEM        16470   9763   8899   7970   6328   5683   5010
POWER TRAIN              20788   5189   4741   4316   3970   3602   3259
STEERING                 17170    817    703    580    697    600    492
SERVICE BRAKES           11975   1495   1288   1114    652    562    487
AIR BAGS                 11972    826    674    541    787    641    516
FUEL/PROPULSION SYSTEM    8023   1814   1600   1400   1375   1207   1044
SUSPENSION                4867   2272   2082   1901   1449   1318   1200
TOTALE                  122312  28426  25469  22698  20388  18096  15979

Audit terminato. Nessun dataset finale salvato.
```

### Interpretazione e decisioni da confermare

A conserva 30.236 record (24,72% della base deduplicata); B conserva 21.794 (17,82%). Con soglia di 20 segmenti separati da whitespace, A conserva 25.469 e B 18.096. Soglia candidata: 20; filtro candidato: B, coerente con la richiesta di escludere riferimenti ai componenti, ma non ancora definitivo. B+20 conserva tutte le classi, da 562 SERVICE BRAKES a 5.683 ELECTRICAL SYSTEM (rapporto circa 10,1:1); l'effetto non è uniforme tra classi. 20 segmenti non equivale a 20 token linguistici e non garantisce contenuto utile. Il filtro A include anche termini sintomatici, B include termini ambigui e trasversali (es. cylinder, rotor, sigle); sono possibili falsi positivi e negativi, variazioni ortografiche mancanti, bias verso descrizioni indirette e perdita di informazioni utili all'IE. Il corpus selezionato non rappresenterà tutte le segnalazioni NHTSA. Non compensare la perdita cambiando le regole in base alla label del record.

Prima di fissare il filtro: riservare un insieme di valutazione non usato per affinare regole o modelli (questa analisi aggregata preliminare ha già coinvolto tutto il corpus, quindi non dichiararlo mai del tutto inesplorato); effettuare revisione manuale su un campione di sviluppo stratificato di testi conservati e scartati per controllare menzioni residue, falsi positivi, qualità delle label e presenza di informazioni estraibili. Definire le regole finali senza ottimizzarle sul test. Dopo la costruzione del corpus comune, controllare duplicati/quasi duplicati e separazione train/test; fit di vocabolario, TF-IDF e altre trasformazioni apprese solo sul training. Non eliminare indiscriminatamente parole, numeri o negazioni; concordare una base testuale comune ai due task. Nessun riequilibrio o scelta definitiva in questa fase.

### Riproduzione e orale

Copiare lo script 02 nella radice del progetto e, con .venv attivo, eseguire `python 02_analisi_label_esplicite.py`. Confrontare i conteggi. Commit suggerito dopo verifica locale: `Progetto 4: audit duplicati e riferimenti espliciti`. Non includere dati o testi grezzi. Stato Git non confermato. Entrambi devono saper spiegare chiave normalizzata, conflitti tra label, regex e confini di parola, differenza tra A e B, regola indipendente dalla label, soglia di lunghezza, bias di selezione, sbilanciamento, distinzione tra scorciatoie e leakage, necessità di validare la qualità dell'IE sul medesimo corpus. Nessun dataset finale, nessuna metrica predittiva e nessuna modifica al repository remoto.

## Versione 7 — Verifica locale dello script 02 e avvio della validazione qualitativa

### Verifica locale (13 dicembre 2026)

L'output trasmesso dal gruppo coincide con tutti i conteggi della versione 6. Python 3.10.11 e pandas 2.2.3. Nessun errore di lettura. 123.670 candidati; 296 record in 29 gruppi discordanti eliminati in simulazione; 1.062 copie coerenti eccedenti; 122.312 descrizioni deduplicate. A conserva 30.236, B 21.794, B+20 18.096 (14,79% della base). Il rapporto di numerosità maggiore/minore è circa 10,11:1. L'esecuzione di 02 è confermata; stato dei commit non confermato.

### Campionamento di sviluppo

Lo script `03_validazione_filtri.py`, eseguito sull'archivio originale nell'ambiente di prova, ricostruisce la stessa base e riserva deterministicamente 24.894 ODINO (circa 20,35%) usando SHA-256 con prefisso `progetto4-v1:` e resto modulo 5 uguale a zero. Restano 97.418 record di sviluppo prima dei filtri lessicali e di lunghezza. L'insieme riservato non è il test definitivo e gli audit aggregati precedenti hanno coinvolto tutto il corpus. Prima della valutazione finale andrà verificata la separazione dei quasi duplicati e la disponibilità di tutte le classi. Le nuove regole vengono sviluppate senza ispezionare i testi riservati.

Il campione stratificato (seed 42) contiene 128 descrizioni di sviluppo con almeno 20 segmenti: per ciascuna classe 8 conservate da B, 4 scartate solo da B e 4 scartate da A. Non è rappresentativo della frequenza naturale delle classi o degli scenari. Lo script genera `dati/validazione_filtri.csv` con descrizioni originali, termini riconosciuti e colonne di annotazione vuote; non sovrascrive un file già presente. Il CSV rimane locale, non deve essere committato, perché i testi possono contenere dati personali residui. Non viene salvato il corpus finale.

### Evidenze della prima ispezione qualitativa

Dagli estratti effettivamente letti nel campione di sviluppo emergono: errori ortografici `breaks`, `breaking`, `break hose`, `break fluid`, `breaks pads` in contesti frenanti; riferimenti a `power steer motor`, `park shifter switch`, `shifter cable bushing`, `OCS sensors`, `shock replacement`, `rear shocks`, `evaporator purge valve`, assenti dal dizionario B. Testi conservati riportano sintomi utilizzabili, ad esempio perdita di potenza, difficoltà di cambiare marcia, vibrazioni su dossi, velocità e percorrenze. Altri testi riguardano solo ritardi nella riparazione di richiami o non descrivono il guasto; una segnalazione STEERING riguarda il cavo del selettore del cambio e una riguarda l'interruttore di accensione: possibili label ambigue, non errori certificati. In alcuni testi scartati solo da B compare un componente di un altro sistema (es. cylinder in un testo FUEL/PROPULSION SYSTEM che descrive un motore a quattro cilindri), mostrando il costo del filtro globale. Non è stata eseguita una doppia annotazione sistematica del campione; non si stimano tassi di errore o qualità da questa ispezione.

### Decisioni aperte

Non adottare B+20 definitivamente prima di verificare le varianti ortografiche e i riferimenti tecnici mancanti. Valutare un'estensione mirata del dizionario sul solo sviluppo (ad esempio pattern contestuali per `break fluid`/`break hose`/`break(s) pads`, `power steer`, `OCS sensors`, `shifter cable`, `shocks`, `purge valve`). Evitare l'esclusione indiscriminata di `break`, `motor`, `gear`, `sensor`, `recall`: ambiguità e possibile perdita di sintomi. Valutare un criterio separato per reclami privi di contenuto tecnico, senza scartare automaticamente tutte le descrizioni contenenti `recall`. Codificare le decisioni in regole riproducibili, non eliminare singoli testi manualmente dal campione. Valutare la fattibilità dell'IE su sintomi, velocità, percorrenza e circostanze, conservando numeri e negazioni. Non aggiungere modelli o librerie in questa fase. Nessun nuovo filtro applicato al corpus definitivo, nessun addestramento.

### Riproduzione e orale

Copiare 03 accanto a 01 e 02, eseguire `python 03_validazione_filtri.py` e aprire il CSV locale. Annotare `si/no/incerto` per riferimenti espliciti, sintomi informativi, plausibilità della label, informazioni estraibili. Per rigenerarlo intenzionalmente, prima salvare le annotazioni e rinominare il CSV. Concetti per entrambi: campionamento stratificato di sviluppo, separazione dell'insieme riservato, falsi positivi e negativi del filtro, bias di selezione, qualità semantica dei testi, differenza tra label registrata e diagnosi reale. Git: includere solo codice e documenti, mai dati/. Commit suggerito: `Progetto 4: verifica locale e campionamento per validazione filtri`.

## Fase 3 – 14/12/2026: ripresa e perfezionamento mirato del dizionario

### Verifica locale dello script 03
Il gruppo ha eseguito correttamente `03_validazione_filtri.py`: 122.312 descrizioni deduplicate, 24.894 ODINO riservati, campione di 128 testi (8 conservati B, 4 scartati A, 4 scartati solo B per ogni classe), nessun errore di lettura. Il CSV `dati/validazione_filtri.csv` è stato generato sul PC del gruppo. Non è confermata la compilazione manuale delle colonne di annotazione né il commit. Nessun corpus finale salvato.

### Estensione mirata del filtro B
Il nuovo script `04_perfezionamento_filtri.py` riutilizza le funzioni di 01–03; non richiede librerie aggiuntive e non modifica i file precedenti. Il campione 03 è stato rigenerato nell'ambiente di prova e riesaminato parzialmente. Si aggiungono espressioni per motor block, shifter cable/switch/mechanism, AWD module, power steer motor, errori ortografici di brake in contesti specifici (break fluid, breaks pads, ecc.), OCS sensor, seat occupancy sensor, purge valve, shock in contesti di sostituzione o posizione, subframe e track bar. I pattern completi sono nella costante AGGIUNTE. Le regole sono comuni a tutte le categorie; non si eliminano termini isolati ambigui (motor, sensor, gear, break, recall) o sintomi come coolant intrusion. Il dizionario resta sperimentale; l'etichetta non viene usata per decidere quali espressioni applicare.

La soglia provvisoria resta 20 segmenti separati da whitespace. L'audit delle nuove regole è circoscritto alle 97.418 osservazioni di sviluppo (122.312 meno 24.894 riservate). Non vengono ispezionati né usati i testi riservati per modificare le regole; i conteggi aggregati B+20 della fase 02 riguardavano invece l'intera base e precedevano la riserva. I risultati seguenti non sono direttamente confrontabili con il totale 18.096 senza considerare questa differenza di denominatore.

| Classe | B+20 sviluppo | Esclusi extra | B esteso+20 sviluppo | Menzione recall (diagnostica) |
|---|---:|---:|---:|---:|
| ENGINE | 3541 | 12 | 3529 | 768 |
| ELECTRICAL SYSTEM | 4480 | 2 | 4478 | 836 |
| POWER TRAIN | 2863 | 48 | 2815 | 560 |
| STEERING | 485 | 4 | 481 | 94 |
| SERVICE BRAKES | 439 | 61 | 378 | 164 |
| AIR BAGS | 513 | 6 | 507 | 349 |
| FUEL/PROPULSION SYSTEM | 973 | 24 | 949 | 333 |
| SUSPENSION | 1068 | 176 | 892 | 238 |
| Totale | 14362 | 333 | 14029 | 3342 |

Il filtro esteso esclude ulteriori 333 descrizioni (2,32% rispetto a B+20 sviluppo). La classe minima è SERVICE BRAKES (378), la massima ELECTRICAL SYSTEM (4.478); rapporto circa 11,85:1. L'indicatore recall è soltanto diagnostico, non un filtro: 349/507 testi AIR BAGS contengono recall (68,84%), non necessariamente privi di sintomi. Il nuovo CSV locale `dati/validazione_filtri_estesi.csv` contiene 92 testi non inclusi nel campione 03: 64 conservati (8 per classe) e 28 esclusi dalle aggiunte (4 per classe salvo ELECTRICAL SYSTEM e STEERING, per cui sono disponibili soltanto 2 ciascuna dopo l'esclusione degli ID già campionati). Le annotazioni esistenti non vengono sovrascritte.

### Revisione mirata del nuovo campione
Sono stati letti gli otto testi AIR BAGS conservati dal filtro esteso. In sette non si osserva una descrizione chiara di un malfunzionamento effettivamente verificatosi: riguardano soprattutto indisponibilità dei rimedi o rischi riportati nella notifica. L'ottavo descrive l'accensione di una spia, ma contiene le varianti ortografiche airbage e aitbage, non coperte dal dizionario. Si tratta di una revisione qualitativa di otto testi, non di una stima generalizzabile né di una validazione completa delle 92 osservazioni. L'ulteriore correzione di queste varianti è da applicare prima del congelamento del corpus, non inclusa nei conteggi sopra. Non eliminare automaticamente tutte le descrizioni contenenti recall: anche reclami relativi a richiami possono descrivere sintomi. Da decidere se mantenere le segnalazioni amministrative come parte del task (classificazione delle segnalazioni, non diagnosi di guasti) oppure restringere il corpus ai sintomi tramite un criterio comune, con rischio di perdere AIR BAGS. I codici di richiamo possono costituire scorciatoie lessicali; valutare mascheramento comune dei codici espliciti in una fase successiva senza eliminare numeri utili per l'IE. Non effettuare annotazioni o correzioni manuali selettive sul test. Non è stata svolta la revisione sistematica delle 128 o delle 92 descrizioni; non attribuire metriche al filtro.

### Riproduzione e orale
Copiare 04 nella stessa cartella di 01–03; eseguire `python 04_perfezionamento_filtri.py` dopo 03. Il test di esecuzione è stato effettuato sull'archivio originale caricato, nell'ambiente di prova; l'esecuzione sul PC del gruppo è da confermare. Il CSV resta locale in dati/. Concetti: confini di parola nelle regex, varianti ortografiche, filtro globale indipendente dalla label, differenza tra insieme di sviluppo e riservato, bias di selezione, distinzione tra menzione recall e assenza di sintomi, conservazione delle informazioni per IE. Riferimenti teorici già consultati: Parte XI slide 3–6 e 8, Parte XIV slide 3. Prossimi passi: risolvere la definizione dei reclami amministrativi, correggere le varianti evidenti, congelare le regole, creare un solo corpus preprocessato per entrambi i task e controllare i quasi duplicati fra partizioni prima dell'addestramento. Nessun classificatore o corpus finale prodotto. Commit consigliato dopo verifica locale: `Progetto 4: perfezionamento mirato dei filtri lessicali`.

## Fase 4 – Creazione del corpus comune (versione 9, 14/12/2026)

### Verifica locale dello script 04
L'output fornito dal gruppo conferma i risultati: 122.312 descrizioni deduplicate, 24.894 ID riservati, 14.362 descrizioni di sviluppo B+20, 333 ulteriori esclusioni, 14.029 conservate, 3.342 con menzioni di recall e campione nuovo di 92 testi. Nessun errore di lettura. Non è confermata l'avvenuta esecuzione dei commit Git. Le annotazioni sistematiche dei 128 e 92 testi non sono state completate: la revisione è esplorativa e non consente di stimare precision/recall del filtro.

### Regole congelate nello script 05
Per limitare il tempo di sviluppo del dizionario si adotta B con le aggiunte 04 e l'ultima espressione `(?:air|ait)[ -]*bages?`, racchiusa dai confini di parola tramite `compila()`, motivata dagli errori ortografici osservati nel campione 04. La soglia minima è fissata a 20 segmenti separati da whitespace. Si conservano i reclami sui richiami: un riferimento a recall non implica l'assenza di un sintomo. Il task predice la categoria della segnalazione NHTSA, non un guasto meccanico accertato. Il dizionario è globale e indipendente da COMPDESC. Si mantiene la distribuzione naturale dopo il filtraggio; eventuale ponderazione delle classi dovrà essere effettuata durante il training, non sul riservato. Queste sono decisioni metodologiche adottate nella presente fase, non nuove richieste del docente.

Si riutilizzano `base_deduplicata()` e `riservato()` dello script 03 per preservare le partizioni originali. Per la prima volta si applicano automaticamente le regole congelate anche alla quota riservata; se ne riportano soltanto i conteggi aggregati. Nessun testo riservato è stato ispezionato manualmente in questa fase. La quota non è totalmente indipendente dalle scelte esplorative iniziali: gli audit 01–02 erano stati condotti prima della separazione, anche se il perfezionamento 03–04 è avvenuto sul solo sviluppo. Non modificare ulteriormente i filtri in funzione dei risultati del riservato.

### Conteggi effettivi sequenziali (test dello script 05)

| Fase | Sviluppo | Riservato | Totale | Esclusi rispetto alla fase precedente |
|---|---:|---:|---:|---:|
| Base deduplicata | 97.418 | 24.894 | 122.312 | — |
| Almeno 20 segmenti | 88.766 | 22.774 | 111.540 | 10.772 |
| Senza riferimenti B | 14.362 | 3.734 | 18.096 | 93.444 |
| Senza aggiunte 04 | 14.029 | 3.643 | 17.672 | 424 |
| Senza varianti finali | 14.028 | 3.643 | 17.671 | 1 |

I conteggi sequenziali dipendono dall'ordine dei filtri; l'intersezione delle regole B e lunghezza coincide con gli audit precedenti. Le varianti finali eliminano una descrizione AIR BAGS sullo sviluppo. Il corpus conserva circa il 14,45% della base deduplicata e il 4,22% dei record originali (denominatori di unità differenti). La quota riservata costituisce circa il 20,62% del corpus.

| Categoria | Sviluppo | Riservato | Totale |
|---|---:|---:|---:|
| ENGINE | 3.529 | 940 | 4.469 |
| ELECTRICAL SYSTEM | 4.478 | 1.202 | 5.680 |
| POWER TRAIN | 2.815 | 727 | 3.542 |
| STEERING | 481 | 113 | 594 |
| SERVICE BRAKES | 378 | 105 | 483 |
| AIR BAGS | 506 | 127 | 633 |
| FUEL/PROPULSION SYSTEM | 949 | 228 | 1.177 |
| SUSPENSION | 892 | 201 | 1.093 |
| Totale | 14.028 | 3.643 | 17.671 |

### Preprocessing comune e struttura dei file
Il file `dati/elaborati/dataset_preprocessing.csv` (UTF-8 con BOM, delimitatore punto e virgola) contiene ODINO (identificativo), COMPDESC (label), testo (CDESCR normalizzato) e partizione (sviluppo/riservato). Il testo comune deriva dalla chiave dello script 02: normalizzazione Unicode NFKC, casefold, uniformazione dei trattini e compattazione degli spazi. Numeri, punteggiatura non trasformata dalla normalizzazione e negazioni vengono conservati; non si applicano stemming, lemmatizzazione, rimozione di stopword o tokenizzazione linguistica in questa fase. Entrambi i task dovranno leggere questo stesso CSV e utilizzare la colonna testo come input testuale; rappresentazioni specifiche non dovranno cambiare la popolazione comune. ODINO, COMPDESC e partizione non sono feature del classificatore. Il file originale resta immutato. `dati/elaborati/riepilogo_filtri.csv` conserva i conteggi sequenziali. Lo script verifica ODINO e testi normalizzati univoci, assenza di testi/label vuoti, presenza delle otto classi in entrambe le partizioni, soglia minima, assenza di corrispondenze con i dizionari congelati, e uguaglianza fra corpus in memoria e CSV riletto. Tutti i controlli hanno avuto esito positivo nel test su Python 3.13.5/pandas 2.2.3; verifica locale Python 3.10.11 ancora da effettuare.

### Limiti e prossima fase
L'assenza di match non garantisce assenza di riferimenti espliciti non inclusi nel dizionario. La selezione è disomogenea per categoria e il corpus comprende anche segnalazioni amministrative; non rappresenta tutte le segnalazioni NHTSA. Il rapporto fra classe maggiore e minore nel corpus è circa 11,76:1. L'univocità dei testi normalizzati non esclude quasi duplicati o template condivisi tra partizioni. Prima di addestrare qualsiasi modello occorre un audit delle somiglianze tra partizioni, con regole fissate sullo sviluppo, e dei codici di richiamo/altre scorciatoie lessicali; eventuali modifiche del corpus comune dovranno essere versionate e condivise dai due task. Nessun testo riservato deve essere usato per scegliere caratteristiche, regole o iperparametri. Il corpus è congelato rispetto ai filtri lessicali, ma non ancora validato definitivamente per il modeling. Nessun risultato predittivo o di IE è disponibile. La futura vettorizzazione deve essere appresa solo sul training.

### Riproduzione e preparazione orale
Con gli script 01–04 e il file ZIP originale già al loro posto, copiare `05_creazione_dataset.py` nella radice del progetto ed eseguire `python 05_creazione_dataset.py`. Non servono nuove librerie; il comando rigenera i due CSV locali, senza modificare gli script precedenti o i campioni annotabili. Non caricare `dati/` su GitHub. Dopo verifica locale, commit suggerito: `Progetto 4: creazione corpus comune e filtri congelati`. Concetti da conoscere: filtro comune indipendente dalla label, normalizzazione vs tokenizzazione, deduplicazione, selezione single-label, bias di selezione, mantenimento dei numeri e delle negazioni per IE, distinzione sviluppo/riservato, fit del vettorizzatore solo sul training e rischi di quasi duplicati. Riferimenti: Parte XI slide 3–6 (pipeline e trasformazioni), Parte XIII slide 4–5 (multiclasse), Parte XIV slide 3 e 7–9 (pattern ed estrazione di informazioni).


## Fase 5 – Audit prima della modellazione (versione 10, 14/12/2026)

### Verifica locale dello script 05 e nome del dataset
Il gruppo ha riprodotto tutti i risultati dello script 05 in Python 3.10.11 con pandas 2.2.3: 17.671 segnalazioni, di cui 14.028 sviluppo e 3.643 riservato. Tutti i sette controlli (inclusa rilettura CSV) sono positivi. Il nome scelto dal gruppo è `dati/elaborati/dataset_preprocessing.csv`, sostituito nello script 05. Nessun cambiamento ai dati. Il commit/push non è stato confermato.

### Audit dei quasi duplicati
Lo script `06_audit_dataset.py` legge il CSV e rappresenta ciascun testo tramite presenza/assenza di bigrammi di parole (`CountVectorizer`, binary=True, ngram_range=(2,2)), mantenendo anche token numerici e di un carattere. La punteggiatura non forma token. La similarità coseno è calcolata normalizzando i vettori L2 e moltiplicandoli a blocchi; ciascuna coppia di righe viene conteggiata una sola volta. I bigrammi costituiscono una rappresentazione di controllo, non ancora una scelta per il classificatore. Il vocabolario comune è utilizzato esclusivamente per questo controllo non supervisionato di integrità; non si apprendono IDF, modelli o feature predittive sui dati riservati. Le soglie 0,85 e 0,90 sono euristiche, non garanzie di duplicazione. I conteggi cross-partizione non espongono testi, ID o label riservati; la revisione qualitativa è limitata allo sviluppo. Riferimento: Parte XII, slide 8–9 (VSM e similarità coseno).

| Soglia | Coppie sviluppo | Coppie riservato | Coppie incrociate | ID sviluppo incrociati | ID riservato incrociati | ID coinvolti totali |
|---|---:|---:|---:|---:|---:|---:|
| 0,85 | 34 | 3 | 20 | 16 | 9 | 65 |
| 0,90 | 13 | 1 | 10 | 6 | 4 | 24 |

Le coppie possono condividere uno stesso ID, quindi non corrispondono direttamente al numero di record da rimuovere. Una revisione mirata di cinque coppie di sviluppo (fra le 30 più simili esportate) ha confermato esempi di variazioni di punteggiatura, testo ripetuto con frasi finali diverse e messaggi amministrativi standard. Una coppia con similarità 1 differisce per un punto finale. Un'altra con similarità circa 0,895 presenta due avvisi di cancellazione con riferimenti ODI diversi e label discordanti. Non tutti i testi simili sono necessariamente lo stesso incidente. Per il successivo consolidamento si propone, senza averlo ancora applicato, di usare 0,85 come soglia prudenziale per evitare sovrapposizioni fra partizioni e gestire le coppie interne con regole deterministiche indipendenti dalla categoria, conservando la separazione originale. La scelta è motivata anche dai casi di sviluppo sotto 0,90. Non ispezionare i testi riservati per modificare le regole.

### Codici di richiamo e record marcati per cancellazione
Sul solo sviluppo, una regex `(?<![a-z0-9])\d{2}v[\s-]*\d{3}(?:[\s-]?\d{3})?(?![a-z0-9])` individua possibili identificativi di campagna NHTSA (non tutti i formati e non verificati singolarmente); una regex per recall/recalls misura le menzioni. Una regola per `delete voq` oppure `marked for deletion` segnala possibili record amministrativi da escludere. I risultati non sono conteggi di campagne distinte né misure di accuratezza delle regex.

| Categoria | Totale | Con recall | Con possibile codice | Marcatori cancellazione |
|---|---:|---:|---:|---:|
| AIR BAGS | 506 | 348 | 55 | 1 |
| ELECTRICAL SYSTEM | 4478 | 836 | 100 | 3 |
| ENGINE | 3529 | 768 | 67 | 1 |
| FUEL/PROPULSION SYSTEM | 949 | 333 | 48 | 0 |
| POWER TRAIN | 2815 | 560 | 49 | 0 |
| SERVICE BRAKES | 378 | 164 | 35 | 0 |
| STEERING | 481 | 94 | 10 | 2 |
| SUSPENSION | 892 | 238 | 34 | 1 |
| Totale | 14028 | 3341 | 398 | 8 |

Proposta: eliminare i record esplicitamente marcati per cancellazione dopo verifica del criterio sullo sviluppo, mascherare i possibili codici riconosciuti con un segnaposto generico nella futura versione comune, preservando velocità, chilometraggio e altri numeri. Il segnaposto conserva la presenza del codice ma non la sua identità; eventuali codici di altri formati restano un limite. Non eliminare tutte le segnalazioni con recall. Nessuna modifica applicata al CSV in questa fase. I due task dovranno usare la stessa versione consolidata del dataset.

### Riproduzione e limiti
Nuova dipendenza proposta per Python 3.10.11: scikit-learn==1.6.1 (oltre a pandas==2.2.3; NumPy/SciPy sono dipendenze). L'esecuzione di prova in questo ambiente è stata effettuata con Python 3.13.5, pandas 2.2.3 e scikit-learn 1.8.0; la riproduzione con la versione fissata per Windows resta da verificare. Copiare 06 nella radice e installare le dipendenze da requirements.txt, poi eseguire `python 06_audit_dataset.py`. Genera tre CSV locali sotto dati/elaborati: audit_quasi_duplicati.csv, audit_codici_richiamo.csv, campione_quasi_duplicati_sviluppo.csv (30 coppie, solo sviluppo). Non pubblicare i dati su GitHub. Non modifica dataset_preprocessing.csv. Non sono ancora addestrati classificatori. Concetti per l'orale: bigrammi, vettori binari, norma L2, cosine similarity, differenza tra coppie e record, data leakage, limiti delle soglie, differenza tra mascheramento di codici e rimozione indiscriminata dei numeri. Commit dopo verifica locale: `Progetto 4: audit quasi duplicati e codici richiamo`.

## Fase 5 – Consolidamento del preprocessing comune (versione 11, 14/12/2026)

### Verifica locale dello script 06
Il gruppo ha riprodotto esattamente i conteggi dell'audit: 57 coppie complessive a soglia 0,85 (34 sviluppo, 3 riservato, 20 incrociate), 65 ID coinvolti; 24 coppie a soglia 0,90, 24 ID coinvolti. Sullo sviluppo: 3.341 testi con recall, 398 con possibili codici e 8 con marcatori di cancellazione. Il campione locale contiene 30 coppie. L'installazione di scikit-learn è avvenuta nella .venv del progetto; il numero di versione effettivamente installato non è stato comunicato, anche se requirements.txt fissa 1.6.1. Lo script 06 è stato verificato localmente senza errori.

### Regole di consolidamento (script 07)
La verifica degli otto testi di sviluppo segnalati dai marcatori ha confermato che si tratta di avvisi amministrativi di cancellazione, per duplicazione o richiesta del consumatore. Si applica la regex DELETE_VOQ dello script 06 ad entrambe le partizioni. I codici riconosciuti da CODICE sono sostituiti con `recall_code` in entrambe le partizioni; il segnaposto non rivela la singola campagna. Le altre informazioni numeriche sono mantenute. Non si eliminano in generale i reclami sui richiami.

Per le somiglianze si fissa la soglia 0,85 già discussa nello script 06, con vettori binari di bigrammi normalizzati L2. Dopo aver escluso gli avvisi di cancellazione, si calcolano le coppie prima e dopo il mascheramento; si elimina l'unione degli estremi di tutte le coppie con similarità >= 0,85, comprese quelle interne a ciascuna partizione. Questa scelta prudenziale, indipendente dalle label, evita di mantenere arbitrariamente una descrizione o una categoria discordante e non sposta record tra partizioni. Sacrifica anche potenziali osservazioni genuine. Si controllano poi duplicati testuali esatti residui (eventualmente creati dal mascheramento) e il rispetto dei 20 segmenti. Il vocabolario comune serve soltanto a un controllo non supervisionato di integrità; non è il vocabolario di un modello predittivo. Riferimenti teorici: Parte XII slide 8–9 (VSM e coseno); Parte XIV slide 3 (pattern); Parte XI slide 3–6 (pipeline). Soglia, dizionario e criterio di rimozione sono scelte progettuali, non prescrizioni delle slide.

### Risultati effettivi del test dello script 07
Test effettuato sulla copia del CSV generato in precedenza dallo script 05, con Python 3.13.5, pandas 2.2.3 e scikit-learn 1.8.0. Verifica locale dello script 07 ancora da effettuare.

| Fase | Sviluppo | Riservato | Totale | Esclusi rispetto alla fase precedente |
|---|---:|---:|---:|---:|
| Input 05 | 14.028 | 3.643 | 17.671 | — |
| Senza marcatori cancellazione | 14.020 | 3.641 | 17.661 | 10 |
| Senza estremi coppie simili | 13.974 | 3.629 | 17.603 | 58 |
| Senza duplicati esatti residui | 13.974 | 3.629 | 17.603 | 0 |
| Almeno 20 segmenti finali | 13.974 | 3.629 | 17.603 | 0 |

Dopo il filtro amministrativo e prima della rimozione delle coppie, 487 testi contengono codici riconosciuti e vengono mascherati (398 sviluppo, 89 riservato). Si tratta di testi modificati, non di 487 esclusioni. Le coppie sopra soglia sono 46 sia prima sia dopo il mascheramento, con unione di 46 coppie e 58 ID distinti. Si escludono complessivamente 68 osservazioni rispetto allo script 05. La verifica indipendente sul CSV finale in memoria non rileva nessuna coppia con similarità >= 0,85 secondo il metodo adottato. Sono positivi tutti i controlli: ID e testi univoci, otto classi in entrambe le partizioni, nessun valore vuoto, almeno 20 segmenti, assenza di codici e marcatori riconosciuti, assenza di coppie sopra soglia e rilettura CSV identica.

| Categoria | Sviluppo | Riservato | Totale |
|---|---:|---:|---:|
| ENGINE | 3.522 | 937 | 4.459 |
| ELECTRICAL SYSTEM | 4.454 | 1.197 | 5.651 |
| POWER TRAIN | 2.808 | 723 | 3.531 |
| STEERING | 477 | 113 | 590 |
| SERVICE BRAKES | 378 | 103 | 481 |
| AIR BAGS | 501 | 127 | 628 |
| FUEL/PROPULSION SYSTEM | 945 | 228 | 1.173 |
| SUSPENSION | 889 | 201 | 1.090 |
| Totale | 13.974 | 3.629 | 17.603 |

### Riproduzione e uso successivo
Copiare 07_preprocessing_finale.py nella radice del progetto; richiede 06_audit_dataset.py e le dipendenze già installate. Eseguire `python 07_preprocessing_finale.py` una volta sul CSV prodotto da 05. Dopo i controlli e la rilettura di un file temporaneo, sostituisce `dati/elaborati/dataset_preprocessing.csv` con la versione consolidata, senza cambiare nome né colonne; genera `riepilogo_preprocessing_finale.csv`. Chiudere eventuali programmi che tengono aperto il CSV. Per riprodurre da zero: 05, 06 (audit), 07. Per rieseguire 07, rigenerare prima il CSV intermedio con 05; 07 controlla le numerosità iniziali per impedire un uso accidentale sul risultato già consolidato. I risultati di 06 si riferiscono alla versione intermedia. Entrambi i task dovranno leggere la versione di 07 e la stessa colonna testo; per la classificazione il fit della rappresentazione predittiva e dei modelli avverrà solo sul training, con selezione sullo sviluppo. Non caricare dati, .venv o file temporanei su GitHub. Commit consigliato dopo conferma locale: `Progetto 4: consolidamento preprocessing e controllo quasi duplicati`.

### Limiti e orale
La soglia 0,85 non garantisce assenza di duplicati semantici o di template meno simili. La regex non riconosce tutti i possibili codici e può produrre falsi positivi; il segnaposto e il linguaggio dei richiami possono restare indicatori di categoria. La deduplicazione tra partizioni modifica anche il campione riservato, senza consultazione qualitativa dei suoi testi né selezione per label; pertanto la valutazione riguarderà la popolazione filtrata e non un test esterno indipendente. Gli audit esplorativi iniziali avevano coinvolto tutto il corpus; il riservato non è un holdout completamente cieco rispetto alla progettazione iniziale. La revisione sistematica manuale dei campioni non è stata completata. Nessun modello addestrato, nessuna metrica predittiva disponibile. All'orale entrambi devono spiegare perché i codici vengono mascherati e non rimossi insieme a tutti i numeri, perché le coppie vengono ricercate anche dopo la sostituzione, la differenza tra coppie e record, perché non si sceglie una label arbitraria, il limite della soglia e la necessità di fit del vettorizzatore sul solo training. Prossimo passo dopo verifica locale: Bag of Words e TF-IDF, confronto di classificatori previsti dal corso e successiva Information Extraction sullo stesso dataset.

## Fase 6 – Rappresentazione dei testi (versione 12, 14/12/2026)

### Verifica locale 07
Il gruppo ha eseguito 07 con esito positivo: 17.603 record, 13.974 sviluppo, 3.629 riservato. Sono confermate tutte le numerosità intermedie, 487 testi mascherati, 46 coppie prima e dopo il mascheramento, 58 ID coinvolti e tutti i sette controlli. Il nome definitivo del file rimane `dati/elaborati/dataset_preprocessing.csv`; entrambi i task useranno questa versione, senza ulteriori esclusioni nella fase 08. Il commit di 07 non è stato confermato.

### Protocollo sperimentale
Si divide esclusivamente lo sviluppo in training (80%, 11.179 documenti) e validazione (20%, 2.795) mediante train_test_split stratificato su COMPDESC, random_state=42 e ordinamento preliminare per ODINO. La partizione riservata di 3.629 documenti non viene vettorizzata né utilizzata per apprendere parametri o selezionare modelli. La funzione carica_split è riutilizzabile per confronti riproducibili. Successivamente, dopo la scelta del modello sulla validazione, si riaddestrerà la pipeline sull'intero sviluppo e si valuterà una sola volta sul riservato. I risultati riguarderanno il dataset filtrato, non un test esterno indipendente.

| Categoria | Training | Validazione |
|---|---:|---:|
| ENGINE | 2818 | 704 |
| ELECTRICAL SYSTEM | 3563 | 891 |
| POWER TRAIN | 2246 | 562 |
| STEERING | 382 | 95 |
| SERVICE BRAKES | 302 | 76 |
| AIR BAGS | 401 | 100 |
| FUEL/PROPULSION SYSTEM | 756 | 189 |
| SUSPENSION | 711 | 178 |
| Totale | 11179 | 2795 |

### Rappresentazioni e motivazioni
Parte XII slide 8–9 (VSM), 16–19 (BoW), 20–24 (TF-IDF, in particolare slide 23 sulla variante scikit-learn); Parte XIII slide 14 (pipeline), 23–35 (Naive Bayes, regressione logistica, SVM); Parte XI slide 51 (valutazione intrinseca con test set). La slide XI 45 riguarda ensemble/stacking, non lo split: la suddivisione 80/20 e il seed sono scelte progettuali.
BoW conta le occorrenze dei termini; TF-IDF pesa il conteggio con IDF smussato log((1+N)/(1+df))+1 e normalizza L2 per documento. N e df sono calcolati solo sul training. Le slide usano TF normalizzata per lunghezza nella spiegazione di base e segnalano la variante scikit-learn. Le due rappresentazioni condividono tokenizzazione e vocabolario: unigrammi, min_df=2, nessuna stopword rimossa, nessuno stemming/lemmatizzazione. Il pattern Unicode `(?u)\b\w+\b` conserva token di un carattere, numeri e underscore; separa punteggiatura e apostrofi (limite per alcune contrazioni). Il CSV comune rimane invariato. Si preservano le negazioni e si limita il vocabolario eliminando termini presenti in un solo documento di training; ciò può perdere termini rari utili. I parametri sono iniziali, non ottimizzati; unigrammi non catturano l'ordine o le negazioni composte. La rappresentazione è specifica del classificatore e non sostituisce il testo per IE.

### Risultati effettivi dello script 08
Eseguito sulla copia finale dello script 07 nell'ambiente Python 3.13.5, pandas 2.2.3, scikit-learn 1.8.0. Entrambi i vettorizzatori apprendono 9.229 feature con vocabolari identici. Training: 11.179 x 9.229, 600.688 elementi non nulli, sparsità 99,4178%; validazione: 2.795 x 9.229, 145.674 elementi non nulli, sparsità 99,4353%. Nessun vettore vuoto in entrambi gli insiemi. Le matrici sono sparse; non vengono convertite in matrici dense o salvate su disco. Questi sono risultati di rappresentazione, non di accuratezza. La riproduzione locale di 08 è ancora da confermare.

### Riproduzione e orale
Copiare 08_rappresentazione_testi.py nella radice; eseguire `python 08_rappresentazione_testi.py` dopo 07 con le dipendenze esistenti. Genera solo `dati/elaborati/riepilogo_rappresentazione.csv`, senza modificare il dataset. Per la prossima fase: baseline maggioritaria, MultinomialNB, LogisticRegression e LinearSVC, confronto a parità di split e rappresentazione; Macro F1 criterio principale, accuracy e metriche per classe complementari. Nessun classificatore ancora addestrato. Entrambi devono saper spiegare: fit_transform vs transform; vocabolario e OOV; TF, IDF, norma L2; matrici sparse; stratificazione, training/validazione/test; motivazione di min_df=2; perché il testo comune rimane invariato. Commit suggerito dopo verifica locale: `Progetto 4: rappresentazione BoW e TF-IDF`.


## Fase 7 – Text Classification: confronto iniziale (versione 13, 14/12/2026)

### Verifica locale 08 e organizzazione
Il gruppo ha eseguito 08 con esito positivo: 11.179 training, 2.795 validazione, 3.629 riservati non vettorizzati; 9.229 feature, 600.688 elementi non nulli nel training, 145.674 in validazione, sparsità 99,4178% e 99,4353%, nessun vettore vuoto e vocabolari identici. Il dataset è invariato. Si mantiene la numerazione degli script durante lo sviluppo, come concordato con il gruppo; prima della consegna si prevede un refactoring con nomi senza numeri, accorpamento ragionato, aggiornamento README e verifica integrale della riproducibilità. I commit remoti non sono stati verificati.

### Protocollo e modelli
Parte XIII, slide 23–35: Naive Bayes, regressione logistica e SVM. Si riutilizzano carica_split e crea_vettorizzatori di 08. Solo fit sul training; validazione trasformata con il vocabolario già appreso; nessun fit o valutazione sul riservato. La baseline DummyClassifier most_frequent predice ELECTRICAL SYSTEM. Confronto fattoriale 2 rappresentazioni x 3 classificatori, senza riequilibrio: MultinomialNB alpha=1 (smoothing additivo), LogisticRegression C=1, solver lbfgs, max_iter=2000, LinearSVC C=1, dual=auto, max_iter=10000, seed 42 dove impostato. Queste configurazioni sono scelte progettuali iniziali, non parametri prescritti dal corso. Si usa Macro F1 come criterio principale e accuracy come spareggio; si registrano precision e recall macro, F1 weighted, metriche per classe, matrici di confusione, tempi di fit e presenza di avvisi di convergenza. I tempi dipendono dall'ambiente e non costituiscono un benchmark controllato. Macro F1 è la media aritmetica degli F1 delle otto classi, non l'F1 calcolato dalle medie di precision e recall. Zero division impostata a 0 per classi mai predette.

### Risultati effettivi (validazione)
Test sul CSV consolidato di 07 nell'ambiente Python 3.13.5, pandas 2.2.3 e scikit-learn 1.8.0, due thread BLAS/OpenMP impostati nel test. Nessun avviso di convergenza. Verifica locale di 09 ancora da effettuare.

| rappresentazione | modello | accuracy | precision_macro | recall_macro | f1_macro | f1_weighted |
| --- | --- | --- | --- | --- | --- | --- |
| TF-IDF | LinearSVC | 0.7338 | 0.6974 | 0.6266 | 0.6559 | 0.7294 |
| TF-IDF | LogisticRegression | 0.7281 | 0.7353 | 0.5775 | 0.6234 | 0.7181 |
| BoW | LogisticRegression | 0.6905 | 0.6289 | 0.5861 | 0.6052 | 0.6872 |
| BoW | LinearSVC | 0.6673 | 0.5979 | 0.5604 | 0.5771 | 0.6649 |
| BoW | MultinomialNB | 0.6791 | 0.6313 | 0.5699 | 0.5693 | 0.6803 |
| TF-IDF | MultinomialNB | 0.6036 | 0.4588 | 0.3023 | 0.2905 | 0.5380 |
| Nessuna | Baseline maggioritaria | 0.3188 | 0.0398 | 0.1250 | 0.0604 | 0.1541 |

Migliore configurazione iniziale TF-IDF + LinearSVC, accuracy 0,7338 e macro F1 0,6559. Matrice di confusione: 2.051 predizioni corrette su 2.795, 744 errate. Report per classe:

| categoria | precision | recall | f1-score | support |
| --- | --- | --- | --- | --- |
| AIR BAGS | 0.6044 | 0.5500 | 0.5759 | 100.0000 |
| ELECTRICAL SYSTEM | 0.7939 | 0.8474 | 0.8198 | 891.0000 |
| ENGINE | 0.7096 | 0.7741 | 0.7405 | 704.0000 |
| FUEL/PROPULSION SYSTEM | 0.6618 | 0.4762 | 0.5538 | 189.0000 |
| POWER TRAIN | 0.7047 | 0.7135 | 0.7091 | 562.0000 |
| SERVICE BRAKES | 0.6964 | 0.5132 | 0.5909 | 76.0000 |
| STEERING | 0.6087 | 0.4421 | 0.5122 | 95.0000 |
| SUSPENSION | 0.8000 | 0.6966 | 0.7447 | 178.0000 |

La classe STEERING ha il recall più basso (42/95) e F1 0,5122; ELECTRICAL SYSTEM ha F1 0,8198. FUEL/PROPULSION SYSTEM è predetta ENGINE 38 volte su 189; POWER TRAIN è predetta ENGINE 80 volte su 562; STEERING è predetta SUSPENSION 16 volte su 95. Possibili spiegazioni: sintomi sovrapposti, classi sbilanciate, rumore nelle label; non si tratta di cause dimostrate senza analisi degli errori. Naive Bayes con TF-IDF ha un macro F1 nettamente inferiore rispetto a BoW; una possibile spiegazione è l'interazione di pesi normalizzati, smoothing e prior sbilanciati. Non si può concludere che TF-IDF sia universalmente peggiore per NB. Tutte le configurazioni superano la baseline in macro F1. Il miglior modello iniziale non è ancora quello definitivo. Il confronto non prova l'assenza di scorciatoie lessicali residue.

### Riproduzione e prossimi passi
Copiare 09_classificazione_testi.py nella radice accanto a 08; eseguire `python 09_classificazione_testi.py` con venv attivo. Non servono nuove dipendenze. Genera `risultati/classificazione/confronto_classificatori.csv`, `metriche_per_classe.csv` e `matrici_confusione.csv` con soli aggregati (per tutte le configurazioni). Non salva modelli finali o predizioni individuali e non modifica il dataset. Per la prossima fase: confronto limitato su validazione di class_weight, C e unigrammi/bigrammi per SVM e regressione logistica, eventuale verifica mirata degli errori e del linguaggio dei richiami; poi scelta e refit sull'intero sviluppo e valutazione una sola volta sul riservato. Non è stato eseguito alcun tuning o test finale in 09. All'orale: baseline, NB e smoothing, regressione logistica, SVM lineare e margine, C, accuracy, precision, recall, F1, macro/weighted, matrice di confusione, distinzione validazione/test e limiti del corpus filtrato. Il confronto su una sola validazione non quantifica l'incertezza e non dimostra superiorità generalizzabile. Commit consigliato dopo conferma locale: `Progetto 4: confronto iniziale classificatori NLP`.


### Conferma locale dello script 09 (14/12/2026)

Tutte le sette configurazioni senza avvisi di convergenza; risultati TF-IDF, NB e baseline identici. Due differenze rispetto alla prova: BoW + LogisticRegression accuracy 0,6909, precision macro 0,6286, recall macro 0,5872, macro F1 0,6058, weighted F1 0,6877; BoW + LinearSVC accuracy 0,6687, precision macro 0,6019, recall macro 0,5638, macro F1 0,5808, weighted F1 0,6663. Sono i valori locali di riferimento; possibili differenze di versione/solutore, causa non isolata. Migliore TF-IDF + LinearSVC invariato, stessa matrice di confusione. Il test non è stato vettorizzato né valutato. Come concordato con l’utente, la numerazione degli script resta durante lo sviluppo; riorganizzazione alla consegna con verifica di riproducibilità.

## Fase 8 – Ottimizzazione dei classificatori (versione 14, 14/12/2026)

Si confrontano 24 configurazioni TF-IDF (2 modelli: LinearSVC e LogisticRegression; ngram_range (1,1)/(1,2); class_weight None/balanced; C 0,1/1/10). Si riutilizza lo split 08 (11.179 training, 2.795 validazione) e si apprende il vettorizzatore solo sul training. Rimangono fissi gli altri parametri di 08/09. Il peso bilanciato è N/(K*N_i), non si ricampiona il dataset. C è inversamente associato alla regolarizzazione. Si seleziona il massimo Macro F1 tra le configurazioni senza avvisi di convergenza, con accuracy come criterio secondario e ordine deterministico del ciclo per ulteriore parità. Il test riservato resta escluso.

Nella prova in Python 3.13.5/scikit-learn 1.8.0 e nell’esecuzione locale del 14/12/2026 tutte le 24 prove si sono concluse senza avvisi di convergenza. Le tabelle riportano i valori locali di riferimento. I vocabolari hanno 9.229 feature (unigrammi) e 73.125 (unigrammi e bigrammi).

| modello | max_ngram | class_weight | C | accuracy | precision_macro | recall_macro | f1_macro | f1_weighted |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LogisticRegression | 2 | balanced | 10.0000 | 0.7338 | 0.6709 | 0.6595 | 0.6618 | 0.7332 |
| LinearSVC | 2 | balanced | 1.0000 | 0.7385 | 0.6692 | 0.6534 | 0.6589 | 0.7371 |
| LinearSVC | 1 | None | 1.0000 | 0.7338 | 0.6974 | 0.6266 | 0.6559 | 0.7294 |
| LinearSVC | 2 | balanced | 0.1000 | 0.7267 | 0.6373 | 0.6844 | 0.6502 | 0.7315 |
| LinearSVC | 1 | balanced | 1.0000 | 0.7306 | 0.6356 | 0.6681 | 0.6495 | 0.7331 |
| LinearSVC | 1 | balanced | 0.1000 | 0.7313 | 0.6269 | 0.6966 | 0.6488 | 0.7376 |
| LinearSVC | 2 | None | 1.0000 | 0.7335 | 0.7121 | 0.6131 | 0.6482 | 0.7273 |
| LogisticRegression | 1 | balanced | 10.0000 | 0.7181 | 0.6289 | 0.6627 | 0.6430 | 0.7215 |
| LogisticRegression | 2 | balanced | 1.0000 | 0.7181 | 0.6212 | 0.6819 | 0.6411 | 0.7254 |
| LogisticRegression | 1 | None | 10.0000 | 0.7231 | 0.6916 | 0.6097 | 0.6428 | 0.7184 |
| LinearSVC | 1 | None | 0.1000 | 0.7381 | 0.7466 | 0.5933 | 0.6393 | 0.7291 |
| LinearSVC | 2 | balanced | 10.0000 | 0.7202 | 0.6722 | 0.6137 | 0.6377 | 0.7162 |
| LogisticRegression | 1 | balanced | 1.0000 | 0.7123 | 0.6029 | 0.6964 | 0.6330 | 0.7235 |
| LinearSVC | 2 | None | 10.0000 | 0.7163 | 0.6784 | 0.6019 | 0.6314 | 0.7113 |
| LogisticRegression | 2 | None | 10.0000 | 0.7238 | 0.7127 | 0.5874 | 0.6284 | 0.7160 |
| LogisticRegression | 1 | None | 1.0000 | 0.7281 | 0.7353 | 0.5775 | 0.6234 | 0.7181 |
| LinearSVC | 1 | balanced | 10.0000 | 0.6962 | 0.6185 | 0.5967 | 0.6061 | 0.6950 |
| LinearSVC | 1 | None | 10.0000 | 0.6937 | 0.6283 | 0.5888 | 0.6060 | 0.6909 |
| LinearSVC | 2 | None | 0.1000 | 0.7220 | 0.7513 | 0.5536 | 0.6031 | 0.7091 |
| LogisticRegression | 1 | balanced | 0.1000 | 0.6487 | 0.5429 | 0.6516 | 0.5662 | 0.6677 |
| LogisticRegression | 2 | None | 1.0000 | 0.7059 | 0.7280 | 0.5080 | 0.5566 | 0.6885 |
| LogisticRegression | 2 | balanced | 0.1000 | 0.6261 | 0.5353 | 0.6415 | 0.5523 | 0.6480 |
| LogisticRegression | 1 | None | 0.1000 | 0.6211 | 0.5388 | 0.3251 | 0.3253 | 0.5640 |
| LogisticRegression | 2 | None | 0.1000 | 0.5660 | 0.4844 | 0.2663 | 0.2448 | 0.4942 |

La migliore configurazione nel test di sviluppo è LogisticRegression, TF-IDF (1,2), class_weight=balanced, C=10: macro F1 0,6618 e accuracy 0,7338; LinearSVC (1,2), balanced, C=1 segue con macro F1 0,6589 e accuracy 0,7385. Rispetto alla SVM iniziale (macro F1 0,6559), il guadagno è circa 0,59 punti percentuali. Macro recall da 0,6266 a 0,6595 (+3,29 punti); la precision macro scende da 0,6974 a 0,6709. La differenza è modesta; una sola validazione non dimostra superiorità generalizzabile e il vocabolario più ampio aumenta complessità. Migliorano soprattutto AIR BAGS e STEERING, mentre SERVICE BRAKES peggiora.

| categoria | precision | recall | f1-score | support |
| --- | --- | --- | --- | --- |
| AIR BAGS | 0.5333 | 0.7200 | 0.6128 | 100.0000 |
| ELECTRICAL SYSTEM | 0.8171 | 0.8272 | 0.8221 | 891.0000 |
| ENGINE | 0.7448 | 0.7628 | 0.7537 | 704.0000 |
| FUEL/PROPULSION SYSTEM | 0.5514 | 0.5397 | 0.5455 | 189.0000 |
| POWER TRAIN | 0.7151 | 0.6922 | 0.7034 | 562.0000 |
| SERVICE BRAKES | 0.6441 | 0.5000 | 0.5630 | 76.0000 |
| STEERING | 0.6024 | 0.5263 | 0.5618 | 95.0000 |
| SUSPENSION | 0.7590 | 0.7079 | 0.7326 | 178.0000 |

L'ispezione dei 15 coefficienti più alti per classe evidenzia associazioni plausibili (oil, coolant, stalled, deployed, wobble) ma anche riferimenti residui a componenti o varianti (breaks, steer, shocks, shifter) e termini di marca (hyundai). Non si può sostenere che il classificatore riconosca soltanto sintomi o che il filtro elimini tutti i riferimenti espliciti. I coefficienti non sono importanza causale. È necessario un controllo di sensibilità con mascheramento mirato sullo sviluppo prima del refit e del test, documentando la scelta senza consultare il test. Il dataset testuale comune rimane invariato in 10. I risultati dello script 10 sono stati confermati nel PC locale; quattro configurazioni LR presentano piccole differenze numeriche rispetto alla prova (causa non isolata). La graduatoria al vertice è invariata. Non sono metriche finali. La configurazione è provvisoria. Non si procede a ulteriore tuning indiscriminato.

### Riproduzione
Copiare `10_ottimizzazione_classificatori.py` accanto a 08, eseguire `python 10_ottimizzazione_classificatori.py`. Non sono necessarie nuove installazioni: threadpoolctl è una dipendenza di scikit-learn; il limite di due thread BLAS evita sovraccarico. Lo script salva in `risultati/classificazione/` i file `confronto_ottimizzazione.csv`, `metriche_ottimizzazione_per_classe.csv`, `matrice_migliore_validazione.csv`, `termini_migliore_validazione.csv`, `configurazione_selezionata.json` (parametri, non modello). Nessuna predizione individuale né testo completo è salvato. Prima della consegna verificare che i termini esportati non contengano informazioni identificative. Prossimi passi: controllo mirato delle scorciatoie lessicali, conferma della configurazione, refit su tutto lo sviluppo, unica valutazione finale sul riservato, Information Extraction.

### Conferma locale dello script 10 (14/12/2026)

Tutte le 24 prove completate senza avvisi di convergenza. Le tabelle della fase 8 sono state aggiornate ai dati locali. Prima della conferma, il modello vincente nella prova 1.8.0 aveva macro F1 0,6620 e accuracy 0,7342; nel PC locale 0,6618431578758357 e 0,7338103756708408. Configurazione invariata. Il tempo locale di fit per la vincente è 10,1586 s, non confrontabile direttamente fra hardware. Il test non è stato vettorizzato né valutato.

## Fase 9 – Ablazione lessicale (versione 15, 14/12/2026)

Si esegue un'ablazione lessicale mirata dei termini residui osservati nei coefficienti dello script 10. Lo script 11 riusa gli stessi training (11.179) e validazione (2.795) e gli iperparametri selezionati localmente (LogisticRegression, TF-IDF unigrammi e bigrammi, C=10, class_weight=balanced). A: riferimento senza ulteriore mascheramento; B: stesso modello A con mascheramento dei termini solo in validazione; C: refit con rappresentazione mascherata sia in training sia in validazione. Le espressioni regolari sono applicate uniformemente, senza condizionare il mascheramento alla vera label. Il segnaposto è unico ed escluso dal vocabolario, inclusi i bigrammi che lo contengono, senza creare nuove adiacenze. Il CSV comune resta invariato; il mascheramento è una trasformazione specifica della rappresentazione per la classificazione. Il test riservato non viene vettorizzato né valutato. Il dizionario è fissato prima dell'esecuzione di 11 sulla base di osservazioni dello sviluppo, quindi l'ablazione è esplorativa, non una conferma indipendente.

Sono interessati 5.248 testi di training e 1.295 di validazione. I seguenti risultati provengono dall'esecuzione effettiva di prova in Python 3.13.5/scikit-learn 1.8.0, da confermare nell'ambiente locale.

| scenario | feature | accuracy | precision_macro | recall_macro | f1_macro | f1_weighted | accuracy_sottoinsieme_mascherato | vettori_vuoti |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_riferimento | 73125 | 0.7342 | 0.6711 | 0.6597 | 0.6620 | 0.7336 | 0.8178 | 0 |
| B_sensibilita | 73125 | 0.6812 | 0.5922 | 0.5565 | 0.5645 | 0.6744 | 0.7035 | 0 |
| C_riaddestramento | 70836 | 0.6973 | 0.6135 | 0.5943 | 0.5995 | 0.6954 | 0.7467 | 0 |

F1 per classe:

| categoria | A_riferimento | B_sensibilita | C_riaddestramento |
| --- | --- | --- | --- |
| AIR BAGS | 0.6128 | 0.5424 | 0.5702 |
| ELECTRICAL SYSTEM | 0.8221 | 0.7894 | 0.8027 |
| ENGINE | 0.7546 | 0.7207 | 0.7287 |
| FUEL/PROPULSION SYSTEM | 0.5455 | 0.4012 | 0.4162 |
| POWER TRAIN | 0.7041 | 0.6391 | 0.6696 |
| SERVICE BRAKES | 0.5630 | 0.2569 | 0.4160 |
| STEERING | 0.5618 | 0.5083 | 0.4884 |
| SUSPENSION | 0.7326 | 0.6585 | 0.7045 |

Rispetto ad A, B perde circa 9,75 punti percentuali di Macro F1 e cambia 243 predizioni. C recupera circa 3,50 punti rispetto a B, ma rimane 6,25 punti sotto A. SERVICE BRAKES e FUEL/PROPULSION SYSTEM sono particolarmente sensibili. Le prestazioni C superano ampiamente la baseline maggioritaria, ma non dimostrano che il modello apprenda esclusivamente sintomi: restano indizi lessicali, marche, richiami, eventuali componenti non coperti dal dizionario. Alcuni termini mascherati sono ambigui (break, gas, motor) e informativi anche come sintomi; la perdita non misura una quota di leakage, né dimostra una relazione causale. Si propone C come modello principale più prudente rispetto all'obiettivo di ridurre le scorciatoie lessicali, conservando A come riferimento sperimentale; la scelta sarà confermata dopo la verifica locale, prima di valutare il test. Nessun ulteriore tuning previsto.

Copertura del mascheramento per classe in validazione:

| categoria | size | sum |
| --- | --- | --- |
| AIR BAGS | 100 | 26 |
| ELECTRICAL SYSTEM | 891 | 403 |
| ENGINE | 704 | 273 |
| FUEL/PROPULSION SYSTEM | 189 | 107 |
| POWER TRAIN | 562 | 323 |
| SERVICE BRAKES | 76 | 38 |
| STEERING | 95 | 26 |
| SUSPENSION | 178 | 99 |

Dizionario completo riproducibile in `11_sensibilita_lessicale.py` (TERMINI). Eseguire `python 11_sensibilita_lessicale.py` dalla radice con gli script 08 e 10 e il JSON prodotto da 10. Nessuna nuova dipendenza. Produce confronto_ablazione.csv, metriche_ablazione_per_classe.csv, copertura_ablazione.csv e tre matrici di confusione (matrice_ablazione_A_riferimento.csv, matrice_ablazione_B_sensibilita.csv, matrice_ablazione_C_riaddestramento.csv) in risultati/classificazione. I file non includono descrizioni individuali. Nessun modello finale salvato. Prossimo passo: conferma locale, scelta congelata e refit su tutto lo sviluppo, valutazione finale sul riservato, quindi Information Extraction.

### Conferma locale dello script 11 (14/12/2026)

Il PC del gruppo ha riprodotto le coperture (5.248/11.179 training, 1.295/2.795 validazione), le dimensioni dei vocabolari e 243 predizioni modificate A → B. Le tabelle locali seguenti sono il riferimento per la tesina; A e B mostrano lievi differenze rispetto alla prova in scikit-learn 1.8.0, causa non isolata; C coincide a quattro decimali. Il test era ancora escluso.

| scenario | feature | accuracy | precision_macro | recall_macro | f1_macro | f1_weighted | accuracy_sottoinsieme_mascherato | vettori_vuoti |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_riferimento | 73125 | 0.7338 | 0.6709 | 0.6595 | 0.6618 | 0.7332 | 0.8178 | 0 |
| B_sensibilita | 73125 | 0.6809 | 0.5920 | 0.5563 | 0.5644 | 0.6740 | 0.7035 | 0 |
| C_riaddestramento | 70836 | 0.6973 | 0.6135 | 0.5943 | 0.5995 | 0.6954 | 0.7467 | 0 |

| categoria | A_riferimento | B_sensibilita | C_riaddestramento |
| --- | --- | --- | --- |
| AIR BAGS | 0.6128 | 0.5424 | 0.5702 |
| ELECTRICAL SYSTEM | 0.8221 | 0.7894 | 0.8027 |
| ENGINE | 0.7537 | 0.7198 | 0.7287 |
| FUEL/PROPULSION SYSTEM | 0.5455 | 0.4012 | 0.4162 |
| POWER TRAIN | 0.7034 | 0.6385 | 0.6696 |
| SERVICE BRAKES | 0.5630 | 0.2569 | 0.4160 |
| STEERING | 0.5618 | 0.5083 | 0.4884 |
| SUSPENSION | 0.7326 | 0.6585 | 0.7045 |

La perdita A → B è 9,74 punti percentuali di Macro F1 e il recupero B → C è 3,51 punti, calcolati sui valori arrotondati. La perdita A → C è 6,23 punti. Si congela C prima di accedere alle metriche di test; la scelta privilegia la riduzione della dipendenza dai termini selezionati rispetto alla massimizzazione della metrica. Il mascheramento è specifico della rappresentazione per la classificazione; le stesse osservazioni e lo stesso CSV restano disponibili a Information Extraction. Non si può dimostrare che la classificazione si basi esclusivamente sui sintomi.

## Fase 10 – Valutazione finale Text Classification (versione 16, 14/12/2026)

Si riaddestra esclusivamente la configurazione C, scelta prima del test, su tutte le 13.974 descrizioni di sviluppo, incluse le precedenti 2.795 di validazione. LogisticRegression con C=10, class_weight=balanced, solver lbfgs, max_iter=2000 e random_state=42; TF-IDF unigrammi e bigrammi, min_df=2, IDF smussato, normalizzazione L2, stessa funzione di analisi mascherata di 11. Il vocabolario e l'IDF sono stimati solo sullo sviluppo, così come i coefficienti; le 3.629 descrizioni riservate vengono trasformate dopo il fit. La baseline predice la classe maggioritaria nello sviluppo (ELECTRICAL SYSTEM), senza adattarsi al test. Il CSV `dati/elaborati/dataset_preprocessing.csv` resta invariato. Non è previsto altro tuning dopo la valutazione finale.

Risultati effettivi di prova (Python 3.13.5, scikit-learn 1.8.0, pandas 2.2.3), **da verificare localmente** con Python 3.10.11/scikit-learn 1.6.1:

| modello | accuracy | precision_macro | recall_macro | f1_macro | f1_weighted |
| --- | --- | --- | --- | --- | --- |
| Baseline maggioritaria | 0.3298 | 0.0412 | 0.1250 | 0.0620 | 0.1636 |
| C_riaddestramento | 0.7104 | 0.6129 | 0.6073 | 0.6037 | 0.7093 |

82.980 feature; zero vettori di test vuoti; 2.578 predizioni corrette, 1.051 errate su 3.629. Nessun avviso di convergenza. Il tempo di fit della prova è 13,2648 s (dipendente dall'hardware).

Metriche per classe:

| categoria | precision | recall | f1-score | support |
| --- | --- | --- | --- | --- |
| AIR BAGS | 0.5111 | 0.7244 | 0.5993 | 127.0000 |
| ELECTRICAL SYSTEM | 0.8336 | 0.8037 | 0.8184 | 1197.0000 |
| ENGINE | 0.7401 | 0.7204 | 0.7301 | 937.0000 |
| FUEL/PROPULSION SYSTEM | 0.4533 | 0.4474 | 0.4503 | 228.0000 |
| POWER TRAIN | 0.6608 | 0.7248 | 0.6913 | 723.0000 |
| SERVICE BRAKES | 0.4615 | 0.2913 | 0.3571 | 103.0000 |
| STEERING | 0.5714 | 0.4248 | 0.4873 | 113.0000 |
| SUSPENSION | 0.6713 | 0.7214 | 0.6954 | 201.0000 |

Matrice di confusione (righe vere, colonne predette):

| vera | AIR BAGS | ELECTRICAL SYSTEM | ENGINE | FUEL/PROPULSION SYSTEM | POWER TRAIN | SERVICE BRAKES | STEERING | SUSPENSION |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AIR BAGS | 92 | 14 | 4 | 8 | 1 | 6 | 0 | 2 |
| ELECTRICAL SYSTEM | 18 | 962 | 82 | 31 | 81 | 12 | 6 | 5 |
| ENGINE | 16 | 69 | 675 | 43 | 116 | 5 | 4 | 9 |
| FUEL/PROPULSION SYSTEM | 26 | 24 | 41 | 102 | 27 | 4 | 0 | 4 |
| POWER TRAIN | 10 | 57 | 88 | 17 | 524 | 5 | 3 | 19 |
| SERVICE BRAKES | 11 | 11 | 9 | 13 | 20 | 30 | 2 | 7 |
| STEERING | 3 | 15 | 6 | 6 | 10 | 0 | 48 | 25 |
| SUSPENSION | 4 | 2 | 7 | 5 | 14 | 3 | 21 | 145 |

Il Macro F1 passa da 0,5995 (validazione C locale) a 0,6037 (test di prova); l'accuracy da 0,6973 a 0,7104. La vicinanza delle metriche è compatibile con generalizzazione nella popolazione filtrata, non prova l'assenza di overfitting: sono partizioni diverse e il refit utilizza più dati. ELECTRICAL SYSTEM ottiene F1 0,8184, SERVICE BRAKES 0,3571 (30/103 riconosciute). Fra le principali confusioni: ENGINE → POWER TRAIN (116), POWER TRAIN → ENGINE (88), ELECTRICAL SYSTEM → ENGINE (82). Possibile sovrapposizione di sintomi e categorie NHTSA, sbilanciamento e perdita di indizi a seguito del filtraggio; le cause specifiche non sono dimostrate. La valutazione non si estende automaticamente a tutti i reclami NHTSA, a nuove annate o alla diagnosi meccanica reale. Il test è interno alla popolazione filtrata e ha partecipato ai controlli iniziali globali e alla deduplicazione; non è un campione esterno indipendente. L'ablazione è parziale e contiene parole ambigue. Il test non deve essere riutilizzato per scegliere altri modelli o dizionari.

### Riproduzione e artefatti

Eseguire `python 12_valutazione_finale.py` dalla radice con gli script 08, 10, 11 e il JSON di 10. Joblib e threadpoolctl sono dipendenze già installate con scikit-learn. Lo script genera `risultati/classificazione/metriche_test_finale.csv`, `metriche_test_per_classe.csv`, `matrice_test_finale.csv`, `riepilogo_modello_finale.json` (parametri, versioni, hash SHA-256 del CSV, conteggi, tempo); salva `dati/modelli/classificatore_finale.joblib` e verifica che la pipeline ricaricata riproduca tutte le predizioni. Il modello contiene vocabolario e coefficienti; non pubblicarlo su GitHub. La serializzazione dipende dalle versioni delle librerie e dai moduli Python importati: dopo la riorganizzazione rigenerare il modello. Caricare joblib solo da fonti fidate. I file delle metriche sono aggregati e non contengono descrizioni individuali. L'hash della prova vale per i byte della copia locale di prova; su Windows può differire per codifica o terminatori di riga. Nessun dato, modello o ambiente virtuale va caricato nel repository. La conferma locale dello script 12 è ancora in attesa. Prossimo task: Information Extraction sul CSV comune, mantenendo distinte le regole di estrazione e la valutazione mediante annotazione manuale.


## Riorganizzazione degli script (versione 17 — solo dataset e Text Classification)

Il gruppo ha confermato localmente lo script 12: 82.980 feature, zero vettori di test vuoti, accuracy 0,7104, macro F1 0,6037, weighted F1 0,7093, 2.578 predizioni corrette su 3.629; matrice e metriche per classe coincidenti con la prova. Fit locale 14,4639 s, salvataggio/rilettura OK. Il Task 1 è concluso. Su richiesta del gruppo si sospende il Task 2 e si riorganizza il codice esistente senza ulteriori tuning.

| Nuovo modulo | Script storici | Funzione |
|---|---|---|
| `analisi_dataset.py` | 01–04 | Lettura ZIP, EDA, selezione, deduplicazione, filtri e campioni |
| `preprocessing.py` | 05–07 | Filtri congelati, audit opzionale, mascheramento recall, quasi duplicati, CSV finale |
| `rappresentazione_testi.py` | 08 e funzioni di 10–11 | Split, vettorizzatori, analizzatore mascherato importabile |
| `text_classification.py` | 09–12 | Confronto, griglia, ablazione e refit finale |

Le funzioni di selezione e deduplicazione sono condivise; l'analisi 01–04 legge lo ZIP una sola volta. Il dataset intermedio è mantenuto in memoria e il CSV definitivo viene scritto solo dopo i controlli; `--audit` riproduce facoltativamente l'audit intermedio. I controlli di similarità prima/dopo mascheramento e sul finale restano necessari e non sono eliminati. Il confronto e la griglia condividono split e matrici unigramma; l'ablazione riutilizza il modello vincente sul training. I comandi `esperimenti`, `finale` e `tutto` separano la riproduzione degli esperimenti dal refit congelato. Nessun nuovo algoritmo, parametro o dipendenza; nessun benchmark sistematico dei tempi. I percorsi di dati e risultati restano invariati. I campioni esistenti non vengono sovrascritti per preservare eventuali annotazioni. Gli script numerati si conservano nel backup e/o nella cronologia Git fino a verifica locale.

### Verifica di equivalenza nella copia di prova

Eseguiti `analisi_dataset.py`, `preprocessing.py --audit` e `text_classification.py tutto` (oltre al comando `finale` autonomo), con Python 3.13.5, pandas 2.2.3 e scikit-learn 1.8.0. I campioni 128 e 92 coincidono byte per byte con quelli precedenti. Il dataset rigenerato contiene 17.603 righe, 13.974 di sviluppo e 3.629 riservate. SHA-256 di entrambe le copie CSV in prova: `fd2ec4f572f29b42c7ed71035523c7d5e74a5d904e756437f00aef6b80ab2919`. I CSV sono identici, non soltanto i conteggi. L'audit intermedio conferma i conteggi precedenti. La rappresentazione ha 9.229 feature iniziali. La griglia conferma la configurazione congelata e l'ablazione C conferma macro F1 0,5995. Si registrano piccole oscillazioni numeriche in alcune configurazioni non finali; non si sostituiscono le metriche locali storiche nella tesina. Il nuovo modello finale è stato confrontato con quello precedente: tutte le 3.629 predizioni sono identiche; vocabolario e tre CSV delle metriche finali identici. Il modello è stato ricaricato in un processo nuovo nella cartella senza script numerati: l'analizzatore è ora `rappresentazione_testi.analizzatore_mascherato`. La verifica sul PC del gruppo della nuova struttura è ancora da effettuare; il test è usato esclusivamente per equivalenza, non per nuove scelte di modello. La precedente verifica locale con script 12 resta valida. Non si introduce alcuna implementazione di Information Extraction in questo pacchetto.

Per l'avvio aggiornato vedere README.md. Conservare il dataset, i risultati locali già registrati e la pipeline precedente prima della migrazione; rigenerare il joblib con la nuova struttura prima di rimuovere i file numerati. Il lavoro sperimentale resta documentato nelle sezioni storiche. I grafici e il Task 2 non fanno parte di questa riorganizzazione.


## Verifica locale della migrazione (versione 18)

Il gruppo ha eseguito il nuovo `preprocessing.py` e `text_classification.py finale` su Windows, nel venv del progetto. Entrambi sono terminati correttamente. SHA-256 prima e dopo il preprocessing: `5935A241D278C65329659D149E2EB21DE8B496264A0DB0D79BE445F2901091B4`. L'identità dei byte è confermata sullo stesso PC; l'hash della copia di prova Linux è diverso e non viene utilizzato per confronti tra sistemi operativi. I sette controlli finali sono OK; nessun errore di decodifica o di numero di campi. Dataset: 17.603 righe, 13.974 sviluppo, 3.629 riservate.

Il refit congelato ha prodotto 82.980 feature, zero vettori di test vuoti, accuracy 0,7104, precision macro 0,6129, recall macro 0,6073, F1 macro 0,6037, F1 weighted 0,7093, 2.578 corrette e 1.051 errate. Baseline: accuracy 0,3298, F1 macro 0,0620. Metriche per classe e matrice di confusione coincidono con quelle dello script 12. Salvataggio e rilettura OK. Tempo di fit locale: 13,6872 s contro 14,4639 s dello script 12; due singole misure non sono un benchmark. La verifica locale delle singole predizioni rispetto al vecchio modello non è stata effettuata; il confronto puntuale 3.629/3.629 era stato eseguito nella copia di prova. Nessun nuovo tuning.

Restano da verificare localmente i comandi `analisi_dataset.py`, `rappresentazione_testi.py` e `text_classification.py esperimenti` prima di archiviare gli script numerati. Conservare i CSV degli esperimenti storici prima di rieseguirli, poiché la riproduzione può sovrascriverli. Conservare backup fuori dal repository, non eliminare eventuale script 13, verificare gli import del nuovo modello in un processo distinto e lo staging Git. Task 2 sospeso; grafici da produrre dopo la migrazione.


## Verifica locale degli esperimenti riorganizzati (versione 19)

Il 14 dicembre 2026 il gruppo ha eseguito `python text_classification.py esperimenti` nel proprio venv Windows. La rappresentazione integrata conferma 11.179 documenti di training, 2.795 di validazione e 3.629 riservati non vettorizzati; 9.229 feature iniziali, 600.688 elementi non nulli nel training e 145.674 in validazione, zero vettori vuoti. BoW e TF-IDF hanno lo stesso vocabolario. Tutte le sette configurazioni del confronto iniziale (baseline inclusa) e le 24 configurazioni della griglia riproducono le metriche locali storiche alla precisione stampata, senza avvisi di convergenza. La migliore configurazione iniziale rimane LinearSVC con TF-IDF (accuracy 0,7338, F1 macro 0,6559); la griglia seleziona LogisticRegression, 1–2 grammi, class_weight balanced, C=10, 73.125 feature, accuracy 0,7338 e F1 macro 0,6618 (0,6618431578758357). La matrice di confusione della configurazione selezionata coincide con quella locale storica.

L'ablazione conferma 5.248 testi di training e 1.295 di validazione interessati dal mascheramento, 243 predizioni cambiate da A a B; F1 macro A=0,6618, B=0,5644, C=0,5995; accuracy A=0,7338, B=0,6809, C=0,6973. Le metriche per classe stampate coincidono con quelle locali precedenti. Il modello C conserva 70.836 feature in validazione. Il test non è stato vettorizzato né valutato in questa esecuzione e il modello finale non è stato risalvato. Le statistiche della rappresentazione sono già state riprodotte dal comando esperimenti: non è necessario eseguire lo script autonomo per verificarne nuovamente i risultati.

Non è ancora stato ricevuto l'output locale di `python analisi_dataset.py`. Prima di archiviare gli script 01–12, verificare questo comando e la caricabilità del nuovo joblib in un processo distinto, conservando il backup fuori dal repository. Nessuna conclusione sui tempi: le singole misure di fit oscillano, ad esempio LinearSVC BoW impiega 20,3437 s in questa esecuzione contro 8,6291 s in quella storica. Il refactoring riduce operazioni ridondanti ma non è stato misurato un vantaggio prestazionale sistematico. Task 2 invariato e sospeso.


## Verifica locale dell’analisi esplorativa (versione 20)

Il gruppo ha eseguito `python analisi_dataset.py` nel venv Windows. Nessun errore di decodifica o numero di campi; 418.884 record originali, 291.999 ODINO distinti, 123.670 candidati dopo selezione strutturale e 122.312 dopo deduplicazione. I conteggi per anno, tipo prodotto, categoria, lunghezza e duplicati preliminari coincidono con gli audit storici. Anche gli scenari A/B e le tre soglie di lunghezza riproducono i conteggi precedenti (B+20: 18.096); sullo sviluppo B+20: 14.362, B esteso+20: 14.029, 333 esclusioni aggiuntive, 3.342 testi con recall. Il secondo campione conta 92 descrizioni; entrambi i CSV di annotazione preesistenti sono preservati, quindi questa esecuzione non ne dimostra una rigenerazione locale identica. L'analisi non modifica il dataset definitivo.

Tutti i quattro moduli risultano ora verificati nelle esecuzioni locali (rappresentazione integrata nel comando esperimenti). Resta da confermare il caricamento autonomo del nuovo joblib in un processo distinto sul PC del gruppo prima di archiviare gli script 01–12. La copia di prova aveva già superato il controllo. Rimozione degli script, pulizia e staging Git non ancora eseguiti. Nessun benchmark sistematico dei tempi. Task 2 sospeso.


## Verifica del caricamento autonomo (versione 21)

Il gruppo ha confermato il caricamento autonomo del nuovo classificatore joblib mediante il comando Python proposto dopo la verifica dei quattro moduli. La verifica locale di migrazione è quindi completata: dataset identico byte per byte, metriche finali e matrici di confusione coincidenti, esperimenti intermedi riprodotti e caricamento del modello in un processo distinto confermato. Non è stato svolto un benchmark sistematico dei tempi.

Passaggio successivo: spostare gli script numerati 01–12 in un backup esterno al repository, preservando eventuali script del Task 2, i dati, i risultati e le annotazioni. Ripetere il solo caricamento del joblib dopo lo spostamento per verificare l'indipendenza dai file numerati anche in loro assenza. Queste operazioni di archiviazione e verifica successiva non sono ancora confermate. Conservare per ora i CSV diagnostici e aggregati necessari a documentare gli esperimenti e costruire i grafici. La pulizia definitiva e il commit Git sono ancora da effettuare. Nessun nuovo addestramento o tuning necessario; Task 2 sospeso.

## Archiviazione e visualizzazione dei risultati (versione 22)

Il gruppo ha confermato il completamento delle operazioni di archiviazione e caricamento del modello dopo aver corretto la cartella di lavoro e attivato il venv del progetto 4. La conferma è sintetica, non è stato fornito un nuovo elenco completo dei file. Gli script storici 01–12 sono conservati nel backup esterno; non è necessario rieseguire l'addestramento. Task 2 sospeso. Non è stato svolto un benchmark sistematico dei tempi.

Per rendere leggibili i risultati nella tesina si aggiunge un unico script facoltativo, `grafici_risultati.py`, distinto dai quattro moduli della pipeline, che utilizza matplotlib 3.10.8 (richiede Python >=3.10). Legge i CSV esistenti, e rilegge una volta lo ZIP originale tramite le funzioni di `analisi_dataset.py` per ottenere i conteggi della selezione strutturale; non ricostruisce il corpus, non addestra o valuta nuovamente modelli. Verifica la coerenza dei conteggi del corpus finale e della matrice rispetto al numero di osservazioni riservate. Salva sette PNG in `risultati/grafici/`: distribuzione delle classi (percentuali calcolate separatamente su 123.670 candidati e 17.603 segnalazioni finali), riduzione del dataset (a partire dai candidati univoci), confronto iniziale, sei migliori configurazioni della griglia, ablazione, matrice di confusione finale (conteggi e percentuali per riga) e metriche finali per classe. I grafici di selezione e ablazione si riferiscono alla validazione; gli ultimi due al test. Non vi sono risultati del Task 2.

Lo script è stato eseguito nella copia di prova con matplotlib 3.10.8 e tutti i sette PNG sono stati generati e controllati visivamente. I risultati intermedi della copia di prova possono differire lievemente dalle metriche locali confermate; per la relazione usare i grafici rigenerati sul PC del gruppo dai suoi CSV, non le anteprime di prova. Da verificare localmente l'installazione e l'esecuzione dello script di visualizzazione. Nessun nuovo tuning; nessuna modifica dei CSV o del modello da parte dello script. Conservare CSV aggregati, annotazioni e dati necessari alla riproduzione, non eliminare file sulla base del solo nome. Aggiornamento Git da effettuare dopo controllo dello staging, limitato al progetto 4.

## Verifica dei grafici e preparazione del commit (versione 23)

Il gruppo ha confermato l'esecuzione locale dello script dei grafici e ha fornito l'elenco delle cartelle `dati/` e `risultati/`. Sono presenti tutti i sette PNG attesi in `risultati/grafici/` e i 18 file CSV/JSON di classificazione. La presenza dei PNG è verificata dal listing, non il loro contenuto visivo locale. `git status --short -- .` riporta la rimozione dei tre script storici tracciati 01–03, le modifiche a README, requirements e bozza tesina e i nuovi moduli, documentazione e risultati; gli script 04–12 erano stati archiviati durante la migrazione e non appaiono come cancellazioni tracciate. Il listing non riporta dati o modelli da aggiungere; verificare comunque esplicitamente le regole di esclusione e l'assenza di file già tracciati sotto `dati/` e `.venv/`.

La pulizia proposta conserva lo snapshot originale, il CSV definitivo, il modello locale, i campioni di annotazione (128 e 92 testi), i tre riepiloghi di elaborazione/rappresentazione, tutti i risultati aggregati di classificazione e i sette grafici. Gli audit intermedi `audit_codici_richiamo.csv`, `audit_quasi_duplicati.csv` e `campione_quasi_duplicati_sviluppo.csv` possono essere spostati in una sottocartella del backup esterno, senza cancellarli: non sono letti dai grafici o dal classificatore e possono essere rigenerati mediante `python preprocessing.py --audit`. Non è necessario rieseguire questo comando dopo l'archiviazione. Il file storico `verifica_riorganizzazione.txt` può essere archiviato nello stesso backup, poiché i risultati della prova e la successiva verifica Windows sono già documentati qui. Nessuna modifica alla pipeline o alle metriche; il Task 2 rimane sospeso.

Prima del commit verificare i termini lessicali aggregati in `termini_migliore_validazione.csv` per evitare la pubblicazione accidentale di informazioni identificative; i CSV/JSON aggregati e i PNG possono essere versionati, ma non le descrizioni individuali, i dati, il joblib o il venv. Usare lo staging limitato al progetto 4, controllare tutti i percorsi nello staging dell'intero repository e non effettuare il commit se vi sono file di altri progetti. La pulizia proposta, il commit e il push non sono ancora confermati. Nessun benchmark sistematico dei tempi effettuato.


## Ripresa del Task 2 — versione 24, 15 dicembre 2026

Il gruppo ha confermato pulizia e commit del Task 1 il 14 dicembre; il push remoto non è stato confermato. Nessun nuovo tuning della classificazione. La base comune resta `dati/elaborati/dataset_preprocessing.csv` (17.603 righe, 13.974 sviluppo, 3.629 riservate). Si riprende il Task 2 con un unico script `information_extraction.py`, senza numerazione, senza modifiche ai cinque script già validati e senza nuove dipendenze. Non usare il prototipo storico `13_information_extraction.py`.

### Riferimenti e perimetro

Riletti Consegna-progetti.txt, Parte XIV (slide 3, 7–9, 11–13) e gli indici delle tesine 2024/25 `nlp.pdf` e `NLP.pdf` nello ZIP Progetto 4 - esempio. Le tesine forniscono un riferimento per organizzazione, rappresentazione e valutazione dei risultati, non un esempio equivalente di template filling. La slide 9 definisce il riempimento di slot e contempla approcci a regole; la slide 13 indica precision, recall e F1. Obiettivo progettuale: estrarre informazioni automobilistiche dalle descrizioni non strutturate. Tre campi: velocità riportate esplicitamente con unità, chilometraggio accumulato del veicolo (non generiche distanze percorse o autonomia/garanzia), menzioni di sei concetti sintomatici (PERDITA_POTENZA, SPEGNIMENTO, VIBRAZIONE, RUMORE, FUMO, SPIA). Si misurano menzioni, incluse negazioni/ipotesi, non guasti accertati; una velocità menzionata non è necessariamente la velocità al momento del guasto. Non si aggiungono stime di velocità o chilometraggio non scritte.

### Implementazione e controllo

Espressioni regolari per numeri inglesi, intervalli, abbreviazione k e unità; rappresentazione canonica senza conversioni tra sistemi di misura (es. 42000 mi, 45-55 mph, 78000 unita_ignota). Per il chilometraggio si richiedono indicatori contestuali (odometer/mileage, possesso del veicolo, on it), con esclusione di indicatori di consumo. Le soglie e le approssimazioni non sono interpretate come valori esatti: si estraggono valori numerici citati, mantenendo evidenze testuali. Se l'unità è assente non viene inferita. I sinonimi dei sintomi sono un dizionario iniziale limitato, non esaustivo. Nessuna regola usa COMPDESC o la predizione; COMPDESC è utilizzata soltanto per statistiche aggregate e campionamento. I campi sono insiemi di valori distinti per documento; l'estrazione conserva le corrispondenti evidenze. I test sintetici controllano esempi positivi e negativi, inclusi distanza di viaggio, garanzia, autonomia, consumo e velocità.

Nel laboratorio di prova è stato rigenerato il dataset con i moduli riorganizzati (Python 3.13.5, pandas 2.2.3, scikit-learn 1.8.0) per ottenere una copia di lavoro. SHA-256 Linux identico alla precedente copia Linux: `fd2ec4f572f29b42c7ed71035523c7d5e74a5d904e756437f00aef6b80ab2919`. Il nuovo estrattore ha operato solo sulle 13.974 osservazioni di sviluppo; non ha applicato le regole ai 3.629 testi riservati. Il test di classificazione già completato non è un nuovo test indipendente del progetto complessivo. Il nuovo script verifica l'hash del file in ingresso prima/dopo e non lo riscrive. La riesecuzione non sovrascrive il file di annotazione pilota, e controlla che schema, identificativi e testi corrispondano.

Output di prova (non ancora confermato sul PC Windows):

```text
Test sintetici: OK
Sviluppo: 13974 | Riservato non elaborato: 3629

=== COPERTURA (documenti, non accuratezza) ===
                        totale  velocita  chilometraggio  sintomi  almeno_un_campo
COMPDESC                                                                          
AIR BAGS                   501         8              10       22               31
ELECTRICAL SYSTEM         4454       200             593      781             1186
ENGINE                    3522       495             979     1473             1866
FUEL/PROPULSION SYSTEM     945        48              41      215              261
POWER TRAIN               2808       467             715      963             1439
SERVICE BRAKES             378        29              19       47               76
STEERING                   477       148              57      233              276
SUSPENSION                 889       214             236      359              485
TOTALE                   13974      1609            2650     4093             5620

Documenti per codice sintomo:
PERDITA_POTENZA 356
SPEGNIMENTO 1130
VIBRAZIONE 779
RUMORE 801
FUMO 363
SPIA 1448

Campione pilota già presente: non sovrascritto | /tmp/auto_ie_test/dati/elaborati/annotazioni_ie_pilota.csv
Dataset invariato (SHA-256 OK). Nessuna metrica IE prima delle annotazioni manuali.
```

Il chilometraggio più restrittivo produce 2.650 documenti, rispetto alle 3.785 menzioni di distanza/chilometraggio del prototipo non adottato. Non è una misura del miglioramento della precision: i due campi hanno perimetri diversi. Copertura dei tre campi: 1.609/13.974 velocità (11,51%), 2.650/13.974 chilometraggio (18,96%), 4.093/13.974 sintomi (29,29%); almeno un campo 5.620/13.974 (40,22%). Mancano misure di correttezza, non confondere presenza di match con accuracy o recall.

### Piano di annotazione

Campione pilota di 40 descrizioni (5 per classe, seed 42, selezione indipendente dai risultati automatici). File locale `dati/elaborati/annotazioni_ie_pilota.csv`, senza label e predizioni; compilare secondo `relazione/istruzioni_annotazione_ie.md`. I campi manuali sono vuoti in origine; l'indicatore `annotato` distingue osservazioni non ancora lette da quelle prive di informazioni. Il campione pilota serve a verificare e migliorare le regole e la guida. Una volta congelate le regole, predisporre un campione di valutazione separato di 80 descrizioni (10 per classe) nella partizione riservata, senza mostrare le estrazioni agli annotatori prima di consolidare il gold. Precision/Recall/F1 per campo e micro-aggregate mediante confronto di insiemi per documento, conteggi TP/FP/FN e supporti. Campionamento stratificato uniforme non rappresentativo della prevalenza naturale; dichiarare eventuali campi rari e metriche non definibili. Non sono ancora state prodotte annotazioni né metriche. I testi e le estrazioni individuali restano sotto `dati/` e non si pubblicano. La scelta dei campi, regole, dimensioni dei campioni e formato canonico è progettuale.


## Verifica locale dell’estrattore iniziale — versione 25, 15 dicembre 2026

Il gruppo ha eseguito `python information_extraction.py` nel venv del progetto su Windows. Test sintetici superati; 13.974 descrizioni di sviluppo elaborate, 3.629 riservate non elaborate. I conteggi per categoria e per sintomo coincidono integralmente con l’output di prova della versione 24. Totali: velocità 1.609, chilometraggio 2.650, sintomi 4.093, almeno un campo 5.620. Sintomi: PERDITA_POTENZA 356, SPEGNIMENTO 1.130, VIBRAZIONE 779, RUMORE 801, FUMO 363, SPIA 1.448. Campione pilota di 40 documenti generato in `dati/elaborati/annotazioni_ie_pilota.csv`. Controllo SHA-256 prima/dopo superato. Nessuna modifica al dataset o alla classificazione.

Prossima operazione: annotazione manuale in cieco dei 40 documenti, seguendo `relazione/istruzioni_annotazione_ie.md`. Conservare il CSV originale in backup locale; mantenere gli identificativi, i testi, il separatore `;` e i valori canonici. La proposta organizzativa è dividere i 40 documenti tra i due membri, con un piccolo sottoinsieme comune da annotare indipendentemente e discutere prima di consolidare il gold. Non consultare le estrazioni automatiche durante questa fase. Nessuna annotazione completata o metrica di precision/recall/F1 ancora disponibile. Il pilota serve allo sviluppo delle regole, non alla stima finale.


## Bozza assistita del pilota — versione 26, 15 dicembre 2026

L'utente ha chiarito che svolge l'annotazione da solo: la precedente proposta di suddivisione fra due annotatori non è applicabile. Si adotta un singolo annotatore umano, con eventuale supporto di un assistente generativo per la sola fase pilota. Il file originale, fornito come testo CSV, contiene 40 descrizioni e tutti gli indicatori `annotato=NO`. È stata predisposta una bozza `annotazioni_ie_pilota_da_verificare.csv` leggendo le descrizioni e la guida, senza consultare le estrazioni automatiche individuali. Tutti gli ODINO e i testi sono stati preservati e verificati dopo la scrittura del CSV; delimitatore `;`, UTF-8 con BOM, formato canonico. Le note segnalano le interpretazioni e le ambiguità. Tutte le righe conservano `annotato=NO`: nessuna proposta è ancora una verifica umana.

Il singolo annotatore deve leggere integralmente ciascuna descrizione, correggere i valori proposti e confermare la riga con `SI` solo dopo la revisione. Nel pilota si includono le menzioni negate e ipotetiche, le quantità con unità ignota solo per il chilometraggio e non si deducono velocità da numeri senza unità. I casi di deriva direzionale e avvisi sul display sono da discutere e chiarire nella guida. Il campione finale sarà distinto e annotato direttamente dal singolo annotatore, senza predizioni dell'estrattore né precompilazione generativa, prima del calcolo delle metriche. Non è possibile misurare l'accordo inter-annotatore; la bozza assistita non è gold indipendente e il pilota non stima le prestazioni finali. Non sono state calcolate metriche né modificate le regole o il dataset. File individuali da mantenere esclusivamente in `dati/` locale.


## Revisione del pilota e aggiornamento estrattore — versione 27, 15 dicembre 2026

Il singolo annotatore ha rivisto le 40 descrizioni. Il file Excel finale `annotazioni_ie_pilota_verificate.xlsx` contiene 40 ODINO distinti, tutti `annotato=SI`; identificativi e testi coincidono esattamente con il CSV iniziale fornito dall'utente. Conversione in CSV UTF-8 BOM, delimitatore `;`, senza correggere né modificare le annotazioni, spazi compresi. Quattro campi: velocità, chilometraggio, sintomi, richiamo_amministrativo. Il campo amministrativo è stato compilato su richiesta dell'utente con SI quando la nota italiana conteneva «richiamo», NO altrimenti (10 SI, 30 NO); è pertanto un riferimento pilota derivato dalle note, non un'annotazione indipendente del testo. L'estrattore invece legge soltanto il testo inglese, mai le note, la categoria, le predizioni o il gold.

### Cambiamenti metodologici e implementativi

Il foglio contiene 12 codici sintomatici osservati, ai quali si aggiunge FUMO, assente nel pilota: 13 codici complessivi. Si mantengono PERDITA_POTENZA, SPEGNIMENTO, VIBRAZIONE, RUMORE, FUMO, SPIA; si introducono FRENATA_ANOMALA, INSTABILITA_VEICOLO (direzione e assetto, non solo direzione), MALFUNZIONAMENTO_ELETTRICO (comprende elettronica e ADAS senza attribuzione causale), ATTIVAZIONE_INVOLONTARIA, ODORE_ANOMALO, PERDITA_LIQUIDI (anche consumo anomalo/rabbocchi ripetuti, non prova di perdita esterna), CAMBIO_MARCIA_ANOMALO. Negazioni esplicite: esclusione locale con regex prima/dopo il match; non è un'analisi semantica completa. Le ipotesi non negate restano possibili menzioni, come nell'annotazione 11585340. Le regole di velocità supportano anche 65+ mph (ancora 65 mph); per il chilometraggio si ammette una frase autonoma contenente soltanto la distanza come indicazione implicita, euristica potenzialmente ambigua. Richiamo amministrativo: compresenza di recall/recall_code e di indicatori gestionali nel testo; la sola menzione non basta, il contesto può però associare erroneamente un problema a un richiamo. Il gold è preservato, non adattato alle predizioni. I sintomi sono manifestazioni/menzioni riportate, non diagnosi; alcuni codici raggruppano malfunzionamenti di sistemi. Il dizionario resta non esaustivo.

### Valutazione pilota

Confronto esatto per ODINO e campo, insiemi di valori distinti (spazi intorno a | ignorati). Richiamo SI = positivo, NO = assenza; i veri negativi non entrano in precision, recall e F1. Metriche per campo, per sintomo e micro-aggregate dai conteggi TP/FP/FN; denominatore nullo = non definito (cella vuota nel CSV). Nessun calcolo su testi non annotati. Script v2 confrontato con v1 originale sullo stesso gold e solo sui campi comuni, per i sintomi sui 6 codici originali. F1 v1/v2: velocità 0,933333/1; chilometraggio 0,909091/1; sei sintomi originali 0,717949/0,977778. Non confrontare F1 complessivi di template diversi.

Risultati v2 (TP, FP, FN, precision, recall, F1):

| Campo | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Velocità | 8 | 0 | 0 | 1 | 1 | 1 |
| Chilometraggio | 6 | 0 | 0 | 1 | 1 | 1 |
| Sintomi | 43 | 1 | 2 | 0,977273 | 0,955556 | 0,966292 |
| Richiamo amministrativo | 8 | 0 | 2 | 1 | 0,8 | 0,888889 |
| MICRO | 65 | 1 | 4 | 0,984848 | 0,942029 | 0,962963 |

Discrepanze da discutere senza cambiare automaticamente il gold: 11577607 SPIA annotata ma negata nel testo (FN rispetto al file, non necessariamente errore semantico); 11559091 attivazione senza impatto rilevata ma non annotata (FP rispetto al file); 11309268 MALFUNZIONAMENTO_ELETTRICO annotato ma il testo indica sensore MAF diagnosticato, non esplicitamente guasto elettrico/elettronico (FN); 11452031 e 11585340 richiamo amministrativo non riconosciuto (FN: formulazione anomala dei ricambi, esclusione dal richiamo). Quest'ultimo richiede anche chiarimento del criterio amministrativo. FUMO ha supporto zero e precision/recall/F1 non definite. Non inferire capacità di generalizzazione: il pilota ha guidato le regole, è assistito da AI e verificato da una persona, piccoli supporti per diversi codici. Non inseguire il 100% sul pilota.

### Esecuzione di prova sul corpus

Rigenerato in un ambiente separato il corpus con gli script consolidati, hash SHA-256 Linux identico al riferimento fd2ec4f572f29b42c7ed71035523c7d5e74a5d904e756437f00aef6b80ab2919. Eseguito il nuovo script sullo sviluppo (13.974), campione validato rispetto agli ID e ai testi ricampionati, hash invariato; 3.629 riservati non elaborati dall'IE. Test sintetici superati. Non eseguito ancora sul PC dell'utente. Non modificato codice classificazione o preprocessing.

Copertura v2: velocità 1.619, chilometraggio 2.661, sintomi 4.721, richiamo amministrativo 1.175, almeno un campo 7.044. Questi sono match automatici, non conteggi di guasti accertati. L'insieme dei campi è cambiato: confronto di copertura complessiva non equivale a miglioramento di accuratezza. Output per campo e codice:

```text
Test sintetici: OK
Sviluppo: 13974 | Riservato non elaborato: 3629

=== COPERTURA (documenti, non accuratezza) ===
                        totale  velocita  chilometraggio  sintomi  richiamo_amministrativo  almeno_un_campo
COMPDESC                                                                                                   
AIR BAGS                   501         8              10       32                      143              179
ELECTRICAL SYSTEM         4454       202             595      959                      259             1558
ENGINE                    3522       497             981     1715                      265             2224
FUEL/PROPULSION SYSTEM     945        50              41      315                      129              455
POWER TRAIN               2808       467             721     1004                      203             1618
SERVICE BRAKES             378        29              19       51                       63              140
STEERING                   477       152              57      237                       30              303
SUSPENSION                 889       214             237      408                       83              567
TOTALE                   13974      1619            2661     4721                     1175             7044

Documenti per codice sintomo:
PERDITA_POTENZA 662
SPEGNIMENTO 1127
VIBRAZIONE 779
RUMORE 802
FUMO 356
SPIA 696
FRENATA_ANOMALA 33
INSTABILITA_VEICOLO 408
MALFUNZIONAMENTO_ELETTRICO 269
ATTIVAZIONE_INVOLONTARIA 16
ODORE_ANOMALO 186
PERDITA_LIQUIDI 356
CAMBIO_MARCIA_ANOMALO 175

Campione pilota già presente: non sovrascritto | /tmp/ie_v2/corpus/dati/elaborati/annotazioni_ie_pilota.csv

=== VALUTAZIONE PILOTA (non test finale) ===
                  campo  TP  FP  FN  supporto  precision  recall     f1
               velocita   8   0   0         8     1.0000  1.0000 1.0000
         chilometraggio   6   0   0         6     1.0000  1.0000 1.0000
                sintomi  43   1   2        45     0.9773  0.9556 0.9663
richiamo_amministrativo   8   0   2        10     1.0000  0.8000 0.8889
                  MICRO  65   1   4        69     0.9848  0.9420 0.9630
Errori per documento/campo: 5
Dataset invariato (SHA-256 OK). Riservato non elaborato; nessuna metrica finale.
```

File nuovi: `risultati/estrazione/metriche_ie_pilota.csv`, `metriche_ie_pilota_per_sintomo.csv` (aggregati), `dati/elaborati/errori_ie_pilota.csv` (individuale, locale). `ie_estrazioni_sviluppo.csv` e `copertura_ie_sviluppo.csv` sono aggiornati dalla v2. Conservare il precedente CSV pilota in backup prima di sostituirlo con quello verificato a 8 colonne; lo script non sovrascrive annotazioni e controlla schema/testi/ID. Le istruzioni aggiornate sostituiscono le precedenti, lasciando questa traccia storica. Nessuna valutazione riservata: prima consolidare le definizioni e annotare separatamente 80 testi in cieco, senza assistenza generativa per la valutazione finale. Nessun commit/push eseguito in questo passaggio.


## Versione 28 — verifica locale v2 e protocollo di valutazione finale (15 dicembre 2026)

L'utente ha confermato sul PC Windows tutti i risultati v2: test sintetici OK, sviluppo 13.974, riservato 3.629 non elaborato da IE, copertura 1.619/2.661/4.721/1.175 (velocità/chilometraggio/sintomi/richiamo), almeno un campo 7.044. Pilota preservato: 65 TP, 1 FP, 4 FN, micro precision 0,9848, recall 0,9420, F1 0,9630; cinque discrepanze documento/campo. Nessuna correzione alle annotazioni e nessun nuovo perfezionamento delle regole. Hash invariato confermato dall'output locale. I conteggi per categoria e per sintomo coincidono con quelli riportati nella v27.

Protocollo finale congelato: 80 documenti distinti (10 per ciascuna delle otto categorie), campionamento casuale stratificato seed 42, su riservato ordinato per ODINO, poi rimescolamento; nessuna selezione in base alle predizioni o ai sintomi. Le categorie sono utilizzate solo per campionamento, non sono riportate nel CSV gold. Campione bilanciato per categorie, non rappresentativo delle proporzioni naturali del corpus; i valori micro sono riferiti a questo campione, non stime ponderate sull'intero corpus. La partizione è già stata usata per il test di classificazione, ma non per lo sviluppo delle regole IE. L'indipendenza dichiarata riguarda la valutazione IE rispetto alla sua fase di sviluppo.

Stesso script `information_extraction.py`, nuove modalità senza modifiche a regex o funzione estrai: `prepara_test` salva solo `dati/elaborati/annotazioni_ie_finale.csv` e `manifest_ie_finale.json` (hash dataset, script, selezione, seed). Nessuna estrazione in preparazione; campione non sovrascritto. L'annotatore unico compila autonomamente i quattro campi dalla descrizione, non da note AI o risultati automatici; annotato SI soltanto dopo revisione. Campo amministrativo annotato direttamente dal testo secondo definizione, non con semplice ricerca della parola richiamo. `valuta_test` verifica manifest, identità dei testi/ID, schema, completezza, codici e formati canonici prima dell'estrazione degli 80 testi. Salva metriche per campo e per sintomo e manifest/gold hash aggregato in `risultati/estrazione/`, errori e predizioni individuali solo in `dati/elaborati/`. Le restanti 3.549 descrizioni riservate non sono elaborate in questa modalità. Nessun aggiornamento delle regole o correzione del gold in funzione del test; conservare la prima valutazione. Non pubblicare campioni, testi, predizioni individuali o manifest locale.

Verifica tecnica in ambiente di prova: confronto AST delle regole, funzione estrai, test sintetici e main pilota identici alla v2; preparazione dei 80 testi sul corpus reale in cartella temporanea, nessuna predizione, ripetizione senza sovrascrittura, rifiuto del gold incompleto, hash invariato. Esecuzione della modalità valutazione completa verificata su corpus sintetico di struttura equivalente, con risultato atteso 320 TP/0 FP/0 FN, che NON costituisce risultato sperimentale reale. Il campione reale temporaneo non è incluso nel pacchetto. Nessuna valutazione finale reale eseguita; modalità nuove da verificare sul PC. Nessun commit/push eseguito.


## Versione 29 — valutazione finale IE confermata localmente (15 dicembre 2026)

Il protocollo inizialmente prevedeva annotazione esclusivamente umana; in pratica, dopo una compilazione parziale autonoma, una seconda chat AI ha assistito la compilazione, senza che le fossero fornite le espressioni regolari o le predizioni dell'estrattore. L'utente ha confermato la revisione di tutte le 80 righe prima della valutazione. Non si tratta pertanto di un gold esclusivamente umano, né è disponibile una misura di accordo inter-annotatore. Quattro soglie numeriche sono state normalizzate prima del test nel formato puntuale ammesso dal codice, preservando la disuguaglianza nelle note: ODINO 11583001 (>50 mph), 11337333 (>272000 mi), 11544416 (<20000 mi), 11581312 (<30000 mi). Questa semplificazione perde l'informazione sulla disuguaglianza nel confronto automatico. Le 31 diciture DA DISCUTERE sono state rimosse su conferma dell'utente, lasciando le spiegazioni e i valori invariati. Nessuna modifica alle regole a seguito delle annotazioni finali.

Output locale del comando `python information_extraction.py valuta_test`: 80 testi riservati, SHA-256 dataset invariato, 60 discrepanze documento/campo; nessuna elaborazione delle restanti 3.549 descrizioni riservate.

| Campo | TP | FP | FN | Supporto | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Velocità | 11 | 0 | 2 | 13 | 1,0000 | 0,8462 | 0,9167 |
| Chilometraggio | 9 | 0 | 8 | 17 | 1,0000 | 0,5294 | 0,6923 |
| Sintomi | 30 | 7 | 45 | 75 | 0,8108 | 0,4000 | 0,5357 |
| Richiamo amministrativo | 6 | 1 | 9 | 15 | 0,8571 | 0,4000 | 0,5455 |
| Micro | 56 | 8 | 64 | 120 | 0,8750 | 0,4667 | 0,6087 |

La precision micro indica che 56 dei 64 valori estratti coincidono con il riferimento; il recall indica che 56 dei 120 valori di riferimento vengono recuperati. Il divario rispetto al pilota (precision 0,9848, recall 0,9420, F1 0,9630) è rispettivamente di -10,98, -47,53 e -35,43 punti percentuali, sulla base dei valori arrotondati. Il pilota è stato utilizzato per affinare le regole e non è un test indipendente; le composizioni dei campioni e la procedura di annotazione possono contribuire alle differenze. L'estrattore risulta più preciso che esaustivo. I sintomi contribuiscono a 45/64 FN (70,31%); velocità e chilometraggio non presentano FP nel campione, ma il supporto è ridotto. Le cause linguistiche specifiche delle discrepanze sono da verificare nei file individuali, non inferibili dalle sole metriche aggregate. I 60 errori per documento/campo non equivalgono a 60 documenti errati. Le metriche descrivono il campione bilanciato per categoria e non sono stime della popolazione naturale; il riferimento è assistito da AI, soggetto a errori interpretativi. La valutazione è indipendente dallo sviluppo delle regole IE, non dalla precedente classificazione della partizione. Non modificare le regole o il gold in funzione del test e non confrontare direttamente Micro F1 IE e Macro F1 di classificazione, poiché misurano compiti differenti.

File da acquisire per l’analisi conclusiva: `dati/elaborati/errori_ie_finale.csv` e `risultati/estrazione/metriche_ie_finale_per_sintomo.csv`. Le metriche aggregate sono confermate dal terminale dell’utente; questi file individuali e per sintomo non sono ancora stati ispezionati. Nessun nuovo addestramento o aggiornamento dell’estrattore; nessun commit/push del Task 2 confermato.


## Versione 30 — analisi conclusiva IE e grafici

### Analisi conclusiva degli errori (test finale)

I due CSV locali sono stati verificati con il gold congelato: 60 righe documento/campo con discrepanze, riferite a 53 documenti distinti su 80 (27 senza discrepanze rispetto ai quattro campi). Il conteggio delle righe è 2 velocità, 8 chilometraggio, 40 sintomi e 10 richiamo amministrativo; non equivale al numero dei valori FP/FN. Le metriche per sintomo sommano a 30 TP, 7 FP e 45 FN, coerenti con il riepilogo finale.

| Sintomo | TP | FP | FN | Supporto | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| PERDITA_POTENZA | 0 | 1 | 6 | 6 | 0,0000 | 0,0000 | 0,0000 |
| SPEGNIMENTO | 2 | 0 | 0 | 2 | 1,0000 | 1,0000 | 1,0000 |
| VIBRAZIONE | 6 | 3 | 0 | 6 | 0,6667 | 1,0000 | 0,8000 |
| RUMORE | 7 | 0 | 2 | 9 | 1,0000 | 0,7778 | 0,8750 |
| FUMO | 2 | 0 | 0 | 2 | 1,0000 | 1,0000 | 1,0000 |
| SPIA | 6 | 0 | 5 | 11 | 1,0000 | 0,5455 | 0,7059 |
| FRENATA_ANOMALA | 0 | 1 | 3 | 3 | 0,0000 | 0,0000 | 0,0000 |
| INSTABILITA_VEICOLO | 5 | 0 | 8 | 13 | 1,0000 | 0,3846 | 0,5556 |
| MALFUNZIONAMENTO_ELETTRICO | 0 | 1 | 11 | 11 | 0,0000 | 0,0000 | 0,0000 |
| ATTIVAZIONE_INVOLONTARIA | 0 | 0 | 3 | 3 | n.d. | 0,0000 | 0,0000 |
| ODORE_ANOMALO | 0 | 0 | 2 | 2 | n.d. | 0,0000 | 0,0000 |
| PERDITA_LIQUIDI | 1 | 1 | 2 | 3 | 0,5000 | 0,3333 | 0,4000 |
| CAMBIO_MARCIA_ANOMALO | 1 | 0 | 3 | 4 | 1,0000 | 0,2500 | 0,4000 |

La precision non è definita quando non vi sono predizioni positive. Fumo e spegnimento hanno F1 pari a 1 ma solo due occorrenze ciascuno. Cinque codici hanno F1 nullo; i falsi negativi per malfunzionamento elettrico (11), instabilità (8) e perdita di potenza (6) rappresentano 25/45 FN dei sintomi (55,56%).

L'esame dei testi e delle regex congelate evidenzia diverse cause: (i) velocità con unità sottintesa nel secondo intervallo e variante “miles an hour” non prevista; (ii) chilometraggio con numero in parole, errore ortografico “milage”, indicazione al momento del guasto o contesto di possesso troppo distante; (iii) sintomi espressi con formulazioni non coperte, come mancata accelerazione, quadro digitale spento, anomalie radio e telecamera, pedale spugnoso e odore di bruciato; (iv) mancati richiami amministrativi con ricambi in arretrato, appuntamenti cancellati o rimedio non disponibile; (v) differenze di perimetro semantico fra gold e regole. Tre FP di vibrazione derivano dal riconoscimento di “death wobble”, annotato nel gold come sola instabilità quando non si descrive separatamente il tremolio. Un FP di perdita liquidi deriva dal consumo d'olio senza perdita esplicita, incluso nelle regole ma non nel riferimento; un FP amministrativo riguarda una riparazione rifiutata per esclusione del veicolo dal richiamo. Quest'ultimo caso rivela una tensione fra la guida, che contempla l'esclusione contestata, e alcune annotazioni finali più restrittive. Il riferimento rimane invariato: si tratta di analisi post-test, non di correzione delle metriche. Le formulazioni citate sono frammenti minimali e non vengono pubblicati testi integrali o identificativi.

Le regole sono efficaci per riconoscere valori espliciti in formati previsti, ma non generalizzano bene alle parafrasi e ai contesti impliciti. Il risultato finale micro F1 0,6087 è la misura da riportare, non il valore del pilota 0,9630. In futuro si potrebbero ampliare le varianti linguistiche e definire in modo più rigoroso la distinzione tra sintomi correlati; ogni nuova versione richiederebbe una nuova valutazione su un campione indipendente, non un nuovo tuning su questi 80 testi.

Figure riproducibili: `risultati/grafici/ie_metriche_finali.png`, `ie_f1_per_sintomo.png`, `ie_confronto_pilota_test.png`, `ie_errori_per_campo.png`. Il comando `python grafici_risultati.py --ie` legge solo i tre CSV aggregati delle metriche e non modifica l'estrattore, il gold, il manifest, il dataset o le predizioni. Generazione verificata in ambiente di prova con CSV per sintomo fornito dall'utente e tabelle aggregate ricostruite dai risultati locali confermati; produzione sul PC da confermare.

Nessun commit o push Task 2 confermato.

## Versione 31 — analisi congiunta e preparazione del commit finale

L'utente ha confermato la generazione locale dei quattro grafici IE. Il progetto sperimentale è concluso; si aggiunge una sola analisi descrittiva per collegare i due task, senza nuovi esperimenti predittivi. Il modulo `grafici_risultati.py` conserva le modalità precedenti e aggiunge `--congiunta`: usa soltanto ID/categoria/partizione del corpus comune, ID/categoria/sintomi da `ie_estrazioni_sviluppo.csv` e `copertura_ie_sviluppo.csv`; non riesegue modelli o estrazioni. Verifica corrispondenza uno-a-uno con i 13.974 documenti di sviluppo, le otto categorie, i codici del template congelato e i conteggi di copertura. Per ogni categoria registrata COMPDESC e sintomo, conta i documenti in cui è stato riconosciuto almeno una volta e divide per tutti i documenti della categoria, anche senza sintomi. Le categorie sono quelle di riferimento, non quelle predette: non è una valutazione end-to-end. Le percentuali non misurano la prevalenza dei guasti, possono risentire dei filtri e della diversa sensibilità delle regole e non devono sommare a 100% (multi-label).

Output aggregati: `risultati/estrazione/sintomi_per_categoria_conteggi.csv`, `sintomi_per_categoria_percentuali.csv` (otto righe, tredici sintomi e denominatori), `risultati/grafici/ie_sintomi_per_categoria.png`. Test di esecuzione, conteggio univoco per documento, rendering e invarianza SHA-256 degli input riusciti su dati sintetici con numerosità e schema del corpus. Non è disponibile qui il CSV reale delle estrazioni di sviluppo: i valori della heatmap devono essere generati e verificati sul PC dell'utente prima di essere interpretati. Nessun valore empirico congiunto è stato inventato o aggiunto alla relazione. Nessuna modifica al dataset, alle regole IE, al gold, ai manifest, al classificatore o alle metriche.

README consolidato, eliminando istruzioni di migrazione non più attuali (lo storico rimane in questo documento). Pulizia proposta: archiviare fuori dal repository i soli log provvisori `risultati_ie.txt` e `verifica_ie_pilota.txt` se presenti; mantenere in locale originali, corpus, annotazioni, manifest, estrazioni ed errori individuali per la riproducibilità. Conservare risultati aggregati e grafici; escludere dati, modelli, ambiente virtuale e credenziali. Verificare termini lessicali e documenti prima della pubblicazione. Commit e push finali non ancora confermati; non modificare l'estrattore congelato.

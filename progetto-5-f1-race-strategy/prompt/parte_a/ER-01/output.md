# **Schema Entità-Relazione – Formula 1 Performance Analytics**

**Obiettivo del progetto:** progettare un database per analizzare le prestazioni dei piloti e delle scuderie di Formula 1 nel corso delle diverse stagioni, realizzando dashboard interattive con statistiche, classifiche e confronti.

Propongo uno schema E-R semplice, composto da **5 entità**, che consente di analizzare i risultati delle gare, l'evoluzione delle prestazioni e i cambiamenti di scuderia dei piloti.

## **1. Entità e attributi**

Gli identificativi sono contrassegnati con **PK** (Primary Key).

| Entità          | Attributi                                                                         | Identificativo     |
| --------------- | --------------------------------------------------------------------------------- | ------------------ |
| **PILOTA**      | id_pilota, nome, cognome, nazionalità, data_nascita                               | id_pilota          |
| **SCUDERIA**    | id_scuderia, nome, nazionalità                                                    | id_scuderia        |
| **STAGIONE**    | anno                                                                              | anno               |
| **GRAN_PREMIO** | id_gp, nome, circuito, data, round                                                | id_gp              |
| **RISULTATO**   | id_gp, id_pilota, posizione_partenza, posizione_arrivo, punti, stato, giro_veloce | (id_gp, id_pilota) |

L'entità **RISULTATO** è centrale: registra la prestazione di un pilota in un determinato Gran Premio e la scuderia con cui ha gareggiato.

La posizione di arrivo può essere nulla in caso di ritiro o mancata classificazione. L'attributo `stato` permette di distinguere i piloti classificati, ritirati o squalificati.

## **2. Rappresentazione grafica dello schema E-R**

Diagramma E-R – Notazione Crow's Foot

\#chatgpt-mermaid-\_r_2qs\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_2qs\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_2qs\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_2qs\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_2qs\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_2qs\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_2qs\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_2qs\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_2qs\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_2qs\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_2qs\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_2qs\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_2qs\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_2qs\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_2qs\_ p{margin:0;}#chatgpt-mermaid-\_r_2qs\_ .entityBox{fill:rgb(19, 33, 54);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_2qs\_ .relationshipLabelBox{fill:rgb(48, 48, 48);opacity:0.7;background-color:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_2qs\_ .relationshipLabelBox rect{opacity:0.5;}#chatgpt-mermaid-\_r_2qs\_ .labelBkg{background-color:rgba(48, 48, 48, 0.5);}#chatgpt-mermaid-\_r_2qs\_ .edgeLabel{background-color:rgb(14, 14, 14);}#chatgpt-mermaid-\_r_2qs\_ .edgeLabel .label rect{fill:rgb(14, 14, 14);}#chatgpt-mermaid-\_r_2qs\_ .edgeLabel .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_2qs\_ .edgeLabel .label{fill:rgb(31, 78, 148);font-size:14px;}#chatgpt-mermaid-\_r_2qs\_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_2qs\_ .edge-pattern-dashed{stroke-dasharray:8,8;}#chatgpt-mermaid-\_r_2qs\_ .node rect,#chatgpt-mermaid-\_r_2qs\_ .node circle,#chatgpt-mermaid-\_r_2qs\_ .node ellipse,#chatgpt-mermaid-\_r_2qs\_ .node polygon{fill:rgb(19, 33, 54);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-\_r_2qs\_ .relationshipLine{stroke:rgb(175, 175, 175);stroke-width:1px;fill:none;}#chatgpt-mermaid-\_r_2qs\_ .marker{fill:none!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_2qs\_ [data-look=neo].labelBkg{background-color:rgba(48, 48, 48, 0.5);}#chatgpt-mermaid-\_r_2qs\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_2qs\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_2qs\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_2qs\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_2qs\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_2qs\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_2qs\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_2qs\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_2qs\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_2qs\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_2qs\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_2qs\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_2qs\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_2qs\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_2qs\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_2qs\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_2qs\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_2qs\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}STAGIONEintannoPKGRAN_PREMIOintid_gpPKstringnomestringcircuitodatedataintroundintannoFKRISULTATOintid_gpPK,FKintid_pilotaPK,FKintid_scuderiaFKintposizione_partenzaintposizione_arrivofloatpuntistringstatobooleangiro_velocePILOTAintid_pilotaPKstringnomestringcognomestringnazionalitadatedata_nascitaSCUDERIAintid_scuderiaPKstringnomestringnazionalitacomprendecontieneottienerappresentata_in

PK = chiave primaria; FK = chiave esterna. Il risultato è identificato dalla coppia (id_gp, id_pilota).

## **3. Relazioni e cardinalità**

| Relazione               | Cardinalità | Significato                                                                                  |
| ----------------------- | ----------- | -------------------------------------------------------------------------------------------- |
| STAGIONE – GRAN_PREMIO  | 1:N         | Una stagione comprende più Gran Premi; ogni GP appartiene a una sola stagione.               |
| GRAN_PREMIO – RISULTATO | 1:N         | Un GP contiene più risultati; ogni risultato riguarda un solo GP.                            |
| PILOTA – RISULTATO      | 1:N         | Un pilota può ottenere più risultati; ogni risultato appartiene a un pilota.                 |
| SCUDERIA – RISULTATO    | 1:N         | Una scuderia può essere associata a più risultati; ogni risultato appartiene a una scuderia. |

La cardinalità esatta utilizzata nel diagramma è **(0,N)** dal lato di stagione, pilota, scuderia e Gran Premio verso i risultati collegati, e **(1,1)** dal lato dell'entità dipendente verso quella principale.

Un aspetto importante è che **non associamo direttamente ogni pilota a una sola scuderia**. Questo permette di gestire correttamente i trasferimenti tra squadre, anche durante una stessa stagione.

## **4. Dashboard realizzabili**

**Dashboard piloti**

Punti accumulati, vittorie, podi, posizione media di partenza e arrivo, andamento dei risultati nel corso della stagione.

**Dashboard scuderie**

Classifica costruttori, somma dei punti dei piloti, confronto tra compagni di squadra e andamento delle prestazioni.

**Dashboard Gran Premi**

Classifiche delle singole gare, posizioni guadagnate o perse, distribuzione dei punti e frequenza dei ritiri.

**Dashboard storica**

Confronto delle prestazioni tra stagioni, evoluzione dei punti e confronto della competitività di piloti e scuderie.

## **5. Scelte progettuali**

Questo schema è volutamente essenziale, ma sufficientemente strutturato per un progetto universitario di Data Science.

Per la sua realizzazione suggerisco:

- **Database:** SQLite, con cinque tabelle corrispondenti alle entità.
- **Analisi dei dati:** Python, Pandas e Matplotlib/Seaborn.
- **Dashboard:** Streamlit con grafici interattivi realizzati tramite Plotly.

Gli indicatori aggregati, come vittorie, podi e punti totali, non sono memorizzati come attributi dei piloti o delle scuderie: vengono calcolati a partire dai risultati delle gare, evitando ridondanze e incoerenze.

**Possibile estensione futura:** aggiungere un'entità `TEMPO_SUL_GIRO` per analizzare le prestazioni giro per giro, la regolarità dei piloti e l'evoluzione dei tempi durante una gara. Non è necessaria nella prima versione.

Lo schema costituisce quindi una buona base per passare alla progettazione logica del database e alla successiva realizzazione delle dashboard.
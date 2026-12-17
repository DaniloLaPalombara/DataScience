# Progetto 5 — Parte B: simulazione di strategie di gara

*Bozza progressiva della relazione accademica, stato SIM-01 (17/12/2026).*

## Obiettivo e metodologia

Il secondo caso d'uso studia la generazione di un software con interfaccia
grafica mediante Prompt Engineering. La consegna richiede input, output e
valutazione iterativa delle prestazioni del modello generativo. È stato scelto
Streamlit per coerenza con la Parte A, ma con applicazione autonoma. Il percorso
prende riferimento dalla Parte 17 (slide 43, 52, 91–97, 101, 103–107) e dal
caso della calcolatrice presentato nella Lezione 8 (slide 24–36).

Nel primo esperimento si è utilizzata una richiesta diretta senza esempi
input-output (zero-shot), specificando le funzionalità essenziali, senza
imporre una formula matematica. La risposta disponibile è uno ZIP con codice,
istruzioni e sei test. Il modello utilizzato, secondo la conferma della Persona B, è GPT-6.2 Sol con livello di ragionamento medio.

## Modello generato e risultati

Il software confronta strategie della stessa vettura teorica mediante un
passo base, un offset per mescola e un incremento lineare del tempo in
funzione dei giri percorsi dal set. A ogni sosta si azzera l'età
dello pneumatico e si aggiunge una penalità temporale costante. Indicando con n
la lunghezza di uno stint, b il passo base, o l'offset e d il degrado,
il tempo in pista dello stint è n(b+o)+d*n(n-1)/2. Il tempo dei pit stop
si aggiunge separatamente. La formula chiusa è stata utilizzata come
oracolo indipendente, mentre il codice generato procede giro per giro.

Nello scenario interamente sintetico predefinito da 57 giri, la strategia
A (Medium 28 giri, Hard 29) totalizza 5203,390 s, mentre la B
(Soft, Medium e Hard per 19 giri ciascuna) totalizza 5207,345 s; A risulta
più rapida di 3,955 s. B è invece più veloce in pista di 18,045 s, ma paga
la sosta aggiuntiva di 22 s. Impostando a zero la perdita ai box, B
diventa la strategia più rapida. Sono risultati del modello ipotetico, non
tempi reali né previsioni sportive.

![Grafico prodotto dalla prima versione del simulatore. Le X indicano i pit stop.](risultati/parte_b/SIM-01/grafico_default.png)

## Valutazione del primo prompt

I sei test forniti dal modello e undici metodi di test indipendenti,
incluso un confronto su trecento scenari sintetici con formula chiusa,
sono passati. La rubrica preliminare C1–C10 ha attribuito otto esiti
soddisfacenti e due parziali relativi a usabilità e integrazione.
È stata riprodotta una modifica non segnalata della strategia al cambio
del numero di giri; è stato inoltre constatato il conflitto tra i
vincoli Pandas della prima e della seconda parte. I dati elaborati dalla
Parte A non sono stati richiesti nel primo prompt, pertanto la loro
integrazione sarà un raffinamento successivo, non un errore di SIM-01.

La validazione è relativa alle equazioni e alle condizioni del modello,
non alla capacità di riprodurre le corse reali. Il collaudo della GUI è
stato svolto con AppTest; non è stata verificata graficamente la pagina
completa in un browser. Le fonti, i prompt e i test sono richiamati nella
documentazione e nel registro degli esperimenti.

## Iterazioni successive

Da completare a seguito di SIM-02 e dei test effettivamente eseguiti.


## Secondo esperimento: contesto e raffinamento mediante feedback

SIM-02 ha fornito al modello il CSV delle gare 2024 assente dal primo
prompt, insieme all'osservazione concreta del reset delle soste e a
vincoli per conservare la logica matematica. La tecnica combina
contestualizzazione, specificità delle istruzioni e feedback correttivo
(slide 92, 95, 101, 103–107 della Parte 17). Non sono stati ancora
forniti esempi input-output (few-shot).

Il modulo gare.py legge e valida il CSV; l'interfaccia seleziona un GP
oppure uno scenario personalizzato. Il CSV effettivamente ricevuto è
identico alla fonte elaborata dalla Parte A. Il campo laps è l'unico
input quantitativo storico; il passo, il degrado, gli offset e la perdita
ai box rimangono ipotetici. Mediante chiavi stabili dei widget e copie
salvate nello stato di sessione, la nuova versione preserva le impostazioni
anche durante le variazioni di distanza o selezione di un GP. La
validazione separata segnala configurazioni incompatibili e sospende
il calcolo senza modificare le scelte.

Il modello matematico è identico byte per byte e sono identici anche i
risultati, le tabelle e il grafico del caso predefinito. I 17 test del
modello e i 14 metodi indipendenti (incluse 300 combinazioni numeriche
sintetiche e la selezione di tutti i 24 GP) hanno avuto esito positivo.
Una strategia A configurata con tre soste ai giri 10, 25 e 50 mantiene
i valori passando da 57 a 58 giri; selezionando Belgium (44 giri),
la terza sosta viene segnalata come incompatibile e non si producono
risultati, mentre passando ad Australia (58 giri) il confronto riprende
senza perdita delle impostazioni. La differenza fra 9 S e 1 P (SIM-02)
e 8 S e 2 P (SIM-01) riguarda il miglioramento di usabilità funzionale;
non rappresenta un aumento misurato dell'accuratezza del LLM.
La resa visiva completa in browser non è stata verificata per un
limite dell'ambiente; l'app è stata testata tramite AppTest e il server
ha risposto all'health check.

Il CSV esportato non registra ancora scenario di origine e parametri
completi, quindi la riproducibilità stand-alone dell'export è parziale.
Resta da integrare definitivamente il simulatore nella cartella Parte B
del repository. I valori teorici non validano empiricamente la strategia
e non sostituiscono i tempi reali di gara. La Persona B ha confermato l'utilizzo di GPT-6.2 Sol con ragionamento medio anche per SIM-02 e l'invio integrale del prompt concordato.


## Terzo esperimento: esempi numerici e riproducibilità

Il prompt SIM-03 ha aggiunto due esempi input-output (few-shot, Parte 17,
slide 97 e 105), indicando esplicitamente le sequenze di tempi attese
per verificare sia il degrado senza soste sia l'azzeramento dell'età
nel cambio pneumatici. L'esempio Soft di tre giri produce 89,5, 89,6
e 89,7 s, per un totale di 268,800 s. L'esempio Soft–Hard di quattro
giri con sosta dopo il secondo produce 89,5, 89,6, 90,5 e 90,535 s
in pista, quindi 360,135 s a cui si aggiungono 22 s ai box:
382,135 s complessivi. Entrambi sono esempi sintetici, non dati reali.
Il prompt effettivo e i file originali generati sono conservati. La
Persona B ha confermato l'utilizzo di GPT-6.2 Sol con ragionamento medio
e l'invio integrale del prompt concordato, senza modifiche.

La risposta ha conservato il modello matematico byte per byte e ha
introdotto un modulo esportazione.py, che aggiunge 15 colonne al CSV
di dettaglio (24 colonne totali), riportando scenario, origine e fonte
dei giri, parametri del modello e configurazioni degli stint. Gli input
sono sufficienti per ricostruire il risultato senza fare inferenze
dai tempi. Il modulo gare.py preferisce la fonte della Parte A in
sola lettura, mantenendo un fallback locale. Il solo dato quantitativo
storico rimane il numero di giri. La prova d'integrazione su una copia
locale del progetto ha confermato che 531 file originali non-B non
sono stati modificati.

Sono passati 27 test generati e 17 metodi di test indipendenti, più
una prova separata di integrazione locale. Il controllo indipendente
dell'export ha ricalcolato tutti i giri dai soli input contenuti nei
CSV, tenendo conto dell'arrotondamento degli output al millisecondo.
Il caso di regressione predefinito ha mantenuto i risultati precedenti.
Nel perimetro dei criteri funzionali verificati, gli esiti soddisfacenti
sono 8, 9 e 10, rispettivamente per SIM-01, SIM-02 e SIM-03; gli esiti
parziali sono 2, 1 e 0. Le iterazioni hanno risolto problemi distinti
senza incrementare la complessità delle equazioni.

| Versione | Tecnica principale | Test generati superati | Metodi indipendenti superati | Criteri S/P |
|---|---|---:|---:|---|
| SIM-01 | Zero-shot | 6 | 11 | 8/2 |
| SIM-02 | Contesto e feedback | 17 | 14 | 9/1 |
| SIM-03 | Few-shot e feedback | 27 | 17 (+ 1 integrazione) | 10/0 |

L'aumento del numero di test non prova un aumento causale
dell'accuratezza del LLM: le tre versioni sono sequenziali e differiscono
per più richieste. Il contributo del Prompt Engineering è documentato
mediante gli input effettivi/concordati, gli output, le modifiche
osservate, i criteri costanti e i collaudi. I risultati non rappresentano
previsioni professionali di gara e non sono validati empiricamente.
Il progetto non richiede un ulteriore raffinamento del modello.
Rimangono la verifica visiva e l'esecuzione sul PC dell'utente,
l'integrazione Git effettiva e l'unificazione finale della tesina con
la Parte A.

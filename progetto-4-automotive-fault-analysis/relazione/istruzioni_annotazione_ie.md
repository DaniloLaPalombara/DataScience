# Guida aggiornata — Information Extraction v2

Annotare da testo, senza consultare le estrazioni. Non dedurre sintomi da COMPDESC o dalla causa presunta. Il pilota è assistito e verificato, il campione finale sarà indipendente. Mantenere ODINO e testo invariati. Separatore CSV `;`, UTF-8 BOM. Valori multipli separati da ` | `; campi assenti vuoti, richiamo SI/NO obbligatorio. Impostare `annotato=SI` dopo tutti e quattro i campi. Non pubblicare annotazioni o testi su Git.

- velocita_gold: valori espliciti con unità (mph, km/h); intervalli 45-55 mph, 65+ mph come ancora 65 mph; non inferire da numeri senza unità.
- chilometraggio_gold: distanza cumulativa, non singolo viaggio, garanzia, autonomia, consumo o intervalli di manutenzione. Canonico `42000 mi`, `78000 unita_ignota`, `12000 km`. Espandere k, rimuovere virgole migliaia, mantenere decimali e intervalli. Contesto sufficiente per valore implicito; annotare dubbi.
- sintomi_gold: codici distinti; escludere negazioni esplicite, attività volontarie o normali. Ipotesi non negate esplicitamente riferite al veicolo sono menzioni, non fatti accertati; annotare il contesto nelle note. Non attribuire cause non dichiarate. Un testo può avere più sintomi.

| Codice | Definizione |
|---|---|
| PERDITA_POTENZA | Potenza propulsiva ridotta, risposta acceleratore insufficiente |
| SPEGNIMENTO | Spegnimento involontario del veicolo/motore, non di una modalità |
| VIBRAZIONE | Tremolio o scuotimento ripetuto |
| RUMORE | Rumore anomalo |
| FUMO | Fumo del veicolo, non odore senza fumo |
| SPIA | Spia accesa o avviso di avaria non negato, anche display |
| FRENATA_ANOMALA | Frenata insufficiente, inattesa o rigenerativa anomala |
| INSTABILITA_VEICOLO | Traiettoria o assetto anomali, sbandamenti e sobbalzi verticali |
| MALFUNZIONAMENTO_ELETTRICO | Malfunzionamento elettrico/elettronico o ADAS, non ogni spia o guasto generico; non implica causa elettrica |
| ATTIVAZIONE_INVOLONTARIA | Attivazione non richiesta di un sistema, es. senza impatto |
| ODORE_ANOMALO | Odore anomalo di carburante, bruciato ecc. |
| PERDITA_LIQUIDI | Perdita o consumo anomalo di liquidi; rabbocchi ripetuti, senza dedurre necessariamente una perdita esterna |
| CAMBIO_MARCIA_ANOMALO | Cambiata brusca, mancato innesto, slittamento |

- richiamo_amministrativo_gold: SI in presenza di difficoltà organizzativa (ritardo, ricambi indisponibili, mancata comunicazione, rifiuto, mancata registrazione o esclusione contestata); NO se richiamo semplicemente menzionato o assente. Il campo del pilota deriva dalla parola richiamo nelle note, dichiararlo; il finale deve essere annotato direttamente dal testo secondo questa definizione. SI può coesistere con sintomi.

Valutazione: confronto esatto di insiemi per documento/campo; TP intersezione, FP solo automatico, FN solo gold. Richiamo SI positivo, NO assenza. Denominatori nulli non definiti. Prima del test finale fissare regole e guida, non usare predizioni per correggere il gold. Il pilota non è il test finale.


## Campione finale — annotazione indipendente

Usare `annotazioni_ie_finale.csv` generato con `python information_extraction.py prepara_test`. Non consultare predizioni, non chiedere precompilazioni AI e non modificare ODINO/testo. Per ogni riga compilare i quattro campi secondo le definizioni sopra, anche quando nessun valore è presente. Richiamo amministrativo: SI soltanto per effettiva difficoltà di gestione dichiarata, NO altrimenti; non basta la parola recall. Valori numerici senza separatori delle migliaia, con punto decimale se necessario; unità `mph`, `km/h`, `mi`, `km`, `unita_ignota` secondo il campo. Separare valori multipli con ` | `. Non aggiungere nuovi codici o cambiare le definizioni durante il test. Le negazioni esplicite escludono il relativo sintomo. Eventuali ipotesi e dubbi vanno registrati nelle note, senza dedurre guasti non descritti. Segnare SI in annotato solo dopo aver verificato tutti i campi. Salvare come CSV delimitato da punto e virgola, UTF-8 con BOM, mantenendo testi originali (non alterare le virgolette o i ritorni a capo). Conservare il manifest e non modificare lo script dopo la preparazione. Solo dopo l'annotazione completa eseguire `valuta_test`; non correggere il riferimento guardando gli errori automatici. 

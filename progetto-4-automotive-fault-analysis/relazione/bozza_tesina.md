# Automotive Fault Analysis

## 1. Introduzione e obiettivi

Il progetto si propone di analizzare le segnalazioni di sicurezza relative ai veicoli raccolte dalla National Highway Traffic Safety Administration (NHTSA) nel periodo 2020–2024. L'obiettivo è svolgere due task di Natural Language Processing sullo stesso corpus preprocessato: la classificazione multiclasse single-label delle descrizioni e l'estrazione di informazioni rilevanti dal loro contenuto. La categoria registrata nel dataset costituisce il riferimento per la classificazione, non una diagnosi tecnica verificata. Particolare attenzione è rivolta alla presenza di riferimenti espliciti ai componenti, affinché il classificatore non si limiti a riconoscere il nome della categoria.

## 2. Dataset e analisi preliminare

La fonte dei dati è l'archivio NHTSA Consumer Complaints, accompagnato dal dizionario CMPL.txt (versione 30 aprile 2026). Lo snapshot analizzato contiene 418.884 record, 51 campi delimitati da tabulazioni e 291.999 identificativi ODINO distinti. La variabile CDESCR contiene la descrizione testuale, mentre COMPDESC identifica il componente associato alla segnalazione. Il periodo è determinato dalla data di ricezione LDATE, non dall'anno del modello del veicolo. La verifica della struttura non ha rilevato righe con un numero errato di campi, descrizioni vuote o CMPLID duplicati; due record presentano COMPDESC vuoto.

L'identificativo ODINO può ripetersi per componenti diversi. Prima della selezione delle categorie di interesse è stata quindi condotta un'analisi dei valori distinti di COMPDESC per ciascun ODINO: 88.185 identificativi presentano più valori distinti. Una simulazione dei filtri strutturali (un solo valore di categoria, tipo prodotto V, otto categorie esatte selezionate) restituisce 123.670 segnalazioni candidate. Tale insieme non costituisce ancora il corpus finale: devono essere definiti e applicati i filtri testuali, verificati i duplicati e analizzato il loro impatto sulle classi.

Fonte: https://static.nhtsa.gov/odi/ffdd/cmpl/CMPL.txt

*Bozza iniziale, da aggiornare dopo la definizione del preprocessing. Nessun risultato predittivo ancora disponibile.*

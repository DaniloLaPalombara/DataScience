# Fonte dei dati

## Dataset originale

- Nome: F1DB - Open Source Formula 1 Database.
- Repository: https://github.com/f1db/f1db
- Download: https://github.com/f1db/f1db/releases
- Licenza dei dati: Creative Commons Attribution 4.0.
- Licenza: https://creativecommons.org/licenses/by/4.0/
- Archivio originale: f1db-csv.zip.
- Data di acquisizione: 06/12/2026.
- Versione della release: non ancora identificata.
- Dimensione: 4517704 byte.
- Numero di CSV originali: 47.

## SHA-256 dell'archivio

f859964cb068a204944d6643096a8f6317c8c58b79c6a1df843d0891dc19d4ff

## Elaborazione effettuata

I dati originali sono stati filtrati per la stagione 2024.

Sono stati selezionati gli attributi necessari alla
progettazione dello schema E-R e delle dashboard.

I risultati dei Gran Premi e delle Sprint sono stati
unificati, introducendo l'attributo sessionType.

I valori mancanti originali sono stati conservati.
Durante le aggregazioni, i punti mancanti sono
interpretati come zero.

## Dataset elaborato

- 24 piloti.
- 10 scuderie.
- 24 Gran Premi.
- 6 Sprint.
- 479 risultati GP.
- 120 risultati Sprint.
- 599 risultati complessivi.

## Riproduzione

Scaricare ed estrarre l'archivio originale nella
cartella dati/originali.

Eseguire dalla directory principale del progetto:

python parte_a_dashboard/verifica_dati.py

I file elaborati vengono salvati in dati/elaborati.

## Attribuzione

Dati derivati da F1DB, distribuiti secondo la
licenza Creative Commons Attribution 4.0.

Le operazioni di selezione, filtraggio e trasformazione
sono state effettuate nell'ambito del Progetto 5
del corso di Data Science.

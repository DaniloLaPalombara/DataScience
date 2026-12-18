# Riferimenti numerici verificati – DASH-IMG

Calcoli sui CSV in `dati/elaborati/` contenuti nello ZIP del progetto ricevuto; somma dei soli punti presenti; conteggio di vittorie/podi per posizione numerica e di fastestLap=true. I totali non imputano i campi mancanti nei record. La somma sui valori presenti coincide numericamente con la somma previa imputazione a zero nei gruppi non vuoti, ma la semantica dei singoli record resta distinta.

Anagrafiche: 24 piloti, 10 scuderie, 24 gare. 599 record, chiave composta univoca; riferimenti alle tre anagrafiche validi.

## Max Verstappen

| Indicatore | GP | SPRINT | Totale |
|---|---:|---:|---:|
| Punti | 399 | 38 | 437 |
| Vittorie | 9 | 4 | 13 |
| Podi | 14 | 4 | 18 |
| Record RISULTATO | 24 | 6 | 30 |
| Giri più veloci | 3 | 0 | 3 |

## Red Bull

| Indicatore | GP | SPRINT | Totale |
|---|---:|---:|---:|
| Punti | 537 | 52 | 589 |
| Vittorie | 9 | 4 | 13 |
| Podi | 18 | 6 | 24 |
| Record RISULTATO | 48 | 12 | 60 |
| Giri più veloci | 4 | 0 | 4 |

## Stagione

| Indicatore | GP | SPRINT | Totale |
|---|---:|---:|---:|
| Punti | 2443 | 216 | 2659 |
| Vittorie | 24 | 6 | 30 |
| Podi | 72 | 18 | 90 |
| Record RISULTATO | 479 | 120 | 599 |
| Giri più veloci | 24 | 0 | 24 |

## Disponibilità e sessioni

- Valori points mancanti: 311 (51.9%).
- Valori points disponibili: 288 (48.1%).
- Sessioni distinte (raceId, sessionType): 30.
- Contributi Red Bull: Verstappen 437; Pérez 152.

## Monza

ID 1117; round 16; data 2024-09-01; circuito monza; giri 53; 20 record, 102 punti, nessuna Sprint.

| Posizione | Pilota (ID) | Punti | fastestLap |
|---|---|---:|---|
| 1 | charles-leclerc | 25 | false |
| 2 | oscar-piastri | 18 | false |
| 3 | lando-norris | 16 | true |
| 4 | carlos-sainz-jr | 12 | false |
| 5 | lewis-hamilton | 10 | false |
| 6 | max-verstappen | 8 | false |
| 7 | george-russell | 6 | false |
| 8 | sergio-perez | 4 | false |
| 9 | alexander-albon | 2 | false |
| 10 | kevin-magnussen | 1 | false |

## Record di esempio

| raceId | driverId | constructorId | sessionType | Posizione | Punti |
|---|---|---|---|---|---|
| 1102 | max-verstappen | red-bull | GP | 1 | 26 |
| 1106 | max-verstappen | red-bull | GP | 1 | 25 |
| 1106 | max-verstappen | red-bull | SPRINT | 1 | 8 |

## Identità CSV

- `piloti.csv`: SHA-256 `65e85a4a6bddc415cae682b213974ba6213061fde8b23f0d99f65448241e3fd3`.
- `scuderie.csv`: SHA-256 `8ed23bab9b0de6ecb84290b1a3f93817aab591dc29c672ba114ab6b16d6f217a`.
- `gare.csv`: SHA-256 `1ab4f6e07a731de9ad3c3aeea8c603644c21d9a4a206f225ca08d041f91676bf`.
- `risultati.csv`: SHA-256 `325c3f0e4fc275653c82c52944e3bbd55134485b2df7ae791837d9dbe1db7e84`.

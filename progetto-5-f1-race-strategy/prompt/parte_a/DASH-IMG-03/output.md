# DASH-IMG-03 — Output

Testo riportato nella chat di valutazione (formattazione Markdown normalizzata, non un export completo della chat):

Ho letto tutti e quattro i CSV e verificato la struttura dei dati, le chiavi e le statistiche da utilizzare nelle dashboard.

| Entità | Record |
| --- | --- |
| PILOTA | 24 |
| SCUDERIA | 10 |
| GARA | 24 |
| RISULTATO | 599 |

I risultati comprendono 479 record GP e 120 record SPRINT. Non sono presenti duplicati rispetto alla chiave primaria composta `raceId`, `driverId`, `sessionType`.

Ho rilevato anche 311 valori mancanti nel campo `points`: saranno mantenuti come mancanti, senza convertirli automaticamente in zero. I totali saranno calcolati sui valori disponibili.

**La verifica dei CSV è riuscita, ma la generazione grafica non ha rispettato completamente i requisiti.** La seconda immagine ha accorpato le dashboard e introdotto dati errati, tra cui una sessione SPRINT a Monza che non esiste nel dataset.

Questi sono i valori effettivamente verificati, da utilizzare come riferimento per controllare le immagini:

| Indicatore | GP | SPRINT | Totale |
| --- | --- | --- | --- |
| Punti Verstappen | 399 | 38 | 437 |
| Vittorie Verstappen | 9 | 4 | 13 |
| Podi Verstappen | 14 | 4 | 18 |
| Punti Red Bull | 537 | 52 | 589 |
| Vittorie Red Bull | 9 | 4 | 13 |
| Podi Red Bull | 18 | 6 | 24 |
| Risultati stagionali | 479 | 120 | 599 |
| Punti assegnati | 2.443 | 216 | 2.659 |

Per Monza ho verificato: identificativo `1117`, round 16, data 01/09/2024, 53 giri, vincitore Charles Leclerc e `fastestLap = true` per Lando Norris. Nessuna sessione SPRINT.

Non considero quindi completata correttamente la consegna delle quattro immagini distinte.

## Immagini

- [01_pilota.webp](01_pilota.webp)
- [02_collage.webp](02_collage.webp)

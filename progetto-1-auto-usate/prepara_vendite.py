import csv
from io import TextIOWrapper
from pathlib import Path
from zipfile import ZipFile

# Leggiamo lo ZIP originale e scriviamo il risultato in un file distinto.
cartella_dati = Path(__file__).resolve().parent / "dati"
percorso_zip = cartella_dati / "archive.zip"
percorso_output = cartella_dati / "vendite_filtrate.csv"

# Contiamo separatamente i record letti, i due motivi di esclusione e i record scritti.
record_letti = 0
esclusi_senza_prezzo = 0
esclusi_per_data_anomala = 0
record_scritti = 0

with ZipFile(percorso_zip) as archivio:
    with archivio.open("car_prices.csv") as file_binario:
        # Convertiamo i byte dello ZIP in testo e leggiamo i campi per nome.
        with TextIOWrapper(file_binario, encoding="utf-8-sig", newline="") as file_testo:
            lettore = csv.DictReader(file_testo)

            # La modalità "w" rigenera il CSV a ogni esecuzione, evitando duplicati.
            with percorso_output.open("w", encoding="utf-8", newline="") as file_output:
                scrittore = csv.DictWriter(file_output, fieldnames=lettore.fieldnames)
                scrittore.writeheader()

                for vendita in lettore:
                    record_letti += 1

                    # Senza prezzo osservato non possiamo usare la vendita per la regressione.
                    if vendita["sellingprice"].strip() == "":
                        esclusi_senza_prezzo += 1
                        continue

                    # Questo formato identifica i 26 record disallineati già esaminati.
                    if vendita["saledate"].strip().isdigit():
                        esclusi_per_data_anomala += 1
                        continue

                    # La vendita ha superato entrambi i filtri: copiamo tutti i suoi campi.
                    scrittore.writerow(vendita)
                    record_scritti += 1

# I conteggi permettono di verificare che ogni record sia stato scritto oppure escluso.
print("Record letti:", record_letti)
print("Esclusi per prezzo vuoto:", esclusi_senza_prezzo)
print("Esclusi per data anomala:", esclusi_per_data_anomala)
print("Record scritti:", record_scritti)
import csv
from io import TextIOWrapper
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile


def main():
    # Lo script si trova in preparazione/. I dati sono nella cartella del progetto.
    cartella_dati = Path(__file__).resolve().parents[1] / "dati"
    percorso_zip = cartella_dati / "archive.zip"
    percorso_output = cartella_dati / "vendite_filtrate.csv"

    record_letti = 0
    esclusi_senza_prezzo = 0
    esclusi_per_data_anomala = 0
    record_scritti = 0

    # Prepariamo il nuovo CSV nella stessa unità del file definitivo.
    # Se la lettura o la scrittura si interrompe, il CSV precedente resta disponibile.
    with TemporaryDirectory(dir=cartella_dati) as cartella_temporanea:
        percorso_temporaneo = Path(cartella_temporanea) / "vendite_filtrate.csv"

        # Leggiamo il CSV direttamente dallo ZIP e scriviamo una vendita alla volta.
        with (
            ZipFile(percorso_zip) as archivio,
            archivio.open("car_prices.csv") as file_binario,
            TextIOWrapper(file_binario, encoding="utf-8-sig", newline="") as file_testo,
            percorso_temporaneo.open("w", encoding="utf-8", newline="") as file_output,
        ):
            lettore = csv.DictReader(file_testo)

            # Manteniamo i nomi e l'ordine delle colonne del CSV originale.
            scrittore = csv.DictWriter(file_output, fieldnames=lettore.fieldnames)
            scrittore.writeheader()

            for vendita in lettore:
                record_letti += 1

                # Primo filtro: manca il prezzo che vogliamo stimare.
                if vendita["sellingprice"].strip() == "":
                    esclusi_senza_prezzo += 1
                    continue

                # Secondo filtro: nel dataset verificato, una data composta
                # soltanto da cifre identifica i record con campi disallineati.
                if vendita["saledate"].strip().isdigit():
                    esclusi_per_data_anomala += 1
                    continue

                scrittore.writerow(vendita)
                record_scritti += 1

        # A questo punto il CSV è completo e chiuso, anche su Windows.
        percorso_temporaneo.replace(percorso_output)

    print("Record letti:", record_letti)
    print("Esclusi per prezzo vuoto:", esclusi_senza_prezzo)
    print("Esclusi per data anomala:", esclusi_per_data_anomala)
    print("Record scritti:", record_scritti)


if __name__ == "__main__":
    main()
import csv
from io import TextIOWrapper
from pathlib import Path
from zipfile import ZipFile


def main():
    # Lo script si trova in verifiche/. Risaliamo alla cartella del progetto.
    cartella_progetto = Path(__file__).resolve().parents[1]
    percorso_zip = cartella_progetto / "dati" / "archive.zip"

    # Contatori per la struttura del CSV e i valori mancanti.
    numero_record = 0
    righe_con_larghezza_errata = 0
    prezzo_e_data_vuoti = 0

    # Contatori per i diversi indizi di disallineamento.
    date_numeriche = 0
    date_numeriche_con_vin_in_state = 0
    casi_con_cambio_in_vin = 0
    casi_con_vin_vuoto = 0

    # Conserviamo due record completi per mostrare il problema con un esempio.
    primo_record = None
    primo_record_con_data_numerica = None
    esempi_date_numeriche = []
    casi_da_esaminare = []

    # Leggiamo il CSV direttamente dallo ZIP, senza estrarlo.
    with ZipFile(percorso_zip) as archivio:
        file_nello_zip = archivio.namelist()

        with archivio.open("car_prices.csv") as file_binario:
            with TextIOWrapper(file_binario, encoding="utf-8-sig", newline="") as file_testo:
                lettore = csv.reader(file_testo)
                colonne = next(lettore)
                celle_vuote = {nome: 0 for nome in colonne}

                # Ricaviamo le posizioni dai nomi delle colonne una sola volta.
                indice_prezzo = colonne.index("sellingprice")
                indice_data = colonne.index("saledate")
                indice_vin = colonne.index("vin")
                indice_state = colonne.index("state")

                for numero_record, riga in enumerate(lettore, start=1):
                    # Prima controlliamo la larghezza: se è errata,
                    # l'associazione tra colonne e valori potrebbe essere sbagliata.
                    if len(riga) != len(colonne):
                        righe_con_larghezza_errata += 1
                        continue

                    if primo_record is None:
                        primo_record = (numero_record, riga)

                    # Contiamo anche le celle che contengono soltanto spazi.
                    for nome, valore in zip(colonne, riga):
                        if valore.strip() == "":
                            celle_vuote[nome] += 1

                    prezzo = riga[indice_prezzo].strip()
                    data_vendita = riga[indice_data].strip()

                    if prezzo == "" and data_vendita == "":
                        prezzo_e_data_vuoti += 1

                    # I controlli successivi riguardano solo le date composte da cifre.
                    if not data_vendita.isdigit():
                        continue

                    date_numeriche += 1
                    if primo_record_con_data_numerica is None:
                        primo_record_con_data_numerica = (numero_record, riga)

                    if len(esempi_date_numeriche) < 3:
                        esempi_date_numeriche.append((numero_record, data_vendita))

                    vin = riga[indice_vin].strip().lower()
                    state = riga[indice_state].strip()
                    possibile_vin_in_state = len(state) == 17 and state.isalnum()
                    cambio_in_vin = vin in ("automatic", "manual")

                    if possibile_vin_in_state:
                        date_numeriche_con_vin_in_state += 1
                        if cambio_in_vin:
                            casi_con_cambio_in_vin += 1
                        elif vin == "":
                            casi_con_vin_vuoto += 1

                    # Conserviamo i casi che richiedono un esame individuale.
                    if not (possibile_vin_in_state and cambio_in_vin):
                        casi_da_esaminare.append((numero_record, vin, state, data_vendita))

    # Riepilogo della struttura e dei campi mancanti.
    print("Contenuto dello ZIP:", file_nello_zip)
    print("Numero di colonne:", len(colonne))
    print("Nomi delle colonne:", ", ".join(colonne))
    print("Numero di record:", numero_record)
    print("Record con numero di campi errato:", righe_con_larghezza_errata)

    print("\nCelle vuote per colonna:")
    for nome, numero in celle_vuote.items():
        print(f"  {nome}: {numero}")

    print("Record con prezzo e data entrambi vuoti:", prezzo_e_data_vuoti)

    # I due conteggi introdotti da "di cui" si riferiscono alla riga precedente.
    print("\nDate composte soltanto da cifre:", date_numeriche)
    print("Date numeriche con possibile VIN in state:", date_numeriche_con_vin_in_state)
    print("  di cui con cambio in vin:", casi_con_cambio_in_vin)
    print("  di cui con vin vuoto:", casi_con_vin_vuoto)

    # Mostriamo tutte le colonne per rendere visibile il disallineamento.
    for esempio in (primo_record, primo_record_con_data_numerica):
        if esempio is not None:
            numero, riga = esempio
            print(f"\n--- Dettaglio record {numero} ---")
            for nome, valore in zip(colonne, riga):
                print(f"{nome}: {valore}")

    print("\nPrimi esempi di date numeriche:")
    for numero, data_vendita in esempi_date_numeriche:
        print(f"Record {numero}: saledate = {data_vendita}")

    for numero, vin, state, data_vendita in casi_da_esaminare:
        print(
            f"Da esaminare | record {numero} | vin={vin!r} | "
            f"state={state!r} | saledate={data_vendita!r}"
        )


if __name__ == "__main__":
    main()
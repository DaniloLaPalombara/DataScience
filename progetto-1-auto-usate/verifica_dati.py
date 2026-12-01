import csv
from io import TextIOWrapper
from pathlib import Path
from zipfile import ZipFile

# Partiamo dalla cartella in cui si trova questo script.
cartella_progetto = Path(__file__).resolve().parent
percorso_zip = cartella_progetto / "dati" / "archive.zip"

# Apriamo lo ZIP e mostriamo i nomi dei file che contiene.
with ZipFile(percorso_zip) as archivio:
    print("Contenuto dello ZIP:", archivio.namelist())

    # Leggiamo il CSV direttamente dallo ZIP, senza estrarlo.
    with archivio.open("car_prices.csv") as file_binario:
        with TextIOWrapper(file_binario, encoding="utf-8-sig", newline="") as file_testo:
            lettore = csv.reader(file_testo)
            colonne = next(lettore)
            # Prepariamo i contatori prima di iniziare a leggere i record.
            numero_record = 0
            righe_con_larghezza_errata = 0

            # Creiamo un contatore per ogni colonna, inizialmente pari a zero.
            celle_vuote = {nome: 0 for nome in colonne}
            
            # Troviamo una sola volta le posizioni del prezzo e della data nell'intestazione.
            indice_prezzo = colonne.index("sellingprice")
            indice_data = colonne.index("saledate")

            # Contiamo le vendite in cui mancano contemporaneamente prezzo e data.
            prezzo_e_data_vuoti = 0
            # Contiamo le date scritte soltanto con cifre e conserviamo fino a tre esempi.
            numero_date_numeriche = 0
            # Individuiamo le colonne da controllare usando i nomi dell'intestazione.
            indice_vin = colonne.index("vin")
            indice_state = colonne.index("state")

            # Contiamo i record con data numerica che mostrano entrambi gli indizi.
            numero_con_stesso_schema = 0
            
            esempi_date_numeriche = []

            # Leggiamo un record di vendita alla volta.
            for riga in lettore:
                numero_record += 1

                # Se il numero di campi è errato, l'abbinamento con i nomi
                # delle colonne potrebbe essere sbagliato: passiamo alla riga successiva.
                if len(riga) != len(colonne):
                    righe_con_larghezza_errata += 1
                    continue

                # Per la vendita corrente, controlliamo insieme i due campi.
                if riga[indice_prezzo].strip() == "" and riga[indice_data].strip() == "":
                    prezzo_e_data_vuoti += 1
                
                # Leggiamo il campo saledate della vendita corrente.
                data_vendita = riga[indice_data].strip()
                
                # Confrontiamo il primo record con il primo che ha una data numerica.
                if numero_record in (1, 408162):
                    print(f"\n--- Dettaglio record {numero_record} ---")

                    # Per ogni colonna mostriamo il nome e il valore presente nel CSV.
                    for nome_colonna, valore in zip(colonne, riga):
                        print(f"{nome_colonna}: {valore}")

                # Una data ordinaria del dataset contiene anche mese e orario.
                # isdigit() individua invece i valori composti soltanto da cifre.
                if data_vendita.isdigit():
                    numero_date_numeriche += 1
                    
                    # Leggiamo ciò che il CSV colloca nelle colonne vin e state.
                    valore_vin = riga[indice_vin].strip().lower()
                    valore_state = riga[indice_state].strip()

                    # Primo indizio: il campo vin contiene un tipo di cambio.
                    cambio_nel_vin = valore_vin in ("automatic", "manual")

                    # Secondo indizio: state contiene un possibile VIN di 17 caratteri.
                    possibile_vin_nello_state = (
                        len(valore_state) == 17 and valore_state.isalnum()
                    )

                    # Contiamo il record solo quando entrambi gli indizi sono presenti.
                    if cambio_nel_vin and possibile_vin_nello_state:
                        numero_con_stesso_schema += 1
                    else:
                        # Mostriamo solo i record con data numerica che non soddisfano
                        # entrambi i criteri usati per riconoscere lo schema della Jetta.
                        print(
                            f"Da esaminare | record {numero_record} | "
                            f"vin={valore_vin!r} | state={valore_state!r} | "
                            f"saledate={data_vendita!r}"
                        )

                    # Salviamo il numero del record e il valore per poterlo controllare.
                    if len(esempi_date_numeriche) < 3:
                        esempi_date_numeriche.append((numero_record, data_vendita))
                # Abbiniamo ogni nome di colonna al valore che occupa la stessa posizione.
                for nome, valore in zip(colonne, riga):
                    # Consideriamo vuoti anche i campi che contengono solo spazi.
                    if valore.strip() == "":
                        celle_vuote[nome] += 1

print("Numero di colonne:", len(colonne))
print("Nomi delle colonne:", ", ".join(colonne))
# Mostriamo quanti record abbiamo letto, esclusa la riga di intestazione.
print("Numero di record:", numero_record)
# Mostriamo quanti record hanno più o meno campi del previsto.
print("Record con numero di campi errato:", righe_con_larghezza_errata)
# Mostriamo tutte le colonne, comprese quelle con zero celle vuote.
print("Celle vuote per colonna:")
for nome in colonne:
    print(f"  {nome}: {celle_vuote[nome]}")
# Mostriamo quante vendite rientrano in entrambi i conteggi.
print("Record con prezzo e data entrambi vuoti:", prezzo_e_data_vuoti)
# Mostriamo il totale delle anomalie trovate con questo specifico controllo.
print("Date composte soltanto da cifre:", numero_date_numeriche)

# Per ogni esempio mostriamo il numero del record e il contenuto di saledate.
for numero, valore in esempi_date_numeriche:
    print(f"Record {numero}: saledate = {valore}")
# Confrontiamo i casi che seguono lo schema della Jetta con il totale delle date numeriche.
print(f"Schema della Jetta: {numero_con_stesso_schema} su {numero_date_numeriche}")
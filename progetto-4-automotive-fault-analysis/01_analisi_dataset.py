"""Audit iniziale NHTSA: non modifica il dataset e non salva testi filtrati."""
from pathlib import Path
from zipfile import ZipFile
import pandas as pd

# Percorsi relativi allo script: funziona anche da altre directory.
ROOT = Path(__file__).resolve().parent
ARCHIVIO = ROOT / "dati" / "originali" / "COMPLAINTS_RECEIVED_2020-2024.zip"
NOME_FILE = "COMPLAINTS_RECEIVED_2020-2024.txt"

CLASSI = ["ENGINE", "ELECTRICAL SYSTEM", "POWER TRAIN", "STEERING",
          "SERVICE BRAKES", "AIR BAGS", "FUEL/PROPULSION SYSTEM", "SUSPENSION"]
# Indici Python (da zero), ricavati da CMPL.txt (posizioni 1, 2, 12, 17, 20, 46).
COLONNE = {"CMPLID": 0, "ODINO": 1, "COMPDESC": 11,
           "LDATE": 16, "CDESCR": 19, "PROD_TYPE": 45}


def carica_dataset():
    """Legge lo ZIP, controlla ogni riga e conserva solo sei colonne."""
    righe = []
    errori_campi = errori_utf8 = 0
    with ZipFile(ARCHIVIO) as archivio:
        with archivio.open(NOME_FILE) as file:
            for riga in file:
                # Separiamo solo sui TAB: i campi vuoti non devono sparire.
                try:
                    campi = riga.decode("utf-8").rstrip("\r\n").split("\t")
                except UnicodeDecodeError:
                    errori_utf8 += 1
                    continue
                if len(campi) != 51:
                    errori_campi += 1
                    continue
                righe.append(tuple(campi[i] for i in COLONNE.values()))
    print(f"Righe con numero errato di campi: {errori_campi}")
    print(f"Righe non decodificabili in UTF-8: {errori_utf8}")
    # Non ignoriamo silenziosamente anomalie in una diversa versione del file.
    if errori_campi or errori_utf8:
        raise ValueError("Il tracciato non coincide con la versione attesa: verificare CMPL.txt.")
    return pd.DataFrame(righe, columns=list(COLONNE))


def riepilogo(nome, df):
    print(f"{nome}: {len(df)} record, {df['ODINO'].nunique()} ODINO distinti")


def main():
    df = carica_dataset()
    print("\n=== 1. INTEGRITA DEL DATASET ===")
    riepilogo("Originale", df)
    print("CMPLID duplicati:", df["CMPLID"].duplicated().sum())
    for colonna in ["ODINO", "COMPDESC", "CDESCR"]:
        print(f"{colonna} vuoti:", df[colonna].str.strip().eq("").sum())

    print("\n=== 2. PERIODO E PRODOTTI ===")
    date = pd.to_datetime(df["LDATE"], format="%Y%m%d", errors="coerce")
    print("Date non valide o mancanti:", date.isna().sum())
    print("Intervallo:", date.min(), "-", date.max())
    print(date.dt.year.value_counts(dropna=False).sort_index().to_string())
    print("Tipi prodotto:")
    print(df["PROD_TYPE"].replace("", "(vuoto)").value_counts().to_string())

    print("\n=== 3. SIMULAZIONE FILTRI STRUTTURALI ===")
    # Prima contiamo tutte le categorie per segnalazione (anche quelle esterne
    # alle otto classi); il valore vuoto resta distinto, come nell'audit iniziale.
    gruppi = df.groupby("ODINO")["COMPDESC"]
    numero_classi = gruppi.nunique()
    print("ODINO con piu categorie:", numero_classi.gt(1).sum())
    print("ODINO ripetuti con un solo valore:", ((gruppi.size() > 1) & (numero_classi == 1)).sum())
    single = df[df["ODINO"].isin(numero_classi[numero_classi == 1].index)]
    riepilogo("Un solo valore di categoria", single)
    veicoli = single[single["PROD_TYPE"] == "V"]
    riepilogo("Veicoli", veicoli)
    candidati = veicoli[veicoli["COMPDESC"].isin(CLASSI)]
    riepilogo("Otto classi candidate", candidati)
    confronto = pd.DataFrame({
        "Originali": df["COMPDESC"].value_counts().reindex(CLASSI, fill_value=0),
        "Candidati": candidati["COMPDESC"].value_counts().reindex(CLASSI, fill_value=0),
    })
    print(confronto.to_string())

    print("\n=== 4. ANALISI PRELIMINARE DEI TESTI ===")
    lunghezze = candidati["CDESCR"].map(lambda testo: len(testo.encode("utf-8").split()))
    print(lunghezze.describe(percentiles=[.05, .10, .50]).to_string())
    # Replichiamo la normalizzazione ASCII preliminare dell'audit precedente.
    # Non e' ancora la normalizzazione definitiva NLP.
    chiavi = candidati["CDESCR"].map(lambda testo: testo.encode("utf-8").strip().lower())
    dimensioni = chiavi.value_counts()
    label_per_testo = candidati["COMPDESC"].groupby(chiavi).nunique()
    print("Descrizioni ripetute eccedenti:", chiavi.duplicated().sum())
    print("Gruppi di descrizioni ripetute:", dimensioni.gt(1).sum())
    print("Gruppi con label discordanti:", label_per_testo.gt(1).sum())
    print("\nAudit terminato. Nessun dataset finale salvato.")


if __name__ == "__main__":
    main()

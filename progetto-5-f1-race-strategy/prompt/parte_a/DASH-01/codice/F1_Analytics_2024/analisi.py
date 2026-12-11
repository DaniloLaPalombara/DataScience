"""Caricamento, controlli e aggregazioni dei risultati F1 2024.

Questo modulo non dipende da Streamlit: puo' essere riutilizzato nei test.
"""
from pathlib import Path
import pandas as pd

DATI = Path(__file__).resolve().parent / "dati"


def carica_dati(cartella=DATI):
    """Legge e unisce i CSV; non inventa punti o posizioni mancanti."""
    cartella = Path(cartella)
    gare = pd.read_csv(cartella / "gare.csv")
    piloti = pd.read_csv(cartella / "piloti.csv")
    scuderie = pd.read_csv(cartella / "scuderie.csv")
    risultati = pd.read_csv(cartella / "risultati.csv")

    # Alcuni controlli per individuare errori nei CSV prima delle analisi.
    if not (gare["id"].is_unique and piloti["id"].is_unique and scuderie["id"].is_unique):
        raise ValueError("Identificativi duplicati in una delle tabelle anagrafiche")
    if risultati.duplicated(["raceId", "driverId", "sessionType"]).any():
        raise ValueError("Risultati duplicati per gara, pilota e sessione")
    if not risultati["sessionType"].isin(["GP", "SPRINT"]).all():
        raise ValueError("Tipologia di sessione non riconosciuta")

    gare["date"] = pd.to_datetime(gare["date"], errors="coerce")
    if gare["date"].isna().any():
        raise ValueError("Date non valide nel file gare.csv")

    dati = risultati.merge(
        gare[["id", "round", "date", "grandPrixName", "circuitId"]],
        left_on="raceId", right_on="id", how="left", validate="many_to_one"
    ).drop(columns="id")
    dati = dati.merge(
        piloti[["id", "name", "abbreviation"]].rename(columns={"name": "pilota"}),
        left_on="driverId", right_on="id", how="left", validate="many_to_one"
    ).drop(columns="id")
    dati = dati.merge(
        scuderie[["id", "name"]].rename(columns={"name": "scuderia"}),
        left_on="constructorId", right_on="id", how="left", validate="many_to_one"
    ).drop(columns="id")
    if dati[["round", "pilota", "scuderia"]].isna().any().any():
        raise ValueError("Alcuni risultati non corrispondono a gare, piloti o scuderie")

    # I punti vuoti sono considerati zero SOLO nelle somme dei punti.
    # Si preserva la colonna originale 'points' per l'ispezione del dataset.
    dati["punti_calcolo"] = pd.to_numeric(dati["points"], errors="coerce").fillna(0)
    dati["posizione"] = pd.to_numeric(dati["positionNumber"], errors="coerce")
    dati["griglia"] = pd.to_numeric(dati["gridPositionNumber"], errors="coerce")
    dati["round"] = dati["round"].astype(int)
    return dati.sort_values(["round", "sessionType", "positionNumber"], na_position="last")


def filtra_round(dati, intervallo):
    """Mantiene solo i weekend compresi nell'intervallo selezionato."""
    return dati[dati["round"].between(*intervallo)].copy()


def classifica_piloti(dati):
    """Classifica sui punti GP+Sprint; vittorie/podi calcolati solo sui GP."""
    gp = dati[dati["sessionType"] == "GP"].copy()
    punti = dati.groupby(["driverId", "pilota"], as_index=False)["punti_calcolo"].sum()
    conteggi = gp.groupby("driverId").agg(
        gare=("raceId", "nunique"),
        vittorie=("posizione", lambda x: int((x == 1).sum())),
        podi=("posizione", lambda x: int(x.isin([1, 2, 3]).sum())),
        top10=("posizione", lambda x: int(x.between(1, 10).sum())),
        ritiri=("positionText", lambda x: int((x == "DNF").sum())),
        posizione_media=("posizione", "mean"),
    ).reset_index()
    scuderie = dati.groupby("driverId")["scuderia"].agg(lambda x: " / ".join(sorted(x.unique()))).rename("scuderie")
    tab = punti.merge(conteggi, on="driverId", how="left").merge(scuderie, on="driverId")
    return tab.sort_values(["punti_calcolo", "vittorie", "podi"], ascending=False).reset_index(drop=True)


def classifica_scuderie(dati):
    """Somma i punti di tutti i piloti appartenenti alla scuderia per ogni sessione."""
    gp = dati[dati["sessionType"] == "GP"]
    punti = dati.groupby(["constructorId", "scuderia"], as_index=False)["punti_calcolo"].sum()
    conteggi = gp.groupby("constructorId").agg(
        vittorie=("posizione", lambda x: int((x == 1).sum())),
        podi=("posizione", lambda x: int(x.isin([1, 2, 3]).sum())),
        ritiri=("positionText", lambda x: int((x == "DNF").sum())),
    ).reset_index()
    return punti.merge(conteggi, on="constructorId", how="left").sort_values(
        ["punti_calcolo", "vittorie"], ascending=False
    ).reset_index(drop=True)


def andamento_punti(dati, entita="pilota"):
    """Serie cronologica dei punti guadagnati, con cumulata nel periodo scelto.

    La cumulata parte da zero all'inizio dell'intervallo selezionato.
    """
    if entita not in {"pilota", "scuderia"}:
        raise ValueError("Entita' ammessa: pilota oppure scuderia")
    tab = dati.groupby(["round", "grandPrixName", entita], as_index=False)["punti_calcolo"].sum()
    tab = tab.sort_values([entita, "round"])
    tab["cumulata"] = tab.groupby(entita)["punti_calcolo"].cumsum()
    return tab


def confronta_compagni(dati, team):
    """Punti per pilota in una scuderia, includendo eventuali sostituzioni."""
    scelti = dati[dati["scuderia"] == team]
    return scelti.groupby("pilota", as_index=False)["punti_calcolo"].sum().sort_values(
        "punti_calcolo", ascending=False
    )

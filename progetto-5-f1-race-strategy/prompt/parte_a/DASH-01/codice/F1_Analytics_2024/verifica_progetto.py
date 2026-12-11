"""Controlli di integrita' e correttezza dei calcoli, senza Streamlit."""
from analisi import carica_dati, classifica_piloti, classifica_scuderie, filtra_round


def main():
    dati = carica_dati()
    assert len(dati) == 599, "Numero di risultati inatteso"
    assert dati["raceId"].nunique() == 24
    assert (dati["sessionType"] == "SPRINT").sum() == 120
    assert dati["raceId"].notna().all()
    piloti = classifica_piloti(dati)
    scuderie = classifica_scuderie(dati)
    assert abs(piloti["punti_calcolo"].sum() - scuderie["punti_calcolo"].sum()) < 1e-8
    assert piloti.iloc[0]["pilota"] == "Max Verstappen"
    assert piloti.iloc[0]["punti_calcolo"] == 437
    assert scuderie.iloc[0]["scuderia"] == "McLaren"
    assert scuderie.iloc[0]["punti_calcolo"] == 666
    assert classifica_piloti(filtra_round(dati, (1, 1)))["punti_calcolo"].sum() == 102
    print("OK: dati, relazioni, aggregazioni e filtri verificati.")
    print(f"Righe: {len(dati)} | GP: {dati[dati.sessionType == 'GP'].raceId.nunique()} | Sprint: {dati[dati.sessionType == 'SPRINT'].raceId.nunique()}")
    print("Campione classifiche:", piloti.iloc[0]["pilota"], piloti.iloc[0]["punti_calcolo"], "punti;", scuderie.iloc[0]["scuderia"], scuderie.iloc[0]["punti_calcolo"], "punti")


if __name__ == "__main__":
    main()

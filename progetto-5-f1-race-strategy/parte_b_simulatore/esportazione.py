"""Dettaglio giro per giro ed esportazione CSV riproducibile, senza cambiare il modello."""

import pandas as pd
from simulazione import MESCOLE, ParametriMescola, Risultato


def crea_dettaglio(risultati: dict[str, Risultato]) -> pd.DataFrame:
    """Crea la stessa tabella di dettaglio della versione precedente."""
    righe = []
    for nome, risultato in risultati.items():
        for g in risultato.giri:
            righe.append({"Strategia": nome, "Giro": g.numero, "Mescola": g.mescola,
                          "Età gomma (giri)": g.eta_gomma, "Passo in pista (s)": round(g.passo, 3),
                          "Pit stop": "Sì" if g.pit_stop else "No", "Perdita box (s)": round(g.tempo_box, 3),
                          "Tempo giro totale (s)": round(g.tempo_giro, 3),
                          "Tempo cumulativo (s)": round(g.cumulativo, 3)})
    return pd.DataFrame(righe)


def esporta_csv(
    dettaglio: pd.DataFrame,
    *,
    scenario: str,
    origine_numero_giri: str,
    fonte_numero_giri: str,
    numero_giri: int,
    passo_base: float,
    parametri: dict[str, ParametriMescola],
    perdita_box: float,
    strategie: dict[str, tuple[list[int], list[str]]],
) -> bytes:
    """Esporta risultati e input nel medesimo CSV, senza alterare la tabella mostrata.

    I parametri comuni sono ripetuti in ogni riga; i dati strategici sono ripetuti
    nelle righe della propria strategia. Il carattere ';' separa le sequenze di
    soste e mescole (il separatore CSV rimane la virgola). Nessun input numerico
    viene arrotondato prima dell'esportazione; i tempi di output conservano la
    precisione di tre decimali della tabella precedente.
    """
    csv_dati = dettaglio.copy()
    # Provenienza e distanza della gara, sufficienti anche senza accesso al dataset.
    csv_dati["Scenario"] = scenario
    csv_dati["Origine numero di giri"] = origine_numero_giri
    csv_dati["Fonte numero di giri"] = fonte_numero_giri
    csv_dati["Numero di giri"] = numero_giri
    # Input ipotetici del modello, esportati al valore effettivo utilizzato.
    csv_dati["Passo base (s/giro)"] = passo_base
    for mescola in MESCOLE:
        csv_dati[f"Offset {mescola} (s)"] = parametri[mescola].offset
        csv_dati[f"Degrado {mescola} (s/giro)"] = parametri[mescola].degrado
    csv_dati["Perdita per pit stop (s)"] = perdita_box
    # Questi campi permettono di ricostruire gli stint senza inferirli dai risultati.
    csv_dati["Numero di pit stop"] = csv_dati["Strategia"].map(
        {nome: len(soste) for nome, (soste, _) in strategie.items()})
    csv_dati["Giri pit stop (dopo il giro)"] = csv_dati["Strategia"].map(
        {nome: ";".join(map(str, soste)) for nome, (soste, _) in strategie.items()})
    csv_dati["Mescole per stint"] = csv_dati["Strategia"].map(
        {nome: ";".join(mescole) for nome, (_, mescole) in strategie.items()})
    return csv_dati.to_csv(index=False).encode("utf-8-sig")

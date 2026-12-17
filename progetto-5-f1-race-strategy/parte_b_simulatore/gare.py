"""Caricamento dei dati storici F1DB 2024 forniti in gare.csv."""

import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class GranPremio:
    anno: int
    round: int
    nome: str
    data: str
    circuito: str
    giri: int


def carica_gare(percorso: Path | None = None) -> list[GranPremio]:
    """Legge il CSV locale, senza connessioni esterne né nuovi parametri di modello."""
    if percorso is None:
        percorso = Path(__file__).resolve().with_name("gare.csv")
    gare = []
    with Path(percorso).open(encoding="utf-8-sig", newline="") as file:
        lettore = csv.DictReader(file)
        campi_richiesti = {"year", "round", "grandPrixName", "date", "circuitId", "laps"}
        if not campi_richiesti.issubset(lettore.fieldnames or []):
            raise ValueError("Il CSV non contiene tutte le colonne richieste.")
        for numero_riga, riga in enumerate(lettore, start=2):
            try:
                gara = GranPremio(
                    anno=int(riga["year"]), round=int(riga["round"]),
                    nome=riga["grandPrixName"].strip(), data=riga["date"].strip(),
                    circuito=riga["circuitId"].strip(), giri=int(riga["laps"]),
                )
                if gara.anno != 2024 or not 1 <= gara.giri <= 100 or not gara.nome:
                    raise ValueError("Anno, nome o numero di giri non valido.")
            except (ValueError, TypeError, AttributeError) as errore:
                raise ValueError(f"Dati non validi alla riga {numero_riga} del CSV.") from errore
            gare.append(gara)
    if not gare:
        raise ValueError("Il CSV non contiene Gran Premi.")
    if len({g.nome for g in gare}) != len(gare):
        raise ValueError("Il CSV contiene nomi di Gran Premi duplicati.")
    return sorted(gare, key=lambda g: g.round)


# Posizioni relative al progetto, non alla cartella di avvio del terminale.
FONTE_PARTE_A = "dati/elaborati/gare.csv (Parte A)"
FONTE_LOCALE = "parte_b_simulatore/gare.csv (copia locale F1DB 2024)"


@dataclass(frozen=True)
class DatasetGare:
    gare: list[GranPremio]
    fonte: str
    avviso: str | None = None


def carica_gare_con_fonte(cartella_simulatore: Path | None = None) -> DatasetGare:
    """Preferisce il CSV della Parte A, senza modificare alcun file.

    La cartella è iniettabile nei test; normalmente si risolve a partire dal
    modulo Python, affinché il caricamento funzioni da qualsiasi working directory.
    Se il CSV condiviso è assente si usa la copia locale. Se esiste ma non è
    leggibile/valido, il ripiego viene dichiarato esplicitamente.
    """
    cartella = (Path(cartella_simulatore).resolve() if cartella_simulatore is not None
               else Path(__file__).resolve().parent)
    percorso_a = cartella.parent / "dati" / "elaborati" / "gare.csv"
    percorso_locale = cartella / "gare.csv"
    avviso = None
    try:
        return DatasetGare(carica_gare(percorso_a), FONTE_PARTE_A)
    except FileNotFoundError:
        # L'esecuzione autonoma non richiede la Parte A.
        pass
    except (OSError, ValueError, UnicodeError) as errore:
        avviso = f"CSV della Parte A non utilizzabile ({errore}): utilizzo della copia locale."
    try:
        return DatasetGare(carica_gare(percorso_locale), FONTE_LOCALE, avviso)
    except (OSError, ValueError, UnicodeError) as errore:
        dettaglio = f"Copia locale non utilizzabile ({errore})."
        if avviso:
            dettaglio = f"{avviso} {dettaglio}"
        else:
            dettaglio = f"CSV della Parte A non trovato. {dettaglio}"
        raise ValueError(dettaglio) from errore

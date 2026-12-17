"""Modello semplificato, deterministico e indipendente da Streamlit."""

from dataclasses import dataclass
from math import isfinite

MESCOLE = ("Soft", "Medium", "Hard")


@dataclass(frozen=True)
class ParametriMescola:
    # Differenza di tempo rispetto al passo base, con pneumatico nuovo (s).
    offset: float
    # Incremento di tempo per ogni giro già percorso con lo stesso set (s/giro).
    degrado: float


@dataclass(frozen=True)
class Giro:
    numero: int
    mescola: str
    eta_gomma: int                # Giri già percorsi dal set prima del giro corrente.
    passo: float                  # Tempo del giro in pista, senza sosta (s).
    pit_stop: bool
    tempo_box: float
    tempo_giro: float             # Passo in pista + eventuale perdita ai box (s).
    cumulativo: float


@dataclass(frozen=True)
class Risultato:
    giri: list[Giro]
    tempo_pista: float
    tempo_box: float
    tempo_totale: float


def simula_strategia(
    numero_giri: int,
    passo_base: float,
    parametri: dict[str, ParametriMescola],
    soste: list[int],
    mescole: list[str],
    perdita_box: float,
) -> Risultato:
    """Simula una strategia: ogni sosta avviene DOPO il giro indicato.

    La gomma nuova inizia il giro successivo con età pari a zero.
    """
    # Controlli per evitare strategie impossibili o tempi non validi.
    if not isinstance(numero_giri, int) or numero_giri < 1:
        raise ValueError("Il numero di giri deve essere un intero positivo.")
    if not isfinite(passo_base) or passo_base <= 0:
        raise ValueError("Il passo base deve essere positivo.")
    if not isfinite(perdita_box) or perdita_box < 0:
        raise ValueError("Il tempo perso ai box non può essere negativo.")
    if len(mescole) != len(soste) + 1:
        raise ValueError("Serve una mescola per ogni stint (soste + 1).")
    if any(not isinstance(s, int) or s < 1 or s >= numero_giri for s in soste):
        raise ValueError("Le soste devono essere al termine di un giro da 1 a N-1.")
    if soste != sorted(set(soste)):
        raise ValueError("I giri delle soste devono essere distinti e in ordine crescente.")
    for mescola in mescole:
        if mescola not in MESCOLE or mescola not in parametri:
            raise ValueError(f"Mescola non valida: {mescola}.")
        p = parametri[mescola]
        if not isfinite(p.offset) or not isfinite(p.degrado) or p.degrado < 0:
            raise ValueError(f"Parametri non validi per {mescola}.")
        if passo_base + p.offset <= 0:
            raise ValueError(f"Tempo iniziale non positivo per {mescola}.")

    risultati = []
    indice_stint = 0
    eta = 0
    totale_pista = 0.0
    totale_box = 0.0
    giri_sosta = set(soste)

    # Per ogni giro calcoliamo il passo in funzione dell'età della gomma.
    for giro in range(1, numero_giri + 1):
        mescola = mescole[indice_stint]
        p = parametri[mescola]
        passo = passo_base + p.offset + p.degrado * eta

        # La perdita ai box viene contabilizzata nel giro della sosta.
        pit_stop = giro in giri_sosta
        tempo_box = perdita_box if pit_stop else 0.0
        totale_pista += passo
        totale_box += tempo_box
        risultati.append(Giro(
            numero=giro, mescola=mescola, eta_gomma=eta, passo=passo,
            pit_stop=pit_stop, tempo_box=tempo_box, tempo_giro=passo + tempo_box,
            cumulativo=totale_pista + totale_box,
        ))

        # Dopo il pit stop si passa allo stint successivo con un nuovo set.
        if pit_stop:
            indice_stint += 1
            eta = 0
        else:
            eta += 1

    return Risultato(risultati, totale_pista, totale_box, totale_pista + totale_box)


def formatta_tempo(secondi: float) -> str:
    """Converte un tempo in ore:minuti:secondi.millesimi (senza errori di riporto)."""
    millisecondi = round(secondi * 1000)
    ore, resto = divmod(millisecondi, 3_600_000)
    minuti, resto = divmod(resto, 60_000)
    sec, ms = divmod(resto, 1000)
    return f"{ore:02d}:{minuti:02d}:{sec:02d}.{ms:03d}"

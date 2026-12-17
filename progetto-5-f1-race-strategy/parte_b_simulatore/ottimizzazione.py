"""Ricerca esaustiva deterministica nello spazio delle strategie con 0–2 soste."""

from dataclasses import dataclass
from itertools import combinations, product
from math import isclose, isfinite
from simulazione import MESCOLE, ParametriMescola, Risultato, simula_strategia

# La tolleranza serve soltanto per riconoscere parità numeriche floating point.
TOLLERANZA_PARITA = 1e-9


@dataclass(frozen=True)
class StrategiaOttima:
    soste: tuple[int, ...]
    mescole: tuple[str, ...]
    risultato: Risultato
    strategie_valutate: int
    tempo_formula: float


def tempo_stint(giri: int, passo_base: float, mescola: ParametriMescola) -> float:
    """Somma chiusa dei tempi: L*(base+offset) + degrado*L*(L−1)/2."""
    return giri * (passo_base + mescola.offset) + mescola.degrado * giri * (giri - 1) / 2


def ottimizza_strategia(numero_giri: int, passo_base: float,
                         parametri: dict[str, ParametriMescola], perdita_box: float,
                         massimo_soste: int) -> StrategiaOttima:
    """Valuta tutte le combinazioni, comprese soste con la stessa mescola.

    Ordine di scansione e spareggio: meno soste, giri di sosta in ordine
    lessicografico, mescole nell'ordine Soft, Medium, Hard. Tempi che differiscono
    di non oltre 1e-9 s sono considerati numericamente pari. Il modello originale
    viene chiamato una sola volta, dopo aver individuato la combinazione vincente.
    """
    if type(numero_giri) is not int or numero_giri < 1:
        raise ValueError("Il numero di giri deve essere un intero positivo.")
    if type(massimo_soste) is not int or not 0 <= massimo_soste <= 2:
        raise ValueError("Il numero massimo di soste deve essere 0, 1 o 2.")
    if not isfinite(passo_base) or passo_base <= 0 or not isfinite(perdita_box) or perdita_box < 0:
        raise ValueError("Passo base e perdita ai box non validi.")
    for m in MESCOLE:
        if m not in parametri:
            raise ValueError(f"Parametri mancanti per {m}.")
        p = parametri[m]
        if not isfinite(p.offset) or not isfinite(p.degrado) or p.degrado < 0 or passo_base + p.offset <= 0:
            raise ValueError(f"Parametri non validi per {m}.")

    # Precalcolo per ogni lunghezza e mescola, senza simulare alcun giro.
    tempi = {(durata, m): tempo_stint(durata, passo_base, parametri[m])
             for durata in range(1, numero_giri + 1) for m in MESCOLE}
    migliore = float("inf")
    soste_migliori: tuple[int, ...] = ()
    mescole_migliori: tuple[str, ...] = ()
    valutate = 0
    for k in range(min(massimo_soste, numero_giri - 1) + 1):
        # Le posizioni sono strettamente crescenti: ogni stint ha almeno un giro.
        for soste in combinations(range(1, numero_giri), k):
            confini = (0, *soste, numero_giri)
            durate = tuple(b - a for a, b in zip(confini, confini[1:]))
            for mescole in product(MESCOLE, repeat=k + 1):
                totale = sum(tempi[(durata, m)] for durata, m in zip(durate, mescole)) + k * perdita_box
                valutate += 1
                # Con quest'ordine deterministico, una parità non sostituisce il primo ottimo.
                if totale < migliore - TOLLERANZA_PARITA:
                    migliore = totale
                    soste_migliori, mescole_migliori = soste, mescole

    # Verifica indipendente con il modello matematico invariato e dettaglio giro per giro.
    risultato = simula_strategia(numero_giri, passo_base, parametri,
                                list(soste_migliori), list(mescole_migliori), perdita_box)
    if not isclose(migliore, risultato.tempo_totale, rel_tol=0.0, abs_tol=1e-7):
        raise ArithmeticError("La formula chiusa non coincide con il simulatore originale.")
    return StrategiaOttima(soste_migliori, mescole_migliori, risultato, valutate, migliore)

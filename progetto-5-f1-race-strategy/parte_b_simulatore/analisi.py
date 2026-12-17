"""Analisi dei risultati del modello originale, senza modificare la simulazione."""

from dataclasses import dataclass
from math import isclose
from simulazione import Risultato

# Intervallo uguale a quello del parametro 'Tempo perso per pit stop' nell'app.
MIN_BOX = 0.0
MAX_BOX = 120.0


@dataclass(frozen=True)
class Sensibilita:
    pista_a: float
    pista_b: float
    soste_a: int
    soste_b: int
    stato: str  # 'equilibrio', 'fuori_intervallo', 'parallele', 'coincidenti'
    equilibrio: float | None

    def tempi(self, perdita: float) -> tuple[float, float]:
        """Tempo totale delle strategie mantenendo fissi gli stint e il passo in pista."""
        return self.pista_a + self.soste_a * perdita, self.pista_b + self.soste_b * perdita


def distacco_cumulativo(a: Risultato, b: Risultato) -> tuple[list[int], list[float]]:
    """T_B - T_A a ogni giro: positivo = A davanti, negativo = B davanti.

    Il cumulativo del modello include già il tempo ai box. Il giro 0 è la partenza.
    """
    if len(a.giri) != len(b.giri) or any(x.numero != y.numero for x, y in zip(a.giri, b.giri)):
        raise ValueError("Il confronto richiede gli stessi giri per entrambe le strategie.")
    giri = [0] + [g.numero for g in a.giri]
    distacchi = [0.0] + [y.cumulativo - x.cumulativo for x, y in zip(a.giri, b.giri)]
    return giri, distacchi


def analizza_sensibilita(a: Risultato, b: Risultato, minimo: float = MIN_BOX,
                         massimo: float = MAX_BOX) -> Sensibilita:
    """Ricava T_A(x), T_B(x) e l'eventuale intersezione nell'intervallo inclusivo."""
    if minimo < 0 or massimo < minimo:
        raise ValueError("Intervallo di perdita ai box non valido.")
    pista_a, pista_b = a.tempo_pista, b.tempo_pista
    n_a = sum(g.pit_stop for g in a.giri)
    n_b = sum(g.pit_stop for g in b.giri)
    equilibrio = None
    if n_a == n_b:
        # Le rette hanno la stessa pendenza: o coincidono o sono parallele.
        stato = "coincidenti" if isclose(pista_a, pista_b, rel_tol=0.0, abs_tol=1e-9) else "parallele"
    else:
        x = (pista_b - pista_a) / (n_a - n_b)
        # Tolleranza per evitare di escludere un estremo per arrotondamento floating point.
        if minimo - 1e-9 <= x <= massimo + 1e-9:
            equilibrio = max(minimo, min(massimo, x))
            stato = "equilibrio"
        else:
            stato = "fuori_intervallo"
    return Sensibilita(pista_a, pista_b, n_a, n_b, stato, equilibrio)

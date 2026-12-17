"""Grafici del passo, del distacco e della sensibilità (Matplotlib)."""

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
from analisi import MIN_BOX, MAX_BOX, Sensibilita, distacco_cumulativo
from simulazione import Giro, Risultato

COLORI_MESCOLE = {"Soft": "#DC2626", "Medium": "#D6A500", "Hard": "#B8BDC5"}
STILI_STRATEGIE = {"Strategia A": "-", "Strategia B": "--"}
COLORI_STRATEGIE = {"Strategia A": "#1666C5", "Strategia B": "#D25A24"}


def separa_stint(giri: list[Giro]) -> list[list[Giro]]:
    """Suddivide al pit stop, anche se il nuovo set appartiene alla stessa mescola."""
    stint = []
    corrente = []
    for giro in giri:
        corrente.append(giro)
        if giro.pit_stop:
            stint.append(corrente)
            corrente = []
    if corrente:
        stint.append(corrente)
    return stint


def crea_grafico_passo(risultati: dict[str, Risultato]):
    """Un colore per mescola e uno stile per strategia; nessuna linea tra stint."""
    fig, ax = plt.subplots(figsize=(11, 4.8), layout="constrained")
    for nome, r in risultati.items():
        stile = STILI_STRATEGIE[nome]
        for stint in separa_stint(r.giri):
            colore = COLORI_MESCOLE[stint[0].mescola]
            # Un punto è necessario se lo stint ha un solo giro: la linea non avrebbe lunghezza.
            marcatore = ("o" if nome == "Strategia A" else "s") if len(stint) == 1 else None
            ax.plot([g.numero for g in stint], [g.passo for g in stint],
                    color=colore, linestyle=stile, linewidth=2.5, marker=marcatore,
                    markersize=7, markeredgecolor="#42464D", markeredgewidth=0.8,
                    label="_nolegend_")
        giri_pit = [g for g in r.giri if g.pit_stop]
        if giri_pit:
            ax.scatter([g.numero for g in giri_pit], [g.passo for g in giri_pit],
                       marker="X", s=85, c=[COLORI_MESCOLE[g.mescola] for g in giri_pit],
                       edgecolor="#42464D", linewidth=0.8, zorder=5)
    # Legende distinte: colore = mescola; stile = strategia; X = pit stop.
    mescole = [Line2D([0], [0], color=c, linewidth=3, label=m) for m, c in COLORI_MESCOLE.items()]
    strategie = [Line2D([0], [0], color="#333333", linestyle=s, linewidth=2,
                        marker="o" if n == "Strategia A" else "s", markersize=5,
                        label=n) for n, s in STILI_STRATEGIE.items()]
    strategie.append(Line2D([0], [0], color="#333333", marker="X", linestyle="None", label="Pit stop"))
    leg_m = ax.legend(handles=mescole, title="Mescola", loc="upper left", bbox_to_anchor=(0, 1.24),
                      ncol=3, frameon=False)
    ax.add_artist(leg_m)
    ax.legend(handles=strategie, title="Strategia / sosta", loc="upper right", bbox_to_anchor=(1, 1.24),
              ncol=3, frameon=False)
    n = len(next(iter(risultati.values())).giri)
    ax.set(xlabel="Giro", ylabel="Passo in pista (s/giro)", xlim=(0.5, n + 0.5))
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(True, alpha=0.2)
    return fig


def crea_grafico_distacco(a: Risultato, b: Risultato):
    giri, valori = distacco_cumulativo(a, b)
    fig, ax = plt.subplots(figsize=(11, 4), layout="constrained")
    ax.axhline(0, color="#555555", linestyle=":", linewidth=1.5, label="Parità")
    ax.plot(giri, valori, color="#1666C5", linewidth=2, label="T_B − T_A")
    ax.fill_between(giri, valori, 0, where=[v >= 0 for v in valori], interpolate=True,
                    color="#1666C5", alpha=0.12)
    ax.fill_between(giri, valori, 0, where=[v <= 0 for v in valori], interpolate=True,
                    color="#D25A24", alpha=0.12)
    ax.set(xlabel="Giro", ylabel="Distacco cumulativo T_B − T_A (s)", xlim=(0, giri[-1]))
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(True, alpha=0.2)
    ax.legend(frameon=False)
    return fig


def crea_grafico_sensibilita(analisi: Sensibilita, perdita_attuale: float,
                             minimo: float = MIN_BOX, massimo: float = MAX_BOX):
    """Le due rette T(x) sono esatte: non occorre ripetere il modello giro per giro."""
    fig, ax = plt.subplots(figsize=(11, 4.5), layout="constrained")
    perdite = [minimo, massimo]
    estremi = [analisi.tempi(x) for x in perdite]
    for i, nome in enumerate(STILI_STRATEGIE):
        ax.plot(perdite, [t[i] for t in estremi], label=nome, color=COLORI_STRATEGIE[nome],
                linestyle=STILI_STRATEGIE[nome], linewidth=2.3)
    ax.axvline(perdita_attuale, color="#666666", linestyle=":", label="Perdita impostata")
    tempi_attuali = analisi.tempi(perdita_attuale)
    ax.scatter([perdita_attuale] * 2, tempi_attuali,
               color=list(COLORI_STRATEGIE.values()), s=35, zorder=4)
    if analisi.equilibrio is not None:
        x = analisi.equilibrio
        t = analisi.tempi(x)[0]
        ax.scatter([x], [t], marker="D", s=75, color="#111111", label="Equilibrio", zorder=5)
        ax.axvline(x, color="#111111", alpha=0.35, linestyle="--")
    ax.set(xlabel="Perdita per pit stop (s)", ylabel="Tempo totale (s)", xlim=(minimo, massimo))
    ax.grid(True, alpha=0.2)
    ax.legend(frameon=False)
    return fig

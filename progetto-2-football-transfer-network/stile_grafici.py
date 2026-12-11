"""Configurazione grafica condivisa per le figure del Progetto 2."""
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

COLORI = {
    'blu': '#4477AA', 'petrolio': '#007F86', 'arancione': '#EE7733',
    'verde': '#228833', 'viola': '#AA4499', 'ocra': '#CCBB44',
    'grigio': '#667085', 'testo': '#202832', 'griglia': '#DCE1E6',
}


def intero(valore):
    """Separatore delle migliaia italiano."""
    return f'{valore:,.0f}'.replace(',', '.')


def percentuale(valore, cifre=1):
    return f'{valore:.{cifre}f}'.replace('.', ',') + '%'


def configura():
    """Stile sobrio, leggibile anche nelle figure inserite in A4."""
    plt.rcParams.update({
        'font.family': 'DejaVu Sans', 'font.size': 11,
        'axes.labelsize': 11, 'axes.titlesize': 13,
        'axes.labelcolor': COLORI['testo'], 'text.color': COLORI['testo'],
        'xtick.color': COLORI['testo'], 'ytick.color': COLORI['testo'],
        'axes.spines.top': False, 'axes.spines.right': False,
        'axes.edgecolor': COLORI['grigio'], 'axes.axisbelow': True,
        'grid.color': COLORI['griglia'], 'grid.linewidth': .7,
        'figure.facecolor': 'white', 'axes.facecolor': 'white',
        'legend.frameon': False, 'savefig.facecolor': 'white',
        'savefig.dpi': 220,
    })


def intestazione(fig, titolo, sottotitolo):
    fig.text(.06, .95, titolo, fontsize=17, weight='bold', va='top')
    fig.text(.06, .885, sottotitolo, fontsize=10.5, color=COLORI['grigio'], va='top')


def nota(fig, testo):
    fig.text(.06, .035, testo, fontsize=9.5, color=COLORI['grigio'], va='bottom', linespacing=1.5)


def asse_interi(ax, asse='y'):
    asse_obj = ax.yaxis if asse == 'y' else ax.xaxis
    asse_obj.set_major_formatter(FuncFormatter(lambda x, _: intero(x)))


def salva(fig, percorso):
    fig.savefig(percorso, dpi=220, facecolor='white')
    plt.close(fig)

"""Diagnostica della serie mensile FRED prima della scelta di ARIMA/SARIMA."""
import csv
from datetime import date
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from stile_grafici import salva_grafico


import matplotlib.pyplot as plt
import numpy as np
from statsmodels.tsa.seasonal import STL
from statsmodels.tsa.stattools import adfuller
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf

from analisi_fred import CODICE_SERIE, leggi_serie, verifica_calendario

FINE_TRAIN = date(2024, 10, 1)


def diagnostica(date_train, valori_train, risultati):
    # 1. Interpolazione interna al training: non cambiamo il CSV originale.
    y = np.asarray(valori_train, dtype=float)
    indici = np.arange(len(y))
    validi = np.isfinite(y)
    if not validi[0] or not validi[-1]:
        raise ValueError('Interpolazione ai bordi non consentita.')
    y = np.interp(indici, indici[validi], y[validi])
    print('Mesi training:', len(y), '| Interpolati:', (~validi).sum())
    risultati.mkdir(parents=True, exist_ok=True)

    # 2. Decomposizione additiva con periodo annuale.
    stl = STL(y, period=12, robust=True).fit()
    fig, assi = plt.subplots(4, 1, figsize=(12, 9), sharex=True)
    for ax, valori, titolo in zip(assi, (y, stl.trend, stl.seasonal, stl.resid),
                                  ('Serie interpolata', 'Trend', 'Stagionalità', 'Residui')):
        ax.plot(date_train, valori, linewidth=1)
        ax.set_ylabel(titolo)
        ax.grid(alpha=.2)
    fig.suptitle('FRED: decomposizione STL del training (periodo 12)')
    fig.tight_layout()
    salva_grafico(fig, risultati / 'fred_stl.png', dpi=160)
    plt.close(fig)

    # 3. ADF sui livelli e sulle differenze mensili, con intercetta.
    delta = np.diff(y)
    righe = []
    for nome, valori in [('livelli', y), ('prima_differenza', delta)]:
        stat, p, lag, n, crit, _ = adfuller(valori, regression='c', autolag='AIC')
        righe.append(dict(serie=nome, statistica_adf=stat, p_value=p,
                          lag=lag, n_effettivo=n, critico_1=crit['1%'],
                          critico_5=crit['5%'], critico_10=crit['10%']))
        print(f'{nome}: ADF={stat:.6f}, p={p:.8g}, lag={lag}, n={n}')
    with (risultati / 'fred_adf.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(righe[0]))
        writer.writeheader()
        writer.writerows(righe)
    fig, assi = plt.subplots(2, 1, figsize=(12, 6), sharex=True)
    assi[0].plot(date_train, y)
    assi[0].set_ylabel('Punti indice')
    assi[0].set_title(f"Livelli del training · ADF p-value = {righe[0]['p_value']:.3g}")
    assi[1].plot(date_train[1:], delta)
    assi[1].set_ylabel('Differenza mensile')
    assi[1].set_title(f"Prima differenziazione · ADF p-value = {righe[1]['p_value']:.3g}")
    fig.tight_layout()
    salva_grafico(fig, risultati / 'fred_differenziazione.png', dpi=160)
    plt.close(fig)

    # 4. Correlogrammi delle differenze, fino a due anni di ritardo.
    fig, assi = plt.subplots(2, 1, figsize=(11, 7))
    plot_acf(delta, lags=24, zero=False, ax=assi[0], alpha=.05)
    plot_pacf(delta, lags=24, zero=False, ax=assi[1], alpha=.05, method='ywm')
    assi[0].set_title('ACF delle differenze mensili')
    assi[1].set_title('PACF delle differenze mensili')
    assi[1].set_xlabel('Ritardo (mesi)')
    fig.tight_layout()
    salva_grafico(fig, risultati / 'fred_acf_pacf.png', dpi=160)
    plt.close(fig)
    print('OK: 1 CSV, 3 grafici. Nessun modello di forecasting addestrato.')


def main():
    # Riutilizziamo la lettura e il controllo del calendario già collaudati.
    progetto = Path(__file__).resolve().parents[1]
    date_serie, valori = leggi_serie(progetto / 'dati' / f'{CODICE_SERIE}.csv')
    verifica_calendario(date_serie, valori)
    fine = date_serie.index(FINE_TRAIN) + 1
    if fine != 863 or date_serie[0] != date(1952, 12, 1):
        raise ValueError('Periodo di training diverso da quello concordato.')
    if np.isnan(valori[:fine]).sum() != 6:
        raise ValueError('Numero di valori mancanti diverso da quello storico.')
    diagnostica(date_serie[:fine], valori[:fine], progetto / 'risultati')


if __name__ == '__main__':
    main()

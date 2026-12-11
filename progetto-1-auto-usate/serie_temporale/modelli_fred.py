"""Confronto limitato ARIMA/SARIMA e diagnostica sul solo training FRED."""
import csv
import hashlib
import json
from datetime import date
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from stile_grafici import salva_grafico

import warnings

import matplotlib.pyplot as plt
import numpy as np
import statsmodels
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.graphics.tsaplots import plot_acf

from analisi_fred import CODICE_SERIE, leggi_serie, verifica_calendario

FINE_TRAIN = date(2024, 10, 1)


def salva_csv(percorso, righe):
    with percorso.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(righe[0]))
        writer.writeheader()
        writer.writerows(righe)


def analizza_modelli(date_train, valori_train, risultati, cache):
    # 1. Manteniamo i NaN nelle loro posizioni: il filtro di Kalman
    # gestisce i dati mancanti senza interpolazione nella stima.
    y = np.asarray(valori_train, dtype=float)
    risultati.mkdir(parents=True, exist_ok=True)
    cache.mkdir(parents=True, exist_ok=True)
    righe = []
    stimati = {}

    def stima(famiglia, ordine, stagionale):
        # 2. Stessa specificazione senza deriva e stessa serie per tutti.
        nome = f'{famiglia}{ordine}'
        if famiglia == 'SARIMA':
            nome += f'x{stagionale}'
        riga = dict(modello=nome, famiglia=famiglia, p=ordine[0], d=ordine[1],
                    q=ordine[2], P=stagionale[0], D=stagionale[1],
                    Q=stagionale[2], periodo=stagionale[3], aic='', bic='',
                    convergenza=False, selezionato=False, avvisi='')
        try:
            with warnings.catch_warnings(record=True) as avvisi:
                warnings.simplefilter('always')
                fit = ARIMA(y, order=ordine, seasonal_order=stagionale,
                            trend='n', enforce_stationarity=True,
                            enforce_invertibility=True).fit(method_kwargs={'maxiter': 100})
            riga.update(aic=float(fit.aic), bic=float(fit.bic),
                        convergenza=bool(fit.mle_retvals.get('converged', False)),
                        avvisi=' | '.join(str(a.message) for a in avvisi))
            if riga['convergenza'] and np.isfinite(fit.aic):
                stimati[nome] = fit
        except (ValueError, RuntimeError, np.linalg.LinAlgError) as exc:
            riga['avvisi'] = str(exc)
        righe.append(riga)
        print(f"{nome}: AIC={riga['aic']}, BIC={riga['bic']}, convergenza={riga['convergenza']}", flush=True)
        return riga

    def scegli(famiglia):
        validi = [r for r in righe if r['famiglia'] == famiglia and r['modello'] in stimati]
        if not validi:
            raise RuntimeError(f'Nessun modello {famiglia} convergente.')
        migliore = min(validi, key=lambda r: r['aic'])
        migliore['selezionato'] = True
        return migliore

    # 3. Quattro ordini non stagionali, guidati dai primi lag ACF/PACF.
    for ordine in [(1, 1, 0), (2, 1, 0), (3, 1, 0), (1, 1, 1)]:
        stima('ARIMA', ordine, (0, 0, 0, 0))
    arima = scegli('ARIMA')
    ordine = (arima['p'], arima['d'], arima['q'])

    # 4. Tre estensioni stagionali del miglior ARIMA (periodo annuale).
    # D=0: non imponiamo una differenziazione stagionale non dimostrata.
    for stagionale in [(1, 0, 0, 12), (0, 0, 1, 12), (1, 0, 1, 12)]:
        stima('SARIMA', ordine, stagionale)
    salva_csv(risultati / 'fred_confronto_modelli.csv', righe)
    sarima = scegli('SARIMA')
    salva_csv(risultati / 'fred_confronto_modelli.csv', righe)

    # 5. Diagnostica dei due selezionati: innovazioni standardizzate.
    # Usiamo un tratto mensile continuo dopo l'ultimo dato mancante,
    # con 12 mesi di margine e dopo il burn-in del filtro.
    mancanti = np.flatnonzero(~np.isfinite(y))
    inizio_comune = int(mancanti[-1]) + 13 if mancanti.size else 0
    selezionati = [arima, sarima]
    inizio_comune = max(inizio_comune, *(int(stimati[r['modello']].loglikelihood_burn)
                                         for r in selezionati))
    diagnostica = []
    fig, assi = plt.subplots(2, 2, figsize=(12, 7))
    for i, r in enumerate(selezionati):
        fit = stimati[r['modello']]
        residui = np.asarray(fit.filter_results.standardized_forecasts_error[0])[inizio_comune:]
        if not np.isfinite(residui).all() or not np.isfinite(y[inizio_comune:]).all():
            raise ValueError('Residui o osservazioni non validi nel tratto diagnostico.')
        gradi = r['p'] + r['q'] + r['P'] + r['Q']
        lb = acorr_ljungbox(residui, lags=[12, 24], model_df=gradi, return_df=True)
        for lag, row in lb.iterrows():
            diagnostica.append(dict(modello=r['modello'], inizio=str(date_train[inizio_comune]),
                                    fine=str(date_train[-1]), n=len(residui),
                                    media=float(residui.mean()), lag=int(lag),
                                    gradi_parametri=gradi, lb_stat=float(row['lb_stat']),
                                    p_value=float(row['lb_pvalue'])))
        assi[i, 0].plot(date_train[inizio_comune:], residui, linewidth=.8)
        assi[i, 0].axhline(0, color='black', linewidth=.7)
        assi[i, 0].set_title(r['modello'])
        plot_acf(residui, lags=24, zero=False, ax=assi[i, 1])
        assi[i, 1].set_title(f"{r['famiglia']}: ACF dei residui")
        print(f"SELEZIONATO {r['modello']}: AIC={r['aic']:.3f}; Ljung-Box p12={lb.iloc[0]['lb_pvalue']:.6g}, p24={lb.iloc[1]['lb_pvalue']:.6g}")
        # 6. Conserviamo i fit selezionati per il forecasting successivo.
        fit.save(str(cache / f"{r['famiglia'].lower()}.pkl"))
    fig.tight_layout()
    salva_grafico(fig, risultati / 'fred_residui_modelli.png', dpi=160)
    plt.close(fig)
    salva_csv(risultati / 'fred_ljung_box.csv', diagnostica)
    # Identifica esattamente il training da cui provengono i modelli.
    manifest = dict(inizio=str(date_train[0]), fine=str(date_train[-1]), n=len(y),
                    sha256_training=hashlib.sha256(y.astype('<f8').tobytes()).hexdigest(),
                    statsmodels=statsmodels.__version__, selezionati=selezionati)
    (cache / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print('OK: 7 configurazioni, 2 CSV, 1 grafico. Nessuna metrica sul test.')


def main():
    progetto = Path(__file__).resolve().parents[1]
    date_serie, valori = leggi_serie(progetto / 'dati' / f'{CODICE_SERIE}.csv')
    verifica_calendario(date_serie, valori)
    fine = date_serie.index(FINE_TRAIN) + 1
    if date_serie[0] != date(1952, 12, 1) or fine != 863 or np.isnan(valori[:fine]).sum() != 6:
        raise ValueError('Training diverso da quello concordato.')
    analizza_modelli(date_serie[:fine], valori[:fine], progetto / 'risultati',
                    progetto / 'risultati' / '.cache_blocco2' / 'fred_modelli')


if __name__ == '__main__':
    main()

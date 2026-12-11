"""Valutazione a origine fissa e previsione a 12 mesi della serie FRED."""
import hashlib
import json
from datetime import date
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from stile_grafici import salva_grafico


import matplotlib.pyplot as plt
import numpy as np
import statsmodels
from statsmodels.tsa.arima.model import ARIMA, ARIMAResults

from analisi_fred import CODICE_SERIE, leggi_serie, verifica_calendario
from modelli_fred import salva_csv


def valuta(date_serie, valori, risultati, cache):
    # 1. Conserviamo il calendario e controlliamo il training dei modelli salvati.
    y = np.asarray(valori, dtype=float)
    if len(y) != 887 or date_serie[0] != date(1952, 12, 1) or date_serie[-1] != date(2026, 10, 1):
        raise ValueError('Serie diversa da quella concordata.')
    train, test = y[:863], y[863:]
    if date_serie[862] != date(2024, 10, 1) or not np.isfinite(test).all() or np.any(test <= 0):
        raise ValueError('Suddivisione o test non valido.')
    manifest = json.loads((cache / 'manifest.json').read_text(encoding='utf-8'))
    if (manifest['sha256_training'] != hashlib.sha256(train.astype('<f8').tobytes()).hexdigest()
            or manifest['statsmodels'] != statsmodels.__version__ or manifest['n'] != len(train)):
        raise ValueError('Manifest incompatibile con la serie o la versione installata.')
    risultati.mkdir(parents=True, exist_ok=True)
    pred = {'Naive': np.full(len(test), train[-1])}
    specifiche = {}
    # 2. Nessun aggiornamento durante il test: tutte le previsioni partono da ottobre 2024.
    for r in manifest['selezionati']:
        famiglia = r['famiglia']
        fit = ARIMAResults.load(str(cache / f'{famiglia.lower()}.pkl'))
        ordine = tuple(r[k] for k in ('p', 'd', 'q'))
        stagionale = tuple(r[k] for k in ('P', 'D', 'Q', 'periodo'))
        if (tuple(fit.model.order) != ordine or tuple(fit.model.seasonal_order) != stagionale
                or not np.array_equal(np.asarray(fit.model.endog).ravel(), train, equal_nan=True)
                or not np.isclose(fit.aic, r['aic'], rtol=0, atol=1e-7)):
            raise ValueError(f'Checkpoint incoerente: {famiglia}')
        pred[famiglia] = np.asarray(fit.forecast(steps=len(test)), dtype=float)
        specifiche[famiglia] = (ordine, stagionale)
    # 3. Metriche in punti indice e MAPE in percentuale.
    righe = []
    for nome, p in pred.items():
        if p.shape != test.shape or not np.isfinite(p).all():
            raise ValueError(f'Previsioni non valide: {nome}')
        e = test - p
        r = dict(modello=nome, n=len(test), mae=float(np.mean(abs(e))),
                 rmse=float(np.sqrt(np.mean(e**2))), mape_pct=float(100*np.mean(abs(e/test))))
        righe.append(r)
        print(f"{nome}: MAE={r['mae']:.6f}, RMSE={r['rmse']:.6f}, MAPE={r['mape_pct']:.4f}%")
    salva_csv(risultati / 'fred_metriche_test.csv', righe)
    salva_csv(risultati / 'fred_previsioni_test.csv', [dict(data=str(d), reale=float(test[i]),
              **{nome: float(p[i]) for nome,p in pred.items()}) for i,d in enumerate(date_serie[863:])])
    fig, ax = plt.subplots(figsize=(11,5))
    mesi = date_serie[862:]
    ax.plot(mesi, np.r_[train[-1], test], label='Osservato', marker='o', markersize=3)
    for nome,p in pred.items():
        ax.plot(mesi, np.r_[train[-1],p], '--', label=nome)
    ax.axvline(date_serie[862],color='gray',linestyle=':',linewidth=1)
    # Riporta le metriche già calcolate: non cambia né il fit né la previsione.
    from stile_grafici import numero_it
    fig.text(.035,.02,'MAE sul test (punti indice): '+ ' · '.join(r['modello']+' '+numero_it(r['mae'],2) for r in righe),fontsize=9)
    ax.set(title='FRED: confronto delle previsioni a origine fissa (24 mesi)', ylabel='Punti indice')
    ax.legend(); ax.grid(alpha=.2); fig.autofmt_xdate(); fig.tight_layout()
    salva_grafico(fig, risultati / 'fred_forecast_test.png', dpi=160); plt.close(fig)
    # 4. Scegliamo il MAE come criterio principale dichiarato prima della valutazione.
    # Il confronto sul test è descrittivo: non costituisce una nuova validazione indipendente del vincitore.
    migliore = min(righe, key=lambda r:r['mae'])['modello']
    print('Minimo MAE sul test:', migliore)
    # 5. Una sola ristima sull'intera serie per la proiezione illustrativa.
    if migliore == 'Naive':
        # Random walk senza deriva: previsione puntuale identica alla baseline.
        ordine, stagionale = (0,1,0), (0,0,0,0)
    else:
        ordine, stagionale = specifiche[migliore]
    finale = ARIMA(y, order=ordine, seasonal_order=stagionale, trend='n',
                   enforce_stationarity=True, enforce_invertibility=True).fit(method_kwargs={'maxiter':100})
    if not finale.mle_retvals.get('converged', False):
        raise RuntimeError('Ristima finale non convergente; previsione futura non pubblicata.')
    previsione = finale.get_forecast(steps=12)
    media = np.asarray(previsione.predicted_mean)
    intervalli = np.asarray(previsione.conf_int(alpha=.05))
    if not np.isfinite(media).all() or not np.isfinite(intervalli).all():
        raise ValueError('Proiezione futura non valida.')
    future = [date(2026+(10+i)//12,(10+i)%12+1,1) for i in range(12)]
    salva_csv(risultati / 'fred_previsioni_future.csv', [dict(data=str(d), modello=migliore,
        previsione=float(media[i]), inferiore_95=float(intervalli[i,0]), superiore_95=float(intervalli[i,1]))
        for i,d in enumerate(future)])
    fig,ax=plt.subplots(figsize=(11,5))
    ax.plot(date_serie[-36:],y[-36:],label='Osservato')
    ax.plot([date_serie[-1],*future],np.r_[y[-1],media], '--',label=f'Proiezione {migliore}')
    ax.fill_between(future,intervalli[:,0],intervalli[:,1],alpha=.2,label='Intervallo di previsione 95%')
    ax.axvline(date_serie[-1],color='gray',linestyle=':')
    ax.set(title='FRED: proiezione a 12 mesi dall’ultimo dato disponibile',ylabel='Punti indice')
    ax.legend(); ax.grid(alpha=.2); fig.autofmt_xdate(); fig.tight_layout()
    salva_grafico(fig, risultati / 'fred_forecast_futuro.png',dpi=160); plt.close(fig)
    print(f'Proiezione {migliore}: {future[0]} = {media[0]:.3f}; {future[-1]} = {media[-1]:.3f}')
    print('OK: 3 CSV, 2 grafici; una ristima finale, nessun tuning.')


def main():
    progetto = Path(__file__).resolve().parents[1]
    date_serie, valori = leggi_serie(progetto / 'dati' / f'{CODICE_SERIE}.csv')
    verifica_calendario(date_serie, valori)
    valuta(date_serie, valori, progetto / 'risultati', progetto / 'risultati' / '.cache_blocco2' / 'fred_modelli')


if __name__ == '__main__':
    main()

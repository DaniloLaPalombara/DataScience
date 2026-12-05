"""2.3.4.c.3: estensione mirata AY da 150 a 250 alberi, due fold per VIN."""
from contextlib import ExitStack
from time import perf_counter
import joblib
import numpy as np
import screening_learning_rate_gradient_boosting as lr
import screening_estimators_gradient_boosting as estim

base, samples, archivio = estim.base, estim.samples, estim.archivio
RISULTATI = estim.RISULTATI
CHECKPOINT = RISULTATI / '.cache_blocco2' / 'checkpoint_affinamento_estimators_gradient_boosting_AY'
STADI = (150, 200, 250)
SUFFISSO = 'affinamento_estimators_gradient_boosting_AY'


def percorso(f, n):
    return CHECKPOINT / f'AY_fold_{f}_n_{n}.joblib'


# 1. Recupera entrambi i riferimenti e verifica le metriche prima di ogni nuovo fit.
def ricerca(dati, folds, storico, colonne_attese=base.COLONNE_AY):
    y = dati['y']; righe = []; pred = {}; nuovi = recuperati = 0
    def riga(f, n, tr, va, record):
        return estim.parametri(samples.profondita.riga_fold('AY', 20, f, tr, va, y,
            record, colonne_attese[f-1]), 'AY', n)
    for f in base.FOLD_SCREENING:
        tr, va = folds[f-1]
        matrici = base.prepara_fold_dati(dati, tr, va)
        modello, record = estim.valida_bundle(joblib.load(estim.percorso('AY', f, 150)),
            'AY', f, 150, tr, va, matrici['AY'])
        r = riga(f, 150, tr, va, record)
        for k, v in r.items():
            if k != 'configurazione' and not np.isclose(v, float(storico['AY', f, 150][k]), rtol=1e-10, atol=1e-8):
                raise ValueError(f'Riferimento incompatibile AY/{f}: {k}')
        righe.append(r); pred['AY', 150, f] = record['previsioni']
        print(f'Riferimento verificato: AY fold={f}, 150 alberi', flush=True)
        del modello, record, matrici
    # 2. Prosegue esclusivamente AY. I modelli storici non vengono sovrascritti.
    for f in base.FOLD_SCREENING:
        tr, va = folds[f-1]
        matrici = base.prepara_fold_dati(dati, tr, va)['AY']
        modello, record = estim.valida_bundle(joblib.load(estim.percorso('AY', f, 150)),
            'AY', f, 150, tr, va, matrici)
        precedente = 150
        for n in STADI[1:]:
            path = percorso(f, n)
            if path.exists():
                modello, record = estim.valida_bundle(joblib.load(path), 'AY', f, n, tr, va, matrici)
                recuperati += 1
            else:
                print(f'AY fold={f} | {precedente} -> {n} alberi', flush=True)
                record = estim.estendi(modello, record, n, matrici, y[tr], va)
                with archivio.temporaneo(path) as tmp:
                    joblib.dump(dict(identita=('AY', f, n), indici_train=tr, modello=modello, record=record), tmp, compress=3)
                nuovi += n-precedente
            r = riga(f, n, tr, va, record)
            righe.append(r); pred['AY', n, f] = record['previsioni']; precedente = n
            print(f"MAE={r['mae']:.4f} | RMSE={r['rmse']:.2f} | gap={r['gap_mae']:.2f}", flush=True)
        del modello, record, matrici
    return righe, pred, nuovi, recuperati


# 3. Riutilizza l'aggregatore OOF, con riferimento a 150 alberi.
def aggrega(righe, pred, folds, y):
    copie = [dict(r, max_depth=r['n_estimators']) for r in righe]
    g, r = base.GRIGLIA, base.RIFERIMENTO
    try:
        base.GRIGLIA = {'AY': STADI}; base.RIFERIMENTO = 150
        out, delta = base.aggrega(copie, pred, folds, y)
    finally:
        base.GRIGLIA, base.RIFERIMENTO = g, r
    for z in out + delta:
        estim.parametri(z, 'AY', z['max_depth'])
    return out, delta


def grafici(out):
    rr = {r['n_estimators']: r for r in out}
    labels = [str(n) for n in STADI]
    nota = 'Fold 1 e 2 per VIN; learning_rate=0.1; solo AY. Screening.'
    fig = base.barre_prestazioni(rr, STADI, labels, dimensioni=(10,5), larghezza=.34,
        titolo='Gradient Boosting AY: affinamento del numero di alberi')
    with archivio.temporaneo(RISULTATI / f'prestazioni_{SUFFISSO}.png') as tmp:
        with tmp.open('wb') as file: base.salva_grafico(fig, file, nota)
    fig = base.barre_tempi(rr, STADI, labels, chiave_tempo='tempo_totale',
        colori=['#477CA5' if n == 150 else '#269B72' for n in STADI], dimensioni=(10,5),
        titolo='Gradient Boosting AY: costo cumulativo dell’affinamento',
        ylabel='Tempo equivalente per due fold (s)', limite_minimo=1)
    with archivio.temporaneo(RISULTATI / f'tempi_{SUFFISSO}.png') as tmp:
        with tmp.open('wb') as file: base.salva_grafico(fig, file, nota)


# 4. Controlla la provenienza e usa un nuovo manifest senza alterare la ricetta storica.
def main():
    inizio = perf_counter(); estim.verifica_incrementale()
    with ExitStack() as stack:
        for cartella in (base.CHECKPOINT, samples.profondita.CHECKPOINT, samples.foglie.CHECKPOINT,
                         samples.feature.CHECKPOINT, samples.CHECKPOINT, estim.CHECKPOINT, CHECKPOINT):
            stack.enter_context(archivio.scrittore_unico(cartella))
        storico = lr.leggi_storico()
        inputs = [lr.CSV_STORICO, estim.CHECKPOINT/'manifest.json']
        inputs.extend(estim.percorso('AY', f, 150) for f in base.FOLD_SCREENING)
        archivio.verifica_manifest(CHECKPOINT, __file__, inputs,
            dict(modello=estim.crea('AY',150).get_params(), stadi=STADI, fold=base.FOLD_SCREENING))
        dati = base.carica_training(includi_mmr=True)
        folds = list(base.fold_vin(dati['X'], dati['y'], dati['vin']))
        base.verifica_training(dati, folds)
        righe, pred, nuovi, recuperati = ricerca(dati, folds, storico)
        out, delta = aggrega(righe, pred, folds, dati['y'])
        for nome, rr in [('fold',righe), ('screening',out), ('delta',delta)]:
            archivio.salva_csv(RISULTATI / f'{nome}_{SUFFISSO}.csv', rr)
        grafici(out)
        for r in out:
            print(f"AY N={r['n_estimators']} | MAE={r['mae']:.4f} | RMSE={r['rmse']:.2f} | gap={r['gap_mae']:.2f}")
        print(f'Alberi nuovi: {nuovi}; stadi nuovi recuperati: {recuperati}; riferimenti: 2')
        print(f'Tempo effettivo: {perf_counter()-inizio:.2f}s')
        print('SCREENING COMPLETATO. Solo AY, due fold; test set non utilizzato per selezione.')


if __name__ == '__main__':
    main()

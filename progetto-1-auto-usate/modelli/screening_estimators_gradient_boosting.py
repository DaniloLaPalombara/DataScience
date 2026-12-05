"""2.3.4.c.1: numero di alberi, learning rate fisso, due fold per VIN."""
import argparse
import csv
from contextlib import ExitStack
from time import perf_counter

import joblib
import numpy as np
import screening_subsample_gradient_boosting as samples

base = samples.base
archivio = base.archivio
RISULTATI = base.RISULTATI
CHECKPOINT = RISULTATI / '.cache_blocco2' / 'checkpoint_estimators_gradient_boosting'
CSV_PRECEDENTE = RISULTATI / 'fold_subsample_gradient_boosting.csv'
SUBSAMPLE = {'AY': 100, 'BO': 50}
STADI = (50, 75, 100, 150)


# 1. Configurazioni scelte nello screening precedente.
def crea(c, n):
    return base.modello_profondita(samples.PROFONDITA[c]).set_params(
        min_samples_leaf=samples.LEAF[c], min_samples_split=2*samples.LEAF[c],
        max_features=0.5, subsample=SUBSAMPLE[c]/100, learning_rate=0.1,
        n_estimators=n, warm_start=True)


def riferimento(c, f):
    return samples.percorso(c, 100, f) if c == 'AY' else samples.percorso_riferimento(c, f)


def percorso(c, f, n):
    return CHECKPOINT / f'{c}_fold_{f}_n_{n}.joblib'


def leggi_storico():
    samples.leggi_riferimenti()
    if not (samples.CHECKPOINT / 'manifest.json').is_file():
        raise ValueError('Manifest subsample mancante')
    inputs = [samples.CSV_PRECEDENTE, samples.feature.CHECKPOINT/'manifest.json']
    inputs.extend(samples.percorso_riferimento(c,f) for c in SUBSAMPLE for f in base.FOLD_SCREENING)
    archivio.verifica_manifest(samples.CHECKPOINT, samples.__file__, inputs,
        dict(modello=base.crea_modello().get_params(), profondita=samples.PROFONDITA,
             leaf=samples.LEAF, max_features=0.5, griglia=samples.GRIGLIA, fold=base.FOLD_SCREENING))
    with CSV_PRECEDENTE.open(encoding='utf-8-sig', newline='') as file:
        rr = list(csv.DictReader(file))
    storico = {(r['configurazione'],round(float(r['subsample'])*100),int(r['fold'])):r for r in rr}
    attesi = {(c,p,f) for c in SUBSAMPLE for p in samples.GRIGLIA for f in base.FOLD_SCREENING}
    if len(rr) != len(attesi) or set(storico) != attesi:
        raise ValueError('CSV subsample incompleto')
    return storico


# 2. Verifica sperimentale di warm_start sulla versione locale di sklearn.
def verifica_incrementale():
    from scipy.sparse import csr_matrix
    rng = np.random.default_rng(42)
    X = csr_matrix(rng.normal(size=(240, 16)))
    y = rng.normal(size=240) + 3*X[:,0].toarray().ravel()
    for c in SUBSAMPLE:
        diretto = crea(c, 20).set_params(verbose=0).fit(X,y)
        inc = crea(c, 10).set_params(verbose=0).fit(X,y)
        inc = joblib_load_roundtrip(inc)
        inc.set_params(n_estimators=20).fit(X,y)
        np.testing.assert_array_equal(diretto.predict(X),inc.predict(X))
        for a,b in zip(diretto.estimators_.ravel(),inc.estimators_.ravel()):
            for k in ('children_left','children_right','feature','threshold','value'):
                np.testing.assert_array_equal(getattr(a.tree_,k),getattr(b.tree_,k))
    print('OK: warm_start e fit diretto equivalenti sui dati sintetici.',flush=True)


def joblib_load_roundtrip(modello):
    from io import BytesIO
    file = BytesIO()
    joblib.dump(modello,file)
    file.seek(0)
    return joblib.load(file)


# 3. Ogni stadio ha un checkpoint immutabile contenente modello e previsioni.
def valida_bundle(bundle,c,f,n,tr,va,matrici):
    modello, record = bundle['modello'], bundle['record']
    if bundle['identita'] != (c,f,n) or not np.array_equal(bundle['indici_train'],tr):
        raise ValueError('Identita del modello incompatibile')
    if modello.get_params() != crea(c,n).get_params() or len(modello.estimators_) != n:
        raise ValueError('Parametri o numero di alberi incompatibili')
    if not np.array_equal(record['indici_val'],va):
        raise ValueError('Indici di validazione incompatibili')
    base.verifica_record(record,matrici['numero_feature'])
    np.testing.assert_array_equal(modello.predict(matrici['val']),record['previsioni'])
    return modello,record


def estendi(modello,record,n,matrici,y_train,va):
    # Non modificare learning_rate o altri iperparametri durante la prosecuzione.
    cumulativo = 0 if record is None else float(record['tempo_addestramento'])
    modello.set_params(n_estimators=n)
    t = perf_counter()
    modello.fit(matrici['train'],y_train)
    fit = perf_counter()-t
    t = perf_counter()
    pred = modello.predict(matrici['val'])
    tp = perf_counter()-t
    t = perf_counter()
    mae_train = float(np.mean(np.abs(y_train-modello.predict(matrici['train']))))
    alberi = modello.estimators_.ravel()
    if len(alberi)!=n or pred.shape!=va.shape or not np.isfinite(pred).all():
        raise ValueError('Previsioni o numero di alberi non validi')
    return dict(indici_val=va,previsioni=pred,numero_feature=matrici['numero_feature'],
        mae_training=mae_train,foglie_medie_albero=float(np.mean([a.get_n_leaves() for a in alberi])),
        profondita_media_albero=float(np.mean([a.get_depth() for a in alberi])),
        tempo_preprocessing=matrici['tempo_preprocessing'],tempo_addestramento=cumulativo+fit,
        tempo_previsione=tp,tempo_diagnostica=perf_counter()-t)


def parametri(r,c,n):
    samples.parametri(r,c,SUBSAMPLE[c])
    r.update(n_estimators=n,learning_rate=0.1)
    return r


# 4. Controlla tutti i riferimenti prima dei fit; ricostruisce 50 alberi una sola volta.
def ricerca(dati,folds,storico,stadi,colonne_attese=base.COLONNE_AY):
    y=dati['y']; righe=[]; pred={}; riferimenti={}; nuovi=0; recuperati=0
    for f in base.FOLD_SCREENING:
        tr,va=folds[f-1]
        for c in SUBSAMPLE:
            record=archivio.leggi_previsioni(riferimento(c,f),va)
            r=samples.parametri(samples.profondita.riga_fold(c,samples.PROFONDITA[c],f,tr,va,y,record,
                colonne_attese[f-1]+int(c=='BO')),c,SUBSAMPLE[c])
            for k,v in r.items():
                if k!='configurazione' and not np.isclose(v,float(storico[c,SUBSAMPLE[c],f][k]),rtol=1e-10,atol=1e-8):
                    raise ValueError(f'Riferimento incompatibile {c}/{f}: {k}')
            riferimenti[c,f]=record
            print(f'Riferimento verificato: {c} fold={f}, 50 alberi',flush=True)
    for f in base.FOLD_SCREENING:
        tr,va=folds[f-1]
        matrici=base.prepara_fold_dati(dati,tr,va)
        for c in SUBSAMPLE:
            modello=crea(c,50); record=None; precedente=0
            for n in stadi:
                path=percorso(c,f,n)
                print(f'{c} fold={f} | {n} alberi',flush=True)
                if path.exists():
                    # Caricare esclusivamente checkpoint locali creati da questo script.
                    modello,record=valida_bundle(joblib.load(path),c,f,n,tr,va,matrici[c])
                    recuperati+=1
                else:
                    record=estendi(modello,record,n,matrici[c],y[tr],va)
                    nuovi+=n-precedente
                    if n==50:
                        np.testing.assert_array_equal(record['previsioni'],riferimenti[c,f]['previsioni'])
                    with archivio.temporaneo(path) as tmp:
                        joblib.dump(dict(identita=(c,f,n),indici_train=tr,modello=modello,record=record),tmp,compress=3)
                if n==50:
                    np.testing.assert_array_equal(record['previsioni'],riferimenti[c,f]['previsioni'])
                    print('OK: previsioni storiche a 50 alberi identiche.',flush=True)
                r=parametri(samples.profondita.riga_fold(c,samples.PROFONDITA[c],f,tr,va,y,record,
                    colonne_attese[f-1]+int(c=='BO')),c,n)
                righe.append(r); pred[c,n,f]=record['previsioni']; precedente=n
                print(f"MAE={r['mae']:.2f} | RMSE={r['rmse']:.2f} | gap={r['gap_mae']:.2f} | fit cumulativo={r['tempo_addestramento']:.2f}s",flush=True)
            del modello,record
        del matrici
    return righe,pred,nuovi,recuperati


# 5. Aggregazione OOF esistente, con chiave sperimentale numero di alberi.
def aggrega(righe,pred,folds,y,stadi):
    copie=[dict(r,max_depth=r['n_estimators']) for r in righe]
    g,r=base.GRIGLIA,base.RIFERIMENTO
    try:
        base.GRIGLIA={c:stadi for c in SUBSAMPLE}; base.RIFERIMENTO=50
        out,delta=base.aggrega(copie,pred,folds,y)
    finally:
        base.GRIGLIA,base.RIFERIMENTO=g,r
    for z in out+delta:
        parametri(z,z['configurazione'],z['max_depth'])
    return out,delta


def grafici(out,stadi):
    nota='Fold 1 e 2 per VIN; learning_rate=0.1; fit incrementale. Screening.'
    for c in SUBSAMPLE:
        rr={r['n_estimators']:r for r in out if r['configurazione']==c}
        labels=[str(n) for n in stadi]
        fig=base.barre_prestazioni(rr,stadi,labels,dimensioni=(10,5),larghezza=.34,
            titolo=f'Gradient Boosting {c}: numero di alberi')
        with archivio.temporaneo(RISULTATI/f'prestazioni_estimators_gradient_boosting_{c}.png') as tmp:
            with tmp.open('wb') as file: base.salva_grafico(fig,file,nota)
        fig=base.barre_tempi(rr,stadi,labels,chiave_tempo='tempo_totale',
            colori=['#269B72' if rr[n]['candidato']=='si' else '#477CA5' for n in stadi],
            dimensioni=(10,5),titolo=f'Gradient Boosting {c}: costo cumulativo degli alberi',
            ylabel='Tempo equivalente per due fold (s)',limite_minimo=1)
        with archivio.temporaneo(RISULTATI/f'tempi_estimators_gradient_boosting_{c}.png') as tmp:
            with tmp.open('wb') as file: base.salva_grafico(fig,file,nota)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--massimo',type=int,choices=(75,100,150),default=100)
    args=parser.parse_args(); stadi=tuple(n for n in STADI if n<=args.massimo)
    inizio=perf_counter(); verifica_incrementale()
    with ExitStack() as stack:
        for cartella in (base.CHECKPOINT,samples.profondita.CHECKPOINT,samples.foglie.CHECKPOINT,
                         samples.feature.CHECKPOINT,samples.CHECKPOINT,CHECKPOINT):
            stack.enter_context(archivio.scrittore_unico(cartella))
        storico=leggi_storico()
        inputs=[CSV_PRECEDENTE,samples.CHECKPOINT/'manifest.json']
        inputs.extend(riferimento(c,f) for c in SUBSAMPLE for f in base.FOLD_SCREENING)
        # Il massimo richiesto non cambia la ricetta: si puo estendere a 150.
        archivio.verifica_manifest(CHECKPOINT,__file__,inputs,
            dict(modelli={c:crea(c,50).get_params() for c in SUBSAMPLE},stadi=STADI,fold=base.FOLD_SCREENING))
        dati=base.carica_training(includi_mmr=True)
        folds=list(base.fold_vin(dati['X'],dati['y'],dati['vin']))
        base.verifica_training(dati,folds)
        righe,pred,nuovi,recuperati=ricerca(dati,folds,storico,stadi)
        out,delta=aggrega(righe,pred,folds,dati['y'],stadi)
        for nome,rr in [('fold',righe),('screening',out),('delta',delta)]:
            archivio.salva_csv(RISULTATI/f'{nome}_estimators_gradient_boosting.csv',rr)
        grafici(out,stadi)
        for r in out:
            print(f"{r['configurazione']} N={r['n_estimators']} | MAE={r['mae']:.4f} | RMSE={r['rmse']:.2f} | gap={r['gap_mae']:.2f}")
        print(f'Alberi nuovi nella sessione: {nuovi}; stadi recuperati: {recuperati}')
        print(f'Tempo effettivo: {perf_counter()-inizio:.2f}s')
        print('SCREENING COMPLETATO. Solo due fold; test set non utilizzato per selezione.')


if __name__=='__main__':
    main()

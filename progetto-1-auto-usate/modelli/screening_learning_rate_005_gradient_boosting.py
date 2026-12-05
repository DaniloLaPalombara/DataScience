"""2.3.4.c.2.b: learning rate 0.05, confronto con gli stadi storici a 0.10 e 0.20."""
import csv
from contextlib import ExitStack
from time import perf_counter

import joblib
import numpy as np
import screening_learning_rate_gradient_boosting as lr020

estim = lr020.estim

base, samples, archivio = estim.base, estim.samples, estim.archivio
RISULTATI = estim.RISULTATI
CHECKPOINT = RISULTATI / '.cache_blocco2' / 'checkpoint_learning_rate_005_gradient_boosting'
CSV_STORICO = RISULTATI / 'fold_learning_rate_020_gradient_boosting.csv'
STADI = (100, 150, 200)
# Chiave intera univoca per riutilizzare l'aggregatore OOF condiviso.
GRIGLIA = lr020.GRIGLIA + tuple(3000+n for n in STADI)
RIFERIMENTO = 1150


# 1. Stessa struttura, nuovo learning rate: nessun riuso di alberi a 0.10.
def crea(c, n):
    return estim.crea(c, n).set_params(learning_rate=0.05)


def percorso(c, f, n):
    return CHECKPOINT / f'{c}_fold_{f}_lr_005_n_{n}.joblib'


def parametri(r, c, codice):
    lr, n = divmod(codice, 1000)
    estim.parametri(r, c, n)
    r['learning_rate'] = {1: 0.1, 2: 0.2, 3: 0.05}[lr]
    return r


# 2. Verifica warm_start anche con il nuovo learning rate.
def verifica_incrementale():
    from scipy.sparse import csr_matrix
    rng = np.random.default_rng(42)
    X = csr_matrix(rng.normal(size=(240, 16)))
    y = rng.normal(size=240) + 3*X[:, 0].toarray().ravel()
    for c in estim.SUBSAMPLE:
        diretto = crea(c, 20).set_params(verbose=0).fit(X, y)
        inc = crea(c, 10).set_params(verbose=0).fit(X, y)
        inc = estim.joblib_load_roundtrip(inc)
        inc.set_params(n_estimators=20).fit(X, y)
        np.testing.assert_array_equal(diretto.predict(X), inc.predict(X))
        for a,b in zip(diretto.estimators_.ravel(), inc.estimators_.ravel()):
            for k in ('children_left','children_right','feature','threshold','value'):
                np.testing.assert_array_equal(getattr(a.tree_, k), getattr(b.tree_, k))
    print('OK: warm_start equivalente al fit diretto con learning_rate=0.05.', flush=True)


# 3. Controllo della catena storica e delle metriche pubblicate.
def leggi_storico():
    # Verifica anche la catena dei manifest precedente, senza modificare i file.
    lr020.leggi_storico()
    if not (lr020.CHECKPOINT / 'manifest.json').is_file():
        raise ValueError('Manifest learning rate 0.20 mancante')
    from pathlib import Path
    inputs = [lr020.CSV_STORICO, estim.CHECKPOINT/'manifest.json']
    inputs.extend(estim.percorso(c,f,n) for c in estim.SUBSAMPLE for f in base.FOLD_SCREENING for n in estim.STADI)
    inputs.append(Path(estim.__file__))
    archivio.verifica_manifest(lr020.CHECKPOINT, lr020.__file__, inputs,
        dict(modelli={c:lr020.crea(c,25).get_params() for c in estim.SUBSAMPLE},
             stadi=lr020.STADI, fold=base.FOLD_SCREENING))
    with CSV_STORICO.open(encoding='utf-8-sig', newline='') as file:
        rr = list(csv.DictReader(file))
    storico = {(r['configurazione'],int(r['fold']),float(r['learning_rate']),int(r['n_estimators'])):r for r in rr}
    attesi = {(c,f,lr,n) for c in estim.SUBSAMPLE for f in base.FOLD_SCREENING
              for lr,stadi in ((0.1,estim.STADI),(0.2,lr020.STADI)) for n in stadi}
    if len(rr)!=len(attesi) or set(storico)!=attesi:
        raise ValueError('CSV storico learning rate incompleto')
    return storico


def valida_nuovo(bundle,c,f,n,tr,va,matrici,lr):
    # Controllo identita, parametri, indici e previsioni del modello salvato.
    modello, record = bundle['modello'], bundle['record']
    atteso = estim.crea(c,n).set_params(learning_rate=lr)
    if (bundle['identita']!=(c,f,lr,n) or not np.array_equal(bundle['indici_train'],tr)
        or not np.array_equal(record['indici_val'],va)
        or modello.get_params()!=atteso.get_params() or len(modello.estimators_)!=n):
        raise ValueError('Checkpoint learning rate incompatibile')
    base.verifica_record(record,matrici['numero_feature'])
    np.testing.assert_array_equal(modello.predict(matrici['val']),record['previsioni'])
    return modello,record


def riga(c,f,codice,tr,va,y,record,colonne):
    return parametri(samples.profondita.riga_fold(c,samples.PROFONDITA[c],f,tr,va,y,record,colonne),c,codice)


# 4. Recupera tutti i riferimenti PRIMA di addestrare i nuovi modelli.
def ricerca(dati, folds, storico, colonne_attese=base.COLONNE_AY):
    y=dati['y']; righe=[]; pred={}; nuovi=recuperati=0
    for f in base.FOLD_SCREENING:
        tr,va=folds[f-1]
        matrici=base.prepara_fold_dati(dati,tr,va)
        for c in estim.SUBSAMPLE:
            colonne=colonne_attese[f-1]+int(c=='BO')
            for lr,stadi,offset in ((0.1,estim.STADI,1000),(0.2,lr020.STADI,2000)):
                for n in stadi:
                    if lr==0.1:
                        modello,record=estim.valida_bundle(joblib.load(estim.percorso(c,f,n)),c,f,n,tr,va,matrici[c])
                    else:
                        modello,record=valida_nuovo(joblib.load(lr020.percorso(c,f,n)),c,f,n,tr,va,matrici[c],lr)
                    r=riga(c,f,offset+n,tr,va,y,record,colonne)
                    for k,v in r.items():
                        if k!='configurazione' and not np.isclose(v,float(storico[c,f,lr,n][k]),rtol=1e-10,atol=1e-8):
                            raise ValueError(f'Riferimento incompatibile {c}/{f}/{lr}/{n}: {k}')
                    righe.append(r); pred[c,offset+n,f]=record['previsioni']
                    print(f'Riferimento verificato: {c} fold={f} lr={lr:.2f} N={n}',flush=True)
                    del modello,record
        del matrici
    # 5. Nuovi fit incrementali; ogni stadio ha un checkpoint separato.
    for f in base.FOLD_SCREENING:
        tr,va=folds[f-1]; matrici=base.prepara_fold_dati(dati,tr,va)
        for c in estim.SUBSAMPLE:
            modello=crea(c,STADI[0]); record=None; precedente=0
            for n in STADI:
                path=percorso(c,f,n)
                print(f'{c} fold={f} | lr=0.05 | {n} alberi',flush=True)
                if path.exists():
                    bundle=joblib.load(path) # Solo checkpoint locali fidati.
                    modello,record=valida_nuovo(bundle,c,f,n,tr,va,matrici[c],0.05)
                    recuperati+=1
                else:
                    record=estim.estendi(modello,record,n,matrici[c],y[tr],va)
                    nuovi+=n-precedente
                    with archivio.temporaneo(path) as tmp:
                        joblib.dump(dict(identita=(c,f,0.05,n),indici_train=tr,modello=modello,record=record),tmp,compress=3)
                r=riga(c,f,3000+n,tr,va,y,record,colonne_attese[f-1]+int(c=='BO'))
                righe.append(r); pred[c,3000+n,f]=record['previsioni']; precedente=n
                print(f"MAE={r['mae']:.2f} | RMSE={r['rmse']:.2f} | gap={r['gap_mae']:.2f}",flush=True)
            del modello,record
        del matrici
    return righe,pred,nuovi,recuperati


# 6. Aggregazione OOF sulle stesse osservazioni e confronto con lr=0.10, N=150.
def aggrega(righe,pred,folds,y):
    copie=[dict(r,max_depth={0.1:1000,0.2:2000,0.05:3000}[r['learning_rate']]+r['n_estimators']) for r in righe]
    g,r=base.GRIGLIA,base.RIFERIMENTO
    try:
        base.GRIGLIA={c:GRIGLIA for c in estim.SUBSAMPLE}; base.RIFERIMENTO=RIFERIMENTO
        out,delta=base.aggrega(copie,pred,folds,y)
    finally:
        base.GRIGLIA,base.RIFERIMENTO=g,r
    for z in out+delta:
        parametri(z,z['configurazione'],z['max_depth'])
    return out,delta


def grafici(out):
    nota='Fold 1 e 2 per VIN; confronto con lr=0.10, N=150. Screening.'
    for c in estim.SUBSAMPLE:
        rr={{0.1:1000,0.2:2000,0.05:3000}[r['learning_rate']]+r['n_estimators']:r for r in out if r['configurazione']==c}
        labels=[f'lr={ {1:0.1,2:0.2,3:0.05}[p//1000]:.2f}\nN={p%1000}' for p in GRIGLIA]
        fig=base.barre_prestazioni(rr,GRIGLIA,labels,dimensioni=(12,5),larghezza=.34,
            titolo=f'Gradient Boosting {c}: learning rate e numero di alberi')
        with archivio.temporaneo(RISULTATI/f'prestazioni_learning_rate_005_gradient_boosting_{c}.png') as tmp:
            with tmp.open('wb') as file: base.salva_grafico(fig,file,nota)
        fig=base.barre_tempi(rr,GRIGLIA,labels,chiave_tempo='tempo_totale',
            colori=['#269B72' if rr[p]['candidato']=='si' else '#477CA5' for p in GRIGLIA],
            dimensioni=(12,5),titolo=f'Gradient Boosting {c}: costo del learning rate',
            ylabel='Tempo equivalente per due fold (s)',limite_minimo=1)
        with archivio.temporaneo(RISULTATI/f'tempi_learning_rate_005_gradient_boosting_{c}.png') as tmp:
            with tmp.open('wb') as file: base.salva_grafico(fig,file,nota)


def main():
    inizio=perf_counter(); verifica_incrementale()
    with ExitStack() as stack:
        for cartella in (base.CHECKPOINT,samples.profondita.CHECKPOINT,samples.foglie.CHECKPOINT,
                         samples.feature.CHECKPOINT,samples.CHECKPOINT,estim.CHECKPOINT,lr020.CHECKPOINT,CHECKPOINT):
            stack.enter_context(archivio.scrittore_unico(cartella))
        storico=leggi_storico()
        inputs=[CSV_STORICO,estim.CHECKPOINT/'manifest.json',lr020.CHECKPOINT/'manifest.json']
        inputs.extend(estim.percorso(c,f,n) for c in estim.SUBSAMPLE for f in base.FOLD_SCREENING for n in estim.STADI)
        from pathlib import Path
        inputs.extend(lr020.percorso(c,f,n) for c in estim.SUBSAMPLE for f in base.FOLD_SCREENING for n in lr020.STADI)
        inputs.extend([Path(estim.__file__),Path(lr020.__file__)])
        archivio.verifica_manifest(CHECKPOINT,__file__,inputs,
            dict(modelli={c:crea(c,100).get_params() for c in estim.SUBSAMPLE},stadi=STADI,fold=base.FOLD_SCREENING))
        dati=base.carica_training(includi_mmr=True)
        folds=list(base.fold_vin(dati['X'],dati['y'],dati['vin']))
        base.verifica_training(dati,folds)
        righe,pred,nuovi,recuperati=ricerca(dati,folds,storico)
        out,delta=aggrega(righe,pred,folds,dati['y'])
        for nome,rr in [('fold',righe),('screening',out),('delta',delta)]:
            archivio.salva_csv(RISULTATI/f'{nome}_learning_rate_005_gradient_boosting.csv',rr)
        grafici(out)
        for r in out:
            print(f"{r['configurazione']} lr={r['learning_rate']:.2f} N={r['n_estimators']} | MAE={r['mae']:.4f} | RMSE={r['rmse']:.2f} | gap={r['gap_mae']:.2f}")
        print(f'Alberi nuovi: {nuovi}; stadi nuovi recuperati: {recuperati}; riferimenti storici: 28')
        print(f'Tempo effettivo: {perf_counter()-inizio:.2f}s')
        print('SCREENING COMPLETATO. Solo due fold; test set non utilizzato per selezione.')


if __name__=='__main__':
    main()

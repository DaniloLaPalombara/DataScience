"""2.4.c-e: fit definitivo, checkpoint e valutazione sul test storico.
Non modifica preprocessing, checkpoint OOF o iperparametri selezionati.
"""
import csv
import gc
import hashlib
from time import perf_counter

import joblib
import numpy as np
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.utils.validation import check_is_fitted

import archivio
import cache_fold
from metriche import calcola_metriche
from prepara_test_finale import ROOT, DEST as PREP, HASH_CSV, HASH_INDICI, HASH_Y, pp, verifica

RISULTATI = ROOT / 'risultati'
DEST = RISULTATI / '.cache_blocco2/checkpoint_test_finale'
NOMI = {'lineare':'Linear Regression', 'ridge':'Ridge', 'albero':'Decision Tree',
        'forest':'Random Forest', 'gb':'Gradient Boosting'}


# 1. Iperparametri congelati prima di osservare le metriche del test.
def crea_modello(nome, c):
    ay = c == 'AY'
    if nome == 'lineare':
        return LinearRegression(tol=1e-6)
    if nome == 'ridge':
        return Ridge(alpha=.01 if ay else 100, solver='lsqr', tol=1e-6,
                     max_iter=10000, fit_intercept=True)
    if nome == 'albero':
        return DecisionTreeRegressor(criterion='squared_error', splitter='best',
            max_depth=None if ay else 10, min_samples_leaf=5 if ay else 20,
            min_samples_split=10 if ay else 40, max_features=None, random_state=42)
    if nome == 'forest':
        return RandomForestRegressor(n_estimators=50, criterion='squared_error',
            max_depth=None if ay else 15, min_samples_leaf=5 if ay else 10,
            min_samples_split=10 if ay else 20, max_features=.5,
            max_samples=1.0 if ay else .8, bootstrap=True, n_jobs=4,
            random_state=42, oob_score=False, warm_start=True)
    if nome == 'gb':
        return GradientBoostingRegressor(loss='squared_error', learning_rate=.1,
            n_estimators=250 if ay else 150, max_depth=20 if ay else 12,
            min_samples_leaf=5 if ay else 10, min_samples_split=10 if ay else 20,
            max_features=.5, subsample=1.0 if ay else .5, random_state=42,
            n_iter_no_change=None, verbose=1, warm_start=True)
    raise ValueError(f'Modello sconosciuto: {nome}')


# 2. Rilegge le matrici preparate e verifica provenienza e allineamento.
def carica_preparazione():
    riferimenti = [PREP / n for n in ('manifest.json','matrici.npz','dati.npz','preprocessore.joblib')]
    verifica(all(p.is_file() for p in riferimenti), 'Preparazione finale incompleta')
    archivio.verifica_manifest(PREP, 'prepara_test_finale.py', [],
        dict(schema_preparazione=1, soglia=pp.SOGLIA, numerica=pp.STRATEGIA_NUMERICA,
             categorica=pp.STRATEGIA_CATEGORICA, configurazioni=['AY','BO']))
    chiave = hashlib.sha256((HASH_CSV+HASH_INDICI+'test_finale_v1').encode()).hexdigest()
    with np.load(PREP/'dati.npz', allow_pickle=False) as z:
        dati = {k:z[k] for k in z.files}
    verifica(dati['chiave'].item()==chiave, 'Chiave preparazione diversa')
    for parte,n in [('train',447030),('test',111769)]:
        for k in ('y','mmr','indici'):
            a = dati[k+'_'+parte]
            verifica(a.shape==(n,) and np.isfinite(a).all(), f'Dati non validi: {k} {parte}')
        verifica(np.all(dati['y_'+parte]>=1) and np.all(dati['mmr_'+parte]>0), 'Prezzi non validi')
    verifica(cache_fold.impronta(dati['indici_train'])==HASH_INDICI, 'Indici training diversi')
    verifica(hashlib.sha256(dati['y_train'].tobytes()).hexdigest()==HASH_Y, 'Target training diverso')
    verifica(np.array_equal(np.sort(np.r_[dati['indici_train'],dati['indici_test']]),np.arange(558799)), 'Split incompleto o sovrapposto')
    matrici = cache_fold.leggi(PREP/'matrici.npz',chiave,447030,111769,True)
    # Si caricano esclusivamente artefatti Joblib locali prodotti dal progetto.
    stato = joblib.load(PREP/'preprocessore.joblib')
    for c,p in [('AY',3713),('BO',3714)]:
        m=matrici[c]
        pp.verifica_matrici(m['train'],m['val'],447030,111769)
        verifica(m['numero_feature']==p==len(stato['nomi_'+c]), 'Feature non allineate')
    verifica(stato['nomi_BO']==stato['nomi_AY']+['mmr'], 'Ordine BO diverso')
    return dati, matrici, riferimenti


# 3. Checkpoint per modello completo: un fit interrotto si ripete, quelli
# terminati e salvati vengono recuperati. Non si caricano modelli esterni.
def controlla_modello(stato, modello, X, nome):
    m=stato['modello']
    verifica(type(m) is type(modello) and m.get_params()==modello.get_params(), f'Parametri diversi: {nome}')
    check_is_fitted(m)
    verifica(m.n_features_in_==X.shape[1], f'Feature diverse: {nome}')
    if hasattr(m,'estimators_'):
        verifica(len(m.estimators_)==m.n_estimators, f'Ensemble incompleto: {nome}')
    verifica(np.isfinite(stato['tempo_addestramento']) and stato['tempo_addestramento']>=0, 'Tempo non valido')
    return m


def fit_o_recupera(nome, c, X, y):
    path=DEST/f'{nome}_{c}.joblib'
    modello=crea_modello(nome,c)
    if path.exists():
        stato=joblib.load(path)
        controlla_modello(stato,modello,X,path.name)
        return stato,'recuperato'
    print(f'FIT {NOMI[nome]} {c}',flush=True)
    t=perf_counter(); modello.fit(X,y); tempo=perf_counter()-t
    stato=dict(modello=modello,tempo_addestramento=tempo)
    controlla_modello(stato,crea_modello(nome,c),X,path.name)
    # Compressione e rilettura prima della pubblicazione atomica del checkpoint.
    with archivio.temporaneo(path) as tmp:
        joblib.dump(stato,tmp,compress=3)
        letto=joblib.load(tmp)
        controlla_modello(letto,crea_modello(nome,c),X,path.name)
        # Verifica numerica su un piccolo campione del solo training.
        np.testing.assert_allclose(modello.predict(X[:128]),letto['modello'].predict(X[:128]),rtol=1e-12,atol=1e-9)
        del letto
    return stato,'nuovo fit'


# 4. Metriche comuni, con residui osservato meno previsto e clipping fissato.
def metriche(y,p):
    verifica(p.shape==y.shape and np.isfinite(p).all(),'Previsioni non valide')
    return dict(**calcola_metriche(y,p), p90=float(np.quantile(np.abs(y-p),.9)),
                p95=float(np.quantile(np.abs(y-p),.95)))


def main():
    inizio=perf_counter()
    with archivio.scrittore_unico(DEST):
        dati,matrici,riferimenti=carica_preparazione()
        parametri={f'{n}_{c}':crea_modello(n,c).get_params() for c in ('AY','BO') for n in NOMI}
        archivio.verifica_manifest(DEST,__file__,riferimenti,dict(modelli=parametri,clipping=1.0))
        print('Preparazione e manifest verificati.',flush=True)
        nuovi=0
        # Tutti i fit vengono conclusi prima di calcolare metriche sul test.
        for nome in NOMI:
            for c in ('AY','BO'):
                stato,origine=fit_o_recupera(nome,c,matrici[c]['train'],dati['y_train'])
                nuovi+=int(origine=='nuovo fit')
                print(f'OK {nome}_{c}: {origine}, fit={stato["tempo_addestramento"]:.2f} s',flush=True)
                del stato; gc.collect()
        print('Tutti i 10 modelli disponibili. Inizio valutazione test.',flush=True)
        righe=[]; y=dati['y_test']; predizioni=dict(indici=dati['indici_test'],y=y,mmr=dati['mmr_test'])
        for c in ('AY','BO'):
            for nome in NOMI:
                stato=joblib.load(DEST/f'{nome}_{c}.joblib')
                modello=controlla_modello(stato,crea_modello(nome,c),matrici[c]['train'],f'{nome}_{c}')
                t=perf_counter(); p=np.asarray(modello.predict(matrici[c]['val']),dtype=float); tempo=perf_counter()-t
                predizioni[f'{nome}_{c}_originale']=p
                corrette=np.maximum(1.,p); predizioni[f'{nome}_{c}']=corrette
                for strategia,v in [('originale',p),('clipping_1',corrette)]:
                    r=dict(modello=NOMI[nome],configurazione=c,strategia=strategia,n=len(y),
                           numero_feature=matrici[c]['numero_feature'],
                           tempo_addestramento=stato['tempo_addestramento'],tempo_previsione=tempo,
                           modificate=int(np.count_nonzero(v!=p)),**metriche(y,v))
                    righe.append(r)
                    if strategia=='clipping_1':
                        verifica(r['negative']==0 and np.all(v>=1),'Clipping non valido')
                        print(f'{NOMI[nome]:20s} {c} MAE={r["mae"]:.6f} RMSE={r["rmse"]:.6f} R2={r["r2"]:.6f}',flush=True)
                del modello,stato; gc.collect()
        # Il benchmark non è un regressore addestrato e non ha tempi di fit.
        righe.append(dict(modello='MMR diretto',configurazione='BO',strategia='originale',n=len(y),
                          numero_feature=1,tempo_addestramento='',tempo_previsione='',modificate=0,
                          **metriche(y,dati['mmr_test'])))
        archivio.salva_npz(DEST/'previsioni_test.npz',**predizioni)
        with np.load(DEST/'previsioni_test.npz',allow_pickle=False) as z:
            verifica(set(z.files)==set(predizioni),'Archivio previsioni incompleto')
            for k,v in predizioni.items():
                np.testing.assert_array_equal(z[k],v)
        archivio.salva_csv(RISULTATI/'risultati_test_finale.csv',righe)
        print(f'OK: {nuovi} nuovi fit, {10-nuovi} recuperati; {len(righe)} righe metriche.',flush=True)
        print(f'Tempo effettivo sessione: {perf_counter()-inizio:.2f} s',flush=True)
        print('Modelli e previsioni salvati in:',DEST,flush=True)


if __name__=='__main__':
    main()

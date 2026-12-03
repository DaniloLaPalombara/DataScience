"""Screening della struttura Random Forest: 10 alberi, due fold per VIN."""
import json
from pathlib import Path
from time import perf_counter

import matplotlib.pyplot as plt
import numpy as np
import scipy
import sklearn
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupKFold

from preprocessing import CARTELLA_PROGETTO, NUMERO_FOLD, carica_training, prepara_configurazioni
from valutazione import calcola_metriche, salva_csv
from ottimizzazione_profondita_albero import hash_file, salva_checkpoint, leggi_checkpoint, salva_figura

# 1. Griglia sperimentale: profondita, foglia minima, split minimo.
GRIGLIA = {
    'AY': {'R': (20, 10, 20), 'A': (40, 10, 20), 'B': (None, 10, 20), 'C': (None, 5, 10)},
    'BO': {'R': (20, 10, 20), 'D': (10, 10, 20), 'E': (10, 20, 40), 'F': (15, 10, 20)},
}
PARAMETRI = dict(n_estimators=10, criterion='squared_error', max_features=.3,
                 max_samples=.8, bootstrap=True, n_jobs=4, random_state=42, oob_score=False)
RISULTATI = CARTELLA_PROGETTO / 'risultati'
CHECKPOINT = RISULTATI / 'checkpoint_struttura_random_forest'
FOLD_SCREENING = (1, 2)

# 2. Manifest: identifica codice, dati e parametri. Non include script futuri.
def verifica_manifest():
    CHECKPOINT.mkdir(parents=True, exist_ok=True)
    files = [Path(__file__).resolve(), CARTELLA_PROGETTO/'dati'/'vendite_filtrate.csv',
             *(CARTELLA_PROGETTO/'modelli'/n for n in ('preprocessing.py','valutazione.py','divisione_vin.py','ottimizzazione_profondita_albero.py')),
             *sorted((CARTELLA_PROGETTO/'feature_engineering').glob('*.py'))]
    m = dict(griglia=GRIGLIA, parametri=PARAMETRI, fold=NUMERO_FOLD,
             screening=FOLD_SCREENING, numpy=np.__version__, scipy=scipy.__version__, sklearn=sklearn.__version__,
             file={str(p.relative_to(CARTELLA_PROGETTO)):hash_file(p) for p in files})
    m = json.loads(json.dumps(m))
    p = CHECKPOINT/'manifest.json'
    if p.exists():
        if json.loads(p.read_text(encoding='utf-8')) != m:
            raise RuntimeError('Manifest incompatibile: conservare i checkpoint prima di ripartire.')
    else:
        tmp=p.with_suffix('.tmp'); tmp.write_text(json.dumps(m,indent=2),encoding='utf-8'); tmp.replace(p)

# 3. Addestra una foresta, registra diagnostica e previsioni di validazione.
def addestra(c, s, matrici, y_train, va):
    p,l,n = GRIGLIA[c][s]
    modello = RandomForestRegressor(max_depth=p, min_samples_leaf=l, min_samples_split=n, **PARAMETRI)
    t=perf_counter(); modello.fit(matrici['train'], y_train); fit=perf_counter()-t
    t=perf_counter(); pred=modello.predict(matrici['val']); previsione=perf_counter()-t
    t=perf_counter()
    mae_train=float(np.mean(np.abs(y_train-modello.predict(matrici['train']))))
    foglie=np.array([a.get_n_leaves() for a in modello.estimators_])
    profondita=np.array([a.get_depth() for a in modello.estimators_])
    nodi=np.array([a.tree_.node_count for a in modello.estimators_])
    assert len(foglie)==PARAMETRI['n_estimators'] and np.all(nodi==2*foglie-1)
    diagnostica=perf_counter()-t
    assert np.isfinite(pred).all() and (pred>0).all()
    return dict(indici_val=va, previsioni=pred, numero_feature=matrici['numero_feature'],
                tempo_preprocessing=matrici['tempo_preprocessing'], tempo_addestramento=fit,
                tempo_previsione=previsione, tempo_diagnostica=diagnostica, mae_training=mae_train,
                foglie_medie_albero=float(foglie.mean()), profondita_media_albero=float(profondita.mean()),
                nodi_medi_albero=float(nodi.mean()))

# 4. Screening sui due fold: stesso preprocessing e gruppi VIN per tutti.
def ricerca(dati):
    X,y,vin,mmr=(dati[k] for k in ('X','y','vin','mmr'))
    splits=list(GroupKFold(n_splits=NUMERO_FOLD).split(X,y,groups=vin))
    assert len(y)==447030 and len(splits)==5
    righe=[]; contatore=0
    candidati=[(c,s) for c,g in GRIGLIA.items() for s in g]
    for f in FOLD_SCREENING:
        tr,va=splits[f-1]
        assert len(tr)==357624 and len(va)==89406 and not set(vin[tr]).intersection(vin[va])
        matrici=None
        if any(not (CHECKPOINT/f'{c}_{s}_fold_{f}.npz').exists() for c,s in candidati):
            matrici=prepara_configurazioni(X[tr],X[va],mmr[tr],mmr[va])
        for c,s in candidati:
            contatore+=1; p,l,n=GRIGLIA[c][s]
            path=CHECKPOINT/f'{c}_{s}_fold_{f}.npz'
            print(f'\n[{contatore}/16] Fold {f} - {c} - {s}: depth={p}, leaf={l}, split={n}',flush=True)
            if path.exists():
                res=leggi_checkpoint(path,va); origine='checkpoint'
            else:
                res=addestra(c,s,matrici[c],y[tr],va); salva_checkpoint(path,res); origine='nuovo addestramento'
            r=dict(configurazione=c,strategia=s,max_depth=str(p),min_samples_leaf=l,min_samples_split=n,
                   n_estimators=PARAMETRI['n_estimators'],max_features=PARAMETRI['max_features'],max_samples=PARAMETRI['max_samples'],
                   fold=f,numero_training=len(tr),numero_validazione=len(va),numero_feature=int(res['numero_feature']),
                   **calcola_metriche(y[va],res['previsioni']))
            for k in ('tempo_preprocessing','tempo_addestramento','tempo_previsione','tempo_diagnostica','mae_training','foglie_medie_albero','profondita_media_albero','nodi_medi_albero'):
                r[k]=float(res[k])
            r['tempo_totale']=sum(r[k] for k in ('tempo_preprocessing','tempo_addestramento','tempo_previsione'))
            r['gap_mae']=r['mae']-r['mae_training']; righe.append(r)
            print(f"{origine}: MAE train={r['mae_training']:.2f}; MAE val={r['mae']:.2f}; gap={r['gap_mae']:.2f}; foglie medie={r['foglie_medie_albero']:.1f}; fit={r['tempo_addestramento']:.2f} s",flush=True)
        del matrici
    assert len(righe)==16 and len({(r['configurazione'],r['strategia'],r['fold']) for r in righe})==16
    return righe

# 5. Riepilogo: solo due fold, non una validazione completa.
def aggrega(righe):
    out=[]; delta=[]
    for c,g in GRIGLIA.items():
        rif={r['fold']:r['mae'] for r in righe if r['configurazione']==c and r['strategia']=='R'}
        for s in g:
            rr=[r for r in righe if r['configurazione']==c and r['strategia']==s]
            assert len(rr)==2
            z={k:rr[0][k] for k in ('configurazione','strategia','max_depth','min_samples_leaf','min_samples_split','n_estimators','max_features','max_samples')}
            z['fold_valutati']=2
            for k in ('mae','mae_training','gap_mae','foglie_medie_albero','profondita_media_albero','nodi_medi_albero','numero_feature'):
                z[k]=float(np.mean([r[k] for r in rr]))
            z['rmse']=float(np.sqrt(np.mean([r['rmse']**2 for r in rr])))
            z['negative']=sum(r['negative'] for r in rr)
            z['deviazione_mae']=float(np.std([r['mae'] for r in rr]))
            for k in ('tempo_preprocessing','tempo_addestramento','tempo_previsione','tempo_totale','tempo_diagnostica'):
                z[k]=sum(r[k] for r in rr)
            z['delta_mae_R']=z['mae']-np.mean(list(rif.values()))
            out.append(z)
            for r in rr:
                delta.append(dict(configurazione=c,strategia=s,fold=r['fold'],mae=r['mae'],mae_R=rif[r['fold']],delta_mae=r['mae']-rif[r['fold']]))
        migliori=sorted([z for z in out if z['configurazione']==c],key=lambda z:z['mae'])[:2]
        for z in out:
            if z['configurazione']==c: z['candidato']='si' if z in migliori else 'no'
    return out,delta

# 6. Grafici con scale separate e indicazione esplicita dello screening.
def grafici(out,delta):
    nota='Screening: 10 alberi, soli fold 1 e 2 per VIN. Scale verticali separate.'
    for k,t,u,n in [('mae','Random Forest: screening della struttura','MAE medio (USD)','mae'),('rmse','Random Forest: RMSE dello screening','RMSE (USD)','rmse'),('tempo_totale','Random Forest: costo dello screening','Tempo equivalente (s)','tempi'),('foglie_medie_albero','Random Forest: complessita media per albero','Foglie medie per albero','foglie')]:
        fig,assi=plt.subplots(1,2,figsize=(13,5))
        for ax,c in zip(assi,GRIGLIA):
            rr=[z for z in out if z['configurazione']==c]
            ax.bar(range(len(rr)),[z[k] for z in rr],color=['#269B72' if z['candidato']=='si' else '#477CA5' for z in rr]); ax.set_xticks(range(len(rr)),[f"{z['strategia']}\nD={z['max_depth']}, L={z['min_samples_leaf']}" for z in rr]); ax.set(title=c,ylabel=u); ax.grid(axis='y',alpha=.25)
        fig.suptitle(t,fontweight='bold'); salva_figura(fig,f'{n}_struttura_random_forest.png',nota+' Verde: due candidati per configurazione.')
    fig,assi=plt.subplots(1,2,figsize=(13,5))
    for ax,c in zip(assi,GRIGLIA):
        rr=[z for z in out if z['configurazione']==c]; x=np.arange(len(rr))
        ax.bar(x-.18,[z['mae_training'] for z in rr],.36,label='Training',color='#269B72'); ax.bar(x+.18,[z['mae'] for z in rr],.36,label='Validazione',color='#477CA5'); ax.set_xticks(x,[z['strategia'] for z in rr]); ax.set(title=c,ylabel='MAE (USD)'); ax.legend(); ax.grid(axis='y',alpha=.25)
    fig.suptitle('Random Forest: training e validazione',fontweight='bold'); salva_figura(fig,'gap_struttura_random_forest.png',nota)
    fig,assi=plt.subplots(1,2,figsize=(13,5))
    for ax,c in zip(assi,GRIGLIA):
        for s in GRIGLIA[c]:
            rr=[z for z in delta if z['configurazione']==c and z['strategia']==s]; ax.plot([z['fold'] for z in rr],[z['delta_mae'] for z in rr],marker='o',label=s)
        ax.axhline(0,color='black',linestyle='--'); ax.set(title=c,xlabel='Fold',ylabel='Delta MAE rispetto a R (USD)',xticks=[1,2]); ax.legend(); ax.grid(alpha=.25)
    fig.suptitle('Random Forest: differenze rispetto al riferimento R',fontweight='bold'); salva_figura(fig,'delta_struttura_random_forest.png',nota+' Valori negativi: miglioramento.')

# 7. Esecuzione e salvataggio dei risultati.
def main():
    t=perf_counter(); verifica_manifest(); dati=carica_training(includi_mmr=True)
    righe=ricerca(dati); out,delta=aggrega(righe)
    salva_csv(RISULTATI/'fold_struttura_random_forest.csv',righe)
    salva_csv(RISULTATI/'screening_struttura_random_forest.csv',out)
    salva_csv(RISULTATI/'delta_struttura_random_forest.csv',delta)
    grafici(out,delta)
    for z in out:
        print(f"{z['configurazione']} {z['strategia']}: MAE={z['mae']:.4f}; RMSE={z['rmse']:.2f}; gap={z['gap_mae']:.2f}; tempo={z['tempo_totale']:.2f} s; candidato={z['candidato']}")
    print(f'16 valutazioni di screening; 160 alberi; tempo effettivo: {perf_counter()-t:.2f} s')
    print('Solo due fold. Test set non utilizzato per addestramento o selezione. Nessuna configurazione definitiva selezionata.')

if __name__=='__main__': main()

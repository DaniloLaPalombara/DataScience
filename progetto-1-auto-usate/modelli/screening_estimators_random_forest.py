"""Ricerca progressiva n_estimators, due fold per VIN, con checkpoint del modello."""
import argparse
import csv
import json
from pathlib import Path
from time import perf_counter

import joblib
import numpy as np
import matplotlib.pyplot as plt
import screening_struttura_random_forest as base

# 1. Strutture selezionate: cambia soltanto il numero di alberi.
SCELTE = {'AY': ('C', 1.0), 'BO': ('F', .8)}
LIVELLI = (10, 20, 30, 50, 100)
RISULTATI = base.RISULTATI
CHECKPOINT = RISULTATI / 'checkpoint_estimators_random_forest'
STORICO = RISULTATI / 'fold_samples_random_forest.csv'
PARAMETRI = dict(base.PARAMETRI, max_features=.5, warm_start=True)

# 2. Identifica esattamente codice, dati e ambiente, senza includere script futuri.
def verifica_manifest():
    root = base.CARTELLA_PROGETTO
    CHECKPOINT.mkdir(parents=True, exist_ok=True)
    files = [Path(__file__).resolve(), Path(base.__file__).resolve(), STORICO,
             root/'dati'/'vendite_filtrate.csv',
             *(root/'modelli'/n for n in ('preprocessing.py','valutazione.py','divisione_vin.py','ottimizzazione_profondita_albero.py')),
             *sorted((root/'feature_engineering').glob('*.py'))]
    m = dict(scelte=SCELTE, strutture=base.GRIGLIA, livelli=LIVELLI, parametri=PARAMETRI,
             fold=base.NUMERO_FOLD, screening=[1,2], numpy=np.__version__,
             scipy=base.scipy.__version__, sklearn=base.sklearn.__version__, joblib=joblib.__version__,
             file={str(p.relative_to(root)):base.hash_file(p) for p in files})
    m = json.loads(json.dumps(m)); p = CHECKPOINT/'manifest.json'
    if p.exists():
        if json.loads(p.read_text(encoding='utf-8')) != m:
            raise RuntimeError('Manifest incompatibile: non cancellare i checkpoint esistenti.')
    else:
        tmp=p.with_suffix('.tmp'); tmp.write_text(json.dumps(m,indent=2),encoding='utf-8'); tmp.replace(p)

# 3. Recupera i MAE e RMSE storici per controllare i primi dieci alberi.
def carica_storici():
    out={}
    with STORICO.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            c=r['configurazione']; s,a=SCELTE[c]
            if r['strategia']!=s or float(r['max_samples'])!=a: continue
            p,l,n=base.GRIGLIA[c][s]
            assert r['max_depth']==str(p) and int(float(r['min_samples_leaf']))==l and int(float(r['min_samples_split']))==n
            assert float(r['max_features'])==.5 and int(float(r['n_estimators']))==10
            key=(c,int(float(r['fold']))); assert key not in out
            out[key]=(float(r['mae']),float(r['rmse']))
    assert set(out)=={(c,f) for c in SCELTE for f in (1,2)}
    return out

# 4. Checkpoint atomico: conserva modello e risultati insieme, non solo le previsioni.
# Caricare esclusivamente checkpoint locali creati da questo script (joblib usa pickle).
def salva_stato(path, stato):
    tmp=path.with_suffix('.tmp')
    joblib.dump(stato,tmp,compress=1)
    tmp.replace(path)

# 5. Incrementa la foresta senza riaddestrare gli alberi precedenti.
def ricerca(dati, storici, limite):
    X,y,vin,mmr=(dati[k] for k in ('X','y','vin','mmr'))
    splits=list(base.GroupKFold(n_splits=base.NUMERO_FOLD).split(X,y,groups=vin))
    assert len(y)==447030 and len(splits)==5
    livelli=[n for n in LIVELLI if n<=limite]; righe=[]; count=0
    for f in (1,2):
        tr,va=splits[f-1]
        assert len(tr)==357624 and len(va)==89406 and not set(vin[tr]).intersection(vin[va])
        matrici=base.prepara_configurazioni(X[tr],X[va],mmr[tr],mmr[va])
        for c,(s,a) in SCELTE.items():
            p,l,split=base.GRIGLIA[c][s]; mat=matrici[c]
            path=CHECKPOINT/f'{c}_fold_{f}.joblib'
            param=dict(PARAMETRI,max_samples=a,max_depth=p,min_samples_leaf=l,min_samples_split=split)
            if path.exists():
                stato=joblib.load(path); modello=stato['modello']; storia=stato['storia']
                assert np.array_equal(stato['indici_val'],va)
                assert modello.n_features_in_==mat['numero_feature']
                assert len(modello.estimators_)==max(storia) and modello.n_estimators==max(storia)
                assert set(storia)=={n for n in LIVELLI if n<=max(storia)}
                for k,v in param.items():
                    if k!='n_estimators': assert modello.get_params()[k]==v
            else:
                modello=base.RandomForestRegressor(**param); storia={}
            for n in livelli:
                count+=1
                print(f'\n[{count}/{4*len(livelli)}] Fold {f} - {c} - {n} alberi',flush=True)
                if n in storia:
                    r=storia[n]; print('Checkpoint recuperato.',flush=True)
                else:
                    prima=len(getattr(modello,'estimators_',[])); assert prima<n
                    modello.set_params(n_estimators=n)
                    print(f'Aggiungo {n-prima} alberi (gia presenti: {prima}).',flush=True)
                    t=perf_counter(); modello.fit(mat['train'],y[tr]); fit=perf_counter()-t
                    t=perf_counter(); pred=modello.predict(mat['val']); tp=perf_counter()-t
                    t=perf_counter(); mt=float(np.mean(np.abs(y[tr]-modello.predict(mat['train']))))
                    foglie=np.array([al.get_n_leaves() for al in modello.estimators_]); nodi=np.array([al.tree_.node_count for al in modello.estimators_])
                    prof=np.array([al.get_depth() for al in modello.estimators_]); td=perf_counter()-t
                    assert len(foglie)==n and np.all(nodi==2*foglie-1) and np.isfinite(pred).all() and (pred>0).all()
                    metriche=base.calcola_metriche(y[va],pred)
                    if n==10:
                        # I checkpoint precedenti non contengono il modello: si verifica la ricostruzione.
                        assert np.allclose([metriche['mae'],metriche['rmse']],storici[c,f],rtol=0,atol=.01), 'Ricostruzione 10 alberi non coerente con storico'
                    cumulato=fit+sum(storia[k]['tempo_fit_incrementale'] for k in storia)
                    prep=float(mat['tempo_preprocessing']) if not storia else storia[min(storia)]['tempo_preprocessing']
                    r=dict(configurazione=c,strategia=s,max_depth=str(p),min_samples_leaf=l,min_samples_split=split,
                           max_features=.5,max_samples=a,n_estimators=n,fold=f,numero_training=len(tr),numero_validazione=len(va),numero_feature=mat['numero_feature'],
                           **metriche,mae_training=mt,gap_mae=metriche['mae']-mt,
                           foglie_medie_albero=float(foglie.mean()),nodi_medi_albero=float(nodi.mean()),profondita_media_albero=float(prof.mean()),
                           tempo_preprocessing=prep,tempo_fit_incrementale=fit,tempo_addestramento=cumulato,tempo_previsione=tp,tempo_diagnostica=td,
                           tempo_totale=prep+cumulato+tp)
                    storia[n]=r
                    salva_stato(path,dict(modello=modello,storia=storia,indici_val=va))
                righe.append(r)
                print(f"MAE={r['mae']:.4f}; RMSE={r['rmse']:.2f}; gap={r['gap_mae']:.2f}; fit cumulato={r['tempo_addestramento']:.2f} s",flush=True)
            del modello,storia
            if 'stato' in locals(): del stato
        del matrici
    assert len(righe)==4*len(livelli)
    return righe

# 6. Aggregazione omogenea sui due fold, tempi cumulativi e differenze appaiate.
def aggrega(righe):
    out=[]; delta=[]
    for c in SCELTE:
        cc=[r for r in righe if r['configurazione']==c]; ref={r['fold']:r['mae'] for r in cc if r['n_estimators']==10}
        for n in sorted({r['n_estimators'] for r in cc}):
            rr=[r for r in cc if r['n_estimators']==n]; assert len(rr)==2 and {r['fold'] for r in rr}=={1,2}
            z={k:rr[0][k] for k in ('configurazione','strategia','max_depth','min_samples_leaf','min_samples_split','max_features','max_samples','n_estimators')}
            z['fold_valutati']=2
            for k in ('mae','mae_training','gap_mae','foglie_medie_albero','nodi_medi_albero','profondita_media_albero','numero_feature'):
                z[k]=float(np.mean([r[k] for r in rr]))
            z['rmse']=float(np.sqrt(np.mean([r['rmse']**2 for r in rr])))
            z['negative']=int(sum(r['negative'] for r in rr)); z['deviazione_mae']=float(np.std([r['mae'] for r in rr]))
            for k in ('tempo_preprocessing','tempo_fit_incrementale','tempo_addestramento','tempo_previsione','tempo_diagnostica','tempo_totale'):
                z[k]=sum(r[k] for r in rr)
            z['delta_mae_10']=z['mae']-float(np.mean(list(ref.values())))
            out.append(z)
            for r in rr: delta.append(dict(configurazione=c,n_estimators=n,fold=r['fold'],mae=r['mae'],mae_10=ref[r['fold']],delta_mae=r['mae']-ref[r['fold']]))
        best=min((z for z in out if z['configurazione']==c),key=lambda z:z['mae'])
        for z in out:
            if z['configurazione']==c: z['minimo_mae']='si' if z is best else 'no'
    return out,delta

# 7. Grafici e salvataggio: il confronto riguarda esclusivamente lo screening.
def grafici(out,delta,suffisso=""):
    nota='Screening: fold 1 e 2 per VIN; warm_start; scale verticali separate.'
    for k,n,t in [('mae','mae','MAE (USD)'),('rmse','rmse','RMSE (USD)'),('tempo_totale','tempi','Tempo equivalente cumulativo (s)'),('gap_mae','gap','Gap MAE (USD)'),('deviazione_mae','stabilita','Deviazione standard MAE (USD)')]:
        fig,assi=plt.subplots(1,2,figsize=(13,5))
        for ax,c in zip(assi,SCELTE):
            rr=[r for r in out if r['configurazione']==c]; ns=[r['n_estimators'] for r in rr]
            ax.plot(ns,[r[k] for r in rr],marker='o'); ax.set(title=c,xlabel='Numero di alberi',ylabel=t,xticks=ns); ax.grid(alpha=.25)
        fig.suptitle(f'Random Forest: {t} al variare del numero di alberi',fontweight='bold')
        base.salva_figura(fig,f'{n}_estimators_random_forest{suffisso}.png',nota)
    fig,assi=plt.subplots(1,2,figsize=(13,5))
    for ax,c in zip(assi,SCELTE):
        for f in (1,2):
            rr=[r for r in delta if r['configurazione']==c and r['fold']==f]; ns=[r['n_estimators'] for r in rr]
            ax.plot(ns,[r['delta_mae'] for r in rr],marker='o',label=f'Fold {f}')
        ax.axhline(0,color='black',linestyle='--'); ax.set(title=c,xlabel='Numero di alberi',ylabel='Delta MAE rispetto a 10 (USD)',xticks=ns); ax.legend(); ax.grid(alpha=.25)
    fig.suptitle('Random Forest: differenze appaiate rispetto a 10 alberi',fontweight='bold')
    base.salva_figura(fig,f'delta_estimators_random_forest{suffisso}.png',nota+' Valori negativi: miglioramento.')

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--fino-a-100',action='store_true'); args=parser.parse_args()
    t=perf_counter(); verifica_manifest(); storici=carica_storici()
    limite=100 if args.fino_a_100 else 50
    righe=ricerca(base.carica_training(includi_mmr=True),storici,limite); out,delta=aggrega(righe)
    # Suffisso separato per l'eventuale approfondimento, senza sovrascrivere i CSV a 50.
    suffisso='_100' if limite==100 else ''
    for nome,rows in [('fold',righe),('screening',out),('delta',delta)]:
        base.salva_csv(RISULTATI/f'{nome}_estimators_random_forest{suffisso}.csv',rows)
    # Anche i grafici dell'approfondimento mantengono un suffisso separato.
    grafici(out,delta,suffisso)
    for z in out:
        print(f"{z['configurazione']} alberi={z['n_estimators']}: MAE={z['mae']:.4f}; RMSE={z['rmse']:.2f}; tempo equivalente={z['tempo_totale']:.2f} s; minimo={z['minimo_mae']}")
    print(f'Tempo effettivo sessione: {perf_counter()-t:.2f} s. Solo due fold, nessuna selezione definitiva; test escluso.')

if __name__=='__main__': main()

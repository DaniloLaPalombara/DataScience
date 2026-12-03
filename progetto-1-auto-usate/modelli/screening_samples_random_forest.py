"""Screening max_samples: due strutture, dieci alberi, due fold per VIN."""
import csv
import json
from pathlib import Path
from time import perf_counter

import matplotlib.pyplot as plt
import numpy as np
import screening_struttura_random_forest as base

# 1. Configurazioni: si mantengono le strutture finaliste dello screening.
GRIGLIA = {'AY': ('C',), 'BO': ('F',)}
SAMPLES = (0.5, 0.8, 1.0)
RISULTATI = base.RISULTATI
CHECKPOINT = RISULTATI / 'checkpoint_samples_random_forest'
STORICO = RISULTATI / 'fold_feature_random_forest.csv'
PARAMETRI = dict(base.PARAMETRI, max_features=0.5)

# 2. Manifest indipendente: comprende anche il CSV riutilizzato.
def verifica_manifest():
    CHECKPOINT.mkdir(parents=True, exist_ok=True)
    root = base.CARTELLA_PROGETTO
    files = [Path(__file__).resolve(), Path(base.__file__).resolve(), root/'modelli'/'screening_feature_random_forest.py', STORICO,
             root/'dati'/'vendite_filtrate.csv',
             *(root/'modelli'/n for n in ('preprocessing.py','valutazione.py','divisione_vin.py','ottimizzazione_profondita_albero.py')),
             *sorted((root/'feature_engineering').glob('*.py'))]
    m = dict(griglia=GRIGLIA, strutture=base.GRIGLIA, samples=SAMPLES,
             parametri=PARAMETRI, fold=base.NUMERO_FOLD, screening=base.FOLD_SCREENING,
             numpy=np.__version__, scipy=base.scipy.__version__, sklearn=base.sklearn.__version__,
             file={str(p.relative_to(root)):base.hash_file(p) for p in files})
    m = json.loads(json.dumps(m))
    p = CHECKPOINT/'manifest.json'
    if p.exists():
        if json.loads(p.read_text(encoding='utf-8')) != m:
            raise RuntimeError('Manifest incompatibile: conservare i checkpoint prima di ripartire.')
    else:
        tmp=p.with_suffix('.tmp'); tmp.write_text(json.dumps(m,indent=2),encoding='utf-8'); tmp.replace(p)

# 3. Recupero delle quattro valutazioni storiche con max_samples=0.8 e max_features=0.5.
def carica_storici():
    out = {}
    with STORICO.open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            c,s=r['configurazione'],r['strategia']
            if s not in GRIGLIA[c] or float(r['max_features']) != .5: continue
            z={k:(v if k in ('configurazione','strategia','max_depth','origine') else float(v)) for k,v in r.items()}
            p,l,n=base.GRIGLIA[c][s]
            assert z['max_depth']==str(p) and z['min_samples_leaf']==l and z['min_samples_split']==n
            assert z['n_estimators']==10 and z['max_features']==.5 and z['max_samples']==.8
            assert z['numero_training']==357624 and z['numero_validazione']==89406
            key=(c,s,int(z['fold']))
            assert key not in out
            z['origine']='storico'; out[key]=z
    assert set(out)=={(c,s,f) for c,ss in GRIGLIA.items() for s in ss for f in (1,2)}
    return out

# 4. Addestramento: si riutilizza la diagnostica della fase precedente.
def ricerca(dati, storici):
    X,y,vin,mmr=(dati[k] for k in ('X','y','vin','mmr'))
    splits=list(base.GroupKFold(n_splits=base.NUMERO_FOLD).split(X,y,groups=vin))
    assert len(y)==447030 and len(splits)==5
    candidati=[(c,s,a) for c,ss in GRIGLIA.items() for s in ss for a in SAMPLES if a!=.8]
    righe=[]; count=0
    for f in (1,2):
        tr,va=splits[f-1]
        assert len(tr)==357624 and len(va)==89406 and not set(vin[tr]).intersection(vin[va])
        def percorso(c,s,a): return CHECKPOINT/f'{c}_{s}_samples_{a:g}_fold_{f}.npz'
        matrici=None
        if any(not percorso(c,s,a).exists() for c,s,a in candidati):
            matrici=base.prepara_configurazioni(X[tr],X[va],mmr[tr],mmr[va])
        for c,ss in GRIGLIA.items():
            for s in ss:
                storico=storici[c,s,f]
                if matrici is not None: assert storico['numero_feature']==matrici[c]['numero_feature']
                righe.append(storico)
        for c,s,a in candidati:
            count+=1; path=percorso(c,s,a); p,l,n=base.GRIGLIA[c][s]
            print(f'\n[{count}/8] Fold {f} - {c} - {s}: max_samples={a:g}',flush=True)
            if path.exists():
                res=base.leggi_checkpoint(path,va); origine='checkpoint'
            else:
                # Mantiene max_features=0.5 e varia max_samples; ripristina i parametri originali.
                precedente=dict(base.PARAMETRI)
                try:
                    base.PARAMETRI.update(PARAMETRI, max_samples=a)
                    res=base.addestra(c,s,matrici[c],y[tr],va)
                finally:
                    base.PARAMETRI.clear()
                    base.PARAMETRI.update(precedente)
                base.salva_checkpoint(path,res); origine='nuovo addestramento'
            r=dict(configurazione=c,strategia=s,max_depth=str(p),min_samples_leaf=l,min_samples_split=n,
                   n_estimators=10,max_features=.5,max_samples=a,fold=f,numero_training=len(tr),numero_validazione=len(va),numero_feature=int(res['numero_feature']),
                   **base.calcola_metriche(y[va],res['previsioni']))
            for k in ('tempo_preprocessing','tempo_addestramento','tempo_previsione','tempo_diagnostica','mae_training','foglie_medie_albero','profondita_media_albero','nodi_medi_albero'):
                r[k]=float(res[k])
            r['tempo_totale']=sum(r[k] for k in ('tempo_preprocessing','tempo_addestramento','tempo_previsione'))
            r['gap_mae']=r['mae']-r['mae_training']; r['origine']='screening samples'; righe.append(r)
            print(f"{origine}: MAE train={r['mae_training']:.2f}; MAE val={r['mae']:.2f}; RMSE={r['rmse']:.2f}; gap={r['gap_mae']:.2f}; fit={r['tempo_addestramento']:.2f} s",flush=True)
        del matrici
    assert len(righe)==12 and len({(r['configurazione'],r['strategia'],r['max_samples'],r['fold']) for r in righe})==12
    return sorted(righe,key=lambda r:(r['configurazione'],r['strategia'],r['max_samples'],r['fold']))

# 5. Aggregazione sui due fold e confronto appaiato con 0.8.
def aggrega(righe):
    out=[]; delta=[]
    for c,ss in GRIGLIA.items():
        for s in ss:
            rif={r['fold']:r['mae'] for r in righe if r['configurazione']==c and r['strategia']==s and r['max_samples']==.8}
            for a in SAMPLES:
                rr=[r for r in righe if r['configurazione']==c and r['strategia']==s and r['max_samples']==a]
                assert len(rr)==2 and {r['fold'] for r in rr}=={1,2}
                z={k:rr[0][k] for k in ('configurazione','strategia','max_depth','min_samples_leaf','min_samples_split','n_estimators','max_features','max_samples')}
                z['fold_valutati']=2
                for k in ('mae','mae_training','gap_mae','foglie_medie_albero','profondita_media_albero','nodi_medi_albero','numero_feature'):
                    z[k]=float(np.mean([r[k] for r in rr]))
                z['rmse']=float(np.sqrt(np.mean([r['rmse']**2 for r in rr])))
                z['negative']=int(sum(r['negative'] for r in rr)); z['deviazione_mae']=float(np.std([r['mae'] for r in rr]))
                for k in ('tempo_preprocessing','tempo_addestramento','tempo_previsione','tempo_totale','tempo_diagnostica'):
                    z[k]=sum(r[k] for r in rr)
                z['delta_mae_08']=z['mae']-float(np.mean(list(rif.values())))
                z['origine']='storico' if a==.8 else 'screening samples'; out.append(z)
                for r in rr:
                    delta.append(dict(configurazione=c,strategia=s,max_samples=a,fold=int(r['fold']),mae=r['mae'],mae_08=rif[r['fold']],delta_mae=r['mae']-rif[r['fold']]))
        migliori=sorted([z for z in out if z['configurazione']==c],key=lambda z:z['mae'])[:1]
        for z in out:
            if z['configurazione']==c: z['candidato']='si' if z in migliori else 'no'
    assert len(out)==6 and len(delta)==12
    return out,delta

# 6. Grafici: confronto tra strutture e valori del campionamento.
def grafici(out,delta):
    nota='Screening: 10 alberi, max_features=0.5, fold 1 e 2 per VIN. Scale verticali separate.'
    for k,t,u,n in [('mae','MAE','MAE medio (USD)','mae'),('rmse','RMSE','RMSE (USD)','rmse'),('tempo_totale','Costo computazionale','Tempo equivalente (s)','tempi'),('foglie_medie_albero','Complessita','Foglie medie per albero','foglie'),('gap_mae','Gap training-validazione','Gap MAE (USD)','gap')]:
        fig,assi=plt.subplots(1,2,figsize=(13,5))
        for ax,(c,ss) in zip(assi,GRIGLIA.items()):
            for s in ss:
                rr=[z for z in out if z['configurazione']==c and z['strategia']==s]
                ax.plot([z['max_samples'] for z in rr],[z[k] for z in rr],marker='o',label=s)
            ax.axvline(.8,color='gray',linestyle='--',label='Riferimento 0.8')
            ax.set(title=c,xlabel='max_samples',ylabel=u,xticks=SAMPLES); ax.legend(); ax.grid(alpha=.25)
        fig.suptitle(f'Random Forest: {t} al variare di max_samples',fontweight='bold')
        base.salva_figura(fig,f'{n}_samples_random_forest.png',nota)
    fig,assi=plt.subplots(1,2,figsize=(13,5))
    for ax,(c,ss) in zip(assi,GRIGLIA.items()):
        for s in ss:
            for a in SAMPLES:
                if a==.8: continue
                rr=[z for z in delta if z['configurazione']==c and z['strategia']==s and z['max_samples']==a]
                ax.plot([z['fold'] for z in rr],[z['delta_mae'] for z in rr],marker='o',label=f'{s}, {a:g}')
        ax.axhline(0,color='black',linestyle='--'); ax.set(title=c,xlabel='Fold',ylabel='Delta MAE rispetto a 0.8 (USD)',xticks=[1,2]); ax.legend(fontsize=8); ax.grid(alpha=.25)
    fig.suptitle('Random Forest: differenze appaiate rispetto a max_samples=0.8',fontweight='bold')
    base.salva_figura(fig,'delta_samples_random_forest.png',nota+' Valori negativi: miglioramento.')

# 7. Esecuzione e salvataggio, senza sovrascrivere le ricerche precedenti.
def main():
    t=perf_counter(); verifica_manifest(); storici=carica_storici()
    dati=base.carica_training(includi_mmr=True)
    righe=ricerca(dati,storici); out,delta=aggrega(righe)
    base.salva_csv(RISULTATI/'fold_samples_random_forest.csv',righe)
    base.salva_csv(RISULTATI/'screening_samples_random_forest.csv',out)
    base.salva_csv(RISULTATI/'delta_samples_random_forest.csv',delta)
    grafici(out,delta)
    for z in out:
        print(f"{z['configurazione']} {z['strategia']} samples={z['max_samples']:g}: MAE={z['mae']:.4f}; RMSE={z['rmse']:.2f}; gap={z['gap_mae']:.2f}; tempo={z['tempo_totale']:.2f} s; candidato={z['candidato']}")
    print(f'8 valutazioni nuove o recuperate da checkpoint; 4 storiche; tempo effettivo: {perf_counter()-t:.2f} s')
    print('Solo due fold. Test set non utilizzato per addestramento o selezione. Nessuna configurazione definitiva selezionata.')

if __name__=='__main__': main()

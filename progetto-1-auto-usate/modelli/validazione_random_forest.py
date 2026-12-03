"""Validazione a cinque fold delle Random Forest selezionate, senza usare il test."""
import csv
import json
from pathlib import Path
from time import perf_counter

import joblib
import numpy as np
import matplotlib.pyplot as plt
import screening_estimators_random_forest as precedente

base = precedente.base
RISULTATI = base.RISULTATI
CHECKPOINT = RISULTATI / 'checkpoint_validazione_random_forest'
STORICO = RISULTATI / 'fold_estimators_random_forest.csv'
INIZIALE = RISULTATI / 'risultati_regressione_random_forest.csv'
N = 50

# 1. Blocca i parametri selezionati e verifica la provenienza dei checkpoint.
def parametri(c):
    s, a = precedente.SCELTE[c]
    p, l, split = base.GRIGLIA[c][s]
    return dict(precedente.PARAMETRI, n_estimators=N, max_samples=a,
                max_depth=p, min_samples_leaf=l, min_samples_split=split)


def verifica_manifest():
    # Non modificare il manifest dello screening: verifica anche codice e dataset.
    if not (precedente.CHECKPOINT / 'manifest.json').is_file():
        raise FileNotFoundError('Manifest dello screening mancante.')
    precedente.verifica_manifest()
    files = [Path(__file__), STORICO, INIZIALE, precedente.CHECKPOINT/'manifest.json']
    files += [precedente.CHECKPOINT/f'{c}_fold_{f}.joblib' for c in precedente.SCELTE for f in (1, 2)]
    m = dict(file={str(p.name):base.hash_file(p) for p in files},
             parametri={c:parametri(c) for c in precedente.SCELTE}, fold=5)
    m = json.loads(json.dumps(m))
    CHECKPOINT.mkdir(parents=True, exist_ok=True)
    p = CHECKPOINT/'manifest.json'
    if p.exists():
        if json.loads(p.read_text(encoding='utf-8')) != m:
            raise RuntimeError('Manifest incompatibile: conservare i checkpoint esistenti.')
    else:
        tmp=p.with_suffix('.tmp'); tmp.write_text(json.dumps(m,indent=2),encoding='utf-8'); tmp.replace(p)


def leggi_csv(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def storico():
    rr=[r for r in leggi_csv(STORICO) if int(r['n_estimators'])==N]
    out={(r['configurazione'],int(r['fold'])):r for r in rr}
    assert len(rr)==len(out)==4 and set(out)=={(c,f) for c in precedente.SCELTE for f in (1,2)}
    return out

# 2. Checkpoint leggero e atomico: previsioni, indici e metriche, non il modello.
def salva(path, va, pred, r):
    tmp=path.with_suffix('.tmp')
    with tmp.open('wb') as f:
        np.savez_compressed(f, indici=va, previsioni=pred, riga=json.dumps(r))
    tmp.replace(path)


def recupera(path, va):
    with np.load(path,allow_pickle=False) as z:
        assert np.array_equal(z['indici'],va)
        return z['previsioni'],json.loads(z['riga'].item())

# 3. Recupera i modelli storici o addestra una nuova foresta.
def valuta(c,f,mat,ytr,yva,va,storici):
    par=parametri(c); origine='nuovo fit'
    if f<=2:
        # Caricare soltanto i file joblib locali prodotti dal proprio script.
        stato=joblib.load(precedente.CHECKPOINT/f'{c}_fold_{f}.joblib')
        modello=stato['modello']; old=stato['storia'][N]
        assert np.array_equal(stato['indici_val'],va)
        assert len(modello.estimators_)==N
        assert all(modello.get_params()[k]==v for k,v in par.items())
        assert modello.n_features_in_==mat['numero_feature']
        fit=float(old['tempo_addestramento']); origine='modello storico'
    else:
        modello=base.RandomForestRegressor(**par)
        t=perf_counter(); modello.fit(mat['train'],ytr); fit=perf_counter()-t
    t=perf_counter(); pred=modello.predict(mat['val']); tp=perf_counter()-t
    t=perf_counter()
    mt=float(np.mean(np.abs(ytr-modello.predict(mat['train']))))
    foglie=np.array([a.get_n_leaves() for a in modello.estimators_]); nodi=np.array([a.tree_.node_count for a in modello.estimators_]); prof=np.array([a.get_depth() for a in modello.estimators_])
    td=perf_counter()-t
    assert len(foglie)==N and np.all(nodi==2*foglie-1)
    assert len(pred)==len(va) and np.isfinite(pred).all() and (pred>0).all()
    met=base.calcola_metriche(yva,pred)
    prep=float(mat['tempo_preprocessing'])
    if f<=2:
        # Confronto indipendente con CSV e metriche del modello salvato.
        csvrow=storici[c,f]
        for k,v in met.items():
            assert np.isclose(v,float(csvrow[k]),rtol=0,atol=.01), (c,f,k,v,csvrow[k])
            assert np.isclose(v,float(old[k]),rtol=0,atol=.01), (c,f,k)
        assert np.isclose(mt,float(csvrow['mae_training']),rtol=0,atol=.01)
        # Tempi storici per il confronto equivalente; tempi di recupero separati.
        prep=float(old['tempo_preprocessing']); tp_equiv=float(old['tempo_previsione']); td_equiv=float(old['tempo_diagnostica'])
    else:
        tp_equiv=tp; td_equiv=td
    r=dict(modello='Random Forest ottimizzata',configurazione=c,fold=f,origine=origine,
           numero_training=len(ytr),numero_validazione=len(yva),numero_feature=int(mat['numero_feature']),
           **met,mae_training=mt,gap_mae=met['mae']-mt,
           foglie_medie_albero=float(foglie.mean()),nodi_medi_albero=float(nodi.mean()),profondita_media_albero=float(prof.mean()),
           tempo_preprocessing=prep,tempo_addestramento=fit,tempo_previsione=tp_equiv,
           tempo_diagnostica=td_equiv,tempo_totale=prep+fit+tp_equiv,
           tempo_previsione_sessione=tp,tempo_diagnostica_sessione=td)
    return pred,r

# 4. Stessi cinque fold per VIN e ricostruzione delle previsioni OOF.
def ricerca(dati,storici):
    X,y,vin,mmr=(dati[k] for k in ('X','y','vin','mmr'))
    assert len(y)==447030 and base.NUMERO_FOLD==5
    oof={c:np.full(len(y),np.nan) for c in precedente.SCELTE}
    copertura={c:np.zeros(len(y),dtype=np.uint8) for c in precedente.SCELTE}
    righe=[]; count=0
    for f,(tr,va) in enumerate(base.GroupKFold(n_splits=5).split(X,y,groups=vin),1):
        assert len(tr)==357624 and len(va)==89406 and not set(vin[tr]).intersection(vin[va])
        matrici=None
        for c in precedente.SCELTE:
            count+=1; path=CHECKPOINT/f'{c}_fold_{f}.npz'
            print(f'\n[{count}/10] Fold {f}/5 - {c}',flush=True)
            if path.exists():
                pred,r=recupera(path,va); print('Checkpoint validazione recuperato.',flush=True)
            else:
                if matrici is None: matrici=base.prepara_configurazioni(X[tr],X[va],mmr[tr],mmr[va])
                print('Recupero foresta storica.' if f<=2 else 'Addestramento di 50 alberi.',flush=True)
                pred,r=valuta(c,f,matrici[c],y[tr],y[va],va,storici); salva(path,va,pred,r)
            assert r['configurazione']==c and r['fold']==f and np.all(copertura[c][va]==0)
            assert len(pred)==len(va) and np.isfinite(pred).all() and (pred>0).all()
            for k,v in base.calcola_metriche(y[va],pred).items():
                assert np.isclose(v,r[k],rtol=0,atol=1e-8)
            oof[c][va]=pred; copertura[c][va]+=1; righe.append(r)
            print(f"MAE={r['mae']:.4f}; RMSE={r['rmse']:.2f}; gap={r['gap_mae']:.2f}; fit equivalente={r['tempo_addestramento']:.2f} s",flush=True)
        del matrici
    for c in oof: assert np.all(copertura[c]==1) and np.isfinite(oof[c]).all()
    return y,oof,righe

# 5. Metriche globali calcolate sulle singole previsioni, non medie di R2/mediane.
def aggrega(y,oof,righe):
    out=[]
    for c,pred in oof.items():
        rr=[r for r in righe if r['configurazione']==c]; assert len(rr)==5
        z=dict(modello='Random Forest ottimizzata',configurazione=c,**base.calcola_metriche(y,pred))
        z['deviazione_mae']=float(np.std([r['mae'] for r in rr])); z['feature_medie']=float(np.mean([r['numero_feature'] for r in rr]))
        for k in ('mae_training','gap_mae','foglie_medie_albero','nodi_medi_albero','profondita_media_albero'): z[k]=float(np.mean([r[k] for r in rr]))
        for k in ('tempo_preprocessing','tempo_addestramento','tempo_previsione','tempo_diagnostica','tempo_totale'): z[k]=sum(r[k] for r in rr)
        out.append(z)
    return out

# 6. Confronto con la Random Forest iniziale a parita di cinque fold.
def confronto(out):
    ref={r['configurazione']:r for r in leggi_csv(INIZIALE)}; assert set(ref)=={'AY','BO'}
    rows=[]
    for r in out:
        c=r['configurazione']; old=ref[c]
        for k in ('mae','rmse','r2','negative','tempo_totale'):
            a=float(old[k]); b=float(r[k]); rows.append(dict(configurazione=c,metrica=k,iniziale=a,ottimizzata=b,delta=b-a,delta_percentuale=(100*(b-a)/a if a else 'N/D')))
    return rows

# 7. Grafici e salvataggio dei risultati, senza sovrascrivere gli screening.
def grafici(out,righe,delta):
    nota='GroupKFold per VIN, cinque fold; metriche OOF sul training. Scale separate.'
    for k,t in [('mae','MAE (USD)'),('rmse','RMSE (USD)'),('tempo_totale','Tempo equivalente (s)')]:
        fig,assi=plt.subplots(1,2,figsize=(11,4.5))
        for ax,c in zip(assi,precedente.SCELTE):
            r=next(r for r in delta if r['configurazione']==c and r['metrica']==k)
            bars=ax.bar(['Iniziale','Ottimizzata'],[r['iniziale'],r['ottimizzata']],color=['#477CA5','#269B72']); ax.bar_label(bars,fmt='%.2f'); ax.set_ylim(0,1.15*max(r['iniziale'],r['ottimizzata'])); ax.set(title=c,ylabel=t); ax.grid(axis='y',alpha=.2)
        fig.suptitle(f'Random Forest: confronto iniziale e ottimizzata – {t}',fontweight='bold'); base.salva_figura(fig,f'{k}_validazione_random_forest.png',nota)
    fig,assi=plt.subplots(1,2,figsize=(12,4.5))
    for ax,c in zip(assi,precedente.SCELTE):
        rr=[r for r in righe if r['configurazione']==c]; ax.plot([r['fold'] for r in rr],[r['mae'] for r in rr],marker='o'); ax.set(title=c,xlabel='Fold',ylabel='MAE (USD)',xticks=range(1,6)); ax.grid(alpha=.25)
    fig.suptitle('Random Forest ottimizzata: MAE nei cinque fold',fontweight='bold'); base.salva_figura(fig,'mae_fold_validazione_random_forest.png',nota)
    fig,assi=plt.subplots(1,2,figsize=(12,4.5))
    for ax,c in zip(assi,precedente.SCELTE):
        rr=[r for r in righe if r['configurazione']==c]; f=np.arange(1,6); ax.bar(f-.18,[r['mae_training'] for r in rr],.36,label='Training'); ax.bar(f+.18,[r['mae'] for r in rr],.36,label='Validazione'); ax.set(title=c,xlabel='Fold',ylabel='MAE (USD)',xticks=f); ax.legend(); ax.grid(axis='y',alpha=.2)
    fig.suptitle('Random Forest ottimizzata: training e validazione',fontweight='bold'); base.salva_figura(fig,'gap_validazione_random_forest.png',nota)


def main():
    t=perf_counter(); verifica_manifest(); storici=storico()
    y,oof,righe=ricerca(base.carica_training(includi_mmr=True),storici)
    out=aggrega(y,oof,righe); delta=confronto(out)
    for nome,rows in [('fold',righe),('risultati',out),('confronto',delta)]: base.salva_csv(RISULTATI/f'{nome}_validazione_random_forest.csv',rows)
    grafici(out,righe,delta)
    for r in out: print(f"{r['configurazione']}: MAE={r['mae']:.4f}; RMSE={r['rmse']:.2f}; R2={r['r2']:.6f}; negative={r['negative']}; gap={r['gap_mae']:.2f}; tempo equivalente={r['tempo_totale']:.2f} s")
    print(f'Tempo effettivo sessione: {perf_counter()-t:.2f} s. Copertura OOF completa. Test escluso.')

if __name__=='__main__': main()

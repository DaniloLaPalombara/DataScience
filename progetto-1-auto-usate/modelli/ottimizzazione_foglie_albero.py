"""Ricerca progressiva della numerosita' delle foglie e delle profondita' BO."""
import csv
import json
from pathlib import Path
from time import perf_counter

import matplotlib.pyplot as plt
import numpy as np
import scipy
import sklearn
from sklearn.model_selection import GroupKFold

import ottimizzazione_profondita_albero as base
from preprocessing import CARTELLA_PROGETTO, NUMERO_FOLD, carica_training, prepara_configurazioni
from valutazione import calcola_metriche, salva_csv

# 1. Griglia: (profondita, foglia minima, nodo minimo).
RISULTATI = CARTELLA_PROGETTO / 'risultati'
CHECKPOINT = RISULTATI / 'checkpoint_foglie_albero'
STORICI = ('risultati_profondita_albero.csv', 'fold_profondita_albero.csv')
CONFIG = {'AY': None, 'BO': 10}
GRIGLIA = {c: {s: (p, l, 2*l) for s,l in zip('ABCDE', (2,5,10,20,50))}
           for c,p in CONFIG.items()}
GRIGLIA['BO'].update(F=(5,10,20), G=(8,10,20))


def verifica_manifest():
    # Impronta delle dipendenze effettive; nuovi script indipendenti non incidono.
    CHECKPOINT.mkdir(parents=True, exist_ok=True)
    files = [Path(__file__), Path(base.__file__),
             CARTELLA_PROGETTO/'dati'/'vendite_filtrate.csv',
             *(CARTELLA_PROGETTO/'modelli'/n for n in ('preprocessing.py','valutazione.py','divisione_vin.py')),
             *(RISULTATI/n for n in STORICI),
             *sorted((CARTELLA_PROGETTO/'feature_engineering').glob('*.py'))]
    m = dict(griglia=GRIGLIA, fold=NUMERO_FOLD, screening=2, finalisti=2,
             parametri=base.PARAMETRI, numpy=np.__version__, scipy=scipy.__version__, sklearn=sklearn.__version__,
             file={str(p.relative_to(CARTELLA_PROGETTO)):base.hash_file(p) for p in files})
    # Normalizza tuple in liste prima del confronto JSON.
    m = json.loads(json.dumps(m))
    p = CHECKPOINT/'manifest.json'
    if p.exists():
        if json.loads(p.read_text(encoding='utf-8')) != m:
            raise RuntimeError('Manifest incompatibile: conservare i vecchi checkpoint prima di ripartire.')
    else:
        tmp=p.with_suffix('.tmp'); tmp.write_text(json.dumps(m,indent=2),encoding='utf-8'); tmp.replace(p)


def parametri(c,s):
    p,l,n = GRIGLIA[c][s]
    return dict(configurazione=c, strategia=s, max_depth=base.etichetta(p), min_samples_leaf=l, min_samples_split=n)


def percorso(c,s,f):
    return CHECKPOINT/f'{c}_{s}_fold_{f}.npz'

# 2. Recupera esclusivamente le due configurazioni C gia' validate.
def leggi_storici():
    agg, fold = (base.leggi_csv(n) for n in STORICI)
    def converti(r):
        return {k:float(v) if v!='' else '' for k,v in r.items()
                if k not in ('configurazione','max_depth','origine')}
    risultati, archivio = {}, {}
    for r in agg:
        c=r['configurazione']
        if r['max_depth']==base.etichetta(CONFIG[c]):
            assert c not in risultati and int(r['fold_valutati'])==5
            risultati[c]=dict(**parametri(c,'C'), **converti(r), origine='storico')
    for r in fold:
        c=r['configurazione']
        if r['max_depth']==base.etichetta(CONFIG[c]):
            f=int(float(r['fold']))
            assert (c,'C',f) not in archivio
            assert float(r['numero_training'])==357624 and float(r['numero_validazione'])==89406
            archivio[c,'C',f]=dict(**parametri(c,'C'), **converti(r), origine='storico')
    assert set(risultati)==set(CONFIG)
    assert set(archivio)=={(c,'C',f) for c in CONFIG for f in range(1,6)}
    return risultati, archivio

# 3. Addestramento: riusa la diagnostica e il salvataggio atomico precedenti.
def valuta_fold(dati, split, f, candidati, archivio, contatore):
    tr,va=split; X,y,mmr,vin=(dati[k] for k in ('X','y','mmr','vin'))
    assert len(tr)==357624 and len(va)==89406
    assert not set(vin[tr]).intersection(vin[va])
    matrici=None
    if any(not percorso(c,s,f).exists() for c,s in candidati):
        matrici=prepara_configurazioni(X[tr],X[va],mmr[tr],mmr[va])
    for c,s in candidati:
        p,l,n=GRIGLIA[c][s]; path=percorso(c,s,f)
        print(f'\n[{contatore[0]+1}/32] Fold {f} - {c} - {s}: depth={p}, leaf={l}, split={n}',flush=True)
        if path.exists():
            res=base.leggi_checkpoint(path,va); origine='checkpoint'
        else:
            # Modifica temporaneamente solo i parametri in memoria, non il modulo su disco.
            precedenti=base.PARAMETRI.copy()
            try:
                base.PARAMETRI.update(min_samples_leaf=l,min_samples_split=n)
                res=base.addestra(p,matrici[c],y[tr],va)
            finally:
                base.PARAMETRI.clear(); base.PARAMETRI.update(precedenti)
            base.salva_checkpoint(path,res); origine='nuovo addestramento'
        r=dict(**parametri(c,s),fold=f,numero_training=len(tr),numero_validazione=len(va),
               numero_feature=int(res['numero_feature']),**calcola_metriche(y[va],res['previsioni']))
        r.update({k:float(res[k]) for k in base.TEMPI[:-1]})
        r['tempo_totale']=sum(r[k] for k in base.TEMPI[:-1])
        r.update({k:float(res[k]) for k in base.DIAGNOSTICA if k!='gap_mae'})
        r['gap_mae']=r['mae']-r['mae_training']; r['origine']='ricerca foglie'
        assert r['numero_nodi']==2*r['numero_foglie']-1
        archivio[c,s,f]=r; contatore[0]+=1
        print(f"{origine}: MAE train={r['mae_training']:.2f}; MAE val={r['mae']:.2f}; gap={r['gap_mae']:.2f}; foglie={r['numero_foglie']:.0f}; profondita reale={r['profondita_effettiva']:.0f}; fit={r['tempo_addestramento']:.2f} s",flush=True)

# 4. Screening sui medesimi primi due fold e completamento dei finalisti.
def ricerca(dati,archivio):
    X,y,vin=(dati[k] for k in ('X','y','vin'))
    splits=list(GroupKFold(n_splits=NUMERO_FOLD).split(X,y,groups=vin))
    assert len(y)==447030 and len(splits)==5
    candidati=[(c,s) for c,g in GRIGLIA.items() for s in g if s!='C']
    contatore=[0]
    for f in (1,2): valuta_fold(dati,splits[f-1],f,candidati,archivio,contatore)
    screening=[]; finalisti=[]
    for c,g in GRIGLIA.items():
        medie={s:float(np.mean([archivio[c,s,f]['mae'] for f in (1,2)])) for s in g}
        scelti=sorted((s for s in g if s!='C'),key=lambda s:medie[s])[:2]
        finalisti.extend((c,s) for s in scelti)
        for s in g:
            r=dict(**parametri(c,s),fold_valutati=2,mae_medio=medie[s],delta_vs_C=medie[s]-medie['C'],finalista='si' if s=='C' or s in scelti else 'no')
            screening.append(r); print(f"Screening {c} {s}: {medie[s]:.4f} - {r['finalista']}")
    salva_csv(RISULTATI/'screening_foglie_albero.csv',screening)
    for f in (3,4,5): valuta_fold(dati,splits[f-1],f,finalisti,archivio,contatore)
    assert contatore[0]==32 and len(archivio)==42
    return splits,screening,finalisti

# 5. Aggregazione OOF esatta per i finalisti, senza usare il test set.
def aggrega(dati,splits,archivio,storici,finalisti):
    y=dati['y']; finali=[]
    for c,g in GRIGLIA.items():
        for s in g:
            if s=='C': finali.append(storici[c]); continue
            if (c,s) not in finalisti: continue
            pred=np.full(len(y),np.nan); cop=np.zeros(len(y),dtype=np.uint8)
            righe=[archivio[c,s,f] for f in range(1,6)]
            for f,(_,va) in enumerate(splits,1):
                assert (cop[va]==0).all()
                pred[va]=base.leggi_checkpoint(percorso(c,s,f),va)['previsioni']; cop[va]+=1
            assert (cop==1).all() and np.isfinite(pred).all()
            r=dict(**parametri(c,s),fold_valutati=5,**calcola_metriche(y,pred),
                   deviazione_mae=float(np.std([z['mae'] for z in righe])),feature_medie=float(np.mean([z['numero_feature'] for z in righe])))
            r.update({k:sum(z[k] for z in righe) for k in base.TEMPI})
            r.update({k:float(np.mean([z[k] for z in righe])) for k in base.DIAGNOSTICA})
            r['tempo_diagnostica']=sum(z['tempo_diagnostica'] for z in righe); r['origine']='ricerca foglie'; finali.append(r)
    assert len(finali)==6
    def salva(nome,righe):
        colonne=list(righe[0]); assert all(set(r)==set(colonne) for r in righe)
        salva_csv(RISULTATI/nome,[{k:r[k] for k in colonne} for r in righe])
    salva('risultati_foglie_albero.csv',finali)
    salva('fold_foglie_albero.csv',list(archivio.values()))
    delta=[]
    for r in finali:
        c,s=r['configurazione'],r['strategia']
        for f in range(1,6):
            a=archivio[c,s,f]['mae']; b=archivio[c,'C',f]['mae']
            delta.append(dict(configurazione=c,strategia=s,fold=f,mae=a,mae_C=b,delta_mae=a-b))
    salva('delta_fold_foglie_albero.csv',delta)
    return finali,delta

# 6. Grafici: distingue screening e validazione completa.
def grafici(screening,finali,delta):
    def label(r): return f"{r['strategia']}\nD={r['max_depth']}, L={r['min_samples_leaf']}"
    nota='GroupKFold per VIN. Scale verticali separate. D: profondita; L: foglia minima.'
    fig,assi=plt.subplots(1,2,figsize=(14,5))
    for ax,c in zip(assi,CONFIG):
        rr=[r for r in screening if r['configurazione']==c]
        ax.bar(range(len(rr)),[r['mae_medio'] for r in rr],color=['#269B72' if r['finalista']=='si' else '#477CA5' for r in rr]); ax.set_xticks(range(len(rr)),[label(r) for r in rr],fontsize=8); ax.set(title=c,ylabel='MAE medio (USD)'); ax.grid(axis='y',alpha=.25)
    fig.suptitle('Screening delle foglie e delle profondita BO',fontweight='bold'); base.salva_figura(fig,'screening_foglie_albero.png',nota+' Solo fold 1 e 2; verde: finalisti.')
    for k,t,u,n in [('mae','MAE dei finalisti','MAE OOF (USD)','mae'),('rmse','RMSE dei finalisti','RMSE OOF (USD)','rmse'),('tempo_totale','Costo computazionale dei finalisti','Tempo equivalente (s)','tempi'),('numero_foglie','Complessita dei finalisti','Foglie medie','foglie')]:
        fig,assi=plt.subplots(1,2,figsize=(13,5))
        for ax,c in zip(assi,CONFIG):
            rr=[r for r in finali if r['configurazione']==c]; ax.bar(range(len(rr)),[r[k] for r in rr],color='#477CA5' if c=='AY' else '#269B72'); ax.set_xticks(range(len(rr)),[label(r) for r in rr]); ax.set(title=c,ylabel=u); ax.grid(axis='y',alpha=.25)
        fig.suptitle(t,fontweight='bold'); base.salva_figura(fig,f'{n}_foglie_albero.png',nota+' Cinque fold.')
    fig,assi=plt.subplots(1,2,figsize=(13,5))
    for ax,c in zip(assi,CONFIG):
        rr=[r for r in finali if r['configurazione']==c]; x=np.arange(len(rr)); ax.bar(x-.18,[r['mae_training'] for r in rr],.36,label='Training',color='#269B72'); ax.bar(x+.18,[r['mae'] for r in rr],.36,label='Validazione',color='#477CA5'); ax.set_xticks(x,[label(r) for r in rr]); ax.set(title=c,ylabel='MAE (USD)'); ax.legend(); ax.grid(axis='y',alpha=.25)
    fig.suptitle('Confronto tra training e validazione',fontweight='bold'); base.salva_figura(fig,'gap_foglie_albero.png',nota+' Cinque fold.')
    fig,assi=plt.subplots(1,2,figsize=(13,5))
    for ax,c in zip(assi,CONFIG):
        for r in finali:
            if r['configurazione']!=c or r['strategia']=='C': continue
            rr=[z for z in delta if z['configurazione']==c and z['strategia']==r['strategia']]; ax.plot([z['fold'] for z in rr],[z['delta_mae'] for z in rr],marker='o',label=r['strategia'])
        ax.axhline(0,color='black',linestyle='--',label='C'); ax.set(title=c,xlabel='Fold',ylabel='Delta MAE (USD)',xticks=range(1,6)); ax.legend(); ax.grid(alpha=.25)
    fig.suptitle('Differenze nei fold rispetto al riferimento C',fontweight='bold'); base.salva_figura(fig,'delta_fold_foglie_albero.png','Valori negativi: miglioramento rispetto a C. Scale separate.')

# 7. Esecuzione e riepilogo.
def main():
    t=perf_counter(); verifica_manifest(); storici,archivio=leggi_storici(); dati=carica_training(includi_mmr=True)
    splits,screening,finalisti=ricerca(dati,archivio); finali,delta=aggrega(dati,splits,archivio,storici,finalisti); grafici(screening,finali,delta)
    for c in CONFIG:
        rr=[r for r in finali if r['configurazione']==c]
        for r in rr:
            print(f"{c} {r['strategia']}: depth={r['max_depth']}, leaf={r['min_samples_leaf']}, split={r['min_samples_split']}; MAE={r['mae']:.4f}; RMSE={r['rmse']:.2f}; R2={r['r2']:.6f}; negative={r['negative']:.0f}; tempo={r['tempo_totale']:.2f}; train={r['mae_training']:.2f}; gap={r['gap_mae']:.2f}; foglie={r['numero_foglie']:.1f}")
        migliore=min(rr,key=lambda r:r['mae']); print(f"Migliore {c}: {migliore['strategia']}; MAE={migliore['mae']:.4f}")
    print(f'32 valutazioni nuove o recuperate da checkpoint; 10 fold storici. Tempo effettivo: {perf_counter()-t:.2f} s')
    print('Test set non utilizzato per addestramento o selezione.')

if __name__=='__main__': main()

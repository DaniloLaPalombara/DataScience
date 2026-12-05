"""Analisi OOF delle previsioni negative e clipping, senza addestramenti."""
from pathlib import Path
import csv
import hashlib
import os
import tempfile
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from preprocessing import carica_training, CARTELLA_PROGETTO
from metriche import calcola_metriche
from recupera_previsioni_oof import HASH_Y, HASH_FOLD, N

MODELLI = ('lineare', 'ridge', 'albero', 'forest', 'gb')
NOMI = ('Linear Regression', 'Ridge', 'Decision Tree', 'Random Forest', 'Gradient Boosting')
CONFIG = ('AY', 'BO')
ATTESI = dict(zip(MODELLI, [(11172,1636),(11169,1575),(0,0),(0,0),(78,4)]))
BASE = CARTELLA_PROGETTO / 'risultati'


def verifica(ok, msg):
    if not ok:
        raise ValueError(msg)


def salva_csv(nome, righe):
    # Scrittura atomica, separata dai risultati storici.
    dest = BASE / (nome + '.csv')
    fd, tmp = tempfile.mkstemp(dir=BASE, suffix='.csv')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(righe[0]))
            w.writeheader(); w.writerows(righe)
        os.replace(tmp, dest)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)


def statistiche(a):
    # I gruppi vuoti non hanno statistiche definite.
    a = a[np.isfinite(a)]
    return dict(n_validi=len(a), minimo=float(a.min()) if len(a) else '',
                massimo=float(a.max()) if len(a) else '',
                media=float(a.mean()) if len(a) else '',
                mediana=float(np.median(a)) if len(a) else '')


def analizza(z, X):
    # Le colonne 0..5 della matrice base sono documentate in nuove_feature.py.
    # Nessuna imputazione: i valori mancanti/sospetti rimangono distinguibili.
    y = z['y']; n = len(y)
    numeriche = X[:, :6].astype(float)
    eta = numeriche[:,5] - numeriche[:,0]
    odo, cond, sospetto, mancante = numeriche[:,1:5].T
    variabili = {'prezzo_reale':y, 'eta':eta, 'odometer_valido':odo,
                 'condition':cond, 'odometer_sospetto':sospetto,
                 'condition_mancante':mancante, 'mmr':z['mmr']}
    sintesi, profili, fasce, clipping, fold_righe, sovrapposizioni = [],[],[],[],[],[]
    maschere = {}
    for m, nome in zip(MODELLI, NOMI):
        for c in CONFIG:
            p = z[m+'_'+c]; neg = p < 0; maschere[m,c] = neg
            base = dict(modello=nome, configurazione=c)
            sintesi.append(dict(**base, n=n, negative=int(neg.sum()), percentuale=100*neg.mean(),
                                zero=int((p==0).sum()), **statistiche(p[neg])))
            for v, a in variabili.items():
                for gruppo, mask in [('negative',neg),('non_negative',~neg)]:
                    profili.append(dict(**base, variabile=v, gruppo=gruppo, n_gruppo=int(mask.sum()),
                                        mancanti=int((~np.isfinite(a[mask])).sum()), **statistiche(a[mask])))
            # Fasce disgiunte: denominatore = tutte le vendite nella fascia.
            for low, high in zip([0,5000,10000,20000,30000,50000],[5000,10000,20000,30000,50000,np.inf]):
                mask = (y>=low)&(y<high); count=int(mask.sum())
                fasce.append(dict(**base, fascia=f'{low}-{high if np.isfinite(high) else "oltre"}',
                                  n=count, negative=int((mask&neg).sum()),
                                  percentuale=100*(mask&neg).sum()/count if count else ''))
            originale = calcola_metriche(y,p)
            for strategia, q in [('originale',p),('clipping_0',np.maximum(p,0)),('clipping_1',np.maximum(p,1))]:
                metriche = calcola_metriche(y,q)
                verifica(np.all(np.abs(y-q)<=np.abs(y-p)), 'Clipping peggiora errore individuale')
                clipping.append(dict(**base, strategia=strategia, modificate=int((p!=q).sum()),
                                     non_positive=int((q<=0).sum()), **metriche,
                                     delta_mae=metriche['mae']-originale['mae'], delta_rmse=metriche['rmse']-originale['rmse']))
                for f in range(1,6):
                    mask=z['fold']==f
                    fold_righe.append(dict(**base, strategia=strategia, fold=f, n=int(mask.sum()),
                                           **calcola_metriche(y[mask],q[mask])))
    # Confronto delle maschere sulle stesse osservazioni, inclusi AY vs BO.
    chiavi=list(maschere)
    for i,a in enumerate(chiavi):
        for b in chiavi[i+1:]:
            x,w=maschere[a],maschere[b]; inter=int((x&w).sum()); unione=int((x|w).sum())
            sovrapposizioni.append(dict(primo='_'.join(a),secondo='_'.join(b),intersezione=inter,
                                      unione=unione,jaccard=inter/unione if unione else ''))
    return sintesi,profili,fasce,clipping,fold_righe,sovrapposizioni


def grafici(sintesi, clipping, fasce):
    # Grafici con unità e denominatori espliciti.
    for c in CONFIG:
        s=[r for r in sintesi if r['configurazione']==c]
        fig,ax=plt.subplots(figsize=(10,5)); ax.bar(NOMI,[r['percentuale'] for r in s]);
        ax.set(ylabel='Previsioni negative (%)',title=f'Incidenza delle previsioni OOF negative - {c}')
        ax.tick_params(axis='x',rotation=20); fig.tight_layout(); fig.savefig(BASE/f'frequenza_previsioni_negative_{c}.png',dpi=150); plt.close(fig)
        fig,ax=plt.subplots(figsize=(10,5)); x=np.arange(len(NOMI))
        for i,strat in enumerate(('clipping_0','clipping_1')):
            r=[r for r in clipping if r['configurazione']==c and r['strategia']==strat]
            ax.bar(x+(i-.5)*.35,[-v['delta_mae'] for v in r],.35,label=strat)
        ax.set_xticks(x,NOMI,rotation=20); ax.set(ylabel='Riduzione MAE (USD)',title=f'Beneficio del clipping sulle previsioni OOF - {c}'); ax.legend(); fig.tight_layout(); fig.savefig(BASE/f'beneficio_clipping_{c}.png',dpi=150); plt.close(fig)
        fig,ax=plt.subplots(figsize=(10,5))
        for nome in NOMI:
            r=[r for r in fasce if r['configurazione']==c and r['modello']==nome]
            ax.plot([v['fascia'] for v in r],[v['percentuale'] if v['percentuale']!='' else np.nan for v in r],marker='o',label=nome)
        ax.set(ylabel='Negative nella fascia (%)',xlabel='Prezzo reale (USD)',title=f'Previsioni negative per fascia di prezzo - {c}'); ax.tick_params(axis='x',rotation=20); ax.legend(); fig.tight_layout(); fig.savefig(BASE/f'fasce_previsioni_negative_{c}.png',dpi=150); plt.close(fig)


def main():
    # 1. Verifica archivio e allineamento al training storico.
    dati=carica_training(includi_mmr=True)
    path=BASE/'.cache_blocco2/previsioni_oof_unificate/oof.npz'
    with np.load(path,allow_pickle=False) as f: z={k:f[k] for k in f.files}
    y=z['y']; verifica(y.shape==(N,) and y.dtype==np.float64 and hashlib.sha256(y.tobytes()).hexdigest()==HASH_Y,'Prezzi non conformi')
    verifica(np.all(y>=1) and np.array_equal(y,dati['y']) and np.array_equal(z['mmr'],dati['mmr']),'Training non allineato')
    verifica(np.array_equal(z['indici'],np.arange(N)) and z['fold'].shape==(N,) and np.isin(z['fold'],range(1,6)).all(),'Indici non validi')
    for f in range(1,6):
        idx=np.flatnonzero(z['fold']==f).astype(np.int64)
        verifica(hashlib.sha256(idx.tobytes()).hexdigest()==HASH_FOLD[f-1],f'Fold {f} non conforme')
    for m in MODELLI:
        for i,c in enumerate(CONFIG):
            p=z[m+'_'+c]; verifica(p.shape==(N,) and p.dtype==np.float64 and np.isfinite(p).all() and (p<0).sum()==ATTESI[m][i],f'Previsioni non conformi: {m} {c}')
    # 2. Analisi, senza alcuna modifica agli array originali.
    risultati=analizza(z,dati['X'])
    for nome, righe in zip(('riepilogo_previsioni_negative','profili_previsioni_negative','fasce_previsioni_negative','confronto_clipping','fold_clipping','sovrapposizione_previsioni_negative'),risultati):
        salva_csv(nome,righe)
    grafici(risultati[0],risultati[3],risultati[2])
    for r in risultati[3]:
        print(f"{r['modello']:20} {r['configurazione']} {r['strategia']:10} MAE={r['mae']:.6f} RMSE={r['rmse']:.6f} negative={r['negative']} delta_MAE={r['delta_mae']:+.6f}")
    print('OK: analisi e clipping completati. Nessun fit, archivio originale invariato.')

if __name__=='__main__':
    main()

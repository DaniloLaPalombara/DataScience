"""Metriche, diagnostica degli errori e figure della regressione finale."""
import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from stile_grafici import (salva_grafico, COLORI_MODELLI, NOMI_MODELLI, SCENARI,
                          numero_it, ARANCIO, GRIGIO, TESTO)
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter


LIMITI = [0,5000,10000,20000,30000,50000,np.inf]
FASCE = ['0-5k','5-10k','10-20k','20-30k','30-50k','50k+']


def leggi_csv(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def salva_csv(path, righe):
    if not righe:
        raise ValueError(f'Tabella vuota: {path}')
    with Path(path).open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(righe[0]))
        w.writeheader(); w.writerows(righe)


def metriche(y, p):
    """Il residuo è il prezzo osservato meno quello previsto."""
    y, p = np.asarray(y), np.asarray(p)
    assert y.shape == p.shape and np.isfinite(y).all() and np.isfinite(p).all()
    e = y - p
    return dict(mae=float(mean_absolute_error(y,p)), rmse=float(np.sqrt(mean_squared_error(y,p))),
                r2=float(r2_score(y,p)), negative=int((p<0).sum()), errore_medio=float(e.mean()),
                errore_mediano=float(np.median(e)),
                **{f'entro_{s}':float(100*(np.abs(e)<=s).mean()) for s in (500,1000,2000,5000)})


def righe_oof(predizioni, fase, nomi, y, fold):
    """Aggrega le previsioni OOF, non le medie delle metriche dei singoli fold."""
    righe = []
    for c in ('AY','BO'):
        for n,nome in nomi.items():
            p = predizioni[f'{n}_{c}']
            varianti = [('originale',p)] if fase=='iniziale' else [('originale',p),('clipping_1',np.maximum(1.,p))]
            for strategia,v in varianti:
                sd = np.std([mean_absolute_error(y[fold==f],v[fold==f]) for f in np.unique(fold)], ddof=0)
                righe.append(dict(fase=fase, modello=nome, configurazione=c, strategia=strategia,
                                  n=len(y), **metriche(y,v), deviazione_mae=float(sd)))
    return righe


def righe_test(nomi, y, mmr, previsioni, tempi, dimensioni):
    """Conserva sia le previsioni grezze sia la correzione positiva fissata a 1 USD."""
    righe = []
    for c in ('AY','BO'):
        for n,nome in nomi.items():
            p = previsioni[f'{n}_{c}_originale']
            for strategia,v in [('originale',p),('clipping_1',np.maximum(1.,p))]:
                righe.append(dict(modello=nome, configurazione=c, strategia=strategia, n=len(y),
                    numero_feature=dimensioni[c], tempo_addestramento=tempi[n,c][0],
                    tempo_previsione=tempi[n,c][1], modificate=int((v!=p).sum()), **metriche(y,v),
                    p90=float(np.quantile(np.abs(y-v),.9)), p95=float(np.quantile(np.abs(y-v),.95))))
    righe.append(dict(modello='MMR diretto',configurazione='BO',strategia='originale',n=len(y),
                      numero_feature=1,tempo_addestramento='',tempo_previsione='',modificate=0,
                      **metriche(y,mmr),p90=float(np.quantile(np.abs(y-mmr),.9)),
                      p95=float(np.quantile(np.abs(y-mmr),.95))))
    return righe


def diagnostica_errori(oof, test):
    """Solo i due GB principali e il benchmark: fasce e coda dell'errore.
    Gli errori estremi non sono esclusi da alcuna metrica ufficiale.
    """
    fasce, code = [], []
    for insieme,z in [('OOF',oof),('test',test)]:
        y = z['y']
        for nome,c,key in [('Gradient Boosting','AY','gb_AY'),('Gradient Boosting','BO','gb_BO'),('MMR diretto','BO','mmr')]:
            p = z[key] if key=='mmr' else np.maximum(1.,z[key])
            e = y-p; q=e**2; a=np.abs(e); sse=q.sum()
            for f,l,h in zip(FASCE,LIMITI,LIMITI[1:]):
                mask = (y>=l)&(y<h)
                if not mask.any():
                    continue
                fasce.append(dict(modello=nome, configurazione=c, insieme=insieme, fascia=f,
                    n=int(mask.sum()), percentuale=100*mask.mean(), mae=float(a[mask].mean()),
                    rmse=float(np.sqrt(q[mask].mean())), errore_medio=float(e[mask].mean()),
                    quota_sse=float(100*q[mask].sum()/sse) if sse else 0.,
                    contributo_mse=float(q[mask].sum()/len(y))))
            n_coda=max(1,int(np.ceil(.01*len(y))))
            ordinati=np.sort(q)
            code.append(dict(modello=nome,configurazione=c,insieme=insieme,n=len(y),
                p90=float(np.quantile(a,.9)),p95=float(np.quantile(a,.95)),p99=float(np.quantile(a,.99)),
                errore_massimo=float(a.max()),top_1_percento_n=n_coda,
                top_1_percento_quota_sse=float(100*ordinati[-n_coda:].sum()/sse) if sse else 0.,
                rmse_senza_top_1_percento=float(np.sqrt(ordinati[:-n_coda].mean())),
                sottostime_percentuale=100*(e>0).mean(),sovrastime_percentuale=100*(e<0).mean()))
    return fasce,code


def salva_fig(fig, path):
    salva_grafico(fig, path, dpi=160); plt.close(fig)


def grafici_regressione(out):
    """Tre figure dai CSV verificati; nessun addestramento o ricalcolo di metriche."""
    test=leggi_csv(out/'risultati_test_finale.csv')
    oof=leggi_csv(out/'regressione_oof.csv')
    fasce=leggi_csv(out/'fasce_oof_test.csv')
    nomi=['Linear Regression','Ridge','Decision Tree','Random Forest','Gradient Boosting']
    etichette=['Lineare','Ridge','Decision\nTree','Random\nForest','Gradient\nBoosting']
    colori=[COLORI_MODELLI[n] for n in nomi]
    # 1. Stessa scala tra AY e BO. I colori distinguono gli algoritmi;
    # la trama identifica il confronto iniziale/finale senza cambiare colore.
    fig,ax=plt.subplots(1,2,figsize=(14,6.1),sharey=True)
    for c,a in zip(('AY','BO'),ax):
        iniz=[next(float(r['mae']) for r in oof if r['fase']=='iniziale' and r['configurazione']==c and r['modello']==n) for n in nomi]
        finali=[next(float(r['mae']) for r in oof if r['fase']=='ottimizzato' and r['configurazione']==c and r['modello']==n and r['strategia']=='clipping_1') for n in nomi]
        x=np.arange(len(nomi))
        b0=a.bar(x-.19,iniz,.36,color='white',edgecolor=colori,hatch='///',linewidth=1.4)
        b1=a.bar(x+.19,finali,.36,color=colori,edgecolor='white')
        for b in (b0,b1): a.bar_label(b,labels=[numero_it(p.get_height()) for p in b],padding=3,fontsize=8)
        a.set(title=SCENARI[c],xticks=x,xticklabels=etichette)
        a.yaxis.set_major_formatter(FuncFormatter(lambda v,p:numero_it(v)))
        a.set_ylim(0, max(float(r['mae']) for r in oof if r['fase'] in ('iniziale','ottimizzato'))*1.17)
        a.legend(handles=[Patch(facecolor='white',edgecolor=GRIGIO,hatch='///',label='Iniziale'),Patch(facecolor=GRIGIO,label='Finale + clipping')],frameon=False,fontsize=9,loc='upper left')
    ax[0].set_ylabel('MAE (USD)');salva_fig(fig,out/'regressione_oof_mae.png')
    # 2. MAE sul test: stessa scala, stesso colore per ciascun modello.
    fig,ax=plt.subplots(1,2,figsize=(14,6.0),sharey=True)
    for c,a in zip(('AY','BO'),ax):
        nms=nomi+(['MMR diretto'] if c=='BO' else [])
        v=[next(float(r['mae']) for r in test if r['configurazione']==c and r['modello']==n and r['strategia']==('originale' if n=='MMR diretto' else 'clipping_1')) for n in nms]
        b=a.bar(range(len(v)),v,color=[COLORI_MODELLI[n] for n in nms],edgecolor='white')
        labels=[numero_it(x,2) for x in v]
        for t in a.bar_label(b,labels=labels,padding=4,fontsize=9):t.set_color(TESTO)
        b[int(np.argmin(v))].set_edgecolor(TESTO);b[int(np.argmin(v))].set_linewidth(1.7)
        a.set(title=SCENARI[c],xticks=range(len(v)),xticklabels=etichette+(['MMR'] if c=='BO' else []))
        a.yaxis.set_major_formatter(FuncFormatter(lambda v,p:numero_it(v)))
        a.set_ylim(0, max(float(r['mae']) for r in test)*1.20)
    ax[0].set_ylabel('MAE (USD)');salva_fig(fig,out/'regressione_test_mae.png')
    # 3. Stesso algoritmo, due scenari: colore comune e tratteggio diverso.
    fig,ax=plt.subplots(figsize=(11,6))
    for nome,c,et,ls,m in [('Gradient Boosting','AY','Gradient Boosting AY (senza MMR)','-','o'),('Gradient Boosting','BO','Gradient Boosting BO (con MMR)','--','s'),('MMR diretto','BO','MMR diretto (benchmark)',':','D')]:
        r=[v for v in fasce if v['insieme']=='test' and v['modello']==nome and v['configurazione']==c]
        ax.plot([v['fascia'] for v in r],[float(v['mae']) for v in r],color=COLORI_MODELLI[nome],linestyle=ls,marker=m,linewidth=2,label=et)
    ax.set(xlabel='Fascia del prezzo osservato (USD)',ylabel='MAE (USD)')
    ax.set_xticks(range(len(FASCE)),labels=['0–5.000','5.000–10.000','10.000–20.000','20.000–30.000','30.000–50.000','≥ 50.000'])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v,p:numero_it(v)));ax.legend(frameon=False,loc='upper left')
    salva_fig(fig,out/'regressione_fasce_mae.png')

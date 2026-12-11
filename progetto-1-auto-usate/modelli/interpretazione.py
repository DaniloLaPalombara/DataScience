"""Interpretazione dei modelli: coefficienti numerici, MDI e permutazioni di blocchi."""
import numpy as np
from scipy.sparse import hstack
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from valutazione import salva_csv, salva_fig
from stile_grafici import (COLORI_MODELLI, COLORI_GRUPPI, NOMI_GRUPPI, NOMI_FEATURE,
                          NOMI_MODELLI, numero_it, TESTO, GRIGIO)
from matplotlib.ticker import FuncFormatter
from matplotlib.colors import to_rgb

BLOCCHI_CAT = ('make', 'marca_modello', 'body', 'state', 'marca_modello_trim')


def blocchi_feature(nomi):
    if len(nomi) != len(set(nomi)):
        raise ValueError('Nomi feature duplicati')
    blocchi = []
    for i, nome in enumerate(nomi):
        if i < 8:
            blocchi.append('numeriche')
        elif nome == 'mmr':
            blocchi.append('mmr')
        elif nome.split('=', 1)[0] in BLOCCHI_CAT and '=' in nome:
            blocchi.append(nome.split('=', 1)[0])
        else:
            raise ValueError(f'Feature non riconosciuta: {nome}')
    return blocchi


N_CAMPIONE = 10000
RIPETIZIONI = 5
SEED = 42


# 1. Blocchi coerenti: le variabili numeriche derivate e la gerarchia
# marca/modello/allestimento si spostano insieme, conservando le dipendenze interne.
def gruppi_feature(nomi):
    blocchi = np.asarray(blocchi_feature(nomi))
    gruppi = dict(numeriche=np.flatnonzero(blocchi == 'numeriche'),
                  identita_veicolo=np.flatnonzero(np.isin(blocchi, ['make', 'marca_modello', 'marca_modello_trim'])),
                  carrozzeria=np.flatnonzero(blocchi == 'body'),
                  stato=np.flatnonzero(blocchi == 'state'))
    if 'mmr' in nomi:
        gruppi['mmr'] = np.flatnonzero(blocchi == 'mmr')
    np.testing.assert_array_equal(np.sort(np.concatenate(list(gruppi.values()))), np.arange(len(nomi)))
    return gruppi


# 2. Permuta le righe del solo gruppo, senza densificare le matrici.
# Ricompone le colonne nell'ordine esatto del modello.
def permuta(X, colonne, ordine):
    altre = np.setdiff1d(np.arange(X.shape[1]), colonne)
    indici = np.r_[colonne, altre]
    m = hstack([X[ordine][:, colonne], X[:, altre]], format='csr')
    m = m[:, np.argsort(indici)].tocsr()
    m.sort_indices()
    return m


# 3. La metrica misura il peggioramento del MAE dopo il clipping fissato.
# Le ripetizioni usano le stesse permutazioni per AY e BO.
def analizza(modello, X, y, riferimento, gruppi, ordini, c):
    base = np.maximum(1., modello.predict(X))
    np.testing.assert_allclose(base, riferimento, rtol=1e-10, atol=1e-7)
    mae = float(np.mean(np.abs(y-base)))
    righe, sintesi = [], []
    for nome, colonne in gruppi.items():
        valori = []
        for i, ordine in enumerate(ordini, 1):
            pred = np.maximum(1., modello.predict(permuta(X, colonne, ordine)))
            if pred.shape != y.shape or not np.isfinite(pred).all():
                raise ValueError('Previsioni permutate non valide')
            nuovo = float(np.mean(np.abs(y-pred)))
            delta = nuovo-mae
            valori.append(delta)
            righe.append(dict(configurazione=c, gruppo=nome, ripetizione=i, n=len(y),
                              numero_feature=len(colonne), mae_base=mae, mae_permutato=nuovo, delta_mae=delta))
        sintesi.append(dict(configurazione=c, gruppo=nome, n=len(y), numero_feature=len(colonne),
                            ripetizioni=len(ordini), mae_base=mae, delta_mae_medio=float(np.mean(valori)),
                            delta_mae_std=float(np.std(valori, ddof=1)), delta_mae_min=float(min(valori)),
                            delta_mae_max=float(max(valori))))
        print(f'{c} {nome}: delta MAE={np.mean(valori):+.2f} USD, std={np.std(valori,ddof=1):.2f}', flush=True)
    return righe, sintesi


# 4. Grafici con barre di variabilita' tra permutazioni (non IC).
def grafici_permutazione(sintesi, destinazione):
    # La scala orizzontale è comune ai due scenari per un confronto diretto.
    limite=max(float(v['delta_mae_medio'])+float(v['delta_mae_std']) for v in sintesi)*1.24
    for c in ('AY','BO'):
        r=sorted([v for v in sintesi if v['configurazione']==c],key=lambda v:float(v['delta_mae_medio']))
        valori=np.array([float(v['delta_mae_medio']) for v in r]); sd=np.array([float(v['delta_mae_std']) for v in r])
        fig,ax=plt.subplots(figsize=(11,5.8))
        x=np.arange(len(r))
        ax.barh(x,valori,xerr=sd,capsize=4,color=[COLORI_GRUPPI[v['gruppo']] for v in r],height=.62,
                error_kw={'ecolor':TESTO,'elinewidth':1.2})
        ax.set_yticks(x,labels=[NOMI_GRUPPI[v['gruppo']] for v in r])
        for i,(v,e) in enumerate(zip(valori,sd)):
            ax.annotate(('+' if v>=0 else '')+numero_it(v,2),(v+e if v>=0 else v-e,i),xytext=(7 if v>=0 else -7,0),textcoords='offset points',ha='left' if v>=0 else 'right',va='center',fontsize=12,fontweight='bold',color=TESTO)
        ax.set_xlim(min(0,float(np.min(valori-sd))*1.2),limite)
        ax.axvline(0,color=GRIGIO,linewidth=.8)
        ax.set_xlabel('Aumento medio dell’errore assoluto (ΔMAE, USD)')
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v,p:numero_it(v)))
        fig.text(.035,.02,'MAE originale sul campione: '+numero_it(float(r[0]['mae_base']),2)+' USD.',fontsize=9)
        salva_fig(fig,destinazione/f'permutazione_importanza_{c}.png')


# 3. Le importanze MDI vengono sommate per blocco, i coefficienti invece
# si riportano con segno e soltanto per le feature numeriche standardizzate.
def importanze(modello, nomi, nome, c):
    gruppi = np.asarray(blocchi_feature(nomi))
    if hasattr(modello, 'coef_'):
        valori = np.asarray(modello.coef_,dtype=float)
        assert valori.shape==(len(nomi),) and np.isfinite(valori).all()
        return [dict(modello=nome,configurazione=c,feature=f,valore=float(v))
                for f,v,g in zip(nomi,valori,gruppi) if g in ('numeriche','mmr')], []
    valori = np.asarray(modello.feature_importances_,dtype=float)
    assert valori.shape==(len(nomi),) and np.isfinite(valori).all() and (valori>=0).all()
    assert np.isclose(valori.sum(),1.)
    return [], [dict(modello=nome,configurazione=c,blocco=g,numero_feature=int((gruppi==g).sum()),
                     quota_percentuale=float(100*valori[gruppi==g].sum()))
                for g in dict.fromkeys(gruppi)]


def grafici_importanze(coef, mdi, out):
    # MDI: composizione per modello, con quote e colori dei blocchi.
    for c in ('AY','BO'):
        dati=[r for r in mdi if r['configurazione']==c]
        gruppi=list(dict.fromkeys(r['blocco'] for r in dati)); modelli=list(dict.fromkeys(r['modello'] for r in dati))
        fig,ax=plt.subplots(figsize=(11,6.4)); x=np.arange(len(modelli)); sinistra=np.zeros(len(modelli))
        for g in gruppi:
            v=np.array([next(float(r['quota_percentuale']) for r in dati if r['modello']==m and r['blocco']==g) for m in modelli])
            colore=COLORI_GRUPPI[g]
            ax.barh(x,v,left=sinistra,color=colore,edgecolor='white',height=.58,label=NOMI_GRUPPI[g])
            rgb=to_rgb(colore); luminanza=.2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2]
            for i,z in enumerate(v):
                if z>=6:ax.text(sinistra[i]+z/2,i,numero_it(z,1)+'%',ha='center',va='center',fontsize=10,color=TESTO if luminanza>.62 else 'white',fontweight='bold')
            sinistra+=v
        ax.set(yticks=x,yticklabels=[NOMI_MODELLI[m] for m in modelli],xlim=(0,100),xlabel='Quota di importanza MDI (%)')
        ax.invert_yaxis();ax.legend(frameon=False,loc='lower center',bbox_to_anchor=(.5,1.02),ncol=3,fontsize=10)
        fig.text(.035,.02,'Le quote minori del 6% restano rappresentate nelle barre ma non sono etichettate.',fontsize=9)
        salva_fig(fig,out/f'interpretazione_blocchi_mdi_{c}.png')
        # Coefficienti con segno e zero visibile; valori non confrontabili con MDI.
        dati=[r for r in coef if r['configurazione']==c]
        gruppi=list(dict.fromkeys(r['feature'] for r in dati)); modelli=list(dict.fromkeys(r['modello'] for r in dati))
        fig,ax=plt.subplots(figsize=(12,7.8)); x=np.arange(len(gruppi));w=.75/len(modelli)
        massimo=max(abs(float(r['valore'])) for r in dati)
        for i,m in enumerate(modelli):
            v={r['feature']:float(r['valore']) for r in dati if r['modello']==m}
            b=ax.barh(x+(i-(len(modelli)-1)/2)*w,[v[g] for g in gruppi],w,color=COLORI_MODELLI[m],label=m)
            ax.bar_label(b,labels=[numero_it(v[g],1) for g in gruppi],padding=3,fontsize=9)
        ax.axvline(0,color=GRIGIO,linewidth=1)
        ax.set(xlabel='Coefficiente (USD per unità trasformata)',yticks=x,yticklabels=[NOMI_FEATURE.get(g,g) for g in gruppi],xlim=(-massimo*1.24,massimo*1.24))
        ax.invert_yaxis();ax.xaxis.set_major_formatter(FuncFormatter(lambda v,p:numero_it(v)))
        ax.legend(frameon=False,loc='upper right');salva_fig(fig,out/f'interpretazione_numeriche_{c}.png')


def campione_permutazioni(n):
    # Identico campione e identiche permutazioni per AY e BO.
    rng=np.random.default_rng(SEED)
    indici=np.sort(rng.choice(n,min(N_CAMPIONE,n),replace=False))
    return indici,[rng.permutation(len(indici)) for _ in range(RIPETIZIONI)]

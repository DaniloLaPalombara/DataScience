"""Confronto OOF finale: nessun fit, clipping a 1 USD e benchmark MMR."""
from pathlib import Path
import csv
import hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from metriche import calcola_metriche
from recupera_previsioni_oof import HASH_Y, HASH_FOLD, N
from analisi_previsioni_negative import BASE, MODELLI, NOMI, CONFIG, salva_csv, verifica

# 1. Fonti dei tempi storici: non sono misure di un benchmark controllato.
def leggi(nome):
    with (BASE / (nome + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def tempi_storici():
    fonti = {
        'lineare': 'risultati_regressione_riferimento',
        'ridge': 'risultati_ottimizzazione_ridge',
        'albero': 'risultati_foglie_albero',
        'forest': 'risultati_validazione_random_forest',
        'gb': 'risultati_validazione_gradient_boosting',
    }
    out = {}
    for m, fonte in fonti.items():
        righe = leggi(fonte)
        for c in CONFIG:
            r = [v for v in righe if v['configurazione'] == c
                 and (m != 'ridge' or float(v['alpha']) == (0.01 if c == 'AY' else 100))
                 and (m != 'albero' or v['strategia'] == ('B' if c == 'AY' else 'D'))]
            verifica(len(r) == 1, f'Fonte tempi ambigua: {m} {c}')
            out[m, c] = r[0]
    return out


# 2. Metriche per modello, fold e fascia: benchmark MMR solo in BO.
def analizza(z, tempi, riferimenti):
    y = z['y']; sintesi, folds, fasce, contributo = [], [], [], []
    for c in CONFIG:
        coppie = list(zip(MODELLI, NOMI)) + ([('mmr', 'MMR diretto')] if c == 'BO' else [])
        for m, nome in coppie:
            p = z['mmr'] if m == 'mmr' else np.maximum(1., z[m+'_'+c])
            base = dict(modello=nome, configurazione=c)
            met = calcola_metriche(y, p)
            if m != 'mmr':
                for k in ('mae','rmse','r2','negative'):
                    verifica(np.isclose(met[k], float(riferimenti[nome,c][k]), rtol=0, atol=1e-6), f'Metrica diversa: {nome} {c} {k}')
                storico = tempi[m,c]
                orig = calcola_metriche(y,z[m+'_'+c])
                verifica(np.isclose(orig['mae'],float(storico['mae']),rtol=0,atol=0.01),f'Tempo associato a modello diverso: {nome} {c}')
            else:
                storico = {}
            valori = []
            for f in range(1,6):
                mask = z['fold']==f
                mf = calcola_metriche(y[mask],p[mask]); valori.append(mf['mae'])
                folds.append(dict(**base,fold=f,n=int(mask.sum()),**mf))
            sintesi.append(dict(**base,n=len(y),**met,deviazione_mae=float(np.std(valori)),
                                p90_errore_assoluto=float(np.quantile(np.abs(y-p),.9)),
                                p95_errore_assoluto=float(np.quantile(np.abs(y-p),.95)),
                                tempo_totale_storico=storico.get('tempo_totale',''),
                                tempo_addestramento_storico=storico.get('tempo_addestramento',''),
                                tempo_previsione_storico=storico.get('tempo_previsione','')))
            for low,high in zip([0,5000,10000,20000,30000,50000],[5000,10000,20000,30000,50000,np.inf]):
                mask=(y>=low)&(y<high)
                if mask.any():
                    # R2 non definito su gruppi con target costante.
                    fm=calcola_metriche(y[mask],p[mask])
                    if np.ptp(y[mask])==0: fm['r2']=''
                    fasce.append(dict(**base,fascia=f'{low}-{high if np.isfinite(high) else "oltre"}',n=int(mask.sum()),**fm))
    # Confronti appaiati: stesse osservazioni, nessuna inferenza causale.
    mmr_mae=calcola_metriche(y,z['mmr'])['mae']
    for m,nome in zip(MODELLI,NOMI):
        a=np.abs(y-np.maximum(1.,z[m+'_AY'])); b=np.abs(y-np.maximum(1.,z[m+'_BO']))
        contributo.append(dict(modello=nome,mae_AY=a.mean(),mae_BO=b.mean(),
                               riduzione_mae_AY_BO=a.mean()-b.mean(),riduzione_percentuale=100*(1-b.mean()/a.mean()),
                               BO_migliore_percentuale=100*(b<a).mean(),BO_peggiore_percentuale=100*(b>a).mean(),
                               pari_percentuale=100*(b==a).mean(),mae_MMR=mmr_mae,
                               riduzione_mae_vs_MMR=mmr_mae-b.mean()))
    return sintesi, folds, fasce, contributo


# 3. Grafici con unita esplicite; MMR escluso dai confronti dei tempi.
def grafici(z,sintesi,folds,fasce):
    for c in CONFIG:
        righe=[r for r in sintesi if r['configurazione']==c]
        for met in ('mae','rmse','r2'):
            fig,ax=plt.subplots(figsize=(10,5)); ax.bar([r['modello'] for r in righe],[r[met] for r in righe]); ax.tick_params(axis='x',rotation=20)
            ax.set(title=f'Confronto OOF finale {met.upper()} - {c}',ylabel='R2' if met=='r2' else 'USD'); fig.tight_layout(); fig.savefig(BASE/f'finale_{met}_{c}.png',dpi=150); plt.close(fig)
        fig,ax=plt.subplots(figsize=(10,5))
        for r in righe:
            f=[v for v in folds if v['configurazione']==c and v['modello']==r['modello']]; ax.plot([v['fold'] for v in f],[v['mae'] for v in f],marker='o',label=r['modello'])
        ax.set(title=f'MAE OOF nei fold - {c}',xlabel='Fold',ylabel='MAE (USD)',xticks=range(1,6)); ax.legend(); fig.tight_layout(); fig.savefig(BASE/f'finale_fold_{c}.png',dpi=150); plt.close(fig)
        fig,ax=plt.subplots(figsize=(10,5))
        for r in righe:
            f=[v for v in fasce if v['configurazione']==c and v['modello']==r['modello']]; ax.plot([v['fascia'] for v in f],[v['mae'] for v in f],marker='o',label=r['modello'])
        ax.set(title=f'MAE OOF per fascia di prezzo - {c}',ylabel='MAE (USD)'); ax.tick_params(axis='x',rotation=20); ax.legend(); fig.tight_layout(); fig.savefig(BASE/f'finale_fasce_{c}.png',dpi=150); plt.close(fig)
        fig,ax=plt.subplots(figsize=(10,5))
        for r in righe:
            if r['tempo_totale_storico']!='':
                t=float(r['tempo_totale_storico']); ax.scatter(t,r['mae']); ax.annotate(r['modello'],(t,r['mae']),xytext=(4,4),textcoords='offset points')
        ax.set(xscale='log',xlabel='Tempo equivalente storico (s, scala log)',ylabel='MAE (USD)',title=f'Accuratezza e costo storico - {c}'); fig.tight_layout(); fig.savefig(BASE/f'finale_costo_{c}.png',dpi=150); plt.close(fig)
        fig,ax=plt.subplots(figsize=(10,5))
        for m,nome in list(zip(MODELLI,NOMI))+([('mmr','MMR diretto')] if c=='BO' else []):
            p=z['mmr'] if m=='mmr' else np.maximum(1.,z[m+'_'+c]); e=np.sort(np.abs(z['y']-p)); soglie=np.linspace(0,10000,201); ax.plot(soglie,100*np.searchsorted(e,soglie,side='right')/len(e),label=nome)
        ax.set(title=f'Distribuzione cumulativa degli errori assoluti - {c}',xlabel='Soglia di errore (USD)',ylabel='Previsioni entro soglia (%)'); ax.legend(); fig.tight_layout(); fig.savefig(BASE/f'finale_distribuzione_{c}.png',dpi=150); plt.close(fig)


def main():
    # 4. Controlli prima di qualsiasi scrittura; archivio originale in sola lettura.
    with np.load(BASE/'.cache_blocco2/previsioni_oof_unificate/oof.npz',allow_pickle=False) as f: z={k:f[k] for k in f.files}
    y=z['y']; verifica(y.shape==(N,) and y.dtype==np.float64 and hashlib.sha256(y.tobytes()).hexdigest()==HASH_Y and np.all(y>=1),'Target non conforme')
    verifica(np.array_equal(z['indici'],np.arange(N)) and z['fold'].shape==(N,) and np.isin(z['fold'],range(1,6)).all(),'Indici non conformi')
    for f in range(1,6): verifica(hashlib.sha256(np.flatnonzero(z['fold']==f).astype(np.int64).tobytes()).hexdigest()==HASH_FOLD[f-1],f'Fold {f} non conforme')
    for k in ['mmr']+[m+'_'+c for m in MODELLI for c in CONFIG]: verifica(z[k].shape==(N,) and np.isfinite(z[k]).all(),f'Array non valido: {k}')
    verifica(np.all(z['mmr']>0),'MMR non positivo')
    rif={(r['modello'],r['configurazione']):r for r in leggi('confronto_clipping') if r['strategia']=='clipping_1'}
    risultati=analizza(z,tempi_storici(),rif)
    for nome,righe in zip(('confronto_finale_regressori','fold_finale_regressori','fasce_finale_regressori','contributo_mmr_finale'),risultati): salva_csv(nome,righe)
    grafici(z,*risultati[:3])
    for c in CONFIG:
        print('\nCONFIGURAZIONE',c)
        for r in sorted([v for v in risultati[0] if v['configurazione']==c],key=lambda v:v['mae']):
            print(f"{r['modello']:20} MAE={r['mae']:.6f} RMSE={r['rmse']:.6f} R2={r['r2']:.6f} STD={r['deviazione_mae']:.6f}")
    print('OK: confronto finale completato. Nessun fit, nessun accesso al test.')

if __name__=='__main__': main()

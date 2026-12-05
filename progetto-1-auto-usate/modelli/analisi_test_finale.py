"""2.4.f-g: audit e analisi OOF/test, senza fit né modifica dei checkpoint."""
from pathlib import Path
import csv
import hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from metriche import calcola_metriche
from archivio import salva_csv, temporaneo

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'risultati'
CACHE = BASE / '.cache_blocco2'
MODELLI = dict(lineare='Linear Regression', ridge='Ridge', albero='Decision Tree',
               forest='Random Forest', gb='Gradient Boosting')
COPPIE = [(m,c,n) for c in ('AY','BO') for m,n in MODELLI.items()] + [('mmr','BO','MMR diretto')]
LIMITI = [0,5000,10000,20000,30000,50000,np.inf]
FASCE = ['0-5k','5-10k','10-20k','20-30k','30-50k','50k+']
HASH_Y = '3dbe1a5bf40f2aed67fb42e5fec7959c88ac03c5f4de5fd45a7b8682e3e54488'

# 1. Lettura in sola lettura e verifica dell'allineamento degli archivi.
def verifica(ok, msg):
    if not ok: raise ValueError(msg)

def leggi_npz(path):
    with np.load(path,allow_pickle=False) as z: return {k:z[k] for k in z.files}

def leggi_csv(nome):
    with (BASE/nome).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))

def carica():
    o=leggi_npz(CACHE/'previsioni_oof_unificate/oof.npz')
    t=leggi_npz(CACHE/'checkpoint_test_finale/previsioni_test.npz')
    d=leggi_npz(CACHE/'preparazione_test_finale/dati.npz')
    for z,parte,n in [(o,'train',447030),(t,'test',111769)]:
        for k in ('y','mmr'):
            verifica(z[k].shape==(n,) and np.isfinite(z[k]).all(),f'{parte}: {k} non valido')
            np.testing.assert_array_equal(z[k],d[k+'_'+parte])
        verifica(np.all(z['y']>=1) and np.all(z['mmr']>0),'Prezzi non validi')
    verifica(hashlib.sha256(o['y'].tobytes()).hexdigest()==HASH_Y,'Target storico diverso')
    np.testing.assert_array_equal(o['indici'],np.arange(447030))
    np.testing.assert_array_equal(t['indici'],d['indici_test'])
    np.testing.assert_array_equal(np.sort(np.r_[d['indici_train'],d['indici_test']]),np.arange(558799))
    for m,c,_ in COPPIE:
        if m=='mmr': continue
        k=f'{m}_{c}'
        for z in (o,t): verifica(z[k].shape==z['y'].shape and np.isfinite(z[k]).all(),f'Previsioni non valide: {k}')
        np.testing.assert_array_equal(t[k],np.maximum(1.,t[k+'_originale']))
    return o,t

def previsione(z,m,c):
    return z['mmr'] if m=='mmr' else np.maximum(1.,z[f'{m}_{c}'])

# 2. Metriche, fasce e concentrazione dell'errore quadratico.
# SSE/n globale: i contributi delle fasce sommano esattamente al MSE.
def analizza(o,t,rif_o,rif_t):
    confronto=[]; fasce=[]; code=[]; prezzi=[]; mmr=[]
    for insieme,z in [('OOF',o),('test',t)]:
        y=z['y']; n=len(y)
        for f,l,h in zip(FASCE,LIMITI,LIMITI[1:]):
            a=y[(y>=l)&(y<h)]
            prezzi.append(dict(insieme=insieme,fascia=f,n=len(a),percentuale=100*len(a)/n,
                media=float(a.mean()) if len(a) else '',mediana=float(np.median(a)) if len(a) else ''))
    for m,c,nome in COPPIE:
        base=dict(modello=nome,configurazione=c)
        met=[]; contributi=[]
        for insieme,z,rif in [('OOF',o,rif_o),('test',t,rif_t)]:
            y=z['y']; p=previsione(z,m,c); e=y-p; a=np.abs(e); q=e**2; n=len(y)
            r=calcola_metriche(y,p); ref=rif[nome,c]
            for k,v in r.items(): verifica(np.isclose(v,float(ref[k]),rtol=0,atol=1e-6),f'{insieme} {nome} {c}: {k} differente')
            quant=dict(p90=float(np.quantile(a,.9)),p95=float(np.quantile(a,.95)),p99=float(np.quantile(a,.99)))
            met.append(dict(**r,**quant))
            sse=q.sum(); ordinati=np.sort(q); nc=max(1,int(np.ceil(n*.01)))
            code.append(dict(**base,insieme=insieme,n=n,**quant,errore_massimo=float(a.max()),
                top_1_percento_n=nc,top_1_percento_quota_sse=100*ordinati[-nc:].sum()/sse if sse else 0,
                rmse_senza_top_1_percento=float(np.sqrt(ordinati[:-nc].mean())),
                sottostime_percentuale=100*(e>0).mean(),sovrastime_percentuale=100*(e<0).mean()))
            contr=[]
            for f,l,h in zip(FASCE,LIMITI,LIMITI[1:]):
                mask=(y>=l)&(y<h); nf=int(mask.sum()); sf=float(q[mask].sum()); contr.append(sf/n)
                fasce.append(dict(**base,insieme=insieme,fascia=f,n=nf,percentuale=100*nf/n,
                    mae=float(a[mask].mean()) if nf else '',rmse=float(np.sqrt(sf/nf)) if nf else '',
                    errore_medio=float(e[mask].mean()) if nf else '',quota_sse=100*sf/sse if sse else 0,
                    contributo_mse=sf/n))
            verifica(np.isclose(sum(contr),r['rmse']**2,rtol=1e-12),'Decomposizione MSE non coerente')
            contributi.append(contr)
        a,b=met
        confronto.append(dict(**base,**{f'{k}_{s}':v for s,d in [('oof',a),('test',b)] for k,v in d.items()},
            delta_mae=b['mae']-a['mae'],delta_rmse=b['rmse']-a['rmse'],delta_r2=b['r2']-a['r2'],
            delta_mse=b['rmse']**2-a['rmse']**2,tempo_fit_test=rif_t[nome,c]['tempo_addestramento'],
            tempo_pred_test=rif_t[nome,c]['tempo_previsione'],
            **{f'delta_mse_fascia_{i+1}':v-u for i,(u,v) in enumerate(zip(*contributi))}))
    # Confronto appaiato sulle medesime vendite del test.
    y=t['y']; benchmark=np.abs(y-t['mmr'])
    for m,nome in MODELLI.items():
        a=np.abs(y-previsione(t,m,'AY')); b=np.abs(y-previsione(t,m,'BO'))
        mmr.append(dict(modello=nome,mae_AY=a.mean(),mae_BO=b.mean(),mae_MMR=benchmark.mean(),
            riduzione_AY_BO_percentuale=100*(1-b.mean()/a.mean()),riduzione_MMR_BO_percentuale=100*(1-b.mean()/benchmark.mean()),
            BO_migliore_AY_percentuale=100*(b<a).mean(),BO_peggiore_AY_percentuale=100*(b>a).mean(),
            BO_pari_AY_percentuale=100*(b==a).mean(),BO_migliore_MMR_percentuale=100*(b<benchmark).mean()))
    return confronto,fasce,code,prezzi,mmr

# 3. Grafici mirati: nessuna esclusione degli errori dalle metriche ufficiali.
def salva(fig,nome):
    fig.tight_layout()
    with temporaneo(BASE/f'test_finale_{nome}.png') as tmp: fig.savefig(tmp,format='png',dpi=150)
    plt.close(fig)

def grafici(o,t,confronto,fasce,code,prezzi):
    for c in ('AY','BO'):
        rr=[r for r in confronto if r['configurazione']==c]; x=np.arange(len(rr))
        for k in ('mae','rmse'):
            fig,ax=plt.subplots(figsize=(11,5)); ax.bar(x-.2,[r[k+'_oof'] for r in rr],.4,label='OOF'); ax.bar(x+.2,[r[k+'_test'] for r in rr],.4,label='Test')
            ax.set(xticks=x,xticklabels=[r['modello'] for r in rr],ylabel=f'{k.upper()} (USD)',title=f'Confronto OOF-test {k.upper()} - {c}'); ax.tick_params(axis='x',rotation=20); ax.legend(); salva(fig,f'{k}_{c}')
        fig,ax=plt.subplots(figsize=(11,5))
        for r in rr:
            f=[v for v in fasce if v['configurazione']==c and v['modello']==r['modello'] and v['insieme']=='test']; ax.plot(FASCE,[v['rmse'] if v['rmse']!='' else np.nan for v in f],marker='o',label=r['modello'])
        ax.set(title=f'RMSE sul test per fascia di prezzo - {c}',xlabel='Prezzo reale (USD)',ylabel='RMSE (USD)'); ax.legend(); salva(fig,f'fasce_{c}')
        fig,ax=plt.subplots(figsize=(11,5)); w=.8/len(rr)
        for i,r in enumerate(rr): ax.bar(np.arange(6)+(i-(len(rr)-1)/2)*w,[r[f'delta_mse_fascia_{j+1}'] for j in range(6)],w,label=r['modello'])
        ax.axhline(0,color='black',lw=.8); ax.set(xticks=range(6),xticklabels=FASCE,title=f'Contributi alla variazione del MSE test - OOF - {c}',ylabel='Differenza di contributo (USD²)',xlabel='Fascia del prezzo reale'); ax.legend(); salva(fig,f'delta_mse_{c}')
        # Hexbin usa tutte le vendite, con conteggi in scala logaritmica.
        y=t['y']; p=previsione(t,'gb',c); fig,ax=plt.subplots(figsize=(7,6)); hb=ax.hexbin(y,p,gridsize=65,bins='log',mincnt=1); lim=max(y.max(),p.max()); ax.plot([0,lim],[0,lim],'k--',lw=1); fig.colorbar(hb,ax=ax,label='Numero di vendite (scala log)'); ax.set(title=f'Gradient Boosting {c}: prezzi reali e predetti',xlabel='Prezzo reale (USD)',ylabel='Prezzo predetto (USD)'); salva(fig,f'reali_predetti_{c}')
        fig,ax=plt.subplots(figsize=(9,5)); hb=ax.hexbin(p,y-p,gridsize=65,bins='log',mincnt=1); ax.axhline(0,color='black',ls='--'); fig.colorbar(hb,ax=ax,label='Numero di vendite (scala log)'); ax.set(title=f'Gradient Boosting {c}: residui sul test',xlabel='Prezzo predetto (USD)',ylabel='Reale - predetto (USD)'); salva(fig,f'residui_{c}')
        fig,ax=plt.subplots(figsize=(11,5)); rfit=[r for r in rr if r['tempo_fit_test']!='']; ax.scatter([float(r['tempo_fit_test']) for r in rfit],[r['mae_test'] for r in rfit]);
        for i,r in enumerate(rfit): ax.annotate(r['modello'],(float(r['tempo_fit_test']),r['mae_test']),xytext=(5,(-13 if i==1 else 6)),textcoords='offset points')
        ax.margins(x=.25,y=.18); ax.set(xscale='log',title=f'Accuratezza e tempo di fit finale - {c}',xlabel='Tempo fit (s, scala log)',ylabel='MAE test (USD)'); salva(fig,f'costo_{c}')
    fig,ax=plt.subplots(figsize=(9,5)); x=np.arange(6)
    for i,s in enumerate(('OOF','test')): ax.bar(x+(i-.5)*.4,[r['percentuale'] for r in prezzi if r['insieme']==s],.4,label='Training' if s=='OOF' else 'Test')
    ax.set(xticks=x,xticklabels=FASCE,title='Distribuzione dei prezzi reali: training e test',ylabel='Vendite (%)'); ax.legend(); salva(fig,'distribuzione_prezzi')
    fig,ax=plt.subplots(figsize=(12,5)); x=np.arange(len(confronto));
    for i,s in enumerate(('OOF','test')): ax.bar(x+(i-.5)*.4,[r['top_1_percento_quota_sse'] for r in code if r['insieme']==s],.4,label=s)
    ax.set(xticks=x,xticklabels=[r['modello']+' '+r['configurazione'] for r in confronto],title='Quota di errore quadratico concentrata nell’1% peggiore',ylabel='Quota SSE (%)'); ax.tick_params(axis='x',rotation=35); ax.legend(); salva(fig,'concentrazione_sse')

# 4. Audit completo prima delle scritture; nessuna lettura dei modelli Joblib.
def main():
    o,t=carica()
    ro={(r['modello'],r['configurazione']):r for r in leggi_csv('confronto_finale_regressori.csv')}
    rt={(r['modello'],r['configurazione']):r for r in leggi_csv('risultati_test_finale.csv') if r['strategia']=='clipping_1' or r['modello']=='MMR diretto'}
    verifica(len(ro)==len(rt)==11,'Riferimenti incompleti')
    out=analizza(o,t,ro,rt)
    for nome,righe in zip(('confronto_oof_test','fasce_oof_test','code_errori_oof_test','distribuzione_prezzi_oof_test','contributo_mmr_test'),out):
        salva_csv(BASE/f'{nome}.csv',righe); print(f'{nome}.csv: {len(righe)} righe')
    grafici(o,t,*out[:4])
    for r in out[0]: print(f"{r['modello']:20} {r['configurazione']} delta MAE={r['delta_mae']:+.2f} delta RMSE={r['delta_rmse']:+.2f} delta MSE={r['delta_mse']:+.2f}")
    print('OK: 5 CSV, 16 grafici; nessun fit, checkpoint in sola lettura.')

if __name__=='__main__': main()

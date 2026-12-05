"""2.3.4.d: validazione OOF completa del Gradient Boosting, cinque fold per VIN."""
import csv
from contextlib import ExitStack
from time import perf_counter

import joblib
import numpy as np
import affinamento_estimators_gradient_boosting_AY as aff
import matplotlib.pyplot as plt

estim, base, archivio = aff.estim, aff.base, aff.archivio
RISULTATI = base.RISULTATI
CHECKPOINT = RISULTATI / '.cache_blocco2' / 'checkpoint_validazione_gradient_boosting'
SCELTE = {'AY': 250, 'BO': 150}
CSV_AY = RISULTATI / 'fold_affinamento_estimators_gradient_boosting_AY.csv'
INIZIALE = RISULTATI / 'risultati_regressione_gradient_boosting.csv'


# 1. Verifica la provenienza dei modelli senza modificare i manifest storici.
def sorgente(c, f):
    return aff.percorso(f, 250) if c == 'AY' else estim.percorso(c, f, 150)


def leggi_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as file:
        return list(csv.DictReader(file))


def riferimenti():
    storico = aff.lr.leggi_storico()
    if not (aff.CHECKPOINT / 'manifest.json').is_file():
        raise ValueError('Manifest affinamento AY mancante')
    inputs = [aff.lr.CSV_STORICO, estim.CHECKPOINT / 'manifest.json']
    inputs.extend(estim.percorso('AY', f, 150) for f in base.FOLD_SCREENING)
    archivio.verifica_manifest(aff.CHECKPOINT, aff.__file__, inputs,
        dict(modello=estim.crea('AY',150).get_params(), stadi=aff.STADI, fold=base.FOLD_SCREENING))
    rr = leggi_csv(CSV_AY)
    ay = {(r['configurazione'], int(r['fold']), int(r['n_estimators'])): r for r in rr}
    if len(rr) != 6 or set(ay) != {('AY', f, n) for f in (1,2) for n in aff.STADI}:
        raise ValueError('CSV affinamento AY incompleto')
    return {(c,f): (ay if c == 'AY' else storico)[c,f,n]
            for c,n in SCELTE.items() for f in (1,2)}


def riga(c, f, tr, va, y, record, colonne):
    r = estim.parametri(estim.samples.profondita.riga_fold(c, estim.samples.PROFONDITA[c],
        f,tr,va,y,record,colonne), c, SCELTE[c])
    return r


# 2. Recupera i quattro modelli locali e confronta tutti i campi numerici storici.
def ricerca(dati, folds, storico, colonne_attese=base.COLONNE_AY):
    y = dati['y']; righe = []; nuovi = recuperati = 0
    oof = {c: np.full(len(y), np.nan) for c in SCELTE}
    copertura = {c: np.zeros(len(y), dtype=np.uint8) for c in SCELTE}
    def registra(c, f, tr, va, record, origine):
        r = riga(c,f,tr,va,y,record,colonne_attese[f-1]+int(c=='BO'))
        pred = record['previsioni']
        if not np.array_equal(record['indici_val'],va) or pred.shape != va.shape or not np.isfinite(pred).all():
            raise ValueError('Indici o previsioni incompatibili')
        if np.any(copertura[c][va]):
            raise ValueError('Copertura OOF duplicata')
        oof[c][va] = pred; copertura[c][va] += 1
        righe.append(dict(modello='Gradient Boosting ottimizzato', origine=origine, **r))
        print(f"[{len(righe)}/10] {c} fold={f} | {origine} | MAE={r['mae']:.4f} | RMSE={r['rmse']:.2f} | gap={r['gap_mae']:.2f}", flush=True)
        return r
    # Verifica tutti i riferimenti prima di ogni nuovo addestramento.
    for f in (1,2):
        tr,va = folds[f-1]; matrici = base.prepara_fold_dati(dati,tr,va)
        for c,n in SCELTE.items():
            modello,record = estim.valida_bundle(joblib.load(sorgente(c,f)), c,f,n,tr,va,matrici[c])
            r = riga(c,f,tr,va,y,record,colonne_attese[f-1]+int(c=='BO'))
            for k,v in r.items():
                if k != 'configurazione' and not np.isclose(v,float(storico[c,f][k]),rtol=1e-10,atol=1e-8):
                    raise ValueError(f'Riferimento storico incompatibile {c}/{f}: {k}')
            # Controlla anche il MAE di training direttamente dal modello.
            mt = float(np.mean(np.abs(y[tr]-modello.predict(matrici[c]['train']))))
            if not np.isclose(mt,record['mae_training'],rtol=1e-10,atol=1e-8):
                raise ValueError(f'MAE training storico incompatibile {c}/{f}')
            registra(c,f,tr,va,record,'modello storico')
            del modello,record
        del matrici
    # 3. Addestra solo i fold mancanti; conserva modelli e previsioni atomicamente.
    for f in (3,4,5):
        tr,va = folds[f-1]; matrici = None
        for c,n in SCELTE.items():
            path = CHECKPOINT / f'{c}_fold_{f}_n_{n}.joblib'
            if matrici is None:
                matrici = base.prepara_fold_dati(dati,tr,va)
            if path.exists():
                modello,record = estim.valida_bundle(joblib.load(path),c,f,n,tr,va,matrici[c])
                recuperati += 1
            else:
                print(f'Nuovo fit: {c} fold={f}, {n} alberi',flush=True)
                modello = estim.crea(c,n)
                record = estim.estendi(modello,None,n,matrici[c],y[tr],va)
                with archivio.temporaneo(path) as tmp:
                    joblib.dump(dict(identita=(c,f,n),indici_train=tr,modello=modello,record=record),tmp,compress=3)
                nuovi += 1
            registra(c,f,tr,va,record,'nuovo fold')
            del modello,record
        del matrici
    for c in SCELTE:
        if not np.all(copertura[c]==1) or not np.isfinite(oof[c]).all():
            raise ValueError(f'Copertura OOF incompleta {c}')
    return righe,oof,nuovi,recuperati


# 4. Calcola le metriche sulle singole previsioni OOF, non medie di R² o mediane.
def aggrega(y, oof, righe):
    out = []
    for c,n in SCELTE.items():
        rr = [r for r in righe if r['configurazione']==c]
        if sorted(r['fold'] for r in rr) != [1,2,3,4,5]:
            raise ValueError('Fold incompleti')
        z = dict(modello='Gradient Boosting ottimizzato',configurazione=c,
                 n_estimators=n,learning_rate=.1,**base.calcola_metriche(y,oof[c]))
        z['deviazione_mae'] = float(np.std([r['mae'] for r in rr]))
        z['feature_medie'] = float(np.mean([r['numero_feature'] for r in rr]))
        for k in ('mae_training','foglie_medie_albero','profondita_media_albero'):
            z[k] = float(np.average([r[k] for r in rr],weights=[r['numero_training'] for r in rr]))
        z['gap_mae'] = z['mae']-z['mae_training']
        for k in ('tempo_preprocessing','tempo_addestramento','tempo_previsione','tempo_diagnostica','tempo_totale'):
            z[k] = sum(r[k] for r in rr)
        out.append(z)
    return out


def confronto(out, iniziale):
    ref = {r['configurazione']:r for r in iniziale}
    if len(iniziale)!=2 or set(ref)!=set(SCELTE):
        raise ValueError('Riepilogo iniziale incompatibile')
    rows = []
    for r in out:
        c = r['configurazione']
        for k in ('mae','rmse','r2','negative','tempo_totale'):
            a,b = float(ref[c][k]),float(r[k])
            rows.append(dict(configurazione=c,metrica=k,iniziale=a,ottimizzata=b,
                delta=b-a,delta_percentuale=100*(b-a)/a if a else 'N/D'))
    return rows


# 5. Grafici coerenti con la validazione della Random Forest.
def grafici(righe, delta):
    nota = 'Cinque fold per VIN; OOF sul training. I primi due fold sono stati usati nello screening.'
    def salva(fig,nome):
        with archivio.temporaneo(RISULTATI / f'{nome}_validazione_gradient_boosting.png') as tmp:
            with tmp.open('wb') as file: base.salva_grafico(fig,file,nota)
    for k,t in [('mae','MAE (USD)'),('rmse','RMSE (USD)'),('tempo_totale','Tempo equivalente (s)')]:
        fig,assi = plt.subplots(1,2,figsize=(11,4.5))
        for ax,c in zip(assi,SCELTE):
            r = next(r for r in delta if r['configurazione']==c and r['metrica']==k)
            bars = ax.bar(['Iniziale','Ottimizzato'],[r['iniziale'],r['ottimizzata']],color=['#477CA5','#269B72'])
            ax.bar_label(bars,fmt='%.2f'); ax.set_ylim(0,1.18*max(r['iniziale'],r['ottimizzata'],1)); ax.set(title=c,ylabel=t); ax.grid(axis='y',alpha=.2)
        fig.suptitle(f'Gradient Boosting: confronto iniziale e ottimizzato – {t}',fontweight='bold'); salva(fig,k)
    for gap in (False,True):
        fig,assi = plt.subplots(1,2,figsize=(11,4.5))
        for ax,c in zip(assi,SCELTE):
            rr = sorted((r for r in righe if r['configurazione']==c),key=lambda r:r['fold']); f=np.arange(1,6)
            if gap:
                ax.bar(f-.18,[r['mae_training'] for r in rr],.36,label='Training'); ax.bar(f+.18,[r['mae'] for r in rr],.36,label='Validazione'); ax.legend()
            else: ax.plot(f,[r['mae'] for r in rr],marker='o')
            ax.set(title=c,xlabel='Fold',ylabel='MAE (USD)',xticks=f); ax.grid(axis='y',alpha=.2)
        fig.suptitle('Gradient Boosting: '+('training e validazione' if gap else 'MAE nei cinque fold'),fontweight='bold'); salva(fig,'gap' if gap else 'mae_fold')


# 6. Esecuzione riprendibile, con manifest e output separati.
def main():
    t = perf_counter(); estim.verifica_incrementale()
    s = estim.samples
    with ExitStack() as stack:
        for p in (base.CHECKPOINT,s.profondita.CHECKPOINT,s.foglie.CHECKPOINT,s.feature.CHECKPOINT,s.CHECKPOINT,estim.CHECKPOINT,aff.CHECKPOINT,CHECKPOINT):
            stack.enter_context(archivio.scrittore_unico(p))
        storico = riferimenti()
        inputs = [CSV_AY,aff.lr.CSV_STORICO,INIZIALE,aff.CHECKPOINT/'manifest.json',estim.CHECKPOINT/'manifest.json']
        inputs += [sorgente(c,f) for c in SCELTE for f in (1,2)]
        archivio.verifica_manifest(CHECKPOINT,__file__,inputs,dict(modelli={c:estim.crea(c,n).get_params() for c,n in SCELTE.items()},fold=[1,2,3,4,5]))
        dati = base.carica_training(includi_mmr=True)
        folds = list(base.fold_vin(dati['X'],dati['y'],dati['vin'])); base.verifica_training(dati,folds)
        righe,oof,nuovi,recuperati = ricerca(dati,folds,storico)
        out = aggrega(dati['y'],oof,righe); delta = confronto(out,leggi_csv(INIZIALE))
        for nome,rr in [('fold',righe),('risultati',out),('confronto',delta)]:
            archivio.salva_csv(RISULTATI/f'{nome}_validazione_gradient_boosting.csv',rr)
        archivio.salva_npz(CHECKPOINT/'oof.npz',indici=np.arange(len(dati['y'])),y=dati['y'],**oof)
        grafici(righe,delta)
        for r in out:
            print(f"{r['configurazione']} | MAE={r['mae']:.4f} | RMSE={r['rmse']:.2f} | R2={r['r2']:.6f} | negative={r['negative']} | gap={r['gap_mae']:.2f} | tempo equivalente={r['tempo_totale']:.2f}s")
        print(f'Modelli storici: 4; nuovi fit: {nuovi}; nuovi fold recuperati: {recuperati}')
        print(f'Tempo effettivo: {perf_counter()-t:.2f}s. Copertura OOF completa. Test escluso da questa fase.')

if __name__ == '__main__':
    main()

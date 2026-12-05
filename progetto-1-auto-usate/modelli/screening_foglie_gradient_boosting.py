"""Fase 2.3.4.a.3: screening congiunto di leaf e split, su due fold VIN."""
import csv
from time import perf_counter

import numpy as np
import affinamento_profondita_gradient_boosting as precedente
import screening_struttura_gradient_boosting as base

archivio = base.archivio
RISULTATI = base.RISULTATI
CHECKPOINT = RISULTATI / '.cache_blocco2' / 'checkpoint_foglie_gradient_boosting'
CSV_PRECEDENTE = RISULTATI / 'fold_affinamento_profondita_gradient_boosting.csv'
PROFONDITA = {'AY': 20, 'BO': 12}
FOGLIE = (10, 5, 20, 50)
RIFERIMENTO = 10


# 1. Verifica della provenienza dei due esperimenti precedenti.
def leggi_riferimenti():
    precedente.leggi_riferimenti()
    if not (precedente.CHECKPOINT / 'manifest.json').is_file():
        raise ValueError('Manifest affinamento mancante')
    inputs = [precedente.CSV_PRECEDENTE, base.STORICO, base.CHECKPOINT / 'manifest.json']
    inputs.extend(base.percorso_checkpoint(c,p,f) for c,p in precedente.RIFERIMENTI.items()
                  for f in base.FOLD_SCREENING)
    archivio.verifica_manifest(precedente.CHECKPOINT, precedente.__file__, inputs,
        dict(modello=base.crea_modello().get_params(), griglia=precedente.GRIGLIA,
             fold=base.FOLD_SCREENING))
    with CSV_PRECEDENTE.open(encoding='utf-8-sig', newline='') as file:
        righe = list(csv.DictReader(file))
    storico = {(r['configurazione'], int(r['max_depth']), int(r['fold'])):r for r in righe}
    attesi = {(c,p,f) for c,pp in precedente.GRIGLIA.items() for p in pp for f in base.FOLD_SCREENING}
    if len(righe)!=len(attesi) or set(storico)!=attesi:
        raise ValueError('CSV affinamento incompleto')
    return storico


def percorso(c,leaf,f):
    return CHECKPOINT / f'{c}_leaf_{leaf}_fold_{f}.npz'


# 2. Fit con i moduli condivisi; cambiano soltanto leaf e split.
def addestra(matrici,y_train,va,c,leaf):
    modello = base.modello_profondita(PROFONDITA[c]).set_params(
        min_samples_leaf=leaf,min_samples_split=2*leaf)
    modello,pred,t_fit,t_pred = base.fit_predict_cronometrati(
        modello,matrici['train'],matrici['val'],lambda:y_train,perf_counter)
    inizio = perf_counter()
    mae_train = float(np.mean(np.abs(y_train-modello.predict(matrici['train']))))
    alberi = modello.estimators_.ravel()
    if len(alberi)!=modello.n_estimators or pred.shape!=va.shape or not np.isfinite(pred).all():
        raise ValueError('Fit o previsioni non validi')
    return dict(indici_val=va,previsioni=pred,numero_feature=matrici['numero_feature'],
        mae_training=mae_train,foglie_medie_albero=float(np.mean([a.get_n_leaves() for a in alberi])),
        profondita_media_albero=float(np.mean([a.get_depth() for a in alberi])),
        tempo_preprocessing=matrici['tempo_preprocessing'],tempo_addestramento=t_fit,
        tempo_previsione=t_pred,tempo_diagnostica=perf_counter()-inizio)


# 3. Recupero dei riferimenti prima di ogni nuovo fit, poi ricerca riprendibile.
def ricerca(dati,folds,storico,colonne_attese=base.COLONNE_AY):
    y=dati['y']
    righe,predizioni=[],{}
    for f in base.FOLD_SCREENING:
        tr,va=folds[f-1]
        for c,p in PROFONDITA.items():
            record=archivio.leggi_previsioni(precedente.percorso(c,p,f),va)
            r=precedente.riga_fold(c,p,f,tr,va,y,record,colonne_attese[f-1]+int(c=='BO'))
            for k,v in r.items():
                if k!='configurazione' and not np.isclose(v,float(storico[c,p,f][k]),rtol=1e-10,atol=1e-8):
                    raise ValueError(f'Riferimento {c}/{p}/{f} incompatibile: {k}')
            r.update(min_samples_leaf=10,min_samples_split=20)
            righe.append(r)
            predizioni[c,10,f]=record['previsioni']
            print(f'Riferimento verificato: {c} D={p} leaf=10 fold={f}',flush=True)
    nuovi=recuperati=0
    candidati=[(c,l) for c in PROFONDITA for l in FOGLIE if l!=10]
    for f in base.FOLD_SCREENING:
        tr,va=folds[f-1]
        matrici=None
        if any(not percorso(c,l,f).exists() for c,l in candidati):
            matrici=base.prepara_fold_dati(dati,tr,va)
        for c,l in candidati:
            path=percorso(c,l,f)
            esiste=path.exists()
            print(f'[{nuovi+recuperati+1}/12] {c} D={PROFONDITA[c]} leaf={l} split={2*l} fold={f}',flush=True)
            record=archivio.leggi_previsioni(path,va) if esiste else addestra(matrici[c],y[tr],va,c,l)
            r=precedente.riga_fold(c,PROFONDITA[c],f,tr,va,y,record,colonne_attese[f-1]+int(c=='BO'))
            r.update(min_samples_leaf=l,min_samples_split=2*l)
            if esiste:
                recuperati+=1
            else:
                archivio.salva_npz(path,**record)
                nuovi+=1
            righe.append(r)
            predizioni[c,l,f]=record['previsioni']
            print(f"MAE={r['mae']:.2f} | RMSE={r['rmse']:.2f} | gap={r['gap_mae']:.2f} | fit={r['tempo_addestramento']:.2f}s",flush=True)
        del matrici
    return righe,predizioni,nuovi,recuperati


# 4. Adattatore dell'aggregatore esistente: usa leaf come chiave temporanea,
# ripristina le impostazioni del modulo e conserva la vera profondità nei CSV.
def aggrega(righe,pred,folds,y):
    copie=[dict(r,max_depth=r['min_samples_leaf']) for r in righe]
    griglia,riferimento=base.GRIGLIA,base.RIFERIMENTO
    try:
        base.GRIGLIA={c:FOGLIE for c in PROFONDITA}
        base.RIFERIMENTO=10
        out,delta=base.aggrega(copie,pred,folds,y)
    finally:
        base.GRIGLIA,base.RIFERIMENTO=griglia,riferimento
    for r in out+delta:
        leaf=r['max_depth']
        r.update(max_depth=PROFONDITA[r['configurazione']],min_samples_leaf=leaf,min_samples_split=2*leaf)
    return out,delta


# 5. Grafici condivisi, pubblicati atomicamente con nomi nuovi.
def grafici(out):
    nota='Fold 1 e 2 per VIN; 50 alberi. Leaf e split variati insieme. Screening.'
    for c in PROFONDITA:
        rr={r['min_samples_leaf']:r for r in out if r['configurazione']==c}
        labels=[f'L={l}, S={2*l}'+(' (R)' if l==10 else '') for l in FOGLIE]
        fig=base.barre_prestazioni(rr,FOGLIE,labels,dimensioni=(10,5),larghezza=.34,
            titolo=f'Gradient Boosting {c}: screening delle foglie (D={PROFONDITA[c]})')
        with archivio.temporaneo(RISULTATI/f'prestazioni_foglie_gradient_boosting_{c}.png') as tmp:
            with tmp.open('wb') as file:
                base.salva_grafico(fig,file,nota)
        fig=base.barre_tempi(rr,FOGLIE,labels,chiave_tempo='tempo_totale',
            colori=['#269B72' if rr[l]['candidato']=='si' else '#477CA5' for l in FOGLIE],
            dimensioni=(10,5),titolo=f'Gradient Boosting {c}: costo delle foglie',
            ylabel='Tempo equivalente per due fold (s)',limite_minimo=1)
        with archivio.temporaneo(RISULTATI/f'tempi_foglie_gradient_boosting_{c}.png') as tmp:
            with tmp.open('wb') as file:
                base.salva_grafico(fig,file,nota+' Verde: due candidati con MAE minore.')


def main():
    inizio=perf_counter()
    with archivio.scrittore_unico(base.CHECKPOINT), archivio.scrittore_unico(precedente.CHECKPOINT), archivio.scrittore_unico(CHECKPOINT):
        storico=leggi_riferimenti()
        inputs=[CSV_PRECEDENTE,precedente.CHECKPOINT/'manifest.json']
        inputs.extend(precedente.percorso(c,p,f) for c,p in PROFONDITA.items() for f in base.FOLD_SCREENING)
        archivio.verifica_manifest(CHECKPOINT,__file__,inputs,
            dict(modello=base.crea_modello().get_params(),profondita=PROFONDITA,
                 foglie=FOGLIE,split=[2*l for l in FOGLIE],fold=base.FOLD_SCREENING))
        dati=base.carica_training(includi_mmr=True)
        folds=list(base.fold_vin(dati['X'],dati['y'],dati['vin']))
        base.verifica_training(dati,folds)
        righe,pred,nuovi,recuperati=ricerca(dati,folds,storico)
        out,delta=aggrega(righe,pred,folds,dati['y'])
        for nome,record in [('fold',righe),('screening',out),('delta',delta)]:
            archivio.salva_csv(RISULTATI/f'{nome}_foglie_gradient_boosting.csv',record)
        grafici(out)
        print('\nRIEPILOGO SCREENING DELLE FOGLIE')
        for r in out:
            print(f"{r['configurazione']} D={r['max_depth']} leaf={r['min_samples_leaf']} split={r['min_samples_split']} | MAE={r['mae']:.4f} | RMSE={r['rmse']:.2f} | gap={r['gap_mae']:.2f} | delta R={r['delta_mae_R']:+.2f} | candidato={r['candidato']}")
        print(f'Valutazioni: {len(righe)}; riferimenti: 4; nuovi fit: {nuovi}; recuperati: {recuperati}')
        print(f'Tempo effettivo della sessione: {perf_counter()-inizio:.2f} s')
        print('SCREENING COMPLETATO. Solo due fold; test set non utilizzato per selezione.')


if __name__=='__main__':
    main()

"""Fase 2.3.4.b.1: screening di max_features su due fold VIN."""
import csv
from time import perf_counter
from contextlib import ExitStack

import numpy as np
import screening_struttura_gradient_boosting as base
import affinamento_profondita_gradient_boosting as profondita
import screening_foglie_gradient_boosting as foglie

archivio = base.archivio
RISULTATI = base.RISULTATI
CHECKPOINT = RISULTATI / '.cache_blocco2' / 'checkpoint_feature_gradient_boosting'
CSV_PRECEDENTE = RISULTATI / 'fold_foglie_gradient_boosting.csv'
PROFONDITA = {'AY': 20, 'BO': 12}
LEAF = {'AY': 5, 'BO': 10}
# Chiavi intere in percentuale: evitano ambiguità nei nomi dei checkpoint.
GRIGLIA = (30, 10, 50, 100)
RIFERIMENTO = 30


def percorso(c, percentuale, f):
    return CHECKPOINT / f'{c}_features_{percentuale}_fold_{f}.npz'


def percorso_riferimento(c, f):
    # BO aveva mantenuto il riferimento dell'affinamento della profondità.
    return (foglie.percorso(c, LEAF[c], f) if c == 'AY' else
            profondita.percorso(c, PROFONDITA[c], f))


# 1. Controlla tutta la catena di provenienza senza riscrivere i manifest storici.
def leggi_riferimenti():
    foglie.leggi_riferimenti()
    if not (foglie.CHECKPOINT / 'manifest.json').is_file():
        raise ValueError('Manifest foglie mancante')
    inputs = [foglie.CSV_PRECEDENTE, profondita.CHECKPOINT / 'manifest.json']
    inputs.extend(profondita.percorso(c,p,f) for c,p in foglie.PROFONDITA.items()
                  for f in base.FOLD_SCREENING)
    archivio.verifica_manifest(foglie.CHECKPOINT, foglie.__file__, inputs,
        dict(modello=base.crea_modello().get_params(), profondita=foglie.PROFONDITA,
             foglie=foglie.FOGLIE, split=[2*l for l in foglie.FOGLIE], fold=base.FOLD_SCREENING))
    with CSV_PRECEDENTE.open(encoding='utf-8-sig', newline='') as file:
        righe = list(csv.DictReader(file))
    storico = {(r['configurazione'], int(r['min_samples_leaf']), int(r['fold'])):r for r in righe}
    attesi = {(c,l,f) for c in PROFONDITA for l in foglie.FOGLIE for f in base.FOLD_SCREENING}
    if len(righe) != len(attesi) or set(storico) != attesi:
        raise ValueError('CSV foglie incompleto')
    return storico


# 2. Fit e diagnostica: stesso modello, cambia solo max_features.
def addestra(matrici, y_train, va, c, percentuale):
    modello = base.modello_profondita(PROFONDITA[c]).set_params(
        min_samples_leaf=LEAF[c], min_samples_split=2*LEAF[c],
        max_features=percentuale/100)
    modello, pred, t_fit, t_pred = base.fit_predict_cronometrati(
        modello, matrici['train'], matrici['val'], lambda:y_train, perf_counter)
    inizio = perf_counter()
    mae_train = float(np.mean(np.abs(y_train-modello.predict(matrici['train']))))
    alberi = modello.estimators_.ravel()
    if len(alberi)!=modello.n_estimators or pred.shape!=va.shape or not np.isfinite(pred).all():
        raise ValueError('Fit o previsioni non validi')
    return dict(indici_val=va, previsioni=pred, numero_feature=matrici['numero_feature'],
        mae_training=mae_train, foglie_medie_albero=float(np.mean([a.get_n_leaves() for a in alberi])),
        profondita_media_albero=float(np.mean([a.get_depth() for a in alberi])),
        tempo_preprocessing=matrici['tempo_preprocessing'], tempo_addestramento=t_fit,
        tempo_previsione=t_pred, tempo_diagnostica=perf_counter()-inizio)


def parametri(r, c, percentuale):
    r.update(max_depth=PROFONDITA[c], min_samples_leaf=LEAF[c],
             min_samples_split=2*LEAF[c], max_features=percentuale/100)
    return r


# 3. Verifica prima tutti i riferimenti; prepara le matrici solo se servono nuovi fit.
def ricerca(dati, folds, storico, colonne_attese=base.COLONNE_AY):
    y = dati['y']
    righe, predizioni = [], {}
    for f in base.FOLD_SCREENING:
        tr, va = folds[f-1]
        for c in PROFONDITA:
            record = archivio.leggi_previsioni(percorso_riferimento(c,f), va)
            r = parametri(profondita.riga_fold(c,PROFONDITA[c],f,tr,va,y,record,
                          colonne_attese[f-1]+int(c=='BO')),c,RIFERIMENTO)
            for k,v in r.items():
                if k not in ('configurazione','max_features') and not np.isclose(
                        v,float(storico[c,LEAF[c],f][k]),rtol=1e-10,atol=1e-8):
                    raise ValueError(f'Riferimento {c}/{f} incompatibile: {k}')
            righe.append(r)
            predizioni[c,RIFERIMENTO,f] = record['previsioni']
            print(f'Riferimento verificato: {c} max_features=0.3 fold={f}',flush=True)
    nuovi = recuperati = 0
    candidati = [(c,p) for c in PROFONDITA for p in GRIGLIA if p!=RIFERIMENTO]
    for f in base.FOLD_SCREENING:
        tr,va = folds[f-1]
        matrici = None
        if any(not percorso(c,p,f).exists() for c,p in candidati):
            matrici = base.prepara_fold_dati(dati,tr,va)
        for c,p in candidati:
            path = percorso(c,p,f)
            esiste = path.exists()
            print(f'[{nuovi+recuperati+1}/12] {c} max_features={p/100:g} fold={f}',flush=True)
            record = archivio.leggi_previsioni(path,va) if esiste else addestra(matrici[c],y[tr],va,c,p)
            r = parametri(profondita.riga_fold(c,PROFONDITA[c],f,tr,va,y,record,
                          colonne_attese[f-1]+int(c=='BO')),c,p)
            if esiste:
                recuperati += 1
            else:
                archivio.salva_npz(path,**record)
                nuovi += 1
            righe.append(r)
            predizioni[c,p,f] = record['previsioni']
            print(f"MAE={r['mae']:.2f} | RMSE={r['rmse']:.2f} | gap={r['gap_mae']:.2f} | fit={r['tempo_addestramento']:.2f}s",flush=True)
        del matrici
    return righe,predizioni,nuovi,recuperati


# 4. Riusa l'aggregatore OOF esistente, con chiave temporanea intera.
def aggrega(righe,pred,folds,y):
    copie = [dict(r,max_depth=round(r['max_features']*100)) for r in righe]
    griglia,riferimento = base.GRIGLIA,base.RIFERIMENTO
    try:
        base.GRIGLIA = {c:GRIGLIA for c in PROFONDITA}
        base.RIFERIMENTO = RIFERIMENTO
        out,delta = base.aggrega(copie,pred,folds,y)
    finally:
        base.GRIGLIA,base.RIFERIMENTO = griglia,riferimento
    for r in out+delta:
        parametri(r,r['configurazione'],r['max_depth'])
    return out,delta


# 5. Grafici e CSV distinti dagli esperimenti precedenti.
def grafici(out):
    nota = 'Fold 1 e 2 per VIN; 50 alberi; subsample=0.5. Screening.'
    for c in PROFONDITA:
        rr = {round(r['max_features']*100):r for r in out if r['configurazione']==c}
        labels = [f'F={p/100:g}'+(' (R)' if p==RIFERIMENTO else '') for p in GRIGLIA]
        fig = base.barre_prestazioni(rr,GRIGLIA,labels,dimensioni=(10,5),larghezza=.34,
                                     titolo=f'Gradient Boosting {c}: screening di max_features')
        with archivio.temporaneo(RISULTATI/f'prestazioni_feature_gradient_boosting_{c}.png') as tmp:
            with tmp.open('wb') as file:
                base.salva_grafico(fig,file,nota)
        fig = base.barre_tempi(rr,GRIGLIA,labels,chiave_tempo='tempo_totale',
            colori=['#269B72' if rr[p]['candidato']=='si' else '#477CA5' for p in GRIGLIA],
            dimensioni=(10,5),titolo=f'Gradient Boosting {c}: costo di max_features',
            ylabel='Tempo equivalente per due fold (s)',limite_minimo=1)
        with archivio.temporaneo(RISULTATI/f'tempi_feature_gradient_boosting_{c}.png') as tmp:
            with tmp.open('wb') as file:
                base.salva_grafico(fig,file,nota+' Verde: due candidati con MAE minore.')


def main():
    inizio = perf_counter()
    # Ordine dei lock coerente con quello degli esperimenti precedenti.
    with ExitStack() as stack:
        for cartella in (base.CHECKPOINT,profondita.CHECKPOINT,foglie.CHECKPOINT,CHECKPOINT):
            stack.enter_context(archivio.scrittore_unico(cartella))
        storico = leggi_riferimenti()
        inputs = [CSV_PRECEDENTE,foglie.CHECKPOINT/'manifest.json']
        inputs.extend(percorso_riferimento(c,f) for c in PROFONDITA for f in base.FOLD_SCREENING)
        archivio.verifica_manifest(CHECKPOINT,__file__,inputs,
            dict(modello=base.crea_modello().get_params(),profondita=PROFONDITA,
                 leaf=LEAF,griglia=GRIGLIA,fold=base.FOLD_SCREENING))
        dati = base.carica_training(includi_mmr=True)
        folds = list(base.fold_vin(dati['X'],dati['y'],dati['vin']))
        base.verifica_training(dati,folds)
        righe,pred,nuovi,recuperati = ricerca(dati,folds,storico)
        out,delta = aggrega(righe,pred,folds,dati['y'])
        for nome,record in [('fold',righe),('screening',out),('delta',delta)]:
            archivio.salva_csv(RISULTATI/f'{nome}_feature_gradient_boosting.csv',record)
        grafici(out)
        print('\nRIEPILOGO SCREENING MAX_FEATURES')
        for r in out:
            print(f"{r['configurazione']} F={r['max_features']:g} | MAE={r['mae']:.4f} | RMSE={r['rmse']:.2f} | gap={r['gap_mae']:.2f} | delta R={r['delta_mae_R']:+.2f} | candidato={r['candidato']}")
        print(f'Valutazioni: {len(righe)}; riferimenti: 4; nuovi fit: {nuovi}; recuperati: {recuperati}')
        print(f'Tempo effettivo della sessione: {perf_counter()-inizio:.2f} s')
        print('SCREENING COMPLETATO. Solo due fold; test set non utilizzato per selezione.')


if __name__=='__main__':
    main()

"""Fase 2.3.4.a.2: affinamento della profondità su due fold per VIN."""
import csv
from time import perf_counter

import numpy as np
import screening_struttura_gradient_boosting as base

# 1. Riutilizzo dei moduli e dei controlli dello screening iniziale.
archivio = base.archivio
RISULTATI = base.RISULTATI
CHECKPOINT = RISULTATI / '.cache_blocco2' / 'checkpoint_affinamento_profondita_gradient_boosting'
CSV_PRECEDENTE = RISULTATI / 'fold_struttura_gradient_boosting.csv'
GRIGLIA = {'AY': (10, 12, 15, 20), 'BO': (8, 10, 12, 15)}
RIFERIMENTI = {'AY': 10, 'BO': 8}


def percorso(c, p, f):
    return CHECKPOINT / f'{c}_depth_{p}_fold_{f}.npz'


def leggi_riferimenti():
    # Il manifest precedente deve esistere: non ricrearlo né riscriverlo.
    if not (base.CHECKPOINT / 'manifest.json').is_file():
        raise ValueError('Manifest dello screening iniziale mancante')
    archivio.verifica_manifest(base.CHECKPOINT, base.__file__, [base.STORICO],
        dict(modello=base.crea_modello().get_params(), griglia=base.GRIGLIA, fold=base.FOLD_SCREENING))
    with CSV_PRECEDENTE.open(encoding='utf-8-sig', newline='') as file:
        righe = list(csv.DictReader(file))
    storico = {(r['configurazione'], int(r['max_depth']), int(r['fold'])): r for r in righe}
    attesi = {(c,p,f) for c,pp in base.GRIGLIA.items() for p in pp for f in base.FOLD_SCREENING}
    if len(righe) != len(attesi) or set(storico) != attesi:
        raise ValueError('CSV dello screening iniziale incompleto')
    return storico


def riga_fold(c, p, f, tr, va, y, record, colonne):
    base.verifica_record(record, colonne)
    r = dict(configurazione=c, max_depth=p, fold=f, numero_training=len(tr),
             numero_validazione=len(va), numero_feature=colonne,
             **base.calcola_metriche(y[va], record['previsioni']))
    r.update({k: float(record[k]) for k in base.DIAGNOSTICA})
    r['gap_mae'] = r['mae'] - r['mae_training']
    r['tempo_totale'] = sum(r[k] for k in ('tempo_preprocessing','tempo_addestramento','tempo_previsione'))
    return r


def ricerca(dati, folds, storico, colonne_attese=base.COLONNE_AY):
    # 2. Verifica tutti i riferimenti prima di avviare nuovi fit.
    y = dati['y']
    righe, previsioni = [], {}
    for f in base.FOLD_SCREENING:
        tr, va = folds[f-1]
        for c,p in RIFERIMENTI.items():
            record = archivio.leggi_previsioni(base.percorso_checkpoint(c,p,f), va)
            r = riga_fold(c,p,f,tr,va,y,record,colonne_attese[f-1]+int(c=='BO'))
            # Controlla ogni campo numerico, compresi tempi e diagnostica.
            for k,v in r.items():
                if k != 'configurazione' and not np.isclose(v,float(storico[c,p,f][k]),rtol=1e-10,atol=1e-8):
                    raise ValueError(f'Riferimento {c}/{p}/{f} incompatibile: {k}')
            righe.append(r)
            previsioni[c,p,f] = record['previsioni']
            print(f'Riferimento verificato: {c} D={p} fold={f}', flush=True)
    # 3. Nuovi fit con cache condivisa e checkpoint in una cartella separata.
    nuovi = recuperati = 0
    for f in base.FOLD_SCREENING:
        tr,va = folds[f-1]
        candidati = [(c,p) for c,pp in GRIGLIA.items() for p in pp if p != RIFERIMENTI[c]]
        matrici = None
        if any(not percorso(c,p,f).exists() for c,p in candidati):
            matrici = base.prepara_fold_dati(dati,tr,va)
        for c,p in candidati:
            path = percorso(c,p,f)
            esiste = path.exists()
            print(f'[{nuovi+recuperati+1}/12] {c} D={p} fold={f}',flush=True)
            record = (archivio.leggi_previsioni(path,va) if esiste else
                      base.addestra(matrici[c],y[tr],va,p))
            r = riga_fold(c,p,f,tr,va,y,record,colonne_attese[f-1]+int(c=='BO'))
            if esiste:
                recuperati += 1
            else:
                archivio.salva_npz(path,**record)
                nuovi += 1
            righe.append(r)
            previsioni[c,p,f] = record['previsioni']
            print(f"MAE={r['mae']:.2f} | RMSE={r['rmse']:.2f} | gap={r['gap_mae']:.2f} | fit={r['tempo_addestramento']:.2f}s",flush=True)
        del matrici
    return righe,previsioni,nuovi,recuperati


def aggrega(righe,previsioni,folds,y):
    # 4. Riutilizza l'aggregatore originale, una configurazione alla volta.
    # Le impostazioni del modulo importato sono ripristinate anche in caso di errore.
    vecchia_griglia,vecchio_riferimento = base.GRIGLIA,base.RIFERIMENTO
    out,delta = [],[]
    try:
        for c,pp in GRIGLIA.items():
            base.GRIGLIA,base.RIFERIMENTO = {c:pp},RIFERIMENTI[c]
            a,b = base.aggrega(righe,previsioni,folds,y)
            out.extend(a)
            delta.extend(b)
    finally:
        base.GRIGLIA,base.RIFERIMENTO = vecchia_griglia,vecchio_riferimento
    return out,delta


def grafici(out):
    # 5. Stessi motori grafici, nomi distinti per conservare i risultati iniziali.
    nota = 'Fold 1 e 2 per VIN; 50 alberi. Screening, non validazione completa.'
    for c,pp in GRIGLIA.items():
        rr = {z['max_depth']:z for z in out if z['configurazione']==c}
        labels = [f'D={p}' + (' (R)' if p==RIFERIMENTI[c] else '') for p in pp]
        fig = base.barre_prestazioni(rr,pp,labels,dimensioni=(10,5),larghezza=.34,
                                     titolo=f'Gradient Boosting {c}: affinamento della profondità')
        with archivio.temporaneo(RISULTATI/f'prestazioni_affinamento_profondita_gradient_boosting_{c}.png') as tmp:
            with tmp.open('wb') as file:
                base.salva_grafico(fig,file,nota)
        fig = base.barre_tempi(rr,pp,labels,chiave_tempo='tempo_totale',
            colori=['#269B72' if rr[p]['candidato']=='si' else '#477CA5' for p in pp],
            dimensioni=(10,5),titolo=f'Gradient Boosting {c}: costo dell’affinamento',
            ylabel='Tempo equivalente per due fold (s)',limite_minimo=1)
        with archivio.temporaneo(RISULTATI/f'tempi_affinamento_profondita_gradient_boosting_{c}.png') as tmp:
            with tmp.open('wb') as file:
                base.salva_grafico(fig,file,nota+' Verde: due candidati con MAE minore.')


def main():
    inizio = perf_counter()
    # Blocca scritture concorrenti dello screening e dell'affinamento.
    with archivio.scrittore_unico(base.CHECKPOINT), archivio.scrittore_unico(CHECKPOINT):
        storico = leggi_riferimenti()
        riferimenti = [CSV_PRECEDENTE,base.STORICO,base.CHECKPOINT/'manifest.json']
        riferimenti.extend(base.percorso_checkpoint(c,p,f) for c,p in RIFERIMENTI.items() for f in base.FOLD_SCREENING)
        archivio.verifica_manifest(CHECKPOINT,__file__,riferimenti,
            dict(modello=base.crea_modello().get_params(),griglia=GRIGLIA,fold=base.FOLD_SCREENING))
        dati = base.carica_training(includi_mmr=True)
        folds = list(base.fold_vin(dati['X'],dati['y'],dati['vin']))
        base.verifica_training(dati,folds)
        righe,pred,nuovi,recuperati = ricerca(dati,folds,storico)
        out,delta = aggrega(righe,pred,folds,dati['y'])
        for nome,record in [('fold',righe),('screening',out),('delta',delta)]:
            archivio.salva_csv(RISULTATI/f'{nome}_affinamento_profondita_gradient_boosting.csv',record)
        grafici(out)
        print('\nRIEPILOGO AFFINAMENTO DELLA PROFONDITÀ')
        for z in out:
            print(f"{z['configurazione']} D={z['max_depth']} | MAE={z['mae']:.4f} | RMSE={z['rmse']:.2f} | gap={z['gap_mae']:.2f} | delta R={z['delta_mae_R']:+.2f} | candidato={z['candidato']}")
        print(f'Valutazioni: {len(righe)}; riferimenti: 4; nuovi fit: {nuovi}; recuperati affinamento: {recuperati}')
        print(f'Tempo effettivo della sessione: {perf_counter()-inizio:.2f} s')
        print('AFFINAMENTO COMPLETATO. Solo due fold; test set non utilizzato per selezione.')


if __name__ == '__main__':
    main()

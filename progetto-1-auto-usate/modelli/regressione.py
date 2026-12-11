"""Pipeline di regressione completa, con verifica facoltativa degli artefatti storici.
--riproduci: ricalcola CV iniziale/finale, fit sul training e analisi sul test.
--riusa-storico: nessun fit dei regressori; controlla input, matrici, OOF e modelli
provenienti esclusivamente dal backup locale del proprio progetto.
In entrambi i casi il preprocessing è quello finale, non una nuova ricerca delle feature.
"""
import argparse
import gc
import hashlib
import json
import platform
import sys
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

import joblib
import numpy as np
from sklearn.model_selection import GroupKFold
from sklearn.utils.validation import check_is_fitted

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from feature_engineering.preprocessing_auto import leggi_vendite, dividi, prepara
from regressori import NOMI, crea_modello
from valutazione import (leggi_csv, salva_csv, metriche, righe_oof, righe_test,
                         diagnostica_errori, grafici_regressione)
from interpretazione import (importanze, campione_permutazioni, gruppi_feature, analizza,
                             grafici_importanze, grafici_permutazione)

OUT = ROOT / 'risultati'
CACHE = OUT / '.cache_consegna'
HASH_CSV = 'a9f66b29f89d6c9a949fa29faa0c386fbd6bb5ae00e8bebe65847e22a2e68cd2'
HASH_FOLD = [
    '442ca2fcbdb1aab33245be345bf774d228467a86a4fa96959cba6b9eae304af1',
    '7b68cc5d6afbd3acd51fde2cd57475286cb54c00648c3278f5b0b9e12071b953',
    '4649483ba6dbc12022de191a6b33604b7dec56399d82ae7c48123a81feb7a8e2',
    '07206af316f33bfd541c8170cfbe64de70e7ac96350a41400519c428c9dd9b01',
    '9b9c1cffd321db9b05e8cabbcea117fa6e6633853e3dca6c55b31f1f6fefb1b4',
]


def verifica(ok, msg):
    if not ok:
        raise ValueError(msg)


def hash_file(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def leggi_npz(path):
    with np.load(path,allow_pickle=False) as z:
        return {k:z[k] for k in z.files}


def folds_vin(X, y, vin):
    folds=list(GroupKFold(n_splits=5).split(X,y,groups=vin))
    etichette=np.zeros(len(y),dtype=int)
    for i,(tr,va) in enumerate(folds,1):
        verifica(not np.any(etichette[va]) and not set(vin[tr]).intersection(vin[va]),'VIN condivisi tra fold')
        etichette[va]=i
    verifica(np.all(etichette>0),'OOF incompleto')
    return folds,etichette


# 1. Addestramento OOF. Ogni fold apprende autonomamente il preprocessing.
# Confrontiamo parametri iniziali e finali, senza ripetere le ricerche storiche.
def cross_validation(X,y,vin,mmr,folds,etichette):
    iniziali,finali=({f'{n}_{c}':np.empty(len(y)) for c in ('AY','BO') for n in NOMI} for _ in range(2))
    for i,(tr,va) in enumerate(folds,1):
        matrici,_=prepara(X[tr],X[va],mmr[tr],mmr[va])
        for c,(a,b) in matrici.items():
            for n in NOMI:
                for ottimizzato,archivio in [(False,iniziali),(True,finali)]:
                    if ottimizzato and n=='lineare':
                        archivio[f'{n}_{c}'][va]=iniziali[f'{n}_{c}'][va]
                        continue
                    modello=crea_modello(n,c,ottimizzato)
                    print(f'CV fold {i}/5 {c} {NOMI[n]} {"finale" if ottimizzato else "iniziale"}',flush=True)
                    modello.fit(a,y[tr]); archivio[f'{n}_{c}'][va]=modello.predict(b)
                    del modello
        del matrici;gc.collect()
    righe=righe_oof(iniziali,'iniziale',NOMI,y,etichette)+righe_oof(finali,'ottimizzato',NOMI,y,etichette)
    return righe,dict(y=y,mmr=mmr,fold=etichette,**finali)


# 2. Provenienza degli archivi storici: mai modificare i manifest originali.
# Si controllano gli input e i sorgenti del backup, non gli hash del nuovo codice.
def controlla_manifest(backup, cartella):
    manifest=json.loads((cartella/'manifest.json').read_text(encoding='utf-8'))
    ricetta=manifest['ricetta']
    attuali=dict(python=platform.python_version(),sistema=platform.system(),macchina=platform.machine(),
                 versioni={k:version(k) for k in ricetta['versioni']})
    for k,v in attuali.items():
        verifica(ricetta[k]==v,f'Ambiente storico incompatibile: {k}')
    percorsi={p.stem:p for d in ('analisi','feature_engineering','modelli') for p in (backup/d).glob('*.py')}
    for nome,sha in ricetta['codice'].items():
        verifica(nome in percorsi and hash_file(percorsi[nome])==sha,f'Sorgente storico diverso: {nome}')
    for nome,sha in manifest['input'].items():
        verifica(hash_file(backup/nome)==sha,f'Input storico diverso: {nome}')
    print(f'Manifest storico verificato: {cartella.name}',flush=True)


def prepara_riuso(backup,matrici,stato,train,test,y,mmr):
    base=backup/'risultati/.cache_blocco2'
    prep,modelli=base/'preparazione_test_finale',base/'checkpoint_test_finale'
    controlla_manifest(backup,prep);controlla_manifest(backup,modelli)
    with np.load(prep/'dati.npz',allow_pickle=False) as z:
        chiave=z['chiave'].item()
        for parte,idx in [('train',train),('test',test)]:
            for k,v in [('indici',idx),('y',y[idx]),('mmr',mmr[idx])]:
                np.testing.assert_array_equal(z[k+'_'+parte],v)
    with np.load(prep/'matrici.npz',allow_pickle=False) as z:
        verifica(z['chiave'].item()==chiave,'Chiave delle matrici storiche diversa')
        for c,(a,b) in matrici.items():
            for parte,m in [('train',a),('val',b)]:
                pre=f'{c}_{parte}_'
                verifica(tuple(z[pre+'shape'])==m.shape,f'Forma diversa: {pre}')
                for k in ('indices','indptr','data'):
                    v=z[pre+k]; attuale=getattr(m,k)
                    verifica(v.dtype==attuale.dtype,f'Tipo diverso: {pre}{k}')
                    np.testing.assert_array_equal(v,attuale,err_msg=f'Matrice diversa: {pre}{k}')
    # Nomi storici estratti dal CSV pubblico: non serve caricare il vecchio
    # preprocessore Joblib (che contiene classi con i vecchi nomi dei moduli).
    righe=leggi_csv(backup/'risultati/interpretazione_feature.csv')
    for c in ('AY','BO'):
        r=sorted([v for v in righe if v['modello']=='Linear Regression' and v['configurazione']==c],key=lambda v:int(v['indice']))
        verifica([v['feature'] for v in r]==stato['nomi_'+c],f'Nomi feature diversi: {c}')
    print('OK: quattro matrici CSR identiche e ordine delle feature identico.',flush=True)
    return modelli


def oof_storico(backup,y,mmr,folds,etichette):
    """Le OOF definitive vengono ricalcolate dalle previsioni, non rifittate.
    Per le configurazioni iniziali abbiamo soltanto i riepiloghi storici.
    """
    o=leggi_npz(backup/'risultati/.cache_blocco2/previsioni_oof_unificate/oof.npz')
    for k,v in [('indici',np.arange(len(y))),('y',y),('mmr',mmr),('fold',etichette)]:
        np.testing.assert_array_equal(o[k],v)
    for i,(_,va) in enumerate(folds):
        sha=hashlib.sha256(np.asarray(va,dtype='<i8').tobytes()).hexdigest()
        verifica(sha==HASH_FOLD[i],f'Indici fold {i+1} diversi')
    for c in ('AY','BO'):
        for n in NOMI:
            p=o[f'{n}_{c}']; verifica(p.shape==y.shape and np.isfinite(p).all(),f'OOF non valida: {n} {c}')
    iniziali=[]
    campi=list(metriche(y,y))
    for r in leggi_csv(backup/'risultati/risultati_confronto_regressori.csv'):
        iniziali.append(dict(fase='iniziale',modello=r['modello'].replace('Ridge Regression','Ridge'),
            configurazione=r['configurazione'],strategia='originale',n=len(y),
            **{k:float(r[k]) for k in campi},deviazione_mae=float(r['deviazione_mae'])))
    righe=iniziali+righe_oof(o,'ottimizzato',NOMI,y,etichette)
    print('OK: OOF definitive riallineate e ricalcolate; iniziali da riepiloghi storici.',flush=True)
    return righe,o


# 3. Addestramento sul training completo o caricamento dei regressori storici.
# Il test è utilizzato soltanto per misurare e interpretare, non per tuning.
def valuta_finali(matrici,stato,ytr,yte,mmrte,cartella_storica=None):
    predizioni,tempi={},{}
    coef,mdi,permutazioni,ripetizioni=[],[],[],[]
    rng_indici,ordini=campione_permutazioni(len(yte))
    riferimento=leggi_npz(cartella_storica/'previsioni_test.npz') if cartella_storica else None
    if riferimento is not None:
        np.testing.assert_array_equal(riferimento['y'],yte)
        np.testing.assert_array_equal(riferimento['mmr'],mmrte)
    # I dieci modelli vengono costruiti/caricati prima della valutazione.
    # Manteniamo il salvataggio dei modelli finali, ma senza cache di tuning.
    nuova_cache=CACHE/'modelli'
    if not cartella_storica:
        nuova_cache.mkdir(parents=True,exist_ok=True)
        joblib.dump(stato,nuova_cache/'preprocessore.joblib',compress=3)
        for c,(a,b) in matrici.items():
            for n in NOMI:
                m=crea_modello(n,c)
                print(f'FIT definitivo {c} {NOMI[n]}',flush=True)
                t=perf_counter();m.fit(a,ytr);durata=perf_counter()-t
                joblib.dump(dict(modello=m,tempo_addestramento=durata),nuova_cache/f'{n}_{c}.joblib',compress=3)
                del m;gc.collect()
    cartella=cartella_storica or nuova_cache
    for c,(a,b) in matrici.items():
        for n,nome in NOMI.items():
            checkpoint=joblib.load(cartella/f'{n}_{c}.joblib')
            m=checkpoint['modello'];check_is_fitted(m)
            ref=crea_modello(n,c)
            verifica(type(m) is type(ref) and m.get_params()==ref.get_params() and m.n_features_in_==a.shape[1],f'Modello non compatibile: {n} {c}')
            if hasattr(m,'estimators_'):
                verifica(len(m.estimators_)==m.n_estimators,'Ensemble incompleto')
            t=perf_counter();p=np.asarray(m.predict(b),dtype=float);tempo=perf_counter()-t
            key=f'{n}_{c}'
            if riferimento is not None:
                np.testing.assert_allclose(p,riferimento[key+'_originale'],rtol=1e-10,atol=1e-7,err_msg=key)
                np.testing.assert_allclose(np.maximum(1.,p),riferimento[key],rtol=1e-10,atol=1e-7,err_msg=key)
            predizioni[key+'_originale']=p;predizioni[key]=np.maximum(1.,p)
            tempi[n,c]=(checkpoint['tempo_addestramento'],tempo)
            r,s=importanze(m,stato['nomi_'+c],nome,c);coef.extend(r);mdi.extend(s)
            if n=='gb':
                r,s=analizza(m,b[rng_indici],yte[rng_indici],predizioni[key][rng_indici],
                            gruppi_feature(stato['nomi_'+c]),ordini,c)
                ripetizioni.extend(r);permutazioni.extend(s)
            print(f'{nome:20} {c}: MAE={metriche(yte,predizioni[key])["mae"]:.6f}',flush=True)
            del m,checkpoint,ref;gc.collect()
    righe=righe_test(NOMI,yte,mmrte,predizioni,tempi,{c:a.shape[1] for c,(a,b) in matrici.items()})
    return dict(y=yte,mmr=mmrte,**predizioni),righe,coef,mdi,permutazioni,ripetizioni


# 4. Confronto delle tabelle: confrontiamo chiavi e valori, non i tempi
# di esecuzione (che cambiano su ogni macchina). I CSV originali restano intatti.
def confronta_tabella(nome,righe,chiavi):
    ref=leggi_csv(OUT/nome)
    indicizza=lambda rs:{tuple(str(r[k]) for k in chiavi):r for r in rs}
    a,b=indicizza(righe),indicizza(ref)
    verifica(len(a)==len(righe)==len(b)==len(ref) and set(a)==set(b),f'Righe diverse: {nome}')
    for k,r in a.items():
        for campo,v in r.items():
            if campo in chiavi or campo in ('tempo_addestramento','tempo_previsione'):
                continue
            if campo not in b[k]:
                raise ValueError(f'Colonna assente: {nome} {campo}')
            old=b[k][campo]
            try:
                ok=np.isclose(float(v),float(old),rtol=1e-9,atol=1e-6)
            except (TypeError,ValueError):
                ok=str(v)==str(old)
            verifica(ok,f'{nome}: {k} {campo}: {v} != {old}')
    print(f'OK: {nome}, {len(righe)} righe coerenti',flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    gruppo=parser.add_mutually_exclusive_group(required=True)
    gruppo.add_argument('--riusa-storico',type=Path,metavar='BACKUP',help='Verifica senza nuovi fit dei regressori')
    gruppo.add_argument('--riproduci',action='store_true',help='Ricalcola CV e fit finali da zero')
    gruppo.add_argument('--solo-grafici',action='store_true',help='Rigenera le 9 figure dai CSV esistenti, senza nuovi fit')
    args=parser.parse_args()
    inizio=perf_counter(); OUT.mkdir(exist_ok=True)
    if args.solo_grafici:
        grafici_regressione(OUT)
        grafici_importanze(leggi_csv(OUT/'interpretazione_coefficienti.csv'), leggi_csv(OUT/'interpretazione_blocchi.csv'), OUT)
        grafici_permutazione(leggi_csv(OUT/'permutazione_importanza.csv'), OUT)
        print('OK: 9 grafici rigenerati dai CSV; 0 fit, nessuna tabella modificata.')
        return
    dati=ROOT/'dati/vendite_filtrate.csv'
    if args.riusa_storico:
        verifica(hash_file(dati)==HASH_CSV,'Il CSV locale non coincide con quello storico')
    X,y,vin,mmr=leggi_vendite(dati)
    train,test=dividi(vin)
    verifica((len(y),len(train),len(test))==(558799,447030,111769),'Dataset/split diverso dal progetto')
    print(f'Training {len(train)}, test {len(test)}, VIN condivisi: 0',flush=True)
    Xtr,ytr,vintr,mmrtr=X[train],y[train],vin[train],mmr[train]
    folds,etichette=folds_vin(Xtr,ytr,vintr)
    matrici,stato=prepara(Xtr,X[test],mmrtr,mmr[test])
    verifica(len(stato['nomi_AY'])==3713 and len(stato['nomi_BO'])==3714,'Dimensionalità finale inattesa')
    cartella_storica=None
    if args.riusa_storico:
        backup=args.riusa_storico.resolve()
        verifica(backup!=ROOT,'Il backup deve essere esterno alla versione di consegna')
        cartella_storica=prepara_riuso(backup,matrici,stato,train,test,y,mmr)
        righe_cv,oof=oof_storico(backup,ytr,mmrtr,folds,etichette)
        with np.load(cartella_storica/'previsioni_test.npz',allow_pickle=False) as z:
            np.testing.assert_array_equal(z['indici'],test)
    else:
        righe_cv,oof=cross_validation(Xtr,ytr,vintr,mmrtr,folds,etichette)
    # Il MMR diretto è un benchmark, non un modello addestrato.
    sd=np.std([np.mean(np.abs(ytr[etichette==f]-mmrtr[etichette==f])) for f in range(1,6)])
    righe_cv.append(dict(fase='benchmark',modello='MMR diretto',configurazione='BO',strategia='originale',
                        n=len(ytr),**metriche(ytr,mmrtr),deviazione_mae=float(sd)))
    del X,Xtr,vin,vintr;gc.collect()
    t,righe,coef,mdi,perm,rip=valuta_finali(matrici,stato,ytr,y[test],mmr[test],cartella_storica)
    fasce,code=diagnostica_errori(oof,t)
    tabelle=[('regressione_oof.csv',righe_cv,('fase','modello','configurazione','strategia')),
             ('risultati_test_finale.csv',righe,('modello','configurazione','strategia')),
             ('fasce_oof_test.csv',fasce,('modello','configurazione','insieme','fascia')),
             ('code_errori_oof_test.csv',code,('modello','configurazione','insieme')),
             ('interpretazione_coefficienti.csv',coef,('modello','configurazione','feature')),
             ('interpretazione_blocchi.csv',mdi,('modello','configurazione','blocco')),
             ('permutazione_importanza.csv',perm,('configurazione','gruppo')),
             ('permutazione_ripetizioni.csv',rip,('configurazione','gruppo','ripetizione'))]
    if args.riusa_storico:
        for nome,rs,chiavi in tabelle:confronta_tabella(nome,rs,chiavi)
        CACHE.mkdir(parents=True,exist_ok=True)
        (CACHE/'verifica_regressione.json').write_text(json.dumps(dict(esito='OK',nuovi_fit=0,
            hash_csv=hash_file(dati),matrici_identiche=4,modelli_verificati=10,previsioni_oof_verificate=10,
            tabelle=[nome for nome,_,_ in tabelle],tempo_secondi=perf_counter()-inizio),indent=2),encoding='utf-8')
        print('VERIFICA REGRESSIONE RIUSCITA: 0 nuovi fit, risultati storici invariati.',flush=True)
    else:
        for nome,rs,_ in tabelle:salva_csv(OUT/nome,rs)
        grafici_regressione(OUT);grafici_importanze(coef,mdi,OUT);grafici_permutazione(perm,OUT)
        np.savez_compressed(CACHE/'previsioni_test.npz',indici=test,**t)
        np.savez_compressed(CACHE/'previsioni_oof.npz',**oof)
        print('RIPRODUZIONE COMPLETATA: 8 CSV e 9 grafici della regressione.',flush=True)
    print(f'Tempo effettivo: {perf_counter()-inizio:.2f} s',flush=True)


if __name__=='__main__':
    main()

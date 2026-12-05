"""Ricostruzione OOF: conserva gli originali, riaddestra soltanto Linear Regression."""
from pathlib import Path
import hashlib
import csv
import os
import tempfile
import numpy as np
from preprocessing import carica_training, prepara_fold_dati, CARTELLA_PROGETTO
from fold_vin import fold_vin
from metriche import calcola_metriche
from confronto_regressori import crea_modelli

BASE = CARTELLA_PROGETTO / 'risultati'
N = 447030
HASH_Y = '3dbe1a5bf40f2aed67fb42e5fec7959c88ac03c5f4de5fd45a7b8682e3e54488'
HASH_FOLD = [
    '442ca2fcbdb1aab33245be345bf774d228467a86a4fa96959cba6b9eae304af1',
    '7b68cc5d6afbd3acd51fde2cd57475286cb54c00648c3278f5b0b9e12071b953',
    '4649483ba6dbc12022de191a6b33604b7dec56399d82ae7c48123a81feb7a8e2',
    '07206af316f33bfd541c8170cfbe64de70e7ac96350a41400519c428c9dd9b01',
    '9b9c1cffd321db9b05e8cabbcea117fa6e6633853e3dca6c55b31f1f6fefb1b4',
]
FONTI = {
    'ridge_AY': ('checkpoint_ridge/AY_alpha_0.01_fold_{}.npz', 'indici_val', 1891.391744, 3036.537671, 0.902756, 11169),
    'ridge_BO': ('checkpoint_ridge/BO_alpha_100_fold_{}.npz', 'indici_val', 962.365931, 1526.769575, 0.975416, 1575),
    'albero_AY': ('checkpoint_foglie_albero/AY_B_fold_{}.npz', 'indici_val', 1679.739038, 2912.877153, 0.910515, 0),
    'albero_BO': ('checkpoint_foglie_albero/BO_D_fold_{}.npz', 'indici_val', 975.204772, 1558.659733, 0.974378, 0),
    'forest_AY': ('checkpoint_validazione_random_forest/AY_fold_{}.npz', 'indici', 1450.976695, 2550.535566, 0.931393, 0),
    'forest_BO': ('checkpoint_validazione_random_forest/BO_fold_{}.npz', 'indici', 932.047079, 1519.971797, 0.975634, 0),
}

def verifica(condizione, messaggio):
    if not condizione:
        raise ValueError(messaggio)


def sha(a):
    return hashlib.sha256(a.tobytes()).hexdigest()


def controlla_pred(p, n):
    verifica(p.shape == (n,) and p.dtype == np.float64 and np.isfinite(p).all(), 'Previsioni non valide')


def confronta(y, p, riferimento, nome, toll=1e-6):
    # Confronto con le metriche storiche, non con i tempi di esecuzione.
    m = calcola_metriche(y, p)
    for k in ('mae', 'rmse', 'r2', 'negative'):
        verifica(abs(m[k]-float(riferimento[k])) <= (0 if k == 'negative' else toll), f'{nome}: {k} differente: {m[k]} vs {riferimento[k]}')
    return m


def salva_atomico(path, arrays):
    # File temporaneo unico nella stessa cartella; nessun checkpoint storico toccato.
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix='.npz')
    try:
        with os.fdopen(fd, 'wb') as f:
            np.savez_compressed(f, **arrays)
            f.flush()
            os.fsync(f.fileno())
        with np.load(tmp, allow_pickle=False) as z:
            for k, a in arrays.items():
                verifica(np.array_equal(z[k], a), f'Errore rilettura {k}')
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def main():
    # 1. Ricarica il training e verifica il protocollo storico.
    dati = carica_training(includi_mmr=True)
    y = dati['y']
    verifica(y.shape == (N,) and y.dtype == np.float64 and sha(y) == HASH_Y, 'Training non conforme')
    folds = list(fold_vin(dati['X'], y, dati['vin']))
    verifica(len(folds)==5, 'Numero fold errato')
    etichette = np.zeros(N, dtype=np.int64)
    for f, (tr, va) in enumerate(folds, 1):
        verifica(sha(va)==HASH_FOLD[f-1] and len(tr)==357624 and len(va)==89406, f'Fold {f} non conforme')
        verifica(not np.any(etichette[va]) and not set(dati['vin'][tr]).intersection(dati['vin'][va]), 'Sovrapposizione fold/VIN')
        etichette[va]=f
    verifica(np.all(etichette>0), 'Copertura incompleta')
    archivio = {'indici':np.arange(N), 'y':y, 'fold':etichette, 'mmr':dati['mmr']}
    # 2. Recupera le previsioni dei tre modelli salvati per fold.
    for nome, (path,key,mae,rmse,r2,neg) in FONTI.items():
        p = np.full(N,np.nan)
        for f, (_,va) in enumerate(folds,1):
            with np.load(BASE/path.format(f),allow_pickle=False) as z:
                verifica(np.array_equal(z[key],va) and z[key].dtype==np.int64, f'Indici errati {nome} {f}')
                pred=z['previsioni']
                controlla_pred(pred,len(va))
                p[va]=pred
        controlla_pred(p,N)
        confronta(y,p,dict(mae=mae,rmse=rmse,r2=r2,negative=neg),nome)
        archivio[nome]=p
        print('OK recupero',nome,flush=True)
    # 3. Recupera il Gradient Boosting completo e confronta con il CSV finale.
    with (BASE/'risultati_validazione_gradient_boosting.csv').open(encoding='utf-8-sig',newline='') as f:
        gb={r['configurazione']:r for r in csv.DictReader(f)}
    with np.load(BASE/'.cache_blocco2/checkpoint_validazione_gradient_boosting/oof.npz',allow_pickle=False) as z:
        verifica(np.array_equal(z['indici'],archivio['indici']) and sha(z['y'])==HASH_Y,'OOF GB non conforme')
        for c in ('AY','BO'):
            p=z[c]; controlla_pred(p,N)
            confronta(y,p,gb[c],'GB '+c)
            archivio['gb_'+c]=p
            print('OK recupero GB',c,flush=True)
    # 4. Ricostruisce solo Linear Regression, con lo stesso costruttore storico.
    with (BASE/'fold_regressione_riferimento.csv').open(encoding='utf-8-sig',newline='') as f:
        rif={(r['configurazione'],int(r['fold'])):r for r in csv.DictReader(f)}
    with (BASE/'risultati_regressione_riferimento.csv').open(encoding='utf-8-sig',newline='') as f:
        glob={r['configurazione']:r for r in csv.DictReader(f)}
    for c in ('AY','BO'):
        archivio['lineare_'+c]=np.full(N,np.nan)
    for f,(tr,va) in enumerate(folds,1):
        matrici=prepara_fold_dati(dati,tr,va)
        for c in ('AY','BO'):
            mat=matrici[c]
            verifica(mat['train'].shape[1]==int(rif[c,f]['numero_feature']), 'Numero feature diverso')
            mod=crea_modelli()['Linear Regression']
            print(f'FIT Linear Regression {c} fold {f}',flush=True)
            mod.fit(mat['train'],y[tr])
            p=mod.predict(mat['val'])
            controlla_pred(p,len(va))
            # Tolleranza di un centesimo di dollaro per MAE/RMSE; conteggio esatto.
            confronta(y[va],p,rif[c,f],f'Lineare {c} fold {f}',toll=0.01)
            verifica(abs(calcola_metriche(y[va],p)['r2']-float(rif[c,f]['r2']))<=1e-6,'R2 fold diverso')
            archivio['lineare_'+c][va]=p
        del matrici
    for c in ('AY','BO'):
        p=archivio['lineare_'+c]; controlla_pred(p,N)
        confronta(y,p,glob[c],'Lineare '+c,toll=0.01)
        verifica(abs(calcola_metriche(y,p)['r2']-float(glob[c]['r2']))<=1e-6,'R2 globale diverso')
    # 5. Salva solo dopo tutti i controlli; nessun clipping in questa fase.
    for nome,p in archivio.items():
        if nome not in ('indici','y','fold','mmr'):
            m=calcola_metriche(y,p)
            print(f"{nome:15} MAE={m['mae']:.6f} RMSE={m['rmse']:.6f} R2={m['r2']:.6f} negative={m['negative']}")
    out=BASE/'.cache_blocco2/previsioni_oof_unificate/oof.npz'
    verifica(not out.exists(),f'Archivio gia presente: {out}. Nessuna sovrascrittura.')
    salva_atomico(out,archivio)
    print('OK: 4470300 previsioni salvate e rilette:',out)

if __name__=='__main__':
    main()

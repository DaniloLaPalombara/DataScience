"""2.5.4 - Permutation importance raggruppata dei Gradient Boosting finali.
Nessun fit, nessun tuning, checkpoint in sola lettura.
"""
import gc
import joblib
import numpy as np
from scipy.sparse import hstack
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

N_CAMPIONE = 10000
RIPETIZIONI = 5
SEED = 42


# 1. Blocchi coerenti: le variabili numeriche derivate e la gerarchia
# marca/modello/allestimento si spostano insieme, conservando le dipendenze interne.
def gruppi_feature(nomi):
    from interpretazione_importanze import blocchi_feature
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
def grafici(sintesi, destinazione):
    for c in ('AY','BO'):
        r = sorted([v for v in sintesi if v['configurazione']==c], key=lambda v:v['delta_mae_medio'])
        fig, ax = plt.subplots(figsize=(10,5))
        ax.barh([v['gruppo'] for v in r], [v['delta_mae_medio'] for v in r],
                xerr=[v['delta_mae_std'] for v in r], capsize=4)
        ax.axvline(0,color='black',linewidth=.8)
        ax.set_xlabel('Incremento medio del MAE (USD); barre: deviazione standard')
        ax.set_title(f'Gradient Boosting {c} - Permutation importance raggruppata')
        fig.tight_layout(); fig.savefig(destinazione/f'permutazione_importanza_{c}.png',dpi=150); plt.close(fig)


# 5. Riuso delle verifiche e dei checkpoint definitivi; nessuna scrittura
# negli archivi dei modelli. Campione casuale comune, senza selezione per errore.
def main():
    import archivio
    from valutazione_test_finale import (PREP, DEST, RISULTATI, NOMI, carica_preparazione,
                                        crea_modello, controlla_modello)
    dati, matrici, riferimenti = carica_preparazione()
    parametri = {f'{n}_{c}':crea_modello(n,c).get_params() for c in ('AY','BO') for n in NOMI}
    if not (DEST/'manifest.json').is_file():
        raise ValueError('Manifest finale assente')
    archivio.verifica_manifest(DEST,'valutazione_test_finale.py',riferimenti,dict(modelli=parametri,clipping=1.0))
    stato = joblib.load(PREP/'preprocessore.joblib')
    rng = np.random.default_rng(SEED)
    indici = np.sort(rng.choice(len(dati['y_test']),N_CAMPIONE,replace=False))
    ordini = [rng.permutation(len(indici)) for _ in range(RIPETIZIONI)]
    y = dati['y_test'][indici]
    righe, sintesi = [], []
    with np.load(DEST/'previsioni_test.npz',allow_pickle=False) as z:
        for k in ('y','mmr','indici'):
            np.testing.assert_array_equal(z[k], dati[k+'_test'])
        for c in ('AY','BO'):
            checkpoint=joblib.load(DEST/f'gb_{c}.joblib')
            modello=controlla_modello(checkpoint,crea_modello('gb',c),matrici[c]['train'],f'gb_{c}')
            X=matrici[c]['val'][indici]
            gruppi=gruppi_feature(stato['nomi_'+c])
            r,s=analizza(modello,X,y,z[f'gb_{c}'][indici],gruppi,ordini,c)
            righe.extend(r); sintesi.extend(s)
            del modello,checkpoint,X; gc.collect()
    if len(righe)!=45 or len(sintesi)!=9:
        raise ValueError('Numero di risultati inatteso')
    archivio.salva_csv(RISULTATI/'permutazione_ripetizioni.csv',righe)
    archivio.salva_csv(RISULTATI/'permutazione_importanza.csv',sintesi)
    grafici(sintesi,RISULTATI)
    print('OK: 45 permutazioni, 9 gruppi-configurazione, 2 CSV, 2 grafici; nessun fit.')


if __name__=='__main__':
    main()

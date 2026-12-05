"""2.4.a-b: prepara training e test, senza addestrare regressori.
Non altera i moduli e i checkpoint storici. Eseguire dal progetto originale.
"""
import csv
import hashlib
from pathlib import Path
from time import perf_counter

import joblib
import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.preprocessing import StandardScaler

# 1. Riutilizzo delle trasformazioni e delle verifiche storiche.
import preprocessing as pp
import archivio
import cache_fold
from lettura_training import (numero_o_nan, converti_condition, estrai_anno_vendita,
    normalizza_categoria, COLONNE_CATEGORICHE, costruisci_categorie_composte,
    prepara_matrice, seleziona_training)
from codifica_categoriche import crea_preprocessore
from riduzione_multicollinearita_numerica import (recupera_numeriche_originali,
    trasforma_numeriche, INDICE_ETA, INDICE_CONDIZIONE, NOMI)
from riduzione_multicollinearita_categorica import (identifica_blocchi,
    analizza_blocchi, seleziona_colonne)
from recupera_previsioni_oof import HASH_Y

ROOT = pp.CARTELLA_PROGETTO
DEST = ROOT / 'risultati/.cache_blocco2/preparazione_test_finale'
CSV = ROOT / 'dati/vendite_filtrate.csv'
HASH_CSV = 'a9f66b29f89d6c9a949fa29faa0c386fbd6bb5ae00e8bebe65847e22a2e68cd2'
HASH_INDICI = '8e29c3b75e4a34a1cadf962faade78b8508fd17cefb0fb9d360d96be4b77fd07'


def verifica(ok, msg):
    if not ok:
        raise ValueError(msg)


# 2. Adattatore della lettura storica: una sola scansione del CSV, senza
# cambiare lettura_training.py (i suoi hash sono presenti nei vecchi manifest).
def leggi_insiemi(percorso):
    numeriche, prezzi, vin, mmr = [], [], [], []
    categorie = {nome: [] for nome in COLONNE_CATEGORICHE}
    impronta = hashlib.sha256()
    def righe_testo(file):
        for numero, raw in enumerate(file):
            impronta.update(raw)
            yield raw.decode('utf-8-sig' if numero == 0 else 'utf-8')
    with percorso.open('rb') as file:
        for r in csv.DictReader(righe_testo(file)):
            numeriche.append((numero_o_nan(r['year']), numero_o_nan(r['odometer']),
                              converti_condition(r['condition']), estrai_anno_vendita(r['saledate'])))
            prezzi.append(numero_o_nan(r['sellingprice']))
            vin.append(r['vin'].strip().upper())
            for nome in categorie:
                categorie[nome].append(normalizza_categoria(r[nome]))
            mmr.append(numero_o_nan(r['mmr']))
    verifica(impronta.hexdigest() == HASH_CSV, 'CSV diverso dal riferimento storico')
    y = np.asarray(prezzi, dtype=float)
    gruppi = np.asarray(vin, dtype=str)
    mmr = np.asarray(mmr, dtype=float)
    indici = np.arange(len(y), dtype=np.int64)
    tr, ytr, vintr = seleziona_training(indici, y, gruppi)
    va = np.setdiff1d(indici, tr, assume_unique=True)
    verifica(len(y)==558799 and len(tr)==447030 and len(va)==111769, 'Dimensioni split errate')
    verifica(cache_fold.impronta(tr)==HASH_INDICI, 'Indici training diversi da quelli storici')
    verifica(hashlib.sha256(ytr.tobytes()).hexdigest()==HASH_Y, 'Prezzi training diversi')
    verifica(not set(vintr).intersection(gruppi[va]), 'VIN condivisi')
    verifica(np.all(np.isfinite(y) & (y>=1)), 'Prezzi non validi')
    verifica(np.all(np.isfinite(mmr[tr]) & (mmr[tr]>0)), 'MMR training non valido')
    validi = np.isfinite(mmr[va]) & (mmr[va]>0)
    print(f'MMR test validi: {validi.sum()}/{len(va)}', flush=True)
    verifica(validi.all(), 'MMR test non validi: interrompere, non eliminare righe o imputare arbitrariamente')
    numeriche = np.asarray(numeriche, dtype=float)
    categorie = {k:np.asarray(v,dtype=object) for k,v in categorie.items()}
    def insieme(idx):
        X = prepara_matrice(numeriche[idx], costruisci_categorie_composte({k:v[idx] for k,v in categorie.items()}))
        verifica(X.shape==(len(idx),12), 'Matrice grezza non conforme')
        return dict(X=X, y=y[idx], vin=gruppi[idx], mmr=mmr[idx], indici_originali=idx)
    return insieme(tr), insieme(va)


# 3. Orchestrazione delle medesime funzioni storiche, conservando lo stato
# appreso. Non imponiamo il numero di categorie dei fold al training completo.
def prepara_ay_con_stato(Xtr, Xte):
    inizio = perf_counter()
    p = crea_preprocessore('V', pp.SOGLIA)
    a = p.fit_transform(Xtr)
    b = p.transform(Xte)
    n = pp.NUMERO_NUMERICHE
    na = recupera_numeriche_originali(a,p)
    nb = recupera_numeriche_originali(b,p)
    eta = na[:,INDICE_ETA].mean()
    cond = na[:,INDICE_CONDIZIONE].mean()
    scaler = StandardScaler()
    na = csr_matrix(scaler.fit_transform(trasforma_numeriche(na, pp.STRATEGIA_NUMERICA, eta, cond)))
    nb = csr_matrix(scaler.transform(trasforma_numeriche(nb, pp.STRATEGIA_NUMERICA, eta, cond)))
    ca, cb = a[:,n:].tocsc(), b[:,n:].tocsc()
    blocchi = identifica_blocchi(p,ca)
    info = analizza_blocchi(ca,blocchi)
    ab, riduzione = seleziona_colonne(pp.STRATEGIA_CATEGORICA,blocchi,info)
    ab = np.asarray(ab,dtype=int)
    per_blocco = {k:ab[(ab>=v['inizio']) & (ab<v['fine'])] for k,v in blocchi.items()}
    ni, ci = pp.seleziona_caratteristiche(ab,per_blocco,pp.STRATEGIE['AY'])
    verifica(np.array_equal(ni,np.arange(n)), 'Feature numeriche AY diverse')
    verifica(not np.intersect1d(ci,per_blocco['transmission']).size, 'Trasmissione presente in AY')
    ma = pp.costruisci_matrice(na,ca,ni,ci)
    mb = pp.costruisci_matrice(nb,cb,ni,ci)
    pp.verifica_matrici(ma,mb,len(Xtr),len(Xte))
    nomi_cat = [f'{k}={cat}' for k,v in blocchi.items() for cat in v['categorie']]
    nomi = [NOMI[i] for i in ni]+[nomi_cat[i] for i in ci]
    verifica(len(nomi)==ma.shape[1], 'Nomi feature non allineati')
    stato = dict(preprocessore=p, scaler_numerico=scaler, media_eta=eta,
                 media_condizione=cond, indici_numerici=ni, indici_categorici=ci,
                 nomi_AY=nomi, riduzione_AB=riduzione)
    return dict(train=ma,val=mb,numero_feature=ma.shape[1],tempo_preprocessing=perf_counter()-inizio), stato


# 4. Trasforma nuove matrici grezze con lo stato già appreso; nessun fit.
def trasforma_ay(X, stato):
    p = stato['preprocessore']
    m = p.transform(X)
    num = recupera_numeriche_originali(m,p)
    num = stato['scaler_numerico'].transform(trasforma_numeriche(num,pp.STRATEGIA_NUMERICA,
            stato['media_eta'],stato['media_condizione']))
    return pp.costruisci_matrice(csr_matrix(num),m[:,pp.NUMERO_NUMERICHE:].tocsc(),
                                stato['indici_numerici'],stato['indici_categorici'])


def verifica_matrice(a,b,nome):
    verifica(a.shape==b.shape and a.dtype==b.dtype, f'{nome}: forma/tipo diverso')
    verifica(np.array_equal(a.indptr,b.indptr) and np.array_equal(a.indices,b.indices), f'{nome}: struttura CSR diversa')
    verifica(np.array_equal(a.data,b.data), f'{nome}: valori diversi')


# 5. Verifica e salvataggio atomico dello stato e delle matrici.
def main():
    inizio = perf_counter()
    with archivio.scrittore_unico(DEST):
        archivio.verifica_manifest(DEST,__file__,[],dict(schema_preparazione=1, soglia=pp.SOGLIA,
              numerica=pp.STRATEGIA_NUMERICA,categorica=pp.STRATEGIA_CATEGORICA,configurazioni=['AY','BO']))
        tr,te = leggi_insiemi(CSV)
        ay,stato = prepara_ay_con_stato(tr['X'],te['X'])
        # Audit una tantum: confronto esatto con il percorso storico sullo stesso split.
        # Il vecchio controllo sul numero di colonne eliminate era specifico dei fold.
        try:
            riferimento = pp.prepara_ay(tr['X'],te['X'])
        except AssertionError as exc:
            print('Preprocessing storico: assertion fallita sul training completo; arresto per verifica.',flush=True)
            raise exc
        for parte in ('train','val'):
            verifica_matrice(ay[parte],riferimento[parte],f'AY {parte} storico')
        del riferimento
        print('OK: matrici AY identiche al percorso storico',flush=True)
        bo = pp.prepara_bo(ay,tr['mmr'],te['mmr'])
        stato['scaler_mmr'] = bo['scaler_mmr']
        stato['nomi_BO'] = stato['nomi_AY']+['mmr']
        # Verifica che lo stato conservato riproduca la trasformazione del test.
        verifica_matrice(ay['val'],trasforma_ay(te['X'],stato),'AY test trasformato')
        mmr_scalato = stato['scaler_mmr'].transform(te['mmr'].reshape(-1,1))
        ricostruita = hstack([ay['val'],csr_matrix(mmr_scalato)],format='csr')
        ricostruita.eliminate_zeros()
        verifica_matrice(bo['val'],ricostruita,'BO test trasformato')
        # File separati dal vecchio sistema OOF; non salvare VIN nel riepilogo pubblico.
        key = hashlib.sha256((HASH_CSV+HASH_INDICI+'test_finale_v1').encode()).hexdigest()
        cache_fold.scrivi(DEST/'matrici.npz',key,{'AY':ay,'BO':bo})
        archivio.salva_npz(DEST/'dati.npz',y_train=tr['y'],y_test=te['y'],
            mmr_train=tr['mmr'],mmr_test=te['mmr'],indici_train=tr['indici_originali'],
            indici_test=te['indici_originali'],chiave=key)
        with archivio.temporaneo(DEST/'preprocessore.joblib') as tmp:
            joblib.dump(stato,tmp,compress=3)
            letto=joblib.load(tmp)  # Solo un file locale appena prodotto.
            verifica_matrice(ay['val'],trasforma_ay(te['X'],letto),'AY dopo rilettura stato')
        rilette = cache_fold.leggi(DEST/'matrici.npz',key,len(tr['y']),len(te['y']),True)
        for c,m in [('AY',ay),('BO',bo)]:
            for parte in ('train','val'):
                verifica_matrice(m[parte],rilette[c][parte],f'{c} {parte} dopo rilettura')
                s=pp.statistiche_matrice(m[parte])
                print(f'{c} {parte}: {m[parte].shape}, CSR {s["memoria_sparse_mib"]:.2f} MiB')
        with np.load(DEST/'dati.npz',allow_pickle=False) as z:
            for parte,d in [('train',tr),('test',te)]:
                for k,orig in [('y',d['y']),('mmr',d['mmr']),('indici',d['indici_originali'])]:
                    verifica(np.array_equal(z[k+'_'+parte],orig), 'Dati salvati diversi')
        print('OK: preparazione finale salvata e verificata:',DEST)
        print(f'Tempo preparazione e audit: {perf_counter()-inizio:.2f} s')
        print('Nessun regressore addestrato, nessuna metrica sul test calcolata.')


if __name__ == '__main__':
    main()

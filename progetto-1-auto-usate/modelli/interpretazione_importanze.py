"""2.5.1-3: coefficienti e importanze native dei dieci regressori definitivi.
Solo lettura degli artefatti locali; nessun fit e nessun tuning sul test.
"""
import gc
import json
from pathlib import Path

import joblib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


# 1. Associa ogni colonna al blocco originale, senza separare le categorie
# composte (che possono contenere segni di punteggiatura).
BLOCCHI_CAT = ('make', 'marca_modello', 'body', 'state', 'marca_modello_trim')


def blocchi_feature(nomi):
    if len(nomi) != len(set(nomi)):
        raise ValueError('Nomi feature duplicati')
    blocchi = []
    for i, nome in enumerate(nomi):
        if i < 8:
            blocchi.append('numeriche')
        elif nome == 'mmr':
            blocchi.append('mmr')
        elif nome.split('=', 1)[0] in BLOCCHI_CAT and '=' in nome:
            blocchi.append(nome.split('=', 1)[0])
        else:
            raise ValueError(f'Feature non riconosciuta: {nome}')
    return blocchi


# 2. Coefficienti con segno e importanze MDI (riduzione di impurita).
# La quota L1 dei coefficienti e' descrittiva, non una quota di varianza
# spiegata; non confrontarla numericamente con MDI o tra scale differenti.
def estrai(modello, nomi, nome, configurazione):
    gruppi = blocchi_feature(nomi)
    lineare = hasattr(modello, 'coef_')
    metodo = 'coefficiente' if lineare else 'MDI'
    valori = np.asarray(modello.coef_ if lineare else modello.feature_importances_, dtype=float)
    if valori.shape != (len(nomi),) or not np.isfinite(valori).all():
        raise ValueError('Vettore importanze non valido')
    if not lineare and ((valori < 0).any() or not np.isclose(valori.sum(), 1)):
        raise ValueError('Importanze MDI non valide')
    assoluti = np.abs(valori)
    totale = assoluti.sum()
    if totale <= 0:
        raise ValueError('Importanze tutte nulle')
    quote = assoluti / totale * 100
    ordine = np.argsort(-assoluti, kind='stable')
    ranghi = np.empty(len(nomi), dtype=int)
    ranghi[ordine] = np.arange(1, len(nomi)+1)
    base = dict(modello=nome, configurazione=configurazione, metodo=metodo)
    righe = [dict(**base, indice=i, feature=f, blocco=g, valore=float(v),
                  valore_assoluto=float(a), quota_percentuale=float(q), rango=int(r))
             for i, (f,g,v,a,q,r) in enumerate(zip(nomi,gruppi,valori,assoluti,quote,ranghi))]
    aggregati = []
    for g in dict.fromkeys(gruppi):
        mask = np.array([b == g for b in gruppi])
        aggregati.append(dict(**base, blocco=g, numero_feature=int(mask.sum()),
                              somma_assoluta=float(assoluti[mask].sum()),
                              quota_percentuale=float(quote[mask].sum())))
    np.testing.assert_allclose(sum(r['quota_percentuale'] for r in aggregati), 100)
    return righe, aggregati


# 3. Grafici separati per metodo: coefficienti firmati delle variabili
# numeriche e quote dei blocchi. Le dummy non sono confrontabili con una
# variazione di una deviazione standard di una feature numerica.
def grafici(righe, aggregati, destinazione):
    for c in ('AY','BO'):
        for metodo, suffisso in [('coefficiente','coefficienti'),('MDI','mdi')]:
            selezione = [r for r in aggregati if r['configurazione']==c and r['metodo']==metodo]
            modelli = list(dict.fromkeys(r['modello'] for r in selezione))
            gruppi = list(dict.fromkeys(r['blocco'] for r in selezione))
            fig, ax = plt.subplots(figsize=(11,6))
            x = np.arange(len(gruppi)); w = .8 / len(modelli)
            for i,m in enumerate(modelli):
                d = {r['blocco']:r['quota_percentuale'] for r in selezione if r['modello']==m}
                ax.bar(x+(i-(len(modelli)-1)/2)*w, [d[g] for g in gruppi], w, label=m)
            ax.set_xticks(x,gruppi,rotation=25,ha='right')
            ax.set_ylabel('Quota della somma assoluta dei coefficienti (%)' if metodo=='coefficiente' else 'Importanza MDI aggregata (%)')
            ax.set_title(f'{c} - Importanze per blocco ({suffisso})')
            ax.legend(); fig.tight_layout()
            fig.savefig(destinazione/f'interpretazione_blocchi_{suffisso}_{c}.png',dpi=150); plt.close(fig)
        lin = [r for r in righe if r['configurazione']==c and r['metodo']=='coefficiente' and r['blocco'] in ('numeriche','mmr')]
        nomi = list(dict.fromkeys(r['feature'] for r in lin))
        modelli = list(dict.fromkeys(r['modello'] for r in lin))
        fig, ax = plt.subplots(figsize=(11,6)); x=np.arange(len(nomi)); w=.8/len(modelli)
        for i,m in enumerate(modelli):
            d={r['feature']:r['valore'] for r in lin if r['modello']==m}
            ax.bar(x+(i-(len(modelli)-1)/2)*w,[d[f] for f in nomi],w,label=m)
        ax.axhline(0,color='black',linewidth=.8); ax.set_xticks(x,nomi,rotation=35,ha='right')
        ax.set_ylabel('Coefficiente (USD per unita trasformata)'); ax.set_title(f'{c} - Coefficienti delle feature numeriche')
        ax.legend(); fig.tight_layout(); fig.savefig(destinazione/f'interpretazione_numeriche_{c}.png',dpi=150); plt.close(fig)


# 4. Controlla la provenienza e recupera un modello alla volta per
# limitare il consumo di RAM. Nessun caricamento delle matrici necessario.
def main():
    import archivio
    from valutazione_test_finale import PREP, DEST, RISULTATI, NOMI, crea_modello
    from sklearn.utils.validation import check_is_fitted
    for cartella in (PREP,DEST):
        manifest = json.loads((cartella/'manifest.json').read_text(encoding='utf-8'))
        if archivio.ricetta(list(manifest['ricetta']['codice'])) != manifest['ricetta']:
            raise ValueError(f'Ricetta incompatibile: {cartella}')
        for percorso, hash_atteso in manifest['input'].items():
            if archivio.hash_file(archivio.ROOT/percorso) != hash_atteso:
                raise ValueError(f'Input modificato: {percorso}')
    stato = joblib.load(PREP/'preprocessore.joblib')
    nomi_ay, nomi_bo = list(stato['nomi_AY']), list(stato['nomi_BO'])
    if len(nomi_ay)!=3713 or nomi_bo!=nomi_ay+['mmr']:
        raise ValueError('Feature non allineate')
    del stato
    righe, aggregati = [], []
    for c, nomi in [('AY',nomi_ay),('BO',nomi_bo)]:
        for n,nome in NOMI.items():
            checkpoint=joblib.load(DEST/f'{n}_{c}.joblib')
            m=checkpoint['modello']; check_is_fitted(m)
            riferimento=crea_modello(n,c)
            if type(m) is not type(riferimento) or m.get_params()!=riferimento.get_params() or m.n_features_in_!=len(nomi):
                raise ValueError(f'Modello incompatibile: {n}_{c}')
            if hasattr(m,'estimators_') and len(m.estimators_)!=m.n_estimators:
                raise ValueError('Ensemble incompleto')
            r,a=estrai(m,nomi,nome,c); righe.extend(r); aggregati.extend(a)
            print(f'{nome:20s} {c}: {len(r)} feature; blocchi: '+', '.join(f'{v["blocco"]}={v["quota_percentuale"]:.2f}%' for v in a),flush=True)
            del m,checkpoint,riferimento; gc.collect()
    if len(righe)!=37135 or len(aggregati)!=65:
        raise ValueError('Numero righe inatteso')
    archivio.salva_csv(RISULTATI/'interpretazione_feature.csv',righe)
    archivio.salva_csv(RISULTATI/'interpretazione_blocchi.csv',aggregati)
    grafici(righe,aggregati,RISULTATI)
    print('OK: 37135 feature-modello, 65 blocchi-modello, 2 CSV, 6 grafici; nessun fit.')


if __name__=='__main__':
    main()

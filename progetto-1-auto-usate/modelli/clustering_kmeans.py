"""Clustering delle auto usate: preprocessing, PCA e scelta di k."""
import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
NOMI = ('eta', 'odometer', 'condition_score')


# 1. Lettura: riutilizza le conversioni gia' validate nel progetto.
def leggi_vendite(percorso):
    sys.path.insert(0, str(ROOT / 'feature_engineering'))
    sys.path.insert(0, str(ROOT / 'analisi'))
    sys.path.insert(0, str(ROOT / 'modelli'))
    from gestione_percorrenze import (numero_o_nan, converti_condition,
                                      individua_percorrenze_sospette)
    from verifica_nuove_feature import estrai_anno_vendita

    righe, prezzi = [], []
    with percorso.open(encoding='utf-8-sig', newline='') as file:
        for r in csv.DictReader(file):
            righe.append((estrai_anno_vendita(r['saledate']) - numero_o_nan(r['year']),
                          numero_o_nan(r['odometer']), converti_condition(r['condition'])))
            prezzi.append(numero_o_nan(r['sellingprice']))
    X = np.asarray(righe, dtype=float)
    y = np.asarray(prezzi, dtype=float)
    if len(X) != 558799 or not np.all(np.isfinite(y) & (y > 0)):
        raise ValueError('Dataset diverso dal riferimento pulito.')
    sospette = individua_percorrenze_sospette(X[:, 1])
    print(f'Percorrenze sospette: {sospette.sum()}')
    # Conserva i valori originali per eventuali controlli; marca come mancanti
    # soltanto le letture gia' identificate come sospette.
    X = X.copy()
    X[sospette, 1] = np.nan
    return X, y


# 2. Imputazione e standardizzazione: nessun prezzo entra nella matrice.
def prepara(X):
    for i, nome in enumerate(NOMI):
        print(f'{nome}: mancanti={np.isnan(X[:, i]).sum()}')
    imputer = SimpleImputer(strategy='median')
    completa = imputer.fit_transform(X)
    scaler = StandardScaler()
    Z = scaler.fit_transform(completa)
    if Z.shape != X.shape or not np.isfinite(Z).all():
        raise ValueError('Matrice standardizzata non valida.')
    print('Mediane imputazione:', imputer.statistics_)
    print('Medie standardizzate:', Z.mean(axis=0))
    print('Deviazioni standard:', Z.std(axis=0))
    return Z


def salva_csv(path, righe):
    with path.open('w', encoding='utf-8', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=list(righe[0]))
        writer.writeheader()
        writer.writerows(righe)


def salva_fig(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


# 3. PCA: serve alla rappresentazione, non cambia lo spazio del K-Means.
def analizza_pca(Z, out):
    pca = PCA(n_components=3)
    pca.fit(Z)
    quote = pca.explained_variance_ratio_
    cumulata = np.cumsum(quote)
    righe = [dict(componente=i+1, varianza_spiegata=float(q),
                  varianza_cumulata=float(cumulata[i])) for i, q in enumerate(quote)]
    salva_csv(out / 'clustering_pca_varianza.csv', righe)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar([1, 2, 3], quote * 100, label='Varianza spiegata')
    ax.plot([1, 2, 3], cumulata * 100, 'o-', label='Cumulata')
    ax.set(title='PCA: varianza spiegata dalle componenti', xlabel='Componente',
           ylabel='Varianza (%)', xticks=[1, 2, 3], ylim=(0, 105))
    ax.legend()
    salva_fig(fig, out / 'clustering_pca_varianza.png')
    print('PCA: varianza spiegata (%)', np.round(100 * quote, 3))
    return pca


# 4. K-Means: stesso campione per tutti i silhouette; fit sui dati completi.
def confronta_k(Z, out, massimo=6):
    indici = np.random.default_rng(SEED).choice(len(Z), min(3000, len(Z)), replace=False)
    righe = []
    for k in range(1, massimo + 1):
        modello = KMeans(n_clusters=k, n_init=10, random_state=SEED)
        labels = modello.fit_predict(Z)
        campione = labels[indici]
        sil = (silhouette_score(Z[indici], campione)
               if 1 < len(np.unique(campione)) < len(campione) else None)
        conteggi = np.bincount(labels, minlength=k)
        righe.append(dict(k=k, wcss=float(modello.inertia_), silhouette=sil,
                          cluster_minimo=int(conteggi.min()), cluster_massimo=int(conteggi.max())))
        print(f'k={k}: WCSS={modello.inertia_:.2f}, silhouette={sil}, gruppi={conteggi.tolist()}', flush=True)
    salva_csv(out / 'clustering_kmeans_confronto.csv', righe)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot([r['k'] for r in righe], [r['wcss'] for r in righe], 'o-')
    ax.set(title='K-Means: metodo del gomito', xlabel='Numero di cluster (k)', ylabel='WCSS')
    salva_fig(fig, out / 'clustering_kmeans_elbow.png')
    fig, ax = plt.subplots(figsize=(7, 4))
    validi = [r for r in righe if r['silhouette'] is not None]
    ax.plot([r['k'] for r in validi], [r['silhouette'] for r in validi], 'o-')
    ax.set(title='K-Means: Silhouette Score sul campione', xlabel='Numero di cluster (k)', ylabel='Silhouette Score')
    salva_fig(fig, out / 'clustering_kmeans_silhouette.png')
    # Non sceglie automaticamente k: la decisione considera entrambi i grafici.
    return righe


def main():
    out = ROOT / 'risultati'
    out.mkdir(exist_ok=True)
    X, _ = leggi_vendite(ROOT / 'dati' / 'vendite_filtrate.csv')
    print('Vendite:', len(X))
    Z = prepara(X)
    analizza_pca(Z, out)
    confronta_k(Z, out)
    print('OK: 2 CSV, 3 grafici. Scelta definitiva di k da discutere.')


if __name__ == '__main__':
    main()

"""Confronto K-Means (k=2) e DBSCAN: selezione contenuta dei parametri."""
import numpy as np
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans, DBSCAN
from sklearn.decomposition import PCA
from sklearn.neighbors import NearestNeighbors
from sklearn.metrics import silhouette_score
from clustering_kmeans import ROOT, SEED, NOMI, leggi_vendite, prepara, salva_csv, salva_fig


def profili(X, y, labels, algoritmo):
    # Mediane delle caratteristiche osservate: esclude i mancanti, non il prezzo.
    righe = []
    for c in np.unique(labels):
        mask = labels == c
        r = dict(algoritmo=algoritmo, cluster=int(c), vendite=int(mask.sum()),
                 percentuale=100 * mask.mean())
        for j, nome in enumerate(NOMI):
            v = X[mask, j]
            r[nome + '_mediana'] = float(np.nanmedian(v)) if np.isfinite(v).any() else ''
        r['prezzo_mediano'] = float(np.median(y[mask]))
        righe.append(r)
    return righe


def main():
    out = ROOT / 'risultati'
    X, y = leggi_vendite(ROOT / 'dati' / 'vendite_filtrate.csv')
    Z = prepara(X)
    # 1. K-Means definitivo: un solo fit, non ripete la ricerca di k.
    km = KMeans(n_clusters=2, n_init=10, random_state=SEED)
    labels = km.fit_predict(Z)
    print('K-Means completo:', np.bincount(labels), 'WCSS:', km.inertia_)
    salva_csv(out / 'clustering_kmeans_profili.csv', profili(X, y, labels, 'K-Means'))
    # 2. Stesso campione per le due tecniche; PCA solo per visualizzare.
    rng = np.random.default_rng(SEED)
    idx = rng.choice(len(Z), min(10000, len(Z)), replace=False)
    S = Z[idx]
    pca = PCA(n_components=2).fit(Z)
    P = pca.transform(S)
    fig, ax = plt.subplots(figsize=(7,5))
    for c in np.unique(labels[idx]):
        mask = labels[idx] == c
        ax.scatter(*P[mask].T, s=5, alpha=.4, label=f'Cluster {c}')
    ax.scatter(*pca.transform(km.cluster_centers_).T, marker='X', s=100, c='black', label='Centroidi')
    ax.set(title='K-Means: rappresentazione PCA', xlabel='PC1', ylabel='PC2'); ax.legend()
    salva_fig(fig, out / 'clustering_kmeans_pca.png')
    # Silhouette su un sottoinsieme fisso di 3000 del campione DBSCAN.
    ev = rng.choice(len(S), min(3000, len(S)), replace=False)
    print('K-Means silhouette sul campione comune:', silhouette_score(S[ev], labels[idx][ev]))
    # 3. Curva delle distanze al vicino numero min_samples, incluso il punto stesso.
    # Tre quantili sono candidati riproducibili, non una rilevazione automatica del gomito.
    fig, ax = plt.subplots(figsize=(7,4)); righe = []; archivio = dict(indici=idx, valutazione=ev, kmeans=labels[idx], pca=P)
    for m in (5, 10):
        d = NearestNeighbors(n_neighbors=m).fit(S).kneighbors(S)[0][:,-1]
        ax.plot(np.sort(d), label=f'min_samples={m}')
        for q in (.90,.95,.98):
            eps = max(float(np.quantile(d,q)), 1e-8)
            lab = DBSCAN(eps=eps, min_samples=m).fit_predict(S)
            ok = lab >= 0
            n = len(np.unique(lab[ok])); counts = np.unique(lab[ok], return_counts=True)[1]
            e = ev[ok[ev]]; ne = len(np.unique(lab[e]))
            sil = float(silhouette_score(S[e], lab[e])) if 1 < ne < len(e) else None
            key = f'm{m}_q{int(q*100)}'; archivio[key] = lab
            r = dict(configurazione=key, min_samples=m, quantile=q, eps=eps, cluster=n,
                     rumore=int((~ok).sum()), rumore_pct=100*(~ok).mean(),
                     cluster_max_pct=100*counts.max()/len(S) if n else 0,
                     silhouette_senza_rumore=sil, n_silhouette=len(e))
            righe.append(r); print(r, flush=True)
    ax.set(title='DBSCAN: distanze ordinate ai vicini', xlabel='Osservazioni ordinate', ylabel='Distanza'); ax.legend()
    salva_fig(fig, out / 'clustering_dbscan_kdistance.png')
    salva_csv(out / 'clustering_dbscan_confronto.csv', righe)
    # Conserva i risultati delle sei prove per scegliere senza ripetere i fit.
    cache = out / '.cache_blocco2' / 'clustering'; cache.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cache / 'dbscan_candidati.npz', **archivio)
    print('OK: 2 CSV, 2 grafici; scelta DBSCAN da discutere.')

if __name__ == '__main__':
    main()

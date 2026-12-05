"""Conclusione del clustering: profili DBSCAN e confronto sullo stesso campione."""
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import silhouette_score
from clustering_kmeans import ROOT, leggi_vendite, prepara, salva_csv, salva_fig
from clustering_dbscan import profili


def valuta(Z, km, db, ev):
    # Confronto anche sulle stesse osservazioni non rumorose: evita di
    # confrontare direttamente silhouette calcolate su insiemi differenti.
    comuni = ev[db[ev] >= 0]
    def sil(labels, indici):
        n = len(np.unique(labels[indici]))
        return float(silhouette_score(Z[indici], labels[indici])) if 1 < n < len(indici) else None
    return [dict(algoritmo=nome, campione=len(Z), cluster=len(np.unique(lab[lab >= 0])),
                 rumore=int((lab < 0).sum()), silhouette_campione=val,
                 n_silhouette=n, silhouette_comune= sil(lab, comuni), n_comune=len(comuni))
            for nome, lab, val, n in [('K-Means', km, sil(km, ev), len(ev)),
                                      ('DBSCAN', db, sil(db, comuni), len(comuni))]]


def main():
    out = ROOT / 'risultati'
    # Recupera le assegnazioni gia' calcolate, senza nuovi fit di clustering.
    with np.load(out / '.cache_blocco2/clustering/dbscan_candidati.npz', allow_pickle=False) as a:
        idx, ev, km, db, P = (a[k] for k in ('indici', 'valutazione', 'kmeans', 'm10_q90', 'pca'))
    X, y = leggi_vendite(ROOT / 'dati/vendite_filtrate.csv')
    if len(idx) != 10000 or len(np.unique(idx)) != len(idx) or np.any((idx < 0) | (idx >= len(X))):
        raise ValueError('Indici del campione non validi')
    if km.shape != db.shape or db.shape != idx.shape or P.shape != (len(idx), 2) or not np.isfinite(P).all():
        raise ValueError('Archivio incompatibile')
    if not np.array_equal(np.sort(np.unique(db, return_counts=True)[1]), [38,625,9337]):
        raise ValueError('Conteggi DBSCAN diversi dal riferimento')
    if len(ev) != 3000 or len(np.unique(ev)) != len(ev) or np.any((ev < 0) | (ev >= len(idx))):
        raise ValueError('Indici di valutazione non validi')
    # Ricostruisce solo la standardizzazione storica per il calcolo delle metriche.
    S = prepara(X)[idx]
    righe = valuta(S, km, db, ev)
    if not np.isclose(righe[0]['silhouette_campione'], .5133648775564209, atol=1e-8) or not np.isclose(righe[1]['silhouette_campione'], .36339263124918125, atol=1e-8):
        raise ValueError('Silhouette diversa dal riferimento')
    salva_csv(out / 'clustering_confronto_finale.csv', righe)
    # Profili nelle scale originali; valori mancanti esclusi dalle mediane.
    r = profili(X[idx], y[idx], db, 'DBSCAN')
    salva_csv(out / 'clustering_dbscan_profili.csv', r)
    for row in righe + r:
        print(row)
    # PCA gia' salvata: evidenzia il rumore separatamente dai cluster.
    fig, ax = plt.subplots(figsize=(7,5))
    for c in sorted(np.unique(db), key=lambda c: (c == -1, c)):
        mask = db == c
        ax.scatter(*P[mask].T, s=9 if c == -1 else 5, alpha=.5,
                   marker='x' if c == -1 else 'o', label='Rumore' if c == -1 else f'Cluster {c}')
    ax.set(title='DBSCAN: rappresentazione PCA (eps=0.2908, min_samples=10)', xlabel='PC1', ylabel='PC2')
    ax.legend()
    salva_fig(fig, out / 'clustering_dbscan_pca.png')
    print('OK: 2 CSV, 1 grafico; nessun nuovo fit di clustering.')


if __name__ == '__main__':
    main()

"""Misure di centralita della rete orientata dei trasferimenti."""
from pathlib import Path
import math
import networkx as nx
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RADICE = Path(__file__).resolve().parents[1]


def main():
    risultati = RADICE / 'risultati'
    risultati.mkdir(exist_ok=True)
    g = nx.read_graphml(RADICE / 'rete' / 'rete_trasferimenti.graphml')
    if not g.is_directed() or g.is_multigraph() or len(g) < 2 or nx.number_of_selfloops(g):
        raise ValueError('Atteso un DiGraph senza self-loop e con almeno due nodi.')
    if any(not isinstance(d.get('weight'), int) or d['weight'] <= 0 for _, _, d in g.edges(data=True)):
        raise ValueError('Pesi non validi.')
    # Riutilizziamo i gradi gia calcolati nella fase strutturale.
    tab = pd.read_csv(risultati / 'metriche_strutturali_club.csv',
                      dtype={'club_id': 'string'}, encoding='utf-8-sig').set_index('club_id')
    if not tab.index.is_unique or set(tab.index) != set(g):
        raise ValueError('Il CSV strutturale non corrisponde al grafo.')
    for v in g:
        if (tab.at[v, 'grado_in'], tab.at[v, 'grado_out'], tab.at[v, 'strength_in'], tab.at[v, 'strength_out']) != (g.in_degree(v), g.out_degree(v), g.in_degree(v, weight='weight'), g.out_degree(v, weight='weight')):
            raise ValueError(f'Metriche strutturali non aggiornate per {v}.')
    tab['degree_in'] = tab['grado_in'] / (len(g)-1)
    tab['degree_out'] = tab['grado_out'] / (len(g)-1)
    tab['degree_totale'] = tab['degree_in'] + tab['degree_out']
    # NetworkX misura le distanze entranti; invertiamo gli archi per quelle uscenti.
    print('Closeness entrante e uscente...', flush=True)
    tab['closeness_in'] = pd.Series(nx.closeness_centrality(g, wf_improved=True))
    tab['closeness_out'] = pd.Series(nx.closeness_centrality(g.reverse(copy=False), wf_improved=True))
    # Brandes esatto, senza usare la frequenza come distanza.
    print('Betweenness esatta...', flush=True)
    tab['betweenness'] = pd.Series(nx.betweenness_centrality(g, normalized=True, weight=None))
    # Eigenvector non pesata sulla maggiore SCC; NaN per i nodi esclusi.
    print('Eigenvector sulla maggiore SCC...', flush=True)
    scc = g.subgraph(max(nx.strongly_connected_components(g), key=len))
    eig = nx.eigenvector_centrality(scc, max_iter=5000, tol=1e-10, weight=None)
    tab['eigenvector'] = pd.Series(eig)
    # PageRank pesato sull'intera rete, con gestione standard dei nodi senza uscite.
    print('PageRank pesato...', flush=True)
    pr = nx.pagerank(g, alpha=0.85, weight='weight', max_iter=1000, tol=1e-12)
    tab['pagerank'] = pd.Series(pr)
    metriche = ['degree_in', 'degree_out', 'degree_totale', 'closeness_in', 'closeness_out', 'betweenness', 'eigenvector', 'pagerank']
    for m in metriche:
        valori = tab[m].dropna()
        attesi = len(scc) if m == 'eigenvector' else len(g)
        if len(valori) != attesi or not all(math.isfinite(x) and x >= 0 for x in valori):
            raise ValueError(f'Valori non validi: {m}')
    if not math.isclose(sum(pr.values()), 1, abs_tol=1e-8):
        raise ValueError('Somma PageRank non valida.')
    if not math.isclose(sum(x*x for x in eig.values()), 1, abs_tol=1e-8):
        raise ValueError('Norma eigenvector non valida.')
    tab.to_csv(risultati / 'centralita_club.csv', encoding='utf-8-sig')
    # Correlazione di Spearman sulla stessa popolazione per tutte le misure.
    corr = tab[metriche].dropna().corr(method='spearman')
    corr.to_csv(risultati / 'correlazioni_centralita.csv', encoding='utf-8-sig')
    righe = [f'Nodi: {len(g)}', f'Archi: {g.number_of_edges()}', f'Eigenvector: {len(scc)} nodi; non calcolata per {len(g)-len(scc)}', f'Somma PageRank: {sum(pr.values()):.12f}', f'Norma eigenvector: {math.sqrt(sum(x*x for x in eig.values())):.12f}']
    # Ordinamento stabile anche in presenza di punteggi identici.
    def top(m):
        return tab.dropna(subset=[m]).sort_index().sort_values(m, ascending=False, kind='stable').head(10)
    for m in metriche + ['strength_in', 'strength_out']:
        righe.append(f'\nPrimi 10: {m}')
        for v, r in top(m).iterrows():
            righe.append(f'{r["nome"]} [{v}]: {r[m]:.8f}')
    righe.append(f'\nSpearman: {len(tab[metriche].dropna())} nodi comuni\n{corr.round(4).to_string()}')
    report = '\n'.join(righe) + '\n'
    (risultati / 'analisi_centralita.txt').write_text(report, encoding='utf-8')
    print(report)
    # Tre figure compatte: quattro misure di distanza/intermediazione e prestigio,
    # due direzioni di closeness, e confronto complessivo delle graduatorie.
    def grafico(ms, titoli, file):
        fig, axs = plt.subplots(1, len(ms), figsize=(7*len(ms), 5.5), squeeze=False)
        for ax, m, titolo in zip(axs[0], ms, titoli):
            t = top(m).iloc[::-1]
            ax.barh([f'{r.nome} [{v}]' for v, r in t.iterrows()], t[m], color='#3979b5')
            ax.set_title(titolo)
            ax.set_xlabel('Punteggio')
        fig.tight_layout()
        fig.savefig(risultati / file, dpi=180, bbox_inches='tight')
        plt.close(fig)
    grafico(['closeness_in', 'closeness_out'], ['Closeness entrante', 'Closeness uscente'], 'closeness.png')
    grafico(['betweenness', 'eigenvector', 'pagerank'], ['Betweenness', 'Eigenvector (SCC)', 'PageRank pesato'], 'centralita_avanzate.png')
    fig, ax = plt.subplots(figsize=(9, 8))
    im = ax.imshow(corr.to_numpy(), vmin=-1, vmax=1, cmap='RdBu_r')
    ax.set_xticks(range(len(metriche)), labels=metriche, rotation=45, ha='right')
    ax.set_yticks(range(len(metriche)), labels=metriche)
    for i in range(len(metriche)):
        for j in range(len(metriche)):
            x = corr.iloc[i, j]
            ax.text(j, i, f'{x:.2f}', ha='center', va='center', color='white' if abs(x) > .65 else 'black', fontsize=9)
    fig.colorbar(im, ax=ax, label='Spearman')
    ax.set_title('Correlazione delle centralita (nodi comuni)')
    fig.tight_layout()
    fig.savefig(risultati / 'correlazioni_centralita.png', dpi=180)
    plt.close(fig)
    print('Analisi delle centralita completata.', flush=True)


if __name__ == '__main__':
    main()

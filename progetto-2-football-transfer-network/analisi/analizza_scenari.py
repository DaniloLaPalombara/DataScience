"""Confronto delle reti quinquennali e sensibilità all'esclusione dei prestiti."""
from pathlib import Path
import pandas as pd
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RADICE = Path(__file__).resolve().parents[1]
RIS = RADICE / 'risultati'
ESTREMI = ['source_club_id', 'target_club_id']
PERIODI = [(2005, 2009), (2010, 2014), (2015, 2019), (2020, 2024)]
CLUB = {'506': 'Juventus', '418': 'Real Madrid', '281': 'Man City'}


def costruisci(df):
    # Un arco per coppia ordinata; peso uguale al numero di movimenti.
    g = nx.DiGraph()
    g.add_weighted_edges_from((a, b, int(p)) for (a, b), p in df.groupby(ESTREMI).size().items())
    if not g.number_of_edges() or nx.number_of_selfloops(g) or g.size(weight='weight') != len(df):
        raise ValueError('Scenario vuoto o grafo incoerente con i trasferimenti.')
    return g


def metriche(g):
    # Usiamo soltanto i club attivi nello scenario e le definizioni delle fasi precedenti.
    comunita = nx.community.louvain_communities(g, weight='weight', resolution=1, seed=42)
    pr = pd.Series(nx.pagerank(g, alpha=.85, weight='weight', max_iter=1000, tol=1e-12))
    # Rango medio in caso di parità; 100 indica il vertice della graduatoria.
    ranghi = 100 * (len(pr) - pr.rank(ascending=False, method='average')) / (len(pr) - 1)
    return dict(club=len(g), archi=g.number_of_edges(), trasferimenti=int(g.size(weight='weight')),
                densita=nx.density(g), reciprocita=nx.reciprocity(g),
                clustering=nx.average_clustering(g),
                quota_scc=max(map(len, nx.strongly_connected_components(g))) / len(g),
                comunita=len(comunita), modularita=nx.community.modularity(g, comunita, weight='weight')), ranghi


def salva(fig, nome):
    fig.tight_layout()
    fig.savefig(RIS / nome, dpi=160, bbox_inches='tight')
    plt.close(fig)


def main():
    RIS.mkdir(exist_ok=True)
    df = pd.read_csv(RADICE / 'dati' / 'trasferimenti_puliti.csv', encoding='utf-8-sig',
                     usecols=ESTREMI + ['year', 'fee'], dtype={c: 'string' for c in ESTREMI})
    if df[ESTREMI + ['year']].isna().any().any() or not df.year.between(2005, 2024).all():
        raise ValueError('Estremi o anni non validi.')
    # Verifichiamo la coincidenza della rete completa con il GraphML già validato.
    completo = costruisci(df)
    originale = nx.read_graphml(RADICE / 'rete' / 'rete_trasferimenti.graphml')
    if set(completo) != set(originale) or nx.get_edge_attributes(completo, 'weight') != nx.get_edge_attributes(originale, 'weight'):
        raise ValueError('Il dataset pulito non coincide con il GraphML.')
    righe, posizioni = [], []
    for a, b in PERIODI:
        print(f'Periodo {a}-{b}...', flush=True)
        g = costruisci(df.loc[df.year.between(a, b)])
        m, rank = metriche(g)
        etichetta = f'{a}-{b}'
        righe.append({'periodo': etichetta, **m})
        posizioni.append({'periodo': etichetta, **{nome: rank.get(i, float('nan')) for i, nome in CLUB.items()}})
    tempo = pd.DataFrame(righe).set_index('periodo')
    pos = pd.DataFrame(posizioni).set_index('periodo')
    if tempo.trasferimenti.sum() != len(df):
        raise ValueError('I periodi non conservano tutti i movimenti.')
    # Stessa regola del preprocessing: loan comprende anche end of loan.
    # I fee mancanti o non classificati restano: non sono prestiti identificati.
    prestito = df.fee.astype('string').str.strip().str.lower().str.contains('loan', na=False)
    ridotto = costruisci(df.loc[~prestito])
    print('Confronto con e senza prestiti identificati...', flush=True)
    base, _ = metriche(completo)
    senza, _ = metriche(ridotto)
    scenari = pd.DataFrame([base, senza], index=['Completa', 'Senza prestiti identificati'])
    # Un grafico strutturale e uno dei ranghi relativi dei tre club.
    fig, ax = plt.subplots(figsize=(9, 5))
    tempo[['reciprocita', 'clustering', 'quota_scc', 'modularita']].plot(ax=ax, marker='o')
    ax.set(title='Confronto delle reti quinquennali', xlabel='Periodo', ylabel='Indicatore', ylim=(0, 1))
    ax.grid(alpha=.2)
    salva(fig, 'confronto_temporale.png')
    fig, ax = plt.subplots(figsize=(9, 5))
    pos.plot(ax=ax, marker='o')
    ax.set(title='PageRank: posizione relativa dei tre club', xlabel='Periodo', ylabel='Rango relativo (100 = primo)', ylim=(0, 101))
    ax.grid(alpha=.2)
    salva(fig, 'pagerank_temporale.png')
    fig, ax = plt.subplots(figsize=(9, 5))
    scenari[['densita', 'reciprocita', 'clustering', 'modularita']].T.plot.bar(ax=ax, rot=0)
    ax.set(title='Sensibilità della rete ai prestiti identificati', ylabel='Indicatore', ylim=(0, 1))
    ax.grid(axis='y', alpha=.2)
    salva(fig, 'confronto_prestiti.png')
    report = '\n\n'.join([
        'CONFRONTO TEMPORALE (club attivi per periodo)\n' + tempo.to_string(float_format=lambda x: f'{x:.6f}'),
        'PAGERANK: rango relativo da 0 a 100 (NaN = club assente)\n' + pos.to_string(float_format=lambda x: f'{x:.4f}'),
        f'SENSIBILITA AI PRESTITI\nMovimenti esclusi: {prestito.sum()} ({prestito.mean():.2%})\n' + scenari.to_string(float_format=lambda x: f'{x:.6f}'),
        'Nota: cambiano anche i club attivi; il confronto non identifica effetti causali.\n'
        'Prestiti e rientri identificati tramite fee; importi ignoti conservati.\n'
        'Louvain orientato pesato, seed 42, resolution 1; PageRank pesato, alpha 0.85.'
    ]) + '\n'
    (RIS / 'analisi_scenari.txt').write_text(report, encoding='utf-8')
    print(report)


if __name__ == '__main__':
    main()

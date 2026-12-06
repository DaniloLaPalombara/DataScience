"""Confronto delle ego network di Juventus, Real Madrid e Manchester City."""
from pathlib import Path
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).resolve().parents[1]


def main():
    g = nx.read_graphml(BASE / 'rete/rete_trasferimenti.graphml')
    out = BASE / 'risultati'
    out.mkdir(exist_ok=True)
    comunita = pd.read_csv(out / 'strutture_club.csv', dtype={'club_id': str})
    gruppi = comunita.set_index('club_id')['comunita'].to_dict()
    righe = []
    for ego in ('506', '418', '281'):
        nome = g.nodes[ego]['nome']
        # Vicini diretti in entrambe le direzioni, inclusi gli archi tra vicini.
        vicini = set(g.predecessors(ego)) | set(g.successors(ego))
        h = g.subgraph(vicini | {ego})
        alter = g.subgraph(vicini)
        def intensita(v):
            return g.get_edge_data(ego, v, {}).get('weight', 0) + g.get_edge_data(v, ego, {}).get('weight', 0)
        ordinati = sorted(vicini, key=lambda v: (-intensita(v), v))
        righe.append(f'{nome} [{ego}]\nVicini distinti: {len(vicini)}\nArchi ego network: {h.number_of_edges()}\nDensita ego network: {nx.density(h):.6f}\nDensita tra soli vicini: {nx.density(alter):.6f}\nVicini reciproci: {len(set(g.predecessors(ego)) & set(g.successors(ego)))}\nQuota vicini della stessa comunita: {sum(gruppi[v] == gruppi[ego] for v in vicini)/len(vicini):.4%}\nTrasferimenti entranti: {g.in_degree(ego, weight="weight")}\nTrasferimenti uscenti: {g.out_degree(ego, weight="weight")}\nPrincipali partner (totale nelle due direzioni):')
        righe.extend(f'  {g.nodes[v]["nome"]} [{v}]: {intensita(v)}' for v in ordinati[:5])
        # Solo i 12 partner più intensi nel disegno; metriche sulla rete completa.
        vis = g.subgraph([ego] + ordinati[:12]).copy()
        pos = nx.circular_layout(ordinati[:12]); pos[ego] = (0, 0)
        fig, ax = plt.subplots(figsize=(11, 9))
        colori = ['#d97706' if v == ego else '#3979b5' if gruppi[v] == gruppi[ego] else '#94a3b8' for v in vis]
        nx.draw_networkx_nodes(vis, pos, node_color=colori, node_size=[1200 if v == ego else 500 for v in vis], ax=ax)
        incidenti = [(a,b) for a,b in vis.edges if ego in (a,b)]
        altri = [(a,b) for a,b in vis.edges if ego not in (a,b)]
        nx.draw_networkx_edges(vis, pos, edgelist=altri, edge_color='#aaaaaa', alpha=.18, arrows=True, arrowsize=8, node_size=500, ax=ax)
        nx.draw_networkx_edges(vis, pos, edgelist=incidenti, width=[.7 + 4*vis[a][b]['weight']/max(vis[u][v]['weight'] for u,v in incidenti) for a,b in incidenti], edge_color='#334155', alpha=.75, arrows=True, arrowsize=12, connectionstyle='arc3,rad=0.13', node_size=[1200 if v == ego else 500 for v in vis], ax=ax)
        labels = {v: f'{g.nodes[v]["nome"]}\n[{v}]' for v in vis}
        pos_label = {v: (xy[0]*1.18, xy[1]*1.18) for v,xy in pos.items()}
        nx.draw_networkx_labels(vis, pos_label, labels, font_size=8, bbox=dict(facecolor='white', alpha=.85, edgecolor='none'), ax=ax)
        ax.set_title(f'Ego network di {nome} – 12 partner principali')
        ax.text(.5, -.03, 'Arancio: ego | Blu: stessa comunità | Grigio: altra comunità\nArchi incidenti: spessore proporzionale alla frequenza; altri archi in grigio chiaro', transform=ax.transAxes, ha='center', fontsize=9)
        ax.set_xlim(-1.6,1.6); ax.set_ylim(-1.4,1.4); ax.axis('off')
        fig.tight_layout(); fig.savefig(out / f'ego_{ego}.png', dpi=160); plt.close(fig)
        righe.append('')
    report = '\n'.join(righe)
    (out / 'analisi_ego.txt').write_text(report, encoding='utf-8')
    print(report)


if __name__ == '__main__':
    main()

"""Confronto delle ego network di Juventus, Real Madrid e Manchester City."""
from pathlib import Path
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import sys
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
from stile_grafici import COLORI, configura, intestazione, nota, salva, intero


def disegna_ego(g, vis, pos, ego, nome, gruppi, h, vicini, out):
    """Disegna il sottografo già selezionato, senza cambiare nodi o archi."""
    configura()
    fig, ax = plt.subplots(figsize=(11.4, 9.5))
    fig.subplots_adjust(left=.05, right=.95, top=.79, bottom=.22)
    intestazione(fig, f'Ego network di {nome}',
                 'Rete orientata dei trasferimenti 2005–2024 | 12 partner per frequenza totale')
    fig.text(.06, .83, f'Rete ego completa: {intero(len(vicini))} vicini | '
             f'{intero(h.number_of_edges())} archi | densità ' + f'{nx.density(h):.3f}'.replace('.', ','), fontsize=11)
    fig.text(.06, .795, f'Trasferimenti entranti: {intero(g.in_degree(ego, weight="weight"))}   |   '
             f'Trasferimenti uscenti: {intero(g.out_degree(ego, weight="weight"))}', fontsize=10)
    colori = [COLORI['arancione'] if v == ego else COLORI['blu'] if gruppi[v] == gruppi[ego]
              else '#B8C0CC' for v in vis]
    dimensioni = [1400 if v == ego else 650 for v in vis]
    nx.draw_networkx_nodes(vis, pos, node_color=colori, node_size=dimensioni,
                           edgecolors='white', linewidths=1.2, ax=ax)
    incidenti = [(a, b) for a, b in vis.edges if ego in (a, b)]
    altri = [(a, b) for a, b in vis.edges if ego not in (a, b)]
    nx.draw_networkx_edges(vis, pos, edgelist=altri, edge_color='#A3ACB9', alpha=.18,
                           arrows=True, arrowsize=8, node_size=dimensioni, ax=ax)
    # Scala comune ai tre disegni: spessore crescente con il numero di trasferimenti.
    for entranti, colore in ((True, COLORI['blu']), (False, COLORI['petrolio'])):
        archi = [(a, b) for a, b in incidenti if (b == ego) == entranti]
        if archi:
            nx.draw_networkx_edges(vis, pos, edgelist=archi,
                width=[.7 + .075 * vis[a][b]['weight'] for a, b in archi],
                edge_color=colore, alpha=.9, arrows=True, arrowsize=14,
                connectionstyle='arc3,rad=0.15', node_size=dimensioni, ax=ax)
    # Etichette esterne: nome, ID e numero totale di trasferimenti con l'ego.
    import textwrap
    for v in vis:
        x, y = pos[v]
        if v == ego:
            ax.text(x, y, 'EGO', ha='center', va='center', fontsize=9, weight='bold', color='white', zorder=5)
            continue
        totale = g.get_edge_data(ego,v,{}).get('weight',0) + g.get_edge_data(v,ego,{}).get('weight',0)
        nome_v = '\n'.join(textwrap.wrap(g.nodes[v]['nome'], width=22))
        ax.text(x*1.22, y*1.22, f'{nome_v}\n[{v}] · {totale}',
                ha='left' if x > .25 else 'right' if x < -.25 else 'center',
                va='center', fontsize=9, bbox=dict(facecolor='white', edgecolor='none', alpha=.93), zorder=6)
    ax.set_xlim(-2.05, 2.05); ax.set_ylim(-1.48, 1.48); ax.axis('off')
    legenda = [Patch(color=COLORI['arancione'], label='Club focale'),
               Patch(color=COLORI['blu'], label='Stessa comunità'),
               Patch(color='#B8C0CC', label='Altra comunità'),
               Line2D([0],[0], color=COLORI['blu'], lw=2, label='Verso il club focale'),
               Line2D([0],[0], color=COLORI['petrolio'], lw=2, label='Dal club focale'),
               Line2D([0],[0], color='#A3ACB9', lw=1, label='Tra partner')]
    fig.legend(handles=legenda, loc='lower center', bbox_to_anchor=(.5,.115), ncol=3, fontsize=9.5)
    nota(fig, 'Nodi = società; frecce = direzione dei trasferimenti. Gli archi incidenti crescono di spessore con il peso.\n'
         'Le etichette riportano ID e totale nelle due direzioni. I valori in alto riguardano tutti i vicini, non solo i 12 mostrati.\n'
         'Fonte: dataset dei trasferimenti; comunità Louvain orientate e pesate. Dimensioni dei nodi non proporzionali a una metrica.')
    salva(fig, out / f'ego_{ego}.png')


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
        disegna_ego(g, vis, pos, ego, nome, gruppi, h, vicini, out)
        righe.append('')
    report = '\n'.join(righe)
    (out / 'analisi_ego.txt').write_text(report, encoding='utf-8')
    print(report)


if __name__ == '__main__':
    main()

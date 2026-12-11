"""Analisi strutturale della rete dei trasferimenti, senza modificare il GraphML."""
from pathlib import Path
from collections import Counter
from statistics import mean, median
import networkx as nx
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import sys

RADICE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RADICE))
from stile_grafici import COLORI, configura, intestazione, nota, asse_interi, intero, percentuale, salva


def distanze(grafo):
    """Una BFS per nodo: distanza media e diametro esatti in una sola passata."""
    n = len(grafo)
    if n < 2:
        return 0.0, 0
    totale, diametro = 0, 0
    for _, lunghezze in nx.all_pairs_shortest_path_length(grafo):
        if len(lunghezze) != n:
            raise ValueError('Il grafo analizzato non e completamente raggiungibile.')
        totale += sum(lunghezze.values())
        diametro = max(diametro, max(lunghezze.values()))
    return totale / (n * (n - 1)), diametro


def grafico_gradi(tab, risultati):
    configura()
    fig, ax = plt.subplots(figsize=(11.4, 5.9))
    fig.subplots_adjust(left=.10, right=.96, top=.75, bottom=.22)
    intestazione(fig, 'Quanti club sono collegati a ciascuna società?',
                 f'Rete orientata 2005–2024 · {intero(len(tab))} club · gradi non pesati')
    massimo = int(max(tab.grado_in.max(), tab.grado_out.max()))
    bins = list(range(0, massimo + 21, 20))
    ax.hist([tab.grado_in, tab.grado_out], bins=bins,
            label=['Entrante: club di provenienza', 'Uscente: club di destinazione'],
            color=[COLORI['blu'], COLORI['petrolio']], rwidth=.94)
    ax.set(xlabel='Numero di club collegati (intervalli di 20)', ylabel='Numero di club')
    ax.grid(axis='y'); asse_interi(ax); ax.legend(loc='upper right')
    ax.text(.98, .73, f"Mediane: {intero(tab.grado_in.median())} in / {intero(tab.grado_out.median())} out\nMassimi: {intero(tab.grado_in.max())} in / {intero(tab.grado_out.max())} out", transform=ax.transAxes, ha='right', va='top')
    nota(fig, 'Il grado conta partner distinti, non il numero di trasferimenti.\nOgni arco contribuisce una volta al grado entrante e una volta a quello uscente.')
    salva(fig, risultati / 'distribuzione_gradi.png')


def grafico_pesi(pesi, risultati):
    configura()
    frequenze = Counter(pesi)
    fig, ax = plt.subplots(figsize=(11.4, 5.9))
    fig.subplots_adjust(left=.11, right=.96, top=.75, bottom=.22)
    intestazione(fig, 'La maggior parte delle relazioni ha un solo trasferimento',
                 f'Rete orientata 2005–2024 · {intero(len(pesi))} archi · {intero(sum(pesi))} trasferimenti')
    x = sorted(frequenze)
    ax.bar(x, [frequenze[p] for p in x], color=[COLORI['arancione'] if p == 1 else COLORI['blu'] for p in x])
    ax.set_yscale('log'); ax.grid(axis='y', which='major')
    ax.set(xlabel='Numero di trasferimenti per arco orientato', ylabel='Numero di archi (scala logaritmica)')
    ax.text(.97,.95, f"Peso 1: {intero(frequenze[1])} archi ({percentuale(100*frequenze[1]/len(pesi),2)})\nPeso mediano: {intero(median(pesi))} · massimo: {intero(max(pesi))}", transform=ax.transAxes, ha='right', va='top')
    nota(fig, 'Il peso misura la frequenza dei trasferimenti, non la distanza tra club.\nLa scala logaritmica rende visibili anche le relazioni rare; i pesi assenti non sono disegnati.')
    salva(fig, risultati / 'distribuzione_pesi.png')


def grafico_componenti(forti, risultati):
    configura()
    dimensioni = [len(c) for c in forti]
    n = sum(dimensioni)
    fig, ax = plt.subplots(figsize=(11.4, 5.9))
    fig.subplots_adjust(left=.11, right=.96, top=.75, bottom=.22)
    intestazione(fig, 'Una componente forte raccoglie quasi tutti i club',
                 f'Rete orientata 2005–2024 · {intero(n)} club · {len(dimensioni)} componenti forti')
    ax.bar(range(1,len(dimensioni)+1), dimensioni, color=[COLORI['verde']]+[COLORI['grigio']]*(len(dimensioni)-1))
    ax.set_yscale('log'); ax.set_ylim(.65,max(dimensioni)*2.8); ax.grid(axis='y')
    ax.set(xlabel='Componente in ordine decrescente di dimensione', ylabel='Numero di club (scala logaritmica)')
    ax.text(.97,.94, f"Componente maggiore: {intero(dimensioni[0])} club ({percentuale(100*dimensioni[0]/n,2)})\nComponenti con un solo club: {dimensioni.count(1)}", transform=ax.transAxes, ha='right', va='top')
    nota(fig, 'In una componente forte ogni club può raggiungere ogni altro seguendo gli archi.\nUna componente di un solo nodo non implica che il club sia isolato nella rete.')
    salva(fig, risultati / 'componenti_forti.png')


def main():
    risultati = RADICE / 'risultati'
    risultati.mkdir(exist_ok=True)
    g = nx.read_graphml(RADICE / 'rete' / 'rete_trasferimenti.graphml')
    if not g.is_directed() or g.is_multigraph() or nx.number_of_selfloops(g):
        raise ValueError('Atteso un DiGraph senza self-loop.')
    if not len(g) or not g.number_of_edges():
        raise ValueError('Grafo vuoto o privo di archi.')
    if any(not isinstance(d.get('weight'), int) or d['weight'] <= 0 for _, _, d in g.edges(data=True)):
        raise ValueError('I pesi devono essere interi positivi.')
    n, m = len(g), g.number_of_edges()
    pesi = [d['weight'] for _, _, d in g.edges(data=True)]
    # La proiezione conserva solo l'esistenza della relazione, non i pesi.
    u = nx.Graph()
    u.add_nodes_from(g)
    u.add_edges_from(g.edges())
    forti = sorted(nx.strongly_connected_components(g), key=len, reverse=True)
    deboli = sorted(nx.weakly_connected_components(g), key=len, reverse=True)
    scc = g.subgraph(forti[0])
    # Le distanze globali si calcolano solo su grafi connessi.
    print('Calcolo delle distanze esatte sulla maggiore SCC...', flush=True)
    media_scc, diam_scc = distanze(scc)
    print('Calcolo delle distanze esatte sulla maggiore WCC non orientata...', flush=True)
    media_u, diam_u = distanze(u.subgraph(deboli[0]))
    print('Calcolo dei coefficienti di clustering...', flush=True)
    cl_dir = nx.clustering(g)
    cl_und = nx.clustering(u)
    tab = pd.DataFrame([
        {'club_id': v, 'nome': g.nodes[v].get('nome', v),
         'grado_in': g.in_degree(v), 'grado_out': g.out_degree(v),
         'grado_totale': g.degree(v), 'strength_in': g.in_degree(v, weight='weight'),
         'strength_out': g.out_degree(v, weight='weight'),
         'clustering_orientato': cl_dir[v], 'clustering_non_orientato': cl_und[v]}
        for v in g])
    # Controlli di conservazione: ogni arco contribuisce una volta in ingresso e in uscita.
    assert tab.grado_in.sum() == tab.grado_out.sum() == m
    assert tab.strength_in.sum() == tab.strength_out.sum() == sum(pesi)
    tab.to_csv(risultati / 'metriche_strutturali_club.csv', index=False, encoding='utf-8-sig')
    reciproci = sum(g.has_edge(b, a) for a, b in g.edges())
    righe = [f'Nodi: {n}', f'Archi: {m}', f'Densita: {nx.density(g):.8f}',
             f'Somma pesi: {sum(pesi)}', f'Peso medio: {mean(pesi):.4f}',
             f'Peso mediano: {median(pesi)}', f'Peso massimo: {max(pesi)}',
             f'Archi con peso 1: {pesi.count(1)} ({pesi.count(1)/m:.2%})',
             f'WCC: {len(deboli)}; dimensioni: {[len(c) for c in deboli]}',
             f'SCC: {len(forti)}; dimensioni: {[len(c) for c in forti]}',
             f'Maggiore SCC: {len(scc)} nodi ({len(scc)/n:.2%})',
             f'Distanza media SCC orientata: {media_scc:.6f}', f'Diametro SCC orientata: {diam_scc}',
             f'Archi proiezione non orientata: {u.number_of_edges()}',
             f'Distanza media maggiore WCC non orientata: {media_u:.6f}', f'Diametro maggiore WCC non orientata: {diam_u}',
             f'Archi reciproci: {reciproci}; coppie bidirezionali: {reciproci//2}',
             f'Reciprocita: {reciproci/m:.6f}',
             f'Clustering medio orientato: {mean(cl_dir.values()):.6f}',
             f'Clustering medio non orientato: {mean(cl_und.values()):.6f}',
             '\nStatistiche dei gradi e delle strength:',
             tab[['grado_in','grado_out','grado_totale','strength_in','strength_out']].describe().to_string(),
             '\nDieci relazioni di peso maggiore:']
    for a,b,d in sorted(g.edges(data=True), key=lambda e: (-e[2]['weight'], e[0], e[1]))[:10]:
        righe.append(f"{g.nodes[a].get('nome',a)} [{a}] -> {g.nodes[b].get('nome',b)} [{b}]: {d['weight']}")
    report = '\n'.join(righe) + '\n'
    (risultati / 'analisi_strutturale.txt').write_text(report, encoding='utf-8')
    print(report)
    grafico_gradi(tab, risultati)
    grafico_pesi(pesi, risultati)
    grafico_componenti(forti, risultati)
    print('Analisi strutturale completata.', flush=True)


if __name__ == '__main__':
    main()

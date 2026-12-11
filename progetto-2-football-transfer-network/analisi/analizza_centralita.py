"""Misure di centralita della rete orientata dei trasferimenti."""
from pathlib import Path
import math
import sys
import networkx as nx
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RADICE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RADICE))


def disegna_centralita(tab, corr, metriche, risultati):
    """Tre figure basate esclusivamente sulle misure gia calcolate."""
    from stile_grafici import COLORI, configura, intestazione, nota, salva
    from matplotlib.ticker import FuncFormatter
    configura()

    def graduatorie(ms, titoli, colori, titolo, sottotitolo, note, file):
        # Pannelli verticali per mantenere leggibili i nomi anche nel PDF A4.
        fig, axs = plt.subplots(len(ms), 1, figsize=(10, 4.1*len(ms)+1.2))
        fig.subplots_adjust(left=.30, right=.90, top=.86 if len(ms)==2 else .90,
                            bottom=.15 if len(ms)==2 else .12, hspace=.65)
        fig.text(.06,.97,titolo,fontsize=17,weight='bold',va='top')
        fig.text(.06,.935 if len(ms)==2 else .945,sottotitolo,fontsize=10,color=COLORI['grigio'],va='top')
        for ax, m, tit, colore in zip(axs, ms, titoli, colori):
            t = tab.dropna(subset=[m]).sort_index().sort_values(m, ascending=False, kind='stable').head(10).iloc[::-1]
            # Identificativi univoci anche se i nomi dei club coincidono.
            labels = [f'{r.nome} [{v}]' for v,r in t.iterrows()]
            bars = ax.barh(range(len(t)),t[m],color=[colore]*9+[COLORI['arancione']])
            ax.set_yticks(range(len(t)),labels=labels,fontsize=9)
            ax.set_title(tit,loc='left',weight='bold',fontsize=12)
            ax.set_xlim(0,t[m].max()*1.23)
            ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_: f'{x:.4f}'.replace('.',',')))
            ax.set_xlabel('Punteggio di centralità (adimensionale)',fontsize=10)
            ax.grid(axis='x')
            for b,v in zip(bars,t[m]):
                ax.text(v+t[m].max()*.015,b.get_y()+b.get_height()/2,f'{v:.5f}'.replace('.',','),va='center',fontsize=9)
        nota(fig,note)
        salva(fig,risultati/file)

    graduatorie(['closeness_in','closeness_out'],
        ['Entrante – facilità di essere raggiunti','Uscente – facilità di raggiungere altri club'],
        [COLORI['blu'],COLORI['petrolio']], 'Quali club sono più vicini agli altri nella rete?',
        '2005–2024 | Rete orientata non pesata, 1.531 club | Correzione Wasserman–Faust',
        'Prime 10 società per direzione; in arancione il primo posto.\nDistanze misurate in numero di archi, non in numero di trasferimenti.', 'closeness.png')
    graduatorie(['betweenness','eigenvector','pagerank'],
        ['Betweenness – intermediazione nei cammini minimi','Eigenvector – connessioni entranti da nodi centrali','PageRank – importanza ricorsiva pesata'],
        [COLORI['verde'],COLORI['petrolio'],COLORI['viola']], 'Tre prospettive sulla centralità dei club',
        '2005–2024 | Prime 10 società per misura | Rete orientata dei trasferimenti',
        'Betweenness: normalizzata, non pesata, 1.531 club. Eigenvector: norma L2 = 1, non pesata, SCC di 1.494 club.\nPageRank: somma = 1, peso = frequenza dei trasferimenti, α = 0,85, 1.531 club. Arancione: primo posto.', 'centralita_avanzate.png')
    fig,ax=plt.subplots(figsize=(10.5,9))
    fig.subplots_adjust(left=.23,right=.86,top=.81,bottom=.22)
    im=ax.imshow(corr.to_numpy(),vmin=-1,vmax=1,cmap='RdBu_r')
    nomi=['Degree in','Degree out','Degree totale','Closeness in','Closeness out','Betweenness','Eigenvector','PageRank']
    ax.set_xticks(range(len(metriche)),labels=nomi,rotation=40,ha='right',fontsize=10)
    ax.set_yticks(range(len(metriche)),labels=nomi,fontsize=10)
    for i in range(len(metriche)):
        for j in range(len(metriche)):
            x=corr.iloc[i,j]
            ax.text(j,i,f'{x:.2f}'.replace('.',','),ha='center',va='center',color='white' if abs(x)>.65 else 'black',fontsize=10)
    fig.colorbar(im,ax=ax,label='Coefficiente di Spearman (ρ)',fraction=.045,pad=.035)
    intestazione(fig,'Le centralità producono graduatorie simili?',
        '2005–2024 | Correlazione dei ranghi | 1.494 club con tutte le otto misure disponibili')
    nota(fig,'ρ = +1: concordanza perfetta dei ranghi; ρ = −1: ordinamento inverso.\nLe correlazioni non dimostrano causalità né equivalenza delle misure.')
    salva(fig,risultati/'correlazioni_centralita.png')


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
    disegna_centralita(tab, corr, metriche, risultati)
    print('Analisi delle centralita completata.', flush=True)


if __name__ == '__main__':
    main()

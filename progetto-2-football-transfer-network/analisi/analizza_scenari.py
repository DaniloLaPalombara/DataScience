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


# Il modulo condiviso si trova nella radice del progetto.
import sys
sys.path.insert(0, str(RADICE))
from stile_grafici import COLORI, configura, intestazione, nota, salva, percentuale, intero
from matplotlib.ticker import FuncFormatter


def grafici(tempo, pos, scenari):
    configura()
    metriche_plot = [('reciprocita','Reciprocità','blu'), ('clustering','Clustering orientato','verde'),
                     ('quota_scc','Club nella maggiore SCC','petrolio'), ('modularita','Modularità Louvain','viola')]
    fig, axs = plt.subplots(2, 2, figsize=(11.4, 8.5))
    intestazione(fig, 'Come cambia la struttura della rete nel tempo?',
                  'Quattro reti quinquennali | 2005–2024 | Solo club attivi nel periodo')
    fig.subplots_adjust(left=.10,right=.95,top=.79,bottom=.18,hspace=.65,wspace=.32)
    for ax, (col, titolo, colore) in zip(axs.flat, metriche_plot):
        y = tempo[col].to_numpy()
        ax.plot(range(len(y)), y, color=COLORI[colore], marker='o', lw=2.3)
        ax.set(title=titolo, ylim=(0,1.12), xticks=range(len(y)), xticklabels=tempo.index)
        ax.set_yticks([0,.25,.5,.75,1]); ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_: f'{v:.2f}'.replace('.',',')))
        ax.tick_params(axis='x',labelsize=9); ax.grid(axis='y')
        for i,v in enumerate(y): ax.annotate(f'{v:.3f}'.replace('.',','),(i,v),xytext=(0,7),textcoords='offset points',ha='center',fontsize=10)
    nota(fig,'Reciprocità: quota di archi reciproci; clustering: chiusura locale; SCC: raggiungibilità reciproca.\nModularità: qualità della partizione pesata. Le reti hanno insiemi di club attivi differenti.')
    salva(fig,RIS/'confronto_temporale.png')

    fig, ax = plt.subplots(figsize=(11.4, 6.7))
    intestazione(fig,'PageRank: posizione relativa dei tre club',
                  'Reti quinquennali | PageRank orientato e pesato (α = 0,85) | Rango relativo 0–100')
    fig.subplots_adjust(left=.10,right=.93,top=.72,bottom=.22)
    for col, colore, marker, offset in [('Juventus','blu','o',10),('Real Madrid','arancione','s',-14),('Man City','petrolio','D',-15)]:
        y=pos[col].to_numpy(); ax.plot(range(len(y)),y,label=col,color=COLORI[colore],marker=marker,lw=2.3)
        for i,v in enumerate(y):
            if pd.notna(v): ax.annotate(f'{v:.1f}'.replace('.',','),(i,v),xytext=(0,offset),textcoords='offset points',ha='center',fontsize=10,color=COLORI[colore])
    ax.set(xticks=range(len(pos)),xticklabels=pos.index,ylim=(0,112),xlim=(-.2,3.2),ylabel='Rango relativo',xlabel='Periodo')
    ax.set_yticks([0,25,50,75,100]); ax.grid(axis='y'); ax.legend(loc='lower center',bbox_to_anchor=(.5,1.01),ncol=3)
    nota(fig,'100 = primo in graduatoria; 0 = ultimo (rango medio in caso di parità).\nLa posizione è relativa ai club attivi del periodo, non misura il valore sportivo o economico.')
    salva(fig,RIS/'pagerank_temporale.png')

    fig, ax = plt.subplots(figsize=(11.4, 6.9))
    esclusi = scenari.iloc[0].trasferimenti - scenari.iloc[1].trasferimenti
    quota = 100*esclusi/scenari.iloc[0].trasferimenti
    intestazione(fig,'Quanto cambia la rete escludendo i prestiti?',
                  f'2005–2024 | Esclusi {intero(esclusi)} prestiti e rientri ({percentuale(quota,2)})')
    fig.subplots_adjust(left=.23,right=.92,top=.74,bottom=.20)
    cols=['densita','reciprocita','clustering','modularita']; labels=['Densità','Reciprocità','Clustering orientato','Modularità']
    for j,(label,colore) in enumerate([('Rete completa','blu'),('Senza prestiti identificati','arancione')]):
        yy=[i+(j-.5)*.32 for i in range(4)]; vals=scenari.iloc[j][cols].to_numpy(dtype=float)
        ax.barh(yy,vals,height=.29,color=COLORI[colore],label=label)
        for y,v in zip(yy,vals): ax.text(v+.015,y,f'{v:.3f}'.replace('.',','),va='center',fontsize=10)
    ax.set(yticks=range(4),yticklabels=labels,xlim=(0,1),xlabel='Indicatore (scala 0–1)'); ax.invert_yaxis(); ax.grid(axis='x')
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:.1f}'.replace('.',',')))
    ax.legend(loc='lower center',bbox_to_anchor=(.5,1.02),ncol=2)
    nota(fig,'Sono esclusi soltanto i movimenti identificati tramite fee; gli importi ignoti restano.\nCambiano anche i club attivi: il confronto è descrittivo, non causale.')
    salva(fig,RIS/'confronto_prestiti.png')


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
    grafici(tempo, pos, scenari)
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

"""Triadi, clique, k-core e comunità della rete dei trasferimenti."""
from pathlib import Path
from collections import Counter
from math import comb
from itertools import islice
import pandas as pd
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RADICE = Path(__file__).resolve().parents[1]
RIS = RADICE / 'risultati'
LIMITE_CLIQUE = 100_000
SEED = 42


def salva(fig, nome):
    # Salviamo e chiudiamo ogni figura per evitare accumulo di memoria.
    fig.tight_layout()
    fig.savefig(RIS / nome, dpi=160, bbox_inches='tight')
    plt.close(fig)


def main():
    RIS.mkdir(exist_ok=True)
    g = nx.read_graphml(RADICE / 'rete' / 'rete_trasferimenti.graphml')
    if not g.is_directed() or g.is_multigraph() or nx.number_of_selfloops(g):
        raise ValueError('È richiesto un grafo orientato semplice senza autoarchi.')
    if any(d['weight'] <= 0 for _, _, d in g.edges(data=True)):
        raise ValueError('I pesi devono essere positivi.')
    n = len(g)
    totale = sum(d['weight'] for _, _, d in g.edges(data=True))
    # La proiezione conserva l'esistenza di un legame, non il suo peso.
    u = nx.Graph()
    u.add_nodes_from(sorted(g))
    u.add_edges_from(sorted({tuple(sorted((a, b))) for a, b in g.edges()}))
    righe = [f'Nodi: {n}', f'Archi orientati: {g.number_of_edges()}',
             f'Archi non orientati: {u.number_of_edges()}', f'Somma pesi: {totale}']

    print('Censimento esatto delle triadi...', flush=True)
    triadi = nx.triadic_census(g)
    if sum(triadi.values()) != comb(n, 3):
        raise ValueError('Censimento delle triadi incoerente.')
    # Le tre configurazioni disconnesse sono escluse solo dalla figura.
    connesse = {k: v for k, v in triadi.items() if k not in ('003', '012', '102')}
    righe += ['\nTRIADI', f'Terne totali: {comb(n, 3)}',
              f'Triadi connesse: {sum(connesse.values())}']
    righe += [f'{k}: {v}' for k, v in triadi.items()]
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.bar(connesse.keys(), connesse.values())
    ax.set(title='Censimento delle triadi connesse', ylabel='Numero di triadi', xlabel='Configurazione')
    salva(fig, 'triadi.png')

    print('Decomposizione k-core...', flush=True)
    core = nx.core_number(u)
    kmax = max(core.values())
    nucleo = sorted(i for i, k in core.items() if k == kmax)
    righe += ['\nK-CORE', f'Core massimo: {kmax}', f'Nodi nel core massimo: {len(nucleo)}',
              f'Archi nel core massimo: {u.subgraph(nucleo).number_of_edges()}']
    distribuzione = sorted(Counter(core.values()).items())
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar([k for k, _ in distribuzione], [v for _, v in distribuzione])
    ax.set(title='Distribuzione dei core number', xlabel='Core number', ylabel='Numero di club')
    salva(fig, 'distribuzione_core.png')

    print('Enumerazione delle clique massimali (limite esplicito)...', flush=True)
    # Limite di conteggio, non di tempo: il risultato parziale non è un censimento.
    # Il campione può dipendere dall'ordine interno di enumerazione.
    conteggi = Counter()
    migliore = []
    completa = True
    for indice, clique in enumerate(islice(nx.find_cliques(u), LIMITE_CLIQUE + 1)):
        if indice == LIMITE_CLIQUE:
            completa = False
            break
        conteggi[len(clique)] += 1
        ordinata = sorted(clique)
        if len(ordinata) > len(migliore) or (len(ordinata) == len(migliore) and ordinata < migliore):
            migliore = ordinata
    righe += ['\nCLIQUE', f'Enumerazione completa: {completa}',
              f'Clique massimali esaminate: {sum(conteggi.values())}',
              f'Maggiore dimensione osservata: {len(migliore)}',
              f'Limite superiore teorico (core massimo + 1): {kmax + 1}',
              f'Massimo globale certificato: {completa or len(migliore) == kmax + 1}',
              'Distribuzione dimensioni (solo clique esaminate):']
    righe += [f'{k}: {v}' for k, v in sorted(conteggi.items())]
    righe += ['Club di una clique di maggiore dimensione osservata:']
    righe += [f'{g.nodes[i]["nome"]} [{i}]' for i in migliore]

    print('Louvain orientato e pesato...', flush=True)
    gruppi = nx.community.louvain_communities(g, weight='weight', resolution=1, seed=SEED)
    gruppi = sorted(gruppi, key=lambda s: (-len(s), min(s)))
    if not nx.community.is_partition(g, gruppi):
        raise ValueError('Le comunità non costituiscono una partizione.')
    appartenenza = {i: j for j, gruppo in enumerate(gruppi, 1) for i in gruppo}
    q = nx.community.modularity(g, gruppi, weight='weight', resolution=1)
    # Il paese è un attributo interpretativo, non un input di Louvain.
    cols = ['source_club_id', 'source_country', 'target_club_id', 'target_country']
    t = pd.read_csv(RADICE / 'dati' / 'trasferimenti_puliti.csv', usecols=cols,
                    dtype='string', encoding='utf-8-sig')
    paesi = pd.concat([t[cols[:2]].set_axis(['club_id', 'paese'], axis=1),
                       t[cols[2:]].set_axis(['club_id', 'paese'], axis=1)], ignore_index=True)
    paesi = paesi.dropna()
    frequenze = paesi.value_counts(['club_id', 'paese']).rename('frequenza').reset_index()
    frequenze = frequenze.sort_values(['club_id', 'frequenza', 'paese'], ascending=[True, False, True])
    paese = frequenze.drop_duplicates('club_id').set_index('club_id')['paese'].to_dict()
    ambigui = int((frequenze.groupby('club_id').size() > 1).sum())
    # Misuriamo il traffico interno ed esterno contando ogni arco orientato una volta.
    interno = Counter()
    flussi = Counter()
    for a, b, d in g.edges(data=True):
        ca, cb = appartenenza[a], appartenenza[b]
        flussi[ca, cb] += d['weight']
        if ca == cb:
            interno[ca] += d['weight']
    if sum(flussi.values()) != totale:
        raise ValueError('I flussi tra comunità non conservano i pesi.')
    record = []
    for j, gruppo in enumerate(gruppi, 1):
        c = Counter(paese[i] for i in gruppo if i in paese)
        dominante, frequenza = sorted(c.items(), key=lambda x: (-x[1], x[0]))[0] if c else ('Non disponibile', 0)
        record.append({'comunita': j, 'club': len(gruppo), 'paese_prevalente': dominante,
                       'club_paese_prevalente': frequenza, 'paesi_distinti': len(c),
                       'quota_paese_prevalente': frequenza / len(gruppo),
                       'trasferimenti_interni': interno[j]})
    sintesi = pd.DataFrame(record)
    membri = pd.DataFrame([{'club_id': i, 'nome': g.nodes[i]['nome'], 'paese': paese.get(i, ''),
                            'core_number': core[i], 'comunita': appartenenza[i]}
                           for i in sorted(g)])
    membri.to_csv(RIS / 'strutture_club.csv', index=False, encoding='utf-8-sig')
    sintesi.to_csv(RIS / 'sintesi_comunita.csv', index=False, encoding='utf-8-sig')
    righe += ['\nCOMUNITÀ', f'Numero comunità: {len(gruppi)}', f'Modularità: {q:.8f}',
              f'Trasferimenti interni: {sum(interno.values())} ({sum(interno.values())/totale:.2%})',
              f'Trasferimenti esterni: {totale-sum(interno.values())}',
              f'Club con più paesi osservati: {ambigui}', f'Club senza paese: {n-len(set(g)&set(paese))}',
              f'Quota aggregata del paese prevalente per comunità: {sintesi.club_paese_prevalente.sum()/n:.2%}',
              sintesi.to_string(index=False)]
    # Rappresentiamo tutte le comunità; se molte, mostriamo le prime 20 nella figura.
    vis = sintesi.head(20)
    fig, ax = plt.subplots(figsize=(10, max(4, .36*len(vis)+2)))
    ax.barh([f'C{r.comunita} – {r.paese_prevalente}' for r in vis.itertuples()], vis.club)
    ax.invert_yaxis()
    ax.set(title=f'Dimensione delle {len(vis)} maggiori comunità', xlabel='Numero di club')
    salva(fig, 'dimensione_comunita.png')
    # Grafo aggregato delle comunità: non cambia il modello originale dei club.
    # Mostriamo solo flussi esterni fra le 15 maggiori comunità e i 25 più intensi.
    ids = list(sintesi.comunita.head(15))
    h = nx.DiGraph()
    h.add_nodes_from(ids)
    legami = sorted(((a,b,w) for (a,b),w in flussi.items() if a != b and a in ids and b in ids),
                    key=lambda x: (-x[2], x[0], x[1]))[:25]
    h.add_weighted_edges_from(legami)
    fig, ax = plt.subplots(figsize=(10, 8))
    pos = nx.circular_layout(h)
    dimensioni = dict(zip(sintesi.comunita, sintesi.club))
    sizes = [350 + 1600*dimensioni[i]/max(dimensioni.values()) for i in h]
    nx.draw_networkx_nodes(h, pos, node_size=sizes, node_color='#3979b5', ax=ax)
    nx.draw_networkx_labels(h, pos, labels={i:f'C{i}' for i in h}, font_color='white', ax=ax)
    if legami:
        nx.draw_networkx_edges(h, pos, width=[.5+3*d['weight']/legami[0][2] for _,_,d in h.edges(data=True)],
                               node_size=sizes, arrows=True, connectionstyle='arc3,rad=0.12', alpha=.65, ax=ax)
    ax.set_title(f'Flussi tra le {len(ids)} maggiori comunità ({len(legami)} archi mostrati)')
    ax.axis('off')
    salva(fig, 'rete_comunita.png')
    report = '\n'.join(righe) + '\n'
    (RIS / 'analisi_comunita.txt').write_text(report, encoding='utf-8')
    print(report)
    print('Analisi delle strutture e comunità completata.')


if __name__ == '__main__':
    main()

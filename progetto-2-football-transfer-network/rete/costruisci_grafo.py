"""Costruzione e verifica del grafo orientato e pesato dei trasferimenti."""
from pathlib import Path
import pandas as pd
import networkx as nx

RADICE = Path(__file__).resolve().parents[1]
DATI = RADICE / 'dati'
RETE = RADICE / 'rete'
RISULTATI = RADICE / 'risultati'


def main():
    # 1. Gli ID sono stringhe: identificano entità, non quantità.
    estremi = ['source_club_id', 'target_club_id']
    trasferimenti = pd.read_csv(DATI / 'trasferimenti_puliti.csv',
                                usecols=estremi, dtype='string', encoding='utf-8-sig')
    club = pd.read_csv(DATI / 'club.csv', dtype='string', encoding='utf-8-sig')
    if trasferimenti.isna().any().any() or club[['club_id', 'club_name']].isna().any().any():
        raise ValueError('Valori mancanti negli estremi o nell’anagrafica.')
    if club['club_id'].duplicated().any():
        raise ValueError('ID duplicati nell’anagrafica.')
    if trasferimenti[estremi[0]].eq(trasferimenti[estremi[1]]).any():
        raise ValueError('Self-loop residui: controllare il preprocessing.')
    ids = set(trasferimenti[estremi[0]]) | set(trasferimenti[estremi[1]])
    if ids != set(club['club_id']):
        raise ValueError('Anagrafica ed estremi dei trasferimenti non coincidono.')

    # 2. Ogni coppia ordinata distinta genera un arco; la frequenza è il peso.
    coppie = trasferimenti.groupby(estremi).size()
    grafo = nx.DiGraph()
    grafo.add_nodes_from((i, {'nome': n}) for i, n in
                        club[['club_id', 'club_name']].itertuples(index=False, name=None))
    grafo.add_weighted_edges_from((a, b, int(p)) for (a, b), p in coppie.items())

    # 3. Controlli di conservazione: non imponiamo i risultati preliminari.
    somma = sum(d['weight'] for _, _, d in grafo.edges(data=True))
    if (grafo.number_of_nodes() != len(ids) or grafo.number_of_edges() != len(coppie)
            or somma != len(trasferimenti) or nx.number_of_selfloops(grafo) != 0):
        raise ValueError('Il grafo non conserva correttamente i dati di ingresso.')

    # 4. GraphML conserva orientamento, attributi e pesi senza dipendere da pickle.
    RETE.mkdir(exist_ok=True)
    RISULTATI.mkdir(exist_ok=True)
    percorso = RETE / 'rete_trasferimenti.graphml'
    nx.write_graphml(grafo, percorso)
    riletto = nx.read_graphml(percorso)
    if (not riletto.is_directed() or riletto.is_multigraph()
            or dict(riletto.nodes(data=True)) != dict(grafo.nodes(data=True))
            or {(a,b): d['weight'] for a,b,d in riletto.edges(data=True)} !=
               {(a,b): d['weight'] for a,b,d in grafo.edges(data=True)}):
        raise ValueError('Errore nella verifica del file GraphML.')

    # 5. Riepilogo diagnostico; le analisi strutturali approfondite seguiranno.
    righe = [
        f'Nodi: {grafo.number_of_nodes()}',
        f'Archi: {grafo.number_of_edges()}',
        f'Somma pesi: {somma}',
        f'Self-loop: {nx.number_of_selfloops(grafo)}',
        f'Componenti debolmente connesse: {nx.number_weakly_connected_components(grafo)}',
        f'Componenti fortemente connesse: {nx.number_strongly_connected_components(grafo)}',
        f'Peso minimo: {min(coppie)}', f'Peso massimo: {max(coppie)}',
        'Verifica salvataggio e rilettura GraphML: OK',
        'File prodotto: rete/rete_trasferimenti.graphml',
    ]
    report = '\n'.join(righe) + '\n'
    print(report)
    (RISULTATI / 'verifica_grafo.txt').write_text(report, encoding='utf-8')


if __name__ == '__main__':
    main()

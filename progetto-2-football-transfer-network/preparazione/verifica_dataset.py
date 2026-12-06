"""Verifica esplorativa del CSV originale, senza modificarlo."""
from pathlib import Path
import sys
import pandas as pd
import networkx as nx

RADICE = Path(__file__).resolve().parents[1]
CSV = RADICE / 'dati' / 'football_transfers_data.csv'
REPORT = RADICE / 'risultati' / 'verifica_dataset.txt'


def analizza():
    # 1. Lettura rigorosa: non sostituiamo silenziosamente caratteri non validi.
    df = pd.read_csv(CSV, encoding='utf-8-sig', low_memory=False,
                     dtype={'source_club_id': 'string', 'target_club_id': 'string',
                            'player_id': 'string', 'transfer_key': 'string'})
    print(f'1. DIMENSIONI: {len(df)} righe, {len(df.columns)} colonne')
    print('\n2. TIPI E VALORI MANCANTI')
    print(pd.DataFrame({'tipo': df.dtypes.astype(str), 'mancanti': df.isna().sum(),
                        'percentuale': (df.isna().mean()*100).round(2)}).to_string())
    print('\n3. DUPLICATI')
    print('Righe identiche oltre la prima:', df.duplicated().sum())
    chiavi = df['transfer_key'].dropna()
    print('Chiavi mancanti:', df['transfer_key'].isna().sum())
    print('Chiavi ripetute oltre la prima:', chiavi.duplicated().sum())
    print('Righe con chiave ripetuta:', chiavi.duplicated(keep=False).sum())
    print('\n4. COPERTURA TEMPORALE (anche eventuali anni mancanti)')
    print(df['year'].value_counts(dropna=False).sort_index().to_string())
    # 5. Uniamo le osservazioni dei club per controllare identita e attributi.
    club = pd.concat([df[[f'{lato}_club_id', f'{lato}_club', f'{lato}_country']]
                      .set_axis(['id', 'nome', 'paese'], axis=1)
                      for lato in ['source', 'target']], ignore_index=True)
    club['id'] = club['id'].str.strip().replace('', pd.NA)
    coppie = club.dropna(subset=['id', 'nome']).drop_duplicates(['id', 'nome'])
    nomi = coppie.groupby('id')['nome'].agg(list)
    multipli = nomi[nomi.str.len() > 1]
    print('\n5. IDENTITA DEI CLUB')
    print('ID distinti:', club['id'].nunique())
    print('Osservazioni senza ID:', club['id'].isna().sum())
    print('ID con piu denominazioni:', len(multipli))
    print(multipli.head(15).to_string())
    omonimi = coppie.groupby('nome')['id'].nunique()
    print('Nomi associati a piu ID:', (omonimi > 1).sum())
    print('ID non composti da sole cifre:', club.loc[club['id'].notna() & ~club['id'].str.fullmatch(r'\d+', na=False), 'id'].value_counts().head(20).to_string())
    # 6. Segnali di anomalie: non sono criteri automatici di esclusione.
    pattern = r'without club|free agent|retired|unknown|career break|unattached|no club|^-$'
    sospetti = club[club['nome'].str.contains(pattern, case=False, na=False, regex=True)]
    print('\n6. POSSIBILI ENTITA NON SOCIETARIE (da verificare)')
    print(sospetti.groupby(['id','nome'], dropna=False).size().to_string())
    print('\n7. CODIFICA DEI NOMI (campioni, non correzioni)')
    print('Primi nomi:', df['player_name'].head(5).tolist())
    for col in ['player_name', 'source_club', 'target_club', 'current_club', 'last_club']:
        valori = df[col].dropna().astype(str)
        sosp = valori[valori.str.contains(r'Ã.|Â.|â€|�', regex=True)]
        print(f'{col}: {len(sosp)} occorrenze sospette; esempi: {sosp.drop_duplicates().head(5).tolist()}')
    print('\n8. TIPOLOGIE DI TRASFERIMENTO')
    fee = df['fee'].astype('string').str.strip().str.lower()
    categoria = pd.Series('altro / importo da interpretare', index=df.index, dtype='string')
    categoria[fee.str.contains('loan', na=False)] = 'prestito (altra dicitura)'
    categoria[fee.str.startswith('end of loan', na=False)] = 'rientro da prestito'
    categoria[fee.eq('loan transfer').fillna(False)] = 'prestito'
    categoria[fee.eq('free transfer').fillna(False)] = 'trasferimento gratuito'
    categoria[fee.isna() | fee.eq('').fillna(False)] = 'mancante'
    print(categoria.value_counts().to_string())
    print('Dicitura fee piu frequenti:')
    print(df['fee'].value_counts(dropna=False).head(25).to_string())
    # 9. Grafo diagnostico: nessuna deduplicazione, nessun filtro semantico.
    estremi = df[['source_club_id', 'target_club_id']].copy()
    for col in estremi:
        estremi[col] = estremi[col].str.strip().replace('', pd.NA)
    validi = estremi.dropna()
    loop = validi['source_club_id'].eq(validi['target_club_id'])
    print('\n9. GRAFO PRELIMINARE PER ID')
    print('Righe senza almeno un estremo:', len(df)-len(validi))
    print('Trasferimenti con stesso ID ai due estremi:', loop.sum())
    pesi = validi.groupby(['source_club_id','target_club_id']).size()
    g = nx.DiGraph()
    g.add_weighted_edges_from((a,b,int(w)) for (a,b),w in pesi.items())
    print('Nodi:', g.number_of_nodes())
    print('Archi (self-loop inclusi):', g.number_of_edges())
    print('Self-loop distinti:', nx.number_of_selfloops(g))
    print('Somma pesi:', g.size(weight='weight'))
    print('Componenti debolmente connesse:', nx.number_weakly_connected_components(g))
    print('Componenti fortemente connesse:', nx.number_strongly_connected_components(g))
    assert g.size(weight='weight') == len(validi), 'Somma pesi incoerente'
    print('\n10. CONFRONTO CON I VALORI PRELIMINARI (non imposti)')
    print('Differenza nodi rispetto a 1531:', g.number_of_nodes()-1531)
    print('Differenza archi rispetto a 70069:', g.number_of_edges()-70069)
    print('Differenza WCC rispetto a 1:', nx.number_weakly_connected_components(g)-1)


if __name__ == '__main__':
    # Un solo report testuale, oltre all output del terminale.
    import io
    from contextlib import redirect_stdout
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        analizza()
    testo = buffer.getvalue()
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(testo, encoding='utf-8')
    # La console potrebbe avere una codifica diversa dal report UTF-8.
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(errors='backslashreplace')
    print(testo)
    print(f'Report salvato in: {REPORT}')

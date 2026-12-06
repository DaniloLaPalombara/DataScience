"""Preprocessing e analisi esplorativa dei trasferimenti, senza alterare il CSV originale."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RADICE = Path(__file__).resolve().parents[1]
DATI = RADICE / 'dati'
RISULTATI = RADICE / 'risultati'
COLONNE = ['transfer_key', 'player_id', 'year', 'season', 'transfer_period',
           'source_club_id', 'source_club', 'source_country', 'source_league',
           'target_club_id', 'target_club', 'target_country', 'target_league', 'fee']


def main():
    # 1. Leggiamo solo le variabili pertinenti, preservando gli identificativi.
    df = pd.read_csv(DATI / 'football_transfers_data.csv', encoding='utf-8-sig',
                     usecols=COLONNE, dtype={c: 'string' for c in
                     ['transfer_key', 'player_id', 'source_club_id', 'target_club_id']})
    RISULTATI.mkdir(exist_ok=True)
    # Non applichiamo nuove regole di pulizia in modo silenzioso.
    for c in ['source_club_id', 'target_club_id', 'source_club', 'target_club', 'transfer_key']:
        if df[c].isna().any() or df[c].astype('string').str.strip().eq('').any():
            raise ValueError(f'Valori mancanti o vuoti in {c}: verificare il dataset.')
    if df['transfer_key'].duplicated().any():
        raise ValueError('Chiavi duplicate: verificare prima di procedere.')

    # 2. Escludiamo esclusivamente i trasferimenti verso lo stesso club.
    loop = df['source_club_id'].eq(df['target_club_id'])
    esclusi = df.loc[loop]
    puliti = df.loc[~loop].copy()
    print('Record esclusi (stesso club):')
    print(esclusi.to_string(index=False))

    # 3. Scegliamo il nome piu frequente per ID, con spareggi deterministici.
    estremi = pd.concat([
        puliti[['source_club_id', 'source_club']].set_axis(['club_id', 'club_name'], axis=1),
        puliti[['target_club_id', 'target_club']].set_axis(['club_id', 'club_name'], axis=1)
    ], ignore_index=True)
    nomi = estremi.value_counts(['club_id', 'club_name']).rename('frequenza').reset_index()
    nomi['lunghezza'] = nomi['club_name'].str.len()
    club = (nomi.sort_values(['club_id', 'frequenza', 'lunghezza', 'club_name'],
                            ascending=[True, False, False, True])
            .drop_duplicates('club_id')[['club_id', 'club_name']])

    # 4. Controlli di conservazione: ogni riga valida contribuisce a una coppia.
    coppie = puliti.groupby(['source_club_id', 'target_club_id']).size()
    assert len(puliti) + len(esclusi) == len(df)
    assert int(coppie.sum()) == len(puliti)
    assert not puliti['source_club_id'].eq(puliti['target_club_id']).any()
    print(f'\nRecord originali: {len(df)}')
    print(f'Record esclusi: {len(esclusi)}')
    print(f'Record validi: {len(puliti)}')
    print(f'Club distinti: {len(club)}')
    print(f'Coppie orientate distinte: {len(coppie)}')
    print(f'Somma frequenze: {int(coppie.sum())}')

    # 5. Salviamo dati intermedi riproducibili e anagrafica dei nodi.
    puliti.to_csv(DATI / 'trasferimenti_puliti.csv', index=False, encoding='utf-8-sig')
    club.to_csv(DATI / 'club.csv', index=False, encoding='utf-8-sig')

    # 6. Due grafici descrittivi, senza introdurre analisi temporali predittive.
    anni = puliti.groupby('year').size().sort_index()
    fee = puliti['fee'].astype('string').str.strip().str.lower()
    categoria = pd.Series('Altro / importo non classificato', index=puliti.index, dtype='string')
    categoria.loc[fee.str.contains('loan', na=False)] = 'Prestiti (incluse altre diciture)'
    categoria.loc[fee.str.startswith('end of loan', na=False)] = 'Rientri da prestito'
    categoria.loc[fee.eq('free transfer').fillna(False)] = 'Trasferimenti gratuiti'
    categoria.loc[fee.isna() | fee.eq('').fillna(False)] = 'Mancante'
    tipi = categoria.value_counts()
    assert int(anni.sum()) == int(tipi.sum()) == len(puliti)
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.bar(anni.index, anni.values, color='#356b9a')
    ax.set(title='Trasferimenti registrati per anno', xlabel='Anno', ylabel='Numero di trasferimenti')
    ax.set_xticks(anni.index)
    ax.tick_params(axis="x", labelrotation=45)
    ax.grid(axis='y', alpha=.2)
    fig.tight_layout()
    fig.savefig(RISULTATI / 'trasferimenti_per_anno.png', dpi=180)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(10, 5))
    tipi = tipi.sort_values()
    ax.barh(tipi.index, tipi.values, color='#258577')
    ax.bar_label(ax.containers[0], padding=4)
    ax.set_xlim(0, max(tipi.values) * 1.2)
    ax.set(title='Tipologie di trasferimento registrate', xlabel='Numero di trasferimenti')
    fig.tight_layout()
    fig.savefig(RISULTATI / 'tipologie_trasferimenti.png', dpi=180)
    plt.close(fig)
    print('\nTrasferimenti per anno:\n', anni.to_string())
    print('\nTipologie di trasferimento:\n', tipi.to_string())
    print('\nFile prodotti: dati/trasferimenti_puliti.csv, dati/club.csv, risultati/*.png (due grafici).')


if __name__ == '__main__':
    main()

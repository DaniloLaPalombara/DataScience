"""Preprocessing e analisi esplorativa dei trasferimenti, senza alterare il CSV originale."""
from pathlib import Path
import sys
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RADICE = Path(__file__).resolve().parents[1]
# Il modulo condiviso è nella radice; funziona anche eseguendo lo script direttamente.
sys.path.insert(0, str(RADICE))
from stile_grafici import COLORI, configura, intero, percentuale, intestazione, nota, asse_interi, salva
DATI = RADICE / 'dati'
RISULTATI = RADICE / 'risultati'
COLONNE = ['transfer_key', 'player_id', 'year', 'season', 'transfer_period',
           'source_club_id', 'source_club', 'source_country', 'source_league',
           'target_club_id', 'target_club', 'target_country', 'target_league', 'fee']


def grafico_anni(anni, percorso):
    """Una barra per anno: evidenziamo il massimo, senza modificare i conteggi."""
    configura()
    fig, ax = plt.subplots(figsize=(11.4, 5.9))
    massimo = anni.idxmax()
    ax.bar(anni.index, anni.values, width=.72,
           color=[COLORI['arancione'] if anno == massimo else COLORI['blu'] for anno in anni.index])
    ax.set_ylim(0, max(anni.values) * 1.18)
    ax.set_xticks(anni.index)
    ax.tick_params(axis='x', labelrotation=55, labelsize=9.5)
    ax.set(xlabel='Anno del trasferimento', ylabel='Numero di trasferimenti')
    asse_interi(ax)
    ax.grid(axis='y')
    # Evidenziamo primo anno, massimo e ultimo anno con il valore effettivo.
    for anno in dict.fromkeys([anni.index[0], massimo, anni.index[-1]]):
        ax.annotate(intero(anni.loc[anno]), (anno, anni.loc[anno]),
                    xytext=(0, 5), textcoords='offset points', ha='center',
                    weight='bold', fontsize=10,
                    color=COLORI['arancione'] if anno == massimo else COLORI['testo'])
    intestazione(fig, 'Trasferimenti registrati per anno',
                 f'Dataset pulito | {anni.index.min()}–{anni.index.max()} | {intero(anni.sum())} movimenti validi')
    ax.text(.015, .96, 'Arancione: anno con più trasferimenti registrati',
            transform=ax.transAxes, va='top', fontsize=10, color=COLORI['grigio'])
    fig.subplots_adjust(left=.115, right=.97, top=.80, bottom=.26)
    nota(fig, 'Ogni barra conta i movimenti validi registrati nell’anno, inclusi prestiti e rientri.\n'
              'La copertura della fonte può variare: i conteggi non misurano da soli la crescita del mercato mondiale.')
    salva(fig, percorso)


def grafico_tipologie(tipi, anni, percorso):
    """Le categorie restano quelle ricavate dal campo fee; colori con significato."""
    configura()
    totale = int(tipi.sum())
    colori_tipi = {
        'Trasferimenti gratuiti': COLORI['blu'],
        'Altro / importo non classificato': COLORI['grigio'],
        'Prestiti (incluse altre diciture)': COLORI['arancione'],
        'Rientri da prestito': COLORI['petrolio'],
        'Mancante': COLORI['ocra'],
    }
    etichette = [str(x).replace('Altro / importo non classificato', 'Altro / importo\nnon classificato')
                 .replace('Prestiti (incluse altre diciture)', 'Prestiti (incluse\naltre diciture)') for x in tipi.index]
    fig, ax = plt.subplots(figsize=(11.4, 5.9))
    barre = ax.barh(etichette, tipi.values, height=.64,
                    color=[colori_tipi.get(x, COLORI['grigio']) for x in tipi.index])
    ax.bar_label(barre, labels=[f'{intero(v)}  ({percentuale(100*v/totale, 2)})' for v in tipi.values],
                 padding=6, fontsize=10.5, color=COLORI['testo'])
    ax.set_xlim(0, max(tipi.values) * 1.40)
    ax.set_xlabel('Numero di trasferimenti')
    ax.tick_params(axis='y', length=0)
    ax.spines['left'].set_visible(False)
    asse_interi(ax, 'x')
    ax.grid(axis='x')
    prestiti = sum(int(tipi.get(c, 0)) for c in ('Prestiti (incluse altre diciture)', 'Rientri da prestito'))
    intestazione(fig, 'Tipologie di trasferimento registrate',
                 f'Dataset pulito | {anni.index.min()}–{anni.index.max()} | categorie ricavate dal campo fee')
    fig.text(.06, .815, f'Prestiti e rientri: {intero(prestiti)} movimenti ({percentuale(100*prestiti/totale, 2)} del totale)',
             fontsize=11, weight='bold', color=COLORI['testo'])
    fig.subplots_adjust(left=.30, right=.97, top=.75, bottom=.21)
    nota(fig, f'Percentuali calcolate sui {intero(totale)} movimenti validi; conteggi e quote riportati accanto alle barre.\n'
              'La categoria «Altro» comprende anche importi ignoti: non identifica soltanto cessioni a pagamento.')
    salva(fig, percorso)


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
    tipi = tipi.sort_values()
    grafico_anni(anni, RISULTATI / 'trasferimenti_per_anno.png')
    grafico_tipologie(tipi, anni, RISULTATI / 'tipologie_trasferimenti.png')
    print('\nTrasferimenti per anno:\n', anni.to_string())
    print('\nTipologie di trasferimento:\n', tipi.to_string())
    print('\nFile prodotti: dati/trasferimenti_puliti.csv, dati/club.csv, risultati/*.png (due grafici).')


if __name__ == '__main__':
    main()

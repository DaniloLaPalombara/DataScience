"""Integrazione E-R e funzioni di analisi, indipendenti dall'interfaccia."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATI = ROOT / 'dati' / 'elaborati'
ASSETS = ROOT / 'assets'
COLORI = {'red-bull':'#3671C6','ferrari':'#E80020','mclaren':'#FF8000',
          'mercedes':'#27F4D2','aston-martin':'#229971','alpine':'#FF87BC',
          'williams':'#64C4FF','rb':'#6692FF','kick-sauber':'#52E252','haas':'#B6BABD'}


def carica_dati(cartella=DATI):
    """Legge i quattro CSV e verifica chiavi, cardinalità e tipi."""
    cartella = Path(cartella)
    g, p, s, r = (pd.read_csv(cartella / f'{nome}.csv') for nome in
                  ('gare', 'piloti', 'scuderie', 'risultati'))
    chiave = ['raceId', 'driverId', 'sessionType']
    for t in (g, p, s):
        if t.id.isna().any() or not t.id.is_unique:
            raise ValueError('Chiave primaria anagrafica non valida')
    if r[chiave].isna().any().any() or r.duplicated(chiave).any():
        raise ValueError('Chiave composta RISULTATO non valida')
    for fk, t in [('raceId', g), ('driverId', p), ('constructorId', s)]:
        if not r[fk].isin(t.id).all():
            raise ValueError(f'Chiave esterna non valida: {fk}')
    if not r.sessionType.isin(['GP', 'SPRINT']).all():
        raise ValueError('Sessione non riconosciuta')
    # Conversione esplicita: bool("false") sarebbe True, quindi non va usato.
    for c in ['polePosition', 'fastestLap']:
        valori = r[c].astype('string').str.strip().str.lower()
        if not valori.dropna().isin(['true','false','1','0']).all():
            raise ValueError(f'Valore booleano non valido: {c}')
        r[c] = valori.map({'true':True,'false':False,'1':True,'0':False}).astype('boolean')
    for c in ['points','positionNumber','gridPositionNumber','laps','pitStops','positionsGained']:
        r[c] = pd.to_numeric(r[c], errors='raise')
    # Il numero di giri del vincitore/gara è distinto dai giri del pilota.
    g = g.rename(columns={'id':'raceId','laps':'giri_gara'})
    g['date'] = pd.to_datetime(g.date, errors='raise')
    g['sprintRaceDate'] = pd.to_datetime(g.sprintRaceDate, errors='raise')
    p = p.rename(columns={'id':'driverId','name':'pilota'})
    s = s.rename(columns={'id':'constructorId','name':'scuderia'})
    d = (r.merge(g, on='raceId', validate='many_to_one')
          .merge(p, on='driverId', validate='many_to_one')
          .merge(s, on='constructorId', validate='many_to_one'))
    if len(d) != len(r):
        raise ValueError('Il join ha alterato il numero di risultati')
    d = d[d.year.eq(2024)].copy()
    d['ordine_sessione'] = d.sessionType.map({'SPRINT':0,'GP':1})
    d['data_sessione'] = d.date.where(d.sessionType.eq('GP'), d.sprintRaceDate)
    if d.data_sessione.isna().any():
        raise ValueError('Data sessione mancante')
    return d.sort_values(['round','ordine_sessione','positionNumber']).reset_index(drop=True)


def filtra(d, intervallo, sessioni):
    return d.loc[d['round'].between(*intervallo) & d.sessionType.isin(sessioni)].copy()


def indicatori(d, gp_selezionato=True):
    """Solo i punti mancanti diventano zero nella somma; GP non disponibili = None."""
    gp = d[d.sessionType.eq('GP')]
    k = {'Punti totali': d.points.fillna(0).sum()}
    disponibili = gp_selezionato and not gp.empty
    k.update({'Vittorie GP': int(gp.positionNumber.eq(1).sum()) if disponibili else None,
              'Podi GP': int(gp.positionNumber.between(1,3).sum()) if disponibili else None,
              'Pole position GP': int(gp.polePosition.sum()) if disponibili else None,
              'Posizione media GP': gp.positionNumber.mean() if disponibili else None,
              'Ritiri GP': int(gp.positionText.eq('DNF').sum()) if disponibili else None})
    return k


def classifica(d, entita, gp_selezionato=True):
    """Ranking competitivo calcolato prima delle selezioni dei profili."""
    id_col, nome = colonne(entita)
    righe = []
    for (ident, label), gruppo in d.groupby([id_col,nome]):
        righe.append({id_col:ident, nome:label, **indicatori(gruppo,gp_selezionato)})
    t = pd.DataFrame(righe, columns=[id_col,nome,*indicatori(d).keys()])
    t['Posizione'] = t['Punti totali'].rank(method='min',ascending=False).astype('Int64')
    return t.sort_values(['Posizione',nome]).reset_index(drop=True)


def colonne(entita):
    if entita == 'pilota': return 'driverId','pilota'
    if entita == 'scuderia': return 'constructorId','scuderia'
    raise ValueError('Entità non riconosciuta')


def colori(d, entita):
    """Piloti multi-scuderia: grigio neutro, senza attribuzione arbitraria."""
    _, nome = colonne(entita)
    return {n: COLORI.get(g.constructorId.iloc[0], '#B6BABD') if g.constructorId.nunique()==1
            else '#E5E7EB' for n,g in d.groupby(nome)}


def cumulata(d, entita, calendario=None):
    """Griglia soggetti × sessioni, anche quando il soggetto non ha partecipato.
    Lo zero nelle celle della griglia significa nessun punto aggiunto, non un risultato inventato.
    """
    ident, nome = colonne(entita)
    calendario = d if calendario is None else calendario
    eventi = calendario[['round','ordine_sessione','sessionType','grandPrixName','data_sessione']].drop_duplicates().sort_values(['round','ordine_sessione'])
    soggetti = d[[ident,nome]].drop_duplicates()
    griglia = soggetti.merge(eventi, how='cross')
    punti = d.groupby([ident,'round','sessionType'],as_index=False).points.sum()
    t = griglia.merge(punti,on=[ident,'round','sessionType'],how='left',validate='one_to_one')
    t['points'] = t.points.fillna(0)
    t = t.sort_values([ident,'round','ordine_sessione'])
    t['Cumulata'] = t.groupby(ident).points.cumsum()
    t['Sessione'] = 'R'+t['round'].astype(str)+' · '+t.sessionType
    # Punto iniziale esplicito, precedente alla prima sessione selezionata.
    if not t.empty:
        base = t.groupby(ident,sort=False).head(1).copy()
        base['Sessione']='Inizio intervallo'; base['Cumulata']=0; base['points']=0
        base['round']=eventi['round'].min(); base['ordine_sessione']=-1
        base['grandPrixName']='Inizio intervallo'; base['sessionType']='—'; base['data_sessione']=pd.NaT
        t = pd.concat([base,t],ignore_index=True).sort_values(['round','ordine_sessione',ident])
    return t


def distribuzione(d, entita):
    _, nome = colonne(entita)
    return d.groupby([nome,'sessionType'],as_index=False).points.sum()


def contributi(d):
    """Il denominatore è il totale della scuderia, non il totale del pilota."""
    t = d.groupby(['constructorId','scuderia','driverId','pilota'],as_index=False).points.sum()
    tot = t.groupby('constructorId').points.transform('sum')
    t['Percentuale'] = t.points.div(tot.where(tot.ne(0))).mul(100)
    return t.sort_values(['scuderia','points'],ascending=[True,False])

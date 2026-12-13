"""Campione stratificato di sviluppo per controllare i filtri A e B.
Non salva il dataset finale; i CSV con testi rimangono in dati/ (ignorata da Git).
"""
from importlib import import_module
from hashlib import sha256
from pathlib import Path
import pandas as pd

analisi = import_module('01_analisi_dataset')
filtri = import_module('02_analisi_label_esplicite')
ROOT = Path(__file__).resolve().parent


def base_deduplicata():
    """Riproduce i passaggi dello script 02 senza alterarne le regole."""
    df = analisi.carica_dataset()
    n = df.groupby('ODINO')['COMPDESC'].nunique()
    df = df[df['ODINO'].isin(n[n == 1].index)]
    df = df[(df['PROD_TYPE'] == 'V') & df['COMPDESC'].isin(analisi.CLASSI)].copy()
    assert df['ODINO'].is_unique
    df['chiave'] = df['CDESCR'].map(filtri.normalizza)
    df = df[df['chiave'].ne('')].copy()
    conflitti = df.groupby('chiave')['COMPDESC'].transform('nunique').gt(1)
    return df[~conflitti].sort_values('ODINO', kind='stable').drop_duplicates('chiave').copy()


def riservato(odino):
    # Circa il 20% degli ID, assegnati in modo stabile prima della revisione.
    # Non è ancora il test definitivo: eventuali quasi duplicati andranno controllati.
    return int(sha256(('progetto4-v1:' + odino).encode()).hexdigest()[:8], 16) % 5 == 0


def main():
    percorso = ROOT / 'dati' / 'validazione_filtri.csv'
    if percorso.exists():
        print('Il campione esiste già: non lo sovrascrivo per conservare le annotazioni.')
        return
    df = base_deduplicata()
    df['riservato'] = df['ODINO'].map(riservato)
    print('Base deduplicata:', len(df), '| Riservati:', df['riservato'].sum())
    # Solo sviluppo: i testi riservati non vengono esportati né letti a mano.
    df = df[~df['riservato']].copy()
    regole_a = [p for lista in filtri.DIRETTI.values() for p in lista]
    regole_b = regole_a + [p for lista in filtri.COMPONENTI.values() for p in lista]
    a = filtri.compila(regole_a)
    b = filtri.compila(regole_b)
    ha = df['chiave'].str.contains(a)
    hb = df['chiave'].str.contains(b)
    df = df[df['chiave'].str.split().str.len().ge(20)].copy()
    # Tre gruppi disgiunti: B conserva, B elimina ma A conserva, A elimina.
    gruppi = [('Conservato B', ~hb, 8), ('Scartato solo B', hb & ~ha, 4), ('Scartato A', ha, 4)]
    campioni = []
    for classe in analisi.CLASSI:
        for nome, maschera, n in gruppi:
            candidati = df[maschera.reindex(df.index) & df['COMPDESC'].eq(classe)]
            c = candidati.sample(n=min(n, len(candidati)), random_state=42).copy()
            c['scenario'] = nome
            c['termini_b'] = c['chiave'].map(lambda testo: '; '.join(sorted(set(b.findall(testo)))))
            campioni.append(c)
    campione = pd.concat(campioni, ignore_index=True)
    # Campi di annotazione: vuoti, da compilare manualmente (si/no/incerto).
    for col in ['riferimento_esplicito', 'sintomo_informativo', 'label_plausibile', 'informazione_estraibile', 'note']:
        campione[col] = ''
    colonne = ['ODINO', 'COMPDESC', 'scenario', 'termini_b', 'CDESCR', 'riferimento_esplicito', 'sintomo_informativo', 'label_plausibile', 'informazione_estraibile', 'note']
    campione[colonne].to_csv(percorso, index=False, sep=';', encoding='utf-8-sig')
    print(pd.crosstab(campione['COMPDESC'], campione['scenario']).to_string())
    print('Campione:', len(campione), '| File locale:', percorso)
    print('Nessun dataset finale salvato.')


if __name__ == '__main__':
    main()

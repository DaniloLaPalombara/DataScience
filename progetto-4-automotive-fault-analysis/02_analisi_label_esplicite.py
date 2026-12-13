"""Confronto sperimentale dei filtri: non salva il dataset finale."""
from importlib import import_module
import re
import unicodedata
import pandas as pd

# Riutilizziamo la lettura gia verificata; import_module accetta il nome numerico.
audit = import_module('01_analisi_dataset')
CLASSI = audit.CLASSI

# A: nomi e varianti dirette; B: include anche sottocomponenti e sigle.
# Dizionari sperimentali, non esaustivi. Valgono per tutte le classi.
DIRETTI = {
    'ENGINE': [r'engines?'],
    'ELECTRICAL SYSTEM': [r'electrical', r'electric[ -]+systems?'],
    'POWER TRAIN': [r'power[ -]*trains?', r'drive[ -]*trains?', r'transmissions?', r'gear[ -]*box(?:es)?'],
    'STEERING': [r'steering'],
    'SERVICE BRAKES': [r'brak(?:e|es|ing)'],
    'AIR BAGS': [r'air[ -]*bags?'],
    'FUEL/PROPULSION SYSTEM': [r'fuel', r'propulsion'],
    'SUSPENSION': [r'suspensions?'],
}
COMPONENTI = {
    'ENGINE': [r'spark[ -]+plugs?', r'timing[ -]+(?:chains?|belts?)', r'cylinders?', r'pistons?', r'crankshafts?', r'camshafts?', r'turbochargers?'],
    'ELECTRICAL SYSTEM': [r'batter(?:y|ies)', r'alternators?', r'wiring', r'fuse(?:s|[ -]+box(?:es)?)?', r'relays?', r'ec[mu]', r'pcm'],
    'POWER TRAIN': [r'clutch(?:es)?', r'torque[ -]+converters?', r'drive[ -]*shafts?', r'differentials?', r'transfer[ -]+cases?', r'cvt'],
    'STEERING': [r'tie[ -]+rods?', r'rack[ -]+and[ -]+pinion', r'eps'],
    'SERVICE BRAKES': [r'abs', r'calipers?', r'master[ -]+cylinders?', r'rotors?'],
    'AIR BAGS': [r'srs', r'inflators?'],
    'FUEL/PROPULSION SYSTEM': [r'gas[ -]+tanks?', r'gasoline[ -]+pumps?', r'injectors?', r'evap'],
    'SUSPENSION': [r'shock[ -]+absorbers?', r'struts?', r'control[ -]+arms?', r'ball[ -]+joints?', r'coil[ -]+springs?', r'sway[ -]+bars?'],
}

def normalizza(testo):
    # Chiave per confronti: non sovrascrive il testo originale.
    testo = unicodedata.normalize('NFKC', testo).casefold()
    testo = re.sub(r'[\u2010-\u2015\u2212]', '-', testo)
    return ' '.join(testo.split())

def compila(regole):
    # Confini di parola: abs non deve coincidere con absolute.
    return re.compile(r'\b(?:' + '|'.join(regole) + r')\b')

def conteggi(df):
    return df['COMPDESC'].value_counts().reindex(CLASSI, fill_value=0)

def tabella(df, scenari):
    # Tutti gli scenari sono confrontati con la stessa base deduplicata.
    t = pd.DataFrame({'Base': conteggi(df)})
    for nome, maschera in scenari.items():
        t[nome] = conteggi(df[maschera])
    t.loc['TOTALE'] = t.sum()
    print(t.to_string())

def main():
    df = audit.carica_dataset()
    # Prima tutte le categorie per ODINO, poi veicoli e otto classi.
    n = df.groupby('ODINO')['COMPDESC'].nunique()
    df = df[df['ODINO'].isin(n[n == 1].index)]
    df = df[(df['PROD_TYPE'] == 'V') & df['COMPDESC'].isin(CLASSI)].copy()
    if df['ODINO'].duplicated().any():
        raise ValueError('ODINO non univoci')
    print('\n=== 1. DEDUPLICAZIONE SIMULATA ===')
    print('Candidati:', len(df))
    df['chiave'] = df['CDESCR'].map(normalizza)
    vuoti = df['chiave'].eq('')
    print('Testi vuoti dopo normalizzazione:', int(vuoti.sum()))
    df = df[~vuoti].copy()
    # Eliminiamo tutti i testi discordanti, non scegliamo una label arbitraria.
    conflitti = df.groupby('chiave')['COMPDESC'].transform('nunique').gt(1)
    print('Gruppi discordanti:', df.loc[conflitti, 'chiave'].nunique())
    print('Record in gruppi discordanti:', int(conflitti.sum()))
    prima = conteggi(df)
    df = df[~conflitti].sort_values('ODINO', kind='stable').copy()
    duplicati = df['chiave'].duplicated()
    print('Duplicati coerenti eccedenti:', int(duplicati.sum()))
    df = df[~duplicati].copy()
    print(pd.DataFrame({'Prima': prima, 'Dopo': conteggi(df)}).to_string())
    print('Base deduplicata:', len(df))
    print('\n=== 2. MENZIONI ESPLICITE ===')
    # Il filtro non usa mai la label vera della singola descrizione.
    regole_a = [p for lista in DIRETTI.values() for p in lista]
    regole_b = regole_a + [p for lista in COMPONENTI.values() for p in lista]
    a = df['chiave'].str.contains(compila(regole_a), na=False)
    b = df['chiave'].str.contains(compila(regole_b), na=False)
    tabella(df, {'Senza A': ~a, 'Senza B': ~b})
    print('Menzioni A:', int(a.sum()), 'Menzioni B:', int(b.sum()))
    print('\nMenzioni dirette della propria categoria (solo diagnostica):')
    for classe in CLASSI:
        testi = df.loc[df['COMPDESC'] == classe, 'chiave']
        m = testi.str.contains(compila(DIRETTI[classe]), na=False).sum()
        print(f'{classe}: {m}/{len(testi)} ({100*m/len(testi):.2f}%)')
    print('\n=== 3. SOGLIE DI LUNGHEZZA ===')
    # Segmenti separati da spazi, non ancora tokenizzazione linguistica.
    lunghezze = df['chiave'].str.split().str.len()
    tabella(df, {f'>={n}': lunghezze.ge(n) for n in (10, 20, 30)})
    print('\n=== 4. SCENARI COMBINATI ===')
    tabella(df, {f'{livello}+{n}': (~maschera) & lunghezze.ge(n)
                 for livello, maschera in (('A', a), ('B', b)) for n in (10, 20, 30)})
    print('\nAudit terminato. Nessun dataset finale salvato.')

if __name__ == '__main__':
    main()

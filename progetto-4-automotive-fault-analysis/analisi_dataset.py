"""Analisi esplorativa NHTSA e verifica dei criteri di selezione del corpus.

Condivide con il preprocessing le funzioni di lettura, normalizzazione e
selezione. Esporta campioni locali per la revisione qualitativa dei filtri.
"""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import re
import unicodedata
import pandas as pd

# Percorsi relativi allo script: funziona anche da altre directory.
ROOT = Path(__file__).resolve().parent
ARCHIVIO = ROOT / "dati" / "originali" / "COMPLAINTS_RECEIVED_2020-2024.zip"
NOME_FILE = "COMPLAINTS_RECEIVED_2020-2024.txt"

CLASSI = ["ENGINE", "ELECTRICAL SYSTEM", "POWER TRAIN", "STEERING",
          "SERVICE BRAKES", "AIR BAGS", "FUEL/PROPULSION SYSTEM", "SUSPENSION"]
# Indici Python (da zero), ricavati da CMPL.txt (posizioni 1, 2, 12, 17, 20, 46).
COLONNE = {"CMPLID": 0, "ODINO": 1, "COMPDESC": 11,
           "LDATE": 16, "CDESCR": 19, "PROD_TYPE": 45}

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

# Lunghezza minima scelta confrontando le soglie di 10, 20 e 30 segmenti.
SOGLIA = 20
# Estensioni emerse dalla revisione del primo campione di sviluppo.
# Evitiamo parole ambigue isolate (break, motor, sensor, gear, recall).
AGGIUNTE = {
    'ENGINE': [r'(?:motor|engine)[ -]+blocks?'],
    'ELECTRICAL SYSTEM': [],
    'POWER TRAIN': [r'shifter[ -]+(?:cables?|switch(?:es)?|mechanisms?)',
                    r'awd[ -]+modules?'],
    'STEERING': [r'power[ -]+steer[ -]+motors?'],
    'SERVICE BRAKES': [r'breaks?[ -]+(?:fluid|hoses?|pads?|pedals?|lines?)',
                       r'(?:front|rear|my|the)[ -]+breaks[ -]+(?:failed|fail|stopped|went|locked|gave|are|were|do|did|pads?)'],
    'AIR BAGS': [r'ocs[ -]+sensors?', r'(?:passenger[ -]+)?seat[ -]+occupancy[ -]+sensors?'],
    'FUEL/PROPULSION SYSTEM': [r'purge[ -]+valves?'],
    'SUSPENSION': [r'(?:front|rear)[ -]+(?:left[ -]+|right[ -]+)?shocks?',
                   r'shock[ -]+replacement', r'sub[ -]*frames?', r'track[ -]+bars?'],
}

# Indicatori diagnostici, NON criteri di eliminazione: la presenza di recall
# non implica che la descrizione sia priva di un sintomo.
RECALL = re.compile(r'\b(?:recalls?|recall[ -]+notices?)\b')


def carica_dataset():
    """Legge lo ZIP, controlla ogni riga e conserva solo sei colonne."""
    righe = []
    errori_campi = errori_utf8 = 0
    with ZipFile(ARCHIVIO) as archivio:
        with archivio.open(NOME_FILE) as file:
            for riga in file:
                # Separiamo solo sui TAB: i campi vuoti non devono sparire.
                try:
                    campi = riga.decode("utf-8").rstrip("\r\n").split("\t")
                except UnicodeDecodeError:
                    errori_utf8 += 1
                    continue
                if len(campi) != 51:
                    errori_campi += 1
                    continue
                righe.append(tuple(campi[i] for i in COLONNE.values()))
    print(f"Righe con numero errato di campi: {errori_campi}")
    print(f"Righe non decodificabili in UTF-8: {errori_utf8}")
    # Non ignoriamo silenziosamente anomalie in una diversa versione del file.
    if errori_campi or errori_utf8:
        raise ValueError("Il tracciato non coincide con la versione attesa: verificare CMPL.txt.")
    return pd.DataFrame(righe, columns=list(COLONNE))


def riepilogo(nome, df):
    print(f"{nome}: {len(df)} record, {df['ODINO'].nunique()} ODINO distinti")


def normalizza(testo):
    """Costruisce una chiave testuale uniforme per i confronti."""
    # NFKC e casefold uniformano le varianti Unicode e le maiuscole;
    # trattini e spazi sono resi coerenti senza eliminare numeri o negazioni.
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


def seleziona_candidati(df):
    """Seleziona le segnalazioni single-label prima dei filtri su prodotto e classe."""
    # Contare prima tutte le categorie evita di trasformare una segnalazione
    # multi-label in single-label solo perché alcune categorie sono escluse.
    n = df.groupby('ODINO')['COMPDESC'].nunique()
    single = df[df['ODINO'].isin(n[n == 1].index)]
    veicoli = single[single['PROD_TYPE'].eq('V')]
    candidati = veicoli[veicoli['COMPDESC'].isin(CLASSI)].copy()
    return single, veicoli, candidati


def base_deduplicata(candidati=None):
    """Selezione strutturale e deduplicazione comuni ad analisi e preprocessing."""
    if candidati is None:
        dati = carica_dataset()
        _, _, candidati = seleziona_candidati(dati)
    df = candidati.copy()
    if df['ODINO'].duplicated().any():
        raise ValueError('ODINO non univoci')
    print('\n=== 1. DEDUPLICAZIONE SIMULATA ===')
    print('Candidati:', len(df))
    df['chiave'] = df['CDESCR'].map(normalizza)
    vuoti = df['chiave'].eq('')
    print('Testi vuoti dopo normalizzazione:', int(vuoti.sum()))
    df = df[~vuoti].copy()
    # Testi uguali con categorie diverse non hanno un riferimento univoco.
    # Eliminiamo l'intero gruppo; per i duplicati coerenti conserviamo il primo ID.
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
    return df


def riservato(odino):
    # Circa il 20% degli ID, assegnati in modo stabile prima della revisione.
    # Non è ancora il test definitivo: eventuali quasi duplicati andranno controllati.
    return int(sha256(('progetto4-v1:' + odino).encode()).hexdigest()[:8], 16) % 5 == 0


def analisi_iniziale(df):
    """Controlla integrità, periodo, prodotti, categorie e lunghezza dei testi."""
    print("\n=== 1. INTEGRITA DEL DATASET ===")
    riepilogo("Originale", df)
    print("CMPLID duplicati:", df["CMPLID"].duplicated().sum())
    for colonna in ["ODINO", "COMPDESC", "CDESCR"]:
        print(f"{colonna} vuoti:", df[colonna].str.strip().eq("").sum())

    print("\n=== 2. PERIODO E PRODOTTI ===")
    date = pd.to_datetime(df["LDATE"], format="%Y%m%d", errors="coerce")
    print("Date non valide o mancanti:", date.isna().sum())
    print("Intervallo:", date.min(), "-", date.max())
    print(date.dt.year.value_counts(dropna=False).sort_index().to_string())
    print("Tipi prodotto:")
    print(df["PROD_TYPE"].replace("", "(vuoto)").value_counts().to_string())

    print("\n=== 3. SIMULAZIONE FILTRI STRUTTURALI ===")
    # Prima contiamo tutte le categorie per segnalazione (anche quelle esterne
    # alle otto classi); il valore vuoto resta distinto, come nell'audit iniziale.
    gruppi = df.groupby("ODINO")["COMPDESC"]
    numero_classi = gruppi.nunique()
    print("ODINO con piu categorie:", numero_classi.gt(1).sum())
    print("ODINO ripetuti con un solo valore:", ((gruppi.size() > 1) & (numero_classi == 1)).sum())
    single, veicoli, candidati = seleziona_candidati(df)
    riepilogo("Un solo valore di categoria", single)
    riepilogo("Veicoli", veicoli)
    riepilogo("Otto classi candidate", candidati)
    confronto = pd.DataFrame({
        "Originali": df["COMPDESC"].value_counts().reindex(CLASSI, fill_value=0),
        "Candidati": candidati["COMPDESC"].value_counts().reindex(CLASSI, fill_value=0),
    })
    print(confronto.to_string())

    print("\n=== 4. ANALISI PRELIMINARE DEI TESTI ===")
    lunghezze = candidati["CDESCR"].map(lambda testo: len(testo.encode("utf-8").split()))
    print(lunghezze.describe(percentiles=[.05, .10, .50]).to_string())
    # Diagnostica preliminare sui byte UTF-8: distingue le ripetizioni prima
    # della normalizzazione Unicode usata nella deduplicazione definitiva.
    chiavi = candidati["CDESCR"].map(lambda testo: testo.encode("utf-8").strip().lower())
    dimensioni = chiavi.value_counts()
    label_per_testo = candidati["COMPDESC"].groupby(chiavi).nunique()
    print("Descrizioni ripetute eccedenti:", chiavi.duplicated().sum())
    print("Gruppi di descrizioni ripetute:", dimensioni.gt(1).sum())
    print("Gruppi con label discordanti:", label_per_testo.gt(1).sum())
    return candidati


def analisi_filtri(df):
    """Confronta i dizionari A e B e le soglie di lunghezza."""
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


def campione_filtri(base):
    """Esporta il campione qualitativo del primo confronto sullo sviluppo."""
    percorso = ROOT / 'dati' / 'validazione_filtri.csv'
    if percorso.exists():
        print('Il campione esiste già: non lo sovrascrivo per conservare le annotazioni.')
        return
    df = base.copy()
    df['riservato'] = df['ODINO'].map(riservato)
    print('Base deduplicata:', len(df), '| Riservati:', df['riservato'].sum())
    # Solo sviluppo: i testi riservati non vengono esportati né letti a mano.
    df = df[~df['riservato']].copy()
    regole_a = [p for lista in DIRETTI.values() for p in lista]
    regole_b = regole_a + [p for lista in COMPONENTI.values() for p in lista]
    a = compila(regole_a)
    b = compila(regole_b)
    ha = df['chiave'].str.contains(a)
    hb = df['chiave'].str.contains(b)
    df = df[df['chiave'].str.split().str.len().ge(20)].copy()
    # Tre gruppi disgiunti: B conserva, B elimina ma A conserva, A elimina.
    gruppi = [('Conservato B', ~hb, 8), ('Scartato solo B', hb & ~ha, 4), ('Scartato A', ha, 4)]
    campioni = []
    for classe in CLASSI:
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


def verifica_estensioni(base):
    """Valuta la copertura delle estensioni e prepara un secondo campione."""
    df = base.copy()
    riservati = df['ODINO'].map(riservato)
    print('Base deduplicata:', len(df), '| Riservati (non analizzati):', int(riservati.sum()))
    df = df.loc[~riservati].copy()
    # Tutti i confronti successivi riguardano il solo insieme di sviluppo.
    regole_b = [p for d in (DIRETTI, COMPONENTI) for lista in d.values() for p in lista]
    aggiunte = [p for lista in AGGIUNTE.values() for p in lista]
    b = compila(regole_b)
    extra = compila(aggiunte)
    lunghezza = df['chiave'].str.split().str.len().ge(SOGLIA)
    base_b = df.loc[lunghezza & ~df['chiave'].str.contains(b)].copy()
    colpiti = base_b['chiave'].str.contains(extra)
    esclusi = base_b.loc[colpiti].copy()
    conservati = base_b.loc[~colpiti].copy()
    conservati['menzione_recall'] = conservati['chiave'].str.contains(RECALL)
    print('\n=== CONFRONTO SUL SOLO SVILUPPO ===')
    tab = pd.DataFrame({'B+20': conteggi(base_b),
                        'Esclusi extra': conteggi(esclusi),
                        'B esteso+20': conteggi(conservati),
                        'Con recall': conteggi(conservati[conservati['menzione_recall']])})
    tab.loc['TOTALE'] = tab.sum()
    print(tab.to_string())
    print('\nCorrispondenze delle aggiunte (possono sovrapporsi):')
    for classe, regole in AGGIUNTE.items():
        if regole:
            print(classe, int(base_b['chiave'].str.contains(compila(regole)).sum()))
    # Nuovo campione indipendente da quello usato per definire le aggiunte.
    # Escludiamo gli ID del primo campione per non ripetere la stessa revisione.
    vecchio = ROOT / 'dati' / 'validazione_filtri.csv'
    if not vecchio.exists():
        raise FileNotFoundError('Generare prima il campione dei filtri.')
    id_vecchi = pd.read_csv(vecchio, sep=';', encoding='utf-8-sig', dtype={'ODINO': str})['ODINO']
    gruppi = []
    for classe in CLASSI:
        for nome, fonte, n in [('Conservato B esteso', conservati, 8), ('Escluso da aggiunte', esclusi, 4)]:
            c = fonte[fonte['COMPDESC'].eq(classe) & ~fonte['ODINO'].isin(id_vecchi)]
            c = c.sample(n=min(n, len(c)), random_state=43).copy()
            c['scenario'] = nome
            c['termini_extra'] = c['chiave'].map(lambda t: '; '.join(sorted(set(extra.findall(t)))))
            gruppi.append(c)
    campione = pd.concat(gruppi, ignore_index=True)
    for col in ['riferimento_esplicito', 'sintomo_informativo', 'label_plausibile', 'informazione_estraibile', 'note']:
        campione[col] = ''
    colonne = ['ODINO', 'COMPDESC', 'scenario', 'termini_extra', 'CDESCR', 'riferimento_esplicito', 'sintomo_informativo', 'label_plausibile', 'informazione_estraibile', 'note']
    percorso = ROOT / 'dati' / 'validazione_filtri_estesi.csv'
    if not percorso.exists():
        campione[colonne].to_csv(percorso, sep=';', encoding='utf-8-sig', index=False)
    else:
        print('CSV esistente: non sovrascrivo le annotazioni.')
    print('\nCampione nuovo:', len(campione), '| File locale:', percorso)
    print(pd.crosstab(campione['COMPDESC'], campione['scenario']).to_string())
    print('Nessun corpus finale salvato; nessun testo riservato analizzato.')


def main():
    df = carica_dataset()
    candidati = analisi_iniziale(df)
    base = base_deduplicata(candidati)
    analisi_filtri(base)
    campione_filtri(base)
    verifica_estensioni(base)
    print('Analisi completata. Dataset definitivo non modificato.')


if __name__ == '__main__':
    main()

"""Rappresentazioni testuali e mascheramento lessicale per la classificazione.

Il confronto BoW/TF-IDF apprende il vocabolario soltanto dal training.
Il CSV comune ai due task non viene modificato dal mascheramento.
"""
from pathlib import Path
import re
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.model_selection import train_test_split

BASE = Path(__file__).resolve().parent
DATI = BASE / 'dati' / 'elaborati'
SEED = 42
# Stessa tokenizzazione e stesso vocabolario per un confronto controllato.
# La punteggiatura separa i token, ma non viene rimossa dal CSV comune ai due task.
PARAMETRI = dict(lowercase=False, token_pattern=r'(?u)\b\w+\b',
                 ngram_range=(1, 1), min_df=2, stop_words=None)


def carica_split(df=None):
    """Split deterministico e stratificato dello sviluppo; riservato escluso."""
    if df is None:
        df = carica_dataset()
    assert len(df) == 17603 and df['ODINO'].is_unique
    assert set(df['partizione']) == {'sviluppo', 'riservato'}
    sviluppo = df.loc[df['partizione'].eq('sviluppo')].copy()
    assert len(sviluppo) == 13974
    # Ordinamento per rendere lo split indipendente dall'ordine delle righe.
    sviluppo = sviluppo.sort_values('ODINO').reset_index(drop=True)
    train, val = train_test_split(sviluppo, test_size=0.20,
                                  random_state=SEED, stratify=sviluppo['COMPDESC'])
    assert set(train['ODINO']).isdisjoint(val['ODINO'])
    assert train['COMPDESC'].nunique() == val['COMPDESC'].nunique() == 8
    return train, val


def crea_vettorizzatori():
    """Crea BoW a conteggi e TF-IDF con normalizzazione L2 e IDF smussato."""
    return {'BoW': CountVectorizer(**PARAMETRI),
            'TF-IDF': TfidfVectorizer(**PARAMETRI, norm='l2', smooth_idf=True,
                                     sublinear_tf=False)}


def rappresenta(train, val):
    """Adatta i vettorizzatori al training e confronta le matrici sparse."""
    print(f'Training: {len(train)} | Validazione: {len(val)} | Riservato non vettorizzato: 3629')
    print(pd.concat([train.COMPDESC.value_counts().rename('Training'),
                     val.COMPDESC.value_counts().rename('Validazione')], axis=1).to_string())
    righe = []
    vocabolari = []
    matrici = {}
    for nome, vett in crea_vettorizzatori().items():
        # Fit apprende vocabolario e, per TF-IDF, IDF solo dal training.
        X_train = vett.fit_transform(train['testo'])
        X_val = vett.transform(val['testo'])
        vocabolari.append(vett.vocabulary_)
        matrici[nome] = (vett, X_train, X_val)
        for insieme, X in [('training', X_train), ('validazione', X_val)]:
            n, p = X.shape
            righe.append(dict(rappresentazione=nome, insieme=insieme,
                              documenti=n, feature=p, non_zero=X.nnz,
                              sparsita_pct=100*(1-X.nnz/(n*p)),
                              vettori_vuoti=int((X.getnnz(axis=1)==0).sum())))
    # Il confronto isola il peso delle feature, non la scelta del vocabolario.
    assert vocabolari[0] == vocabolari[1], 'Vocabolari differenti'
    riepilogo = pd.DataFrame(righe)
    print('\n=== RAPPRESENTAZIONI ===')
    print(riepilogo.to_string(index=False, float_format=lambda x: f'{x:.4f}'))
    riepilogo.to_csv(DATI / 'riepilogo_rappresentazione.csv', sep=';', index=False)
    print('Vocabolario identico: OK | Dataset invariato.')
    return matrici


def carica_dataset():
    return pd.read_csv(DATI / 'dataset_preprocessing.csv', sep=';',
                       encoding='utf-8-sig', dtype=str, keep_default_na=False)


def crea_tfidf(max_ngram):
    """Crea TF-IDF con unigrammi oppure unigrammi e bigrammi."""
    parametri = dict(PARAMETRI, ngram_range=(1, max_ngram))
    return TfidfVectorizer(**parametri, norm='l2', smooth_idf=True,
                           sublinear_tf=False)

# Termini individuati esaminando i coefficienti del modello sulla fase di
# sviluppo. Alcuni sono ambigui: il mascheramento è un test di sensibilità,
# non garantisce di rimuovere tutti gli indizi relativi ai componenti.
TERMINI = {
    'AIR BAGS': [r'head[ -]*rests?', r'restraints?', r'clock[ -]*springs?', r'air[ -]*bag[es]*'],
    'ELECTRICAL SYSTEM': [r'cameras?', r'screens?', r'radios?', r'modules?', r'ignition', r'displays?'],
    'ENGINE': [r'radiators?', r'motors?', r'cams?', r'valves?', r'manifolds?', r'gaskets?', r'turbos?'],
    'FUEL/PROPULSION SYSTEM': [r'gas', r'gasoline', r'tanks?', r'throttles?', r'pumps?', r'propane'],
    'POWER TRAIN': [r'gears?', r'shifters?', r'axles?', r'ptu', r'4wd'],
    'SERVICE BRAKES': [r'break(?:s|ing)?', r'pedals?', r'brak(?:e|es|ing)'],
    'STEERING': [r'steer(?:s|ed|ing)?', r'stearing', r'racks?', r'power assist'],
    'SUSPENSION': [r'frames?', r'springs?', r'shocks?', r'tires?', r'tyres?'],
}
PATTERN = re.compile(r'\b(?:' + '|'.join(p for gruppo in TERMINI.values() for p in gruppo) + r')\b', re.IGNORECASE)
MASK = '__component_mask__'
ANALIZZATORE = crea_tfidf(2).build_analyzer()


def maschera(testo):
    """Segnaposto unico, indipendente dalla categoria."""
    return PATTERN.sub(MASK, testo)


def analizzatore_mascherato(testo):
    # Tokenizziamo dopo la sostituzione e scartiamo gli n-grammi col segnaposto.
    # In questo modo non creiamo bigrammi tra parole prima non adiacenti.
    return [g for g in ANALIZZATORE(maschera(testo)) if MASK not in g]


def crea_tfidf_mascherato():
    """Crea TF-IDF con analizzatore personalizzato per lo scenario mascherato."""
    return TfidfVectorizer(analyzer=analizzatore_mascherato, token_pattern=None,
                           min_df=2, norm='l2', smooth_idf=True, sublinear_tf=False)


def main():
    rappresenta(*carica_split())


if __name__ == '__main__':
    main()

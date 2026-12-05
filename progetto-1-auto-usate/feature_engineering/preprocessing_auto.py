"""Preprocessing definitivo AY/BO: dati grezzi, split per VIN e feature sparse.
Le trasformazioni sono apprese esclusivamente sul training (o sul training del fold).
Le strategie sperimentali sono conservate nel branch integrale, non in questo modulo.
"""
import csv
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler
from analisi.utilita_analisi import normalizza_condition

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
SOGLIA = 5
COLONNE_CATEGORICHE = ['make', 'model', 'body', 'transmission', 'state', 'trim']
# L'ordine della matrice storica include il cambio, rimosso solo dopo la codifica.
VARIABILI_CATEGORICHE = ['make', 'marca_modello', 'body', 'transmission', 'state', 'marca_modello_trim']
NOMI_NUMERICHE = ['eta_veicolo', 'log_odometer', 'condition_score', 'odometer_sospetto',
                  'condition_mancante', 'percorrenza_annua', 'eta_quadrato', 'eta_condizione']
NUMERO_NUMERICHE = len(NOMI_NUMERICHE)
INDICE_ETA, INDICE_CONDIZIONE, INDICE_QUADRATO, INDICE_INTERAZIONE = 0, 2, 6, 7
CATEGORIA_MANCANTE = '__MANCANTE__'
CATEGORIA_RARA = '__RARA_O_SCONOSCIUTA__'

# 1. Conversioni utilizzate sia nella regressione sia nel clustering.
def numero_o_nan(valore):
    valore = valore.strip()
    return float(valore) if valore else np.nan


def converti_condition(codice):
    return normalizza_condition(codice, np.nan, 'Codice condition non riconosciuto: {codice}')


def individua_percorrenze_sospette(percorrenze):
    return (percorrenze == 1) | (percorrenze == 999999)

def estrai_anno_vendita(data):
    """Estrae l'anno dalla data originale di vendita."""
    data = data.strip()
    risultato = re.match('^(\\d{4}-\\d{2}-\\d{2})(?:$|[T ])', data)
    if risultato:
        data_convertita = datetime.strptime(risultato.group(1), '%Y-%m-%d')
        return data_convertita.year
    risultato = re.match('^[A-Za-z]{3}\\s+([A-Za-z]{3})\\s+(\\d{1,2})\\s+(\\d{4})(?:\\s|$)', data)
    if risultato:
        mesi = {'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6, 'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12}
        mese_testuale = risultato.group(1).lower()
        if mese_testuale not in mesi:
            raise ValueError(f'Mese non riconosciuto: {data}')
        giorno = int(risultato.group(2))
        mese = mesi[mese_testuale]
        anno = int(risultato.group(3))
        data_convertita = datetime(anno, mese, giorno)
        return data_convertita.year
    raise ValueError(f'Formato della data non riconosciuto: {data}')

def normalizza_categoria(valore):
    """Normalizza una denominazione categorica."""
    valore = valore.strip()
    if valore == '':
        return None
    return valore.casefold()

def costruisci_categorie_composte(dati):
    """Costruisce categorie basate su più variabili."""
    marca_modello = np.empty(len(dati['make']), dtype=object)
    marca_modello_trim = np.empty(len(dati['make']), dtype=object)
    for indice, (marca, modello, trim) in enumerate(zip(dati['make'], dati['model'], dati['trim'])):
        if marca is None or modello is None:
            marca_modello[indice] = None
        else:
            marca_modello[indice] = (marca, modello)
        if marca is None or modello is None or trim is None:
            marca_modello_trim[indice] = None
        else:
            marca_modello_trim[indice] = (marca, modello, trim)
    dati['marca_modello'] = marca_modello
    dati['marca_modello_trim'] = marca_modello_trim
    return dati

# 2. Preparazione deterministica delle numeriche grezze, senza apprendere statistiche.
def prepara_dati_base(X):
    originale = X[:, :3]
    base = originale.copy()
    sospette = individua_percorrenze_sospette(base[:, 1])
    base[sospette, 1] = np.nan
    return np.column_stack([base, sospette.astype(float), np.isnan(originale[:, 2]).astype(float), X[:, 3]])


def trasforma_feature(X):
    """Dopo l'imputazione: otto feature della configurazione finale N."""
    assert np.isfinite(X).all()
    anno_modello, percorrenza, condizione, sospetto, mancante, anno_vendita = X.T
    assert (percorrenza >= 0).all()
    eta = anno_vendita - anno_modello
    return np.column_stack([eta, np.log1p(percorrenza), condizione, sospetto, mancante,
                            percorrenza / np.maximum(eta, 1), eta ** 2, eta * condizione])


# 3. Codifica delle categorie: frequenza minima, mancanti e sconosciuti.
def serializza_categoria(valore):
    """Converte una categoria in una stringa univoca."""
    if valore is None:
        return CATEGORIA_MANCANTE
    return 'categoria:' + json.dumps(valore, ensure_ascii=False)

class EncoderCategorieRare(BaseEstimator, TransformerMixin):
    """Gestisce categorie rare, mancanti e sconosciute."""

    def __init__(self, soglia=20):
        self.soglia = soglia

    def fit(self, X, y=None):
        """Apprende le categorie dal training del fold."""
        X = np.asarray(X, dtype=object)
        self.n_features_in_ = X.shape[1]
        self.categorie_frequenti_ = []
        categorie_encoder = []
        for indice in range(X.shape[1]):
            conteggi = Counter((valore for valore in X[:, indice] if valore != CATEGORIA_MANCANTE))
            frequenti = {valore for valore, numero in conteggi.items() if numero >= self.soglia}
            self.categorie_frequenti_.append(frequenti)
            categorie = sorted(frequenti | {CATEGORIA_MANCANTE, CATEGORIA_RARA})
            categorie_encoder.append(categorie)
        X_raggruppato = self.raggruppa(X)
        self.encoder_ = OneHotEncoder(categories=categorie_encoder, handle_unknown='ignore', sparse_output=True, dtype=np.float64)
        self.encoder_.fit(X_raggruppato)
        return self

    def raggruppa(self, X):
        """Applica il raggruppamento già appreso."""
        risultato = np.asarray(X, dtype=object).copy()
        assert risultato.shape[1] == len(self.categorie_frequenti_)
        for indice, frequenti in enumerate(self.categorie_frequenti_):
            risultato[:, indice] = [valore if valore == CATEGORIA_MANCANTE or valore in frequenti else CATEGORIA_RARA for valore in risultato[:, indice]]
        return risultato

    def transform(self, X):
        """Produce la rappresentazione One-Hot sparsa."""
        X_raggruppato = self.raggruppa(X)
        return self.encoder_.transform(X_raggruppato)

def prepara_matrice(X_numerico, dati_categorici):
    """Unisce le informazioni numeriche e categoriche."""
    X_base = prepara_dati_base(X_numerico)
    numero_colonne = X_base.shape[1] + len(VARIABILI_CATEGORICHE)
    X = np.empty((len(X_base), numero_colonne), dtype=object)
    X[:, :6] = X_base
    for indice, nome in enumerate(VARIABILI_CATEGORICHE, start=6):
        X[:, indice] = [serializza_categoria(valore) for valore in dati_categorici[nome]]
    assert X.shape == (len(X_base), 6 + len(VARIABILI_CATEGORICHE))
    return X

def crea_preprocessore():
    numeriche = make_pipeline(SimpleImputer(strategy='median'),
                              FunctionTransformer(trasforma_feature, validate=True), StandardScaler())
    # Manteniamo il ColumnTransformer originale e la stessa disposizione sparse.
    return ColumnTransformer([('numeriche', numeriche, list(range(6))),
                              ('categoriche', EncoderCategorieRare(SOGLIA), list(range(6, 12)))],
                             remainder='drop', sparse_threshold=1.0)


# 4. Centratura dei termini derivati. L'inversione dello scaler iniziale
# riproduce esattamente il percorso numerico del modello storico.
def recupera_numeriche_originali(matrice, preprocessore):
    """Recupera le feature prima della standardizzazione."""
    scaler = None
    for trasformatore in preprocessore.named_transformers_.values():
        if hasattr(trasformatore, 'steps'):
            ultimo = trasformatore.steps[-1][1]
            if isinstance(ultimo, StandardScaler):
                scaler = ultimo
                break
    assert scaler is not None, 'StandardScaler numerico non trovato.'
    assert scaler.n_features_in_ == NUMERO_NUMERICHE
    numeriche_standardizzate = matrice[:, :NUMERO_NUMERICHE].toarray()
    numeriche_originali = scaler.inverse_transform(numeriche_standardizzate)
    assert np.isfinite(numeriche_originali).all()
    eta = numeriche_originali[:, INDICE_ETA]
    condizione = numeriche_originali[:, INDICE_CONDIZIONE]
    assert np.allclose(numeriche_originali[:, INDICE_QUADRATO], eta ** 2, rtol=1e-08, atol=1e-08), 'Termine quadratico originale non coerente.'
    assert np.allclose(numeriche_originali[:, INDICE_INTERAZIONE], eta * condizione, rtol=1e-08, atol=1e-08), 'Interazione originale non coerente.'
    return numeriche_originali

def centra_numeriche(X, media_eta, media_condizione):
    risultato = X.copy()
    eta = X[:, INDICE_ETA] - media_eta
    condizione = X[:, INDICE_CONDIZIONE] - media_condizione
    risultato[:, INDICE_QUADRATO] = eta ** 2
    risultato[:, INDICE_INTERAZIONE] = eta * condizione
    assert np.isfinite(risultato).all()
    return risultato


# 5. Rimozione delle dummy nulle e della categoria più frequente di ogni blocco.
def identifica_blocchi(preprocessore, matrice):
    """Individua le colonne associate a ciascuna variabile."""
    encoder = preprocessore.named_transformers_['categoriche']
    categorie = encoder.encoder_.categories_
    assert len(categorie) == len(VARIABILI_CATEGORICHE)
    blocchi = {}
    inizio = 0
    for nome, valori in zip(VARIABILI_CATEGORICHE, categorie):
        fine = inizio + len(valori)
        blocchi[nome] = {'inizio': inizio, 'fine': fine, 'categorie': valori}
        inizio = fine
    assert inizio == matrice.shape[1]
    return blocchi

def seleziona_dummy(matrice, blocchi):
    mantenute = []
    for nome, dati in blocchi.items():
        a, b = dati['inizio'], dati['fine']
        blocco = matrice[:, a:b]
        frequenze = np.asarray(blocco.sum(axis=0)).ravel()
        assert np.allclose(np.asarray(blocco.sum(axis=1)).ravel(), 1.)
        # Trasmissione esclusa nella configurazione AY; altre gerarchie mantenute.
        if nome == 'transmission':
            continue
        indici = np.flatnonzero(frequenze > 0)
        riferimento = int(np.argmax(frequenze))
        mantenute.extend((a + indici[indici != riferimento]).tolist())
    return np.asarray(mantenute, dtype=int)


def costruisci_matrice(numeriche, categoriche, ci):
    # La selezione di tutte le otto colonne è intenzionale: stesso formato CSR storico.
    matrice = hstack([numeriche[:, np.arange(8)], categoriche[:, ci]], format='csr')
    matrice.eliminate_zeros()
    assert np.isfinite(matrice.data).all()
    return matrice


# 6. Fit del preprocessing sul training, trasformazione del secondo insieme.
def prepara(Xtr, Xva, mmr_tr, mmr_va):
    p = crea_preprocessore()
    a, b = p.fit_transform(Xtr), p.transform(Xva)
    na, nb = recupera_numeriche_originali(a, p), recupera_numeriche_originali(b, p)
    eta, cond = na[:, INDICE_ETA].mean(), na[:, INDICE_CONDIZIONE].mean()
    scaler = StandardScaler()
    na = csr_matrix(scaler.fit_transform(centra_numeriche(na, eta, cond)))
    nb = csr_matrix(scaler.transform(centra_numeriche(nb, eta, cond)))
    ca, cb = a[:, 8:].tocsc(), b[:, 8:].tocsc()
    blocchi = identifica_blocchi(p, ca)
    ci = seleziona_dummy(ca, blocchi)
    aytr, ayva = costruisci_matrice(na, ca, ci), costruisci_matrice(nb, cb, ci)
    nomi_cat = [f'{k}={cat}' for k, v in blocchi.items() for cat in v['categorie']]
    nomi = NOMI_NUMERICHE + [nomi_cat[i] for i in ci]
    # BO è AY più il solo MMR standardizzato con statistiche del training.
    mmr_tr = np.asarray(mmr_tr, dtype=float).reshape(-1, 1)
    mmr_va = np.asarray(mmr_va, dtype=float).reshape(-1, 1)
    assert np.all(np.isfinite(mmr_tr) & (mmr_tr > 0))
    assert np.all(np.isfinite(mmr_va) & (mmr_va > 0))
    sm = StandardScaler()
    botr = hstack([aytr, csr_matrix(sm.fit_transform(mmr_tr))], format='csr')
    bova = hstack([ayva, csr_matrix(sm.transform(mmr_va))], format='csr')
    botr.eliminate_zeros(); bova.eliminate_zeros()
    stato = dict(preprocessore=p, scaler_numerico=scaler, media_eta=eta,
                 media_condizione=cond, indici_categorici=ci, scaler_mmr=sm,
                 nomi_AY=nomi, nomi_BO=nomi+['mmr'])
    return {'AY': (aytr, ayva), 'BO': (botr, bova)}, stato


# 7. Lettura unica del CSV e split cronologicamente non vincolato, per VIN.
def leggi_vendite(percorso):
    numeriche, prezzi, vin, mmr = [], [], [], []
    categorie = {nome: [] for nome in COLONNE_CATEGORICHE}
    with percorso.open(encoding='utf-8-sig', newline='') as file:
        for r in csv.DictReader(file):
            numeriche.append((numero_o_nan(r['year']), numero_o_nan(r['odometer']),
                              converti_condition(r['condition']), estrai_anno_vendita(r['saledate'])))
            prezzi.append(numero_o_nan(r['sellingprice']))
            vin.append(r['vin'].strip().upper())
            mmr.append(numero_o_nan(r['mmr']))
            for nome in categorie:
                categorie[nome].append(normalizza_categoria(r[nome]))
    y, gruppi, mmr = np.asarray(prezzi, dtype=float), np.asarray(vin, dtype=str), np.asarray(mmr, dtype=float)
    if not (np.isfinite(y) & (y >= 1)).all() or not (np.isfinite(mmr) & (mmr > 0)).all():
        raise ValueError('Prezzo o MMR non valido nel dataset di riferimento')
    if not np.all(gruppi != ''):
        raise ValueError('VIN mancante')
    X = prepara_matrice(np.asarray(numeriche, dtype=float),
                        costruisci_categorie_composte({k: np.asarray(v, dtype=object) for k,v in categorie.items()}))
    return X, y, gruppi, mmr


def dividi(gruppi):
    # Split sugli identificativi unici ordinati: le vendite dello stesso VIN restano unite.
    a, b = train_test_split(sorted(set(gruppi)), test_size=.2, random_state=SEED)
    a, b = set(a), set(b)
    assert not a.intersection(b)
    train = np.flatnonzero([v in a for v in gruppi])
    test = np.flatnonzero([v in b for v in gruppi])
    assert len(train) + len(test) == len(gruppi)
    return train, test

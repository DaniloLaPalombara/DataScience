"""Classificazione multiclasse delle segnalazioni NHTSA.

Gli esperimenti confrontano modelli, iperparametri e ablazione sullo sviluppo.
La valutazione finale riaddestra la configurazione selezionata e usa il test
riservato soltanto per misurare le prestazioni.
"""
import argparse
from itertools import product
from pathlib import Path
from hashlib import sha256
from time import perf_counter
import json
import sys
import warnings
import joblib
import pandas as pd
import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import (accuracy_score, precision_recall_fscore_support,
                             classification_report, confusion_matrix)
from threadpoolctl import threadpool_limits
import rappresentazione_testi as rep

BASE = Path(__file__).resolve().parent
DATASET = BASE / 'dati' / 'elaborati' / 'dataset_preprocessing.csv'
RISULTATI = BASE / 'risultati' / 'classificazione'
MODELLI = BASE / 'dati' / 'modelli'
# Configurazione scelta sulla validazione, prima di valutare il test.
CONFIG = dict(modello='LogisticRegression', max_ngram=2, class_weight='balanced', C=10.0)


def crea_modelli():
    """Nuove istanze a ogni esperimento; nessun riequilibrio iniziale."""
    return {
        'MultinomialNB': MultinomialNB(alpha=1.0),
        'LogisticRegression': LogisticRegression(C=1.0, solver='lbfgs',
                                                max_iter=2000, random_state=42),
        'LinearSVC': LinearSVC(C=1.0, dual='auto', max_iter=10000, random_state=42),
    }


def crea_modello(nome, C, peso):
    """Crea un classificatore con regolarizzazione C e pesi di classe scelti."""
    if nome == 'LinearSVC':
        return LinearSVC(C=C, class_weight=peso, dual='auto',
                         max_iter=10000, random_state=rep.SEED)
    if nome == 'LogisticRegression':
        return LogisticRegression(C=C, class_weight=peso, solver='lbfgs',
                                  max_iter=2000, random_state=rep.SEED)
    raise ValueError(f'Modello sconosciuto: {nome}')


def addestra(train, config, mascherato=False):
    """Adatta vettorizzatore e modello al training con la configurazione indicata."""
    vett = rep.crea_tfidf_mascherato() if mascherato else rep.crea_tfidf(config['max_ngram'])
    X = vett.fit_transform(train.testo)
    modello = crea_modello(config['modello'], config['C'], config['class_weight'])
    with warnings.catch_warnings():
        warnings.simplefilter('error', ConvergenceWarning)
        modello.fit(X, train.COMPDESC)
    return vett, modello


def confronto_iniziale(train, val, matrici_testi):
    """Confronta la baseline e i tre algoritmi con entrambe le rappresentazioni."""
    y_train, y_val = train['COMPDESC'], val['COMPDESC']
    labels = sorted(y_train.unique())
    RISULTATI.mkdir(parents=True, exist_ok=True)
    righe, dettagli, matrici = [], {}, {}

    def valuta(nome_rep, nome, modello, X_train, X_val):
        # Il classificatore vede solo training; la validazione serve al confronto.
        inizio = perf_counter()
        with warnings.catch_warnings(record=True) as avvisi:
            warnings.simplefilter('always', ConvergenceWarning)
            modello.fit(X_train, y_train)
        secondi = perf_counter() - inizio
        convergenza = not any(issubclass(a.category, ConvergenceWarning) for a in avvisi)
        for a in avvisi:
            print(f'Avviso {nome}: {a.message}', flush=True)
        pred = modello.predict(X_val)
        # Macro: ogni categoria ha lo stesso peso, anche se poco rappresentata.
        p, r, f, _ = precision_recall_fscore_support(y_val, pred, labels=labels,
                                                   average='macro', zero_division=0)
        _, _, fw, _ = precision_recall_fscore_support(y_val, pred, labels=labels,
                                                     average='weighted', zero_division=0)
        righe.append(dict(rappresentazione=nome_rep, modello=nome,
                          accuracy=accuracy_score(y_val, pred), precision_macro=p,
                          recall_macro=r, f1_macro=f, f1_weighted=fw,
                          fit_secondi=secondi, senza_avvisi_convergenza=convergenza))
        chiave = (nome_rep, nome)
        dettagli[chiave] = classification_report(y_val, pred, labels=labels,
                                                output_dict=True, zero_division=0)
        matrici[chiave] = confusion_matrix(y_val, pred, labels=labels)
        print(f'{nome_rep:7} {nome:24} | F1 macro: {f:.4f} | accuracy: {righe[-1]["accuracy"]:.4f}', flush=True)

    # Baseline: predice la classe più frequente nel training, senza feature.
    valuta('Nessuna', 'Baseline maggioritaria', DummyClassifier(strategy='most_frequent'),
           [[0]] * len(train), [[0]] * len(val))
    for nome_rep, (_, X_train, X_val) in matrici_testi.items():
        assert X_train.shape == (11179, 9229) and X_val.shape == (2795, 9229)
        for nome, modello in crea_modelli().items():
            valuta(nome_rep, nome, modello, X_train, X_val)

    tab = pd.DataFrame(righe).sort_values(['f1_macro', 'accuracy'], ascending=False)
    print('\n=== CONFRONTO VALIDAZIONE (non test) ===')
    print(tab.to_string(index=False, float_format=lambda x: f'{x:.4f}'))
    tab.to_csv(RISULTATI / 'confronto_classificatori.csv', sep=';', index=False)
    # Salviamo metriche per classe e matrici per tutte le configurazioni.
    righe_classi, righe_matrici = [], []
    for (rapp, nome), report in dettagli.items():
        for label in labels:
            righe_classi.append(dict(rappresentazione=rapp, modello=nome, categoria=label,
                                    **report[label]))
        for i, vera in enumerate(labels):
            for j, predetta in enumerate(labels):
                righe_matrici.append(dict(rappresentazione=rapp, modello=nome,
                                         vera=vera, predetta=predetta,
                                         conteggio=int(matrici[(rapp, nome)][i, j])))
    pd.DataFrame(righe_classi).to_csv(RISULTATI / 'metriche_per_classe.csv', sep=';', index=False)
    pd.DataFrame(righe_matrici).to_csv(RISULTATI / 'matrici_confusione.csv', sep=';', index=False)
    candidati = tab.loc[tab['senza_avvisi_convergenza'] & tab['rappresentazione'].ne('Nessuna')]
    if candidati.empty:
        raise RuntimeError('Nessun classificatore candidato senza avvisi di convergenza.')
    migliore = candidati.iloc[0]
    chiave = (migliore['rappresentazione'], migliore['modello'])
    print(f'\n=== MIGLIORE CONFIGURAZIONE INIZIALE: {chiave[0]} + {chiave[1]} ===')
    print(pd.DataFrame(dettagli[chiave]).T.to_string(float_format=lambda x: f'{x:.4f}'))
    print('\nMatrice di confusione (righe vere, colonne predette; ordine alfabetico):')
    print(pd.DataFrame(matrici[chiave], index=labels, columns=labels).to_string())
    print('\nDataset invariato. Test riservato non vettorizzato né valutato. Nessun modello finale salvato.')


def ottimizza(train, val, matrici_testi):
    """Seleziona gli iperparametri con macro F1 sulla validazione."""
    y_train, y_val = train['COMPDESC'], val['COMPDESC']
    labels = sorted(y_train.unique())
    RISULTATI.mkdir(parents=True, exist_ok=True)
    righe, dettagli = [], []
    migliore = None
    # Limitiamo i thread BLAS per evitare sovraccarico della CPU.
    with threadpool_limits(limits=2):
        for max_ngram in (1, 2):
            if max_ngram == 1:
                vett, X_train, X_val = matrici_testi['TF-IDF']
            else:
                vett = rep.crea_tfidf(max_ngram)
                X_train = vett.fit_transform(train['testo'])
                X_val = vett.transform(val['testo'])
            print(f'\nN-grammi 1-{max_ngram}: {X_train.shape[1]} feature', flush=True)
            # Griglia di 24 combinazioni totali: 2 ordini di n-grammi, 2 modelli,
            # 2 strategie di pesatura e 3 valori della regolarizzazione C.
            for nome, peso, C in product(('LinearSVC', 'LogisticRegression'),
                                         (None, 'balanced'), (0.1, 1.0, 10.0)):
                modello = crea_modello(nome, C, peso)
                inizio = perf_counter()
                with warnings.catch_warnings(record=True) as avvisi:
                    warnings.simplefilter('always', ConvergenceWarning)
                    modello.fit(X_train, y_train)
                secondi = perf_counter() - inizio
                convergenza = not any(issubclass(a.category, ConvergenceWarning) for a in avvisi)
                for avviso in avvisi:
                    print(f'Avviso {nome}: {avviso.message}', flush=True)
                pred = modello.predict(X_val)
                p, r, f, _ = precision_recall_fscore_support(y_val, pred, labels=labels,
                    average='macro', zero_division=0)
                _, _, fw, _ = precision_recall_fscore_support(y_val, pred, labels=labels,
                    average='weighted', zero_division=0)
                report = classification_report(y_val, pred, labels=labels,
                                               output_dict=True, zero_division=0)
                config = dict(modello=nome, max_ngram=max_ngram,
                              class_weight=peso or 'None', C=C)
                riga = dict(**config, feature=X_train.shape[1],
                            accuracy=accuracy_score(y_val, pred), precision_macro=p,
                            recall_macro=r, f1_macro=f, f1_weighted=fw,
                            fit_secondi=secondi, senza_avvisi_convergenza=convergenza)
                righe.append(riga)
                for label in labels:
                    dettagli.append(dict(**config, categoria=label, **report[label]))
                # Selezione su Macro F1, poi accuracy; ulteriore parità:
                # prima configurazione nell'ordine deterministico del ciclo.
                if convergenza and (migliore is None or
                   (f, riga['accuracy']) > (migliore[0]['f1_macro'], migliore[0]['accuracy'])):
                    migliore = (riga, report, confusion_matrix(y_val, pred, labels=labels),
                                modello, vett)
                print(f'{nome:19} peso={str(peso):8} C={C:4g} | F1 macro: {f:.4f} | accuracy: {riga["accuracy"]:.4f}', flush=True)
    assert len(righe) == 24
    if migliore is None:
        raise RuntimeError('Nessuna configurazione senza avvisi di convergenza.')
    tab = pd.DataFrame(righe).sort_values(['f1_macro', 'accuracy'], ascending=False, kind='stable')
    tab.to_csv(RISULTATI / 'confronto_ottimizzazione.csv', sep=';', index=False)
    pd.DataFrame(dettagli).to_csv(RISULTATI / 'metriche_ottimizzazione_per_classe.csv', sep=';', index=False)
    riga, report, matrice, modello, vett = migliore
    print('\n=== CONFRONTO VALIDAZIONE (24 configurazioni) ===')
    print(tab.to_string(index=False, float_format=lambda x: f'{x:.4f}'))
    print('\n=== MIGLIORE CONFIGURAZIONE CONVERGENTE ===')
    print(riga)
    print(pd.DataFrame(report).T.to_string(float_format=lambda x: f'{x:.4f}'))
    cm = pd.DataFrame(matrice, index=labels, columns=labels)
    print('\nMatrice di confusione (righe vere, colonne predette):')
    print(cm.to_string())
    cm.to_csv(RISULTATI / 'matrice_migliore_validazione.csv', sep=';', index_label='vera')
    # Coefficienti positivi: indizi di associazione con la classe, non causalità.
    # Servono a motivare il dizionario esplorativo del mascheramento lessicale.
    termini = vett.get_feature_names_out()
    righe_termini = []
    for i, label in enumerate(modello.classes_):
        indici = modello.coef_[i].argsort()[-15:][::-1]
        for j in indici:
            righe_termini.append(dict(categoria=label, termine=termini[j],
                                       coefficiente=float(modello.coef_[i, j])))
    pd.DataFrame(righe_termini).to_csv(RISULTATI / 'termini_migliore_validazione.csv', sep=';', index=False)
    # Salviamo solo i parametri, non il modello addestrato.
    config = {k: riga[k] for k in ('modello', 'max_ngram', 'class_weight', 'C')}
    (RISULTATI / 'configurazione_selezionata.json').write_text(
        json.dumps(config, indent=2), encoding='utf-8')
    print('\nDataset invariato. Test riservato non vettorizzato né valutato. Nessun modello finale salvato.')
    return config, vett, modello


def ablazione(train, val, config, vett_a, mod_a):
    """Confronta riferimento, sensibilità lessicale e riaddestramento mascherato."""
    if config != CONFIG:
        raise ValueError('Configurazione diversa dalla vincente verificata nello script 10.')
    assert not train.testo.str.contains(rep.MASK, regex=False).any()
    assert not val.testo.str.contains(rep.MASK, regex=False).any()
    train_mask = train.testo.map(rep.maschera)
    val_mask = val.testo.map(rep.maschera)
    cambiati = val_mask.ne(val.testo)
    print(f'Training mascherati: {train_mask.ne(train.testo).sum()}/{len(train)}', flush=True)
    print(f'Validazione mascherati: {cambiati.sum()}/{len(val)}', flush=True)
    copertura = pd.DataFrame({'categoria': val.COMPDESC, 'mascherato': cambiati}).groupby('categoria').mascherato.agg(['size','sum'])
    print(copertura.to_string(), flush=True)
    labels = sorted(train.COMPDESC.unique())
    righe, dettagli, predizioni = [], [], {}
    with threadpool_limits(limits=2):
        assert rep.MASK not in vett_a.vocabulary_
        vett_c, mod_c = addestra(train, config, mascherato=True)
        # A: riferimento; B: mascheramento solo in validazione con lo stesso
        # modello; C: riaddestramento con analizzatore mascherato in validazione.
        for nome, vett, modello, testi in [
            ('A_riferimento', vett_a, mod_a, val.testo),
            ('B_sensibilita', vett_a, mod_a, val_mask),
            ('C_riaddestramento', vett_c, mod_c, val.testo),
        ]:
            X = vett.transform(testi)
            pred = modello.predict(X)
            predizioni[nome] = pred
            report = classification_report(val.COMPDESC, pred, labels=labels, output_dict=True, zero_division=0)
            righe.append(dict(scenario=nome, feature=X.shape[1], accuracy=report['accuracy'],
                              precision_macro=report['macro avg']['precision'], recall_macro=report['macro avg']['recall'],
                              f1_macro=report['macro avg']['f1-score'], f1_weighted=report['weighted avg']['f1-score'],
                              accuracy_sottoinsieme_mascherato=accuracy_score(val.COMPDESC[cambiati], pred[cambiati.to_numpy()]),
                              vettori_vuoti=int((X.getnnz(axis=1)==0).sum())))
            dettagli.extend(dict(scenario=nome, categoria=l, **report[l]) for l in labels)
            pd.DataFrame(confusion_matrix(val.COMPDESC,pred,labels=labels),index=labels,columns=labels).to_csv(
                RISULTATI / f'matrice_ablazione_{nome}.csv', sep=';', index_label='vera')
    tab = pd.DataFrame(righe)
    print('\n=== ABLAZIONE LESSICALE (validazione) ===')
    print(tab.to_string(index=False,float_format=lambda x:f'{x:.4f}'))
    print('Predizioni cambiate A -> B:', int((predizioni['A_riferimento'] != predizioni['B_sensibilita']).sum()))
    dettaglio = pd.DataFrame(dettagli)
    print('\nF1 per classe:')
    print(dettaglio.pivot(index='categoria',columns='scenario',values='f1-score').to_string(float_format=lambda x:f'{x:.4f}'))
    tab.to_csv(RISULTATI / 'confronto_ablazione.csv',sep=';',index=False)
    dettaglio.to_csv(RISULTATI / 'metriche_ablazione_per_classe.csv',sep=';',index=False)
    copertura.to_csv(RISULTATI / 'copertura_ablazione.csv',sep=';')
    print('\nDataset invariato. Test riservato non vettorizzato né valutato. Nessun modello finale salvato.')


def valutazione_finale(df):
    """Riaddestra sullo sviluppo e valuta la configurazione fissata sul test."""
    # La configurazione è fissata: il test non partecipa alla sua selezione.
    assert len(df) == 17603 and df.ODINO.is_unique and df.testo.is_unique
    assert set(df.partizione) == {'sviluppo', 'riservato'}
    assert not df[['ODINO', 'testo', 'COMPDESC']].eq('').any().any()
    sviluppo = df[df.partizione.eq('sviluppo')].sort_values('ODINO')
    test = df[df.partizione.eq('riservato')].sort_values('ODINO')
    assert (len(sviluppo), len(test)) == (13974, 3629)
    labels = sorted(sviluppo.COMPDESC.unique())
    assert len(labels) == 8 and labels == sorted(test.COMPDESC.unique())
    assert set(sviluppo.ODINO).isdisjoint(test.ODINO)
    assert not df.testo.str.contains(rep.MASK, regex=False).any()
    print(f'Sviluppo: {len(sviluppo)} | Test riservato: {len(test)}', flush=True)
    print('Configurazione congelata: C_riaddestramento', CONFIG, flush=True)

    # La pipeline incorpora il mascheramento nel vettorizzatore: stesso
    # trattamento dei testi in addestramento e in predizione.
    pipeline = Pipeline([
        ('tfidf', rep.crea_tfidf_mascherato()),
        ('classificatore', crea_modello(CONFIG['modello'], CONFIG['C'], CONFIG['class_weight'])),
    ])
    with threadpool_limits(limits=2):
        inizio = perf_counter()
        with warnings.catch_warnings():
            warnings.simplefilter('error', ConvergenceWarning)
            pipeline.fit(sviluppo.testo, sviluppo.COMPDESC)
        secondi = perf_counter() - inizio
        # Il test viene trasformato solo DOPO il fit della pipeline.
        X_test = pipeline.named_steps['tfidf'].transform(test.testo)
        pred = pipeline.named_steps['classificatore'].predict(X_test)
        assert all(rep.MASK not in t for t in pipeline.named_steps['tfidf'].vocabulary_)
        # Baseline definita a priori: classe maggioritaria dello sviluppo.
        baseline = DummyClassifier(strategy='most_frequent')
        baseline.fit([[0]] * len(sviluppo), sviluppo.COMPDESC)
        pred_base = baseline.predict([[0]] * len(test))
    feature = X_test.shape[1]
    vuoti = int((X_test.getnnz(axis=1) == 0).sum())
    print(f'Feature: {feature} | Vettori test vuoti: {vuoti} | Fit secondi: {secondi:.4f}')
    righe = []
    for nome, p in [('Baseline maggioritaria', pred_base), ('C_riaddestramento', pred)]:
        r = classification_report(test.COMPDESC, p, labels=labels, output_dict=True, zero_division=0)
        righe.append(dict(modello=nome, accuracy=r['accuracy'], precision_macro=r['macro avg']['precision'],
                          recall_macro=r['macro avg']['recall'], f1_macro=r['macro avg']['f1-score'],
                          f1_weighted=r['weighted avg']['f1-score']))
    tab = pd.DataFrame(righe)
    print('\n=== RISULTATI FINALI SUL TEST ===')
    print(tab.to_string(index=False, float_format=lambda x:f'{x:.4f}'))
    report = classification_report(test.COMPDESC, pred, labels=labels, output_dict=True, zero_division=0)
    dettaglio = pd.DataFrame(report).T
    matrice = pd.DataFrame(confusion_matrix(test.COMPDESC, pred, labels=labels), index=labels, columns=labels)
    corretti = int((pred == test.COMPDESC.to_numpy()).sum())
    assert matrice.to_numpy().sum() == len(test)
    assert matrice.to_numpy().trace() == corretti
    print(f'Corrette: {corretti} | Errate: {len(test)-corretti}')
    print('\nMetriche per classe:')
    print(dettaglio.to_string(float_format=lambda x:f'{x:.4f}'))
    print('\nMatrice di confusione (righe vere, colonne predette):')
    print(matrice.to_string())

    RISULTATI.mkdir(parents=True, exist_ok=True)
    MODELLI.mkdir(parents=True, exist_ok=True)
    percorso = MODELLI / 'classificatore_finale.joblib'
    # Salviamo vettorizzatore e classificatore insieme, in modo da applicare
    # la medesima trasformazione a nuove descrizioni.
    joblib.dump(pipeline, percorso, compress=3)
    # Caricare soltanto artefatti fidati generati da questo progetto.
    caricato = joblib.load(percorso)
    assert (caricato.predict(test.testo) == pred).all()
    tab.to_csv(RISULTATI / 'metriche_test_finale.csv', sep=';', index=False)
    dettaglio.to_csv(RISULTATI / 'metriche_test_per_classe.csv', sep=';', index_label='categoria')
    matrice.to_csv(RISULTATI / 'matrice_test_finale.csv', sep=';', index_label='vera')
    metadata = dict(configurazione=CONFIG, scenario='C_riaddestramento',
                    sviluppo=len(sviluppo), test=len(test), feature=feature,
                    vettori_test_vuoti=vuoti, corrette=corretti,
                    dataset_sha256=sha256(DATASET.read_bytes()).hexdigest(),
                    python=sys.version.split()[0], scikit_learn=sklearn.__version__,
                    pandas=pd.__version__, joblib=joblib.__version__,
                    fit_secondi=secondi, senza_avvisi_convergenza=True)
    (RISULTATI / 'riepilogo_modello_finale.json').write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    print('\nSalvataggio e rilettura modello: OK')
    print('Modello:', percorso)
    print('Dataset invariato. Valutazione finale completata; nessun ulteriore tuning previsto.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('modalita', choices=['esperimenti', 'finale', 'tutto'], nargs='?', default='finale')
    args = parser.parse_args()
    df = rep.carica_dataset()
    if args.modalita in ('esperimenti', 'tutto'):
        train, val = rep.carica_split(df)
        matrici_testi = rep.rappresenta(train, val)
        confronto_iniziale(train, val, matrici_testi)
        config, vett, modello = ottimizza(train, val, matrici_testi)
        if config != CONFIG:
            raise ValueError('Configurazione diversa dal riferimento: verificare le versioni. Nessun tuning sul test.')
        ablazione(train, val, config, vett, modello)
    if args.modalita in ('finale', 'tutto'):
        valutazione_finale(df)


if __name__ == '__main__':
    main()

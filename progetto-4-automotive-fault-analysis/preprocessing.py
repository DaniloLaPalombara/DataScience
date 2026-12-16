"""Costruzione del corpus comune a classificazione e Information Extraction.

Applica i filtri definitivi, controlla i quasi duplicati, maschera i codici
di richiamo e salva il CSV solo dopo i controlli di integrità.
"""
import argparse
from pathlib import Path
import re
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.preprocessing import normalize
import analisi_dataset as analisi

ROOT = Path(__file__).resolve().parent
PERCORSO = ROOT / 'dati' / 'elaborati' / 'dataset_preprocessing.csv'
# Soglie esplorative del coseno e dimensione dei blocchi per il prodotto sparso.
SOGLIE = (0.85, 0.90)
BLOCCO = 128
# Formato tipico di identificativo NHTSA per campagne veicoli, es. 23V123000.
# Sono possibili falsi positivi e formati non riconosciuti.
CODICE = re.compile(r'(?<![a-z0-9])\d{2}v[\s-]*\d{3}(?:[\s-]?\d{3})?(?![a-z0-9])')
RECALL = re.compile(r'\brecalls?\b')
# Marcatori amministrativi espliciti, osservati nello sviluppo.
DELETE_VOQ = re.compile(r'\bdelete\s+voq\b|\bmarked for deletion\b')

# Varianti ortografiche rilevate nella seconda revisione sullo sviluppo.
# Il filtro vale per tutte le categorie, indipendentemente da COMPDESC.
VARIANTI_FINALI = [r'(?:air|ait)[ -]*bages?']

# Soglia conservativa adottata per escludere quasi duplicati lessicali.
SOGLIA = 0.85


def leggi(percorso):
    return pd.read_csv(percorso, sep=';', encoding='utf-8-sig', dtype=str,
                       keep_default_na=False)


def similarita_elevate(testi):
    """Genera coppie distinte con similarità coseno almeno pari a 0,85."""
    # Bigrammi binari e norma L2: il prodotto scalare coincide con il coseno.
    # Il calcolo a blocchi evita di materializzare tutta la matrice quadrata.
    vett = CountVectorizer(binary=True, ngram_range=(2, 2), lowercase=False,
                           token_pattern=r'(?u)\b\w+\b', dtype=np.float64)
    X = normalize(vett.fit_transform(testi), norm='l2')
    Xt = X.T.tocsr()
    for start in range(0, len(testi), BLOCCO):
        sim = (X[start:start+BLOCCO] @ Xt).tocoo()
        ok = ((sim.row + start) < sim.col) & (sim.data + 1e-12 >= SOGLIA)
        for i, j, valore in zip(sim.row[ok] + start, sim.col[ok], sim.data[ok]):
            yield int(i), int(j), float(valore)


def coppie_simili(testi):
    return {(i, j) for i, j, _ in similarita_elevate(testi)}


def filtra_descrizioni(base):
    """Applica i filtri lessicali e di lunghezza preservando la partizione."""
    # La base è già stata selezionata e deduplicata da analisi_dataset.
    df = base.copy()
    # L'assegnazione per ID precede la revisione dei filtri e resta stabile.
    df['partizione'] = df['ODINO'].map(
        lambda odino: 'riservato' if analisi.riservato(odino) else 'sviluppo')
    b = analisi.compila([p for d in (analisi.DIRETTI, analisi.COMPONENTI)
                        for lista in d.values() for p in lista])
    extra = analisi.compila([p for lista in analisi.AGGIUNTE.values() for p in lista])
    varianti = analisi.compila(VARIANTI_FINALI)

    # Applichiamo le stesse regole a ogni testo, senza usare la sua etichetta.
    # Le regole sono state definite prima della valutazione finale. La chiave
    # normalizzata conserva numeri e negazioni, utili anche per l'estrazione.
    lunghezza = df['chiave'].str.split().str.len()
    lungo = df.loc[lunghezza.ge(analisi.SOGLIA)].copy()
    base_b = lungo.loc[~lungo['chiave'].str.contains(b)].copy()
    esteso = base_b.loc[~base_b['chiave'].str.contains(extra)].copy()
    finale = esteso.loc[~esteso['chiave'].str.contains(varianti)].copy()

    # Audit sequenziale, con conteggi per partizione e totale.
    fasi = [('Base deduplicata', df), ('Almeno 20 segmenti', lungo),
            ('Senza riferimenti B', base_b), ('Senza aggiunte 04', esteso),
            ('Senza varianti finali', finale)]
    righe = []
    for nome, dati in fasi:
        conteggi = dati['partizione'].value_counts()
        righe.append({'Fase': nome, 'Sviluppo': int(conteggi.get('sviluppo', 0)),
                      'Riservato': int(conteggi.get('riservato', 0)), 'Totale': len(dati)})
    riepilogo = pd.DataFrame(righe).set_index('Fase')
    print('\n=== 1. FILTRI CONGELATI ===')
    print(riepilogo.to_string())
    print('\n=== 2. DISTRIBUZIONE DEL CORPUS ===')
    tab = pd.crosstab(finale['COMPDESC'], finale['partizione']).reindex(
        index=analisi.CLASSI, columns=['sviluppo', 'riservato'], fill_value=0)
    tab['totale'] = tab.sum(axis=1)
    print(tab.to_string())
    print('Totale:', len(finale))

    # Controlli di integrita': il corpus deve avere esattamente otto classi,
    # una riga per segnalazione e nessun duplicato della chiave normalizzata.
    controlli = {
        'ODINO univoci': finale['ODINO'].is_unique,
        'Testi normalizzati univoci': finale['chiave'].is_unique,
        'Nessun testo o label vuoti': bool(finale['chiave'].ne('').all() and finale['COMPDESC'].ne('').all()),
        'Otto classi in entrambe le partizioni': bool(tab[['sviluppo','riservato']].gt(0).all().all()),
        'Lunghezza minima rispettata': bool(finale['chiave'].str.split().str.len().ge(analisi.SOGLIA).all()),
        'Nessuna corrispondenza con i dizionari congelati': not bool(
            finale['chiave'].str.contains(b).any() or finale['chiave'].str.contains(extra).any()
            or finale['chiave'].str.contains(varianti).any()),
    }
    print('\n=== 3. CONTROLLI ===')
    for nome, esito in controlli.items():
        print(nome + ':', 'OK' if esito else 'ERRORE')
    if not all(controlli.values()):
        raise ValueError('Corpus non valido: nessun file salvato.')

    # ODINO identifica la segnalazione,
    # COMPDESC è la categoria di riferimento e partizione separa sviluppo/test.
    # La sola variabile testuale di ingresso è 'testo'.
    corpus = finale[['ODINO', 'COMPDESC', 'chiave', 'partizione']].rename(
        columns={'chiave': 'testo'}).sort_values('ODINO', kind='stable')
    return corpus.reset_index(drop=True), riepilogo


def audit_intermedio(df):
    """Misura duplicati approssimati e codici di richiamo senza alterare il corpus."""
    if not df['ODINO'].is_unique or not df['testo'].is_unique:
        raise ValueError('ID o testi duplicati nel dataset di partenza.')
    if set(df['partizione']) != {'sviluppo', 'riservato'}:
        raise ValueError('Partizioni non valide.')
    sviluppo = df['partizione'].eq('sviluppo').to_numpy()
    print('Dataset:', len(df), '| Sviluppo:', sviluppo.sum(),
          '| Riservato:', (~sviluppo).sum(), flush=True)

    # Rappresentazione binaria: 1 se il bigramma compare, 0 altrimenti.
    # Il vocabolario comune serve SOLO alla deduplicazione non supervisionata:
    # non si apprendono pesi IDF o caratteristiche predittive sul riservato.
    risultati = {s: {'sviluppo': 0, 'riservato': 0, 'incrociate': 0,
                     'id_sviluppo_inc': set(), 'id_riservato_inc': set(),
                     'tutti_id': set()} for s in SOGLIE}
    coppie_sviluppo = []
    print('\n=== 1. QUASI DUPLICATI ===', flush=True)
    for i, j, valore in similarita_elevate(df['testo']):
        tipo = ('sviluppo' if sviluppo[i] and sviluppo[j] else
                'riservato' if not sviluppo[i] and not sviluppo[j] else
                'incrociate')
        for soglia in SOGLIE:
            if valore + 1e-12 < soglia:
                continue
            r = risultati[soglia]
            r[tipo] += 1
            r['tutti_id'].update((int(i), int(j)))
            if tipo == 'incrociate':
                a, b = (i, j) if sviluppo[i] else (j, i)
                r['id_sviluppo_inc'].add(int(a))
                r['id_riservato_inc'].add(int(b))
        # Solo coppie interne allo sviluppo, per ispezione qualitativa.
        if tipo == 'sviluppo':
            coppie_sviluppo.append((int(i), int(j), float(valore)))
    righe = []
    for soglia, r in risultati.items():
        righe.append({'Soglia': soglia, 'Coppie sviluppo': r['sviluppo'],
                      'Coppie riservato': r['riservato'], 'Coppie incrociate': r['incrociate'],
                      'ID sviluppo incrociati': len(r['id_sviluppo_inc']),
                      'ID riservati incrociati': len(r['id_riservato_inc']),
                      'ID coinvolti totali': len(r['tutti_id'])})
    tab = pd.DataFrame(righe).set_index('Soglia')
    print(tab.to_string(), flush=True)

    # Ricerca dei possibili codici soltanto nello sviluppo. Non si scelgono
    # regole predittive sulla base dei testi o delle label del riservato.
    dev = df.loc[sviluppo].copy()
    dev['codice'] = dev['testo'].str.contains(CODICE)
    dev['recall'] = dev['testo'].str.contains(RECALL)
    dev['delete_voq'] = dev['testo'].str.contains(DELETE_VOQ)
    tab_codici = dev.groupby('COMPDESC').agg(
        Totale=('ODINO', 'size'), Con_recall=('recall', 'sum'),
        Con_codice_NHTSA=('codice', 'sum'), Marcatori_cancellazione=('delete_voq', 'sum'))
    tab_codici.loc['TOTALE'] = tab_codici.sum()
    print('\n=== 2. POSSIBILI CODICI DI RICHIAMO (SOLO SVILUPPO) ===')
    print(tab_codici.to_string())
    # Non esportiamo descrizioni o codici del riservato. Campione di coppie
    # interne allo sviluppo, ordinato per similarita' e poi per indice.
    righe_campione = []
    for i, j, valore in sorted(coppie_sviluppo, key=lambda x: (-x[2], x[0], x[1]))[:30]:
        a, b = df.iloc[i], df.iloc[j]
        righe_campione.append({'ODINO_1': a.ODINO, 'ODINO_2': b.ODINO,
                               'similarita': valore, 'label_1': a.COMPDESC,
                               'label_2': b.COMPDESC, 'testo_1': a.testo, 'testo_2': b.testo})
    destinazione = ROOT / 'dati' / 'elaborati'
    destinazione.mkdir(parents=True, exist_ok=True)
    tab.to_csv(destinazione / 'audit_quasi_duplicati.csv', sep=';', encoding='utf-8-sig')
    tab_codici.to_csv(destinazione / 'audit_codici_richiamo.csv', sep=';', encoding='utf-8-sig')
    pd.DataFrame(righe_campione, columns=['ODINO_1','ODINO_2','similarita','label_1','label_2','testo_1','testo_2']).to_csv(
        destinazione / 'campione_quasi_duplicati_sviluppo.csv', sep=';', encoding='utf-8-sig', index=False)
    print('\nCoppie campionate (solo sviluppo):', len(righe_campione))
    print('Audit terminato. Dataset invariato; nessun classificatore addestrato.')


def consolida(df):
    """Rimuove record non validi e coppie quasi duplicate prima del salvataggio."""
    # Il controllo delle numerosità impedisce di consolidare due volte il corpus.
    if len(df) != 17671 or df['partizione'].value_counts().to_dict() != {
            'sviluppo': 14028, 'riservato': 3643}:
        raise ValueError('Atteso il dataset intermedio di 17.671 segnalazioni.')
    if not df['ODINO'].is_unique or not df['testo'].is_unique:
        raise ValueError('Input non valido: ID o testi duplicati.')
    classi = sorted(df['COMPDESC'].unique())
    righe = []

    def conta(nome, dati):
        c = dati['partizione'].value_counts()
        righe.append({'Fase': nome, 'Sviluppo': int(c.get('sviluppo', 0)),
                      'Riservato': int(c.get('riservato', 0)), 'Totale': len(dati)})

    conta('Input 05', df)
    # Esclusione basata sul testo, mai sulla classe vera.
    df = df.loc[~df['testo'].str.contains(DELETE_VOQ)].reset_index(drop=True)
    conta('Senza marcatori cancellazione', df)
    print('Ricerca somiglianze prima del mascheramento...', flush=True)
    prima = coppie_simili(df['testo'])
    # Il segnaposto elimina l'identificativo specifico della campagna,
    # ma preserva la menzione del richiamo e gli altri valori numerici.
    codici = df['testo'].str.contains(CODICE)
    print('Testi con codici mascherati per partizione:')
    print(df.loc[codici, 'partizione'].value_counts().to_string(), flush=True)
    df['testo'] = df['testo'].str.replace(CODICE, 'recall_code', regex=True)
    print('Ricerca somiglianze dopo il mascheramento...', flush=True)
    dopo = coppie_simili(df['testo'])
    # Escludiamo entrambi gli estremi, anche per coppie tra sviluppo e test.
    # L'unione prima/dopo intercetta le somiglianze che il mascheramento
    # potrebbe creare o nascondere.
    coinvolti = {i for coppia in prima | dopo for i in coppia}
    print('Coppie prima:', len(prima), '| dopo:', len(dopo),
          '| unione:', len(prima | dopo), '| ID coinvolti:', len(coinvolti))
    df = df.drop(index=list(coinvolti)).copy()
    conta('Senza estremi coppie simili', df)
    # Eventuali uguaglianze testuali dopo la sostituzione.
    df = df.loc[~df['testo'].duplicated(keep=False)].copy()
    conta('Senza duplicati esatti residui', df)
    # Il mascheramento può ridurre la lunghezza: ripetiamo il controllo.
    df = df.loc[df['testo'].str.split().str.len().ge(20)].reset_index(drop=True)
    conta('Almeno 20 segmenti finali', df)
    tab = pd.crosstab(df['COMPDESC'], df['partizione']).reindex(
        index=classi, columns=['sviluppo', 'riservato'], fill_value=0)
    tab['totale'] = tab.sum(axis=1)
    controlli = {
        'ID e testi univoci': df['ODINO'].is_unique and df['testo'].is_unique,
        'Otto classi in entrambe le partizioni': len(classi) == 8 and bool(tab[['sviluppo', 'riservato']].gt(0).all().all()),
        'Nessun valore vuoto': bool(df.ne('').all().all()),
        'Almeno 20 segmenti': bool(df['testo'].str.split().str.len().ge(20).all()),
        'Nessun codice o marcatore riconosciuto': not bool(df['testo'].str.contains(CODICE).any() or df['testo'].str.contains(DELETE_VOQ).any()),
        # Verifica indipendente sul testo definitivo, senza fit predittivo.
        'Nessuna coppia sopra soglia': not bool(coppie_simili(df['testo'])),
    }
    riepilogo = pd.DataFrame(righe).set_index('Fase')
    print('\n=== RIEPILOGO ===\n' + riepilogo.to_string())
    print('\n=== DISTRIBUZIONE FINALE ===\n' + tab.to_string())
    print('\n=== CONTROLLI ===')
    for nome, ok in controlli.items():
        print(nome + ':', 'OK' if ok else 'ERRORE')
    if not all(controlli.values()):
        raise ValueError('Controlli falliti: input non sovrascritto.')
    return df, riepilogo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audit', action='store_true', help='Riproduce anche audit intermedio (ex 06)')
    args = parser.parse_args()
    base = analisi.base_deduplicata()
    intermedio, riepilogo_filtri = filtra_descrizioni(base)
    if args.audit:
        audit_intermedio(intermedio)
    finale, riepilogo_finale = consolida(intermedio)
    if len(finale) != 17603 or finale.partizione.value_counts().to_dict() != {'sviluppo': 13974, 'riservato': 3629}:
        raise ValueError('Numerosità diversa dal riferimento congelato.')
    PERCORSO.parent.mkdir(parents=True, exist_ok=True)
    # Scrittura atomica dopo tutti i controlli e verifica di rilettura.
    tmp = PERCORSO.with_suffix('.tmp')
    try:
        finale.to_csv(tmp, sep=';', encoding='utf-8-sig', index=False)
        if not leggi(tmp).equals(finale):
            raise ValueError('Rilettura CSV non valida.')
        tmp.replace(PERCORSO)
    finally:
        if tmp.exists():
            tmp.unlink()
    riepilogo_filtri.to_csv(PERCORSO.parent / 'riepilogo_filtri.csv', sep=';', encoding='utf-8-sig')
    riepilogo_finale.to_csv(PERCORSO.parent / 'riepilogo_preprocessing_finale.csv', sep=';', encoding='utf-8-sig')
    print('Rilettura CSV: OK | Dataset finale:', PERCORSO)
    print('Totale:', len(finale))


if __name__ == '__main__':
    main()

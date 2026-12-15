"""Template filling NHTSA: regole v2 congelate, pilota e test indipendente.

Input condiviso con Text Classification, mai modificato. La vera categoria
serve soltanto per statistiche aggregate e campionamento. Il test riservato
viene elaborato soltanto in modalita valuta_test, dopo le annotazioni;
la copertura non misura la correttezza dell'estrazione.
"""
from pathlib import Path
from decimal import Decimal
from hashlib import sha256
import json
import argparse
import re
import pandas as pd

BASE = Path(__file__).resolve().parent
DATI = BASE / 'dati' / 'elaborati'
RISULTATI = BASE / 'risultati' / 'estrazione'
CAMPI = ('velocita', 'chilometraggio', 'sintomi', 'richiamo_amministrativo')
SEED = 42

# Numeri inglesi: 42,000; 42.5; 42k; intervalli 45-55 o 45 to 55.
NUM = r'(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:\s*k)?'
VALORE = rf'(?P<primo>{NUM})(?:\s*(?:-|to)\s*(?P<secondo>{NUM}))?'
UNITA_V = r'm\.?p\.?h\b\.?|miles?\s+per\s+hour\b|km\s*/\s*h\b|kph\b|kilomet(?:er|re)s?\s+per\s+hour\b'
UNITA_D = r'miles?\b|mi\b|km\b|kilomet(?:er|re)s?\b'
# Evita di leggere un pezzo di un numero o di una velocità come distanza.
VELOCITA = re.compile(rf'(?<![\w.,]){VALORE}\s*\+?\s*(?P<unita>{UNITA_V})', re.I)
DISTANZA = re.compile(rf'(?<![\w.,]){VALORE}\s*(?P<unita>{UNITA_D})(?!\s*(?:per\s+(?:hour|gallon)|/\s*[hg]\b))', re.I)
QUAL = r'(?:(?:only|about|approximately|approx\.?|around|just|over|under|less\s+than|more\s+than)\s+)*'
# Un semplice valore in miglia NON basta: deve riferirsi al contachilometri.
# Con contesto esplicito mileage/odometer l'unità può essere assente.
ODO = re.compile(rf'\b(?:failure\s+mileage|current\s+mileage|mileage|odometer(?:\s+reading)?)\s*(?:(?:was|is|at|of|reads?|read|showed|showing)\s+)?[:=]?\s*{QUAL}{VALORE}(?:\s*(?P<unita>{UNITA_D})(?!\s*(?:per\s+(?:hour|gallon)|/\s*[hg]\b)))?(?![\w,]|\.\d)', re.I)
POSSESSO = re.compile(rf'\b(?:vehicle|car|truck|van|suv|it)\s+(?:(?:now|only|currently|still|already|just)\s+)*(?:has|had|have|with)\s+{QUAL}$|\b(?:vehicle|car|truck|van|suv)\s+with\s+{QUAL}$', re.I)
ON_IT = re.compile(r'^\s+on\s+(?:it|the\s+(?:vehicle|car|truck|van|odometer|clock))\b', re.I)
# Dizionario esteso dopo la revisione del pilota: 13 concetti multi-label.
# I pattern sono applicati a tutti i testi, senza conoscere COMPDESC o il gold.
SINTOMI = {
    'PERDITA_POTENZA': r'\b(?:loss\s+of\s+(?:(?:engine|motive)\s+)?power|(?:lost|loses?|losing|lose)\s+(?:all\s+)?(?:(?:engine|motive)\s+)?power|power\s+loss|(?:reduced|low)\s+(?:engine\s+)?power|lack\s+of\s+power|(?:vehicle|car|truck)\s+(?:hesitates?|feels?\s+(?:very\s+)?sluggish)|(?:couldn[’\']t|could\s+not|unable\s+to)\s+(?:get|gain)\s+power|(?:would|could|does|did)\s+not\s+(?:accelerate|speed\s+up)|failed\s+to\s+respond|dead\s+pedal)\b',
    'SPEGNIMENTO': r'\b(?:stall(?:s|ed|ing)?|(?:engine|motor|vehicle|car|truck|suv)\s+(?:(?:suddenly|completely|unexpectedly|intermittently)\s+)?(?:shut(?:s|ting)?\s+(?:off|down)|died|dies|stopped\s+running)|quit\s+running)\b',
    'VIBRAZIONE': r'\b(?:shak(?:e|es|ing)|shook|vibrat(?:e|es|ed|ing|ion|ions)|shudder(?:s|ed|ing)?|wobbl(?:e|es|ed|ing))\b',
    'RUMORE': r'\b(?:noises?|(?:grinding|rattling|clicking|clunking|knocking|squealing|popping|scraping|metal\s+on\s+metal)\s+sounds?|(?:heard|hearing)\s+(?:a\s+)?(?:loud\s+)?(?:bang|pop|knock))\b',
    'FUMO': r'\b(?:smoke|smok(?:ing|ed))\b',
    'SPIA': r'\b(?:warning\s+(?:lights?|lamps?)|(?:check\s+engine|malfunction\s+indicator|dashboard\s+warning)\s+(?:light|lamp)s?|(?:indicator|dashboard|oil)\s+lights?|(?:warning|fault\s+message|error\s+message)\b[^.!?;]{0,65}\b(?:dash(?:board)?|display|screen)|(?:speedometer|dashboard)\s+(?:turned|went)\s+red\b[^.!?;]{0,45}\b(?:problem|fault|warning))\b',
    'FRENATA_ANOMALA': r'\b(?:odd\s+br[ae][ak]king|(?:lack|loss)\s+of\s+br[ae][ak]king|(?:pedal|brake)\b[^.!?;]{0,45}\b(?:to\s+the\s+floor|went\s+to\s+the\s+floor)|(?:failed|unable)\s+to\s+(?:brake|stop|decelerate)|(?:brakes?|braking|deceleration)\s+(?:failed|not\s+working|insufficient)|(?:engaged|applied)\s+(?:the\s+)?(?:e[ -]?brake|parking\s+brake)\b[^.!?;]{0,180}[.!?;]\s*[^!?;]{0,300}\b(?:slid(?:ing)?|roll(?:ed|ing)?)\s+down)\b',
    'INSTABILITA_VEICOLO': r'\b(?:sway(?:s|ed|ing)?|swerv(?:e|es|ed|ing)|(?:lost|loss\s+of|lose|losing|out\s+of)\s+control|wander(?:s|ed|ing)?\s+(?:all\s+over|across|out\s+of)\s+(?:the\s+)?(?:road|lane)|(?:front\s+end|rear\s+end|vehicle|car|truck)\s+(?:goes?|went|became|becomes?)\s+unstable|death\s+wobble|bump(?:s|ed|ing)?\s+up\s+and\s+down|(?:turned|steered|pulled)\s+(?:the\s+)?(?:car|vehicle|truck)\s+into\s+(?:another|the\s+other)\s+lane)\b',
    'MALFUNZIONAMENTO_ELETTRICO': r'\b(?:electrical\s+(?:fault|failure|problem)|(?:turn\s+signal|indicator|headlights?|exterior\s+lighting|instrument\s+panel|dashboard|display|screen|power\s+door\s+locks?|backup\s+camera|rearview\s+camera|lane\s+assist|adaptive\s+cruise\s+control|parking\s+sensor)\b[^.!?;]{0,95}\b(?:fails?|failed|failing|failure|issues?|trouble|malfunction(?:ed|ing)?|(?:would|does|did|will)\s+not\s+(?:open|work|turn\s+on)|not\s+turning\s+on|(?:gone|went|goes?)\s+(?:completely\s+)?black|go(?:es)?\s+out|suddenly\s+turned|turns?\s+off\s+unexpectedly)|(?:lights?|headlights?)\s+(?:go|went|going)\s+(?:in\s+and\s+out|out))\b',
    'ATTIVAZIONE_INVOLONTARIA': r'\b(?:(?:head\s*rests?|restraint|system)\b[^.!?;]{0,35}\b(?:exploded|deployed\s+(?:without\s+impact|unexpectedly))|(?:deployed|activated|engaged)\s+(?:without\s+impact|on\s+its\s+own|unexpectedly|unintentionally))\b',
    'ODORE_ANOMALO': r'\b(?:smell(?:s|ed|ing)?|odou?r)\s+(?:of\s+)?(?:gasoline|gas\b|fuel|burning|burnt|exhaust|smoke)|\b(?:burning|burnt|gasoline|fuel|chemical)\s+(?:smell|odou?r)\b',
    'PERDITA_LIQUIDI': r'\b(?:(?:leak(?:s|ed|ing)?\s+(?:of\s+)?(?:oil|coolant|gasoline|fuel|fluid)|(?:oil|coolant|gasoline|fuel|fluid)\s+leak(?:s|ed|ing)?)|(?:refill|top\s+up|add)\b[^.!?;]{0,25}\b(?:oil|coolant)\b[^.!?;]{0,65}\b(?:every|frequently)|(?:excessive|high)\s+(?:oil|coolant)\s+consumption)\b',
    'CAMBIO_MARCIA_ANOMALO': r'\b(?:hard\s+shift(?:s|ing)?|rough\s+shift(?:s|ing)?|(?:shift(?:s|ed|ing)?|chang(?:e|es|ed|ing))\s+(?:(?:up|down)\s+)?(?:gears?\s+)?(?:hard|harshly|roughly|violently|erratically)|(?:failed|unable)\s+to\s+shift|(?:would|does|did)\s+not\s+shift|gear\s+slippage)\b',
}
PATTERN_SINTOMI = {k: re.compile(v, re.I) for k, v in SINTOMI.items()}
# Negazioni locali: euristica, non comprensione semantica completa.
NEG_PRIMA = re.compile(r"\b(?:no|never|not|without|did\s+not|didn['’]t|has\s+not|hasn['’]t|was\s+not|wasn['’]t)\s+(?:(?:any|a|an|the|visible|other|abnormal|unusual|signs?\s+of|longer)\s+){0,4}$", re.I)
NEG_DOPO = re.compile(r"^\s+(?:(?:was|were|is|are|has|have|did|does)\s+)?(?:not|never|didn['’]t|doesn['’]t)\s+(?:illuminat\w*|light\s+up|come\s+on|appear\w*|occur\w*|happen\w*|present|seen|observed)", re.I)
# Il richiamo da solo non basta: cercare almeno un indicatore amministrativo.
RECALL = re.compile(r'\b(?:recalls?|recall_code)\b', re.I)
AMMINISTRATIVO = re.compile(r"\b(?:parts?\b[^.!?;]{0,70}\b(?:not\s+available|unavailable|not\s+provided|not\s+arrived|not\s+in\s+stock)|(?:not|never|haven['’]t|hasn['’]t|hadn['’]t|didn['’]t)\b[^.!?;]{0,75}\b(?:notif\w*|communicat\w*|fix\w*|repair\w*|order\w*|provid\w*|hear\w*|heard|resolv\w*|done|listed|covered)|(?:waiting|waited|delay\w*|unresolved|denial|refus\w*|unable\s+to\s+repair|not\s+yet\s+repaired|no\s+timeline|nothing\s+has\s+been\s+done|earliest\s+it\s+will\s+replace|take\s+nearly\s+\w+\s+years|(?:vehicle|car|truck)\s+(?:isn['’]t|is\s+not)\s+(?:affected|included|covered)|(?:don['’]t|do\s+not|didn['’]t)\s+(?:have|gave|give)\s+the\s+part))\b", re.I)


def negato(testo, m):
    prima = re.split(r'[.!?;]', testo[max(0, m.start()-85):m.start()])[-1]
    dopo = re.split(r'[.!?;]', testo[m.end():m.end()+70])[0]
    return bool(NEG_PRIMA.search(prima) or NEG_DOPO.match(dopo))


def numero(testo, k_implicito=False):
    """Uniforma il numero, senza arrotondare né convertire miglia in km."""
    s = testo.lower().replace(',', '').replace(' ', '')
    k = s.endswith('k')
    n = Decimal(s.rstrip('k')) * (1000 if k or k_implicito else 1)
    return format(n.normalize(), 'f')


def valore(match, tipo):
    """Forma canonica per confronto manuale: '45-55 mph', '42000 mi'."""
    a, b = match['primo'], match['secondo']
    # '40-50k' è interpretato come 40000-50000; regola esplicita.
    condiviso = bool(b and b.strip().lower().endswith('k') and not a.strip().lower().endswith('k'))
    v = numero(a, condiviso)
    if b:
        v += '-' + numero(b)
    u = (match['unita'] or '').lower()
    if tipo == 'velocita':
        unita = 'mph' if u.startswith('m') else 'km/h'
    else:
        unita = 'mi' if u.startswith('mi') else ('km' if u else 'unita_ignota')
    return f'{v} {unita}'


def estrai(testo):
    """Analizza un documento; restituisce valori distinti ed evidenze."""
    evidenze = {c: {} for c in CAMPI}

    def aggiungi(campo, chiave, frammento):
        evidenze[campo].setdefault(chiave, set()).add(frammento.strip())

    velocita = list(VELOCITA.finditer(testo))
    for m in velocita:
        aggiungi('velocita', valore(m, 'velocita'), m.group())
    for m in ODO.finditer(testo):
        prima = testo[max(0, m.start()-40):m.start()]
        dopo = testo[m.end():m.end()+40]
        # Il consumo di carburante non è chilometraggio accumulato.
        if re.search(r'\b(?:fuel|gas)\s+$', prima, re.I) or re.match(r'\s*(?:mpg\b|miles?\s+per\s+gallon\b)', dopo, re.I):
            continue
        # Esclude la sovrapposizione con velocità (es. mileage ... 50 mph).
        if not any(m.start() < v.end() and v.start() < m.end() for v in velocita):
            aggiungi('chilometraggio', valore(m, 'chilometraggio'), m.group())
    for m in DISTANZA.finditer(testo):
        prima = testo[max(0, m.start()-100):m.start()]
        dopo = testo[m.end():m.end()+45]
        p, q = POSSESSO.search(prima), ON_IT.match(dopo)
        if p or q:
            frammento = (p.group() if p else '') + m.group() + (q.group() if q else '')
            aggiungi('chilometraggio', valore(m, 'chilometraggio'), frammento)
    # Frase autonoma con solo miglia/km: indicazione implicita del contachilometri.
    # Non accetta 'drove 5 miles' o intervalli tra manutenzioni.
    for m in DISTANZA.finditer(testo):
        prima = testo[:m.start()].rstrip()
        dopo = testo[m.end():].lstrip()
        if prima.endswith(('.', '!', '?')) and (not dopo or dopo.startswith(('.', '!', '?'))):
            aggiungi('chilometraggio', valore(m, 'chilometraggio'), m.group())
    for codice, pat in PATTERN_SINTOMI.items():
        for m in pat.finditer(testo):
            if not negato(testo, m):
                aggiungi('sintomi', codice, m.group())
    richiami = list(RECALL.finditer(testo))
    if richiami:
        for m in AMMINISTRATIVO.finditer(testo):
            # Contesto nello stesso documento: un richiamo e un problema gestionale.
            # Possibili associazioni spurie, da misurare sul campione.
            aggiungi('richiamo_amministrativo', 'SI', m.group())
    return {c: {k: sorted(v) for k, v in sorted(e.items())} for c, e in evidenze.items()}


def test_regole():
    """Casi sintetici, non metriche empiriche."""
    e = estrai('at 65 mph the vehicle lost power and began shaking. it had 42,000 miles.')
    assert list(e['velocita']) == ['65 mph'] and list(e['chilometraggio']) == ['42000 mi']
    assert list(e['sintomi']) == ['PERDITA_POTENZA', 'VIBRAZIONE']
    e = estrai('at 45-55 miles per hour. failure mileage was approximately 78,000. no warning light.')
    assert list(e['velocita']) == ['45-55 mph']
    assert list(e['chilometraggio']) == ['78000 unita_ignota']
    assert not e['sintomi']  # negazione esplicita
    e = estrai('mileage was 51k miles; drove 2 miles at 30 mph and 40 mph.')
    assert list(e['chilometraggio']) == ['51000 mi']
    assert list(e['velocita']) == ['30 mph', '40 mph']
    e = estrai('the car had only 40-50k miles on it. drove 5 miles. warranty covers 60000 miles. range 200 miles.')
    assert list(e['chilometraggio']) == ['40000-50000 mi']
    assert not estrai('2019 model, recall_code, 12 volts.')['velocita']
    assert not estrai('drove 2 miles at 30 miles per hour.')['chilometraggio']
    assert list(estrai('at 90 km/h with 12000 km on the odometer')['chilometraggio']) == ['12000 km']
    assert not estrai('mileage 65 mph')['chilometraggio']
    assert not estrai('gas mileage 30 mpg; it has 30 miles per gallon')['chilometraggio']
    assert list(estrai('odometer: 12000mi')['chilometraggio']) == ['12000 mi']
    assert not estrai('there was no warning light illuminated')['sintomi']
    assert 'SPIA' in estrai('a warning light illuminated')['sintomi']
    assert 'INSTABILITA_VEICOLO' in estrai('the car swerved across the lane')['sintomi']
    assert 'MALFUNZIONAMENTO_ELETTRICO' in estrai('the display went black')['sintomi']
    assert 'FRENATA_ANOMALA' in estrai('the pedal went to the floor')['sintomi']
    assert 'ODORE_ANOMALO' in estrai('smell of burning plastic')['sintomi']
    assert 'CAMBIO_MARCIA_ANOMALO' in estrai('it shifts gears hard')['sintomi']
    assert estrai('the recall was completed successfully')['richiamo_amministrativo'] == {}
    assert 'SI' in estrai('recall parts are not available')['richiamo_amministrativo']
    assert list(estrai('at 65+ mph')['velocita']) == ['65 mph']


def insieme(testo):
    """Spazi intorno al separatore non influiscono sulla valutazione."""
    return {v.strip() for v in testo.split('|') if v.strip()}


def metriche(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else None
    r = tp / (tp + fn) if tp + fn else None
    f = 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None
    return {'TP': tp, 'FP': fp, 'FN': fn, 'supporto': tp + fn,
            'precision': p, 'recall': r, 'f1': f}


def valuta_pilota(gold, estrazioni, attesi=40):
    """Confronto esatto di insiemi per documento; NO vale assenza del positivo SI."""
    if not gold.annotato.eq('SI').all():
        raise ValueError('Campione non completamente verificato.')
    if not gold.richiamo_amministrativo_gold.isin(['SI','NO']).all():
        raise ValueError('Il richiamo amministrativo deve essere SI o NO.')
    if not gold.sintomi_gold.map(lambda x: insieme(x) <= set(SINTOMI)).all():
        raise ValueError('Codice sintomo non previsto nel template.')
    joined = gold.merge(estrazioni, on='ODINO', validate='one_to_one')
    if len(joined) != len(gold) or len(gold) != attesi:
        raise ValueError(f'Attese {attesi} annotazioni univoche e corrispondenti.')
    dettagli = []
    righe = []
    for c in CAMPI:
        tp = fp = fn = 0
        for row in joined.to_dict('records'):
            g, a = insieme(row[c+'_gold']), insieme(row[c])
            if c == 'richiamo_amministrativo':
                g, a = g & {'SI'}, a & {'SI'}
            tp += len(g & a); fp += len(a - g); fn += len(g - a)
            if a != g:
                dettagli.append({'ODINO': row['ODINO'], 'campo': c,
                    'gold': ' | '.join(sorted(g)), 'automatico': ' | '.join(sorted(a)),
                    'FP': ' | '.join(sorted(a-g)), 'FN': ' | '.join(sorted(g-a))})
        righe.append({'campo': c, **metriche(tp,fp,fn)})
    righe.append({'campo':'MICRO', **metriche(*(sum(r[k] for r in righe) for k in ('TP','FP','FN')))})
    per_sintomo = []
    for c in SINTOMI:
        coppie = [(c in insieme(g), c in insieme(a)) for g,a in zip(joined.sintomi_gold,joined.sintomi)]
        per_sintomo.append({'sintomo':c, **metriche(sum(g and a for g,a in coppie),sum(a and not g for g,a in coppie),sum(g and not a for g,a in coppie))})
    return pd.DataFrame(righe), pd.DataFrame(per_sintomo), pd.DataFrame(dettagli,columns=['ODINO','campo','gold','automatico','FP','FN'])


def main():
    test_regole()
    print('Test sintetici: OK')
    percorso = DATI / 'dataset_preprocessing.csv'
    hash_iniziale = sha256(percorso.read_bytes()).hexdigest()
    df = pd.read_csv(percorso, sep=';', encoding='utf-8-sig', dtype=str, keep_default_na=False)
    assert len(df) == 17603 and df.ODINO.is_unique
    sviluppo = df.loc[df.partizione.eq('sviluppo')].sort_values('ODINO').copy()
    assert len(sviluppo) == 13974 and sviluppo.COMPDESC.nunique() == 8
    print(f'Sviluppo: {len(sviluppo)} | Riservato non elaborato: {len(df)-len(sviluppo)}')
    righe = []
    for r in sviluppo.itertuples(index=False):
        e = estrai(r.testo)
        righe.append({'ODINO': r.ODINO, 'COMPDESC': r.COMPDESC,
                      **{c: ('SI' if e[c] else 'NO') if c == 'richiamo_amministrativo' else ' | '.join(e[c]) for c in CAMPI},
                      'evidenze': json.dumps(e, ensure_ascii=False)})
    estrazioni = pd.DataFrame(righe)
    presenti = estrazioni[list(CAMPI)].ne('')
    presenti['richiamo_amministrativo'] = estrazioni.richiamo_amministrativo.eq('SI')
    copertura = pd.concat([estrazioni[['COMPDESC']], presenti], axis=1)
    copertura['almeno_un_campo'] = presenti.any(axis=1)
    tab = copertura.groupby('COMPDESC').agg(totale=('velocita', 'size'), **{c:(c,'sum') for c in (*CAMPI,'almeno_un_campo')})
    tab.loc['TOTALE'] = tab.sum()
    print('\n=== COPERTURA (documenti, non accuratezza) ===')
    print(tab.to_string())
    print('\nDocumenti per codice sintomo:')
    for s in SINTOMI:
        print(s, estrazioni.sintomi.map(lambda x: s in x.split(' | ')).sum())
    RISULTATI.mkdir(parents=True, exist_ok=True)
    estrazioni.to_csv(DATI/'ie_estrazioni_sviluppo.csv', sep=';', encoding='utf-8-sig', index=False)
    tab.to_csv(RISULTATI/'copertura_ie_sviluppo.csv', sep=';', encoding='utf-8-sig')
    # Campione pilota: indipendente dalle predizioni, 5 testi per classe.
    pilota = pd.concat([g.sample(n=5, random_state=SEED) for _, g in sviluppo.groupby('COMPDESC', sort=True)])
    pilota = pilota.sample(frac=1, random_state=SEED)[['ODINO', 'testo']].copy()
    for c in CAMPI:
        pilota[c+'_gold'] = ''
    pilota['annotato'] = 'NO'
    pilota['note'] = ''
    gold = DATI/'annotazioni_ie_pilota.csv'
    if not gold.exists():
        pilota.to_csv(gold, sep=';', encoding='utf-8-sig', index=False)
        print(f'\nCampione pilota: {len(pilota)} | {gold}')
    else:
        esistente = pd.read_csv(gold, sep=';', encoding='utf-8-sig', dtype=str, keep_default_na=False)
        if list(esistente.columns) != list(pilota.columns) or set(esistente.ODINO) != set(pilota.ODINO) or not esistente.ODINO.is_unique or esistente.set_index('ODINO').testo.sort_index().tolist() != pilota.set_index('ODINO').testo.sort_index().tolist():
            raise ValueError('File pilota preesistente con schema o testi diversi: conservarlo in backup prima di rigenerare.')
        print(f'\nCampione pilota già presente: non sovrascritto | {gold}')
        if esistente.annotato.eq('SI').all():
            metriche_p, sintomi_p, errori_p = valuta_pilota(esistente, estrazioni)
            metriche_p.to_csv(RISULTATI/'metriche_ie_pilota.csv', sep=';', encoding='utf-8-sig', index=False)
            sintomi_p.to_csv(RISULTATI/'metriche_ie_pilota_per_sintomo.csv', sep=';', encoding='utf-8-sig', index=False)
            errori_p.to_csv(DATI/'errori_ie_pilota.csv', sep=';', encoding='utf-8-sig', index=False)
            print('\n=== VALUTAZIONE PILOTA (non test finale) ===')
            print(metriche_p.to_string(index=False, float_format=lambda x: f'{x:.4f}'))
            print('Errori per documento/campo:', len(errori_p))
    assert sha256(percorso.read_bytes()).hexdigest() == hash_iniziale
    print('Dataset invariato (SHA-256 OK). Riservato non elaborato; nessuna metrica finale.')


# Valutazione finale: selezione stratificata indipendente dalle estrazioni.
# La preparazione produce soltanto testi e campi gold vuoti, mai predizioni.
def campione_finale():
    percorso = DATI / 'dataset_preprocessing.csv'
    impronta = sha256(percorso.read_bytes()).hexdigest()
    df = pd.read_csv(percorso, sep=';', encoding='utf-8-sig', dtype=str, keep_default_na=False)
    if len(df) != 17603 or not df.ODINO.is_unique:
        raise ValueError('Dataset non conforme al corpus definitivo.')
    riservato = df.loc[df.partizione.eq('riservato')].sort_values('ODINO')
    if len(riservato) != 3629 or riservato.COMPDESC.nunique() != 8:
        raise ValueError('Partizione riservata non conforme.')
    selezione = pd.concat([g.sample(n=10, random_state=SEED) for _, g in riservato.groupby('COMPDESC', sort=True)])
    selezione = selezione.sample(frac=1, random_state=SEED)
    modello = selezione[['ODINO', 'testo']].copy()
    for c in CAMPI:
        modello[c+'_gold'] = ''
    modello['annotato'] = 'NO'
    modello['note'] = ''
    # Congela input, codice e selezione prima dell'annotazione; nessun testo nel manifest.
    manifest = {'dataset_sha256': impronta,
                'script_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
                'seed': SEED, 'per_categoria': 10, 'n': 80,
                'id_sha256': sha256('\n'.join(sorted(modello.ODINO)).encode()).hexdigest()}
    return modello, manifest


def leggi_gold_finale(percorso, modello):
    gold = pd.read_csv(percorso, sep=';', encoding='utf-8-sig', dtype=str, keep_default_na=False)
    if list(gold.columns) != list(modello.columns) or len(gold) != 80 or not gold.ODINO.is_unique:
        raise ValueError('Schema o numero di annotazioni errato: attese 80 righe univoche.')
    if not gold.set_index('ODINO').testo.sort_index().equals(modello.set_index('ODINO').testo.sort_index()):
        raise ValueError('ID o testi modificati: ripristinare il campione originale.')
    return gold


def gestisci_test(modalita):
    modello, manifest = campione_finale()
    percorso = DATI / 'annotazioni_ie_finale.csv'
    blocco = DATI / 'manifest_ie_finale.json'
    if modalita == 'prepara_test':
        if percorso.exists() or blocco.exists():
            if not (percorso.exists() and blocco.exists()):
                raise ValueError('Campione o manifest mancante: ripristinare dal backup; nessuna sovrascrittura.')
            if json.loads(blocco.read_text(encoding='utf-8')) != manifest:
                raise ValueError('Dataset, script o selezione modificati dopo il congelamento.')
            leggi_gold_finale(percorso, modello)
            print('Campione gia presente: annotazioni conservate.')
        else:
            modello.to_csv(percorso, sep=';', encoding='utf-8-sig', index=False)
            blocco.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
        print(f'Campione finale: 80 testi (10 per categoria) | {percorso}')
        print('Nessuna estrazione eseguita sul riservato. Compilare il gold in cieco.')
        return
    if not blocco.exists() or not percorso.exists():
        raise ValueError('Eseguire prima prepara_test e completare le annotazioni.')
    if json.loads(blocco.read_text(encoding='utf-8')) != manifest:
        raise ValueError('Dataset, script o selezione modificati dopo il congelamento.')
    gold = leggi_gold_finale(percorso, modello)
    if not gold.annotato.eq('SI').all() or not gold.richiamo_amministrativo_gold.isin(['SI','NO']).all():
        raise ValueError('Completare tutte le verifiche e indicare SI/NO per ogni richiamo.')
    if not gold.sintomi_gold.map(lambda x: insieme(x) <= set(SINTOMI)).all():
        raise ValueError('Codice sintomo non previsto nel template.')
    for c, formato in [('velocita', r'\d+(?:\.\d+)?(?:-\d+(?:\.\d+)?)? (?:mph|km/h)'),
                       ('chilometraggio', r'\d+(?:\.\d+)?(?:-\d+(?:\.\d+)?)? (?:mi|km|unita_ignota)')]:
        if not gold[c+'_gold'].map(lambda x: all(re.fullmatch(formato,v) for v in insieme(x))).all():
            raise ValueError(f'Formato non canonico in {c}_gold: consultare la guida.')
    # Solo dopo la validazione completa del gold si eseguono le regole congelate.
    test_regole()
    righe = []
    for r in modello.itertuples(index=False):
        e = estrai(r.testo)
        righe.append({'ODINO': r.ODINO, **{c: ('SI' if e[c] else 'NO') if c == 'richiamo_amministrativo' else ' | '.join(e[c]) for c in CAMPI}})
    automatico = pd.DataFrame(righe)
    metriche_f, sintomi_f, errori_f = valuta_pilota(gold, automatico, attesi=80)
    if sha256((DATI/'dataset_preprocessing.csv').read_bytes()).hexdigest() != manifest['dataset_sha256']:
        raise ValueError('Dataset modificato durante la valutazione.')
    RISULTATI.mkdir(parents=True, exist_ok=True)
    metriche_f.to_csv(RISULTATI/'metriche_ie_finale.csv', sep=';', encoding='utf-8-sig', index=False)
    sintomi_f.to_csv(RISULTATI/'metriche_ie_finale_per_sintomo.csv', sep=';', encoding='utf-8-sig', index=False)
    errori_f.to_csv(DATI/'errori_ie_finale.csv', sep=';', encoding='utf-8-sig', index=False)
    automatico.to_csv(DATI/'ie_estrazioni_finale.csv', sep=';', encoding='utf-8-sig', index=False)
    (RISULTATI/'riepilogo_ie_finale.json').write_text(json.dumps({**manifest, 'gold_sha256': sha256(percorso.read_bytes()).hexdigest()}, indent=2), encoding='utf-8')
    print('\n=== VALUTAZIONE FINALE (80 testi riservati) ===')
    print(metriche_f.to_string(index=False, float_format=lambda x: f'{x:.4f}'))
    print('Errori per documento/campo:', len(errori_f))
    print('Dataset invariato (SHA-256 OK). Elaborati solo gli 80 testi annotati.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Information Extraction: regole v2 congelate')
    parser.add_argument('modalita', nargs='?', default='pilota', choices=['pilota', 'prepara_test', 'valuta_test'])
    args = parser.parse_args()
    if args.modalita == 'pilota':
        main()
    else:
        gestisci_test(args.modalita)

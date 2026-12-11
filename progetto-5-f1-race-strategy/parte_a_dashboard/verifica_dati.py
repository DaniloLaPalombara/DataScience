"""Verifica e prepara i CSV F1DB per la stagione 2024 (sola libreria standard)."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
ORIGINALI = BASE / 'dati' / 'originali'
ELABORATI = BASE / 'dati' / 'elaborati'
ANNO = '2024'


def leggi(nome):
    """Legge un CSV originale, senza modificarlo."""
    percorsi = list(ORIGINALI.rglob(f'f1db-{nome}.csv'))
    if len(percorsi) != 1:
        raise ValueError(f'{nome}: atteso un file, trovati {len(percorsi)}')
    with percorsi[0].open(encoding='utf-8-sig', newline='') as f:
        lettore = csv.DictReader(f)
        righe = list(lettore)
        print(f'{nome}: {len(righe)} record, {len(lettore.fieldnames)} colonne')
        return righe


def indice(righe, campo):
    """Controlla unicità e presenza della chiave prima di indicizzare."""
    valori = [r[campo] for r in righe]
    if '' in valori or len(set(valori)) != len(valori):
        raise ValueError(f'Chiave non valida: {campo}')
    return {r[campo]: r for r in righe}


def stagione(righe):
    return [r for r in righe if r['year'] == ANNO]


def salva(nome, righe, campi):
    """Esporta solo gli attributi necessari; mantiene i mancanti originali."""
    with (ELABORATI / f'{nome}.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=campi, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(righe)


def punti(riga):
    # Nel 2024 i punti vuoti sono trattati come zero, verificando le classifiche.
    return Decimal(riga['points'] or '0')


def main():
    piloti = indice(leggi('drivers'), 'id')
    scuderie = indice(leggi('constructors'), 'id')
    gare = indice(stagione(leggi('races')), 'id')
    gp = indice(leggi('grands-prix'), 'id')
    risultati = []
    for tipo, file in [('GP', 'races-race-results'), ('SPRINT', 'races-sprint-race-results')]:
        righe = stagione(leggi(file))
        print(f'\n{tipo}: {len(righe)} record, {len({r["raceId"] for r in righe})} gare')
        for campo in ['raceId', 'driverId', 'constructorId', 'positionNumber',
                      'gridPositionNumber', 'points', 'reasonRetired', 'positionsGained', 'laps', 'pitStops']:
            print(f'  Mancanti {campo}: {sum(not r[campo] for r in righe)}')
        print('  Stati senza posizione:', dict(Counter(r['positionText'] for r in righe if not r['positionNumber'])))
        print('  Punti:', sum(map(punti, righe)))
        for r in righe:
            risultati.append(dict(r, sessionType=tipo))

    # La chiave comprende il tipo di sessione: GP e Sprint possono condividere raceId.
    chiavi = [(r['raceId'], r['driverId'], r['sessionType']) for r in risultati]
    if len(set(chiavi)) != len(chiavi):
        raise ValueError('Risultati duplicati')
    for r in risultati:
        if r['raceId'] not in gare or r['driverId'] not in piloti or r['constructorId'] not in scuderie:
            raise ValueError(f'Riferimento assente: {r}')
        if r['round'] != gare[r['raceId']]['round']:
            raise ValueError('Round incoerente')
    print('\nIntegrità referenziale e unicità dei risultati: OK')

    classifiche = {}
    for nome, campo, file in [('piloti', 'driverId', 'seasons-driver-standings'),
                                ('scuderie', 'constructorId', 'seasons-constructor-standings')]:
        classifica = stagione(leggi(file))
        riferimento = indice(classifica, campo)
        totali = defaultdict(Decimal)
        for r in risultati:
            totali[r[campo]] += punti(r)
        attesi = {k: punti(r) for k, r in riferimento.items()}
        if dict(totali) != attesi:
            differenze = {k: (totali.get(k), attesi.get(k)) for k in set(totali) | set(attesi)
                          if totali.get(k) != attesi.get(k)}
            raise ValueError(f'Classifica {nome}: {differenze}')
        print(f'Classifica {nome}: {len(attesi)}/{len(attesi)} punti individuali corrispondenti')
        classifiche[nome] = classifica

    # Esportazione dopo il superamento dei controlli, senza statistiche storiche di carriera.
    ids_piloti = {r['driverId'] for r in risultati}
    ids_scuderie = {r['constructorId'] for r in risultati}
    gare_ordinate = sorted(gare.values(), key=lambda r: int(r['round']))
    for r in gare_ordinate:
        r['grandPrixName'] = gp[r['grandPrixId']]['name']
    ELABORATI.mkdir(parents=True, exist_ok=True)
    salva('piloti', [piloti[k] for k in sorted(ids_piloti)],
          ['id', 'name', 'abbreviation', 'nationalityCountryId'])
    salva('scuderie', [scuderie[k] for k in sorted(ids_scuderie)], ['id', 'name', 'countryId'])
    salva('gare', gare_ordinate, ['id', 'year', 'round', 'date', 'grandPrixName', 'circuitId', 'laps', 'sprintRaceDate'])
    salva('risultati', risultati, ['raceId', 'driverId', 'constructorId', 'sessionType', 'positionNumber',
          'positionText', 'gridPositionNumber', 'gridPositionText', 'points', 'laps', 'positionsGained',
          'reasonRetired', 'pitStops', 'polePosition', 'fastestLap'])
    for nome, campo in [('piloti', 'driverId'), ('scuderie', 'constructorId')]:
        salva(f'classifica_{nome}', classifiche[nome], [campo, 'positionNumber', 'points'])
    print(f'\nEsportazione: {len(ids_piloti)} piloti, {len(ids_scuderie)} scuderie, {len(gare)} gare, {len(risultati)} risultati')
    print(f'Sei CSV salvati in {ELABORATI}')


if __name__ == '__main__':
    main()

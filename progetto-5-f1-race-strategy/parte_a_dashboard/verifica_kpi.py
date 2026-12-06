"""Calcola riferimenti indipendenti dalle future dashboard (libreria standard)."""
import csv
from pathlib import Path
from collections import Counter
from decimal import Decimal
from statistics import mean

BASE = Path(__file__).resolve().parents[1] / 'dati' / 'elaborati'

def leggi(nome):
    with (BASE / nome).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

piloti = leggi('piloti.csv')
scuderie = leggi('scuderie.csv')
gare = {r['id']: r for r in leggi('gare.csv')}
risultati = leggi('risultati.csv')

def punti(righe):
    # Solo per i punti, il campo vuoto vale zero nell'aggregazione.
    return sum((Decimal(r['points'] or '0') for r in righe), Decimal(0))

def metriche(righe):
    gp = [r for r in righe if r['sessionType'] == 'GP']
    sprint = [r for r in righe if r['sessionType'] == 'SPRINT']
    pos = [int(r['positionNumber']) for r in gp if r['positionNumber']]
    return [punti(righe), punti(gp), punti(sprint), pos.count(1),
            sum(p <= 3 for p in pos),
            sum(r['polePosition'].lower() == 'true' for r in gp),
            f'{mean(pos):.4f}' if pos else 'N/D',
            sum(r['positionText'] == 'DNF' for r in gp)]

print('Nome | Punti | GP | Sprint | Vittorie GP | Podi GP | Pole GP | Pos. media GP | DNF GP')
for gruppo, campo in [(piloti, 'driverId'), (scuderie, 'constructorId')]:
    print('\n' + campo)
    for a in sorted(gruppo, key=lambda a: (-punti([r for r in risultati if r[campo] == a['id']]), a['id'])):
        righe = [r for r in risultati if r[campo] == a['id']]
        print(' | '.join(map(str, [a['name'], *metriche(righe)])))

# Verifica dei contributi effettivi per squadra, non dei punti di carriera del pilota.
print('\nContributi per scuderia (punti):')
nomi = {r['id']: r['name'] for r in piloti}
for a in scuderie:
    righe = [r for r in risultati if r['constructorId'] == a['id']]
    valori = Counter()
    for r in righe:
        valori[r['driverId']] += punti([r])
    print(a['name'], ':', ', '.join(f'{nomi[i]}={p}' for i,p in valori.most_common()))

# Casi di test per filtri e cronologia (round e sessione).
print('\nCasi di test:')
for etichetta, righe in [('Round 1', [r for r in risultati if gare[r['raceId']]['round']=='1']),
                         ('Round 1-6', [r for r in risultati if int(gare[r['raceId']]['round']) <= 6]),
                         ('Solo Sprint', [r for r in risultati if r['sessionType']=='SPRINT'])]:
    print(etichetta, ':', len(righe), 'record,', punti(righe), 'punti')

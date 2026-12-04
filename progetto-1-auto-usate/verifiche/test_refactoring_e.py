"""Confronto EDA su dati sintetici, in copie temporanee separate."""
import argparse
import csv
import hashlib
import os
from pathlib import Path, PurePosixPath
import random
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile


# 1. Dati sintetici riproducibili, con gruppi numerosi, mancanti ed estremi.
def crea_dataset(radice):
    rng = random.Random(42)
    dati = radice / 'dati' / 'vendite_filtrate.csv'
    dati.parent.mkdir(exist_ok=True)
    with dati.open('w', encoding='utf-8', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=['year', 'make', 'model', 'trim',
            'body', 'transmission', 'vin', 'state', 'condition', 'odometer',
            'color', 'interior', 'seller', 'mmr', 'sellingprice', 'saledate'])
        writer.writeheader()
        for i in range(6000):
            anno = rng.choice([1998, 2002, 2007, 2011, 2013, 2014, 2015])
            km = rng.choice([1000, 12000, 30000, 70000, 120000, 180000]) + rng.randrange(500)
            if i % 53 == 0:
                km = 1
            elif i % 59 == 0:
                km = 999999
            elif i % 67 == 0:
                km = ''
            marca = rng.choice(['Ford', 'Toyota', 'Nissan', 'Honda', 'BMW'])
            modello = rng.choice(['A', 'B', 'C'])
            prezzo = rng.randrange(1000, 45000)
            writer.writerow(dict(year=anno, make=marca if i % 71 else '',
                model=modello if i % 73 else '', trim='base',
                body=rng.choice(['sedan', 'SUV', 'wagon', 'coupe', 'truck']) if i % 79 else '',
                transmission=rng.choice(['automatic', 'manual']) if i % 83 else '',
                vin=f'VIN{i//2}', state=rng.choice(['ca','fl','ny','tx','il','pa','oh','ga']) if i % 89 else '',
                condition=rng.choice(['1','2','3','4','5','11','25','39','49']) if i % 97 else '',
                odometer=km, color='blue', interior='black', seller='dealer', mmr=prezzo+100,
                sellingprice=prezzo, saledate='Tue Dec 16 2014 12:30:00 GMT-0800 (PST)'))


# 2. Ogni script gira isolato; confrontiamo stdout e impronte dei file.
def esegui(radice, script, env):
    risultati = radice / 'risultati'
    if risultati.exists():
        shutil.rmtree(risultati)
    risultati.mkdir()
    processo = subprocess.run([sys.executable, str(radice / 'analisi' / script)],
        cwd=radice, env=env, capture_output=True, text=True, encoding='utf-8')
    if processo.returncode:
        raise RuntimeError(f'{script}: {processo.stderr}\n{processo.stdout[-2000:]}')
    testo = processo.stdout.replace(str(radice), '<RADICE>')
    firme = {p.relative_to(risultati).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
             for p in risultati.rglob('*') if p.is_file()}
    return testo, firme


# 3. Confronto delle due versioni sullo stesso ambiente e sullo stesso CSV.
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--riferimento', type=Path, required=True)
    args = parser.parse_args()
    sorgente = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory() as nome:
        tmp = Path(nome)
        prima, dopo = tmp / 'prima', tmp / 'dopo'
        prima.mkdir()
        dopo.mkdir()
        with ZipFile(args.riferimento) as z:
            for nome_file in z.namelist():
                p = PurePosixPath(nome_file)
                if p.parts[0] != 'analisi' or p.suffix != '.py':
                    continue
                if p.is_absolute() or '..' in p.parts or '\\' in nome_file or ':' in nome_file:
                    raise ValueError(f'Percorso non valido: {nome_file}')
                z.extract(nome_file, prima)
        shutil.copytree(sorgente / 'analisi', dopo / 'analisi', ignore=shutil.ignore_patterns('__pycache__'))
        crea_dataset(prima)
        shutil.copytree(prima / 'dati', dopo / 'dati')
        for root in (prima, dopo):
            shutil.copytree(sorgente / 'dati' / 'geografia', root / 'dati' / 'geografia')
        env = dict(os.environ, MPLBACKEND='Agg', MPLCONFIGDIR=str(tmp / 'mpl'),
                   PYTHONIOENCODING='utf-8', PYTHONDONTWRITEBYTECODE='1', PYTHONHASHSEED='0')
        numero_file = 0
        for script in sorted(p.name for p in (prima / 'analisi').glob('*.py') if p.name != 'utilita_analisi.py'):
            a = esegui(prima, script, env)
            b = esegui(dopo, script, env)
            if a != b:
                raise AssertionError(f'Differenza in {script}: stdout={a[0]==b[0]}, file={a[1]==b[1]}')
            numero_file += len(a[1])
            print(f'OK {script}: stdout e {len(a[1])} file identici', flush=True)
        print(f'OK: analisi EDA equivalenti; {numero_file} file confrontati. Nessun fit.')


if __name__ == '__main__':
    main()

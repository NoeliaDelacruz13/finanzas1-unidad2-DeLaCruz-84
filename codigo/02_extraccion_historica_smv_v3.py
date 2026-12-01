# Tema 84 - Unidad II - Matricula 2024200497C
from pathlib import Path
from datetime import datetime
import json, time, math
import requests
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'datos_crudos'
OUT.mkdir(exist_ok=True)
URL = 'https://mvnet.smv.gob.pe/ws_od_eeff/WebServiceInfoFinanciera.asmx/obtener_EFData'
SIZE = 1000

def log(msg):
    print(msg, flush=True)
    with (ROOT / 'log_ejecucion.txt').open('a', encoding='utf-8') as f:
        f.write(f'{datetime.now().astimezone().isoformat()} | {msg}\n')

def get_page(year, q, page, cache):
    path = cache / f'pagina_{page:04d}.json'
    if path.exists():
        try:
            d = json.loads(path.read_bytes())['d']
            if int(d['page']) == page and (d['rows'] or int(d['records']) == 0):
                return d
        except (ValueError, KeyError, TypeError):
            pass
    for attempt in range(3):
        try:
            r = requests.post(URL, params=dict(ejercicio=year, periodo=q, tipo='I', estado='GP'), json=dict(_search=False, rows=SIZE, page=page, sidx='', sord='asc', nd=int(time.time()*1000)), headers={'User-Agent':'Mozilla/5.0','Accept':'application/json'}, timeout=90)
            log(f'{year}-T{q} pagina {page} HTTP {r.status_code}')
            r.raise_for_status()
            d = r.json()['d']
            if int(d['page']) != page or (not d['rows'] and int(d['records']) != 0):
                raise ValueError('Pagina inesperada')
            tmp = path.with_suffix('.tmp')
            tmp.write_bytes(r.content)
            tmp.replace(path)
            time.sleep(2)
            return d
        except (requests.RequestException, ValueError, KeyError, TypeError) as e:
            log(f'Intento {attempt+1}: {e}')
            if attempt == 2: raise
            time.sleep(10*(attempt+1))

def extract(year,q):
    existing = OUT / f'smv_{year}_T{q}_2024200497C.csv'
    known = {(2006, 1): 8053, (2025, 1): 10960}
    if existing.exists() and (year,q) in known:
        df = pd.read_csv(existing, dtype=str, keep_default_na=False)
        if len(df) == known[(year,q)] and not df.duplicated().any() and df['Ejercicio'].eq(str(year)).all() and df['Trimestre'].str.contains('1er Trimestre', case=False, regex=False).all():
            log(f'{year}-T{q} CONSERVADO | {len(df)} registros')
            return len(df)
    cache = OUT / f'smv_paginas_{year}_T{q}_2024200497C_size1000'
    cache.mkdir(exist_ok=True)
    first = get_page(year,q,1,cache)
    expected = int(first['records'])
    if expected == 0:
        log(f'{year}-T{q}: SIN REGISTROS')
        return 0
    rows = []
    pages = math.ceil(expected/SIZE)
    for p in range(1,pages+1):
        d = first if p == 1 else get_page(year,q,p,cache)
        if int(d['records']) != expected or len(d['rows']) != min(SIZE,expected-(p-1)*SIZE):
            raise ValueError(f'Conteo inconsistente: pagina {p}')
        rows.extend(d['rows'])
        log(f'{year}-T{q} pagina {p}/{pages} | {len(rows)}/{expected}')
    df = pd.DataFrame(rows)
    if len(df) != expected or df.duplicated().any():
        raise ValueError('Conteo incorrecto o filas identicas')
    if not df['Ejercicio'].astype(str).eq(str(year)).all():
        raise ValueError('Ejercicio incorrecto')
    path = OUT / f'smv_{year}_T{q}_2024200497C_v3.csv'
    tmp = path.with_suffix('.tmp')
    df.to_csv(tmp,index=False,encoding='utf-8-sig')
    tmp.replace(path)
    log(f'{year}-T{q} COMPLETADO | {len(df)} registros')
    return len(df)

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--inicio',type=int,default=2006)
    parser.add_argument('--fin',type=int,default=2025)
    parser.add_argument('--trimestre',type=int,choices=[1,2,3,4])
    args = parser.parse_args()
    if not 2006 <= args.inicio <= args.fin <= 2025: parser.error('Rango invalido')
    report=[]
    for year in range(args.inicio,args.fin+1):
        for q in ([args.trimestre] if args.trimestre else [1,2,3,4]):
            try:
                n=extract(year,q)
                report.append(dict(anio=year,trimestre=q,registros=n,estado='OK' if n else 'SIN DATOS'))
            except Exception as e:
                log(f'ERROR {year}-T{q}: {e}. Paginas conservadas.')
                report.append(dict(anio=year,trimestre=q,registros=None,estado='ERROR'))
                pd.DataFrame(report).to_csv(OUT/'control_extraccion_smv_v3.csv',index=False)
                raise SystemExit(1)
            pd.DataFrame(report).to_csv(OUT/'control_extraccion_smv_v3.csv',index=False)
    log('CONSULTAS SOLICITADAS FINALIZADAS')

if __name__ == '__main__': main()

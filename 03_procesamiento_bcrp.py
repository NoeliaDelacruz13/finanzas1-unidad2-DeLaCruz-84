# Noelia Judith De La Cruz Espinoza
# Codigo de matricula: 2024200497C
# Tema 84: Punto de equilibrio y estructura de costos en empresas peruanas de consumo masivo
# Fecha de extraccion del crudo: 29/11/2026
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime
import json

ROOT = Path(__file__).resolve().parent.parent

def procesar(root=ROOT):
    src = root / 'datos_crudos' / 'datos_crudos_bcrp_2024200497C.csv'
    out = root / 'datos_procesados'
    out.mkdir(exist_ok=True)
    df = pd.read_csv(src)
    cols = {'PN01271PM':'ipc_mensual_pct','PN01286PM':'ipm_mensual_pct','PN01216PM':'tipo_cambio_fin_mes'}
    meses = dict(zip('Ene Feb Mar Abr May Jun Jul Ago Sep Oct Nov Dic'.lower().split(), range(1,13)))
    partes = df['periodo'].str.extract(r'^([A-Za-z]+)\.(\d{4})$')
    fechas = pd.to_datetime(dict(year=pd.to_numeric(partes[1]),month=partes[0].str.lower().map(meses),day=1),errors='coerce')
    df = df.rename(columns=cols)
    df['fecha'] = fechas
    for c in cols.values():
        df[c] = pd.to_numeric(df[c],errors='coerce')
    esperado = pd.date_range('2006-01-01','2025-12-01',freq='MS')
    faltantes = esperado.difference(df['fecha'])
    extras = pd.DatetimeIndex(df['fecha'].dropna()).difference(esperado)
    control = dict(filas=len(df), nulos=df.isna().sum().to_dict(), duplicados=int(df.duplicated().sum()), periodos_duplicados=int(df['fecha'].duplicated().sum()), meses_faltantes=len(faltantes), meses_fuera_rango=len(extras), valores_no_finitos=int((~np.isfinite(df[list(cols.values())])).sum().sum()), orden_original=bool(df['fecha'].is_monotonic_increasing))
    print(json.dumps(control,indent=2,ensure_ascii=False))
    if len(df)!=240 or any(control['nulos'].values()) or any(control[k] for k in ['duplicados','periodos_duplicados','meses_faltantes','meses_fuera_rango','valores_no_finitos']):
        raise ValueError('Control de calidad no superado')
    df = df.sort_values('fecha').reset_index(drop=True)
    df['anio']=df.fecha.dt.year
    df['trimestre']=df.fecha.dt.quarter
    def acum(s): return ((1+s/100).prod()-1)*100
    tri = df.groupby(['anio','trimestre'],as_index=False).agg(ipc_trimestral_pct=('ipc_mensual_pct',acum),ipm_trimestral_pct=('ipm_mensual_pct',acum),tipo_cambio_fin_trimestre=('tipo_cambio_fin_mes','last'),meses=('fecha','size'))
    assert len(tri)==80 and tri.meses.eq(3).all()
    df[['fecha','anio','trimestre',*cols.values()]].to_csv(out/'bcrp_mensual_2024200497C.csv',index=False,encoding='utf-8-sig')
    tri.to_csv(out/'bcrp_trimestral_2024200497C.csv',index=False,encoding='utf-8-sig')
    control['trimestres']=len(tri)
    control['atipicos_iqr'] = {}
    for c in cols.values():
        q1, q3 = df[c].quantile([0.25, 0.75])
        iqr = q3-q1
        mask = (df[c] < q1-1.5*iqr) | (df[c] > q3+1.5*iqr)
        control['atipicos_iqr'][c] = df.loc[mask, 'fecha'].dt.strftime('%Y-%m').tolist()
    control['tratamiento_atipicos'] = 'Identificados mediante IQR; conservados sin modificacion'
    control['ipc_cobertura'] = 'Lima Metropolitana'
    control['tipo_cambio'] = 'Interbancario promedio de fin de periodo'
    control['agregacion'] = 'IPC e IPM: capitalizacion de variaciones mensuales; tipo de cambio: ultimo mes'
    (out/'control_calidad_bcrp_2024200497C.json').write_text(json.dumps(control,indent=2,ensure_ascii=False),encoding='utf-8')
    msg='PROCESAMIENTO BCRP COMPLETADO | 240 meses | 80 trimestres'
    with (root/'log_ejecucion.txt').open('a',encoding='utf-8') as f: f.write(f'{datetime.now().astimezone().isoformat()} | {msg}\n')
    print(msg)

if __name__=='__main__': procesar()

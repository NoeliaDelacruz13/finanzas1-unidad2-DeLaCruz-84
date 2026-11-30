# Noelia Judith De La Cruz Espinoza
# Codigo de matricula: 2024200497C
# Tema 84: Punto de equilibrio y estructura de costos en empresas peruanas de consumo masivo
# Fecha de extraccion prevista: 29/11/2026
import requests
import pandas as pd
import time
from pathlib import Path
from datetime import datetime, timezone, timedelta

# Parametros fijos de consulta
FECHA_INICIO = '2006-1'
FECHA_CORTE = '2025-12'
CODIGO = '2024200497C'
SERIES = ['PN01271PM', 'PN01286PM', 'PN01216PM']

# Rutas relativas a la ubicacion del script
BASE = Path(__file__).resolve().parent.parent
CRUDOS = BASE / 'datos_crudos'
LOG = BASE / 'log_ejecucion.txt'
for carpeta in ['datos_crudos', 'datos_procesados', 'salidas']:
    (BASE / carpeta).mkdir(exist_ok=True)

# Registro de solicitudes y resultados
def registrar(mensaje):
    fecha = datetime.now(timezone(timedelta(hours=-5))).isoformat()
    with LOG.open('a', encoding='utf-8') as archivo:
        archivo.write(f'{fecha} | {mensaje}\n')
    print(mensaje)

# Extraer cada serie y conservar la respuesta original
tablas = []
for serie in SERIES:
    url = ('https://estadisticas.bcrp.gob.pe/estadisticas/series/api/'
           f'{serie}/json/{FECHA_INICIO}/{FECHA_CORTE}')
    registrar(f'Consultando: {url}')
    try:
        respuesta = requests.get(url, timeout=60)
        registrar(f'{serie} | HTTP {respuesta.status_code}')
        respuesta.raise_for_status()
        (CRUDOS / f'bcrp_{serie}_{CODIGO}.json').write_bytes(respuesta.content)
        datos = respuesta.json()
        nombre = datos['config']['series'][0]['name']
        tabla = pd.DataFrame({'periodo': [p['name'] for p in datos['periods']],
                              serie: [p['values'][0] for p in datos['periods']]})
        tabla.to_csv(CRUDOS / f'bcrp_{serie}_{CODIGO}.csv', index=False, encoding='utf-8')
        registrar(f'Variable: {nombre}')
        registrar(f'Observaciones: {len(tabla)}')
        tablas.append(tabla)
    except Exception as error:
        registrar(f'ERROR {serie}: {error}')
    finally:
        time.sleep(2)

# Consolidar las series por periodo sin modificar sus valores
if len(tablas) != len(SERIES):
    registrar('EXTRACCION INCOMPLETA')
    raise SystemExit(1)
resultado = tablas[0]
for tabla in tablas[1:]:
    resultado = resultado.merge(tabla, on='periodo', how='outer', validate='one_to_one')
ruta_csv = CRUDOS / f'datos_crudos_bcrp_{CODIGO}.csv'
resultado.to_csv(ruta_csv, index=False, encoding='utf-8')
registrar('EXTRACCION API COMPLETADA')
registrar(f'Total de filas: {len(resultado)}')
registrar(f'Total de columnas: {len(resultado.columns)}')
registrar(f'Archivo: {ruta_csv.name}')
print(resultado.head(10).to_string(index=False))

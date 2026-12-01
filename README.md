# FINANZAS I -- UNIDAD II

## 1. Información general

-   **Universidad:** Universidad Nacional del Centro del Perú (UNCP).
-   **Asignatura:** Finanzas I.
-   **Unidad:** II.
-   **Tema:** 84.
-   **Estudiante:** Noelia Judith De La Cruz Espinoza.
-   **Código universitario:** 2024200497C.

## 2. Título de la investigación

**Punto de equilibrio y estructura de costos en empresas peruanas de
consumo masivo.**

## 3. Objetivo de la investigación

Analizar el punto de equilibrio y la estructura de costos de empresas
peruanas seleccionadas, utilizando información financiera trimestral de
la SMV y variables macroeconómicas del BCRP para el periodo 2006--2025.

La delimitación final de la población y la justificación de inclusión de
empresas de los sectores industriales, agrícolas y pesqueros deben
quedar explícitas en la metodología del informe.

## 4. Periodo, frecuencia y unidad de observación

-   **Periodo de estudio:** 2006--2025.
-   **Frecuencia original BCRP:** mensual.
-   **Frecuencia de análisis e integración:** trimestral.
-   **Unidad de observación financiera:** empresa--trimestre.
-   **Empresas incluidas en la versión procesada:** 14.
-   **Observaciones empresa--trimestre completas:** 1.052.

Las 1.052 observaciones corresponden a combinaciones empresa--trimestre
con las siete cuentas financieras principales disponibles. No deben
confundirse con el número de filas de cuentas financieras ni con las
series macroeconómicas.

## 5. Fuentes oficiales

### 5.1. Banco Central de Reserva del Perú (BCRP)

-   **Portal estadístico:**
    https://estadisticas.bcrp.gob.pe/estadisticas/series/
-   **Modalidad:** extracción automatizada mediante API oficial.
-   **Series utilizadas:**
    -   `PN01271PM`: variación mensual del IPC de Lima Metropolitana.
    -   `PN01286PM`: variación mensual del índice de precios al por
        mayor (IPM).
    -   `PN01216PM`: tipo de cambio interbancario promedio, según la
        identificación de la serie utilizada en el proyecto.
-   **Cobertura procesada:** 240 observaciones mensuales por serie y 80
    periodos trimestrales en el panel macroeconómico.
-   **Variables macroeconómicas integradas:** IPC trimestral, IPM
    trimestral, tipo de cambio del último mes del trimestre y número de
    meses.

Las variables trimestrales de IPC e IPM son derivadas de las variaciones
mensuales mediante capitalización de las tasas de los tres meses. El
tipo de cambio trimestral corresponde al último dato mensual disponible
del trimestre; no debe describirse como promedio de los tres meses ni
como cotización diaria de cierre.

### 5.2. Superintendencia del Mercado de Valores (SMV)

-   **Portal institucional:** https://www.smv.gob.pe/
-   **Servicio utilizado:** WebServiceInfoFinanciera, información de
    estados financieros.
-   **Endpoint utilizado:**
    https://mvnet.smv.gob.pe/ws_od_eeff/WebServiceInfoFinanciera.asmx/obtener_EFData
-   **Tipo de información seleccionado:** Trimestral Individual.
-   **Archivos históricos procesados:** 80 archivos trimestrales.
-   **Registros originales leídos:** 871.944.

Los archivos originales de las fuentes se conservan sin modificaciones.
Las transformaciones se realizan mediante scripts de Python y se
documentan en los reportes de calidad.

## 6. Muestra y observaciones procesadas

La versión procesada incluye las siguientes 14 empresas:

1.  Alicorp S.A.A.
2.  Laive S.A.
3.  Unión de Cervecerías Peruanas Backus y Johnston S.A.A.
4.  San Fernando S.A.
5.  Leche Gloria S.A.
6.  Corporación Lindley S.A.
7.  Agroindustrias AIB S.A.
8.  Austral Group S.A.A.
9.  Cervecería San Juan S.A.
10. Agroindustrias San Jacinto S.A.A.
11. Casa Grande S.A.A.
12. Cartavio S.A.A.
13. Agroindustrial Laredo S.A.A.
14. Agro Industrial Paramonga S.A.

La muestra contiene 1.052 observaciones empresa--trimestre completas
para las siete cuentas principales. La cobertura por empresa no es
uniforme: algunas empresas no tienen los 80 trimestres del periodo. La
selección y su justificación deben explicarse con criterios explícitos
de población, actividad económica, disponibilidad y comparabilidad.

**Limitación de alcance:** la clasificación sectorial de la SMV incluye
empresas industriales, agrícolas y pesqueras. La pertinencia de cada
empresa respecto del concepto de "consumo masivo" debe justificarse en
el informe; no basta con que figure como empresa industrial o agrícola
en el catálogo.

## 7. Cuentas financieras

### 7.1. Cuentas principales

  Código SMV   Variable del proyecto      Descripción
  ------------ -------------------------- ---------------------------------------
  `2D01ST`     `ventas`                   Ingresos de actividades ordinarias
  `2D0201`     `costo_ventas`             Costo de ventas
  `2D02ST`     `utilidad_bruta`           Ganancia o pérdida bruta
  `2D0301`     `gastos_administrativos`   Gastos de administración
  `2D0302`     `gastos_ventas`            Gastos de ventas y distribución
  `2D03ST`     `utilidad_operativa`       Ganancia o pérdida operativa
  `2D07ST`     `utilidad_neta`            Ganancia o pérdida neta del ejercicio

### 7.2. Cuentas complementarias

  ---------------------------------------------------------------------------------
  Código SMV        Variable del proyecto                         Descripción
  ----------------- --------------------------------------------- -----------------
  `2D0202`          `otros_costos_operacionales`                  Otros costos
                                                                  operacionales

  `2D0203`          `total_costos_operacionales`                  Total de costos
                                                                  operacionales

  `2D0403`          `otros_ingresos`                              Otros ingresos;
                                                                  la descripción
                                                                  histórica puede
                                                                  incluir "otros
                                                                  ingresos
                                                                  operativos"

  `2D0404`          `otros_gastos`                                Otros gastos; la
                                                                  descripción
                                                                  histórica puede
                                                                  incluir "otros
                                                                  gastos
                                                                  operativos"

  `2D0407`          `ganancia_perdida_baja_activos_financieros`   Ganancia o
                                                                  pérdida por baja
                                                                  de activos
                                                                  financieros
                                                                  medidos al costo
                                                                  amortizado
  ---------------------------------------------------------------------------------

Las cuentas complementarias se conservan separadas. En particular,
`2D0407` se utiliza en una prueba diagnóstica adicional de conciliación
y no se incorpora automáticamente a la fórmula de utilidad operativa.

## 8. Resultados de los controles de calidad

### 8.1. BCRP

-   Series utilizadas: 3.
-   Observaciones mensuales procesadas: 240 por serie.
-   Periodos trimestrales: 80.
-   Valores nulos en las variables macroeconómicas integradas: 0.
-   Periodos BCRP sin correspondencia temporal en la integración: 0.

### 8.2. SMV

-   Archivos históricos leídos: 80.
-   Registros originales leídos: 871.944.
-   Empresas seleccionadas: 14.
-   Observaciones empresa--trimestre completas: 1.052.
-   Registros financieros seleccionados: 11.046.
-   Duplicados por clave empresa--ejercicio--trimestre: 0.
-   Valores nulos en las siete cuentas principales: 0.
-   Observaciones con las siete cuentas principales: 1.052.

**Conciliaciones contables reportadas por el procesamiento:**

-   Utilidad bruta: 1.052 de 1.052 coincidencias con tolerancia de 1,
    bajo la fórmula de control implementada.
-   Utilidad operativa original: 771 de 1.052 coincidencias con
    tolerancia de 1.
-   Prueba diagnóstica que incorpora `2D0407`: 922 de 1.052
    coincidencias con tolerancia de 1.

La prueba con `2D0407` no demuestra que esa cuenta forme parte del
resultado operativo. Se conserva como diagnóstico separado y no
reemplaza el subtotal operativo reportado por la SMV.

### 8.3. Moneda y comparabilidad

El reporte de calidad SMV registra 1.051 observaciones con etiqueta
`Soles` y una con etiqueta `D lares`, correspondiente a Alicorp en
2025-T4 según la revisión realizada.

Esta observación permanece pendiente de cotejo documental. No se ha
aplicado una conversión cambiaria ni se han modificado los importes
originales. Antes de comparar niveles monetarios entre empresas y
periodos, también debe verificarse la escala de presentación de cada
estado financiero.

## 9. Integración BCRP--SMV

La integración se realiza mediante una unión izquierda (`LEFT JOIN`) por
la clave temporal trimestral `periodo`, conservando las observaciones
empresa--trimestre de la SMV.

**Resultado del reporte de integración:**

-   Registros BCRP: 80.
-   Observaciones SMV: 1.052.
-   Observaciones integradas: 1.052.
-   Empresas: 14.
-   Periodos BCRP: 80.
-   Periodos SMV: 80.
-   Periodos BCRP sin correspondencia SMV: 0.
-   Duplicados BCRP: 0.
-   Duplicados SMV: 0.
-   Duplicados integrados: 0.
-   Registros sin correspondencia: 0.
-   Valores nulos en las cuatro variables macroeconómicas: 0.
-   Datos originales modificados: no.

## 10. Indicadores financieros y punto de equilibrio

El proyecto contempla los siguientes indicadores:

-   Margen bruto.
-   Ratio de costo de ventas.
-   Ratio de gastos operativos.
-   Margen operativo.
-   Punto de equilibrio estimado.
-   Margen de seguridad estimado.

Los ratios deben calcularse con ventas positivas y con importes
comparables en moneda y escala. Cuando los costos o gastos se almacenan
con signo negativo, se utilizará su magnitud absoluta en los ratios
correspondientes, sin alterar el signo de los datos fuente.

El punto de equilibrio se calcula como:

`Punto de equilibrio en ventas = Costos fijos / [1 − (Costos variables / Ventas)]`

La SMV no identifica directamente, en las cuentas seleccionadas, qué
proporción de los costos es fija y cuál variable. Por ello, el punto de
equilibrio solo puede presentarse como una estimación bajo supuestos
explícitos, documentados y sujetos a análisis de sensibilidad. No debe
describirse como un dato observado directamente en la SMV.

## 11. Estructura del repositorio

-   `codigo/`: scripts de extracción, procesamiento e integración.
-   `datos_crudos/`: archivos originales descargados de las fuentes
    oficiales.
-   `datos_procesados/`: bases procesadas, base integrada y reportes
    JSON de calidad.
-   `salidas/`: tablas, gráficos y resultados del análisis.
-   `diccionario_variables.xlsx`: diccionario original.
-   `diccionario_variables_2024200497C_REVISADO.xlsx`: versión revisada
    del diccionario.
-   `requirements.txt`: dependencias de Python.
-   `.env.example`: configuración de ejemplo.
-   `log_ejecucion.txt`: registro de ejecución.
-   `incidencias_fuente.md`: incidencias técnicas y soluciones.
-   `README.md`: documentación general del proyecto.

### Archivos procesados principales

-   `datos_procesados/bcrp_mensual_2024200497C.csv`
-   `datos_procesados/bcrp_trimestral_2024200497C.csv`
-   `datos_procesados/smv_panel_financiero_2024200497C.csv`
-   `datos_procesados/control_calidad_smv_2024200497C.json`
-   `datos_procesados/base_integrada_bcrp_smv_2024200497C.csv`
-   `datos_procesados/control_calidad_integracion_2024200497C.json`

## 12. Entorno y ejecución

-   Sistema operativo utilizado: Windows.
-   Lenguaje: Python 3.13.
-   Dependencias: registradas en `requirements.txt`.

Instalación:

``` bash
py -3.13 -m pip install -r requirements.txt
```

### Procesamiento de las bases ya descargadas

Ejecutar desde la carpeta principal del proyecto:

``` bash
py -3.13 -m py_compile codigo/03_procesamiento_bcrp.py
py -3.13 codigo/03_procesamiento_bcrp.py

py -3.13 -m py_compile codigo/04_procesamiento_smv.py
py -3.13 codigo/04_procesamiento_smv.py

py -3.13 -m py_compile codigo/05_integracion_bcrp_smv.py
py -3.13 codigo/05_integracion_bcrp_smv.py
```

Los scripts de extracción requieren conexión con las fuentes oficiales y
pueden estar sujetos a restricciones de acceso. No es necesario volver a
ejecutar las extracciones para reproducir el procesamiento si se
conservan los archivos originales en `datos_crudos/`.

La ejecución debe realizarse en el orden indicado, porque la integración
utiliza las bases procesadas de BCRP y SMV.

## 13. Incidencias y limitaciones pendientes

1.  Se registró una respuesta HTTP 403 del servicio API BCRP desde
    Google Colab. Posteriormente, la extracción automatizada se ejecutó
    en el entorno local de Windows.
2.  La extracción histórica SMV sufrió una interrupción de conexión; se
    reanudó y se verificó la recuperación de los 80 archivos
    trimestrales.
3.  La etiqueta monetaria de Alicorp 2025-T4 requiere cotejo con el
    estado financiero oficial.
4.  Debe verificarse la escala monetaria de los estados financieros por
    empresa y periodo.
5.  Debe justificarse la inclusión de las 14 empresas respecto de la
    población definida en el título de investigación.
6.  Las diferencias de conciliación operativa deben documentarse y
    analizarse; no se deben ajustar importes para forzar coincidencias.
7.  Las definiciones, unidades y endpoints del diccionario deben
    conservar evidencia de su cotejo con la documentación oficial.
8.  Si la rúbrica exige una segunda modalidad de extracción, debe
    verificarse y documentarse por separado antes de declarar cumplido
    ese requisito.

Las incidencias y sus soluciones se documentan en
`incidencias_fuente.md`.

## 14. Repositorio GitHub

https://github.com/NoeliaDelacruz13/finanzas1-unidad2-DeLaCruz-84

## 15. Estado del proyecto

**Estado:** bases BCRP y SMV procesadas e integración ejecutada con
controles de calidad satisfactorios; documentación y análisis académico
en revisión final.

Completado en la versión actual:

-   Extracción histórica BCRP y SMV.
-   Procesamiento de las series macroeconómicas.
-   Selección y procesamiento de 14 empresas.
-   Construcción de 1.052 observaciones empresa--trimestre completas.
-   Integración BCRP--SMV.
-   Reportes de control de calidad.
-   Versión revisada del diccionario de variables.

Pendiente antes de la entrega definitiva:

-   Cotejo documental de la moneda de Alicorp 2025-T4.
-   Verificación de escala monetaria y comparabilidad entre empresas y
    periodos.
-   Justificación metodológica de la población y muestra.
-   Verificación final de definiciones y enlaces oficiales del
    diccionario.
-   Sustento bibliográfico de los indicadores y supuestos del punto de
    equilibrio.
-   Desarrollo y revisión del análisis financiero, tablas y gráficos.
-   Comprobación de todos los requisitos de la rúbrica.
-   Revisión final del repositorio y de los archivos que se publicarán
    en GitHub.

## 16. Finalidad académica

Investigación desarrollada para la asignatura Finanzas I, Unidad II, de
la Universidad Nacional del Centro del Perú.

Los resultados son de uso académico y deben interpretarse considerando
las limitaciones de cobertura, moneda, escala, clasificación sectorial y
estimación de costos fijos y variables.

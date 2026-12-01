
# ============================================================
# PROYECTO: FINANZAS I - UNIDAD II - TEMA 84
# Estudiante: Noelia Judith De La Cruz Espinoza
# Codigo: 2024200497C
# Archivo: 04_procesamiento_smv.py
# Funcion: Limpieza y procesamiento de informacion financiera
# Periodo: 2006-2025
# Fuente: Superintendencia del Mercado de Valores (SMV)
# ============================================================

from pathlib import Path
from datetime import datetime
import pandas as pd
import json
import re

# ------------------------------------------------------------
# 1. RUTAS DEL PROYECTO
# ------------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent
CRUDOS = ROOT / "datos_crudos"
SALIDA = ROOT / "datos_procesados"
LOG = ROOT / "log_ejecucion.txt"

SALIDA.mkdir(parents=True, exist_ok=True)

ARCHIVO_BASE = SALIDA / "smv_panel_financiero_2024200497C.csv"
ARCHIVO_CONTROL = SALIDA / "control_calidad_smv_2024200497C.json"

# ------------------------------------------------------------
# 2. EMPRESAS SELECCIONADAS
# ------------------------------------------------------------

EMPRESAS = {
    "20100055237": "ALICORP S.A.A.",
    "20101024645": "CORPORACION LINDLEY S.A.",
    "20100095450": "LAIVE S.A.",
    "20100190797": "LECHE GLORIA S.A.",
    "20100154308": "SAN FERNANDO S.A.",
    "20100113610": "UNION DE CERVECERIAS PERUANAS BACKUS Y JOHNSTON S.A.A.",
    "20104420282": "AGROINDUSTRIAS AIB S.A.",
    "20338054115": "AUSTRAL GROUP S.A.A.",
    "20128915711": "CERVECERIA SAN JUAN S.A.A.",
    "20116225779": "AGROINDUSTRIAS SAN JACINTO S.A.A.",
    "20131867744": "CARTAVIO S.A.A.",
    "20132377783": "AGROINDUSTRIAL LAREDO S.A.A.",
    "20135948641": "AGRO INDUSTRIAL PARAMONGA S.A.",
    "20131823020": "CASA GRANDE S.A.A."
}



# ------------------------------------------------------------
# 3. CUENTAS FINANCIERAS
# ------------------------------------------------------------

CUENTAS_PRINCIPALES = {
    "2D01ST": "ingresos_ordinarios",
    "2D0201": "costo_ventas",
    "2D02ST": "utilidad_bruta",
    "2D0301": "gastos_administrativos",
    "2D0302": "gastos_ventas",
    "2D03ST": "utilidad_operativa",
    "2D07ST": "utilidad_neta"
}

CUENTAS_COMPLEMENTARIAS = {
    "2D0202": "otros_costos_operacionales",
    "2D0203": "total_costos_operacionales",
    "2D0403": "otros_ingresos",
    "2D0404": "otros_gastos",
 "2D0407":"ganancia_perdida_baja_activos_financieros"
}

CUENTAS = list(CUENTAS_PRINCIPALES) + list(CUENTAS_COMPLEMENTARIAS)

COLUMNAS = [
    "RUC",
    "NombreEmpresa",
    "CIIU",
    "TipoEmpresa",
    "TipoSector",
    "Ejercicio",
    "Trimestre",
    "TipoInformacion",
    "Moneda",
    "Cuenta",
    "DescripcionCuenta",
    "Monto1",
    "Monto2",
    "Monto3",
    "Monto4"
]

CLAVES = ["RUC", "Ejercicio", "Trimestre"]

# ------------------------------------------------------------
# 4. REGISTRO DE EJECUCION
# ------------------------------------------------------------

def registrar(mensaje):
    fecha = datetime.now().astimezone().isoformat()

    with LOG.open("a", encoding="utf-8") as archivo:
        archivo.write(f"{fecha} | {mensaje}\n")

    print(mensaje, flush=True)


def primer_valor(serie):
    valores = serie.dropna().astype(str).str.strip()
    valores = valores[valores.ne("")]

    return valores.iloc[0] if len(valores) else None


def valores_unicos(serie):
    valores = sorted(
        set(
            serie.dropna().astype(str).str.strip()
            .loc[lambda x: x.ne("")]
        )
    )

    if not valores:
        return None

    if len(valores) == 1:
        return valores[0]

    return "MIXTA: " + " | ".join(valores)


# ------------------------------------------------------------
# 5. LECTURA DE LOS ARCHIVOS ORIGINALES
# ------------------------------------------------------------

def leer_archivos():

    archivos = sorted(CRUDOS.glob("smv_*.csv"))

    if len(archivos) != 80:
        raise ValueError(
            f"Se esperaban 80 archivos SMV y se encontraron {len(archivos)}"
        )

    partes = []
    total_registros = 0

    for archivo in archivos:

        df = pd.read_csv(
            archivo,
            dtype=str,
            encoding="utf-8-sig",
            low_memory=False
        )

        faltantes = set(COLUMNAS) - set(df.columns)

        if faltantes:
            raise ValueError(
                f"Columnas faltantes en {archivo.name}: {faltantes}"
            )

        df = df[COLUMNAS].copy()

        total_registros += len(df)
        partes.append(df)

        registrar(
            f"ARCHIVO LEIDO | {archivo.name} | {len(df)} registros"
        )

    datos = pd.concat(partes, ignore_index=True)

    return datos, archivos, total_registros


# ------------------------------------------------------------
# 6. SELECCION DE EMPRESAS Y CUENTAS
# ------------------------------------------------------------

def procesar():

    registrar("INICIO DEL PROCESAMIENTO HISTORICO SMV")

    df, archivos, total_crudo = leer_archivos()

    # Normalizar identificadores de texto sin modificar los CSV.
    for columna in [
        "RUC", "NombreEmpresa", "CIIU", "TipoEmpresa",
        "TipoSector", "Ejercicio", "Trimestre",
        "TipoInformacion", "Moneda", "Cuenta"
    ]:
        df[columna] = df[columna].astype("string").str.strip()

    df["RUC"] = df["RUC"].str.replace(
        r"\.0$", "", regex=True
    )

    df["Cuenta"] = df["Cuenta"].str.upper()

    # Seleccionar empresas y cuentas autorizadas.
    df = df[
        df["RUC"].isin(EMPRESAS)
        & df["Cuenta"].isin(CUENTAS)
    ].copy()

    if df.empty:
        raise ValueError("No se encontraron registros de las empresas seleccionadas")

    # --------------------------------------------------------
    # 7. VALIDACION DE PERIODOS
    # --------------------------------------------------------

    df["Ejercicio_num"] = pd.to_numeric(
        df["Ejercicio"], errors="coerce"
    )

    df["Trimestre_num"] = pd.to_numeric(
        df["Trimestre"].str.extract(r"([1-4])")[0],
        errors="coerce"
    )

    if df[["Ejercicio_num", "Trimestre_num"]].isna().any().any():
        raise ValueError("Se encontraron ejercicios o trimestres invalidos")

    df["Ejercicio_num"] = df["Ejercicio_num"].astype(int)
    df["Trimestre_num"] = df["Trimestre_num"].astype(int)

    df["periodo"] = (
        df["Ejercicio_num"].astype(str)
        + "-T"
        + df["Trimestre_num"].astype(str)
    )

    # --------------------------------------------------------
    # 8. VALIDACION DE IMPORTES
    # --------------------------------------------------------

    for columna in ["Monto1", "Monto2", "Monto3", "Monto4"]:
        df[columna] = pd.to_numeric(
            df[columna], errors="coerce"
        )

    # Monto1 se utiliza como importe trimestral.
    # Monto3 y Monto4 se conservan para trazabilidad.

    # --------------------------------------------------------
    # 9. CONTROL DE DUPLICADOS
    # --------------------------------------------------------

    clave_cuenta = CLAVES + ["Cuenta"]

    duplicados = int(
        df.duplicated(clave_cuenta, keep=False).sum()
    )

    if duplicados:
        raise ValueError(
            f"Existen {duplicados} registros repetidos por clave financiera. "
            "Se requiere revision antes de continuar."
        )

    # --------------------------------------------------------
    # 10. VALIDACION DE TIPO DE INFORMACION
    # --------------------------------------------------------

    tipos = sorted(
        df["TipoInformacion"].dropna().unique().tolist()
    )

    # Se conserva el tipo original. No se mezclan formatos.

    # --------------------------------------------------------
    # 11. METADATOS POR EMPRESA Y TRIMESTRE
    # --------------------------------------------------------

    metadata = (
        df.groupby(CLAVES, dropna=False)
        .agg(
            nombre_empresa=("NombreEmpresa", primer_valor),
            ciiu=("CIIU", primer_valor),
            tipo_empresa=("TipoEmpresa", primer_valor),
            tipo_sector=("TipoSector", primer_valor),
            tipo_informacion=("TipoInformacion", valores_unicos),
            moneda_original=("Moneda", valores_unicos)
        )
    )

    # --------------------------------------------------------
    # 12. TRANSFORMACION A FORMATO PANEL
    # --------------------------------------------------------

    panel = df.pivot(
        index=CLAVES,
        columns="Cuenta",
        values="Monto1"
    )

    panel = panel.reindex(columns=CUENTAS)

    base = metadata.join(panel).reset_index()

    base["periodo"] = (
        base["Ejercicio"].astype(str)
        + "-T"
        + base["Trimestre"].astype(str).str.extract(r"([1-4])")[0]
    )

    # Renombrar las cuentas con nombres descriptivos.
    nombres = {
        **CUENTAS_PRINCIPALES,
        **CUENTAS_COMPLEMENTARIAS
    }

    base = base.rename(columns=nombres)

    # --------------------------------------------------------
    # 13. CONTROL DE COMPLETITUD
    # --------------------------------------------------------

    columnas_principales = list(
        CUENTAS_PRINCIPALES.values()
    )

    base["cuentas_principales_presentes"] = (
        base[columnas_principales].notna().sum(axis=1)
    )

    base["cuentas_principales_completas"] = (
        base["cuentas_principales_presentes"] == 7
    )

    # --------------------------------------------------------
    # 14. MAGNITUDES POSITIVAS COMPLEMENTARIAS
    # --------------------------------------------------------

    # Se mantienen los importes originales con su signo.
    # Estas columnas auxiliares muestran magnitudes absolutas.

    for columna in [
        "costo_ventas",
        "gastos_administrativos",
        "gastos_ventas",
        "otros_costos_operacionales",
        "total_costos_operacionales",
        "otros_gastos"
    ]:
        base[columna + "_magnitud"] = base[columna].abs()

    # --------------------------------------------------------
    # 15. ALERTA DE MONEDA DE ALICORP
    # --------------------------------------------------------

    condicion_alicorp = (
        (base["RUC"] == "20100055237")
        & (base["Ejercicio"].astype(int) == 2025)
        & (base["Trimestre"].str.extract(r"([1-4])")[0] == "4")
    )

    base["alerta_moneda"] = "SIN_ALERTA"

    base.loc[
        condicion_alicorp,
        "alerta_moneda"
    ] = "REVISAR_MONEDA_DECLARADA_POR_SMV"

    # No se modifica moneda_original.
    # No se convierte ningun importe.

    # --------------------------------------------------------
    # 16. CONCILIACION DE UTILIDAD BRUTA
    # --------------------------------------------------------

    costo_conciliacion = base[
        "total_costos_operacionales"
    ].fillna(base["costo_ventas"])

    base["diferencia_utilidad_bruta"] = (
        base["ingresos_ordinarios"]
        + costo_conciliacion
        - base["utilidad_bruta"]
    )

    base["control_utilidad_bruta"] = (
        base["diferencia_utilidad_bruta"].abs() <= 1
    )

    # --------------------------------------------------------
    # 17. CONCILIACION DE UTILIDAD OPERATIVA
    # --------------------------------------------------------

    # Control diagnostico de conciliacion operativa original.

    base["diferencia_utilidad_operativa"] = (
        base["utilidad_bruta"]
        + base["gastos_administrativos"]
        + base["gastos_ventas"]
        + base["otros_ingresos"].fillna(0)
        + base["otros_gastos"].fillna(0)
        - base["utilidad_operativa"]
    )

    base["control_utilidad_operativa"] = (
        base["diferencia_utilidad_operativa"].abs() <= 1
    )

    # Prueba diagnostica adicional con la cuenta 2D0407.
    # No implica que esta cuenta pertenezca al resultado operativo.

    base["diferencia_operativa_con_2D0407"] = (
        base["diferencia_utilidad_operativa"]
        + base["ganancia_perdida_baja_activos_financieros"].fillna(0)
    )

    base["control_operativa_con_2D0407"] = (
        base["diferencia_operativa_con_2D0407"].abs() <= 1
    )

    base["cuenta_2D0407_disponible"] = (
        base["ganancia_perdida_baja_activos_financieros"].notna()
    )

    # Se conservan los importes oficiales reportados por la SMV.


    # --------------------------------------------------------
    # 18. ORDENAR Y GUARDAR LA BASE
    # --------------------------------------------------------

    base = base.sort_values(
        ["RUC", "Ejercicio", "Trimestre"]
    ).reset_index(drop=True)

    base.to_csv(
        ARCHIVO_BASE,
        index=False,
        encoding="utf-8-sig"
    )

    # --------------------------------------------------------
    # 19. GENERAR REPORTE DE CALIDAD
    # --------------------------------------------------------

    cobertura = (
        base.groupby("RUC")
        .agg(
            empresa=("nombre_empresa", "first"),
            primer_anio=("Ejercicio", "min"),
            ultimo_anio=("Ejercicio", "max"),
            trimestres=("periodo", "nunique"),
            observaciones_completas=(
                "cuentas_principales_completas", "sum"
            )
        )
    )

    cobertura_dict = {}

    for ruc, fila in cobertura.iterrows():
        cobertura_dict[str(ruc)] = {
            "empresa": str(fila["empresa"]),
            "primer_anio": int(fila["primer_anio"]),
            "ultimo_anio": int(fila["ultimo_anio"]),
            "trimestres": int(fila["trimestres"]),
            "observaciones_completas": int(
                fila["observaciones_completas"]
            )
        }

    monedas = (
        base["moneda_original"]
        .fillna("SIN_DATO")
        .value_counts()
        .to_dict()
    )

    control = {
        "proyecto": "Finanzas I - Unidad II - Tema 84",
        "codigo": "2024200497C",
        "fuente": "SMV",
        "periodo": "2006-2025",
        "fecha_procesamiento": datetime.now().astimezone().isoformat(),
        "archivos_crudos_leidos": len(archivos),
        "registros_crudos_leidos": int(total_crudo),
        "empresas_seleccionadas": int(base["RUC"].nunique()),
        "observaciones_empresa_trimestre": int(len(base)),
        "registros_financieros_seleccionados": int(len(df)),
        "cuentas_principales": list(CUENTAS_PRINCIPALES),
        "cuentas_complementarias": list(CUENTAS_COMPLEMENTARIAS),
        "duplicados_por_clave": int(duplicados),
        "valores_nulos_cuentas_principales": {
            columna: int(base[nombres[columna]].isna().sum())
            for columna in CUENTAS_PRINCIPALES
        },
        "observaciones_con_siete_cuentas": int(
            base["cuentas_principales_completas"].sum()
        ),
        "monedas_originales": {
            str(k): int(v) for k, v in monedas.items()
        },
        "alertas_monetarias": int(
            (base["alerta_moneda"] != "SIN_ALERTA").sum()
        ),
        "conciliacion_utilidad_bruta": {
            "coincidencias_tolerancia_1": int(
                base["control_utilidad_bruta"].sum()
            ),
            "total": int(len(base))
        },
        "conciliacion_utilidad_operativa": {
            "coincidencias_tolerancia_1": int(
                base["control_utilidad_operativa"].sum()
            ),
            "total": int(len(base))
        },
                "conciliacion_operativa_con_2D0407": {
            "coincidencias_tolerancia_1": int(
                base["control_operativa_con_2D0407"].sum()
            ),
            "total": int(len(base)),
            "cuenta_2D0407_disponible": int(
                base["cuenta_2D0407_disponible"].sum()
            )
        },
        "cobertura_por_empresa": cobertura_dict,
        "tipos_informacion": tipos,
        "datos_crudos_modificados": False
    }

    ARCHIVO_CONTROL.write_text(
        json.dumps(control, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    # --------------------------------------------------------
    # 20. REGISTRO FINAL
    # --------------------------------------------------------

    registrar(
        f"PROCESAMIENTO SMV COMPLETADO | "
        f"{len(base)} observaciones empresa-trimestre | "
        f"{len(df)} registros financieros"
    )

    registrar(f"BASE GENERADA | {ARCHIVO_BASE.name}")
    registrar(f"CONTROL GENERADO | {ARCHIVO_CONTROL.name}")

    print("\nRESULTADO DEL PROCESAMIENTO")
    print(json.dumps(control, indent=4, ensure_ascii=False))

    print("\nARCHIVO PRINCIPAL:", ARCHIVO_BASE)
    print("REPORTE DE CALIDAD:", ARCHIVO_CONTROL)


# ------------------------------------------------------------
# 21. EJECUCION PRINCIPAL
# ------------------------------------------------------------

if __name__ == "__main__":
    try:
        procesar()
    except Exception as error:
        registrar(f"ERROR EN PROCESAMIENTO SMV | {error}")
        raise

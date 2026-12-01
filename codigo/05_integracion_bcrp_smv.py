
# ============================================================
# PROYECTO: FINANZAS I - UNIDAD II - TEMA 84
# Estudiante: Noelia Judith De La Cruz Espinoza
# Codigo: 2024200497C
# Archivo: 05_integracion_bcrp_smv.py
# Funcion: Integracion de informacion BCRP y SMV
# Periodo: 2006-2025
# ============================================================

from pathlib import Path
from datetime import datetime
import pandas as pd
import json

# ------------------------------------------------------------
# 1. RUTAS DEL PROYECTO
# ------------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

PROCESADOS = ROOT / "datos_procesados"
PROCESADOS.mkdir(parents=True, exist_ok=True)

LOG = ROOT / "log_ejecucion.txt"

ARCHIVO_BCRP = (
    PROCESADOS / "bcrp_trimestral_2024200497C.csv"
)

ARCHIVO_SMV = (
    PROCESADOS / "smv_panel_financiero_2024200497C.csv"
)

ARCHIVO_INTEGRADO = (
    PROCESADOS / "base_integrada_bcrp_smv_2024200497C.csv"
)

ARCHIVO_CONTROL = (
    PROCESADOS / "control_calidad_integracion_2024200497C.json"
)

VARIABLES_BCRP = [
    "ipc_trimestral_pct",
    "ipm_trimestral_pct",
    "tipo_cambio_fin_trimestre",
    "meses"
]

# ------------------------------------------------------------
# 2. REGISTRO DE EJECUCION
# ------------------------------------------------------------

def registrar(mensaje):

    fecha = datetime.now().astimezone().isoformat()

    with LOG.open("a", encoding="utf-8") as archivo:
        archivo.write(f"{fecha} | {mensaje}\n")

    print(mensaje, flush=True)


# ------------------------------------------------------------
# 3. INTEGRACION DE BASES
# ------------------------------------------------------------

def integrar():

    registrar("INICIO DE INTEGRACION BCRP-SMV")

    # Verificar existencia de archivos.

    for archivo in [ARCHIVO_BCRP, ARCHIVO_SMV]:

        if not archivo.exists():
            raise FileNotFoundError(
                f"No se encontro el archivo: {archivo}"
            )

    # --------------------------------------------------------
    # 4. LEER BASES PROCESADAS
    # --------------------------------------------------------

    bcrp = pd.read_csv(
        ARCHIVO_BCRP,
        encoding="utf-8-sig"
    )

    smv = pd.read_csv(
        ARCHIVO_SMV,
        dtype={"RUC": str},
        encoding="utf-8-sig"
    )

    registrar(f"BCRP LEIDO | {len(bcrp)} registros")
    registrar(f"SMV LEIDA | {len(smv)} observaciones")

    # --------------------------------------------------------
    # 5. VALIDAR ESTRUCTURA
    # --------------------------------------------------------

    requeridas_bcrp = [
        "anio",
        "trimestre",
        *VARIABLES_BCRP
    ]

    requeridas_smv = [
        "RUC",
        "Ejercicio",
        "Trimestre",
        "periodo"
    ]

    faltantes_bcrp = (
        set(requeridas_bcrp) - set(bcrp.columns)
    )

    faltantes_smv = (
        set(requeridas_smv) - set(smv.columns)
    )

    if faltantes_bcrp:
        raise ValueError(
            f"Columnas faltantes BCRP: {faltantes_bcrp}"
        )

    if faltantes_smv:
        raise ValueError(
            f"Columnas faltantes SMV: {faltantes_smv}"
        )

    # --------------------------------------------------------
    # 6. CONSTRUIR CLAVE TEMPORAL BCRP
    # --------------------------------------------------------

    bcrp["anio"] = pd.to_numeric(
        bcrp["anio"], errors="raise"
    ).astype(int)

    bcrp["trimestre"] = pd.to_numeric(
        bcrp["trimestre"], errors="raise"
    ).astype(int)

    if not bcrp["trimestre"].between(1, 4).all():
        raise ValueError("Trimestres BCRP invalidos")

    bcrp["periodo"] = (
        bcrp["anio"].astype(str)
        + "-T"
        + bcrp["trimestre"].astype(str)
    )

    # --------------------------------------------------------
    # 7. VALIDAR PERIODOS BCRP
    # --------------------------------------------------------

    duplicados_bcrp = int(
        bcrp["periodo"].duplicated().sum()
    )

    if duplicados_bcrp:
        raise ValueError(
            "Existen periodos duplicados en BCRP"
        )

    if len(bcrp) != 80:
        raise ValueError(
            f"Se esperaban 80 periodos BCRP: {len(bcrp)}"
        )

    if bcrp[VARIABLES_BCRP].isna().any().any():
        raise ValueError(
            "Existen valores nulos en las variables BCRP"
        )

    # --------------------------------------------------------
    # 8. VALIDAR PERIODOS SMV
    # --------------------------------------------------------

    smv["periodo"] = (
        smv["periodo"].astype(str).str.strip()
    )

    smv["Ejercicio"] = pd.to_numeric(
        smv["Ejercicio"], errors="raise"
    ).astype(int)

    smv["RUC"] = smv["RUC"].astype(str).str.strip()

    duplicados_smv = int(
        smv.duplicated(
            ["RUC", "Ejercicio", "Trimestre"]
        ).sum()
    )

    if duplicados_smv:
        raise ValueError(
            "Existen claves empresa-trimestre duplicadas en SMV"
        )

    # --------------------------------------------------------
    # 9. VALIDAR CORRESPONDENCIA TEMPORAL
    # --------------------------------------------------------

    periodos_bcrp = set(bcrp["periodo"])
    periodos_smv = set(smv["periodo"])

    periodos_sin_bcrp = sorted(
        periodos_smv - periodos_bcrp
    )

    periodos_sin_smv = sorted(
        periodos_bcrp - periodos_smv
    )

    if periodos_sin_bcrp:
        raise ValueError(
            f"Periodos SMV sin correspondencia BCRP: "
            f"{periodos_sin_bcrp}"
        )

    if len(periodos_bcrp) != 80:
        raise ValueError(
            "La cobertura temporal BCRP no es de 80 periodos"
        )

    # --------------------------------------------------------
    # 10. INTEGRAR MEDIANTE LEFT JOIN
    # --------------------------------------------------------

    integrado = smv.merge(
        bcrp[
            ["periodo", *VARIABLES_BCRP]
        ],
        on="periodo",
        how="left",
        validate="many_to_one",
        indicator=True
    )

    # --------------------------------------------------------
    # 11. CONTROL DE INTEGRACION
    # --------------------------------------------------------

    registros_sin_correspondencia = int(
        (integrado["_merge"] != "both").sum()
    )

    if registros_sin_correspondencia:
        raise ValueError(
            "Existen observaciones SMV sin correspondencia BCRP"
        )

    integrado = integrado.drop(columns=["_merge"])

    if len(integrado) != len(smv):
        raise ValueError(
            "La integracion modifico el numero de observaciones SMV"
        )

    if integrado[VARIABLES_BCRP].isna().any().any():
        raise ValueError(
            "La base integrada presenta valores macroeconomicos nulos"
        )

    duplicados_finales = int(
        integrado.duplicated(
            ["RUC", "Ejercicio", "Trimestre"]
        ).sum()
    )

    if duplicados_finales:
        raise ValueError(
            "Se encontraron duplicados en la base integrada"
        )

    # --------------------------------------------------------
    # 12. ORDENAR Y GUARDAR
    # --------------------------------------------------------

    integrado = integrado.sort_values(
        ["RUC", "Ejercicio", "Trimestre"]
    ).reset_index(drop=True)

    integrado.to_csv(
        ARCHIVO_INTEGRADO,
        index=False,
        encoding="utf-8-sig"
    )

    # --------------------------------------------------------
    # 13. GENERAR REPORTE DE CALIDAD
    # --------------------------------------------------------

    control = {
        "proyecto": "Finanzas I - Unidad II - Tema 84",
        "codigo": "2024200497C",
        "fuentes": ["BCRP", "SMV"],
        "periodo_estudio": "2006-2025",
        "fecha_integracion": datetime.now().astimezone().isoformat(),
        "registros_bcrp": int(len(bcrp)),
        "observaciones_smv": int(len(smv)),
        "observaciones_integradas": int(len(integrado)),
        "empresas": int(integrado["RUC"].nunique()),
        "periodos_bcrp": int(bcrp["periodo"].nunique()),
        "periodos_smv": int(smv["periodo"].nunique()),
        "periodos_bcrp_sin_smv": periodos_sin_smv,
        "duplicados_bcrp": duplicados_bcrp,
        "duplicados_smv": duplicados_smv,
        "duplicados_integrados": duplicados_finales,
        "registros_sin_correspondencia": registros_sin_correspondencia,
        "variables_macroeconomicas": VARIABLES_BCRP,
        "valores_nulos_macro": {
            c: int(integrado[c].isna().sum())
            for c in VARIABLES_BCRP
        },
        "metodo_integracion": "LEFT JOIN por periodo trimestral",
        "datos_originales_modificados": False
    }

    ARCHIVO_CONTROL.write_text(
        json.dumps(
            control,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    # --------------------------------------------------------
    # 14. RESULTADOS
    # --------------------------------------------------------

    registrar(
        f"INTEGRACION COMPLETADA | "
        f"{len(integrado)} observaciones | "
        f"{integrado['RUC'].nunique()} empresas"
    )

    print("\nREPORTE DE INTEGRACION")
    print(
        json.dumps(
            control,
            indent=4,
            ensure_ascii=False
        )
    )

    print("\nBASE INTEGRADA:", ARCHIVO_INTEGRADO)
    print("REPORTE DE CALIDAD:", ARCHIVO_CONTROL)


# ------------------------------------------------------------
# 15. EJECUCION PRINCIPAL
# ------------------------------------------------------------

if __name__ == "__main__":

    try:
        integrar()

    except Exception as error:

        registrar(f"ERROR EN INTEGRACION | {error}")
        raise

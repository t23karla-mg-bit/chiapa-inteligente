import pandas as pd
import json
import re
import unicodedata

from pathlib import Path
from datetime import datetime, timezone
from conexion_s3 import subir_archivo, descargar_archivo

# =====================================================
# 1. CONFIGURACION DE RUTAS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW = BASE_DIR / "data" / "raw"
PROCESSED = BASE_DIR / "data" / "processed"
RESULTADOS = BASE_DIR / "resultados"

PROCESSED.mkdir(parents=True, exist_ok=True)
RESULTADOS.mkdir(parents=True, exist_ok=True)

ARCHIVO_ENTRADA = RAW / "quejas_ciudadanas_v4_300.csv"

ARCHIVO_SALIDA = PROCESSED / "quejas_procesadas.csv"

ARCHIVO_REPORTE = RESULTADOS / "reporte_calidad.json"

CATEGORIAS = [
    "Agua potable",
    "Alumbrado público",
    "Residuos sólidos",
    "Infraestructura vial",
    "Drenaje",
    "Espacios públicos"
]

PRIORIDADES = ["Alta", "Media", "Baja"]

COLUMNAS_REQUERIDAS = [
    "id_queja",
    "descripcion",
    "categoria",
    "prioridad",
    "municipio",
    "estado",
    "estado_atencion",
    "fuente",
    "es_sintetico",
    "grupo_plantilla"
]

print("=" * 60)
print("CHIAPA INTELIGENTE")
print("PIPELINE ETL DE QUEJAS CIUDADANAS")
print("=" * 60)

# =====================================================
# 2. EXTRACCION DESDE AWS S3
# =====================================================

print("\n--- EXTRACCION ---")

descargar_archivo(
    "raw/quejas_ciudadanas_v4_300.csv",
    ARCHIVO_ENTRADA
)

df = pd.read_csv(
    ARCHIVO_ENTRADA,
    encoding="utf-8-sig"
)

registros_originales = len(df)

print(f"Registros originales: {registros_originales}")
print(f"Columnas originales: {len(df.columns)}")

faltantes = [
    columna
    for columna in COLUMNAS_REQUERIDAS
    if columna not in df.columns
]

if faltantes:
    raise ValueError(f"Columnas faltantes: {faltantes}")

# =====================================================
# 3. ANALISIS DE CALIDAD
# =====================================================

print("\n--- ANALISIS DE CALIDAD ---")

nulos_originales = df.isnull().sum()

print("\nValores nulos por columna:")
print(nulos_originales)

duplicados_originales = int(
    df.duplicated().sum()
)

print(f"\nRegistros duplicados: {duplicados_originales}")

# =====================================================
# 4. LIMPIEZA DE DATOS
# =====================================================

print("\n--- LIMPIEZA ---")

df = df.dropna(
    subset=COLUMNAS_REQUERIDAS
).copy()

for columna in df.select_dtypes(include=["object", "string"]).columns:

    df[columna] = df[columna].str.strip()

df = df[
    df["descripcion"].str.len() > 0
].copy()

df = df[
    df["categoria"].isin(CATEGORIAS)
].copy()

df = df[
    df["prioridad"].isin(PRIORIDADES)
].copy()

df = df[
    df["municipio"].str.casefold() == "san josé chiapa"
].copy()

df = df[
    df["estado"].str.casefold() == "puebla"
].copy()

df = df.drop_duplicates(
    subset=["id_queja"]
)

# =====================================================
# 5. NORMALIZACION DEL TEXTO
# =====================================================

def limpiar_texto(texto):

    texto = str(texto).lower()

    texto = unicodedata.normalize(
        "NFC",
        texto
    )

    texto = re.sub(
        r"https?://\S+|www\.\S+",
        " ",
        texto
    )

    texto = re.sub(
        r"[^\w\sáéíóúüñ]",
        " ",
        texto
    )

    texto = re.sub(
        r"\s+",
        " ",
        texto
    ).strip()

    return texto


df["texto_limpio"] = df["descripcion"].apply(
    limpiar_texto
)

df = df[
    df["texto_limpio"].str.len() > 0
].copy()

df = df.drop_duplicates(
    subset=["texto_limpio"]
)

# =====================================================
# 6. INGENIERIA DE CARACTERISTICAS
# =====================================================

df["longitud_texto"] = df[
    "texto_limpio"
].str.len()

df["numero_palabras"] = df[
    "texto_limpio"
].str.split().str.len()

# =====================================================
# 7. DETECCION DE VALORES ATIPICOS
# =====================================================

print("\n--- VALORES ATIPICOS ---")

atipicos = {}

for columna in [
    "longitud_texto",
    "numero_palabras"
]:

    q1 = df[columna].quantile(0.25)
    q3 = df[columna].quantile(0.75)

    iqr = q3 - q1

    limite_inferior = q1 - 1.5 * iqr
    limite_superior = q3 + 1.5 * iqr

    cantidad = int(
        (
            (df[columna] < limite_inferior)
            |
            (df[columna] > limite_superior)
        ).sum()
    )

    atipicos[columna] = cantidad

    print(f"{columna}: {cantidad} valores atipicos")

# Los textos atipicos se conservan porque una queja
# extensa o breve no necesariamente es incorrecta.

# =====================================================
# 8. DISTRIBUCION FINAL
# =====================================================

print("\n--- DISTRIBUCION POR CATEGORIA ---")

print(df["categoria"].value_counts())

print("\n--- DISTRIBUCION POR PRIORIDAD ---")

print(df["prioridad"].value_counts())

print("\n--- RESUMEN ESTADISTICO ---")

print(
    df[
        ["longitud_texto", "numero_palabras"]
    ].describe()
)

# =====================================================
# 9. GUARDAR DATASET PROCESADO
# =====================================================

df = df.reset_index(drop=True)

df.to_csv(
    ARCHIVO_SALIDA,
    index=False,
    encoding="utf-8-sig"
)

# =====================================================
# 10. REPORTE DE CALIDAD
# =====================================================

reporte = {
    "proyecto": "Chiapa Inteligente",
    "fecha_procesamiento": datetime.now(
        timezone.utc
    ).isoformat(),
    "fuente": "Dataset contextualizado V4",
    "registros_originales": registros_originales,
    "registros_procesados": len(df),
    "registros_eliminados": registros_originales - len(df),
    "duplicados_originales": duplicados_originales,
    "nulos_originales": {
        clave: int(valor)
        for clave, valor in nulos_originales.items()
    },
    "nulos_finales": int(df.isnull().sum().sum()),
    "valores_atipicos": atipicos,
    "distribucion_categorias": {
        clave: int(valor)
        for clave, valor in df["categoria"].value_counts().items()
    },
    "distribucion_prioridades": {
        clave: int(valor)
        for clave, valor in df["prioridad"].value_counts().items()
    }
}

with open(
    ARCHIVO_REPORTE,
    "w",
    encoding="utf-8"
) as archivo:

    json.dump(
        reporte,
        archivo,
        indent=4,
        ensure_ascii=False
    )

# =====================================================
# 11. CARGA A AWS S3
# =====================================================

print("\n--- CARGA A AWS S3 ---")

subir_archivo(
    ARCHIVO_SALIDA,
    "processed/quejas_procesadas.csv"
)

subir_archivo(
    ARCHIVO_REPORTE,
    "metadata/reporte_calidad.json"
)

# =====================================================
# 12. RESULTADOS FINALES
# =====================================================

print("\n" + "=" * 60)

print(f"Registros originales: {registros_originales}")
print(f"Registros procesados: {len(df)}")
print(f"Registros eliminados: {registros_originales - len(df)}")
print(f"Valores nulos finales: {df.isnull().sum().sum()}")

print("\nPIPELINE ETL FINALIZADO CORRECTAMENTE")

print("=" * 60)
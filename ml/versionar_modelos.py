
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

import boto3
import pandas as pd
from dotenv import load_dotenv


# =====================================================
# 1. CONFIGURACION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

BUCKET = "chiapa-inteligente"

VERSION = "0.1.0-provisional"

PREFIJO = f"versiones/{VERSION}"

s3 = boto3.client(
    "s3",
    region_name="us-east-1"
)

ARCHIVOS = {
    "modelo_categoria.pkl":
        BASE_DIR / "modelos" / "modelo_categoria.pkl",

    "modelo_prioridad.pkl":
        BASE_DIR / "modelos" / "modelo_prioridad.pkl",

    "metricas_modelos.csv":
        BASE_DIR / "resultados" / "metricas_modelos.csv",

    "metadata_entrenamiento.json":
        BASE_DIR / "resultados" / "metadata_entrenamiento.json",

    "reporte_calidad.json":
        BASE_DIR / "resultados" / "reporte_calidad.json",

    "matriz_confusion_categoria.png":
        BASE_DIR / "resultados" / "matriz_confusion_categoria.png",

    "matriz_confusion_prioridad.png":
        BASE_DIR / "resultados" / "matriz_confusion_prioridad.png",

    "comparacion_algoritmos.csv":
        BASE_DIR / "resultados" / "comparacion_algoritmos.csv",

    "division_dataset.csv":
        BASE_DIR / "resultados" / "division_dataset.csv"
}


# =====================================================
# 2. FUNCIONES AUXILIARES
# =====================================================

def calcular_hash(ruta):

    sha256 = hashlib.sha256()

    with open(ruta, "rb") as archivo:

        for bloque in iter(
            lambda: archivo.read(65536),
            b""
        ):

            sha256.update(bloque)

    return sha256.hexdigest()


# =====================================================
# 3. VERIFICAR ARCHIVOS
# =====================================================

print("=" * 65)
print("CHIAPA INTELIGENTE - VERSIONAMIENTO MLOPS")
print("=" * 65)

print("\nVersion:", VERSION)

for nombre, ruta in ARCHIVOS.items():

    if not ruta.is_file():

        raise FileNotFoundError(
            f"No se encontro el archivo: {ruta}"
        )

    print(f"[OK] {nombre}")


# =====================================================
# 4. EVITAR SOBRESCRITURA
# =====================================================

respuesta = s3.list_objects_v2(
    Bucket=BUCKET,
    Prefix=f"{PREFIJO}/",
    MaxKeys=1
)

if respuesta.get("KeyCount", 0) > 0:

    raise SystemExit(
        f"La version {VERSION} ya contiene archivos. "
        "No se sobrescribira."
    )


# =====================================================
# 5. LEER METRICAS
# =====================================================

metricas = pd.read_csv(
    ARCHIVOS["metricas_modelos.csv"]
)

print("\nMETRICAS REGISTRADAS:")

print(metricas.to_string(index=False))


# =====================================================
# 6. SUBIR ARTEFACTOS VERSIONADOS
# =====================================================

artefactos = []

print("\nSUBIENDO ARTEFACTOS A S3")

for nombre, ruta in ARCHIVOS.items():

    clave = f"{PREFIJO}/{nombre}"

    contenido = ruta.read_bytes()

    s3.put_object(
        Bucket=BUCKET,
        Key=clave,
        Body=contenido,
        IfNoneMatch="*"
    )

    artefactos.append({
        "archivo": nombre,
        "ruta_s3": f"s3://{BUCKET}/{clave}",
        "tamano_bytes": ruta.stat().st_size,
        "sha256": calcular_hash(ruta)
    })

    print(f"[OK] {clave}")


# =====================================================
# 7. CREAR MANIFIESTO DE VERSION
# =====================================================

manifiesto = {

    "proyecto": "Chiapa Inteligente",

    "version": VERSION,

    "fecha_versionamiento":
        datetime.now(timezone.utc).isoformat(),

    "municipio": "San José Chiapa",

    "estado": "Puebla",

    "origen_datos": "Dataset sintetico provisional",

    "numero_registros": 300,

    "entorno": "AWS EC2 Ubuntu",

    "estado_version": "Respaldo academico provisional",

    "aprobado_produccion_real": False,

    "revision_humana_obligatoria": True,

    "artefactos": artefactos,

    "metricas": json.loads(
        metricas.to_json(orient="records")
    ),

    "observaciones": (
        "Version respaldada para demostracion academica. "
        "Requiere entrenamiento y validacion con datos reales."
    )
}


# =====================================================
# 8. GUARDAR MANIFIESTO
# =====================================================

ruta_manifiesto = (
    BASE_DIR
    / "resultados"
    / f"manifiesto_{VERSION}.json"
)

with open(
    ruta_manifiesto,
    "w",
    encoding="utf-8"
) as archivo:

    json.dump(
        manifiesto,
        archivo,
        indent=4,
        ensure_ascii=False
    )

s3.put_object(
    Bucket=BUCKET,
    Key=f"{PREFIJO}/manifiesto.json",
    Body=ruta_manifiesto.read_bytes(),
    ContentType="application/json",
    IfNoneMatch="*"
)


# =====================================================
# 9. RESUMEN
# =====================================================

print("\n" + "=" * 65)

print("VERSIONAMIENTO COMPLETADO")

print("Version:", VERSION)

print("Artefactos:", len(artefactos))

print("Destino:", f"s3://{BUCKET}/{PREFIJO}/")

print("Manifiesto:", ruta_manifiesto)

print("Modelos activos: SIN MODIFICACIONES")

print("=" * 65)


import os
import sys
import json
import uuid
import shutil
import hashlib
import subprocess

from pathlib import Path
from datetime import datetime, timezone

import boto3
from dotenv import load_dotenv


# =====================================================
# 1. CONFIGURACION GENERAL
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

BUCKET = os.getenv(
    "S3_BUCKET",
    "chiapa-inteligente"
)

REGION = os.getenv(
    "AWS_DEFAULT_REGION",
    "us-east-1"
)

s3 = boto3.client(
    "s3",
    region_name=REGION
)

FECHA = datetime.now(timezone.utc)

VERSION = (
    "candidato-"
    + FECHA.strftime("%Y%m%d-%H%M%S")
    + "-"
    + uuid.uuid4().hex[:8]
)

PREFIJO = f"versiones/{VERSION}"

RUN_DIR = BASE_DIR / "ejecuciones" / VERSION

RAW_KEY = "raw/quejas_ciudadanas_v4_300.csv"

UMBRALES = {
    "registros_minimos": 300,
    "f1_categoria": 0.70,
    "f1_prioridad": 0.70,
    "recall_alta": 0.75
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


def leer_json(ruta):

    with open(ruta, encoding="utf-8") as archivo:

        return json.load(archivo)


def guardar_json(ruta, contenido):

    ruta.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        ruta,
        "w",
        encoding="utf-8"
    ) as archivo:

        json.dump(
            contenido,
            archivo,
            indent=4,
            ensure_ascii=False
        )


def subir_versionado(ruta, clave):

    s3.put_object(
        Bucket=BUCKET,
        Key=f"{PREFIJO}/{clave}",
        Body=ruta.read_bytes(),
        IfNoneMatch="*"
    )


def ejecutar_script(nombre):

    print("\n" + "=" * 65)

    print(f"EJECUTANDO: {nombre}")

    print("=" * 65, flush=True)

    entorno = os.environ.copy()

    entorno["S3_BUCKET"] = BUCKET

    entorno["AWS_DEFAULT_REGION"] = REGION

    entorno["MLOPS_PREFIX"] = PREFIJO

    entorno["MPLBACKEND"] = "Agg"

    entorno["PYTHONUNBUFFERED"] = "1"

    ruta_log = (
        RUN_DIR / "logs" / f"{nombre}.log"
    )

    with open(
        ruta_log,
        "w",
        encoding="utf-8"
    ) as log:

        proceso = subprocess.Popen(
            [
                sys.executable,
                str(RUN_DIR / "ml" / nombre)
            ],
            cwd=RUN_DIR,
            env=entorno,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace"
        )

        for linea in proceso.stdout:

            print(linea, end="", flush=True)

            log.write(linea)

        codigo = proceso.wait()

    subir_versionado(
        ruta_log,
        f"logs/{nombre}.log"
    )

    if codigo != 0:

        raise RuntimeError(
            f"Error ejecutando {nombre}: {codigo}"
        )


# =====================================================
# 3. PREPARAR EJECUCION AISLADA
# =====================================================

def preparar_entorno():

    carpetas = [
        "ml",
        "data/raw",
        "data/processed",
        "modelos",
        "resultados",
        "logs"
    ]

    for carpeta in carpetas:

        (RUN_DIR / carpeta).mkdir(
            parents=True,
            exist_ok=True
        )

    for nombre in [
        "procesar_datos.py",
        "entrenar_modelos.py"
    ]:

        shutil.copy2(
            BASE_DIR / "ml" / nombre,
            RUN_DIR / "ml" / nombre
        )

    # Adaptador exclusivo para esta ejecucion.
    # Todas las operaciones utilizan el prefijo
    # de la version candidata.

    adaptador = '''
import os
import boto3
from pathlib import Path

BUCKET = os.environ["S3_BUCKET"]

REGION = os.environ["AWS_DEFAULT_REGION"]

PREFIJO = os.environ["MLOPS_PREFIX"]

s3 = boto3.client(
    "s3",
    region_name=REGION
)


def subir_archivo(ruta_local, ruta_s3):

    clave = f"{PREFIJO}/{ruta_s3}"

    s3.put_object(
        Bucket=BUCKET,
        Key=clave,
        Body=Path(ruta_local).read_bytes(),
        IfNoneMatch="*"
    )

    print(f"Archivo versionado: s3://{BUCKET}/{clave}")


def descargar_archivo(ruta_s3, ruta_local):

    ruta_local = Path(ruta_local)

    ruta_local.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    clave = f"{PREFIJO}/{ruta_s3}"

    s3.download_file(
        BUCKET,
        clave,
        str(ruta_local)
    )

    print(f"Archivo descargado: {clave}")
'''

    (RUN_DIR / "ml" / "conexion_s3.py").write_text(
        adaptador,
        encoding="utf-8"
    )

    print("Entorno aislado preparado.")


# =====================================================
# 4. RESPALDAR DATASET DE ENTRADA
# =====================================================

def preparar_dataset():

    ruta = (
        RUN_DIR
        / "data"
        / "raw"
        / "quejas_ciudadanas_v4_300.csv"
    )

    s3.download_file(
        BUCKET,
        RAW_KEY,
        str(ruta)
    )

    subir_versionado(
        ruta,
        RAW_KEY
    )

    return {
        "origen": f"s3://{BUCKET}/{RAW_KEY}",
        "copia_versionada": (
            f"s3://{BUCKET}/{PREFIJO}/{RAW_KEY}"
        ),
        "sha256": calcular_hash(ruta),
        "es_sintetico": True
    }


# =====================================================
# 5. CONTROL DE CALIDAD
# =====================================================

def evaluar_calidad():

    calidad = leer_json(
        RUN_DIR
        / "resultados"
        / "reporte_calidad.json"
    )

    metadata = leer_json(
        RUN_DIR
        / "resultados"
        / "metadata_entrenamiento.json"
    )

    categoria = metadata["modelos"]["categoria"]

    prioridad = metadata["modelos"]["prioridad"]

    recall_alta = prioridad[
        "reporte_clasificacion"
    ]["Alta"]["recall"]

    soporte_alta = prioridad[
        "reporte_clasificacion"
    ]["Alta"]["support"]

    controles = []

    def agregar(nombre, valor, criterio, cumple):

        controles.append({
            "control": nombre,
            "valor": valor,
            "criterio": criterio,
            "cumple": bool(cumple)
        })

    registros = calidad["registros_procesados"]

    agregar(
        "Registros procesados",
        registros,
        ">= 300",
        registros >= UMBRALES["registros_minimos"]
    )

    agregar(
        "Nulos finales",
        calidad["nulos_finales"],
        "Igual a 0",
        calidad["nulos_finales"] == 0
    )

    agregar(
        "Grupos compartidos",
        metadata["grupos_compartidos"],
        "Igual a 0",
        metadata["grupos_compartidos"] == 0
    )

    agregar(
        "F1 Macro categoria",
        categoria["f1_macro"],
        ">= 0.70",
        categoria["f1_macro"] >= UMBRALES["f1_categoria"]
    )

    agregar(
        "F1 Macro prioridad",
        prioridad["f1_macro"],
        ">= 0.70",
        prioridad["f1_macro"] >= UMBRALES["f1_prioridad"]
    )

    agregar(
        "Recall prioridad alta",
        recall_alta,
        ">= 0.75 y soporte mayor que 0",
        recall_alta >= UMBRALES["recall_alta"]
        and soporte_alta > 0
    )

    cumple = all(
        control["cumple"]
        for control in controles
    )

    estado = (
        "CANDIDATO_A_REVISION"
        if cumple
        else "NO_APROBADO"
    )

    print("\n" + "=" * 65)

    print("CONTROL DE CALIDAD")

    print("=" * 65)

    for control in controles:

        etiqueta = (
            "OK"
            if control["cumple"]
            else "NO CUMPLE"
        )

        print(
            f"[{etiqueta}] "
            f"{control['control']}: "
            f"{control['valor']}"
        )

    reporte = {
        "version": VERSION,
        "estado": estado,
        "cumple_criterios": cumple,
        "aprobado_produccion_real": False,
        "revision_humana_obligatoria": True,
        "umbrales": UMBRALES,
        "controles": controles,
        "soporte_prioridad_alta": soporte_alta
    }

    ruta = (
        RUN_DIR
        / "resultados"
        / "control_calidad.json"
    )

    guardar_json(ruta, reporte)

    subir_versionado(
        ruta,
        "metadata/control_calidad.json"
    )

    return reporte, metadata


# =====================================================
# 6. VERIFICAR MODELOS ACTIVOS
# =====================================================

def hashes_modelos_activos():

    return {
        nombre: calcular_hash(
            BASE_DIR / "modelos" / nombre
        )
        for nombre in [
            "modelo_categoria.pkl",
            "modelo_prioridad.pkl"
        ]
    }


# =====================================================
# 7. INVENTARIO DE ARTEFACTOS
# =====================================================

def inventario_s3():

    archivos = []

    paginador = s3.get_paginator(
        "list_objects_v2"
    )

    for pagina in paginador.paginate(
        Bucket=BUCKET,
        Prefix=f"{PREFIJO}/"
    ):

        for objeto in pagina.get("Contents", []):

            archivos.append({
                "ruta_s3": (
                    f"s3://{BUCKET}/{objeto['Key']}"
                ),
                "tamano_bytes": objeto["Size"]
            })

    return archivos


# =====================================================
# 8. PIPELINE PRINCIPAL
# =====================================================

def main():

    print("=" * 65)

    print("CHIAPA INTELIGENTE - PIPELINE MLOPS")

    print("=" * 65)

    print("Version:", VERSION)

    print("Destino:", f"s3://{BUCKET}/{PREFIJO}/")

    s3.head_bucket(Bucket=BUCKET)

    hashes_antes = hashes_modelos_activos()

    preparar_entorno()

    manifiesto = {
        "proyecto": "Chiapa Inteligente",
        "version": VERSION,
        "fecha_inicio": FECHA.isoformat(),
        "entorno": "AWS EC2 Ubuntu",
        "estado": "EN_EJECUCION",
        "activacion_automatica": False,
        "aprobado_produccion_real": False
    }

    error_pipeline = None

    try:

        # Extraccion y copia del dataset
        manifiesto["dataset"] = preparar_dataset()

        # Procesamiento
        ejecutar_script("procesar_datos.py")

        # Entrenamiento
        ejecutar_script("entrenar_modelos.py")

        # Evaluacion automatica
        control, metadata = evaluar_calidad()

        manifiesto["control_calidad"] = control

        manifiesto["metricas"] = metadata["modelos"]

        manifiesto["estado"] = control["estado"]

        manifiesto["hashes_modelos_candidatos"] = {
            archivo.name: calcular_hash(archivo)
            for archivo in (
                RUN_DIR / "modelos"
            ).glob("*.pkl")
        }

    except Exception as error:

        error_pipeline = str(error)

        manifiesto["estado"] = "ERROR"

        manifiesto["error"] = error_pipeline

    finally:

        hashes_despues = hashes_modelos_activos()

        intactos = hashes_antes == hashes_despues

        manifiesto["modelos_activos_intactos"] = intactos

        manifiesto["hashes_activos_antes"] = hashes_antes

        manifiesto["hashes_activos_despues"] = hashes_despues

        if not intactos:

            manifiesto["estado"] = "ERROR_INTEGRIDAD"

            error_pipeline = (
                "Los modelos activos fueron modificados."
            )

        manifiesto["fecha_fin"] = (
            datetime.now(timezone.utc).isoformat()
        )

        ruta_manifiesto = RUN_DIR / "manifiesto.json"

        # Guardar primero una copia local.
        guardar_json(
            ruta_manifiesto,
            manifiesto
        )

        manifiesto["artefactos"] = inventario_s3()

        guardar_json(
            ruta_manifiesto,
            manifiesto
        )

        subir_versionado(
            ruta_manifiesto,
            "manifiesto.json"
        )

    print("\n" + "=" * 65)

    print("RESULTADO FINAL DEL PIPELINE")

    print("=" * 65)

    print("Version:", VERSION)

    print("Estado:", manifiesto["estado"])

    print("Modelos activos intactos:", intactos)

    print("Activacion automatica: NO")

    print("Aprobado para produccion real: NO")

    print("Manifiesto:", ruta_manifiesto)

    print("S3:", f"s3://{BUCKET}/{PREFIJO}/")

    print("=" * 65)

    if error_pipeline:

        print("ERROR:", error_pipeline)

        return 1

    return 0


if __name__ == "__main__":

    sys.exit(main())

from pathlib import Path
import os
import boto3
from dotenv import load_dotenv

# Configuracion del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

BUCKET = os.getenv("S3_BUCKET")
REGION = os.getenv("AWS_DEFAULT_REGION", "us-east-1")

s3 = boto3.client("s3", region_name=REGION)


def subir_archivo(ruta_local, ruta_s3):

    s3.upload_file(
        str(ruta_local),
        BUCKET,
        ruta_s3
    )

    print(f"Archivo subido: s3://{BUCKET}/{ruta_s3}")


def descargar_archivo(ruta_s3, ruta_local):

    ruta_local = Path(ruta_local)

    ruta_local.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    s3.download_file(
        BUCKET,
        ruta_s3,
        str(ruta_local)
    )

    print(f"Archivo descargado: {ruta_local}")


if __name__ == "__main__":

    print("=" * 50)
    print("CHIAPA INTELIGENTE - CONEXION AWS S3")
    print("=" * 50)

    try:

        if not BUCKET:
            raise ValueError("Falta S3_BUCKET en el archivo .env")

        s3.head_bucket(Bucket=BUCKET)

        print("Conexion establecida correctamente.")
        print(f"Bucket: {BUCKET}")
        print(f"Region: {REGION}")

        respuesta = s3.list_objects_v2(
            Bucket=BUCKET,
            Delimiter="/"
        )

        print("\nCARPETAS DEL BUCKET:")

        for carpeta in respuesta.get("CommonPrefixes", []):
            print(carpeta["Prefix"])

        archivo = (
            BASE_DIR
            / "data"
            / "raw"
            / "quejas_sinteticas_300.csv"
        )

        subir_archivo(
            archivo,
            "raw/quejas_sinteticas_300.csv"
        )

        print("\nPROCESO FINALIZADO CORRECTAMENTE")

    except Exception as error:

        print(f"ERROR: {error}")
        raise SystemExit(1)

import os
import re
import unicodedata

from pathlib import Path

import joblib

from dotenv import load_dotenv


# =====================================================
# 1. CONFIGURACION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

MODEL_VERSION = os.getenv(
    "MODEL_VERSION",
    "0.1.0-provisional"
)

RUTA_CATEGORIA = (
    BASE_DIR / "modelos" / "modelo_categoria.pkl"
)

RUTA_PRIORIDAD = (
    BASE_DIR / "modelos" / "modelo_prioridad.pkl"
)


# =====================================================
# 2. LIMPIEZA DEL TEXTO
# =====================================================

def limpiar_texto(texto):

    texto = str(texto).lower().strip()

    texto = unicodedata.normalize("NFC", texto)

    texto = re.sub(
        r"https?://\S+|www\.\S+",
        "",
        texto
    )

    texto = re.sub(
        r"[^\w\s]",
        " ",
        texto
    )

    texto = re.sub(
        r"\s+",
        " ",
        texto
    ).strip()

    return texto


# =====================================================
# 3. CARGA DE MODELOS
# =====================================================

class ServicioPrediccion:

    def __init__(self):

        if not RUTA_CATEGORIA.exists():

            raise FileNotFoundError(
                "No se encontro el modelo de categoria"
            )

        if not RUTA_PRIORIDAD.exists():

            raise FileNotFoundError(
                "No se encontro el modelo de prioridad"
            )

        self.modelo_categoria = joblib.load(
            RUTA_CATEGORIA
        )

        self.modelo_prioridad = joblib.load(
            RUTA_PRIORIDAD
        )

        self.version = MODEL_VERSION

        print("Modelos ML cargados correctamente.")


    # =================================================
    # 4. GENERAR PREDICCIONES
    # =================================================

    def predecir(self, descripcion):

        texto = limpiar_texto(descripcion)

        if not texto:

            raise ValueError(
                "La descripcion no contiene texto valido."
            )

        categoria = self.modelo_categoria.predict(
            [texto]
        )[0]

        prioridad = self.modelo_prioridad.predict(
            [texto]
        )[0]

        confianza_categoria = float(
            self.modelo_categoria.predict_proba(
                [texto]
            )[0].max()
        )

        confianza_prioridad = float(
            self.modelo_prioridad.predict_proba(
                [texto]
            )[0].max()
        )

        return {

            "categoria": str(categoria),

            "prioridad": str(prioridad),

            "confianza_categoria": round(
                confianza_categoria * 100,
                2
            ),

            "confianza_prioridad": round(
                confianza_prioridad * 100,
                2
            ),

            "revision_humana": True,

            "version_modelo": self.version

        }


# =====================================================
# 5. INSTANCIA DEL SERVICIO
# =====================================================

servicio_prediccion = ServicioPrediccion()


# =====================================================
# 6. PRUEBA INDEPENDIENTE
# =====================================================

if __name__ == "__main__":

    import json

    descripcion = (
        "Hay una fuga de agua potable "
        "que esta inundando la calle."
    )

    resultado = servicio_prediccion.predecir(
        descripcion
    )

    print("=" * 60)

    print("CHIAPA INTELIGENTE")

    print("SERVICIO DE PREDICCION ML")

    print("=" * 60)

    print("Descripcion:", descripcion)

    print(
        json.dumps(
            resultado,
            indent=4,
            ensure_ascii=False
        )
    )

    print("=" * 60)

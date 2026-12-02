
import os
from pathlib import Path

import requests
import streamlit as st

from dotenv import load_dotenv


# =====================================================
# CONFIGURACION DE LA API
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")


# =====================================================
# CLIENTE HTTP
# =====================================================

def solicitar_api(
    metodo,
    endpoint,
    datos=None,
    parametros=None
):

    try:

        respuesta = requests.request(
            method=metodo,
            url=f"{API_URL}{endpoint}",
            json=datos,
            params=parametros,
            timeout=30
        )

        if not respuesta.ok:

            try:
                detalle = respuesta.json().get(
                    "detail",
                    respuesta.text
                )
            except ValueError:
                detalle = respuesta.text

            st.error(
                f"Error de la API ({respuesta.status_code}): "
                f"{detalle}"
            )

            return None

        return respuesta.json()

    except requests.exceptions.ConnectionError:

        st.error(
            "No fue posible conectar con el servidor FastAPI."
        )

    except requests.exceptions.Timeout:

        st.error(
            "El servidor tardó demasiado en responder."
        )

    except requests.exceptions.RequestException as error:

        st.error(f"Error de comunicación: {error}")

    return None


def consultar_api(endpoint, parametros=None):

    return solicitar_api(
        "GET",
        endpoint,
        parametros=parametros
    )


def enviar_api(endpoint, datos):

    return solicitar_api(
        "POST",
        endpoint,
        datos=datos
    )


def actualizar_api(endpoint, datos):

    return solicitar_api(
        "PATCH",
        endpoint,
        datos=datos
    )

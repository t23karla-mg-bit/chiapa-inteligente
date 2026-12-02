import joblib
import re
import unicodedata

from pathlib import Path

# =====================================================
# 1. CONFIGURACION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODELOS = BASE_DIR / "modelos"

# =====================================================
# 2. CARGAR MODELOS ENTRENADOS
# =====================================================

modelo_categoria = joblib.load(
    MODELOS / "modelo_categoria.pkl"
)

modelo_prioridad = joblib.load(
    MODELOS / "modelo_prioridad.pkl"
)

print("=" * 65)
print("CHIAPA INTELIGENTE")
print("PRUEBA DE PREDICCIONES")
print("=" * 65)

print("\nModelos cargados correctamente.")

# =====================================================
# 3. NORMALIZACION DEL TEXTO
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


# =====================================================
# 4. FUNCION DE PREDICCION
# =====================================================

def predecir_queja(descripcion):

    texto = limpiar_texto(descripcion)

    if not texto:
        raise ValueError("La descripcion esta vacia")

    categoria = modelo_categoria.predict(
        [texto]
    )[0]

    prioridad = modelo_prioridad.predict(
        [texto]
    )[0]

    confianza_categoria = float(
        modelo_categoria.predict_proba(
            [texto]
        )[0].max()
    )

    confianza_prioridad = float(
        modelo_prioridad.predict_proba(
            [texto]
        )[0].max()
    )

    return {

        "categoria": categoria,

        "prioridad": prioridad,

        "confianza_categoria": confianza_categoria,

        "confianza_prioridad": confianza_prioridad,

        "requiere_revision": True
    }


# =====================================================
# 5. QUEJAS DE PRUEBA
# =====================================================

quejas = [

    "Hay una fuga de agua muy grande que esta "
    "inundando la calle y pone en peligro a los vecinos.",

    "Las lamparas de la calle no funcionan "
    "desde hace varios dias.",

    "El camion recolector no ha pasado y existe "
    "mucha basura acumulada.",

    "Hay un bache profundo que puede provocar "
    "accidentes de transito.",

    "La alcantarilla esta desbordada y las aguas "
    "residuales entran a las viviendas.",

    "Solicitamos pintar las bancas y mejorar "
    "las areas verdes del parque."
]

# =====================================================
# 6. PRUEBAS AUTOMATICAS
# =====================================================

for numero, queja in enumerate(quejas, start=1):

    resultado = predecir_queja(queja)

    print("\n" + "-" * 65)

    print(f"QUEJA {numero}")

    print(f"Descripcion: {queja}")

    print(
        f"Categoria: "
        f"{resultado['categoria']}"
    )

    print(
        f"Prioridad: "
        f"{resultado['prioridad']}"
    )

    print(
        f"Confianza categoria: "
        f"{resultado['confianza_categoria']:.2%}"
    )

    print(
        f"Confianza prioridad: "
        f"{resultado['confianza_prioridad']:.2%}"
    )

    print("Revision humana: Requerida")


# =====================================================
# 7. PRUEBA INTERACTIVA
# =====================================================

print("\n" + "=" * 65)

print("MODO INTERACTIVO")

print("Escribe una queja o SALIR para terminar.")

print("=" * 65)

while True:

    descripcion = input(
        "\nEscribe una queja: "
    ).strip()

    if descripcion.lower() == "salir":
        break

    if not descripcion:

        print("Escribe una descripcion valida.")

        continue

    try:

        resultado = predecir_queja(descripcion)

        print(
            f"Categoria: "
            f"{resultado['categoria']}"
        )

        print(
            f"Prioridad: "
            f"{resultado['prioridad']}"
        )

        print(
            f"Confianza categoria: "
            f"{resultado['confianza_categoria']:.2%}"
        )

        print(
            f"Confianza prioridad: "
            f"{resultado['confianza_prioridad']:.2%}"
        )

        print("Revision humana: Requerida")

    except ValueError as error:

        print(error)

print("\nPRUEBAS FINALIZADAS CORRECTAMENTE")
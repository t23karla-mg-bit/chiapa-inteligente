
import requests
import json

API_URL = "http://127.0.0.1:8000"

# =====================================================
# QUEJAS SINTETICAS PARA PRUEBAS FUNCIONALES
# =====================================================

quejas = [
    {
        "descripcion": (
            "Hay una fuga de agua potable que está "
            "inundando la calle y afecta a los vecinos."
        ),
        "localidad": "San José Chiapa"
    },
    {
        "descripcion": (
            "El alumbrado público de la comunidad "
            "no funciona desde hace varios días."
        ),
        "localidad": "San José Chiapa"
    },
    {
        "descripcion": (
            "El camión recolector no ha pasado "
            "y existe mucha basura acumulada."
        ),
        "localidad": "San José Chiapa"
    },
    {
        "descripcion": (
            "Hay un bache profundo que puede "
            "provocar accidentes de tránsito."
        ),
        "localidad": "San José Chiapa"
    },
    {
        "descripcion": (
            "La alcantarilla está desbordada y las "
            "aguas residuales entran a las viviendas."
        ),
        "localidad": "San José Chiapa"
    },
    {
        "descripcion": (
            "Solicitamos pintar las bancas y mejorar "
            "las áreas verdes del parque."
        ),
        "localidad": "San José Chiapa"
    }
]

print("=" * 65)
print("CHIAPA INTELIGENTE")
print("PRUEBAS FUNCIONALES DE FASTAPI")
print("=" * 65)

# =====================================================
# 1. VERIFICAR ESTADO DE LA API
# =====================================================

respuesta = requests.get(
    f"{API_URL}/health",
    timeout=15
)

respuesta.raise_for_status()

print("\nESTADO DE LA API:")
print(json.dumps(
    respuesta.json(),
    indent=4,
    ensure_ascii=False
))

# =====================================================
# 2. REGISTRAR QUEJAS
# =====================================================

registradas = []
errores = 0

for numero, queja in enumerate(quejas, start=1):

    print("\n" + "-" * 65)
    print(f"PRUEBA {numero}")

    try:

        respuesta = requests.post(
            f"{API_URL}/quejas",
            json=queja,
            timeout=30
        )

        respuesta.raise_for_status()

        resultado = respuesta.json()

        assert respuesta.status_code == 201
        assert resultado["es_sintetico"] is True
        assert resultado["revision_humana"] is True

        registradas.append(resultado["id"])

        print("Codigo HTTP:", respuesta.status_code)
        print("ID:", resultado["id"])
        print("Categoria:", resultado["categoria"])
        print("Prioridad:", resultado["prioridad"])
        print("Estado:", resultado["estado_atencion"])
        print("Registro sintetico:", resultado["es_sintetico"])

    except Exception as error:

        errores += 1
        print("ERROR:", error)

# =====================================================
# 3. VERIFICAR HISTORIALES
# =====================================================

print("\n" + "=" * 65)
print("VERIFICACION DE HISTORIALES")
print("=" * 65)

for queja_id in registradas:

    predicciones = requests.get(
        f"{API_URL}/quejas/{queja_id}/predicciones",
        timeout=15
    )

    historial = requests.get(
        f"{API_URL}/quejas/{queja_id}/historial",
        timeout=15
    )

    predicciones.raise_for_status()
    historial.raise_for_status()

    assert len(predicciones.json()) >= 1
    assert len(historial.json()) >= 1

    print(
        f"Queja {queja_id}: "
        f"{len(predicciones.json())} prediccion(es), "
        f"{len(historial.json())} registro(s) de atencion"
    )

# =====================================================
# 4. CONSULTAR ESTADISTICAS
# =====================================================

respuesta = requests.get(
    f"{API_URL}/estadisticas",
    timeout=15
)

respuesta.raise_for_status()

print("\n" + "=" * 65)
print("ESTADISTICAS DEL SISTEMA")
print("=" * 65)

print(json.dumps(
    respuesta.json(),
    indent=4,
    ensure_ascii=False
))

# =====================================================
# 5. RESUMEN
# =====================================================

print("\n" + "=" * 65)
print("RESUMEN DE PRUEBAS")
print("=" * 65)

print("Quejas registradas:", len(registradas))
print("Errores:", errores)

if errores == 0 and len(registradas) == len(quejas):
    print("PRUEBAS DE REGISTRO EXITOSAS")
else:
    print("EXISTEN PRUEBAS PENDIENTES DE CORREGIR")

print("=" * 65)

from pathlib import Path
import pandas as pd
import random

# =====================================================
# 1. CONFIGURACION
# =====================================================

random.seed(42)

BASE_DIR = Path(__file__).resolve().parent.parent
RUTA_SALIDA = BASE_DIR / "data" / "raw"
RUTA_SALIDA.mkdir(parents=True, exist_ok=True)

# =====================================================
# 2. CATEGORIAS Y DESCRIPCIONES
# =====================================================

quejas = {
    "Agua potable": {
        "Alta": [
            "Una fuga de agua está inundando la calle",
            "Una tubería rota está afectando varias viviendas",
            "Existe contaminación visible en el agua potable",
            "Una fuga está provocando el hundimiento del pavimento",
            "Varias familias se quedaron completamente sin agua"
        ],
        "Media": [
            "El suministro de agua presenta interrupciones frecuentes",
            "La presión del agua es insuficiente",
            "Existe una fuga pequeña en la red de distribución",
            "El servicio de agua llega de manera irregular",
            "El agua presenta problemas de presión durante el día"
        ],
        "Baja": [
            "Solicito mantenimiento preventivo de las tuberías",
            "Se requiere revisar las válvulas de distribución",
            "Solicito información sobre los horarios de suministro",
            "Es necesario revisar el funcionamiento de la red de agua",
            "Solicito mejorar la señalización de las instalaciones de agua"
        ]
    },

    "Alumbrado público": {
        "Alta": [
            "Un poste de alumbrado está a punto de caer",
            "Existen cables eléctricos expuestos en la vía pública",
            "Una luminaria está produciendo chispas",
            "Un poste eléctrico presenta daños peligrosos",
            "Una instalación de alumbrado está provocando descargas eléctricas"
        ],
        "Media": [
            "Varias lámparas de la calle dejaron de funcionar",
            "El alumbrado público falla durante la noche",
            "Una luminaria se apaga constantemente",
            "La calle permanece oscura por falta de iluminación",
            "Las lámparas presentan iluminación insuficiente"
        ],
        "Baja": [
            "Solicito mantenimiento preventivo de las luminarias",
            "Se requiere limpiar las lámparas del alumbrado",
            "Solicito instalar iluminación adicional",
            "Es necesario modernizar las luminarias",
            "Solicito revisar los horarios de encendido"
        ]
    },

    "Residuos sólidos": {
        "Alta": [
            "Hay residuos peligrosos abandonados en la vía pública",
            "La basura acumulada está provocando un incendio",
            "Existen desechos tóxicos cerca de viviendas",
            "La acumulación de basura representa un riesgo sanitario grave",
            "Hay residuos contaminantes cerca de una fuente de agua"
        ],
        "Media": [
            "El camión recolector no ha pasado durante varios días",
            "Existe acumulación de basura en la calle",
            "Los contenedores de residuos están llenos",
            "Hay bolsas de basura abandonadas",
            "La recolección de residuos presenta retrasos"
        ],
        "Baja": [
            "Solicito instalar contenedores adicionales",
            "Se requiere mejorar los horarios de recolección",
            "Solicito una campaña de separación de residuos",
            "Es necesario limpiar los contenedores",
            "Solicito información sobre el servicio de recolección"
        ]
    },

    "Infraestructura vial": {
        "Alta": [
            "Un bache profundo representa peligro para los vehículos",
            "La calle presenta un hundimiento peligroso",
            "Existe un socavón que impide la circulación",
            "El pavimento colapsó y puede provocar accidentes",
            "Una sección de la carretera presenta daños graves"
        ],
        "Media": [
            "La calle tiene varios baches",
            "El pavimento presenta deterioro considerable",
            "La superficie de la calle dificulta la circulación",
            "Existen grietas en el pavimento",
            "La calle necesita reparación por desgaste"
        ],
        "Baja": [
            "Solicito pintar las líneas de circulación",
            "Se requiere mantenimiento preventivo del pavimento",
            "Solicito mejorar la señalización vial",
            "Es necesario nivelar una sección de la calle",
            "Solicito revisar el estado general de la vialidad"
        ]
    },

    "Drenaje": {
        "Alta": [
            "El drenaje está desbordando aguas residuales",
            "Una alcantarilla abierta representa peligro para peatones",
            "Las aguas negras están entrando a las viviendas",
            "El drenaje colapsó y está inundando la calle",
            "Existe una descarga de aguas residuales peligrosa"
        ],
        "Media": [
            "Una alcantarilla se encuentra parcialmente tapada",
            "El drenaje presenta malos olores constantes",
            "El agua tarda demasiado en salir del drenaje",
            "Las coladeras presentan acumulación de residuos",
            "El sistema de drenaje presenta obstrucciones frecuentes"
        ],
        "Baja": [
            "Solicito limpieza preventiva de las alcantarillas",
            "Se requiere revisar las tapas del drenaje",
            "Solicito mantenimiento de las coladeras",
            "Es necesario inspeccionar la red de drenaje",
            "Solicito programar una limpieza de las tuberías"
        ]
    },

    "Espacios públicos": {
        "Alta": [
            "Un árbol del parque está a punto de caer",
            "Una estructura del parque presenta riesgo de colapso",
            "Los juegos infantiles tienen piezas peligrosas",
            "Existe una instalación dañada que puede causar lesiones",
            "Una estructura metálica del parque representa peligro"
        ],
        "Media": [
            "Los juegos infantiles necesitan reparación",
            "Las bancas del parque se encuentran deterioradas",
            "Las áreas verdes presentan falta de mantenimiento",
            "La cancha deportiva tiene daños en su superficie",
            "Los caminos del parque dificultan el paso"
        ],
        "Baja": [
            "Solicito pintar las bancas del parque",
            "Se requiere podar el pasto de las áreas verdes",
            "Solicito colocar plantas en los jardines",
            "Es necesario mejorar la imagen del parque",
            "Solicito instalar bancas adicionales"
        ]
    }
}

# =====================================================
# 3. VARIACIONES DE TEXTO
# =====================================================

variaciones = [
    "Solicito que el área correspondiente revise el problema.",
    "Se requiere una inspección por parte del personal municipal.",
    "Los vecinos solicitan atención a esta situación.",
    "El problema se presenta en una zona de uso comunitario.",
    "Se solicita dar seguimiento al reporte."
]

# =====================================================
# 4. DISTRIBUCION DE LAS 300 QUEJAS
# =====================================================

distribucion = {
    "Agua potable": {
        "Alta": 20, "Media": 20, "Baja": 10
    },
    "Alumbrado público": {
        "Alta": 15, "Media": 20, "Baja": 15
    },
    "Residuos sólidos": {
        "Alta": 15, "Media": 20, "Baja": 15
    },
    "Infraestructura vial": {
        "Alta": 20, "Media": 20, "Baja": 10
    },
    "Drenaje": {
        "Alta": 25, "Media": 15, "Baja": 10
    },
    "Espacios públicos": {
        "Alta": 5, "Media": 15, "Baja": 30
    }
}

# =====================================================
# 5. GENERACION DE REGISTROS
# =====================================================

registros = []

for categoria, prioridades in distribucion.items():

    for prioridad, cantidad in prioridades.items():

        combinaciones = [
            (indice, descripcion, variacion)
            for indice, descripcion in enumerate(
                quejas[categoria][prioridad]
            )
            for variacion in variaciones
        ]

        random.shuffle(combinaciones)

        for i in range(cantidad):

            indice, descripcion, variacion = combinaciones[
                i % len(combinaciones)
            ]

            texto = f"{descripcion}. {variacion}"

            if i >= len(combinaciones):
                texto += " Se solicita una revisión de seguimiento."

            registros.append({
                "descripcion": texto,
                "categoria": categoria,
                "prioridad": prioridad,
                "municipio": "San José Chiapa",
                "estado": "Puebla",
                "estado_atencion": "Pendiente",
                "fuente": "Dataset sintético provisional",
                "es_sintetico": True,
                "grupo_plantilla": (
                    f"{categoria}_{prioridad}_{indice}"
                )
            })

# =====================================================
# 6. CREACION DEL DATAFRAME
# =====================================================

df = pd.DataFrame(registros)

df = df.sample(
    frac=1,
    random_state=42
).reset_index(drop=True)

df.insert(
    0,
    "id_queja",
    [f"SIM-{i:04d}" for i in range(1, len(df) + 1)]
)

# =====================================================
# 7. VALIDACIONES
# =====================================================

assert len(df) == 300, "Cantidad incorrecta de registros"
assert df["id_queja"].is_unique
assert df["descripcion"].is_unique
assert not df.isnull().any().any()

# =====================================================
# 8. EXPORTACION
# =====================================================

archivo = RUTA_SALIDA / "quejas_sinteticas_300.csv"

df.to_csv(
    archivo,
    index=False,
    encoding="utf-8-sig"
)

# =====================================================
# 9. RESULTADOS
# =====================================================

print("=" * 60)
print("CHIAPA INTELIGENTE")
print("GENERACION DEL DATASET PROVISIONAL")
print("=" * 60)

print(f"\nTotal de quejas: {len(df)}")
print(f"Total de columnas: {len(df.columns)}")

print("\n--- DISTRIBUCION POR CATEGORIA ---")
print(df["categoria"].value_counts())

print("\n--- DISTRIBUCION POR PRIORIDAD ---")
print(df["prioridad"].value_counts())

print("\n--- TABLA DE DISTRIBUCION ---")
print(pd.crosstab(df["categoria"], df["prioridad"]))

print("\n--- CALIDAD DE LOS DATOS ---")
print(f"Valores nulos: {df.isnull().sum().sum()}")
print(f"Textos duplicados: {df['descripcion'].duplicated().sum()}")

print("\n--- PRIMEROS REGISTROS ---")
print(df.head().to_string(index=False))

print(f"\nArchivo generado: {archivo}")

print("\nIMPORTANTE:")
print("Los 300 registros son sinteticos y provisionales.")
print("No corresponden a reportes oficiales del Ayuntamiento.")

print("\nDATASET GENERADO CORRECTAMENTE")
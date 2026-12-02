
from pathlib import Path
import random
import pandas as pd

# =====================================================
# CHIAPA INTELIGENTE 3.0
# GENERADOR DE DATOS SINTETICOS CONTEXTUALIZADOS
# =====================================================

SEMILLA = 42
random.seed(SEMILLA)

BASE_DIR = Path(__file__).resolve().parent.parent
RUTA_SALIDA = BASE_DIR / "data" / "raw"
RUTA_SALIDA.mkdir(parents=True, exist_ok=True)

ARCHIVO_SALIDA = RUTA_SALIDA / "quejas_ciudadanas_v3_300.csv"

# =====================================================
# 1. CATEGORIAS Y DISTRIBUCION
# =====================================================

distribucion = {
    "Drenaje": {
        "Alta": 40, "Media": 40, "Baja": 20
    },
    "Agua potable": {
        "Alta": 25, "Media": 30, "Baja": 10
    },
    "Alumbrado público": {
        "Alta": 15, "Media": 25, "Baja": 10
    },
    "Infraestructura vial": {
        "Alta": 15, "Media": 15, "Baja": 5
    },
    "Residuos sólidos": {
        "Alta": 8, "Media": 12, "Baja": 5
    },
    "Espacios públicos": {
        "Alta": 7, "Media": 12, "Baja": 6
    }
}

# =====================================================
# 2. REFERENCIAS TERRITORIALES

barrios = [
    "Santa Cruz", "San Miguel", "San Judas",
    "San Isidro", "Santa Anita", "Del Carmen",
    "De Guadalupe"
]

localidades = [
    "San José Ozumba",
    "Nuevo Vicencio",
    "San Isidro Ovando",
    "Morelos",
    "Ojo de Agua",
    "La Purísima"
]

calles = [
    "4 Norte", "6 Norte", "8 Norte",
    "10 Norte", "12 Norte", "14 Norte",
    "4 Sur", "6 Sur", "8 Sur",
    "10 Sur", "12 Sur", "14 Sur",
    "4 Oriente", "6 Oriente", "8 Oriente",
    "10 Oriente", "12 Oriente", "14 Oriente"
]

referencias_cabecera = [
    "cerca del mercado municipal",
    "en las inmediaciones del parque",
    "cerca de la Presidencia Municipal",
    "en las proximidades de la iglesia",
    "cerca de la primaria Emperador Cuauhtémoc",
    "cerca de la primaria Rafael Ávila Camacho",
    "cerca del jardín de niños Melchor Muzquiz",
    "en las proximidades del CAIC",
    "cerca del bachillerato Juan de Palafox y Mendoza",
    "cerca de la telesecundaria José Vasconcelos",
    "en las inmediaciones del panteón municipal",
    "cerca de un establecimiento comercial"
]

referencias_comunidad = [
    "cerca de la escuela de la comunidad",
    "en las inmediaciones de la zona habitacional",
    "cerca de un espacio de uso comunitario",
    "en las proximidades de la zona central de la localidad"
]

# 3. PROBLEMAS POR CATEGORIA Y PRIORIDAD
# =====================================================

problemas = {
    "Drenaje": {
        "Alta": [
            "El drenaje está desbordando aguas residuales",
            "Las aguas negras están entrando a varias viviendas",
            "Una alcantarilla abierta representa peligro para peatones",
            "El drenaje colapsó y está inundando la vialidad",
            "Existe una descarga de aguas residuales cerca de viviendas"
        ],
        "Media": [
            "Una coladera se encuentra parcialmente obstruida",
            "El drenaje presenta malos olores constantemente",
            "El agua tarda demasiado en desalojarse",
            "Se reporta acumulación de residuos en las alcantarillas",
            "El sistema de drenaje presenta obstrucciones frecuentes"
        ],
        "Baja": [
            "Se solicita limpieza preventiva de las alcantarillas",
            "Es necesario revisar las tapas del drenaje",
            "Se solicita mantenimiento de las coladeras",
            "Se requiere inspeccionar la red de drenaje",
            "Se solicita programar limpieza de tuberías"
        ]
    },

    "Agua potable": {
        "Alta": [
            "Una tubería rota está inundando la calle",
            "Varias viviendas se quedaron sin suministro de agua",
            "Una fuga considerable está desperdiciando agua potable",
            "El agua presenta características que generan preocupación sanitaria",
            "Una fuga está provocando daños cerca de las viviendas"
        ],
        "Media": [
            "El suministro de agua presenta interrupciones frecuentes",
            "La presión del agua es insuficiente en las viviendas",
            "Se reporta una fuga pequeña en la red de distribución",
            "El servicio llega de manera irregular",
            "Varias familias reportan baja presión de agua"
        ],
        "Baja": [
            "Se solicita revisar las válvulas de distribución",
            "Se requiere mantenimiento preventivo de las tuberías",
            "Se solicita información sobre los horarios de suministro",
            "Es necesario revisar el funcionamiento de la red",
            "Se solicita inspeccionar una toma de agua"
        ]
    },

    "Alumbrado público": {
        "Alta": [
            "Un poste de alumbrado presenta riesgo de caída",
            "Existen cables expuestos en la vía pública",
            "Una luminaria presenta chispas y posibles fallas eléctricas",
            "Un poste presenta daños que representan peligro",
            "Una instalación eléctrica pública requiere atención urgente"
        ],
        "Media": [
            "Varias lámparas dejaron de funcionar durante la noche",
            "El alumbrado público falla constantemente",
            "Una luminaria se apaga de manera intermitente",
            "La calle permanece oscura por falta de iluminación",
            "Varias lámparas presentan iluminación insuficiente"
        ],
        "Baja": [
            "Se solicita mantenimiento preventivo de luminarias",
            "Se requiere limpieza de las lámparas públicas",
            "Se solicita revisar el horario de encendido",
            "Es necesario inspeccionar una luminaria",
            "Se solicita mejorar la iluminación de la zona"
        ]
    },

    "Infraestructura vial": {
        "Alta": [
            "Un bache profundo representa peligro para los vehículos",
            "La calle presenta un hundimiento considerable",
            "Existe un socavón que dificulta la circulación",
            "El pavimento colapsó y puede provocar accidentes",
            "Una sección de la vialidad presenta daños graves"
        ],
        "Media": [
            "La calle presenta varios baches",
            "El pavimento tiene deterioro considerable",
            "La superficie dificulta el tránsito de vehículos",
            "Se observan grietas en el pavimento",
            "La vialidad necesita reparación por desgaste"
        ],
        "Baja": [
            "Se solicita mejorar la señalización vial",
            "Se requiere mantenimiento preventivo del pavimento",
            "Se solicita pintar las líneas de circulación",
            "Es necesario revisar el estado de la vialidad",
            "Se solicita nivelar una sección de la calle"
        ]
    },

    "Residuos sólidos": {
        "Alta": [
            "La acumulación de residuos representa un riesgo sanitario",
            "Hay residuos peligrosos abandonados cerca de viviendas",
            "La basura acumulada está provocando un incendio",
            "Existen residuos contaminantes cerca de una fuente de agua",
            "Se reporta una acumulación considerable de basura con riesgo sanitario"
        ],
        "Media": [
            "El camión recolector no ha pasado durante varios días",
            "Existe acumulación de basura en la calle",
            "Los contenedores de residuos están llenos",
            "Hay bolsas de basura abandonadas",
            "La recolección presenta retrasos frecuentes"
        ],
        "Baja": [
            "Se solicita instalar contenedores adicionales",
            "Se requiere mejorar los horarios de recolección",
            "Se solicita una campaña de separación de residuos",
            "Es necesario limpiar los contenedores",
            "Se solicita información sobre el servicio de recolección"
        ]
    },

    "Espacios públicos": {
        "Alta": [
            "Un árbol del parque presenta riesgo de caída",
            "Una estructura del parque puede colapsar",
            "Los juegos infantiles tienen piezas peligrosas",
            "Una instalación dañada puede provocar lesiones",
            "Una estructura metálica representa peligro para los visitantes"
        ],
        "Media": [
            "Los juegos infantiles necesitan reparación",
            "Las bancas del parque se encuentran deterioradas",
            "Las áreas verdes presentan falta de mantenimiento",
            "La cancha deportiva tiene daños en su superficie",
            "Los caminos del parque dificultan el paso"
        ],
        "Baja": [
            "Se solicita pintar las bancas del parque",
            "Se requiere podar el pasto de las áreas verdes",
            "Se solicita colocar plantas en los jardines",
            "Es necesario mejorar la imagen del parque",
            "Se solicita instalar bancas adicionales"
        ]
    }
}

# =====================================================
# 4. VARIACIONES DE REDACCION
# =====================================================

inicios = [
    "Un ciudadano reporta que",
    "Vecinos de la zona informan que",
    "Se recibió una solicitud porque",
    "Habitantes de la comunidad señalan que",
    "Mediante una solicitud ciudadana se informa que",
    "Se solicita la intervención municipal debido a que",
    "Una familia comunica que",
    "Residentes de la localidad manifiestan que",
    "Se reporta ante el área correspondiente que",
    "Durante una solicitud de atención se indicó que"
]

cierres = [
    "y solicitan que el área correspondiente revise la situación.",
    "por lo que piden una inspección del personal municipal.",
    "y solicitan que se dé seguimiento al problema.",
    "para evitar que la situación continúe afectando a los habitantes.",
    "y esperan que se programe una revisión.",
    "por lo que solicitan atención de las autoridades correspondientes."
]

# =====================================================
# 5. GENERACION DE REGISTROS

registros = []
contador = 1

indice_comunidad = 0

for categoria, prioridades in distribucion.items():

    for prioridad, cantidad in prioridades.items():

        plantillas = problemas[categoria][prioridad]

        grupos = [[] for _ in range(5)]

        for indice in range(cantidad):
            grupos[indice % 5].append(indice)

        for grupo_id, indices in enumerate(grupos):

            for indice in indices:

                es_cabecera = random.choice([True, False])

                if es_cabecera:
                    barrio = random.choice(barrios)
                    ubicacion = f"en el barrio {barrio}"
                    referencia = random.choice(
                        referencias_cabecera
                    )
                else:
                    localidad = localidades[
                        indice_comunidad % len(localidades)
                    ]
                    indice_comunidad += 1

                    ubicacion = f"en la localidad de {localidad}"
                    referencia = random.choice(
                        referencias_comunidad
                    )

                calle = random.choice(calles)

                medio = random.choice([
                    "mediante un oficio",
                    "de manera presencial"
                ])

                problema = plantillas[grupo_id]
                inicio = random.choice(inicios)
                cierre = random.choice(cierres)

                descripcion = (
                    f"{inicio} {problema.lower()}, "
                    f"{ubicacion}, sobre la calle {calle}, "
                    f"{referencia}. La solicitud fue presentada "
                    f"{medio}, {cierre}"
                )

                estado_atencion = random.choices(
                    ["Pendiente", "En proceso", "Atendida"],
                    weights=[60, 25, 15]
                )[0]

                registros.append({
                    "id_queja": f"SIM-V3-{contador:04d}",
                    "descripcion": descripcion,
                    "categoria": categoria,
                    "prioridad": prioridad,
                    "municipio": "San José Chiapa",
                    "estado": "Puebla",
                    "estado_atencion": estado_atencion,
                    "fuente": "Dataset simulado contextualizado V3",
                    "es_sintetico": True,
                    "grupo_plantilla": (
                        f"{categoria}_{prioridad}_grupo_{grupo_id + 1}"
                    )
                })

                contador += 1

# 6. CREACION DEL DATAFRAME
# =====================================================

df = pd.DataFrame(registros)

df = df.sample(
    frac=1,
    random_state=SEMILLA
).reset_index(drop=True)

# =====================================================
# 7. VALIDACIONES
# =====================================================

assert len(df) == 300
assert df["id_queja"].is_unique
assert df["descripcion"].is_unique
assert df["grupo_plantilla"].notna().all()
assert not df.isnull().any().any()
assert df["es_sintetico"].all()
assert df["id_queja"].str.startswith("SIM-V3-").all()

distribucion_obtenida = (
    df.groupby(["categoria", "prioridad"]).size()
)

for categoria, prioridades in distribucion.items():
    for prioridad, cantidad in prioridades.items():
        obtenido = distribucion_obtenida.get(
            (categoria, prioridad), 0
        )
        assert obtenido == cantidad, (
            f"Distribución incorrecta: {categoria} - {prioridad}"
        )

# Verificar suficientes grupos para la validación cruzada
grupos_por_estrato = (
    df.groupby(["categoria", "prioridad"])["grupo_plantilla"]
    .nunique()
)

assert (grupos_por_estrato >= 5).all()

# =====================================================
# 8. EXPORTACION
# =====================================================

df.to_csv(
    ARCHIVO_SALIDA,
    index=False,
    encoding="utf-8-sig"
)

# =====================================================
# 9. REPORTE
# =====================================================

print("=" * 65)
print("CHIAPA INTELIGENTE 3.0")
print("GENERACION DEL DATASET CONTEXTUALIZADO V3")
print("=" * 65)

print("\nTOTAL DE REGISTROS:", len(df))
print("TOTAL DE COLUMNAS:", len(df.columns))

print("\nDISTRIBUCION POR CATEGORIA")
print(df["categoria"].value_counts())

print("\nDISTRIBUCION POR PRIORIDAD")
print(df["prioridad"].value_counts())

print("\nDISTRIBUCION POR CATEGORIA Y PRIORIDAD")
print(pd.crosstab(df["categoria"], df["prioridad"]))

print("\nDISTRIBUCION POR ESTADO DE ATENCION")
print(df["estado_atencion"].value_counts())

print("\nGRUPOS PARA VALIDACION")
print(grupos_por_estrato)

print("\nCALIDAD")
print("Nulos:", df.isnull().sum().sum())
print("Duplicados:", df["descripcion"].duplicated().sum())
print("Identificadores únicos:", df["id_queja"].nunique())

print("\nEJEMPLOS")
for _, fila in df.head(5).iterrows():
    print("\n", fila["id_queja"])
    print(fila["descripcion"])
    print("Categoría:", fila["categoria"])
    print("Prioridad:", fila["prioridad"])

print("\nARCHIVO:", ARCHIVO_SALIDA)

print("\n" + "=" * 60)
print("CHIAPA INTELIGENTE")
print("SISTEMA DE ANALISIS DE QUEJAS CIUDADANAS")
print("=" * 60)
print("Registros generados y validados correctamente.")
print("\nPROCESO FINALIZADO CORRECTAMENTE")
print("=" * 60)


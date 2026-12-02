
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.models import (
    Queja,
    VersionModelo,
    HistorialPrediccion,
    HistorialAtencion
)

from backend.schemas import (
    QuejaCreate,
    QuejaUpdate
)

from backend.prediccion import servicio_prediccion


# =====================================================
# 1. DEPARTAMENTOS SUGERIDOS
# =====================================================

DEPARTAMENTOS = {
    "Agua potable": "Servicios de agua potable",
    "Alumbrado público": "Alumbrado público",
    "Residuos sólidos": "Servicios públicos",
    "Infraestructura vial": "Obras públicas",
    "Drenaje": "Servicios de drenaje",
    "Espacios públicos": "Servicios públicos"
}


# =====================================================
# 2. REGISTRAR VERSION DEL MODELO
# =====================================================

def registrar_version_modelo(db: Session):

    version = servicio_prediccion.version

    registro = db.query(VersionModelo).filter(
        VersionModelo.version == version
    ).first()

    if registro:
        return registro

    registro = VersionModelo(
        version=version,
        algoritmo_categoria="Regresión logística + TF-IDF",
        algoritmo_prioridad="Regresión logística + TF-IDF",
        origen_datos="Dataset sintético provisional",
        numero_registros=300,

        metricas_categoria={
            "accuracy": 0.786885,
            "precision_macro": 0.813997,
            "recall_macro": 0.797899,
            "f1_macro": 0.777480
        },

        metricas_prioridad={
            "accuracy": 0.770492,
            "precision_macro": 0.819444,
            "recall_macro": 0.762721,
            "f1_macro": 0.765974
        },

        ruta_categoria_s3=(
            "s3://chiapa-inteligente/modelos/"
            "modelo_categoria.pkl"
        ),

        ruta_prioridad_s3=(
            "s3://chiapa-inteligente/modelos/"
            "modelo_prioridad.pkl"
        ),

        activo=True,

        observaciones=(
            "Modelo provisional entrenado con datos "
            "sintéticos. Requiere revisión humana y "
            "validación con datos municipales reales."
        )
    )

    db.add(registro)
    db.flush()

    return registro


# =====================================================
# 3. REGISTRAR QUEJA Y PREDICCION
# =====================================================

def crear_queja(db: Session, datos: QuejaCreate):

    try:

        resultado = servicio_prediccion.predecir(
            datos.descripcion
        )

        version = registrar_version_modelo(db)

        queja = Queja(
            descripcion=datos.descripcion,
            municipio="San José Chiapa",
            localidad=datos.localidad,
            categoria=resultado["categoria"],
            prioridad=resultado["prioridad"],
            estado_atencion="Pendiente",

            departamento=DEPARTAMENTOS.get(
                resultado["categoria"]
            ),

            fuente="Demostración académica",
            es_sintetico=True,
            revision_humana=True
        )

        db.add(queja)
        db.flush()

        prediccion = HistorialPrediccion(
            queja_id=queja.id,
            version_modelo_id=version.id,
            categoria_predicha=resultado["categoria"],
            prioridad_predicha=resultado["prioridad"],

            confianza_categoria=resultado[
                "confianza_categoria"
            ],

            confianza_prioridad=resultado[
                "confianza_prioridad"
            ],

            revision_humana=True
        )

        db.add(prediccion)

        historial = HistorialAtencion(
            queja_id=queja.id,
            estado_anterior=None,
            estado_nuevo="Pendiente",
            categoria_nueva=queja.categoria,
            prioridad_nueva=queja.prioridad,
            observaciones="Registro inicial de demostración",
            responsable="Sistema"
        )

        db.add(historial)

        db.commit()
        db.refresh(queja)

        return queja

    except Exception:

        db.rollback()
        raise


# =====================================================
# 4. CONSULTAR QUEJAS CON FILTROS
# =====================================================

def obtener_quejas(
    db: Session,
    categoria=None,
    prioridad=None,
    estado=None,
    revision_humana=None,
    limite=100,
    offset=0
):

    consulta = db.query(Queja)

    if categoria:
        consulta = consulta.filter(
            Queja.categoria == categoria
        )

    if prioridad:
        consulta = consulta.filter(
            Queja.prioridad == prioridad
        )

    if estado:
        consulta = consulta.filter(
            Queja.estado_atencion == estado
        )

    if revision_humana is not None:
        consulta = consulta.filter(
            Queja.revision_humana == revision_humana
        )

    return consulta.order_by(
        Queja.fecha_registro.desc(),
        Queja.id.desc()
    ).offset(offset).limit(limite).all()


# =====================================================
# 5. CONSULTAR QUEJA POR ID
# =====================================================

def obtener_queja(db: Session, queja_id: int):

    return db.query(Queja).filter(
        Queja.id == queja_id
    ).first()


# =====================================================
# 6. ACTUALIZAR QUEJA Y REGISTRAR HISTORIAL
# =====================================================

def actualizar_queja(
    db: Session,
    queja_id: int,
    datos: QuejaUpdate
):

    queja = db.query(Queja).filter(
        Queja.id == queja_id
    ).with_for_update().first()

    if not queja:
        return None

    try:

        estado_anterior = queja.estado_atencion
        categoria_anterior = queja.categoria
        prioridad_anterior = queja.prioridad

        if datos.categoria is not None:

            queja.categoria = datos.categoria

            queja.departamento = DEPARTAMENTOS.get(
                datos.categoria
            )

        if datos.prioridad is not None:
            queja.prioridad = datos.prioridad

        if datos.estado_atencion is not None:
            queja.estado_atencion = datos.estado_atencion

        if datos.departamento is not None:
            queja.departamento = datos.departamento

        if datos.revision_confirmada:

            if not datos.responsable:
                raise ValueError(
                    "Indica el responsable de la revisión."
                )

            queja.revision_humana = False

        historial = HistorialAtencion(
            queja_id=queja.id,
            estado_anterior=estado_anterior,
            estado_nuevo=queja.estado_atencion,
            categoria_anterior=categoria_anterior,
            categoria_nueva=queja.categoria,
            prioridad_anterior=prioridad_anterior,
            prioridad_nueva=queja.prioridad,
            observaciones=datos.observaciones,
            responsable=datos.responsable
        )

        db.add(historial)

        db.commit()
        db.refresh(queja)

        return queja

    except Exception:

        db.rollback()
        raise


# =====================================================
# 7. HISTORIAL DE PREDICCIONES
# =====================================================

def obtener_historial_predicciones(
    db: Session,
    queja_id: int
):

    return db.query(HistorialPrediccion).filter(
        HistorialPrediccion.queja_id == queja_id
    ).order_by(
        HistorialPrediccion.fecha_prediccion.desc()
    ).all()


# =====================================================
# 8. HISTORIAL DE ATENCION
# =====================================================

def obtener_historial_atencion(
    db: Session,
    queja_id: int
):

    return db.query(HistorialAtencion).filter(
        HistorialAtencion.queja_id == queja_id
    ).order_by(
        HistorialAtencion.fecha_cambio.desc(),
        HistorialAtencion.id.desc()
    ).all()


# =====================================================
# 9. ESTADISTICAS PARA EL DASHBOARD
# =====================================================

def obtener_estadisticas(db: Session):

    total = db.query(Queja).count()

    por_categoria = db.query(
        Queja.categoria,
        func.count(Queja.id)
    ).group_by(
        Queja.categoria
    ).all()

    por_prioridad = db.query(
        Queja.prioridad,
        func.count(Queja.id)
    ).group_by(
        Queja.prioridad
    ).all()

    por_estado = db.query(
        Queja.estado_atencion,
        func.count(Queja.id)
    ).group_by(
        Queja.estado_atencion
    ).all()

    pendientes_revision = db.query(Queja).filter(
        Queja.revision_humana.is_(True)
    ).count()

    sinteticas = db.query(Queja).filter(
        Queja.es_sintetico.is_(True)
    ).count()

    return {
        "total_quejas": total,

        "quejas_sinteticas": sinteticas,

        "quejas_reales": total - sinteticas,

        "pendientes_revision": pendientes_revision,

        "por_categoria": [
            {"categoria": nombre, "total": cantidad}
            for nombre, cantidad in por_categoria
        ],

        "por_prioridad": [
            {"prioridad": nombre, "total": cantidad}
            for nombre, cantidad in por_prioridad
        ],

        "por_estado": [
            {"estado": nombre, "total": cantidad}
            for nombre, cantidad in por_estado
        ]
    }

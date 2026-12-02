
from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    Query,
    status
)

from sqlalchemy.orm import Session
from sqlalchemy import text

from backend.database import get_db

from backend.models import VersionModelo

from backend import crud

from backend.prediccion import servicio_prediccion

from backend.schemas import (
    Categoria,
    Prioridad,
    EstadoAtencion,
    PrediccionRequest,
    PrediccionResponse,
    QuejaCreate,
    QuejaResponse,
    QuejaUpdate,
    HistorialPrediccionResponse,
    HistorialAtencionResponse
)


# =====================================================
# 1. CONFIGURACION DE FASTAPI
# =====================================================

app = FastAPI(
    title="Chiapa Inteligente API",
    description=(
        "Sistema inteligente de clasificación y "
        "priorización de quejas ciudadanas de "
        "San José Chiapa, Puebla.\n\n"
        "Proyecto académico basado en Machine Learning, "
        "PostgreSQL y servicios en AWS.\n\n"
        "Los modelos actuales son provisionales y "
        "fueron entrenados con datos sintéticos. "
        "Todas las predicciones requieren revisión humana."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


# =====================================================
# 2. INFORMACION GENERAL
# =====================================================

@app.get("/", tags=["Sistema"])
def inicio():

    return {
        "sistema": "Chiapa Inteligente",
        "municipio": "San José Chiapa",
        "estado": "Puebla",
        "version_api": "1.0.0",
        "version_modelo": servicio_prediccion.version,
        "estado_servicio": "Activo",
        "modo": "Demostración académica",
        "documentacion": "/docs"
    }


# =====================================================
# 3. ESTADO DEL SERVICIO
# =====================================================

@app.get("/health", tags=["Sistema"])
def health(db: Session = Depends(get_db)):

    try:

        db.execute(text("SELECT 1"))

        return {
            "status": "ok",
            "api": "Operativa",
            "postgresql": "Conectado",
            "machine_learning": "Modelos cargados",
            "version_modelo": servicio_prediccion.version
        }

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Base de datos no disponible"
        )


# =====================================================
# 4. PREDICCION SIN GUARDAR
# =====================================================

@app.post(
    "/predecir",
    response_model=PrediccionResponse,
    tags=["Machine Learning"]
)
def predecir(datos: PrediccionRequest):

    try:

        return servicio_prediccion.predecir(
            datos.descripcion
        )

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )


# =====================================================
# 5. REGISTRAR QUEJA
# =====================================================

@app.post(
    "/quejas",
    response_model=QuejaResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Quejas ciudadanas"]
)
def registrar_queja(
    datos: QuejaCreate,
    db: Session = Depends(get_db)
):

    try:

        return crud.crear_queja(db, datos)

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )


# =====================================================
# 6. CONSULTAR QUEJAS
# =====================================================

@app.get(
    "/quejas",
    response_model=list[QuejaResponse],
    tags=["Quejas ciudadanas"]
)
def listar_quejas(
    categoria: Categoria | None = None,
    prioridad: Prioridad | None = None,
    estado: EstadoAtencion | None = None,
    revision_humana: bool | None = None,
    limite: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):

    return crud.obtener_quejas(
        db=db,
        categoria=categoria,
        prioridad=prioridad,
        estado=estado,
        revision_humana=revision_humana,
        limite=limite,
        offset=offset
    )


# =====================================================
# 7. CONSULTAR QUEJA POR ID
# =====================================================

@app.get(
    "/quejas/{queja_id}",
    response_model=QuejaResponse,
    tags=["Quejas ciudadanas"]
)
def consultar_queja(
    queja_id: int,
    db: Session = Depends(get_db)
):

    queja = crud.obtener_queja(db, queja_id)

    if queja is None:

        raise HTTPException(
            status_code=404,
            detail="Queja no encontrada"
        )

    return queja


# =====================================================
# 8. ACTUALIZAR Y REVISAR QUEJA
# =====================================================

@app.patch(
    "/quejas/{queja_id}",
    response_model=QuejaResponse,
    tags=["Atención ciudadana"]
)
def actualizar_queja(
    queja_id: int,
    datos: QuejaUpdate,
    db: Session = Depends(get_db)
):

    try:

        queja = crud.actualizar_queja(
            db,
            queja_id,
            datos
        )

        if queja is None:

            raise HTTPException(
                status_code=404,
                detail="Queja no encontrada"
            )

        return queja

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )


# =====================================================
# 9. HISTORIAL DE PREDICCIONES
# =====================================================

@app.get(
    "/quejas/{queja_id}/predicciones",
    response_model=list[HistorialPrediccionResponse],
    tags=["Machine Learning"]
)
def historial_predicciones(
    queja_id: int,
    db: Session = Depends(get_db)
):

    if crud.obtener_queja(db, queja_id) is None:

        raise HTTPException(
            status_code=404,
            detail="Queja no encontrada"
        )

    return crud.obtener_historial_predicciones(
        db,
        queja_id
    )


# =====================================================
# 10. HISTORIAL DE ATENCION
# =====================================================

@app.get(
    "/quejas/{queja_id}/historial",
    response_model=list[HistorialAtencionResponse],
    tags=["Atención ciudadana"]
)
def historial_atencion(
    queja_id: int,
    db: Session = Depends(get_db)
):

    if crud.obtener_queja(db, queja_id) is None:

        raise HTTPException(
            status_code=404,
            detail="Queja no encontrada"
        )

    return crud.obtener_historial_atencion(
        db,
        queja_id
    )


# =====================================================
# 11. ESTADISTICAS
# =====================================================

@app.get(
    "/estadisticas",
    tags=["Dashboard"]
)
def estadisticas(db: Session = Depends(get_db)):

    return crud.obtener_estadisticas(db)


# =====================================================
# 12. VERSIONES Y METRICAS DE MODELOS
# =====================================================

@app.get(
    "/modelos",
    tags=["MLOps"]
)
def consultar_modelos(
    db: Session = Depends(get_db)
):

    modelos = db.query(VersionModelo).order_by(
        VersionModelo.fecha_registro.desc()
    ).all()

    return [

        {
            "id": modelo.id,
            "version": modelo.version,
            "algoritmo_categoria": modelo.algoritmo_categoria,
            "algoritmo_prioridad": modelo.algoritmo_prioridad,
            "origen_datos": modelo.origen_datos,
            "numero_registros": modelo.numero_registros,
            "metricas_categoria": modelo.metricas_categoria,
            "metricas_prioridad": modelo.metricas_prioridad,
            "activo": modelo.activo,
            "observaciones": modelo.observaciones,
            "fecha_registro": modelo.fecha_registro
        }

        for modelo in modelos

    ]

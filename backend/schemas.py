
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


# =====================================================
# 1. CATALOGOS DEL SISTEMA
# =====================================================

Categoria = Literal[
    "Agua potable",
    "Alumbrado público",
    "Residuos sólidos",
    "Infraestructura vial",
    "Drenaje",
    "Espacios públicos"
]

Prioridad = Literal[
    "Alta",
    "Media",
    "Baja"
]

EstadoAtencion = Literal[
    "Pendiente",
    "En revisión",
    "En proceso",
    "Atendida",
    "Cerrada"
]


# =====================================================
# 2. SOLICITUD DE PREDICCION
# =====================================================

class PrediccionRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    descripcion: str = Field(
        min_length=10,
        max_length=2000,
        description="Descripcion de la queja ciudadana"
    )


# =====================================================
# 3. RESPUESTA DE PREDICCION
# =====================================================

class PrediccionResponse(BaseModel):

    categoria: Categoria

    prioridad: Prioridad

    confianza_categoria: float = Field(
        ge=0,
        le=100
    )

    confianza_prioridad: float = Field(
        ge=0,
        le=100
    )

    revision_humana: bool = True

    version_modelo: str


# =====================================================
# 4. REGISTRO DE QUEJAS
# =====================================================

class QuejaCreate(PrediccionRequest):

    localidad: str | None = Field(
        default=None,
        max_length=150
    )


# =====================================================
# 5. RESPUESTA DE QUEJAS
# =====================================================

class QuejaResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int

    descripcion: str

    municipio: str

    localidad: str | None

    categoria: Categoria

    prioridad: Prioridad

    estado_atencion: EstadoAtencion

    departamento: str | None

    fuente: str

    es_sintetico: bool

    revision_humana: bool

    fecha_registro: datetime

    fecha_actualizacion: datetime


# =====================================================
# 6. ACTUALIZACION Y REVISION HUMANA
# =====================================================

class QuejaUpdate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    categoria: Categoria | None = None

    prioridad: Prioridad | None = None

    estado_atencion: EstadoAtencion | None = None

    departamento: str | None = Field(
        default=None,
        max_length=150
    )

    observaciones: str | None = Field(
        default=None,
        max_length=1000
    )

    responsable: str | None = Field(
        default=None,
        max_length=100
    )

    revision_confirmada: bool = False


# =====================================================
# 7. HISTORIAL DE PREDICCIONES
# =====================================================

class HistorialPrediccionResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int

    queja_id: int

    version_modelo_id: int

    categoria_predicha: Categoria

    prioridad_predicha: Prioridad

    confianza_categoria: float

    confianza_prioridad: float

    revision_humana: bool

    fecha_prediccion: datetime


# =====================================================
# 8. HISTORIAL DE ATENCION
# =====================================================

class HistorialAtencionResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int

    queja_id: int

    estado_anterior: str | None

    estado_nuevo: str

    categoria_anterior: str | None

    categoria_nueva: str | None

    prioridad_anterior: str | None

    prioridad_nueva: str | None

    observaciones: str | None

    responsable: str | None

    fecha_cambio: datetime

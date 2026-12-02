
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    JSON,
    func
)

from sqlalchemy.orm import relationship

from backend.database import Base


# =====================================================
# 1. TABLA DE QUEJAS CIUDADANAS
# =====================================================

class Queja(Base):

    __tablename__ = "quejas"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    descripcion = Column(Text, nullable=False)

    municipio = Column(
        String(100),
        nullable=False,
        default="San José Chiapa"
    )

    localidad = Column(String(150), nullable=True)

    categoria = Column(String(100), nullable=False)

    prioridad = Column(String(20), nullable=False)

    estado_atencion = Column(
        String(30),
        nullable=False,
        default="Pendiente"
    )

    departamento = Column(String(150), nullable=True)

    fuente = Column(
        String(150),
        nullable=False,
        default="Plataforma web"
    )

    es_sintetico = Column(
        Boolean,
        nullable=False,
        default=True
    )

    revision_humana = Column(
        Boolean,
        nullable=False,
        default=True
    )

    fecha_registro = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    fecha_actualizacion = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    predicciones = relationship(
        "HistorialPrediccion",
        back_populates="queja"
    )

    historial_atencion = relationship(
        "HistorialAtencion",
        back_populates="queja"
    )


# =====================================================
# 2. TABLA DE VERSIONES DE MODELOS
# =====================================================

class VersionModelo(Base):

    __tablename__ = "versiones_modelos"

    id = Column(Integer, primary_key=True, index=True)

    version = Column(
        String(100),
        unique=True,
        nullable=False
    )

    algoritmo_categoria = Column(String(100))

    algoritmo_prioridad = Column(String(100))

    origen_datos = Column(String(150), nullable=False)

    numero_registros = Column(Integer)

    metricas_categoria = Column(JSON)

    metricas_prioridad = Column(JSON)

    ruta_categoria_s3 = Column(String(300))

    ruta_prioridad_s3 = Column(String(300))

    activo = Column(Boolean, default=False, nullable=False)

    observaciones = Column(Text)

    fecha_registro = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    predicciones = relationship(
        "HistorialPrediccion",
        back_populates="version_modelo"
    )


# =====================================================
# 3. HISTORIAL DE PREDICCIONES
# =====================================================

class HistorialPrediccion(Base):

    __tablename__ = "historial_predicciones"

    id = Column(Integer, primary_key=True, index=True)

    queja_id = Column(
        Integer,
        ForeignKey("quejas.id"),
        nullable=False,
        index=True
    )

    version_modelo_id = Column(
        Integer,
        ForeignKey("versiones_modelos.id"),
        nullable=False
    )

    categoria_predicha = Column(
        String(100),
        nullable=False
    )

    prioridad_predicha = Column(
        String(20),
        nullable=False
    )

    confianza_categoria = Column(Float, nullable=False)

    confianza_prioridad = Column(Float, nullable=False)

    revision_humana = Column(
        Boolean,
        default=True,
        nullable=False
    )

    fecha_prediccion = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    queja = relationship(
        "Queja",
        back_populates="predicciones"
    )

    version_modelo = relationship(
        "VersionModelo",
        back_populates="predicciones"
    )


# =====================================================
# 4. HISTORIAL DE ATENCION CIUDADANA
# =====================================================

class HistorialAtencion(Base):

    __tablename__ = "historial_atencion"

    id = Column(Integer, primary_key=True, index=True)

    queja_id = Column(
        Integer,
        ForeignKey("quejas.id"),
        nullable=False,
        index=True
    )

    estado_anterior = Column(String(30))

    estado_nuevo = Column(String(30), nullable=False)

    categoria_anterior = Column(String(100))

    categoria_nueva = Column(String(100))

    prioridad_anterior = Column(String(20))

    prioridad_nueva = Column(String(20))

    observaciones = Column(Text)

    responsable = Column(String(100))

    fecha_cambio = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    queja = relationship(
        "Queja",
        back_populates="historial_atencion"
    )

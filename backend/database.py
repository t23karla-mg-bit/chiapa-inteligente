
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import declarative_base, sessionmaker

# ==========================================
# 1. VARIABLES DE ENTORNO
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

if not all([DB_NAME, DB_USER, DB_PASSWORD]):
    raise RuntimeError(
        "Faltan variables de conexion a PostgreSQL."
    )

# ==========================================
# 2. CONEXION A POSTGRESQL
# ==========================================

DATABASE_URL = URL.create(
    drivername="postgresql+psycopg2",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10
)

# ==========================================
# 3. CONFIGURACION DE SESIONES
# ==========================================

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

# ==========================================
# 4. DEPENDENCIA PARA FASTAPI
# ==========================================

def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()

# ==========================================
# 5. PRUEBA DE CONEXION
# ==========================================

def verificar_conexion():
    with engine.connect() as conexion:

        resultado = conexion.execute(
            text(
                "SELECT current_database(), current_user"
            )
        ).fetchone()

        print("=" * 50)
        print("CHIAPA INTELIGENTE")
        print("CONEXION A POSTGRESQL")
        print("=" * 50)
        print("Base de datos:", resultado[0])
        print("Usuario:", resultado[1])
        print("Estado: CONEXION EXITOSA")
        print("=" * 50)


if __name__ == "__main__":
    verificar_conexion()

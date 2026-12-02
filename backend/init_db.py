
from sqlalchemy import inspect

from backend.database import Base, engine

from backend import models


def inicializar_base_datos():

    print("=" * 60)
    print("CHIAPA INTELIGENTE")
    print("INICIALIZACION DE BASE DE DATOS")
    print("=" * 60)

    Base.metadata.create_all(bind=engine)

    inspector = inspect(engine)

    tablas = inspector.get_table_names()

    print("\nTablas disponibles:\n")

    for numero, tabla in enumerate(tablas, start=1):

        print(f"{numero}. {tabla}")

        columnas = inspector.get_columns(tabla)

        print(f"   Columnas: {len(columnas)}")

    print("\nTotal de tablas:", len(tablas))

    print("\nBASE DE DATOS INICIALIZADA CORRECTAMENTE")

    print("=" * 60)


if __name__ == "__main__":

    inicializar_base_datos()

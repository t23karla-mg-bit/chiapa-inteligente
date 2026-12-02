import pandas as pd
from sqlalchemy import text
from backend.database import engine

df = pd.read_csv(
    "data/raw/quejas_ciudadanas_v4_300.csv"
)

insertadas = 0
omitidas = 0

assert len(df) == 300
assert not df["descripcion"].isna().any()
assert df["descripcion"].is_unique

with engine.begin() as conn:

    conn.execute(text(
        "LOCK TABLE quejas IN SHARE ROW EXCLUSIVE MODE"
    ))

    for _, fila in df.iterrows():

        resultado = conn.execute(text("""
            INSERT INTO quejas (
                descripcion, municipio, categoria,
                prioridad, estado_atencion, fuente,
                es_sintetico, revision_humana,
                fecha_registro, fecha_actualizacion
            )
            SELECT
                :descripcion, :municipio, :categoria,
                :prioridad, :estado_atencion, :fuente,
                TRUE, TRUE, NOW(), NOW()
            WHERE NOT EXISTS (
                SELECT 1 FROM quejas
                WHERE descripcion = :descripcion
            )
        """), {
            "descripcion": fila["descripcion"],
            "municipio": fila["municipio"],
            "categoria": fila["categoria"],
            "prioridad": fila["prioridad"],
            "estado_atencion": fila["estado_atencion"],
            "fuente": "Dataset de demostración V4"
        })

        if resultado.rowcount == 1:
            insertadas += 1
        else:
            omitidas += 1

    total = conn.execute(
        text("SELECT COUNT(*) FROM quejas")
    ).scalar()

print("IMPORTACION COMPLETADA")
print("Quejas importadas:", insertadas)
print("Duplicados omitidos:", omitidas)
print("Total en PostgreSQL:", total)

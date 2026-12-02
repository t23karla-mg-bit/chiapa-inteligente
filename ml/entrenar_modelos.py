import json
import joblib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path
from datetime import datetime, timezone

from sklearn.model_selection import (
    StratifiedGroupKFold,
    GridSearchCV
)

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

from conexion_s3 import subir_archivo, descargar_archivo

# =====================================================
# 1. CONFIGURACION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

PROCESSED = BASE_DIR / "data" / "processed"
MODELOS = BASE_DIR / "modelos"
RESULTADOS = BASE_DIR / "resultados"

PROCESSED.mkdir(parents=True, exist_ok=True)
MODELOS.mkdir(parents=True, exist_ok=True)
RESULTADOS.mkdir(parents=True, exist_ok=True)

DATASET = PROCESSED / "quejas_procesadas.csv"

SEMILLA = 42

sns.set_theme(style="whitegrid")

print("=" * 65)
print("CHIAPA INTELIGENTE")
print("ENTRENAMIENTO DE MODELOS DE MACHINE LEARNING")
print("=" * 65)

# =====================================================
# 2. CARGAR DATASET DESDE AWS S3
# =====================================================

descargar_archivo(
    "processed/quejas_procesadas.csv",
    DATASET
)

df = pd.read_csv(
    DATASET,
    encoding="utf-8-sig"
)

print(f"\nRegistros disponibles: {len(df)}")

X = df["texto_limpio"].astype(str)

grupos = df["grupo_plantilla"].astype(str)

# Estratificacion conjunta de categoria y prioridad
estratos = (
    df["categoria"].astype(str)
    + "_"
    + df["prioridad"].astype(str)
)

# =====================================================
# 3. DIVISION ENTRENAMIENTO Y PRUEBA
# =====================================================

division = StratifiedGroupKFold(
    n_splits=5,
    shuffle=True,
    random_state=SEMILLA
)

train_idx, test_idx = next(
    division.split(X, estratos, grupos)
)

X_train = X.iloc[train_idx]
X_test = X.iloc[test_idx]

grupos_train = grupos.iloc[train_idx]
grupos_test = grupos.iloc[test_idx]

assert set(grupos_train).isdisjoint(
    set(grupos_test)
), "Existe fuga de informacion entre grupos"

print("\n--- DIVISION DEL DATASET ---")

print(f"Entrenamiento: {len(X_train)}")
print(f"Prueba: {len(X_test)}")

print(
    f"Grupos de entrenamiento: "
    f"{grupos_train.nunique()}"
)

print(
    f"Grupos de prueba: "
    f"{grupos_test.nunique()}"
)

print("Grupos compartidos: 0")

# Guardar evidencia de la division

division_df = df[
    ["id_queja", "grupo_plantilla"]
].copy()

division_df["conjunto"] = "entrenamiento"

division_df.loc[
    test_idx, "conjunto"
] = "prueba"

division_df.to_csv(
    RESULTADOS / "division_dataset.csv",
    index=False,
    encoding="utf-8-sig"
)

# =====================================================
# 4. CONFIGURACION DE ALGORITMOS
# =====================================================

algoritmos = {

    "Regresion_Logistica": {
        "modelo": LogisticRegression(
            max_iter=3000,
            random_state=SEMILLA
        ),
        "parametros": [
            {
                "tfidf__analyzer": ["word"],
                "tfidf__ngram_range": [(1, 1), (1, 2)],
                "tfidf__min_df": [1, 2],
                "clasificador__C": [0.1, 1, 10],
                "clasificador__class_weight": [None, "balanced"]
            },
            {
                "tfidf__analyzer": ["char_wb"],
                "tfidf__ngram_range": [(3, 5)],
                "tfidf__min_df": [1, 2],
                "clasificador__C": [0.1, 1, 10],
                "clasificador__class_weight": [None, "balanced"]
            }
        ]
    },

    "Naive_Bayes": {
        "modelo": MultinomialNB(),
        "parametros": [
            {
                "tfidf__analyzer": ["word"],
                "tfidf__ngram_range": [(1, 1), (1, 2)],
                "tfidf__min_df": [1, 2],
                "clasificador__alpha": [0.1, 0.5, 1.0]
            }
        ]
    },

    "SVM_Lineal": {
        "modelo": LinearSVC(
            max_iter=15000,
            random_state=SEMILLA
        ),
        "parametros": [
            {
                "tfidf__analyzer": ["word"],
                "tfidf__ngram_range": [(1, 1), (1, 2)],
                "tfidf__min_df": [1, 2],
                "clasificador__C": [0.1, 1, 10],
                "clasificador__class_weight": [None, "balanced"]
            },
            {
                "tfidf__analyzer": ["char_wb"],
                "tfidf__ngram_range": [(3, 5)],
                "tfidf__min_df": [1, 2],
                "clasificador__C": [0.1, 1, 10],
                "clasificador__class_weight": [None, "balanced"]
            }
        ]
    }
}

# =====================================================
# 5. FUNCION DE ENTRENAMIENTO
# =====================================================

comparaciones = []

metricas_finales = []

reportes = {}

archivos_generados = []


def entrenar_modelo(objetivo):

    print("\n" + "=" * 65)
    print(f"MODELO: {objetivo.upper()}")
    print("=" * 65)

    y = df[objetivo].astype(str)

    y_train = y.iloc[train_idx]
    y_test = y.iloc[test_idx]

    validacion = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=SEMILLA
    )

    particiones_cv = list(
        validacion.split(
            X_train,
            y_train,
            grupos_train
        )
    )

    mejor_modelo = None
    mejor_algoritmo = None
    mejor_score = -1
    mejores_parametros = None
    mejor_std = None

    # -------------------------------------------------
    # Comparacion y optimizacion
    # -------------------------------------------------

    for nombre, configuracion in algoritmos.items():

        print(f"\nEntrenando: {nombre}")

        pipeline = Pipeline([

            (
                "tfidf",
                TfidfVectorizer(
                    lowercase=True,
                    sublinear_tf=True
                )
            ),

            (
                "clasificador",
                configuracion["modelo"]
            )
        ])

        busqueda = GridSearchCV(

            estimator=pipeline,

            param_grid=configuracion["parametros"],

            scoring="f1_macro",

            cv=particiones_cv,

            n_jobs=-1,

            refit=True,

            return_train_score=True,

            error_score="raise"
        )

        busqueda.fit(
            X_train,
            y_train
        )

        score = float(
            busqueda.best_score_
        )

        desviacion = float(
            busqueda.cv_results_[
                "std_test_score"
            ][busqueda.best_index_]
        )

        print(f"F1 Macro CV: {score:.4f}")

        print(
            f"Desviacion CV: {desviacion:.4f}"
        )

        print(
            f"Mejores parametros: "
            f"{busqueda.best_params_}"
        )

        comparaciones.append({

            "objetivo": objetivo,

            "algoritmo": nombre,

            "f1_macro_cv": score,

            "desviacion_cv": desviacion,

            "mejores_parametros": json.dumps(
                busqueda.best_params_
            )
        })

        ruta_grid = (
            RESULTADOS
            / f"grid_{objetivo}_{nombre}.csv"
        )

        pd.DataFrame(
            busqueda.cv_results_
        ).to_csv(
            ruta_grid,
            index=False
        )

        archivos_generados.append(ruta_grid)

        if score > mejor_score:

            mejor_score = score

            mejor_modelo = busqueda.best_estimator_

            mejor_algoritmo = nombre

            mejores_parametros = busqueda.best_params_

            mejor_std = desviacion

    # -------------------------------------------------
    # Evaluacion con datos de prueba
    # -------------------------------------------------

    predicciones = mejor_modelo.predict(X_test)

    accuracy = accuracy_score(
        y_test,
        predicciones
    )

    precision = precision_score(
        y_test,
        predicciones,
        average="macro",
        zero_division=0
    )

    recall = recall_score(
        y_test,
        predicciones,
        average="macro",
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        predicciones,
        average="macro",
        zero_division=0
    )

    print("\n--- MEJOR MODELO ---")

    print(f"Algoritmo: {mejor_algoritmo}")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Precision Macro: {precision:.4f}")
    print(f"Recall Macro: {recall:.4f}")
    print(f"F1 Macro: {f1:.4f}")
    print(f"F1 Macro CV: {mejor_score:.4f}")

    clases = sorted(y.unique())

    print("\n--- REPORTE DE CLASIFICACION ---")

    print(
        classification_report(
            y_test,
            predicciones,
            labels=clases,
            zero_division=0
        )
    )

    metricas = {

        "objetivo": objetivo,

        "algoritmo": mejor_algoritmo,

        "accuracy": float(accuracy),

        "precision_macro": float(precision),

        "recall_macro": float(recall),

        "f1_macro": float(f1),

        "f1_macro_cv": mejor_score,

        "desviacion_cv": mejor_std,

        "registros_entrenamiento": len(X_train),

        "registros_prueba": len(X_test)
    }

    metricas_finales.append(metricas)

    reportes[objetivo] = {

        **metricas,

        "mejores_parametros": mejores_parametros,

        "reporte_clasificacion": classification_report(
            y_test,
            predicciones,
            labels=clases,
            output_dict=True,
            zero_division=0
        )
    }

    # -------------------------------------------------
    # Matriz de confusion
    # -------------------------------------------------

    matriz = confusion_matrix(
        y_test,
        predicciones,
        labels=clases
    )

    plt.figure(figsize=(10, 7))

    sns.heatmap(
        matriz,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=clases,
        yticklabels=clases
    )

    plt.title(
        f"Matriz de confusion - {objetivo.title()}"
    )

    plt.xlabel("Clase predicha")
    plt.ylabel("Clase real")

    plt.xticks(
        rotation=35,
        ha="right"
    )

    plt.yticks(rotation=0)

    plt.tight_layout()

    ruta_matriz = (
        RESULTADOS
        / f"matriz_confusion_{objetivo}.png"
    )

    plt.savefig(
        ruta_matriz,
        dpi=200
    )

    plt.close()

    archivos_generados.append(ruta_matriz)

    # -------------------------------------------------
    # Guardar predicciones de prueba
    # -------------------------------------------------

    predicciones_df = pd.DataFrame({

        "id_queja": df.iloc[test_idx][
            "id_queja"
        ].values,

        "clase_real": y_test.values,

        "clase_predicha": predicciones,

        "correcta": (
            y_test.values == predicciones
        )
    })

    ruta_predicciones = (
        RESULTADOS
        / f"predicciones_{objetivo}.csv"
    )

    predicciones_df.to_csv(
        ruta_predicciones,
        index=False,
        encoding="utf-8-sig"
    )

    archivos_generados.append(
        ruta_predicciones
    )

    # -------------------------------------------------
    # Serializacion del modelo
    # -------------------------------------------------

    ruta_modelo = (
        MODELOS
        / f"modelo_{objetivo}.pkl"
    )

    joblib.dump(
        mejor_modelo,
        ruta_modelo
    )

    print(f"\nModelo guardado: {ruta_modelo.name}")

    subir_archivo(
        ruta_modelo,
        f"modelos/{ruta_modelo.name}"
    )

    return mejor_modelo


# =====================================================
# 6. ENTRENAR AMBOS MODELOS
# =====================================================

modelo_categoria = entrenar_modelo(
    "categoria"
)

modelo_prioridad = entrenar_modelo(
    "prioridad"
)

# =====================================================
# 7. GUARDAR METRICAS
# =====================================================

df_comparaciones = pd.DataFrame(
    comparaciones
)

df_metricas = pd.DataFrame(
    metricas_finales
)

ruta_comparacion = (
    RESULTADOS
    / "comparacion_algoritmos.csv"
)

ruta_metricas = (
    RESULTADOS
    / "metricas_modelos.csv"
)

df_comparaciones.to_csv(
    ruta_comparacion,
    index=False,
    encoding="utf-8-sig"
)

df_metricas.to_csv(
    ruta_metricas,
    index=False,
    encoding="utf-8-sig"
)

archivos_generados.extend([

    ruta_comparacion,

    ruta_metricas,

    RESULTADOS / "division_dataset.csv"
])

# =====================================================
# 8. GRAFICA COMPARATIVA
# =====================================================

plt.figure(figsize=(10, 6))

sns.barplot(

    data=df_comparaciones,

    x="objetivo",

    y="f1_macro_cv",

    hue="algoritmo",

    palette="Blues"
)

plt.title(
    "Comparacion de algoritmos - F1 Macro CV"
)

plt.xlabel("Modelo")
plt.ylabel("F1 Macro")

plt.ylim(0, 1.05)

plt.tight_layout()

ruta_grafica = (
    RESULTADOS
    / "comparacion_algoritmos.png"
)

plt.savefig(
    ruta_grafica,
    dpi=200
)

plt.close()

archivos_generados.append(ruta_grafica)

# =====================================================
# 9. METADATOS DEL ENTRENAMIENTO
# =====================================================

metadata = {

    "proyecto": "Chiapa Inteligente",

    "version": "0.1.0-provisional",

    "fecha_entrenamiento": datetime.now(
        timezone.utc
    ).isoformat(),

    "fuente": "Dataset sintetico provisional",

    "registros_totales": len(df),

    "registros_entrenamiento": len(X_train),

    "registros_prueba": len(X_test),

    "grupos_compartidos": 0,

    "validacion_cruzada": (
        "StratifiedGroupKFold - 5 particiones"
    ),

    "criterio_seleccion": "F1 Macro CV",

    "modelos": reportes,

    "limitacion": (
        "Resultados experimentales obtenidos "
        "con datos sinteticos. Pendiente "
        "validacion con quejas reales."
    )
}

ruta_metadata = (
    RESULTADOS
    / "metadata_entrenamiento.json"
)

with open(
    ruta_metadata,
    "w",
    encoding="utf-8"
) as archivo:

    json.dump(
        metadata,
        archivo,
        indent=4,
        ensure_ascii=False
    )

# =====================================================
# 10. RESPALDO EN AWS S3
# =====================================================

print("\n--- RESPALDO DE RESULTADOS EN S3 ---")

for archivo in archivos_generados:

    subir_archivo(
        archivo,
        f"resultados/{archivo.name}"
    )

subir_archivo(
    ruta_metadata,
    "metadata/metadata_entrenamiento.json"
)

# =====================================================
# 11. RESUMEN FINAL
# =====================================================

print("\n" + "=" * 65)

print("RESUMEN FINAL DE MODELOS")

print("=" * 65)

print(
    df_metricas.to_string(index=False)
)

print("\nENTRENAMIENTO FINALIZADO CORRECTAMENTE")

print("=" * 65)
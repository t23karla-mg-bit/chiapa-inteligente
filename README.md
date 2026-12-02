# Chiapa Inteligente

## Sistema de Clasificación y Priorización de Quejas Ciudadanas

Proyecto académico para San José Chiapa, Puebla, México.

## Descripción

Plataforma web que utiliza inteligencia artificial para clasificar,
priorizar y gestionar quejas ciudadanas, facilitando su seguimiento
y la toma de decisiones.

## Objetivo

Automatizar la clasificación y priorización inicial de reportes
ciudadanos mediante Machine Learning y revisión humana.

## Funcionalidades

- Registro de quejas ciudadanas.
- Clasificación automática.
- Asignación de prioridades.
- Dashboard de indicadores.
- Gestión y seguimiento de reportes.
- Historial de predicciones y atención.
- Evaluación y versionado de modelos.

## Tecnologías

- Python 3.12
- Scikit-learn
- TF-IDF
- Pandas
- FastAPI
- SQLAlchemy
- PostgreSQL
- Streamlit
- Plotly
- AWS EC2
- AWS S3
- Nginx
- Systemd
- Git y GitHub

## Arquitectura del sistema

```mermaid
flowchart TD
    U[Usuario] --> N[Nginx]
    subgraph EC2[AWS EC2 - Ubuntu]
        N --> F[Streamlit]
        F --> A[FastAPI]
        A --> M[Modelos ML]
        A --> P[(PostgreSQL)]
        E[ETL y MLOps] --> C[Modelos candidatos]
        C -. Revision y aprobacion .-> M
    end
    S[(AWS S3)] <--> E
```

La plataforma se encuentra desplegada en AWS EC2.
Los servicios se administran mediante Systemd.

## Metodología CRISP-DM

1. Comprensión del problema.
2. Comprensión de los datos.
3. Preparación de los datos.
4. Modelado.
5. Evaluación.
6. Despliegue.

## Machine Learning

Se utiliza TF-IDF para representar los textos y algoritmos
de aprendizaje supervisado para realizar las predicciones.

Algoritmos evaluados:

- Regresión Logística.
- Naive Bayes.
- SVM Lineal.

### Modelos activos

Versión: 0.1.0-provisional.
Algoritmo: Regresión Logística.

| Métrica | Categoría | Prioridad |
|---|---:|---:|
| Accuracy | 78.69% | 77.05% |
| Precision Macro | 81.40% | 81.94% |
| Recall Macro | 79.79% | 76.27% |
| F1 Macro | 77.75% | 76.60% |

### Experimentación con SVM

| Métrica | Categoría | Prioridad |
|---|---:|---:|
| Accuracy | 61.67% | 98.33% |
| F1 Macro | 57.98% | 98.62% |

El modelo candidato no superó todos los criterios de calidad.
Se conservaron los modelos activos.

Los experimentos utilizaron diferentes versiones del dataset.
Sus resultados no son directamente comparables.

## Tecnología emergente: MLOps

El sistema incorpora un pipeline experimental para:

- Automatización del ETL.
- Validación de calidad de datos.
- Entrenamiento de modelos candidatos.
- Optimización de hiperparámetros.
- Validación cruzada agrupada.
- Evaluación de métricas.
- Versionado de modelos.
- Almacenamiento en AWS S3.
- Verificación de integridad SHA-256.
- Protección de los modelos activos.

Los modelos candidatos requieren revisión y aprobación.
No se activan automáticamente.

## Instalación y configuración

Crear el entorno virtual:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

Configurar las variables de entorno:

    cp .env.example .env

Configurar PostgreSQL y los permisos de acceso a AWS S3.

Inicializar las tablas:

    python -m backend.init_db

Iniciar FastAPI:

    uvicorn backend.main:app --host 127.0.0.1 --port 8000

Iniciar Streamlit en otra terminal:

    streamlit run frontend/app.py

## Servicios desplegados en AWS EC2

| Servicio | Puerto |
|---|---:|
| Nginx | 80 |
| FastAPI | 8000 |
| Streamlit | 8501 |
| PostgreSQL | 5432 |

## Documentación de la API

- Swagger UI: /docs
- ReDoc: /redoc
- Estado del sistema: /health
- Predicciones: /predecir
- Gestión de quejas: /quejas
- Estadísticas: /estadisticas
- Versiones de modelos: /modelos

## Alcance y limitaciones

Se utilizaron conjuntos de 300 registros generados para
demostración y experimentación académica.

Los registros no corresponden a información oficial municipal.
Los modelos requieren validación con reportes ciudadanos reales.

La plataforma no sustituye los canales oficiales de atención
ciudadana ni las decisiones de las autoridades municipales.

## Trabajo futuro

- Incorporar información municipal real y anonimizada.
- Mejorar la precisión de los modelos de clasificación.
- Implementar autenticación y control de roles.
- Incorporar certificados HTTPS.
- Validar los indicadores de impacto social.
- Fortalecer la seguridad de la plataforma.

## Estado del proyecto

Prototipo académico funcional desplegado en AWS EC2.

## Ubicación

San José Chiapa, Puebla, México.

## Año

2026.

## Vinculación con SEAES

### Responsabilidad social

Organización y seguimiento de reportes ciudadanos
relacionados con los servicios públicos municipales.

### Innovación social

Aplicación de inteligencia artificial y computación
en la nube para apoyar la gestión municipal.

### Indicadores de impacto propuestos

- Tiempo promedio de clasificación.
- Porcentaje de reportes correctamente clasificados.
- Porcentaje de reportes atendidos.
- Tiempo promedio de atención.
- Porcentaje de predicciones con revisión humana.

## Ética y gobernanza

- Revisión humana de las predicciones.
- Protección de información confidencial.
- Trazabilidad de modelos y decisiones.
- Identificación del origen de los registros.
- Control de calidad de modelos candidatos.

Los indicadores de impacto requieren validación municipal.

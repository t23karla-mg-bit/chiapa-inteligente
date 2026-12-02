# REPORTE TÉCNICO
## Chiapa Inteligente
### Sistema de Clasificación y Priorización de Quejas Ciudadanas en San José Chiapa, Puebla

**Proyecto académico – 2026**

---

## 1. Introducción

Chiapa Inteligente es una plataforma web desarrollada para apoyar la gestión de quejas ciudadanas en el municipio de San José Chiapa, Puebla.

El sistema utiliza técnicas de Inteligencia Artificial, Procesamiento de Lenguaje Natural y Machine Learning para realizar una clasificación automática de reportes ciudadanos y asignarles una prioridad inicial.

La plataforma permite registrar quejas, consultar predicciones, visualizar indicadores estadísticos y realizar el seguimiento de los reportes mediante una interfaz web conectada a una base de datos PostgreSQL.

El proyecto fue desplegado en Amazon Web Services (AWS), utilizando una instancia EC2 como servidor principal y Amazon S3 para el almacenamiento de modelos, resultados y respaldos.

## 2. Planteamiento del problema

La atención de reportes ciudadanos requiere identificar adecuadamente las necesidades de la población, organizar las solicitudes y establecer prioridades para facilitar su seguimiento.

La clasificación manual puede generar dificultades cuando existe un volumen considerable de reportes y diferentes tipos de problemáticas.

Por ello, se desarrolló Chiapa Inteligente como una herramienta de apoyo que automatiza la clasificación inicial de las quejas y facilita la consulta de información para la toma de decisiones.

## 3. Objetivos

### 3.1 Objetivo general

Desarrollar una plataforma web inteligente para clasificar y priorizar quejas ciudadanas mediante algoritmos de Machine Learning, integrando almacenamiento de información, visualización estadística y despliegue en la nube.

### 3.2 Objetivos específicos

- Diseñar un conjunto de datos para representar diferentes problemáticas ciudadanas.
- Implementar procesos ETL para preparar y validar la información.
- Entrenar modelos de clasificación de texto.
- Comparar algoritmos mediante métricas de evaluación.
- Desarrollar una API para conectar los modelos con la aplicación.
- Implementar una interfaz para registrar y consultar reportes.
- Desplegar el sistema en AWS EC2.
- Incorporar almacenamiento y trazabilidad de modelos mediante AWS S3.

## 4. Tecnologías utilizadas

| Tecnología | Aplicación |
|---|---|
| Python 3.12 | Lenguaje principal |
| Scikit-learn | Machine Learning |
| TF-IDF | Representación textual |
| Pandas y NumPy | Procesamiento de datos |
| FastAPI | Backend y API |
| Streamlit | Interfaz web |
| PostgreSQL | Persistencia de información |
| SQLAlchemy | Acceso a base de datos |
| Plotly | Visualización estadística |
| AWS EC2 | Infraestructura de despliegue |
| AWS S3 | Almacenamiento y respaldos |
| Nginx | Servidor web |
| Git y GitHub | Control de versiones |

## 5. Metodología CRISP-DM

El desarrollo se organizó tomando como referencia la metodología CRISP-DM.

### 5.1 Comprensión del negocio

Se identificó la necesidad de facilitar la clasificación y priorización de quejas ciudadanas relacionadas con servicios y problemáticas municipales.

### 5.2 Comprensión de los datos

Se trabajó con un conjunto de 300 registros de carácter sintético, contextualizados en problemáticas del municipio.

Se consideraron seis categorías:

- Agua potable.
- Alumbrado público.
- Drenaje.
- Espacios públicos.
- Infraestructura vial.
- Residuos sólidos.

También se establecieron tres niveles de prioridad: alta, media y baja.

### 5.3 Preparación de los datos

Se implementaron procesos ETL mediante Python y Pandas para revisar la estructura, calidad y consistencia de los registros.

En el conjunto procesado se obtuvieron los siguientes resultados:

- Registros originales: 300.
- Registros procesados: 300.
- Registros eliminados: 0.
- Duplicados originales: 0.
- Valores nulos finales: 0.

### 5.4 Modelado

Se implementó un sistema de clasificación de texto mediante TF-IDF y algoritmos de aprendizaje supervisado.

Los modelos activos utilizan Regresión Logística para dos objetivos independientes:

1. Clasificación de la categoría de la queja.
2. Asignación de prioridad.

También se experimentó con Naive Bayes y SVM Lineal para comparar su desempeño.

### 5.5 Evaluación

Se utilizaron métricas de Accuracy, Precision, Recall y F1 Macro.

La división de datos contempló:

- Entrenamiento: 239 registros.
- Prueba: 61 registros.
- Validación cruzada: StratifiedGroupKFold con cinco particiones.
- Grupos compartidos entre entrenamiento y prueba: cero.

### 5.6 Despliegue

La aplicación se desplegó en una instancia Ubuntu de AWS EC2, conectando el backend, la interfaz web y PostgreSQL.

## 6. Resultados de Machine Learning

Los siguientes resultados corresponden a los modelos activos entrenados el 29 de noviembre de 2026.

### 6.1 Modelo de clasificación de categorías

Algoritmo: Regresión Logística.

| Métrica | Resultado |
|---|---:|
| Accuracy | 78.69% |
| Precision Macro | 81.40% |
| Recall Macro | 79.79% |
| F1 Macro | 77.75% |
| F1 Macro CV | 63.90% |

### 6.2 Modelo de clasificación de prioridades

Algoritmo: Regresión Logística.

| Métrica | Resultado |
|---|---:|
| Accuracy | 77.05% |
| Precision Macro | 81.94% |
| Recall Macro | 76.27% |
| F1 Macro | 76.60% |
| F1 Macro CV | 72.24% |

Los resultados muestran que ambos modelos pueden realizar una clasificación inicial de los reportes. Sin embargo, requieren validación adicional con información municipal real.

## 7. Tecnología emergente: MLOps

Se desarrolló un pipeline experimental de MLOps para automatizar diferentes etapas del ciclo de vida de los modelos.

El proceso contempla:

- Preparación de datos.
- Validación de calidad.
- Entrenamiento de modelos candidatos.
- Optimización de hiperparámetros.
- Comparación de algoritmos.
- Generación de métricas y matrices de confusión.
- Versionado de modelos.
- Almacenamiento en AWS S3.
- Verificación de integridad mediante SHA-256.
- Protección de los modelos activos.

En la ejecución experimental del 2 de diciembre se compararon Regresión Logística, Naive Bayes y SVM Lineal.

El candidato no superó todos los controles de calidad debido al resultado de clasificación de categorías. Por esta razón, se conservó la versión activa y no se realizó una sustitución automática.

## 8. Arquitectura e infraestructura en la nube

La arquitectura utiliza los siguientes componentes:

**AWS EC2:** aloja la aplicación y los servicios principales.

**Nginx:** recibe las solicitudes web y las dirige a la aplicación.

**Streamlit:** presenta la interfaz de usuario y los indicadores.

**FastAPI:** proporciona los servicios de procesamiento y predicción.

**PostgreSQL:** almacena quejas, predicciones, versiones de modelos e historial de atención.

**AWS S3:** almacena datasets, modelos, resultados experimentales y respaldos.

**GitHub:** mantiene el repositorio del código fuente.

La instancia utiliza una Elastic IP para mantener una dirección pública estable.

Dirección de acceso:

http://44.198.232.59

## 9. Persistencia y gestión de información

La base de datos PostgreSQL denominada `chiapa_inteligente` contiene cuatro tablas principales:

- quejas.
- historial_predicciones.
- versiones_modelos.
- historial_atencion.

Se generó un respaldo mediante PostgreSQL en formato personalizado y se almacenó en AWS S3.

También se realizó un respaldo del código fuente y de los resultados experimentales.

## 10. Verificación del despliegue

Se realizaron pruebas de funcionamiento en la instancia EC2.

Resultados verificados:

- Servicio chiapa-api: activo.
- Servicio chiapa-frontend: activo.
- Servicio nginx: activo.
- Servicio postgresql: activo.
- API: estado operativo.
- Conexión PostgreSQL: correcta.
- Modelos de Machine Learning: cargados.
- Respuesta HTTP de Nginx: 200 OK.

Estos resultados comprueban que la aplicación está desplegada y responde correctamente desde la infraestructura de AWS.

## 11. Limitaciones

El proyecto utiliza datos sintéticos contextualizados para fines académicos y experimentales. Estos registros no representan quejas históricas oficiales del municipio.

Por lo tanto, los resultados de Machine Learning no deben interpretarse como una validación de desempeño sobre reportes ciudadanos reales.

La plataforma constituye una herramienta de apoyo y no sustituye la revisión humana ni las decisiones de las autoridades municipales.

## 12. Trabajo futuro

- Incorporar quejas históricas proporcionadas y autorizadas por el municipio.
- Evaluar los modelos con información real y anonimizada.
- Mejorar el desempeño de clasificación.
- Implementar autenticación y control de roles.
- Configurar HTTPS.
- Fortalecer los mecanismos de seguridad.
- Ampliar la evaluación de los modelos candidatos.
- Desarrollar capacidades adicionales de análisis territorial.

## 13. Conclusiones

Chiapa Inteligente permitió desarrollar una plataforma web que integra procesamiento de lenguaje natural, algoritmos de Machine Learning, persistencia de información y visualización de indicadores.

Se implementaron dos modelos activos para la clasificación de categorías y prioridades, además de un pipeline experimental de MLOps para evaluar y versionar modelos candidatos sin comprometer los modelos existentes.

La infraestructura desplegada en AWS EC2 permite acceder a la plataforma mediante Internet, mientras que AWS S3 proporciona almacenamiento para los respaldos y resultados del proyecto.

En conclusión, se obtuvo un prototipo académico funcional que demuestra la integración de tecnologías de inteligencia artificial y servicios de computación en la nube para atender una problemática de interés municipal.

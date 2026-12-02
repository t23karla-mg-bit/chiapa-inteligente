# MANUAL DE USUARIO
## Chiapa Inteligente
### Sistema de Clasificación y Priorización de Quejas Ciudadanas
**San José Chiapa, Puebla – 2026**

---

## 1. Introducción

Chiapa Inteligente es una plataforma web que utiliza inteligencia artificial para apoyar la clasificación y priorización de quejas ciudadanas.

Su finalidad es facilitar el registro, análisis, consulta y seguimiento de reportes relacionados con diferentes problemáticas municipales.

Este manual explica cómo utilizar las principales funciones de la plataforma.

## 2. Acceso a la plataforma

La aplicación se encuentra desplegada en un servidor de Amazon Web Services (AWS).

Para ingresar:

1. Abrir un navegador web.
2. Escribir la siguiente dirección:

   http://44.198.232.59

3. Esperar a que cargue la pantalla principal.
4. Identificar el menú lateral de navegación.

## 3. Menú principal

La plataforma cuenta con seis apartados:

- Dashboard.
- Registrar queja.
- Gestión de quejas.
- Historial.
- Machine Learning.
- Acerca del sistema.

Cada apartado permite realizar diferentes actividades relacionadas con la gestión y análisis de los reportes ciudadanos.

## 4. Dashboard

El Dashboard presenta un panel de atención ciudadana con información estadística de las quejas registradas.

Permite consultar indicadores y utilizar filtros para explorar los registros.

Su objetivo es facilitar la interpretación de la información y conocer el comportamiento de las problemáticas reportadas.

## 5. Registro inteligente de quejas

Este apartado permite ingresar una descripción de un problema ciudadano para obtener una clasificación automática.

### Procedimiento

1. Seleccionar la opción "Registrar queja".
2. Escribir una descripción del problema.
3. Indicar la localidad correspondiente.
4. Seleccionar "Analizar con inteligencia artificial".
5. Esperar el resultado del análisis.

La descripción debe contener al menos 10 caracteres y puede tener un máximo de 2,000 caracteres.

Se recomienda redactar el problema de manera clara y evitar incluir nombres, teléfonos, domicilios particulares u otros datos personales.

### Resultado de la clasificación

El sistema presenta:

- Categoría sugerida.
- Prioridad sugerida.
- Confianza estimada de la categoría.
- Confianza estimada de la prioridad.

La clasificación es una recomendación generada por los modelos de Machine Learning y requiere revisión humana.

### Guardar la queja

Después de revisar el resultado, el usuario puede seleccionar "Guardar queja de demostración".

El sistema envía la información al backend para registrar la queja en la base de datos.

## 6. Gestión y seguimiento de quejas

Este apartado permite consultar las quejas registradas y realizar su revisión humana.

### Procedimiento

1. Seleccionar "Gestión de quejas".
2. Consultar la tabla de registros.
3. Seleccionar una queja mediante su folio.
4. Revisar la descripción del problema.
5. Verificar o modificar la categoría.
6. Verificar o modificar la prioridad.
7. Seleccionar el estado de atención.
8. Indicar el identificador del responsable.
9. Registrar observaciones cuando corresponda.
10. Confirmar que se revisó la clasificación.
11. Seleccionar "Guardar actualización".

El sistema permite registrar el estado de atención y conservar información relacionada con la revisión.

Para guardar la actualización es obligatorio indicar un responsable y confirmar la revisión humana.

## 7. Historial y trazabilidad

Este apartado permite consultar información relacionada con el historial de quejas, predicciones y atención.

Su finalidad es facilitar la trazabilidad de las operaciones realizadas dentro de la plataforma.

## 8. Machine Learning

La plataforma cuenta con un apartado para consultar información relacionada con los modelos de aprendizaje automático.

El proyecto utiliza modelos de clasificación de texto basados en TF-IDF y Regresión Logística.

También incorpora experimentación con otros algoritmos, evaluación de métricas y control de versiones de modelos.

Los modelos experimentales no sustituyen automáticamente a los modelos activos.

## 9. Acerca del sistema

Este apartado presenta información general de Chiapa Inteligente, incluyendo:

- Objetivo general.
- Arquitectura tecnológica.
- Responsabilidad social.
- Innovación social.
- Gobernanza ética.

## 10. Recomendaciones de uso

- Escribir descripciones claras y específicas.
- Evitar incluir información personal sensible.
- Revisar las sugerencias generadas por la inteligencia artificial.
- No considerar la clasificación automática como una decisión definitiva.
- Confirmar la revisión humana antes de actualizar una queja.
- Utilizar observaciones para documentar cambios relevantes.

## 11. Consideraciones y limitaciones

Chiapa Inteligente es un prototipo académico desarrollado para apoyar la gestión de quejas ciudadanas.

Los modelos fueron entrenados con registros sintéticos contextualizados y requieren validación con información municipal real.

La plataforma no sustituye los procedimientos oficiales de atención ni las decisiones de las autoridades municipales.

## 12. Conclusión

Chiapa Inteligente integra herramientas de inteligencia artificial, procesamiento de lenguaje natural, bases de datos y servicios en la nube para facilitar la clasificación y seguimiento de quejas ciudadanas.

Su utilización permite organizar información y apoyar la toma de decisiones mediante una plataforma web accesible desde Internet.

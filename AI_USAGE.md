# Declaración de Uso de Inteligencia Artificial (AI_USAGE.md)

De acuerdo con las políticas del curso, este documento detalla el uso de asistentes de IA durante la construcción del proyecto "NBA Predictor".

## 1. Núcleo de Minería de Datos (Trabajo Propio)
Las siguientes decisiones y desarrollos fueron conceptualizados, dirigidos y validados por mí, sin delegar la comprensión a la IA:

* **Elección del dominio y dataset:** Decisión de usar la API de la NBA para obtener datos reales y estructurados.
* **Prevención de Fuga de Datos (Data Leakage):** Discriminación consciente de variables como `PTS` para entrenar los modelos, eligiendo estrictamente variables de eficiencia y control de balón.
* **Diseño del Data Warehouse:** Definición del esquema estrella, separando conceptualmente las entidades en `Dim_Team`, `Dim_Time` y `Fact_GameStats`.
* **Selección de Algoritmos:** Elección de Random Forest (Clasificación) y Ridge (Regresión) basándome en el comportamiento de datos tabulares y multicolinealidad.

## 2. Plomería y Andamiaje (Uso de IA)
Se utilizó asistencia de IA (Modelos de Lenguaje) como herramienta de aceleración para la escritura de código ("boilerplate") en los siguientes componentes:

* **Capa de Extracción:** Generación del script de iteración para la librería `nba_api` y el manejo de excepciones y pausas (`time.sleep()`).
* **Backend (FastAPI):** Escritura de la estructura base de los endpoints, configuración del middleware CORS y el manejo de rutas relativas con la librería `os` para evitar errores de directorio.
* **Frontend (UI/UX):** Generación del andamiaje en HTML, los estilos responsivos con CSS Grid y el script de JavaScript (Fetch API) para conectar los inputs del usuario con el backend.
* **Depuración (Debugging):** Resolución de un error de "Circular Import" al nombrar un archivo igual a la librería, y corrección de "Catalog Error" en DuckDB debido a referencias de rutas absolutas vs relativas.
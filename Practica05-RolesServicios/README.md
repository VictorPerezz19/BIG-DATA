# Resolución de la Práctica: Conceptos de Datos y Servicios en Azure

**Autor:** Víctor Pérez

## Entorno de Desarrollo

- **Plataforma de aprendizaje:** Microsoft Azure
- **Herramientas principales:** Microsoft Fabric, Azure Data Factory, Databricks, Power BI, Azure Purview
- **Formato de documentación:** Markdown y diagramas de arquitectura
- **Repositorio de trabajo:** ejercicios de análisis de datos, roles de negocio y diseño de plataformas analíticas

## Instrucciones para reproducir el trabajo

Para revisar y comprender la práctica, sigue estos pasos desde el repositorio:

1. **Abrir la documentación principal:** Revisa el archivo `ejercicios-clase07.md` para consultar todas las actividades y respuestas de la práctica.
2. **Seleccionar el contexto de estudio:** Identifica si el ejercicio corresponde a clasificación de datos, OLTP vs OLAP, roles de datos en Azure o diseño de arquitectura de capas.
3. **Revisar los diagramas y ejemplos:** Analiza los diagramas de referencia, especialmente la arquitectura medallón y los casos prácticos de Grupo Alimenta.
4. **Validar el aprendizaje:** Comprueba las respuestas a los ejercicios y repasa el test final para consolidar los conceptos clave.

## Temas cubiertos

1. **Clasificación de fuentes de datos:** Diferenciación entre datos estructurados, semiestructurados y no estructurados.
2. **Selección de formatos de almacenamiento:** CSV, Parquet, Delta Lake, Avro y XML según el caso de uso.
3. **OLTP vs OLAP:** Distinción entre sistemas transaccionales y analíticos para cada necesidad de negocio.
4. **Roles y servicios de datos en Azure:** Identificación de perfiles como Data Engineer, DBA, Data Analyst, AI Engineer, Data Scientist y Data Architect.
5. **Arquitecturas de capas:** Comparación entre Databricks, Microsoft Fabric, AWS, GCP y stacks Open Source.
6. **Caso práctico de Grupo Alimenta:** Diseño de una plataforma de datos basada en Data Lake, Databricks, Event Hubs y Power BI.
7. **Gobierno y seguridad:** Enmascaramiento, anonimización, clasificación de sensibilidad y trazabilidad con Microsoft Purview.
8. **IA y analítica predictiva:** Preparación de datos para soluciones de forecasting, asistente y consumo analítico.

## Estructura del repositorio

De acuerdo con la estructura del proyecto, los archivos están organizados de la siguiente manera:

```
Practica05-RolesServicios/
├── README.md                  <-- Documentación general del proyecto
├── ejercicios-clase07.md      <-- Resolución de la práctica y ejercicios
├── ejercicios-clase07.pdf      <-- Resolución de la práctica y ejercicios
├── image.png                  <-- Diagrama de arquitectura relacionado con la práctica
```

## Objetivo del proyecto

El objetivo de esta práctica es comprender cómo se gestionan los datos en entornos modernos, cómo se diseñan arquitecturas analíticas y qué roles intervienen en la creación de soluciones de datos en la nube. La actividad combina teoría, análisis de casos reales y resolución de ejercicios orientados a Azure y plataformas de analítica.

## Resumen de contenidos clave

### 1. Tipos de datos y formatos

La práctica empieza por clasificar distintas fuentes de información según su naturaleza:

- Archivos CSV como datos estructurados.
- JSON como ejemplo semiestructurado.
- Audio, imágenes y documentos no estructurados.

Además, se analiza qué formato es adecuado en cada escenario:

- CSV para intercambio simple.
- Parquet para analítica massiva.
- Delta Lake para trazabilidad y versionado.
- Avro para streaming.
- XML para integraciones tradicionales.

### 2. OLTP y OLAP

Se distinguen dos tipos de carga de trabajo:

- OLTP: transacciones operativas actuales, rápidas y centradas en negocio en tiempo real.
- OLAP: consultas analíticas sobre grandes volúmenes de datos históricos para tomar decisiones.

### 3. Roles de datos en Azure

Se identifican los responsables de cada parte del ciclo de datos:

- Data Engineer: implementa pipelines y garantiza la calidad del flujo.
- DBA: cuida la integridad, backups y recuperación.
- Data Analyst: interpreta datos y genera informes.
- Data Scientist: construye modelos predictivos.
- AI Engineer: integra soluciones inteligentes.
- Data Architect: define la arquitectura global.
- Analytics Engineer: asegura métricas consistentes y reutilizables.

### 4. Arquitecturas modernas

Se comparan soluciones como:

- Databricks sobre cloud
- Microsoft Fabric como plataforma SaaS unificada
- AWS con S3, Glue y Redshift
- GCP con BigQuery
- Ecosistemas Open Source
- Snowflake + dbt + DuckDB

### 5. Caso práctico Grupo Alimenta

Se diseña una solución con:

- Azure Data Factory para ingesta de datos.
- Event Hubs para streaming.
- ADLS Gen2 como Data Lake.
- Databricks para procesamiento.
- Delta Lake para capas Bronze, Silver y Gold.
- Power BI para visualización.
- Microsoft Purview para gobernanza.

# Laboratorio 09: Calidad de datos en Unity Catalog

## Descripción

Laboratorio práctico para implementar y administrar restricciones de calidad de datos con Lakeflow Spark Declarative Pipelines en Azure Databricks. El proyecto crea la plataforma de datos de ClearCover Insurance, carga reclamos sin procesar en una tabla bronze, aplica validaciones en la capa silver y genera un resumen en la capa gold.

## Autor

Victor

## Contenido del proyecto

```text
Lab-09/
|-- laboratorio_09_calidad_de_datos (1).md
|-- README.md
`-- img/
    |-- 01-importar-notebook.png
    |-- 02-configurar-unity-catalog.png
    |-- 03-crear-esquemas-y-volumen.png
    |-- 04-escribir-csv-en-volumen.png
    |-- 05-cargar-tabla-delta-bronze.png
    |-- 06-explorar-calidad-datos-bronze.png
    |-- 07-esquema-tabla-bronze.png
    |-- 08-validacion-nulabilidad-y-estado.png
    |-- 09-comprobaciones-tipos-de-datos.png
    |-- 10-manejo-schema-drift-rescued-data.png
    `-- 11-ejecucion-y-monitoreo-pipeline.png
```

## Requisitos

- Espacio de trabajo de Azure Databricks con Unity Catalog y plan Premium.
- Computación Serverless habilitada.
- Permisos para crear catálogos, esquemas, volúmenes y tablas.
- Conocimientos básicos de Python, SQL y PySpark.

## Cómo ejecutar

1. Abre el laboratorio en Azure Databricks:
   - Importa el notebook desde el enlace incluido en `laboratorio_09_calidad_de_datos (1).md`.
   - Selecciona **Serverless compute**.

2. Ejecuta las celdas del notebook de configuración de arriba hacia abajo.

3. Importa el archivo Python del pipeline desde la URL indicada en el laboratorio.

4. En **Jobs & Pipelines**, crea un pipeline ETL Python con esta configuración:
   - Nombre: `ClearCover Claims Quality Pipeline`
   - Modo: `Triggered`
   - Catálogo destino: `insurance_lab`
   - Esquema destino: `silver`
   - Computación: `Serverless`

5. Agrega el archivo Python importado como código fuente del pipeline y completa las restricciones descritas en el documento.

6. Haz clic en **Start** y espera a que termine la ejecución completa.

7. Consulta las tablas de salida:

```sql
SELECT COUNT(*) AS valid_claim_count
FROM insurance_lab.silver.claims_validated;

SELECT *
FROM insurance_lab.gold.claims_summary;

SELECT claim_id, _rescued_data
FROM insurance_lab.silver.claims_rescued
WHERE _rescued_data IS NOT NULL;
```

## Limpieza

Para eliminar los recursos creados por el laboratorio:

```sql
DROP CATALOG IF EXISTS insurance_lab CASCADE;
```

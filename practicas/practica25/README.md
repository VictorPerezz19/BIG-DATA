# Práctica 25 – ETL en Azure Databricks (arquitectura Medallion) + Power BI

Proyecto **TechVentas S.L.**: pipeline ETL Bronze → Silver → Gold sobre Delta Lake en Azure Databricks y dashboard en Power BI.

## Qué contiene este repositorio

| Ruta | Contenido |
|---|---|
| `notebooks/01_generar_datos.py` | Genera datos sintéticos (100 clientes, 20 productos, 2000 ventas con datos sucios) en un Volume de Unity Catalog |
| `notebooks/02_etl_bronze.py` | Capa Bronze: ingesta cruda a Delta con metadatos de ingesta |
| `notebooks/03_etl_silver.py` | Capa Silver: limpieza, tipado, normalización de fechas, deduplicación e informe de calidad |
| `notebooks/04_etl_gold.py` | Capa Gold: 4 tablas de KPIs de negocio |
| `notebooks/05_delta_avanzado.py` | Delta Lake avanzado: historial, time travel, MERGE, OPTIMIZE e inventario |
| `TechVentas_Dashboard.pbix` | Dashboard de Power BI conectado a las tablas Gold |
| `capturas/` | Capturas de pantalla que evidencian el trabajo |

## Entorno utilizado (y diferencias con el enunciado)

- Azure Databricks **Premium**, workspace **Serverless**, región France Central.
- Lenguaje: **Python (PySpark)** en lugar de Scala. Los notebooks serverless no soportan Scala y la suscripción Azure for Students no tiene cuota de vCPU para crear un clúster clásico.
- Gobierno de datos con **Unity Catalog**: esquemas `bronze`, `silver` y `gold` y tablas Delta gestionadas (`saveAsTable`).
- Power BI Desktop se conecta a un **SQL Warehouse serverless** (en lugar de un clúster) con autenticación de cuenta de organización.

## Resultados

| Capa | Tabla | Registros |
|---|---|---|
| Bronze | ventas / clientes / productos | 2000 / 100 / 20 |
| Silver | ventas / clientes / productos | 1848 / 100 / 20 |
| Gold | ventas_mensual_categoria | 48 |
| Gold | kpi_segmento | 29 |
| Gold | ranking_productos | 20 |
| Gold | ventas_canal | 48 |

Calidad en Silver: se descartan ventas con `cliente_id` nulo, cantidad o precio no positivos y `venta_id` duplicados; se unifican fechas `dd/MM/yyyy` y `yyyy-MM-dd`.

## Dashboard (Power BI)

3 tarjetas (facturación neta, número de ventas, ticket medio), gráfico de líneas (facturación por mes), áreas (unidades por mes), columnas apiladas (facturación por trimestre y categoría), treemap (facturación por categoría) y 2 segmentaciones (categoría y trimestre).

## Cómo reproducirlo

1. Importar los notebooks en un workspace de Databricks con Unity Catalog y adjuntar computación serverless.
2. Ejecutar en orden `01` → `05`.
3. Crear un SQL Warehouse y abrir `TechVentas_Dashboard.pbix` en Power BI Desktop (actualizar credenciales con tu cuenta).

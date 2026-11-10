# Lab 08 - Cleanse, Transform, and Load Data into Unity Catalog

Práctica de Azure Databricks centrada en la ingesta, el perfilado, la tipificación,
la limpieza y la transformación de datos inmobiliarios mediante PySpark y SQL.

## Autor

- **Víctor Pérez**

## Estructura del proyecto

```text
lab08-DP750/
├── README.md
├── lab08.md
└── img/
    ├── carga-tablas-bronze.png
    ├── estadisticas-tabla.png
    ├── resumen-estadistico-listings.png
    ├── creacion-listings-typed.png
    ├── comparacion-timestamp.png
    ├── acceso-tipos-complejos.png
    ├── deteccion-duplicados.png
    ├── deduplicacion-row-number.png
    ├── deduplicacion-pyspark.png
    ├── limpieza-imputacion-nulos.png
    ├── inner-join-listings-agents.png
    ├── agentes-sin-inmuebles.png
    ├── inmuebles-no-vendidos.png
    ├── pivot-inmuebles-activos.png
    └── unpivot-estadisticas-mercado.png
```

## Requisitos

- Workspace de **Azure Databricks** con un clúster activo para ejecutar PySpark
  y, opcionalmente, un SQL Warehouse para las consultas SQL.
- Unity Catalog habilitado y permisos para crear los esquemas, el volumen y las
  tablas del catálogo utilizado.
- Runtime de Databricks con soporte para Apache Spark, PySpark y SQL.
- Los datos CSV de ejemplo disponibles en el volumen
  `/Volumes/lab06/bronze/raw_files`.

## Ejecución

1. Abrir o copiar el contenido de [lab08.md](./lab08.md) en un notebook de
   Azure Databricks.
2. Conectar el notebook a un clúster de Databricks. Las celdas SQL también
   pueden ejecutarse desde un SQL Warehouse compatible.
3. Ejecutar las celdas en orden, comenzando por la creación de los esquemas y
   del volumen.
4. Cargar los CSV en las tablas Bronze:
   `lab06.bronze.listings`, `lab06.bronze.agents`,
   `lab06.bronze.sales` y `lab06.bronze.market_stats`.
5. Continuar con los ejercicios de perfilado, tipificación, limpieza, joins,
   pivot y unpivot.
6. Comparar las salidas con las capturas incluidas en `img/`.

El informe conserva las consultas y el código PySpark utilizados en cada paso.
La limpieza de recursos de Azure es opcional y se realiza al finalizar la
práctica, según las indicaciones del propio informe.

## Contenido de la práctica

- Creación de la estructura Bronze/Silver en Unity Catalog.
- Cálculo de estadísticas y resumen descriptivo de `listings`.
- Conversión explícita de tipos, incluyendo `DECIMAL`, `TIMESTAMP_NTZ` y tipos
  complejos (`ARRAY`, `MAP` y `STRUCT`).
- Detección y eliminación de duplicados y tratamiento de valores nulos.
- Joins entre inmuebles, agentes y ventas.
- Transformaciones `PIVOT` y `UNPIVOT` sobre estadísticas de mercado.

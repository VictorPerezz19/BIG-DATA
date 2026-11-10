# Lab 07 - Ingesta de datos en Unity Catalog

Informe técnico del laboratorio de Databricks sobre la ingesta de datos solares y eventos de turbinas mediante PySpark, SQL, Delta Lake y Auto Loader.

## Autor

Victor Pérez

## Estructura del proyecto

```text
lab07-DP750/
├── README.md
├── lab07.md
└── img/
    ├── 01-creacion-catalogo-unity-catalog.png
    ├── 02-creacion-esquemas-bronze-silver.png
    ├── 03-creacion-volumen-raw-files.png
    ├── 04-generacion-datos-prueba-raw-files.png
    ├── 05-lectura-csv-solar-dataframe.png
    ├── 06-esquema-muestra-df-solar.png
    ├── 07-escritura-tabla-bronze-solar-readings.png
    ├── 08-verificacion-recuentos-solar-readings.png
    ├── 09-creacion-tabla-bronze-turbine-events.png
    ├── 10-copy-into-inicial.png
    ├── 11-verificacion-idempotencia-copy-into.png
    ├── 12-ctas-daily-solar-production.png
    ├── 13-generacion-oleadas-incoming.png
    ├── 14-ejecucion-autoloader.png
    └── 15-verificacion-streaming.png
```

## Requisitos

- Un workspace de **Azure Databricks** con Unity Catalog habilitado.
- Permisos para crear el catálogo `solaris_lab`, los esquemas, el volumen y las tablas Delta.
- Un notebook de Databricks con soporte para Python, PySpark y SQL.
- Un catálogo activo con una ubicación administrada disponible.

## Ejecución

1. Abre o copia el contenido de [`lab07.md`](lab07.md) en un notebook de Databricks.
2. Ejecuta las celdas en el orden indicado, comenzando por la creación del catálogo y los esquemas.
3. Ejecuta la celda proporcionada que genera `solar_readings.csv` y `turbine_events.csv` en el volumen `raw_files`.
4. Completa los ejercicios de ingesta batch, `COPY INTO`, CTAS y Auto Loader.
5. Comprueba los resultados esperados en cada sección y conserva las capturas como evidencia.

> El informe contiene las instrucciones y el código de cada ejercicio. Las capturas enlazadas se encuentran en `img/`.

## Flujo de datos

1. Los archivos CSV se generan en `solaris_lab.bronze.raw_files`.
2. `solar_readings.csv` se ingiere con un DataFrame de PySpark en `bronze.solar_readings`.
3. `turbine_events.csv` se ingiere con `COPY INTO` en `bronze.turbine_events`.
4. La tabla `silver.daily_solar_production` resume la producción por fecha y sitio.
5. Auto Loader procesa las oleadas de `incoming/` en `bronze.solar_readings_stream`.

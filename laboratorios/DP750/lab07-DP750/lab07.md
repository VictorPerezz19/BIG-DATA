# Informe de Ejecución Técnica: Lab 07 - Ingest Data into Unity Catalog

---

## Exercise 1: Set up the Solaris Energy Data Platform

### Task 1 — Set up the Unity Catalog structure

#### Celda Python (Determinación de Storage Root y Creación del Catálogo)
```python
default_catalog = spark.catalog.currentCatalog()

storage_root = (
    spark.sql(f"DESCRIBE CATALOG EXTENDED {default_catalog}")
    .filter("info_name = 'Storage Root'")
    .select("info_value")
    .first()[0]
)
print (f"Storage root: {storage_root}")

spark.sql(f"""
    CREATE CATALOG IF NOT EXISTS solaris_lab
    MANAGED LOCATION '{storage_root}'
    COMMENT 'Solaris Energy analytics platform — solar farms and wind turbines across Europe'
""")
```

#### Celda SQL (Creación de Esquemas `bronze`, `silver` y Volumen `raw_files`)
```sql
%sql
CREATE SCHEMA IF NOT EXISTS solaris_lab.bronze
  COMMENT 'Raw ingested data — unmodified, as received from field systems';

CREATE SCHEMA IF NOT EXISTS solaris_lab.silver
  COMMENT 'Cleansed and enriched data — ready for analytics and reporting';
  
CREATE VOLUME IF NOT EXISTS solaris_lab.bronze.raw_files
  COMMENT 'Landing zone for raw CSV files from SCADA systems and field sensors';
```

> 📸 **Captura 1.1: Ejecución Task 1 — Estructura de Unity Catalog**
> * **Cuándo hacer la captura:** Tras ejecutar la celda Python de creación del catálogo y la celda SQL de creación de los esquemas `bronze`/`silver` y el volumen `raw_files` mostrando estado de éxito (`OK`).
> * ![Creación del catálogo Unity Catalog](img/01-creacion-catalogo-unity-catalog.png)
> * ![Creación de esquemas bronze y silver](img/02-creacion-esquemas-bronze-silver.png)
> * ![Creación del volumen raw_files](img/03-creacion-volumen-raw-files.png)
> 
> *Notas / Resultado observado:*

---

### Task 1 (Provided) — Populate the volume with sample data

Ejecución de la celda de Python provista que escribe localmente:
- `/Volumes/<catalog>/bronze/raw_files/solar_readings.csv` (35 lecturas solares)
- `/Volumes/<catalog>/bronze/raw_files/turbine_events.csv` (20 eventos de turbinas)

```python
# Celda provista en el notebook que escribe solar_csv y turbine_csv en el volumen
```

> 📸 **Captura 1.2: Generación de datos de prueba en raw_files**
> * **Cuándo hacer la captura:** En cuanto la celda finalice imprimiendo el mensaje: `✅ Sample data written to /Volumes/.../bronze/raw_files/`.
> * ![Generación de datos de prueba en raw_files](img/04-generacion-datos-prueba-raw-files.png)
> 
> *Archivos generados:* `solar_readings.csv`, `turbine_events.csv`.

---

## Exercise 2: Batch Ingestion with PySpark DataFrames

### Task 2.1 — Read the solar readings CSV into a DataFrame

**Código a colocar en el `# TODO`:**
```python
# Leer solar_readings.csv con header e inferSchema
df_solar = (
    spark.read
    .format("csv")
    .option("header", "true")
    .option("inferSchema", "true")
    .load(f"/Volumes/{spark.catalog.currentCatalog()}/bronze/raw_files/solar_readings.csv")
)

```

![Lectura del CSV solar en un DataFrame](img/05-lectura-csv-solar-dataframe.png)

### Task 2.2 — Inspect the schema and sample rows

**Código a colocar en los `# TODO`:**
```python
# Print the schema
df_solar.printSchema()

# Display a sample of the data
display(df_solar)
```

> 📸 **Captura 2.1: Esquema y visualización de df_solar**
> * **Cuándo hacer la captura:** Tras ejecutar `printSchema()` y `display(df_solar)`, mostrando las columnas numéricas (`power_kw`, `irradiance_w_m2`, `temperature_c`) y la tabla de datos interactiva.
> * ![Esquema y muestra de df_solar](img/06-esquema-muestra-df-solar.png)
> 
> *Validación de tipos:*

---

### Task 2.3 — Write the DataFrame to a Delta table

**Código a colocar en el `# TODO`:**
```python
# Escritura en overwrite mode en bronze.solar_readings
df_solar.write.mode("overwrite").saveAsTable("bronze.solar_readings")
```

> 📸 **Captura 2.2: Escritura en tabla managed bronze.solar_readings**

> * ![Escritura de bronze.solar_readings](img/07-escritura-tabla-bronze-solar-readings.png)
> 

---

### Task 2.4 — Verify the ingested table

**Código SQL a colocar en los `-- TODO`:**
```sql
%sql
-- Count all rows in solar_readings (Esperado: 35)
SELECT COUNT(*) AS total_rows FROM bronze.solar_readings;

-- Count only rows where status = 'Fault' (Esperado: 3)
SELECT COUNT(*) AS fault_rows FROM bronze.solar_readings WHERE status = 'Fault';
```

> 📸 **Captura 2.3: Verificación de recuentos en solar_readings**
> * ![Verificación de recuentos en solar_readings](img/08-verificacion-recuentos-solar-readings.png)
> 

---

## Exercise 3: SQL-Based Ingestion

### Task 3.1 — Create the turbine events target table

**Código SQL a colocar en el `-- TODO`:**
```sql
%sql
CREATE TABLE IF NOT EXISTS bronze.turbine_events (
  event_id STRING,
  turbine_id STRING,
  site_id STRING,
  event_timestamp TIMESTAMP,
  event_type STRING,
  severity STRING,
  description STRING,
  resolved BOOLEAN
)
USING DELTA;
```

> 📸 **Captura 3.1: DDL de creación de bronze.turbine_events**
> * **Cuándo hacer la captura:** Tras ejecutar la celda SQL con salida `OK`.
> * ![Creación de bronze.turbine_events](img/09-creacion-tabla-bronze-turbine-events.png)
> 
> *Estructura:* 8 columnas tipadas con formato Delta.

---

### Task 3.2 — Load turbine events with COPY INTO

**Código SQL a colocar en el `-- TODO`:**
```sql
%sql
COPY INTO bronze.turbine_events
FROM '/Volumes/${da.catalog}/bronze/raw_files/turbine_events.csv'
FILEFORMAT = CSV
FORMAT_OPTIONS ('header' = 'true', 'inferSchema' = 'true');
```
*(Nota: si `${da.catalog}` no está interpolado en la celda, se usa la ruta explícita con el nombre de catálogo activo).*

> 📸 **Captura 3.2: Ejecución de COPY INTO inicial**
> * **Cuándo hacer la captura:** Con la tabla de resumen de `COPY INTO` mostrando los archivos leídos y filas insertadas (20 filas).
> * ![Ejecución inicial de COPY INTO](img/10-copy-into-inicial.png)
> 
> *Métricas de carga:* `num_affected_rows` / `num_inserted_rows` = 20.

---

### Task 3.3 — Verify idempotency

**Código SQL para verificación:**
```sql
%sql
-- Count rows in turbine_events (first check)
SELECT COUNT(*) AS count_first_check FROM bronze.turbine_events;

-- Run COPY INTO again (same command as Task 3.2)
COPY INTO bronze.turbine_events
FROM '/Volumes/${da.catalog}/bronze/raw_files/turbine_events.csv'
FILEFORMAT = CSV
FORMAT_OPTIONS ('header' = 'true', 'inferSchema' = 'true');

-- Count rows again — confirm the count is unchanged
SELECT COUNT(*) AS count_second_check FROM bronze.turbine_events;
```

> 📸 **Captura 3.3: Comprobación de idempotencia de COPY INTO**
> * **Cuándo hacer la captura:** Mostrando que tras la segunda ejecución de `COPY INTO`, el recuento se mantiene idéntico en 20 sin duplicados.
> * ![Verificación de idempotencia de COPY INTO](img/11-verificacion-idempotencia-copy-into.png)
> 
> *Resultado de idempotencia:* Primer conteo = 20 | Segundo conteo = 20 (archivos omitidos por deduplicación interna).

---

### Task 3.4 — Build a silver summary table with CTAS

**Código SQL para la agregación condicional:**
```sql
%sql
-- Create or replace silver.daily_solar_production
CREATE OR REPLACE TABLE silver.daily_solar_production AS
SELECT 
    DATE(reading_timestamp) AS reading_date,
    site_id,
    ROUND(SUM(CASE WHEN status = 'Normal' THEN power_kw ELSE 0 END), 2) AS total_power_kw,
    ROUND(AVG(irradiance_w_m2), 2) AS avg_irradiance,
    COUNT(CASE WHEN status = 'Fault' THEN 1 END) AS fault_count
FROM bronze.solar_readings
GROUP BY DATE(reading_timestamp), site_id;

-- Query the summary table to verify results
SELECT * 
FROM silver.daily_solar_production
ORDER BY reading_date, site_id;
```

> 📸 **Captura 3.4: Creación y consulta CTAS silver.daily_solar_production**
> * **Cuándo hacer la captura:** Al ver la tabla agregada resultante ordenada por fecha y planta solar.
> * ![Creación y consulta de la tabla CTAS silver](img/12-ctas-daily-solar-production.png)
> 
> *Registros generados:* Agregaciones por sitio y día calculadas con éxito.

---

## Exercise 4: Continuous File Ingestion with Auto Loader

### Task 4 (Provided) — Simulate incoming data files

Ejecución de la celda Python provista que crea el directorio `incoming/` con los archivos:
- `wave_1.csv` (SITE_DE_001 a las 09:00 - 5 filas)
- `wave_2.csv` (SITE_ES_001 a las 09:15 - 5 filas)
- `wave_3.csv` (SITE_DE_001 a las 09:30 - 5 filas)

> 📸 **Captura 4.1: Generación de las 3 oleadas en incoming/**
> * **Cuándo hacer la captura:** Tras ver el mensaje de confirmación `✅ Wrote 3 incoming files to .../incoming/`.
> * ![Generación de oleadas en incoming](img/13-generacion-oleadas-incoming.png)

---

### Task 4.1 — Configure the Auto Loader read stream

**Código a colocar en el `# TODO`:**
```python
df_autoloader = (
    spark.readStream
    .format("cloudFiles")
    .option("cloudFiles.format", "csv")
    .option("cloudFiles.schemaLocation", f"/Volumes/{spark.catalog.currentCatalog()}/bronze/raw_files/schema")
    .option("cloudFiles.inferColumnTypes", "true")
    .option("header", "true")
    .load(f"/Volumes/{spark.catalog.currentCatalog()}/bronze/raw_files/incoming/")
)
```

### Task 4.2 — Write the stream to a Delta table

**Código a colocar en el `# TODO`:**
```python
query = (
    df_autoloader.writeStream
    .format("delta")
    .outputMode("append")
    .option("checkpointLocation", f"/Volumes/{spark.catalog.currentCatalog()}/bronze/raw_files/checkpoint")
    .trigger(availableNow=True)
    .toTable("bronze.solar_readings_stream")
)

query.awaitTermination()
```

> 📸 **Captura 4.2: Ejecución del stream con trigger(availableNow=True)**
> * **Cuándo hacer la captura:** En cuanto finalice el proceso de streaming con estado completado en verde.
> * ![Ejecución del stream Auto Loader](img/14-ejecucion-autoloader.png)
> 
> *Comportamiento observado:* Procesamiento por lotes de los ficheros disponibles y detención limpia del stream.

---

### Task 4.3 — Verify the Auto Loader ingestion

**Código SQL a colocar en los `-- TODO`:**
```sql
%sql
-- Count all rows in solar_readings_stream (Esperado: 15)
SELECT COUNT(*) AS total_streaming_rows FROM bronze.solar_readings_stream;

-- Show a sample of rows ordered by reading_timestamp
SELECT * 
FROM bronze.solar_readings_stream
ORDER BY reading_timestamp ASC
LIMIT 10;
```

> 📸 **Captura 4.3: Verificación de recuento y muestra de streaming**
> * **Cuándo hacer la captura:** Al ver el resultado con exactamente 15 filas procesadas (5 por oleada) y la muestra ordenada temporalmente.
> * ![Verificación de la ingesta streaming](img/15-verificacion-streaming.png)
> 
> *Métricas observadas:* 15 filas procesadas exactamente una vez (exactly-once processing).

---

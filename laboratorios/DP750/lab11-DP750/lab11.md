# Lab 11: Implement Lakeflow Jobs with Azure Databricks

**Alumno:** Víctor Pérez Martínez  
**Curso:** Máster en Big Data & Inteligencia Artificial — Tajamar Tech  
**Módulo:** Implement Data Engineering Solutions using Azure Databricks (DP-750)  

---

## Introducción

En este laboratorio se automatiza un pipeline de ingeniería de datos para **TelConnect**, un proveedor regional de telecomunicaciones que gestiona millones de registros de llamadas, SMS y sesiones de datos (*Call Detail Records* — **CDR**). 

El objetivo es implementar una **arquitectura Medallion** (`Bronze` → `Silver` → `Gold`) utilizando un notebook parametrizado y orquestando su ejecución mediante **Lakeflow Jobs** en Azure Databricks, configurando disparadores, dependencias de tareas, notificaciones de fallo y políticas de reintento.

---

## Parte 1: Ejecución del Notebook de Pipeline

### Paso 1.1: Importación del Notebook y Configuración
1. En el workspace de Databricks, navegamos a nuestra carpeta de trabajo.
2. Seleccionamos **Import** → **URL** e importamos el notebook oficial del laboratorio:
   `https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/11-implement-lakeflow-jobs.ipynb`
3. Asignamos el recurso de cómputo **Serverless**.

![Configuración inicial del notebook](img/01-configuracion-notebook.png)

### Paso 1.2: Ejercicio 1 — Creación de la estructura en Unity Catalog
Se registra el parámetro `processing_date` y se crea el catálogo `telconnect_lab` junto con los esquemas de la arquitectura Medallion (`bronze`, `silver`, `gold`).

```python
import datetime

# Registrar parámetro de fecha
dbutils.widgets.text("processing_date", str(datetime.date.today()), "Processing Date (YYYY-MM-DD)")
processing_date = dbutils.widgets.get("processing_date")
print(f"Processing date: {processing_date}")
```

```python
# Crear Catálogo y Esquemas
default_catalog = spark.catalog.currentCatalog()
storage_root = spark.sql(f"DESCRIBE CATALOG EXTENDED {default_catalog}").filter("info_name = 'Storage Root'").select("info_value").first()[0]

catalog = "telconnect_lab"
spark.sql(f"CREATE CATALOG IF NOT EXISTS {catalog} MANAGED LOCATION '{storage_root}' COMMENT 'TelConnect network analytics platform'")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.bronze COMMENT 'Raw ingested Call Detail Records'")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.silver COMMENT 'Cleaned and validated CDR data'")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.gold COMMENT 'Aggregated network usage metrics for reporting'")
```

![Creación del catálogo y los esquemas Bronze, Silver y Gold](img/02-catalogo-esquemas.png)

---

### Paso 1.3: Ejercicio 2 — Ingesta de Datos (Capa Bronze)
Se crea un volumen para los datos crudos, se descarga el archivo `telecom_cdrs.csv` desde GitHub y se guarda en la tabla Delta Bronze.

```python
import urllib.request
from pyspark.sql.types import *

# Crear volumen y descargar datos
spark.sql("CREATE VOLUME IF NOT EXISTS telconnect_lab.bronze.raw_uploads COMMENT 'Landing zone for raw CDR files'")
url = "https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/data/telecom_cdrs.csv"
dest = "/Volumes/telconnect_lab/bronze/raw_uploads/telecom_cdrs.csv"
urllib.request.urlretrieve(url, dest)

# Cargar y guardar en Bronze
raw_df = spark.read.option("header", True).schema(cdr_schema).csv(dest)
raw_df.write.format("delta").mode("overwrite").saveAsTable("telconnect_lab.bronze.cdr_bronze")
```

![Creación del volumen y descarga del CSV](img/03-volumen-descarga-datos.png)
![Definición del esquema y carga de los CDR](img/04-esquema-carga-cdr.png)
![Escritura de la tabla Bronze](img/05-tabla-bronze-escrita.png)
![Consulta de los datos Bronze](img/06-datos-bronze.png)


---

### Paso 1.4: Ejercicio 3 — Limpieza y Validación (Capa Silver)
Se aplican reglas de calidad sobre los datos en Bronze para filtrar registros corruptos (duraciones negativas, falta de destinatario) antes de guardarlos en Silver.

```python
from pyspark.sql.functions import col

bronze_df = spark.table("telconnect_lab.bronze.cdr_bronze")
silver_df = (
    bronze_df
    .filter(col("duration_seconds") >= 0)
    .filter(~((col("call_type").isin("VOICE", "DATA")) & col("callee_msisdn").isNull()))
    .filter(~((col("call_type") == "VOICE") & (col("call_status") == "COMPLETED") & (col("duration_seconds") == 0)))
    .filter(col("call_type").isin("VOICE", "DATA", "SMS"))
)

silver_df.write.format("delta").mode("overwrite").saveAsTable("telconnect_lab.silver.cdr_silver")
```

![Limpieza y escritura de la tabla Silver](img/07-limpieza-tabla-silver.png)
![Conteo de registros Silver](img/08-conteo-registros-silver.png)

---

### Paso 1.5: Ejercicio 4 — Agregación de Métricas (Capa Gold)
Se generan las métricas agregadas por región y tipo de red (total de llamadas, tasa de caídas, duración media, etc.) para los cuadros de mando de operaciones.

```python
from pyspark.sql.functions import count, sum as spark_sum, avg, when, round as spark_round

gold_df = (
    silver_df
    .groupBy("region", "network_type")
    .agg(
        count("*").alias("total_calls"),
        count(when(col("call_status") == "COMPLETED", 1)).alias("completed_calls"),
        spark_round(count(when(col("call_status") == "DROPPED", 1)) * 100.0 / count("*"), 2).alias("drop_rate_pct"),
        spark_round(avg(when((col("call_type") == "VOICE") & (col("duration_seconds") > 0), col("duration_seconds"))), 1).alias("avg_voice_duration_sec"),
        spark_round(spark_sum(when(col("call_type") == "DATA", col("data_mb"))), 2).alias("total_data_mb"),
    )
    .orderBy("region", "network_type")
)

gold_df.write.format("delta").mode("overwrite").saveAsTable("telconnect_lab.gold.network_summary")
```

![Agregación y escritura de la tabla Gold](img/09-agregacion-tabla-gold.png)

---

### Paso 1.6: Ejercicio 5 — Preparación del Notebook para Lakeflow Jobs
Se publican los resultados generados como `taskValues` para que las tareas posteriores puedan utilizarlos y se devuelve un estado al finalizar el notebook.

```python
import json

gold_row_count = spark.table("telconnect_lab.gold.network_summary").count()
dbutils.jobs.taskValues.set(key="gold_row_count", value=gold_row_count)

result = json.dumps({"status": "success", "processing_date": processing_date, "gold_rows": gold_row_count})
dbutils.notebook.exit(result)
```

![Finalización del notebook y publicación de task values](img/10-finalizacion-task-values.png)

---

## Parte 2: Orquestación con Lakeflow Jobs

### Ejercicio 1: Creación del Job y Tarea Principal
1. En **Jobs & Pipelines**, creamos un Job llamado `TelConnect CDR Pipeline`.
2. Configuramos la primera tarea:
   * **Task name:** `process_cdrs`
   * **Type:** Notebook (Serverless) apuntando a nuestro notebook `11-implement-lakeflow-jobs`.
3. Añadimos un parámetro dinámico al Job: **Key:** `processing_date` | **Value:** `{{job.trigger.time.iso_date}}`.

### Ejercicio 2: Tarea SQL Dependiente
1. En el **SQL Editor**, creamos y guardamos la siguiente consulta como `summarize_gold_query`:
   ```sql
   SELECT region, network_type, total_calls, drop_rate_pct 
   FROM telconnect_lab.gold.network_summary 
   ORDER BY drop_rate_pct DESC;
   ```
2. Añadimos una nueva tarea al Job:
   * **Task name:** `summarize_gold`
   * **Type:** SQL query (seleccionando `summarize_gold_query` y ejecutado en un Serverless SQL warehouse).
   * **Depends on:** `process_cdrs` (All succeeded).

> 📸 **[CAPTURA 4: Vista del DAG del Job mostrando la dependencia secuencial `process_cdrs` → `summarize_gold` y el panel derecho con el parámetro de fecha configurado]**

---

### Ejercicio 3 y 4: Configuración de Triggers (Eventos y Schedule)
1. **File Arrival Trigger (Ej. 3):** Configuramos un trigger de tipo `File arrival` apuntando a `/Volumes/telconnect_lab/bronze/raw_uploads/` con una espera (*Wait after last change*) de `60` segundos.
2. **Cron Schedule (Ej. 4):** Eliminamos el trigger de archivos y lo sustituimos por una programación fija (`Scheduled`):
   * **Expresión Cron:** `0 0 2 * * ?` (Para ejecutarse diariamente a las 02:00 AM).
   * **Time zone:** `Europe/Amsterdam`.

![Configuración del Job y su trigger](img/11-configuracion-job.png)

---

### Ejercicio 5 y 6: Notificaciones de fallo, Reintentos y Timeouts
1. **Notificaciones del Job:** Se configura una alerta por correo electrónico para el evento **Failure**.
2. **Notificaciones de Tarea:** En la tarea `process_cdrs`, se añade la misma alerta marcando la opción *Mute notifications until the last retry*.
3. **Reintentos automáticos:** Para `process_cdrs`, configuramos **2** intentos (*Retry count*) con un intervalo de **60** segundos (*Retry interval*).
4. **Timeouts:** Se establecen umbrales de métricas en la tarea: *Warning* a los **20 minutos** y un *Timeout* a los **30 minutos**.

![Política de reintentos](img/12-politica-reintentos.png)

---

### Ejercicio 7: Ejecución y Monitorización del Pipeline Completo
1. Lanzamos el pipeline manualmente con el botón **Run now**.
2. Desde la pestaña **Runs**, monitorizamos la ejecución secuencial.

![Ejecución exitosa del Job](img/13-ejecucion-job-exitosa.png)
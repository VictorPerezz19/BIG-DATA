# Laboratorio 10: Diseñar e implementar pipelines de datos con Azure Databricks

## Introducción

Eres ingeniero de datos en **GlobStay**, un grupo hotelero que gestiona reservas en cinco propiedades (resorts de playa, refugios de montaña, hoteles urbanos y hoteles de tránsito en aeropuertos). GlobStay ejecuta un pipeline nocturno por lotes que ingiere datos brutos de reservas desde los sistemas de gestión hotelera (PMS), los limpia y valida, y genera analítica de ingresos para la dirección.

En este laboratorio diseñarás e implementarás ese pipeline de principio a fin:
- Construirás una **arquitectura Medallion (Bronze → Silver → Gold)** para datos de reservas.
- Escribirás tareas de notebook parametrizadas y reutilizables orquestadas por un **Lakeflow Job**.
- Añadirás manejo de errores para que las tareas fallen de forma controlada y notifiquen su estado.
- Configurarás dependencias entre tareas, políticas de reintentos y notificaciones.
- Explorarás flujos condicionales (**bifurcación If/else**) basados en resultados de calidad de datos.

### Requisitos previos
- Un espacio de trabajo de Azure Databricks Premium aprovisionado (Lab 00).
- Permisos para crear catálogos y esquemas en Unity Catalog.
- Conocimientos básicos de PySpark y Spark SQL.

---

## Parte 1: Ejercicios en el Notebook (Medallion + Errores + Parámetros)

### Paso 1.0: Importar el Notebook
1. En el espacio de trabajo de Databricks, haz clic en **Workspace** en la barra lateral izquierda.
2. Navega a tu carpeta de trabajo, haz clic en **⋮ (menú)** → **Import**.
3. Selecciona **URL**, pega el siguiente enlace y haz clic en **Import**:
   `https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/10-design-implement-data-pipelines.ipynb`
4. Abre el notebook importado y selecciona **Serverless compute** en la parte superior derecha.

![Captura del ejercicio de ingesta Bronze](img/01-ejercicio-ingesta-bronze.png)

> ⚠️ **Nota sobre entornos compartidos:** Si al ejecutar la celda de creación del catálogo `hospitality_lab` te da error de permisos (`PERMISSION_DENIED`) porque otro usuario ya creó ese catálogo en el metastore compartido, o si `storage_root` sale vacío, cambia `catalog = "hospitality_lab"` por un nombre único como `catalog = "hospitality_lab_victor"` (y reemplázalo en el resto de celdas del notebook).

---

### Ejercicio 1: Ingesta de datos brutos de reservas (Capa Bronze)

La **capa Bronze** almacena los datos sin modificar tal y como llegan de origen, incluyendo errores intencionales que limpiaremos en Silver.

1. Ejecuta las tres primeras celdas proporcionadas (`✅`) para obtener el `storage_root`, crear el catálogo `hospitality_lab` con los esquemas `bronze`, `silver`, `gold`, y generar el DataFrame `raw_df` con 16 registros (incluyendo duplicados, nulos, fechas invertidas y tarifas negativas o a cero).

#### 🎯 Reto 1: Escribir los datos brutos en la tabla Bronze
Completa la celda de reto para guardar `raw_df` en `hospitality_lab.bronze.bookings_bronze` en modo `overwrite` y verificar el conteo:

```python
# Escribir raw_df en la tabla Delta Bronze
raw_df.write.format("delta").mode("overwrite").saveAsTable("hospitality_lab.bronze.bookings_bronze")

# Verificar el conteo de registros
bronze_count = spark.table("hospitality_lab.bronze.bookings_bronze").count()
print(f"✅ Registros guardados en hospitality_lab.bronze.bookings_bronze: {bronze_count}")
```

![Configuración del catálogo y esquemas](img/02-configuracion-catalogo-databricks.png)
![Generación de datos de reservas](img/03-generacion-datos-reservas.png)
![Escritura de datos en la tabla Bronze](img/04-escritura-tabla-bronze.png)

---

### Ejercicio 2: Limpiar y validar datos de reservas (Capa Silver)

En la **capa Silver** debemos aplicar 4 reglas de calidad sobre los datos de Bronze:

| Problema | Encontrado en | Regla de limpieza |
| :--- | :--- | :--- |
| Reservas duplicadas | `B001` aparece dos veces | Mantener solo la primera ocurrencia por `booking_id` |
| `room_type` nulo | `B005` | Excluir registros sin tipo de habitación |
| Orden de fechas inválido | `B006` (`check_out` < `check_in`) | Excluir registros donde `check_out_date <= check_in_date` |
| Tarifa no positiva | `B007` (-50), `B012` (0) | Excluir registros donde `rate_per_night <= 0` |

*(Nota: Los correos nulos en `guest_email` de `B004` y `B015` son válidos y deben mantenerse).*

#### 🎯 Reto 2: Crear la tabla Silver
Completa la celda leyendo desde Bronze, aplicando los filtros y escribiendo en `hospitality_lab.silver.bookings_silver`:

```python
from pyspark.sql.functions import col, to_date

bronze_df = spark.table("hospitality_lab.bronze.bookings_bronze")

silver_df = (
    bronze_df
    .dropDuplicates(["booking_id"])
    .filter(col("room_type").isNotNull())
    .filter(to_date(col("check_out_date")) > to_date(col("check_in_date")))
    .filter(col("rate_per_night") > 0)
)

silver_df.write.format("delta").mode("overwrite").saveAsTable("hospitality_lab.silver.bookings_silver")

print(f"Registros en Bronze: {bronze_df.count()}")
print(f"Registros válidos en Silver: {silver_df.count()}")
silver_df.display()
```

![Limpieza y creación de la tabla Silver](img/05-limpieza-tabla-silver.png)

---

### Ejercicio 3: Construir datos listos para analítica (Capa Gold)

La **capa Gold** contiene tablas agregadas de negocio filtrando únicamente por reservas confirmadas (`booking_status = 'confirmed'`).

#### 🎯 Reto 3a: Tabla de rendimiento por propiedad (`property_performance`)
Ejecuta el siguiente código SQL para crear `hospitality_lab.gold.property_performance`:

```sql
%sql
CREATE OR REPLACE TABLE hospitality_lab.gold.property_performance AS
SELECT
    property_id,
    property_name,
    COUNT(booking_id) AS confirmed_bookings,
    SUM(DATEDIFF(to_date(check_out_date), to_date(check_in_date))) AS total_nights,
    SUM(DATEDIFF(to_date(check_out_date), to_date(check_in_date)) * rate_per_night) AS total_revenue
FROM hospitality_lab.silver.bookings_silver
WHERE booking_status = 'confirmed'
GROUP BY property_id, property_name
ORDER BY total_revenue DESC;

SELECT * FROM hospitality_lab.gold.property_performance;
```

#### 🎯 Reto 3b: Tabla de rendimiento por canal (`channel_performance`)
Ejecuta el siguiente código SQL para crear `hospitality_lab.gold.channel_performance`:

```sql
%sql
CREATE OR REPLACE TABLE hospitality_lab.gold.channel_performance AS
SELECT
    channel,
    COUNT(booking_id) AS booking_count,
    SUM(DATEDIFF(to_date(check_out_date), to_date(check_in_date)) * rate_per_night) AS total_revenue,
    ROUND(AVG(DATEDIFF(to_date(check_out_date), to_date(check_in_date)) * rate_per_night), 2) AS avg_revenue_per_booking
FROM hospitality_lab.silver.bookings_silver
WHERE booking_status = 'confirmed'
GROUP BY channel
ORDER BY total_revenue DESC;

SELECT * FROM hospitality_lab.gold.channel_performance;
```

![Rendimiento agregado por propiedad](img/06-rendimiento-por-propiedad.png)
![Rendimiento agregado por canal](img/07-rendimiento-por-canal.png)

---

### Ejercicio 4: Manejo de errores en Notebooks de Pipeline

#### 🎯 Reto 4a: Lectura segura de tablas con `try/except`
Implementa la función `safe_read_table(table_name)` capturando `PySparkException` y pruébala con una tabla válida y otra inexistente:

```python
from pyspark.errors import PySparkException

def safe_read_table(table_name):
    try:
        df = spark.table(table_name)
        print(f"✅ Tabla '{table_name}' leída correctamente ({df.count()} filas).")
        return df
    except PySparkException as e:
        print(f"❌ Error al leer '{table_name}'. Clase de error: {e.getErrorClass()}")
        return None

# Pruebas
valid_df = safe_read_table("hospitality_lab.silver.bookings_silver")
invalid_df = safe_read_table("hospitality_lab.silver.tabla_que_no_existe")
```

#### 🎯 Reto 4b: Señalizar el resultado con `dbutils.notebook.exit()`
Define la función `report_pipeline_outcome(table_name)` dejando la llamada comentada para no detener la ejecución interactiva del notebook:

```python
def report_pipeline_outcome(table_name):
    try:
        count = spark.table(table_name).count()
        dbutils.notebook.exit(f"SUCCESS: Processed {count} records from {table_name}")
    except Exception as e:
        dbutils.notebook.exit(f"FAILED: {str(e)}")

# Dejar comentada en modo interactivo:
# report_pipeline_outcome("hospitality_lab.silver.bookings_silver")
```

![Lectura segura de tablas](img/08-lectura-segura-tablas.png)
![Resultado del pipeline](img/09-resultado-pipeline.png)

---

### Ejercicio 5: Tareas de Notebook parametrizadas

#### 🎯 Reto 5a: Añadir un parámetro de ejecución (Widget)
Crea el widget `booking_status` y filtra la tabla Silver utilizando el valor recogido:

```python
dbutils.widgets.text("booking_status", "confirmed", "Booking Status Filter")
selected_status = dbutils.widgets.get("booking_status")

filtered_df = spark.table("hospitality_lab.silver.bookings_silver").filter(col("booking_status") == selected_status)
print(f"Filtro aplicado: booking_status = '{selected_status}' -> {filtered_df.count()} registros")
filtered_df.display()
```

#### 🎯 Reto 5b: Pasar valores a tareas posteriores (`taskValues`)
Configura los dos valores de tarea desde la tabla Silver:

```python
silver_table = spark.table("hospitality_lab.silver.bookings_silver")

record_count = silver_table.count()
properties_list = [row["property_id"] for row in silver_table.select("property_id").distinct().collect()]

dbutils.jobs.taskValues.set(key="silver_record_count", value=record_count)
dbutils.jobs.taskValues.set(key="properties_processed", value=properties_list)

print(f"Valores configurados -> silver_record_count: {record_count}, properties_processed: {properties_list}")
```

![Filtro por estado de reserva](img/10-filtro-booking-status.png)
![Valores de tarea](img/11-valores-de-tarea.png)

---

## Parte 2: Orquestación con Lakeflow Jobs (Interfaz Gráfica)

Ahora conectarás el notebook como un pipeline de producción multi-tarea en **Lakeflow Jobs**.

### Ejercicio: Crear un Job multi-tarea

1. En el menú lateral izquierdo de Databricks, haz clic en **Jobs & Pipelines**.
2. Haz clic en **Create job**.
3. En la parte superior, cambia el nombre por defecto a **`GlobStay Booking Pipeline`**.

#### Tarea 1 — Ingestar datos Bronze (`ingest_bronze`)
1. En el editor de tareas, pon como nombre: **`ingest_bronze`**.
2. **Type:** `Notebook`.
3. **Source:** `Workspace` → selecciona la ruta de tu notebook `10-design-implement-data-pipelines`.
4. **Compute:** `Serverless`.
5. Haz clic en **Save task**.

#### Tarea 2 — Limpiar datos Silver (`clean_silver`)
1. Haz clic en **+ Add task** debajo de la Tarea 1 (esto crea automáticamente la dependencia).
2. **Task name:** `clean_silver`, **Type:** `Notebook`, misma ruta de notebook, **Compute:** `Serverless`.
3. En **Parameters**, añade clave `layer` con valor `silver`.
4. En **Retries**, configura:
   - **Retry count:** `2`
   - **Retry interval:** `60` seconds
5. Haz clic en **Save task**.

#### Tarea 3 — Agregar datos Gold (`aggregate_gold`)
1. Haz clic en **+ Add task** debajo de la Tarea 2.
2. **Task name:** `aggregate_gold`, **Type:** `Notebook`, misma ruta de notebook, **Compute:** `Serverless`.
3. En **Parameters**, añade clave `layer` con valor `gold`.
4. Haz clic en **Save task**.

![Tareas del Lakeflow Job](img/12-tareas-del-job.png)

### Añadir notificaciones de fallo y ejecutar el Job

1. En el panel derecho de detalles del Job, baja hasta **Job notifications** y haz clic en **Edit notifications**.
2. Haz clic en **Add notification**, selecciona **On failure**, introduce tu correo electrónico y marca opcionalmente *Mute notifications until the last retry*. Haz clic en **Save**.
3. Haz clic en el botón **Run now** (arriba a la derecha).
4. Ve a la pestaña **Runs**, entra en la ejecución activa y observa cómo se completan las tres tareas en secuencia.

![Notificación de fallo](img/13-notificacion-de-fallo.png)
![Ejecución del Lakeflow Job](img/14-ejecucion-del-job.png)


---

### Ejercicio: Añadir un flujo condicional (If/else) para enrutamiento por calidad

1. Vuelve al editor del Job **`GlobStay Booking Pipeline`** (pestaña *Tasks*).
2. Deselecciona la Tarea 3 haciendo clic en el fondo vacío del lienzo y pulsa **+ Add task**.
3. **Task name:** `check_quality`, **Type:** `Notebook`, misma ruta de notebook, **Compute:** `Serverless`.
4. En **Depends on**, asegúrate de que solo dependa de **`clean_silver`** (quitando `aggregate_gold` si se marcó). Guarda la tarea.
5. Con `check_quality` seleccionada, pulsa **+ Add task**.
6. En **Type**, selecciona **`If/else condition`**.
7. **Task name:** `quality_gate`. Asegúrate de que dependa de `check_quality`.
8. En la sección **Condition**, rellena los tres campos:
   - **Condition (operando izquierdo):** `{{tasks.clean_silver.values.silver_record_count}}` *(o la expresión de umbral indicada en el formulario)*
   - **Operator:** `>` (o `<` según la lógica de alerta deseada; en la guía se indica el operador `>` y valor `5`).
   - **Value:** `5`
9. Haz clic en **Save task**.
10. Ahora verás dos ramas saliendo de `quality_gate`:
    - En la rama **If true**, haz clic en **+ Add task** y crea la tarea **`alert_data_issues`** (Tipo `Notebook`, misma ruta, `Serverless`).
    - En la rama **If false**, haz clic en **+ Add task** y crea la tarea **`proceed_gold`** (Tipo `Notebook`, misma ruta, `Serverless`).

![Flujo condicional de calidad](img/15-flujo-condicional-calidad.png)

---

### Pregunta de discusión (Resumen)

> **¿Cómo se compara el enrutamiento condicional con `If/else` en el Job frente al manejo de errores dentro del propio notebook con `try/except`? ¿Cuándo elegirías cada enfoque?**
>
> - **Manejo interno (`try/except`):** Es ideal para errores técnicos recuperables a nivel de código o fila (por ejemplo, una tabla temporal que aún no existe, un fallo de formato en un registro o registrar advertencias sin detener el proceso). Permite que el notebook controle su propia lógica y devuelva un estado limpio mediante `dbutils.notebook.exit()`.
> - **Bifurcación condicional en el Job (`If/else condition`):** Es el enfoque adecuado para **reglas de negocio y orquestación de flujos** a nivel de arquitectura. Permite tomar decisiones visuales y auditables sin tocar el código (como enviar alertas a un equipo de soporte, detener la carga hacia producción en Gold o ejecutar un pipeline alternativo de cuarentena si el número de registros válidos cae por debajo de un umbral).

---

## Limpieza (Opcional)

Si deseas eliminar los recursos creados en Unity Catalog sin borrar el grupo de recursos completo de Azure:

```sql
DROP CATALOG IF EXISTS hospitality_lab CASCADE;
```
# Laboratorio 09: Implementar y administrar restricciones de calidad de datos en Unity Catalog

## Introducción

Eres un ingeniero de datos en ClearCover Insurance, un proveedor de seguros ficticio. Cada día, llegan datos de reclamos sin procesar de oficinas regionales y corredores asociados. Desafortunadamente, los datos son inconsistentes: a algunos registros les faltan identificadores obligatorios, los montos de los reclamos están formateados como cadenas de texto o tienen valores negativos, las fechas a veces están mal formadas y el esquema de origen puede agregar nuevas columnas silenciosamente con el tiempo.

Tu misión es construir un Lakeflow Spark Declarative Pipeline que aplique restricciones de calidad de datos en cada capa del flujo de trabajo, detectando los registros defectuosos antes de que lleguen a los modelos actuariales y a los paneles de informes.

### Resumen de Ejercicios

| Ejercicio | Tema | 
| ----- | ----- | 
| **Ejercicio 1** | Configurar la Plataforma de Datos de ClearCover Insurance (notebook) | 
| **Ejercicio 2** | Explorar problemas de calidad de datos en Catalog Explorer | 
| **Ejercicio 3** | Implementar validación de nulabilidad y estado | 
| **Ejercicio 4** | Agregar comprobaciones de tipos de datos usando `col().cast()` | 
| **Ejercicio 5** | Manejar la desviación de esquemas (schema drift) con datos rescatados | 
| **Ejercicio 6** | Ejecutar y monitorear el pipeline | 

> **🤖 Genie Code — Úsalo siempre**
> A lo largo de cada ejercicio en este laboratorio, se espera y te anima a usar Genie Code. Cada ejercicio incluye un prompt (indicación) sugerido para ayudarte a comenzar. Genie Code es tu compañero de programación: úsalo para generar código, comprender errores y explorar alternativas. Para abrir Genie Code, selecciona el ícono en el lado derecho de cualquier celda del notebook, o usa el atajo de teclado.

## Requisitos previos

* Un espacio de trabajo de Azure Databricks Premium aprovisionado utilizando el *Laboratorio 00: Configura tu entorno de Azure Databricks*.

* Estar familiarizado con conceptos básicos de Python y PySpark.

* Haber completado los laboratorios anteriores en esta ruta de aprendizaje (o estar cómodo con los conceptos básicos de Unity Catalog).

## Importar el Notebook de Configuración

1. En el espacio de trabajo de Databricks, haz clic en **Workspace** en la barra lateral izquierda.

2. Navega o crea una carpeta donde desees almacenar el laboratorio.

3. Haz clic en el menú **⋮ (kebab)** o haz clic derecho en la carpeta, y luego selecciona **Import**.

4. Elige **URL**, ingresa la siguiente URL y haz clic en **Import**:
   `https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/09-implement-manage-data-quality-constraints-unity-catalog.ipynb`

5. Abre el notebook importado y, en el selector de cómputo en la parte superior, elige **Serverless compute**.

![Importar el notebook de configuración](img/01-importar-notebook.png)

## Ejercicio 1: Configurar la Plataforma de Datos de ClearCover Insurance

Antes de que el pipeline de calidad de datos pueda ejecutarse, la estructura de Unity Catalog y los datos de origen en bruto deben estar en su lugar. Ejecuta cada celda en el notebook de configuración de arriba a abajo. A continuación se detalla lo que hace cada tarea del notebook:

### Tarea 1: Crear la estructura del Unity Catalog

Este paso prepara el entorno. Crea los siguientes objetos en Unity Catalog:
*   Un **catálogo** llamado `insurance_lab` (espacio de nombres principal).
*   Un **esquema bronze** (datos sin procesar).
*   Un **esquema silver** (datos validados y con tipos seguros).
*   Un **esquema gold** (datos agregados).
*   Un **volumen** llamado `raw_files` en la capa bronze.

```python
# Como no hay almacenamiento predeterminado habilitado, heredamos la ruta de almacenamiento del catálogo por defecto
default_catalog = spark.catalog.currentCatalog()

storage_root = (
    spark.sql(f"DESCRIBE CATALOG EXTENDED {default_catalog}")
    .filter("info_name = 'Storage Root'")
    .select("info_value")
    .first()[0]
)
print (f"Storage root: {storage_root}")

spark.sql(f"""
    CREATE CATALOG IF NOT EXISTS insurance_lab
    MANAGED LOCATION '{storage_root}'
    COMMENT 'ClearCover Insurance analytics platform'
""")
```

```sql
CREATE SCHEMA IF NOT EXISTS insurance_lab.bronze
  COMMENT 'Raw claims data, unmodified as received from source systems';

CREATE SCHEMA IF NOT EXISTS insurance_lab.silver
  COMMENT 'Validated claims, type-checked and quality-constrained';

CREATE SCHEMA IF NOT EXISTS insurance_lab.gold
  COMMENT 'Aggregated reporting data for dashboards';

CREATE VOLUME IF NOT EXISTS insurance_lab.bronze.raw_files
  COMMENT 'Landing zone for raw CSV claim files';
```

![Crear el catálogo y el almacenamiento administrado](img/02-configurar-unity-catalog.png)
![Crear esquemas y el volumen bronze](img/03-crear-esquemas-y-volumen.png)

### Tarea 2: Escribir el CSV de reclamos en bruto en el volumen

El conjunto de datos contiene **problemas de calidad intencionales**: identificadores faltantes, fechas mal formadas, montos no válidos y estados incorrectos (exactamente los problemas que tu pipeline solucionará).

> Nota: `claim_date` y `claim_amount` se cargan intencionalmente como **STRING**.

```python
volume_path = '/Volumes/insurance_lab/bronze/raw_files'

rows = [
    'claim_id,policy_id,customer_id,claim_date,incident_date,claim_amount,claim_type,status,coverage_amount,agent_code',
    'CLM-001,POL-1001,CUST-001,2026-01-05,2026-01-03,4500.00,AUTO,OPEN,25000.00,AGT-01',
    'CLM-002,POL-1002,CUST-002,2026-01-07,2026-01-06,12000.00,HOME,PENDING,150000.00,AGT-02',
    'CLM-003,POL-1003,CUST-003,2026-01-10,2026-01-09,250.00,HEALTH,CLOSED,5000.00,AGT-01',
    'CLM-004,,CUST-004,2026-01-12,2026-01-11,8900.00,AUTO,OPEN,30000.00,AGT-03',
    'CLM-005,POL-1005,CUST-005,2026-01-14,2026-01-13,,LIFE,PENDING,200000.00,AGT-02',
    ',POL-1006,CUST-006,2026-01-15,2026-01-14,3200.00,HOME,CLOSED,80000.00,AGT-04',
    'CLM-007,POL-1007,CUST-007,not-a-date,2026-01-16,7600.00,AUTO,OPEN,35000.00,AGT-03',
    'CLM-008,POL-1008,CUST-008,2026-01-18,2026-01-17,N/A,HEALTH,PENDING,10000.00,AGT-01',
    'CLM-009,POL-1009,CUST-009,2026-01-20,2026-01-19,-500.00,HOME,INVALID_STATUS,120000.00,AGT-04',
    'CLM-010,POL-1010,CUST-010,2026-01-22,2026-01-21,15000.00,VEHICLE,CLOSED,50000.00,AGT-02',
    'CLM-011,POL-1011,CUST-011,2026-01-25,2026-01-24,1800.00,AUTO,PENDING,20000.00,AGT-05',
    'CLM-012,POL-1012,CUST-012,2026-01-27,2026-01-26,6400.00,HEALTH,OPEN,15000.00,AGT-01',
    'CLM-013,POL-1013,CUST-013,2026-01-28,2026-01-27,92000.00,LIFE,CLOSED,300000.00,AGT-03',
    'CLM-014,POL-1014,CUST-014,2026-01-30,invalid-date,-900.00,AUTO,PENDING,22000.00,AGT-02',
    'CLM-015,POL-1015,CUST-015,2026-02-01,2026-01-31,3750.00,HOME,OPEN,95000.00,AGT-05',
    'CLM-016,POL-1016,CUST-016,2026-02-03,2026-02-02,550.00,HEALTH,CLOSED,8000.00,AGT-02',
    'CLM-017,POL-1017,CUST-017,2026-02-05,2026-02-04,18500.00,LIFE,PENDING,250000.00,AGT-03',
    'CLM-018,POL-1018,CUST-018,2026-02-07,2026-02-06,2200.00,AUTO,OPEN,28000.00,AGT-01',
    'CLM-019,POL-1019,,2026-02-09,2026-02-08,4100.00,HOME,PENDING,110000.00,AGT-04',
    'CLM-020,POL-1020,CUST-020,2026-02-11,2026-02-10,67000.00,LIFE,CLOSED,400000.00,AGT-03'
]

dbutils.fs.put(volume_path + '/insurance_claims_raw.csv', '\n'.join(rows) + '\n', overwrite=True)
print('✅ CSV written to', volume_path)
```

![Escribir el CSV de reclamos en el volumen](img/04-escribir-csv-en-volumen.png)

### Tarea 3: Cargar el CSV en la tabla Delta bronze

Aquí se carga el CSV proporcionando un esquema explícito para asegurar que los tipos se validen luego en el pipeline.

```python
from pyspark.sql.types import StructType, StructField, StringType, DoubleType

schema = StructType([
    StructField('claim_id',        StringType(), True),
    StructField('policy_id',       StringType(), True),
    StructField('customer_id',     StringType(), True),
    StructField('claim_date',      StringType(), True),   # intentionally STRING
    StructField('incident_date',   StringType(), True),
    StructField('claim_amount',    StringType(), True),   # intentionally STRING
    StructField('claim_type',      StringType(), True),
    StructField('status',          StringType(), True),
    StructField('coverage_amount', DoubleType(), True),
    StructField('agent_code',      StringType(), True),
])

volume_path = '/Volumes/insurance_lab/bronze/raw_files'

df = (
    spark.read
    .option('header', 'true')
    .option('nullValue', '')
    .schema(schema)
    .csv(volume_path + '/insurance_claims_raw.csv')
)

(
    df.write
    .format('delta')
    .mode('overwrite')
    .saveAsTable('insurance_lab.bronze.claims_raw')
)

print('✅ Table insurance_lab.bronze.claims_raw created')
print(f'   Total rows loaded: {df.count()}')
```

Una vez que el notebook finalice, verifica los objetos en el Catalog Explorer antes de continuar.

![Cargar los reclamos en la tabla Delta bronze](img/05-cargar-tabla-delta-bronze.png)

## Ejercicio 2: Explorar problemas de calidad de datos

Antes de escribir cualquier código del pipeline, explora los datos en bruto para comprender los problemas de calidad que necesitas solucionar.

### Tarea 2.1: Consultar la tabla de reclamos en bruto

Abre un nuevo editor de consultas SQL (o una celda de un notebook) y ejecuta:

```sql
SELECT *
FROM insurance_lab.bronze.claims_raw
ORDER BY claim_id NULLS LAST;

```

![Consultar los registros con problemas de calidad](img/06-explorar-calidad-datos-bronze.png)

Revisa los resultados y encuentra al menos una fila para cada uno de los siguientes problemas (estas filas defectuosas provienen de la inserción realizada en el Ejercicio 1):

| Problema | Columna(s) a revisar | 
| ----- | ----- | 
| **Falta el identificador principal** | `claim_id` o `customer_id` es `NULL` | 
| **Fecha no analizable** | `claim_date` contiene una cadena que no es fecha | 
| **Monto no analizable** | `claim_amount` contiene `N/A` o está vacío | 
| **Monto negativo** | `claim_amount` es un número negativo | 
| **Estado inválido** | `status` no es `OPEN`, `PENDING` o `CLOSED` | 

### Tarea 2.2: Inspeccionar el esquema

Ejecuta lo siguiente para confirmar que `claim_date` y `claim_amount` están almacenados como `STRING`:

```sql
DESCRIBE TABLE insurance_lab.bronze.claims_raw;

```

![Verificar el esquema de la tabla bronze](img/07-esquema-tabla-bronze.png)

> **Nota:** Estas columnas son intencionalmente cadenas (strings) en la capa bronze. Los ejercicios del pipeline impondrán los tipos correctos durante la ingesta hacia la capa silver.

## Ejercicio 3: Validación de nulabilidad y estado

### Tarea 3.0: Crear el pipeline ETL e importar el archivo del pipeline

**Importar el archivo del pipeline:**

1. En el espacio de trabajo de Databricks, haz clic en **Workspace** en la barra lateral izquierda.

2. Navega a la carpeta donde guardaste el notebook del laboratorio.

3. Haz clic en el menú **⋮ (kebab)** o haz clic derecho en la carpeta, y luego selecciona **Import**.

4. Elige **URL**, ingresa la siguiente URL y haz clic en **Import**:
   `https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/09-implement-manage-data-quality-constraints.py`

5. El archivo aparecerá en tu espacio de trabajo como un archivo fuente de Python; anota su ruta para el siguiente paso.

**Crear el pipeline:**

1. En la barra lateral izquierda del espacio de trabajo de Databricks, haz clic en **Jobs & Pipelines**.

2. Haz clic en **Create ETL pipeline (Python)**.

3. Haz clic en el ícono de engranaje (⚙️) para abrir el cuadro de diálogo de configuración del pipeline, luego configúralo con los siguientes ajustes:

| Configuración | Valor | 
| ----- | ----- | 
| **Pipeline name** | ClearCover Claims Quality Pipeline | 
| **Pipeline mode** | Triggered | 
| **Target catalog** | `insurance_lab`, schema `silver` | 
| **Compute** | Serverless | 

4. En el editor del pipeline, ubica el panel izquierdo (navegador de activos). Abre su menú y selecciona **Import**, luego navega hasta tu archivo importado `09-implement-manage-data-quality-constraints.py` para agregarlo como el código fuente del pipeline.

Abre el archivo importado del pipeline y mantenlo abierto durante los ejercicios 3–5. Ahora lo editarás para agregar las restricciones de calidad de datos.

### Tarea 3.1: Agregar expectativas de nulabilidad y estado a `claims_validated()`

Abre `09-implement-manage-data-quality-constraints.py` y agrega las siguientes expectativas a la función `claims_validated()`. Coloca todos los decoradores entre `@dp.table(...)` y `def claims_validated():`.

| Nombre de la expectativa | Condición | Acción | 
| ----- | ----- | ----- | 
| `valid_claim_id` | `claim_id IS NOT NULL` | Descartar (`@dp.expect_or_drop`) | 
| `valid_customer_id` | `customer_id IS NOT NULL` | Descartar (`@dp.expect_or_drop`) | 
| `valid_status` | `status IN ('OPEN', 'PENDING', 'CLOSED')` | Advertir (mantener) (`@dp.expect`) | 
| `valid_coverage` | `coverage_amount > 0` | Fallar el pipeline (`@dp.expect_or_fail`) | 

> **🤖 Pregúntale a Genie Code:** "Muéstrame cómo usar los decoradores expect_or_drop, expect y expect_or_fail en una función de Python de Lakeflow Spark Declarative Pipelines"

![Agregar validaciones de nulabilidad y estado](img/08-validacion-nulabilidad-y-estado.png)

## Ejercicio 4: Comprobaciones de tipos de datos

Las columnas `claim_date` y `claim_amount` llegan como cadenas de texto. Cuando `col().cast()` no puede analizar un valor, devuelve `NULL` en lugar de generar un error. Puedes aprovechar este comportamiento para identificar y descartar registros no válidos.

### Tarea 4.1: Aplicar `col().cast()` dentro de `claims_validated()`

Dentro del cuerpo de la función `claims_validated()`, antes de la declaración `return`, agrega dos llamadas `withColumn`:

1. Convierte `claim_date` de `STRING` a `DATE` usando `col('claim_date').cast('date')`

2. Convierte `claim_amount` de `STRING` a `DECIMAL(12,2)` usando `col('claim_amount').cast('decimal(12,2)')`

> **🤖 Pregúntale a Genie Code:** "En PySpark, usa withColumn y col().cast() para convertir una columna de un dataframe de streaming de tipo STRING a DATE, y otra columna de STRING a DECIMAL(12,2). Muéstrame la sintaxis completa de withColumn."

### Tarea 4.2: Descartar registros con fechas no analizables

Agrega un decorador `@dp.expect_or_drop` para descartar las filas donde `claim_date` aún es NULL:

```python
# nombre de la expectativa: valid_claim_date
# condición:                claim_date IS NOT NULL

```

### Tarea 4.3: Descartar registros con montos no analizables o faltantes

De manera similar, descarta las filas donde `claim_amount` no pudo ser convertido (casteado):

```python
# nombre de la expectativa: valid_claim_amount
# condición:                claim_amount IS NOT NULL

```

### Tarea 4.4: Descartar registros con montos de reclamos negativos

Un monto de reclamo negativo es inválido en cualquier contexto de seguros. Descarta estas filas:

```python
# nombre de la expectativa: non_negative_amount
# condición:                claim_amount >= 0

```

![Aplicar las comprobaciones de tipos de datos](img/09-comprobaciones-tipos-de-datos.png)

> 💡 **Pista:** Coloca todos los decoradores de expectativas entre `@dp.table(…)` y `def claims_validated():`. Su orden no afecta el resultado: todas las expectativas se evalúan en cada fila.

## Ejercicio 5: Manejar la desviación de esquemas (Schema Drift) con datos rescatados

ClearCover recibe archivos de reclamos de varios corredores asociados. Ocasionalmente, un corredor agrega columnas adicionales, como `broker_reference` o `fraud_score`, sin previo aviso. En lugar de hacer colapsar el pipeline cuando esto ocurre, deseas capturar los datos inesperados en una columna separada para su investigación.

### Tarea 5.1: Implementar Auto Loader con el modo de evolución de esquema "rescue"

Completa la función `claims_rescued()` en `09-implement-manage-data-quality-constraints.py`.
Usa `spark.readStream` con Auto Loader (formato `cloudFiles`) para leer archivos CSV desde:

```text
/Volumes/insurance_lab/bronze/raw_files/

```

Configúralo con las siguientes opciones:

| Opción | Valor | 
| ----- | ----- | 
| `cloudFiles.format` | `csv` | 
| `header` | `true` | 
| `cloudFiles.schemaLocation` | `/Volumes/insurance_lab/bronze/raw_files/_schema` | 
| `cloudFiles.schemaEvolutionMode` | `rescue` | 
| `rescuedDataColumn` | `_rescued_data` | 
| `cloudFiles.inferColumnTypes` | `true` | 

Elimina la declaración `pass` y devuelve el `readStream` configurado.

> **🤖 Pregúntale a Genie Code:** "Escribe un bloque completo de readStream de Auto Loader en PySpark usando el formato cloudFiles CSV con schemaEvolutionMode en rescue y una columna \_rescued_data. Explica qué hace cada opción."

> 💡 **Pista:** Cuando el archivo de origen coincide con el esquema esperado, `_rescued_data` será `NULL` para cada fila. Si un archivo futuro agrega nuevas columnas (como `fraud_score`), sus valores se capturan como JSON en `_rescued_data` en lugar de romper el pipeline.

![Configurar el rescate de columnas en el Auto Loader](img/10-manejo-schema-drift-rescued-data.png)

## Ejercicio 6: Ejecutar y monitorear el pipeline

Con el código del pipeline completo, ejecuta el pipeline que creaste en el Ejercicio 3.

### Tarea 6.1: Guardar el archivo del pipeline

Asegúrate de haber guardado todos los cambios realizados en `09-implement-manage-data-quality-constraints.py` en el editor del espacio de trabajo antes de continuar.

### Tarea 6.2: Ejecutar el pipeline

Haz clic en **Start** para iniciar una ejecución completa del pipeline. Espera a que termine.
Observa el DAG del pipeline en la vista de gráfico. Deberías ver tres nodos de conjuntos de datos:

* `silver.claims_validated`

* `silver.claims_rescued`

* `gold.claims_summary`

### Tarea 6.3: Monitorear métricas de calidad de datos

1. En el gráfico del pipeline, haz clic en el nodo del conjunto de datos `claims_validated`.

2. En el panel derecho, abre la pestaña **Data quality**.

3. Revisa los resultados de las expectativas y responde a lo siguiente:

   * ¿Qué expectativas descartaron registros y cuántos?

   * ¿Qué expectativa emitió advertencias (mantuvo registros pero registró violaciones)?

   * ¿Se desencadenó un fallo por `valid_coverage`? Si es así, esto indica una fila en el origen con `coverage_amount <= 0`; investiga qué fila lo causó.

> 💡 **Pista:** Si `valid_coverage` hace fallar el pipeline, examina `insurance_lab.bronze.claims_raw` buscando filas donde `coverage_amount` sea cero o NULL. El mensaje de error en el registro de eventos del pipeline también mostrará el registro que causó la infracción.

### Tarea 6.4: Consultar las tablas de salida

Ejecuta las siguientes consultas para verificar la salida del pipeline:

```sql
-- ¿Cuántos reclamos pasaron todas las validaciones?
SELECT COUNT(*) AS valid_claim_count
FROM insurance_lab.silver.claims_validated;

-- ¿Qué tipos y estados aparecen en la capa silver validada?
SELECT claim_type, status, COUNT(*) AS count
FROM insurance_lab.silver.claims_validated
GROUP BY claim_type, status
ORDER BY claim_type, status;

-- Revisar el resumen gold
SELECT *
FROM insurance_lab.gold.claims_summary
ORDER BY claim_type, status;

-- ¿Auto Loader capturó algún dato rescatado?
SELECT claim_id, _rescued_data
FROM insurance_lab.silver.claims_rescued
WHERE _rescued_data IS NOT NULL;

```

![Ejecutar y monitorear el pipeline](img/11-ejecucion-y-monitoreo-pipeline.png)

## Limpieza (Opcional)

Para eliminar todos los recursos del laboratorio cuando hayas terminado:

```sql
DROP CATALOG IF EXISTS insurance_lab CASCADE;

```
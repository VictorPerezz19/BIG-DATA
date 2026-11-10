# Informe de Ejecución Técnica: Lab 08 - Cleanse, Transform, and Load Data into Unity Catalog

---

## Exercise 1: Set up the Pristine Properties Platform

### Task 1 — Create the Unity Catalog structure & Populate Volume

#### 1. Preparación de Jerarquía (Python + SQL)
Adaptación para usar el catálogo activo asignado si no se tienen permisos de administración sobre el metastore:

```python
# Verificación de catálogo de trabajo
current_cat = spark.catalog.currentCatalog()
print(f"Catálogo de trabajo: {current_cat}")
```

```sql
%sql
CREATE SCHEMA IF NOT EXISTS lab06.bronze
  COMMENT 'Raw ingested data — as received from agent offices';

CREATE SCHEMA IF NOT EXISTS lab06.silver
  COMMENT 'Cleansed and transformed data — ready for analytics';

CREATE VOLUME IF NOT EXISTS lab06.bronze.raw_files
  COMMENT 'Landing zone for raw CSV files from agent systems';
```

#### 2. Escritura de archivos CSV de muestra en el volumen
Escritura de `property_listings.csv`, `real_estate_agents.csv`, `property_sales.csv` y `market_stats_wide.csv` en `/Volumes/lab06/bronze/raw_files`.

#### 3. Carga de datos en tablas Delta Bronze
Carga automática mediante PySpark en:
* `lab06.bronze.listings`
* `lab06.bronze.agents`
* `lab06.bronze.sales`
* `lab06.bronze.market_stats`

> 📸 **Captura 1.1: Carga y Creación de Tablas Bronze**
> * **Cuándo hacer la captura:** Tras ejecutar la celda que lee los 4 CSV del volumen y los persiste como tablas Delta con el mensaje `All tables loaded successfully.`
> * ![Carga y creación de tablas Bronze](img/carga-tablas-bronze.png)
> 
> *Salida esperada:* Mensaje de confirmación y tablas registradas en el catálogo.

---

## Exercise 2: Profile the Listings Data

### Task 1: Compute table statistics (SQL)

#### Task 1a: Cálculo de estadísticas
```sql
%sql
ANALYZE TABLE lab06.bronze.listings COMPUTE STATISTICS FOR ALL COLUMNS;
```

#### Task 1b: Inspección de estadísticas recopiladas
```sql
%sql
DESCRIBE TABLE EXTENDED lab06.bronze.listings;
```

> 📸 **Captura 2.1: Estadísticas de Tabla (ANALYZE & DESCRIBE EXTENDED)**
> * **Cuándo hacer la captura:** Con la salida de `DESCRIBE TABLE EXTENDED` mostrando metadatos detallados y estadísticas de columnas recopiladas.
> * ![Estadísticas de tabla](img/estadisticas-tabla.png)

### Task 2: Generate summary statistics using PySpark

```python
# Cargar listings y generar estadísticas descriptivas
df_listings = spark.table("lab06.bronze.listings")
display(df_listings.describe())
```

> 📸 **Captura 2.2: Resumen Estadístico con df.describe()**
> * **Cuándo hacer la captura:** Al mostrarse la tabla interactiva de métricas (count, mean, stddev, min, max) para las columnas de `listings`.
> * ![Resumen estadístico de listings](img/resumen-estadistico-listings.png)

---

## Exercise 3: Choosing the Right Data Types

### Task 1: DECIMAL vs DOUBLE for property prices

#### Comparación de precisión flotante vs decimal (Provisto):
```sql
%sql
SELECT
  CAST(0.1 AS DOUBLE) + CAST(0.2 AS DOUBLE) as sum_double,
  CAST(0.1 AS DOUBLE) + CAST(0.2 AS DOUBLE) = CAST(0.3 AS DOUBLE) AS double_exact,
  CAST(0.1 AS DECIMAL(2,1)) + CAST(0.2 AS DECIMAL(2,1)) as sum_decimal,
  CAST(0.1 AS DECIMAL(2,1)) + CAST(0.2 AS DECIMAL(2,1)) = CAST(0.3 AS DECIMAL(2,1)) AS decimal_exact;
```

#### Creación de tabla silver tipada (`listings_typed`):
```sql
%sql
CREATE OR REPLACE TABLE lab06.silver.listings_typed AS
SELECT
  CAST(listing_id AS INT) AS listing_id,
  CAST(property_id AS STRING) AS property_id,
  CAST(agent_id AS INT) AS agent_id,
  CAST(city AS STRING) AS city,
  CAST(property_type AS STRING) AS property_type,
  CAST(bedrooms AS INT) AS bedrooms,
  CAST(bathrooms AS DECIMAL(3,1)) AS bathrooms,
  CAST(list_price AS DECIMAL(12,2)) AS list_price,
  CAST(sqm AS INT) AS sqm,
  CAST(listing_date AS DATE) AS listing_date,
  CAST(last_updated AS TIMESTAMP) AS last_updated,
  CAST(status AS STRING) AS status
FROM lab06.bronze.listings;
```

> 📸 **Captura 3.1: Creación de listings_typed con list_price DECIMAL(12,2)**
> * **Cuándo hacer la captura:** Tras ejecutar el CTAS con las conversiones explícitas de tipos de datos.
> * ![Creación de listings typed](img/creacion-listings-typed.png)

### Task 2: TIMESTAMP vs TIMESTAMP_NTZ for viewing appointments

Prueba con vista temporal `viewing_appointments` evaluando el impacto del cambio de zona horaria (`America/New_York` vs `UTC`).

> 📸 **Captura 3.2: Comparación TIMESTAMP vs TIMESTAMP_NTZ**
> * **Cuándo hacer la captura:** Al mostrar la consulta con la zona horaria en Nueva York donde `viewing_time_ts` sufre desfase horario mientras `viewing_time_ntz` permanece invariable.
> * ![Comparación de timestamps](img/comparacion-timestamp.png)

### Task 3: Complex types — ARRAY, MAP, and STRUCT

#### Task 3a: Creación de vista con tipos complejos
```sql
%sql
CREATE OR REPLACE TEMP VIEW listings_enriched AS
SELECT * FROM VALUES
  ('PROP-001', ARRAY('Parking', 'Balcony', 'Storage'), MAP('energy_label', 'A', 'heating', 'central'), NAMED_STRUCT('street', 'Keizersgracht 100', 'city', 'Amsterdam', 'postal_code', '1015 CJ')),
  ('PROP-002', ARRAY('Garden', 'Garage'), MAP('energy_label', 'B', 'heating', 'gas'), NAMED_STRUCT('street', 'Coolsingel 45', 'city', 'Rotterdam', 'postal_code', '3012 AA')),
  ('PROP-004', ARRAY('Pool', 'Sauna', 'Garden', 'Garage'), MAP('energy_label', 'A+', 'heating', 'heat_pump'), NAMED_STRUCT('street', 'Maliebaan 12', 'city', 'Utrecht', 'postal_code', '3581 CA'))
AS t(property_id, amenities, features, address);
```

#### Task 3b: Acceso a elementos anidados
```sql
%sql
SELECT
  property_id,
  amenities[0] AS first_amenity,
  features['energy_label'] AS energy_label,
  address.city AS property_city
FROM listings_enriched;
```

> 📸 **Captura 3.3: Acceso a Tipos Complejos (Array, Map, Struct)**
> * **Cuándo hacer la captura:** Con el resultado de la consulta extrayendo elementos posicionales, claves de mapa y campos de la estructura.
> * ![Acceso a tipos complejos](img/acceso-tipos-complejos.png)

---

## Exercise 4: Handling Duplicates and Missing Values

### Task 1: Identify duplicate property listings (SQL)

```sql
%sql
SELECT 
  property_id, 
  COUNT(*) AS occurrences
FROM lab06.bronze.listings
GROUP BY property_id
HAVING COUNT(*) > 1;
```

> 📸 **Captura 4.1: Detección de Duplicados con GROUP BY / HAVING**
> * **Cuándo hacer la captura:** Mostrando los `property_id` duplicados (ej. `PROP-001`, `PROP-002`, `PROP-003`).
> * ![Detección de duplicados](img/deteccion-duplicados.png)

### Task 2: Keep the most recently updated listing per property (SQL)

```sql
%sql
SELECT *
FROM lab06.bronze.listings
QUALIFY ROW_NUMBER() OVER (PARTITION BY property_id ORDER BY last_updated DESC) = 1
ORDER BY property_id;
```

> 📸 **Captura 4.2: Deduplicación con ROW_NUMBER() y QUALIFY**
> * **Cuándo hacer la captura:** Al mostrar la consulta deduplicada conservando únicamente la versión más reciente según `last_updated`.
> * ![Deduplicación con ROW_NUMBER](img/deduplicacion-row-number.png)

### Task 3: Deduplicate using PySpark

```python
df_raw = spark.table("lab06.bronze.listings")
count_before = df_raw.count()

df_dedup = (
    df_raw
    .orderBy("last_updated", ascending=False)
    .dropDuplicates(["property_id"])
)

count_after = df_dedup.count()
print(f"Filas antes: {count_before} | Filas después de deduplicar: {count_after}")
display(df_dedup)
```

> 📸 **Captura 4.3: Deduplicación en PySpark (dropDuplicates)**
> * **Cuándo hacer la captura:** Con la salida que muestra el conteo inicial (33 filas), el final (30 filas únicas) y el DataFrame limpio.
> * ![Deduplicación en PySpark](img/deduplicacion-pyspark.png)

### Task 4: Handle null and missing values (PySpark)

```python
raw_count = df_dedup.count()

# 1. Eliminar filas donde list_price es null
df_cleaned = df_dedup.dropna(subset=["list_price"])

# 2. Imputar valores por defecto
df_cleaned = df_cleaned.fillna({
    "bedrooms": 0,
    "bathrooms": 1.0,
    "status": "Unknown"
})

cleaned_count = df_cleaned.count()
print(f"Filas deduplicadas: {raw_count} | Filas tras dropna/fillna: {cleaned_count}")
display(df_cleaned)
```

> 📸 **Captura 4.4: Limpieza e Imputación de Nulos (dropna y fillna)**
> * **Cuándo hacer la captura:** Mostrando el conteo final (28 filas válidas) y la tabla con los nulos de dormitorios, baños y estado corregidos.
> * ![Limpieza e imputación de nulos](img/limpieza-imputacion-nulos.png)

---

## Exercise 5: Joining Listings with Agents and Sales Data

### Task 1: Inner join listings with agents (PySpark)

```python
df_agents = spark.table("lab06.bronze.agents")

df_inner = (
    df_cleaned.alias("l")
    .join(df_agents.alias("a"), "agent_id", "inner")
    .select(
        "l.listing_id",
        "l.property_id",
        "l.city",
        "l.list_price",
        "a.agent_name",
        "a.agency"
    )
)

display(df_inner)
```

> 📸 **Captura 5.1: Inner Join Listings - Agents**
> * **Cuándo hacer la captura:** Con el resultado del join que asocia cada inmueble a los datos de su agente inmobiliario.
> * ![Inner join de listings y agents](img/inner-join-listings-agents.png)

### Task 2: Find agents with no listings (PySpark)

```python
df_no_listings = (
    df_agents.alias("a")
    .join(df_cleaned.alias("l"), "agent_id", "left")
    .filter("l.listing_id IS NULL")
    .select(
        "a.agent_id",
        "a.agent_name",
        "a.agency"
    )
)

display(df_no_listings)
```

> 📸 **Captura 5.2: Left Join para Agentes Sin Inmuebles Asignados**
> * **Cuándo hacer la captura:** Mostrando el agente o agentes que no registran propiedades (ej. Robert Mulder).
> * ![Agentes sin inmuebles](img/agentes-sin-inmuebles.png)

### Task 3: Find unsold listings (PySpark)

```python
df_sales = spark.table("lab06.bronze.sales")

df_unsold = (
    df_cleaned.alias("l")
    .join(df_sales.alias("s"), "property_id", "left")
    .filter("s.sale_id IS NULL")
    .select(
        "l.listing_id",
        "l.property_id",
        "l.city",
        "l.property_type",
        "l.list_price",
        "l.listing_date"
    )
)

display(df_unsold)
```

> 📸 **Captura 5.3: Inmuebles No Vendidos (Anti-join pattern)**
> * **Cuándo hacer la captura:** Mostrando los inmuebles activos que no figuran en el registro histórico de ventas.
> * ![Inmuebles no vendidos](img/inmuebles-no-vendidos.png)

---

## Exercise 6: Pivot and Unpivot Market Statistics

### Task 1: Pivot listing counts by property type (SQL)

```sql
%sql
SELECT * FROM (
  SELECT city, property_type
  FROM lab06.bronze.listings
  WHERE status = 'Active'
)
PIVOT (
  COUNT(*)
  FOR property_type IN ('Apartment', 'House', 'Studio', 'Villa')
)
ORDER BY city;
```

> 📸 **Captura 6.1: Operación PIVOT de Inmuebles Activos por Tipo**
> * **Cuándo hacer la captura:** Con la matriz pivotada mostrando ciudades en filas y los recuentos por tipo de propiedad en columnas.
> * ![Pivot de inmuebles activos](img/pivot-inmuebles-activos.png)

### Task 2: Unpivot monthly market statistics (SQL)

```sql
%sql
SELECT 
  city, 
  month, 
  avg_price
FROM lab06.bronze.market_stats
UNPIVOT (
  avg_price FOR month IN (
    Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep, Oct, Nov, Dec
  )
)
ORDER BY city, month;
```

> 📸 **Captura 6.2: Operación UNPIVOT de Formato Ancho a Formato Largo**
> * **Cuándo hacer la captura:** Mostrando la transformación de las 12 columnas mensuales a filas estructuradas (`city`, `month`, `avg_price`).
> * ![Unpivot de estadísticas de mercado](img/unpivot-estadisticas-mercado.png)

---

## Clean Up (Opcional / Cierre de Entorno)

> 💡 **Nota de entrega:** Las celdas de borrado de recursos se omiten en Databricks para mantener las evidencias registradas en Unity Catalog. La limpieza completa de costos se ejecuta eliminando el Resource Group correspondiente directamente en el portal de Microsoft Azure tras finalizar la práctica.
# Informe de Ejecución Técnica: Lab 06 - Data Modeling with Azure Databricks

---

## Ejercicio 1: Crear el Modelo de Datos de Northbank Financial

### Task 1.1 — Crear el Catálogo y Esquema

**Código a ejecutar en celda Python:**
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
    CREATE CATALOG IF NOT EXISTS banking_lab
    MANAGED LOCATION '{storage_root}'
    COMMENT 'Northbank Financial lakehouse platform for customer analytics and regulatory reporting'
""")
```

**Código a ejecutar en celda SQL:**
```sql
CREATE SCHEMA IF NOT EXISTS banking_lab.silver
  COMMENT 'Cleansed and enriched banking data — customer dimensions and transaction facts';
```

> 📸 **Captura 1.1: Creación de Catálogo y Esquema Silver**
> * **Cuándo hacer la captura:** Tras ejecutar ambas celdas con éxito (mostrando el print del `Storage root` y el OK del esquema).
> * ![Creación de catálogo y esquema Silver](img/01-creacion-catalogo-esquema-silver.png)
> 
> *Notas / Resultado observado:*

---

### Task 1.2 — Crear la tabla `dim_customer` (SCD Tipo 2 + Liquid Clustering + CDF)

**Código SQL a colocar en el `-- TODO`:**
```sql
CREATE OR REPLACE TABLE banking_lab.silver.dim_customer (
    customer_sk BIGINT GENERATED ALWAYS AS IDENTITY,
    customer_id STRING NOT NULL,
    full_name STRING,
    email STRING,
    city STRING,
    segment STRING,
    account_type STRING,
    valid_from TIMESTAMP NOT NULL,
    valid_to TIMESTAMP NOT NULL,
    is_current BOOLEAN
)
USING DELTA
CLUSTER BY (customer_id)
TBLPROPERTIES (delta.enableChangeDataFeed = true);
```

> 📸 **Captura 1.2: Creación de dim_customer**
> * **Cuándo hacer la captura:** Tras ejecutar la celda SQL de creación de la tabla `dim_customer`.
> * ![Creación de la tabla dim_customer](img/02-creacion-dim-customer.png)
> 
> *Notas / Resultado observado:*

---

### Task 1.3 — Crear la tabla `fact_transactions` (Liquid Clustering + CDF)

**Código SQL a colocar en el `-- TODO`:**
```sql
CREATE OR REPLACE TABLE banking_lab.silver.fact_transactions (
    transaction_id STRING NOT NULL,
    account_id STRING,
    customer_id STRING,
    transaction_type STRING,
    amount DECIMAL(15,2),
    currency STRING DEFAULT 'GBP',
    transaction_date DATE,
    description STRING
)
USING DELTA
CLUSTER BY (customer_id, transaction_date)
TBLPROPERTIES (delta.enableChangeDataFeed = true);
```

> 📸 **Captura 1.3: Creación de fact_transactions**
> * **Cuándo hacer la captura:** Tras ejecutar la celda SQL de creación de la tabla `fact_transactions`.
> * ![Creación de la tabla fact_transactions](img/03-creacion-fact-transactions.png)
> 
> *Notas / Resultado observado:*

---

### Tarea de UI: Verificación en Catalog Explorer (Managed Tables vs External)

1. Abre el menú lateral izquierdo > **Catalog**.
2. Navega a `banking_lab` > `silver` > `dim_customer`.
3. Revisa en la pestaña **Details** el *Storage location* (gestionado por Unity Catalog).
4. Abre `fact_transactions` > pestaña **Details** y localiza **Clustering information**.

> 📸 **Captura 1.4: Catalog Explorer - Details de dim_customer (Storage Location)**
> * **Cuándo hacer la captura:** En Catalog Explorer, pestaña *Details* de `dim_customer`.
> * ![Catalog Explorer: ubicación de dim_customer](img/04-catalog-explorer-dim-customer-storage.png)
> 

> 📸 **Captura 1.5: Catalog Explorer - Details de fact_transactions (Liquid Clustering)**
> * **Cuándo hacer la captura:** En Catalog Explorer, pestaña *Details* de `fact_transactions` mostrando `customer_id, transaction_date` en clustering.
> * ![Catalog Explorer: clustering de fact_transactions](img/05-catalog-explorer-fact-transactions-clustering.png)
> 

---

## Ejercicio 2: Implementar SCD Tipo 2 para la Dimensión Cliente

### Task 2.1 — Cargar registros iniciales de clientes

**Código a agregar debajo del `# TODO` en la celda PySpark:**
```python
df_initial.write.mode("append").saveAsTable("banking_lab.silver.dim_customer")
```

**Verificación SQL:**
```sql
SELECT customer_sk, customer_id, full_name, city, segment, is_current
FROM banking_lab.silver.dim_customer
ORDER BY customer_sk;
```

> 📸 **Captura 2.1: Verificación de los 8 registros iniciales en dim_customer**
> * **Cuándo hacer la captura:** Tras ejecutar la celda del `SELECT` mostrando las 8 filas iniciales con `is_current = true`.
> * ![Verificación de registros iniciales, primera vista](img/06-verificacion-registros-iniciales-1.png)
> * ![Verificación de registros iniciales, segunda vista](img/06-verificacion-registros-iniciales-2.png)
> 
> *Filas confirmadas:* 8 registros cargados.

---

### Task 2.2 — Cargar datos de staging con cambios de clientes

*Ejecuta la celda provista en el notebook que crea la vista temporal `staging_customers` con los cambios de C-1001, C-1003, C-1006 y el nuevo cliente C-1009.*

> 📸 **Captura 2.2: Staging data cargada (staging_customers)**
> * **Cuándo hacer la captura:** Al ejecutarse el `display(df_staging)`.
> * ![Carga de datos staging](img/07-carga-staging-customers.png)
> 

---

### Task 2.3 (Paso 1) — Aplicar SCD Tipo 2: Cerrar registros modificados

**Código SQL a colocar en el `-- TODO`:**
```sql
MERGE INTO banking_lab.silver.dim_customer AS target
USING staging_customers AS source
ON target.customer_id = source.customer_id 
   AND target.is_current = true
WHEN MATCHED AND (
    target.city <> source.city OR
    target.segment <> source.segment OR
    target.email <> source.email OR
    target.account_type <> source.account_type
)
THEN UPDATE SET
    target.valid_to = current_timestamp(),
    target.is_current = false;
```

> 📸 **Captura 2.3: MERGE Step 1 - Cierre de registros actuales**
> * **Cuándo hacer la captura:** Tras ejecutar la sentencia `MERGE` (se deben ver las métricas de filas actualizadas).
> * ![SCD tipo 2: cierre de registros actuales](img/08-scd-cierre-registros.png)
> 
> *Métricas observadas:* 3 filas actualizadas (C-1001, C-1003, C-1006).

---

### Task 2.3 (Paso 2) — Aplicar SCD Tipo 2: Insertar nuevas versiones y nuevos clientes

**Código SQL a colocar en el `-- TODO`:**
```sql
INSERT INTO banking_lab.silver.dim_customer (
    customer_id, full_name, email, city, segment, account_type, valid_from, valid_to, is_current
)
SELECT 
    s.customer_id,
    s.full_name,
    s.email,
    s.city,
    s.segment,
    s.account_type,
    current_timestamp() AS valid_from,
    TIMESTAMP '9999-12-31 00:00:00' AS valid_to,
    true AS is_current
FROM staging_customers s
WHERE NOT EXISTS (
    SELECT 1 
    FROM banking_lab.silver.dim_customer d 
    WHERE d.customer_id = s.customer_id AND d.is_current = true
);
```

> 📸 **Captura 2.4: INSERT Step 2 - Nuevas versiones y nuevo cliente**
> * **Cuándo hacer la captura:** Tras ejecutar la celda `INSERT INTO` (muestra filas insertadas).
> * ![SCD tipo 2: inserción de nuevas versiones](img/09-scd-insercion-nuevas-versiones.png)
> 
> *Filas insertadas:* 4 registros (3 versiones nuevas + 1 cliente nuevo C-1009).

---

### Task 2.4 — Consultar el historial completo de versiones de un cliente

**Código SQL a colocar en el `-- TODO`:**
```sql
SELECT customer_sk, customer_id, full_name, city, segment, valid_from, valid_to, is_current
FROM banking_lab.silver.dim_customer
WHERE customer_id = 'C-1001'
ORDER BY valid_from ASC;
```

> 📸 **Captura 2.5: Historial de versiones del cliente C-1001**
> * **Cuándo hacer la captura:** Al ver las dos filas de Emma Hartley: la versión expirada (London/Retail) y la versión actual (Oxford/Premium).
> * ![Historial de versiones de C-1001](img/10-historial-versiones-c1001.png)
> 
> *Resultado observado:*

---

### Task 2.5 — Consulta de cliente en un punto en el tiempo (Point-in-Time)

**Código SQL a colocar en el `-- TODO`:**
```sql
SELECT customer_id, full_name, city, segment, account_type, valid_from, valid_to
FROM banking_lab.silver.dim_customer
WHERE valid_from <= '2020-06-15 00:00:00' 
  AND valid_to > '2020-06-15 00:00:00'
ORDER BY customer_id;
```

> 📸 **Captura 2.6: Consulta Point-in-Time al 2020-06-15**
> * **Cuándo hacer la captura:** Con el resultado de las 8 filas exactas en su estado original pre-modificaciones.
> * ![Consulta point-in-time](img/11-consulta-point-in-time.png)
> 
> *Resultado observado:*

---

## Ejercicio 3: Change Data Feed & Auditoría FCA

### Task 3.1 — Cargar transacciones iniciales

*Ejecuta la celda del notebook que contiene el `INSERT INTO banking_lab.silver.fact_transactions VALUES ...` (10 transacciones TXN-001 a TXN-010).*

> 📸 **Captura 3.1: Inserción inicial en fact_transactions**
> * **Cuándo hacer la captura:** Tras completarse la inserción de las 10 filas.
> * ![Inserción inicial de transacciones](img/12-insercion-transacciones-iniciales.png)
> 

---

### Task 3.2 — Simular correcciones de transacciones

*Ejecuta la celda de actualización provista en el notebook que modifica los montos de `TXN-003` (a £275.50) y `TXN-007` (a £1450.00).*

> 📸 **Captura 3.2: Ejecución de correcciones UPDATE**
> * **Cuándo hacer la captura:** Tras ejecutar los dos comandos `UPDATE`.
> * ![Corrección de transacciones](img/13-correccion-transacciones.png)
> 

---

### Task 3.3 — Consultar Change Data Feed para construir la pista de auditoría

**Código SQL a colocar en el `-- TODO`:**
```sql
SELECT 
    transaction_id, 
    amount, 
    description, 
    _change_type, 
    _commit_version, 
    _commit_timestamp
FROM table_changes('banking_lab.silver.fact_transactions', 0)
ORDER BY _commit_timestamp, transaction_id;
```

> 📸 **Captura 3.3: Auditoría completa con table_changes() desde versión 0**
> * **Cuándo hacer la captura:** En la tabla de resultados mostrando eventos `insert`, `update_preimage` y `update_postimage`.
> * ![Auditoría con Change Data Feed](img/14-auditoria-change-data-feed.png)
> 
> *Columnas de control identificadas:* `_change_type`, `_commit_version`, `_commit_timestamp`.

---

### Task 3.4 — Aislar registros corregidos para reporte regulatorio FCA

**Código SQL a colocar en el `-- TODO`:**
```sql
SELECT 
    transaction_id, 
    amount, 
    description, 
    _change_type, 
    _commit_version, 
    _commit_timestamp
FROM table_changes('banking_lab.silver.fact_transactions', 0)
WHERE _change_type = 'update_postimage'
ORDER BY _commit_timestamp, transaction_id;
```

> 📸 **Captura 3.4: Registros corregidos filtrados (update_postimage)**
> * **Cuándo hacer la captura:** Con el resultado mostrando únicamente `TXN-003` (£275.50) y `TXN-007` (£1450.00).
> * ![Filtrado de registros corregidos](img/15-registros-corregidos-fca.png)
> 

---

## Ejercicio 4: Delta Lake Time Travel y Recuperación

### Task 4.1 — Inspeccionar el historial de transacciones

**Código SQL a colocar en el `-- TODO`:**
```sql
DESCRIBE HISTORY banking_lab.silver.fact_transactions;
```

> 📸 **Captura 4.1: Salida de DESCRIBE HISTORY**
> * **Cuándo hacer la captura:** Tras ver la tabla de versiones Delta con las operaciones (`CREATE OR REPLACE TABLE`, `WRITE`, `UPDATE`).
> * ![Historial Delta de transacciones](img/16-historial-delta.png)
> 


---

### Task 4.2 — Consultar montos originales antes de correcciones (Time Travel)

**Código SQL a colocar en el `-- TODO`:**
```sql
SELECT transaction_id, amount, description
FROM banking_lab.silver.fact_transactions VERSION AS OF 1
WHERE transaction_id IN ('TXN-003', 'TXN-007');
```

> 📸 **Captura 4.2: Lectura temporal VERSION AS OF 1**
> * **Cuándo hacer la captura:** Con el resultado que confirma los montos antes del error: `TXN-003` (£250.00) y `TXN-007` (£1500.00).
> * ![Consulta temporal de transacciones](img/17-time-travel-version-1.png)
> 

---

### Task 4.3 — Restaurar la tabla a su estado pre-corrección y verificar

**Código SQL de restauración (primer `-- TODO`):**
```sql
RESTORE TABLE banking_lab.silver.fact_transactions TO VERSION AS OF 1;
```

**Código SQL de verificación (segundo `-- TODO`):**
```sql
SELECT transaction_id, amount, description
FROM banking_lab.silver.fact_transactions
WHERE transaction_id IN ('TXN-003', 'TXN-007');
```

> 📸 **Captura 4.3: Ejecución de RESTORE TABLE**
> * **Cuándo hacer la captura:** Tras ejecutar el comando `RESTORE TABLE` que muestra las métricas de restauración.
> * ![Restauración de fact_transactions](img/18-restauracion-fact-transactions.png)
> 

> 📸 **Captura 4.4: Verificación final de montos restaurados**
> * **Cuándo hacer la captura:** Al consultar `fact_transactions` (sin cláusula version) y ver que `TXN-003` volvió a £250.00 y `TXN-007` a £1500.00.
> * ![Verificación de montos restaurados](img/19-verificacion-montos-restaurados.png)
> 

---
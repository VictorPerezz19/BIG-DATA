# Evidencias de Laboratorio: Lab 05 - Govern Unity Catalog Objects

---

## 🛠️ Paso 0: Importación y Conexión del Notebook

1. Importación del notebook desde la URL oficial del repositorio DP-750.
2. Selección de Serverless Compute en el selector superior.

> 📸 **Captura 0 — Notebook conectado a cómputo:**  
> ![Notebook conectado a cómputo](img/notebook_conectado_computo.png)

---

## 💻 Ejercicio 1: Configurar la Plataforma de Datos AutoSphere

### Setup — Creación del Catálogo y Objetos Base

#### 1.1 Creación del Catálogo en Unity Catalog
Creación del catálogo gobernado `automotive_catalog_victor` para asegurar permisos de propietario en el metastore compartido.

```python
spark.sql("""
    CREATE CATALOG IF NOT EXISTS automotive_catalog_victor
    COMMENT 'Connected vehicle platform catalog for AutoSphere AG — stores registration, telemetry, and service data.'
""")
```

> 📸 **Captura 1.1 — Catálogo creado exitosamente:**  
> ![Catálogo creado exitosamente](img/catalogo_creado.png)

#### 1.2 Creación de Esquema, Tablas e Inserción de Telemetría
Creación del esquema `governance_lab` y aprovisionamiento de las tablas `customer_registrations` y `vehicle_telemetry`.

```sql
%sql
CREATE SCHEMA IF NOT EXISTS automotive_catalog_victor.governance_lab
  COMMENT 'Governance lab schema for hands-on Unity Catalog exercises.';

-- Crear tabla customer_registrations
CREATE TABLE IF NOT EXISTS automotive_catalog_victor.governance_lab.customer_registrations
  COMMENT 'One row per registered AutoSphere customer and their associated vehicle.'
AS SELECT * FROM VALUES
  (1, 'Lukas Bauer',    'lukas.bauer@autosphere.de',   'DE-LB-4821', 'DE', 'VH-001'),
  (2, 'Sophie Martin',  'sophie.martin@autosphere.fr',  'FR-SM-9034', 'FR', 'VH-002'),
  (3, 'James Clarke',   'james.clarke@autosphere.uk',   'UK-JC-1172', 'UK', 'VH-003'),
  (4, 'Yuki Tanaka',    'yuki.tanaka@autosphere.jp',    'JP-YT-5561', 'JP', 'VH-004'),
  (5, 'Maria Santos',   'maria.santos@autosphere.pt',   'PT-MS-8843', 'PT', 'VH-005'),
  (6, 'Carlos Rivera',  'carlos.rivera@autosphere.es',  'ES-CR-3309', 'ES', 'VH-006')
AS t(customer_id, full_name, email, driver_license_no, country, vehicle_id);

-- Crear tabla vehicle_telemetry
CREATE TABLE IF NOT EXISTS automotive_catalog_victor.governance_lab.vehicle_telemetry (
  event_id          BIGINT    COMMENT 'Unique telemetry event identifier',
  vehicle_id        STRING,
  event_time        TIMESTAMP,
  speed_kmh         INT       COMMENT 'Instantaneous vehicle speed in kilometres per hour',
  battery_level_pct INT       COMMENT 'State of charge as a percentage (0–100)',
  latitude          DOUBLE,
  longitude         DOUBLE,
  country           STRING
);

INSERT INTO automotive_catalog_victor.governance_lab.vehicle_telemetry VALUES
  (1, 'VH-001', TIMESTAMP '2026-03-01 08:15:00', 112, 78,  48.8566,   2.3522, 'DE'),
  (2, 'VH-002', TIMESTAMP '2026-03-01 08:16:00', 95,  55,  51.5074,  -0.1278, 'FR'),
  (3, 'VH-003', TIMESTAMP '2026-03-01 08:17:00', 130, 91,  40.4168,  -3.7038, 'UK'),
  (4, 'VH-004', TIMESTAMP '2026-03-01 08:18:00', 88,  34,  35.6762, 139.6503, 'JP'),
  (5, 'VH-005', TIMESTAMP '2026-03-01 08:19:00', 105, 62,  38.7223,  -9.1393, 'PT'),
  (6, 'VH-006', TIMESTAMP '2026-03-01 08:20:00', 77,  47,  41.3851,   2.1734, 'ES');
```

> 📸 **Captura 1.2 — Esquema, tablas y datos insertados (6 filas afectadas):**  
> ![Esquema, tablas y datos insertados](img/esquema_tablas_datos_insertados.png)

---

## 🏷️ Ejercicio 2: Etiquetado de Activos para Gobernanza

### Task 2.1 — Añadir Etiquetas a Nivel de Tabla
Clasificación de dominio y nivel de sensibilidad en la tabla `customer_registrations`.

```sql
%sql
ALTER TABLE automotive_catalog_victor.governance_lab.customer_registrations 
SET TAGS ('domain' = 'customer', 'data_classification' = 'confidential');
```

> 📸 **Captura 2.1 — Etiquetas de tabla configuradas:**  
![Etiquetas de tabla configuradas](img/etiquetas_tabla_configuradas.png)

### Task 2.2 — Añadir Etiquetas PII a Nivel de Columna
Etiquetado de columnas sensibles de información personal (`email` y `driver_license_no`).

```sql
%sql
ALTER TABLE automotive_catalog_victor.governance_lab.customer_registrations 
ALTER COLUMN email SET TAGS ('pii' = 'email');

ALTER TABLE automotive_catalog_victor.governance_lab.customer_registrations 
ALTER COLUMN driver_license_no SET TAGS ('pii' = 'driver_license');
```

> 📸 **Captura 2.2 — Etiquetas de columnas aplicadas:**  
![Etiquetas PII de columnas aplicadas](img/etiquetas_columnas_pii_aplicadas.png)

### Task 2.3 — Verificar las Etiquetas Aplicadas

#### Verificación de etiquetas a nivel de tabla
```sql
%sql
SELECT * 
FROM system.information_schema.table_tags 
WHERE schema_name = 'governance_lab' 
  AND table_name = 'customer_registrations';
```

> 📸 **Captura 2.3a — Tabla de verificación de table_tags:**  
![Verificación de etiquetas de tabla](img/verificacion_table_tags.png)

#### Verificación de etiquetas a nivel de columna
```sql
%sql
SELECT * 
FROM system.information_schema.column_tags 
WHERE schema_name = 'governance_lab' 
  AND table_name = 'customer_registrations';
```

> 📸 **Captura 2.3b — Tabla de verificación de column_tags:**  
![Verificación de etiquetas de columna](img/verificacion_column_tags.png)

---

## ⏳ Ejercicio 3: Configuración de Retención de Datos

### Task 3.1 — Configurar Propiedades de Retención en Delta Lake
Establecimiento de políticas de retención de 14 días para historial y ficheros borrados.

```sql
%sql
ALTER TABLE automotive_catalog_victor.governance_lab.vehicle_telemetry 
SET TBLPROPERTIES (
  'delta.logRetentionDuration' = 'interval 14 days',
  'delta.deletedFileRetentionDuration' = 'interval 14 days'
);
```

> 📸 **Captura 3.1 — Propiedades TBLPROPERTIES aplicadas:**  
![Propiedades de retención Delta](img/propiedades_retencion_delta.png)

### Task 3.2 — Simular Solicitud de Supresión de Datos (GDPR)
Eliminación de registros asociados al vehículo `VH-003` y comprobación de ausencia.

```sql
%sql
DELETE FROM automotive_catalog_victor.governance_lab.vehicle_telemetry 
WHERE vehicle_id = 'VH-003';

SELECT * FROM automotive_catalog_victor.governance_lab.vehicle_telemetry;
```

> 📸 **Captura 3.2 — Registros eliminados y verificación en customers:**  
![Registros eliminados y verificación](img/registros_eliminados_verificacion.png)

### Task 3.3 — Ejecutar Operación VACUUM
Limpieza física y purgado de archivos huérfanos con retención de 168 horas (7 días).

```sql
%sql
VACUUM automotive_catalog_victor.governance_lab.vehicle_telemetry RETAIN 168 HOURS;
```

> 📸 **Captura 3.3 — Ejecución de VACUUM completada:**  
![Ejecución de VACUUM completada](img/vacuum_completado.png)

### Task 3.4 — Habilitar Optimización Predictiva
Configuración en el esquema para la gestión automatizada de mantenimiento.

```sql
%sql
ALTER SCHEMA automotive_catalog_victor.governance_lab ENABLE PREDICTIVE OPTIMIZATION;
```

> 📸 **Captura 3.4 — Optimización predictiva habilitada:** 
>![Optimización predictiva habilitada](img/optimizacion_predictiva.png)

---

## 🔍 Interludio UI: Exploración Visual en Catalog Explorer

### Interludio 1: Gráfico de Linaje (Table Lineage)
1. Navega a `Catalog` > `automotive_catalog_victor` > `governance_lab` > `vehicle_telemetry`.
2. Pestaña **Lineage** > **See Lineage Graph**.

> 📸 **Captura UI 1 — Visualización del grafo de linaje:**  
> ![Visualización del grafo de linaje](img/grafo_linaje.png)

### Interludio 2: Historial de la Tabla (Table History)
1. En la misma tabla `vehicle_telemetry`, selecciona la pestaña **History**.

> 📸 **Captura UI 2 — Historial de versiones y operaciones Delta:**  
> ![Historial de versiones y operaciones Delta](img/historial_tabla_ui.png)
> no carga desde interfaz
---

## 📊 Ejercicio 4: Consultar Linaje Programáticamente

### Task 4.1 — Identificar Tablas Accedidas Recientemente
Consulta a `system.access.table_lineage` para auditar escrituras en los últimos 7 días.

```sql
%sql
SELECT 
  source_table_full_name, 
  COUNT(DISTINCT entity_run_id) AS event_count
FROM system.access.table_lineage
WHERE source_table_full_name LIKE 'automotive_catalog_victor%'
  AND event_time >= CURRENT_DATE() - INTERVAL 7 DAYS
GROUP BY source_table_full_name
ORDER BY event_count DESC;
```

> 📸 **Captura 4.1 — Resultado de consulta a system.access.table_lineage:**  
> ![Error de permisos en table lineage](img/error_permisos_table_lineage.png)
> INSUFFICIENT_PERMISSIONS: User does not have USE SCHEMA on Schema 'system.access'

### Task 4.2 — Inspección del Historial mediante SQL
Consulta del registro transaccional Delta mediante sentencia SQL.

```sql
%sql
DESCRIBE HISTORY automotive_catalog_victor.governance_lab.vehicle_telemetry;
```

> 📸 **Captura 4.2 — Salida de DESCRIBE HISTORY:**  
> ![Salida de DESCRIBE HISTORY](img/historial_describe_sql.png)

---

## 🛡️ Ejercicio 5: Auditoría y Cumplimiento

### Task 5.1 — Consultar Accesos a customer_registrations
Registro de eventos de lectura/creación en los últimos 30 días.

```sql
%sql
SELECT 
  user_identity.email AS user_email, 
  action_name, 
  event_time
FROM system.access.audit
WHERE request_params.full_name_arg = 'automotive_catalog_victor.governance_lab.customer_registrations'
  AND action_name IN ('getTable', 'createTable')
  AND event_time >= CURRENT_DATE() - INTERVAL 30 DAYS
ORDER BY event_time DESC;
```

> 📸 **Captura 5.1 — Registro de accesos por usuario y acción:**  
> ![Error de permisos en auditoría de accesos](img/error_permisos_auditoria_accesos.png)
> mismo error

### Task 5.2 — Detección de Modificaciones de Permisos
Auditoría de eventos `updatePermissions` en objetos del catálogo.

```sql
%sql
SELECT 
  event_time, 
  user_identity.email AS user_email, 
  request_params.securable_type AS securable_type, 
  request_params.securable_full_name AS securable_full_name, 
  request_params.changes AS changes
FROM system.access.audit
WHERE service_name = 'unityCatalog'
  AND action_name = 'updatePermissions'
  AND request_params.securable_full_name LIKE 'automotive_catalog_victor%'
  AND event_time >= CURRENT_DATE() - INTERVAL 30 DAYS
ORDER BY event_time DESC;
```

> 📸 **Captura 5.2 — Registro de cambios de permisos en el catálogo:**  
> ![Error de permisos en cambios de permisos](img/error_permisos_cambios_permisos.png)
> mismo error

### Task 5.3 — Resumen de Actividad por Usuario
Agregación de actividad en Unity Catalog en los últimos 7 días.

```sql
%sql
SELECT 
  user_identity.email AS user_email, 
  COUNT(*) AS total_events
FROM system.access.audit
WHERE service_name = 'unityCatalog'
  AND event_time >= CURRENT_DATE() - INTERVAL 7 DAYS
GROUP BY user_identity.email
ORDER BY total_events DESC;
```

> 📸 **Captura 5.3 — Tabla de resumen de eventos agrupados por usuario:**  
> ![Error de permisos en resumen de actividad](img/error_permisos_resumen_actividad.png)
> mismo error

---

## 🧹 Cleanup: Limpieza del Entorno

Eliminación en cascada de los recursos creados para la práctica.

```sql
%sql
DROP SCHEMA IF EXISTS automotive_catalog_victor.governance_lab CASCADE;
DROP CATALOG IF EXISTS automotive_catalog_victor CASCADE;
```

> 📸 **Captura Cleanup — Confirmación de eliminación de recursos:**  
> ![Confirmación de eliminación de recursos](img/limpieza_recursos.png)
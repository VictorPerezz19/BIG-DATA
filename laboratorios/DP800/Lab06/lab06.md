# Ejercicios de Laboratorio: Optimizar el rendimiento de las consultas

**Tiempo estimado:** 45 minutos

En este ejercicio, investigarás consultas lentas en Azure SQL Database utilizando planes de ejecución, vistas de administración dinámica (DMV) y el Almacén de Consultas (Query Store). Crearás una carga de trabajo realista e identificarás un índice que falta a través del plan de ejecución. Luego, simularás una regresión por *parameter sniffing* (husmeo de parámetros) con un procedimiento almacenado y datos sesgados. Usarás la vista de "Consultas que consumen más recursos" en SSMS para detectar la regresión y forzar un plan mejor. También aplicarás una sugerencia (hint) de Query Store y diagnosticarás un escenario de bloqueo entre dos procesos de escritura.

Eres un administrador de bases de datos para Adventure Works. Tras una implementación reciente, el equipo de servicio al cliente informa que las búsquedas de pedidos son más lentas que antes. Utilizarás los planes de ejecución para encontrar la causa raíz, Query Store para confirmar la regresión y solucionarla, y las DMV para investigar un problema de bloqueo reportado por el equipo del almacén.

---

## Requisitos previos
* Una suscripción a Azure.
* SQL Server Management Studio (SSMS) para las secciones de la interfaz gráfica de Query Store.
* Conocimientos básicos de Azure SQL Database y T-SQL.

---

## 1. Aprovisionar una base de datos Azure SQL

Primero, crea una Azure SQL Database con datos de muestra.

1. Ve al centro de Azure SQL en el portal de Azure e inicia sesión con tu cuenta si se te solicita. En el panel de Azure SQL Database, selecciona **Mostrar opciones** (Show options) y luego selecciona **Crear base de datos SQL** (Create SQL Database).

2. En la pestaña Aspectos básicos (Basics) de la página Crear base de datos SQL, completa la información requerida:

| Configuración | Valor |
| :--- | :--- |
| **Suscripción (Subscription)** | Selecciona tu suscripción de Azure. |
| **Grupo de recursos (Resource group)** | Selecciona o crea un grupo de recursos. |
| **Nombre de la base de datos** | AdventureWorksLT |
| **Servidor (Server)** | Selecciona Crear nuevo y crea un servidor nuevo con un nombre único. Selecciona tu Ubicación (Location). Para la autenticación, elige el método que cumpla con las políticas de seguridad de tu organización. |


3. Deja **¿Desea usar el grupo elástico de SQL?** (Want to use SQL elastic pool) establecido en **No**.
4. Para el **Entorno de carga de trabajo** (Workload environment), selecciona **Desarrollo** (Development). 
5. En **Proceso y almacenamiento** (Compute + storage), selecciona **Configurar base de datos** (Configure database). Cambia el nivel de servicio a **Hyperscale** y el nivel de proceso a **Sin servidor** (Serverless). Selecciona Aplicar para confirmar.
6. En **Redundancia de almacenamiento de copias de seguridad**, selecciona **Almacenamiento de copias de seguridad con redundancia local** (Locally-redundant backup storage).
7. Selecciona **Siguiente: Redes** (Next: Networking).
8. En la pestaña Redes, para **Método de conectividad**, selecciona **Punto de conexión público** (Public endpoint).
9. En **Reglas de firewall**, establece **Permitir que los servicios y recursos de Azure accedan a este servidor** en **Sí** y **Agregar dirección IP del cliente actual** en **Sí**.
10. Selecciona **Siguiente: Seguridad**, luego selecciona **Siguiente: Configuración adicional**.
11. En la pestaña Configuración adicional, bajo Origen de datos (Data source), establece **Usar datos existentes** en **Ejemplo** (Sample) para crear la base de datos de muestra AdventureWorksLT. Selecciona Aceptar cuando se te pida confirmar.
12. Selecciona **Revisar y crear** (Review + create), revisa la configuración y luego selecciona **Crear**.
13. Espera a que se complete la implementación y luego navega hasta el nuevo recurso de Azure SQL Database.

> **![Revisión de la configuración de la base de datos SQL](img/azure-sql-review-create.png)**
> **![Información general de la base de datos AdventureWorksLT](img/azure-sql-database-overview.png)**

---

## 2. Crear la carga de trabajo de prueba

La base de datos de muestra AdventureWorksLT tiene datos de productos y clientes, pero sus tablas son pequeñas. Necesitas una tabla más grande para producir planes de ejecución y estadísticas de consultas significativas. 

1. Conéctate a tu Azure SQL Database usando SSMS. Establece el nombre del servidor como `<tu-nombre-de-servidor>.database.windows.net` y la base de datos como `AdventureWorksLT`.
2. Ejecuta el siguiente script para crear y rellenar la tabla `OrderHistory`:

```sql
DROP TABLE IF EXISTS dbo.OrderHistory;

CREATE TABLE dbo.OrderHistory (
    OrderID INT IDENTITY(1,1) PRIMARY KEY,
    CustomerID INT NOT NULL,
    ProductID INT NOT NULL,
    OrderDate DATETIME NOT NULL,
    Quantity INT NOT NULL,
    UnitPrice DECIMAL(10,2) NOT NULL,
    TotalAmount AS (Quantity * UnitPrice) PERSISTED,
    Status NVARCHAR(20) NOT NULL
);

-- Insertar 80,000 filas haciendo referencia a clientes y productos reales de AdventureWorksLT
INSERT INTO dbo.OrderHistory (CustomerID, ProductID, OrderDate, Quantity, UnitPrice, Status)
SELECT TOP 80000
    c.CustomerID,
    p.ProductID,
    DATEADD(DAY, -ABS(CHECKSUM(NEWID())) % 365, GETDATE()),
    ABS(CHECKSUM(NEWID())) % 10 + 1,
    p.ListPrice,
    CASE ABS(CHECKSUM(NEWID())) % 4
        WHEN 0 THEN N'Pending'
        WHEN 1 THEN N'Processing'
        WHEN 2 THEN N'Shipped'
        ELSE N'Delivered'
    END
FROM SalesLT.Customer AS c
CROSS JOIN SalesLT.Product AS p
ORDER BY NEWID();
```

3. Verifica que la tabla se creó y rellenó correctamente:

```sql
SELECT COUNT(*) AS TotalOrders FROM dbo.OrderHistory;
GO
```

> **![Conteo de 80000 pedidos en OrderHistory](img/orderhistory-count-80000.png)**

---

## 3. Habilitar y configurar Query Store (Almacén de consultas)

Query Store captura el texto de la consulta, los planes de ejecución y las estadísticas de tiempo de ejecución.

1. Ejecuta el siguiente script para habilitar Query Store y borrar cualquier dato anterior:

```sql
ALTER DATABASE CURRENT SET QUERY_STORE = ON (
    OPERATION_MODE = READ_WRITE,
    QUERY_CAPTURE_MODE = AUTO,
    WAIT_STATS_CAPTURE_MODE = ON
);
GO

-- Borrar datos previos para que solo aparezcan las consultas de este ejercicio
ALTER DATABASE CURRENT SET QUERY_STORE CLEAR;
GO
```

2. Verifica que Query Store está activo:

```sql
SELECT actual_state_desc, desired_state_desc,
    current_storage_size_mb, max_storage_size_mb
FROM sys.database_query_store_options;
```

> **![Query Store habilitado en modo READ_WRITE](img/query-store-read-write-status.png)**

---

## 4. Analizar planes de ejecución y añadir un índice faltante

1. En SSMS, selecciona **Incluir plan de ejecución real** (Include Actual Execution Plan) o presiona `Ctrl+M` para habilitar la captura del plan.
2. Ejecuta la siguiente consulta:

```sql
SET STATISTICS IO ON;

SELECT
    oh.OrderID,
    oh.OrderDate,
    p.Name AS ProductName,
    oh.Quantity,
    oh.UnitPrice,
    oh.TotalAmount,
    oh.Status
FROM dbo.OrderHistory AS oh
INNER JOIN SalesLT.Product AS p
    ON oh.ProductID = p.ProductID
WHERE oh.CustomerID = 29485
    AND oh.OrderDate >= DATEADD(MONTH, -3, GETDATE())
ORDER BY oh.OrderDate DESC;

SET STATISTICS IO OFF;
```

3. Selecciona la pestaña **Plan de ejecución** (Execution Plan) y examina el plan. Busca:
   * "Clustered Index Scan" (Examen de índice agrupado) en `OrderHistory`.
   * El número estimado vs el número real de filas.
   * La sugerencia de índice faltante en texto verde en la parte superior.
4. Cambia a la pestaña **Mensajes** (Messages) y toma nota del valor de lecturas lógicas (logical reads) para `OrderHistory`.
5. Crea el índice de cobertura sugerido:

```sql
CREATE NONCLUSTERED INDEX IX_OrderHistory_CustomerDate
ON dbo.OrderHistory (CustomerID, OrderDate DESC)
INCLUDE (ProductID, Quantity, UnitPrice, Status);
```

6. Vuelve a ejecutar la misma consulta. En el plan de ejecución, ahora deberías ver un **Index Seek** (Búsqueda de índice). En la pestaña Mensajes, comprueba la reducción drástica en las lecturas lógicas.

> **![Plan de ejecución con sugerencia de índice faltante](img/missing-index-execution-plan.png)**
> **![Plan de ejecución usando Index Seek](img/orderhistory-index-seek-plan.png)**

---

## 5. Usar DMVs para encontrar las consultas más costosas

1. Ejecuta la siguiente consulta para encontrar las cinco consultas principales ordenadas por tiempo promedio de CPU:

```sql
SELECT TOP 5
    qs.total_worker_time / qs.execution_count AS avg_cpu_time_us,
    qs.execution_count,
    qs.total_logical_reads / qs.execution_count AS avg_logical_reads,
    SUBSTRING(st.text, (qs.statement_start_offset / 2) + 1,
        ((CASE qs.statement_end_offset
            WHEN -1 THEN DATALENGTH(st.text)
            ELSE qs.statement_end_offset
        END - qs.statement_start_offset) / 2) + 1) AS query_text
FROM sys.dm_exec_query_stats AS qs
CROSS APPLY sys.dm_exec_sql_text(qs.sql_handle) AS st
ORDER BY avg_cpu_time_us DESC;
```

2. Ejecuta la siguiente consulta unas cuantas veces para que el optimizador registre el índice que le falta para una carga de trabajo diferente:

```sql
SELECT
    p.Name AS ProductName,
    p.ProductNumber,
    oh.OrderDate,
    oh.Quantity,
    oh.TotalAmount
FROM dbo.OrderHistory AS oh
INNER JOIN SalesLT.Product AS p
    ON oh.ProductID = p.ProductID
WHERE oh.Status = N'Pending'
    AND oh.OrderDate >= DATEADD(MONTH, -1, GETDATE())
ORDER BY oh.TotalAmount DESC;
GO 5
```

3. Consulta las DMV de índices faltantes:

```sql
SELECT TOP 10
    mid.statement AS table_name,
    mid.equality_columns,
    mid.inequality_columns,
    mid.included_columns,
    ROUND(migs.avg_total_user_cost * migs.avg_user_impact *
        (migs.user_seeks + migs.user_scans), 2) AS improvement_measure
FROM sys.dm_db_missing_index_groups AS mig
INNER JOIN sys.dm_db_missing_index_group_stats AS migs
    ON migs.group_handle = mig.index_group_handle
INNER JOIN sys.dm_db_missing_index_details AS mid
    ON mig.index_handle = mid.index_handle
ORDER BY improvement_measure DESC;
```

> **![Consultas principales ordenadas por tiempo de CPU](img/dmv-top-cpu-queries.png)**
> **![Resultados de la consulta de pedidos pendientes](img/pending-orders-results.png)**
> **![Resultados de la consulta de pedidos pendientes](img/pending-orders-results.png)**

---

## 6. Simular y detectar una regresión de plan con Query Store

### Configurar el escenario de regresión
1. Limpia Query Store y reconfigúralo:

```sql
ALTER DATABASE CURRENT SET QUERY_STORE CLEAR;
GO

ALTER DATABASE CURRENT SET QUERY_STORE (
    QUERY_CAPTURE_MODE = ALL
);
GO
```

2. Reemplaza el índice de cobertura con uno no de cobertura (noncovering):

```sql
DROP INDEX IF EXISTS IX_OrderHistory_CustomerDate ON dbo.OrderHistory;
GO
CREATE NONCLUSTERED INDEX IX_OrderHistory_CustomerDate
ON dbo.OrderHistory (CustomerID, OrderDate DESC);
```

3. Añade datos sesgados (El cliente 1 obtendrá más de 50,000 filas):

```sql
INSERT INTO dbo.OrderHistory (CustomerID, ProductID, OrderDate, Quantity, UnitPrice, Status)
SELECT TOP 50000
    1,
    p.ProductID,
    DATEADD(DAY, -ABS(CHECKSUM(NEWID())) % 365, GETDATE()),
    ABS(CHECKSUM(NEWID())) % 10 + 1,
    p.ListPrice,
    N'Pending'
FROM SalesLT.Product AS p
CROSS JOIN SalesLT.Product AS p2
ORDER BY NEWID();
```

4. Actualiza las estadísticas y crea el procedimiento almacenado:

```sql
UPDATE STATISTICS dbo.OrderHistory;
GO

CREATE OR ALTER PROCEDURE dbo.GetCustomerOrders
    @CustomerID INT
AS
BEGIN
    SELECT
        oh.OrderID,
        oh.OrderDate,
        p.Name AS ProductName,
        oh.Quantity,
        oh.UnitPrice,
        oh.TotalAmount,
        oh.Status
    FROM dbo.OrderHistory AS oh
    INNER JOIN SalesLT.Product AS p
        ON oh.ProductID = p.ProductID
    WHERE oh.CustomerID = @CustomerID
    ORDER BY oh.OrderDate DESC;
END;
```

### Provocar la regresión
5. Compila el plan rápido (Index Seek):
```sql
ALTER DATABASE SCOPED CONFIGURATION CLEAR PROCEDURE_CACHE;
GO
EXEC dbo.GetCustomerOrders @CustomerID = 29485;
GO 10
```

6. Compila el plan lento (Clustered Index Scan):
```sql
ALTER DATABASE SCOPED CONFIGURATION CLEAR PROCEDURE_CACHE;
GO
EXEC dbo.GetCustomerOrders @CustomerID = 1;
```

7. Ejecuta de nuevo con el CustomerID 29485 para reutilizar el plan lento (Regresión):
```sql
EXEC dbo.GetCustomerOrders @CustomerID = 29485;
GO 10
```

8. Vuelca los datos de Query Store al disco:
```sql
EXEC sp_query_store_flush_db;
```

### Usar la interfaz GUI de Query Store para encontrar y solucionar el problema
9. En el Explorador de objetos de SSMS, expande la carpeta **Almacén de consultas** (Query Store) y selecciona **Consultas que consumen más recursos** (Top Resource Consuming Queries).
10. Identifica la consulta `GetCustomerOrders` (debería ser la barra más alta) y selecciona el círculo con el plan más rápido (menor duración).
11. Selecciona el botón **Forzar plan** (Force Plan) en la barra de herramientas y confirma.

### Verificar la imposición del plan
12. Confirma que el plan ha sido forzado:
```sql
SELECT
    q.query_id,
    p.plan_id,
    p.is_forced_plan,
    p.force_failure_count,
    qt.query_sql_text
FROM sys.query_store_plan AS p
INNER JOIN sys.query_store_query AS q
    ON p.query_id = q.query_id
INNER JOIN sys.query_store_query_text AS qt
    ON q.query_text_id = qt.query_text_id
WHERE p.is_forced_plan = 1;
```

13. Restaura el índice de cobertura para los ejercicios restantes:
```sql
DROP PROCEDURE IF EXISTS dbo.GetCustomerOrders;
DROP INDEX IX_OrderHistory_CustomerDate ON dbo.OrderHistory;

CREATE NONCLUSTERED INDEX IX_OrderHistory_CustomerDate
ON dbo.OrderHistory (CustomerID, OrderDate DESC)
INCLUDE (ProductID, Quantity, UnitPrice, Status);
```

> **![Plan rápido forzado en Query Store](img/query-store-forced-plan.png)**

---

## 7. Aplicar una sugerencia (hint) de Query Store

1. Ejecuta la siguiente consulta pesada de agregación (asegúrate de tener `Ctrl+M` activado para ver el plan):

```sql
SELECT
    oh.CustomerID,
    p.Name AS ProductName,
    pc.Name AS CategoryName,
    oh.Status,
    COUNT(*) AS OrderCount,
    SUM(oh.TotalAmount) AS TotalRevenue,
    AVG(oh.TotalAmount) AS AvgOrderValue,
    STDEV(oh.TotalAmount) AS StdDevOrderValue,
    RANK() OVER (PARTITION BY oh.Status
        ORDER BY SUM(oh.TotalAmount) DESC) AS StatusRevenueRank,
    PERCENT_RANK() OVER (PARTITION BY pc.Name
        ORDER BY AVG(oh.TotalAmount)) AS CategoryPctRank,
    SUM(COUNT(*)) OVER (PARTITION BY oh.Status) AS StatusTotalOrders
FROM dbo.OrderHistory AS oh
INNER JOIN SalesLT.Product AS p
    ON oh.ProductID = p.ProductID
INNER JOIN SalesLT.ProductCategory AS pc
    ON p.ProductCategoryID = pc.ProductCategoryID
GROUP BY oh.CustomerID, p.Name, pc.Name, oh.Status
ORDER BY TotalRevenue DESC;
```

2. Encuentra el `query_id` de esta consulta:
```sql
SELECT q.query_id, qt.query_sql_text
FROM sys.query_store_query_text AS qt
INNER JOIN sys.query_store_query AS q
    ON qt.query_text_id = q.query_text_id
WHERE qt.query_sql_text LIKE '%RevenueRank%PARTITION%'
    AND qt.query_sql_text NOT LIKE '%query_store%';
```

3. Aplica un hint de `MAXDOP 1` (reemplaza `<query_id>` con el ID obtenido en el paso anterior):
```sql
EXEC sp_query_store_set_hints
    @query_id = <query_id>,
    @query_hints = N'OPTION (MAXDOP 1)';
```

4. Vuelve a ejecutar la consulta pesada y observa el plan de ejecución (las flechas de paralelismo deberían haber desaparecido).
5. Elimina el hint:
```sql
EXEC sp_query_store_clear_hints @query_id = <query_id>;
```

> **![Resultados de la consulta de agregación](img/aggregation-query-results.png)**
> **![Plan de ejecución de la consulta de agregación](img/aggregation-query-execution-plan.png)**

---

## 8. Identificar y resolver bloqueos

Abre tres ventanas de consulta (query) separadas en SSMS, todas conectadas a la misma base de datos.

1. **Ventana 1** (Simula una aplicación caída a mitad de transacción):
```sql
BEGIN TRANSACTION;
UPDATE dbo.OrderHistory SET Status = N'Cancelled' WHERE OrderID = 1;
```

2. **Ventana 2** (Esta consulta se quedará bloqueada/colgada):
```sql
UPDATE dbo.OrderHistory SET Status = N'Shipped' WHERE OrderID = 1;
```

3. **Ventana 3** (Encontrar los procesos bloqueados):
```sql
SELECT
    r.session_id AS blocked_session,
    r.blocking_session_id AS head_blocker,
    r.wait_type,
    r.wait_time AS wait_time_ms,
    r.wait_resource,
    t.text AS blocked_query
FROM sys.dm_exec_requests AS r
CROSS APPLY sys.dm_exec_sql_text(r.sql_handle) AS t
WHERE r.blocking_session_id <> 0;
```

4. **Ventana 3** (Investigar el bloqueador principal, reemplaza `<blocking_session_id>` por el valor de `head_blocker` del paso anterior):
```sql
SELECT
    s.session_id,
    s.status,
    s.login_time,
    s.program_name,
    s.host_name,
    t.text AS last_query,
    c.connect_time,
    s.last_request_start_time,
    s.last_request_end_time
FROM sys.dm_exec_sessions AS s
LEFT JOIN sys.dm_exec_connections AS c
    ON s.session_id = c.session_id
CROSS APPLY sys.dm_exec_sql_text(c.most_recent_sql_handle) AS t
WHERE s.session_id = <blocking_session_id>;
```

5. **Ventana 1** (Resolver el bloqueo deshaciendo la transacción):
```sql
ROLLBACK TRANSACTION;
```

> **![Sesión bloqueada identificada mediante DMV](img/blocked-sessions-dmv.png)**
> **![Detalles de la sesión bloqueadora](img/blocking-session-details.png)**

---

## 9. Limpieza (Cleanup)

1. Elimina la tabla de prueba y el procedimiento almacenado que creaste:
```sql
DROP PROCEDURE IF EXISTS dbo.GetCustomerOrders;
DROP TABLE IF EXISTS dbo.OrderHistory;
```

2. Desfuerza todos los planes y borra los hints para dejar la base de datos limpia:
```sql
DECLARE @qid INT, @pid INT;
SELECT TOP 1 @qid = q.query_id, @pid = p.plan_id
FROM sys.query_store_plan AS p
INNER JOIN sys.query_store_query AS q ON p.query_id = q.query_id
WHERE p.is_forced_plan = 1;

WHILE @@ROWCOUNT > 0
BEGIN
    EXEC sp_query_store_unforce_plan @query_id = @qid, @plan_id = @pid;

    SELECT TOP 1 @qid = q.query_id, @pid = p.plan_id
    FROM sys.query_store_plan AS p
    INNER JOIN sys.query_store_query AS q ON p.query_id = q.query_id
    WHERE p.is_forced_plan = 1;
END
```

> **![Limpieza completada correctamente](img/cleanup-completed.png)**
# **Ejemplo de un Data Vault en SQL Server 2025**

## Contexto

Una tienda recibe datos de ventas desde su aplicación. Cada venta indica **qué cliente** compró **qué producto**, la **fecha** y la **cantidad**. Queremos integrar los datos conservando su origen y el histórico de cambios de los nombres de clientes y productos.

Construirás un **Data Vault sencillo** en SQL Server 2025 siguiendo este recorrido:

```
Stage_Ventas
   ├── Hub_Cliente ── Sat_Cliente
   ├── Hub_Producto ─ Sat_Producto
   └── Link_Venta ─── Sat_Venta
                         │
                         ▼
                 Vista_Mart_Ventas
```

En este ejercicio, `Link_Venta` identifica de forma única cada venta y relaciona al cliente con el producto. `Sat_Venta` guarda la fecha y la cantidad. Para mantener el ejercicio sencillo, usaremos claves enteras `IDENTITY`, no hash keys. En implementaciones Data Vault 2.0 es habitual utilizar claves hash y otras técnicas adicionales.

> **Importante:** esta es una práctica didáctica inspirada en los principios de Data Vault. Una arquitectura de producción requiere reglas adicionales de historización, integración de fuentes, deduplicación, auditoría y cargas incrementales.
> 

## 1. Preparar SQL Server

Abre **SQL Server Management Studio (SSMS)**, conéctate a tu instancia de SQL Server 2025 y ejecuta los bloques en orden. El siguiente bloque crea una base de datos de práctica. Ejecuta el ejercicio en una instancia de laboratorio.

```sql
USE master;
GO

IF DB_ID(N'PracticaDataVault') IS NULL
    CREATE DATABASE PracticaDataVault;
GO

USE PracticaDataVault;
GO
```

![Preparación de SQL Server](./img/00-data-vault-setup.png)

La primera vez que ejecutes la práctica la base de datos estará vacía. Si ya has ejecutado el ejercicio, utiliza una base de datos nueva o elimina manualmente las tablas de laboratorio antes de repetir la carga: los bloques de `INSERT` no están diseñados para ejecutarse dos veces.

## 2. Stage: recibir los datos originales

Creamos una tabla que simula los datos que llegan de una aplicación de ventas. `FechaCarga` y `RecordSource` ayudan a rastrear cuándo llegaron los registros y de qué sistema proceden.

```sql
CREATE TABLE dbo.Stage_Ventas (
    VentaID       INT NOT NULL PRIMARY KEY,
    ClienteID     VARCHAR(10) NOT NULL,
    ClienteNombre NVARCHAR(100) NOT NULL,
    ProductoID    VARCHAR(10) NOT NULL,
    ProductoNombre NVARCHAR(100) NOT NULL,
    FechaVenta    DATE NOT NULL,
    Cantidad      INT NOT NULL,
    FechaCarga    DATETIME2(0) NOT NULL,
    RecordSource  VARCHAR(30) NOT NULL
);
GO

INSERT INTO dbo.Stage_Ventas
    (VentaID, ClienteID, ClienteNombre, ProductoID,
     ProductoNombre, FechaVenta, Cantidad, FechaCarga, RecordSource)
VALUES
    (1, 'C01', N'Ana García', 'P01', N'Teclado', '2026-10-01', 2, '2026-10-13T09:00:00', 'TIENDA'),
    (2, 'C02', N'Luis Pérez', 'P02', N'Ratón',   '2026-10-01', 1, '2026-10-13T09:00:00', 'TIENDA'),
    (3, 'C01', N'Ana García', 'P02', N'Ratón',   '2026-10-02', 3, '2026-10-13T09:00:00', 'TIENDA');
GO

SELECT * FROM dbo.Stage_Ventas ORDER BY VentaID;
```

![Stage de ventas](./img/01-stage-ventas-data-vault.png)

**Comprueba:** deben aparecer **3 ventas**, con los clientes C01/C02 y los productos P01/P02.

## 3. Raw Vault: crear los Hubs

Un **Hub** guarda las *claves de negocio únicas* de una entidad. No almacena el nombre descriptivo, que puede cambiar; ese dato irá en un Satellite.

```sql
CREATE TABLE dbo.Hub_Cliente (
    HubClienteKey INT IDENTITY(1,1) PRIMARY KEY,
    ClienteID     VARCHAR(10) NOT NULL UNIQUE,
    FechaCarga    DATETIME2(0) NOT NULL,
    RecordSource  VARCHAR(30) NOT NULL
);

CREATE TABLE dbo.Hub_Producto (
    HubProductoKey INT IDENTITY(1,1) PRIMARY KEY,
    ProductoID     VARCHAR(10) NOT NULL UNIQUE,
    FechaCarga     DATETIME2(0) NOT NULL,
    RecordSource   VARCHAR(30) NOT NULL
);
GO
```

![Hubs de clientes y productos](./img/02-hub-cliente-y-producto.png)

Insertamos una fila por clave de negocio. `ROW_NUMBER()` selecciona un registro estable por clave si aparece varias veces en Stage.

```sql
WITH Clientes AS (
    SELECT ClienteID, FechaCarga, RecordSource,
           ROW_NUMBER() OVER (
               PARTITION BY ClienteID
               ORDER BY FechaCarga, VentaID
           ) AS rn
    FROM dbo.Stage_Ventas
)
INSERT INTO dbo.Hub_Cliente (ClienteID, FechaCarga, RecordSource)
SELECT ClienteID, FechaCarga, RecordSource
FROM Clientes WHERE rn = 1;

WITH Productos AS (
    SELECT ProductoID, FechaCarga, RecordSource,
           ROW_NUMBER() OVER (
               PARTITION BY ProductoID
               ORDER BY FechaCarga, VentaID
           ) AS rn
    FROM dbo.Stage_Ventas
)
INSERT INTO dbo.Hub_Producto (ProductoID, FechaCarga, RecordSource)
SELECT ProductoID, FechaCarga, RecordSource
FROM Productos WHERE rn = 1;

SELECT * FROM dbo.Hub_Cliente;
SELECT * FROM dbo.Hub_Producto;
```

![Hubs cargados](./img/03-hubs-cargados.png)

**Comprueba:** 2 clientes y 2 productos. `HubClienteKey` y `HubProductoKey` son claves técnicas generadas por SQL Server; `ClienteID` y `ProductoID` son claves de negocio.

## 4. Raw Vault: crear los Satellites descriptivos

Un **Satellite** conserva atributos y sus versiones a lo largo del tiempo. Usaremos una clave primaria formada por la clave del Hub y `FechaCarga`. Para simplificar, cada cambio se registra con una marca temporal diferente.

```sql
CREATE TABLE dbo.Sat_Cliente (
    HubClienteKey INT NOT NULL,
    FechaCarga    DATETIME2(0) NOT NULL,
    ClienteNombre NVARCHAR(100) NOT NULL,
    RecordSource  VARCHAR(30) NOT NULL,
    CONSTRAINT PK_Sat_Cliente PRIMARY KEY (HubClienteKey, FechaCarga),
    CONSTRAINT FK_Sat_Cliente_Hub FOREIGN KEY (HubClienteKey)
        REFERENCES dbo.Hub_Cliente(HubClienteKey)
);

CREATE TABLE dbo.Sat_Producto (
    HubProductoKey INT NOT NULL,
    FechaCarga     DATETIME2(0) NOT NULL,
    ProductoNombre NVARCHAR(100) NOT NULL,
    RecordSource   VARCHAR(30) NOT NULL,
    CONSTRAINT PK_Sat_Producto PRIMARY KEY (HubProductoKey, FechaCarga),
    CONSTRAINT FK_Sat_Producto_Hub FOREIGN KEY (HubProductoKey)
        REFERENCES dbo.Hub_Producto(HubProductoKey)
);
GO
```

![Satélites creados](./img/04-satellites-creados.png)

Cargamos las descripciones sin duplicar las observaciones repetidas de Stage:

```sql
WITH Clientes AS (
    SELECT ClienteID, ClienteNombre, FechaCarga, RecordSource,
           ROW_NUMBER() OVER (
               PARTITION BY ClienteID, FechaCarga
               ORDER BY VentaID
           ) AS rn
    FROM dbo.Stage_Ventas
)
INSERT INTO dbo.Sat_Cliente
    (HubClienteKey, FechaCarga, ClienteNombre, RecordSource)
SELECT h.HubClienteKey, c.FechaCarga, c.ClienteNombre, c.RecordSource
FROM Clientes AS c
JOIN dbo.Hub_Cliente AS h ON h.ClienteID = c.ClienteID
WHERE c.rn = 1;

WITH Productos AS (
    SELECT ProductoID, ProductoNombre, FechaCarga, RecordSource,
           ROW_NUMBER() OVER (
               PARTITION BY ProductoID, FechaCarga
               ORDER BY VentaID
           ) AS rn
    FROM dbo.Stage_Ventas
)
INSERT INTO dbo.Sat_Producto
    (HubProductoKey, FechaCarga, ProductoNombre, RecordSource)
SELECT h.HubProductoKey, p.FechaCarga, p.ProductoNombre, p.RecordSource
FROM Productos AS p
JOIN dbo.Hub_Producto AS h ON h.ProductoID = p.ProductoID
WHERE p.rn = 1;

SELECT * FROM dbo.Sat_Cliente;
SELECT * FROM dbo.Sat_Producto;
```

![Satélites cargados](./img/05-satellites-cargados.png)

**Comprueba:** 2 registros en cada Satellite.

## 5. Raw Vault: crear el Link y el Satellite de ventas

Un **Link** registra relaciones entre Hubs. Aquí también guardamos `VentaID` porque identifica el evento de negocio. `Sat_Venta` almacena atributos que describen ese evento.

```sql
CREATE TABLE dbo.Link_Venta (
    LinkVentaKey   INT IDENTITY(1,1) PRIMARY KEY,
    VentaID        INT NOT NULL UNIQUE,
    HubClienteKey  INT NOT NULL,
    HubProductoKey INT NOT NULL,
    FechaCarga     DATETIME2(0) NOT NULL,
    RecordSource   VARCHAR(30) NOT NULL,
    CONSTRAINT FK_Link_Cliente FOREIGN KEY (HubClienteKey)
        REFERENCES dbo.Hub_Cliente(HubClienteKey),
    CONSTRAINT FK_Link_Producto FOREIGN KEY (HubProductoKey)
        REFERENCES dbo.Hub_Producto(HubProductoKey)
);

CREATE TABLE dbo.Sat_Venta (
    LinkVentaKey INT NOT NULL,
    FechaCarga   DATETIME2(0) NOT NULL,
    FechaVenta   DATE NOT NULL,
    Cantidad     INT NOT NULL,
    RecordSource VARCHAR(30) NOT NULL,
    CONSTRAINT PK_Sat_Venta PRIMARY KEY (LinkVentaKey, FechaCarga),
    CONSTRAINT FK_Sat_Venta_Link FOREIGN KEY (LinkVentaKey)
        REFERENCES dbo.Link_Venta(LinkVentaKey),
    CONSTRAINT CK_Sat_Venta_Cantidad CHECK (Cantidad > 0)
);
GO

INSERT INTO dbo.Link_Venta
    (VentaID, HubClienteKey, HubProductoKey, FechaCarga, RecordSource)
SELECT s.VentaID, c.HubClienteKey, p.HubProductoKey,
       s.FechaCarga, s.RecordSource
FROM dbo.Stage_Ventas AS s
JOIN dbo.Hub_Cliente AS c ON s.ClienteID = c.ClienteID
JOIN dbo.Hub_Producto AS p ON s.ProductoID = p.ProductoID;

INSERT INTO dbo.Sat_Venta
    (LinkVentaKey, FechaCarga, FechaVenta, Cantidad, RecordSource)
SELECT l.LinkVentaKey, s.FechaCarga, s.FechaVenta,
       s.Cantidad, s.RecordSource
FROM dbo.Stage_Ventas AS s
JOIN dbo.Link_Venta AS l ON s.VentaID = l.VentaID;

SELECT * FROM dbo.Link_Venta;
SELECT * FROM dbo.Sat_Venta;
```

![Link y satélite de venta](./img/06-link-y-sat-venta.png)

**Comprueba:** 3 filas en `Link_Venta` y 3 en `Sat_Venta`.

## 6. Simular un cambio y conservar el histórico

Supongamos que el sistema comunica que el nombre de la clienta C01 ha cambiado. En vez de sobrescribir el nombre anterior, añadimos una nueva versión en su Satellite:

```sql
INSERT INTO dbo.Sat_Cliente
    (HubClienteKey, FechaCarga, ClienteNombre, RecordSource)
SELECT HubClienteKey,
       '2026-10-14T10:00:00',
       N'Ana G. García',
       'TIENDA'
FROM dbo.Hub_Cliente
WHERE ClienteID = 'C01';

SELECT h.ClienteID, s.ClienteNombre, s.FechaCarga
FROM dbo.Hub_Cliente AS h
JOIN dbo.Sat_Cliente AS s ON h.HubClienteKey = s.HubClienteKey
WHERE h.ClienteID = 'C01'
ORDER BY s.FechaCarga;
```

**Resultado esperado:** dos versiones del nombre para C01: `Ana García` y `Ana G. García`.

En una carga real, antes de insertar otra versión comprobaríamos que el valor ha cambiado y aplicaríamos controles de calidad y deduplicación.

## 7. Business Vault: obtener el nombre vigente

El **Business Vault** incorpora reglas de negocio, cálculos y estructuras que simplifican las consultas. Para este laboratorio utilizamos una vista con `ROW_NUMBER()` que selecciona la última versión de cada cliente. La vista no copia los datos; consulta los Satellites existentes.

```sql
CREATE VIEW dbo.BV_ClienteActual AS
WITH Versiones AS (
    SELECT h.ClienteID,
           s.ClienteNombre,
           s.FechaCarga,
           ROW_NUMBER() OVER (
               PARTITION BY h.ClienteID
               ORDER BY s.FechaCarga DESC
           ) AS rn
    FROM dbo.Hub_Cliente AS h
    JOIN dbo.Sat_Cliente AS s
      ON s.HubClienteKey = h.HubClienteKey
)
SELECT ClienteID, ClienteNombre, FechaCarga
FROM Versiones
WHERE rn = 1;
GO

SELECT * FROM dbo.BV_ClienteActual ORDER BY ClienteID;
```

**Comprueba:** C01 aparece como `Ana G. García`. Los datos antiguos siguen disponibles en `Sat_Cliente`.

## 8. Data Mart: una vista sencilla para analizar ventas

Creamos una vista de consumo que une Link, Satellites y la regla de cliente vigente. En una plataforma más grande, esta capa podría materializarse como un esquema estrella con tablas de hechos y dimensiones.

```sql
CREATE VIEW dbo.Vista_Mart_Ventas AS
WITH ProductoActual AS (
    SELECT h.HubProductoKey,
           s.ProductoNombre,
           ROW_NUMBER() OVER (
               PARTITION BY h.HubProductoKey
               ORDER BY s.FechaCarga DESC
           ) AS rn
    FROM dbo.Hub_Producto AS h
    JOIN dbo.Sat_Producto AS s
      ON s.HubProductoKey = h.HubProductoKey
),
VentaActual AS (
    SELECT LinkVentaKey, FechaVenta, Cantidad,
           ROW_NUMBER() OVER (
               PARTITION BY LinkVentaKey
               ORDER BY FechaCarga DESC
           ) AS rn
    FROM dbo.Sat_Venta
)
SELECT l.VentaID,
       v.FechaVenta,
       c.ClienteNombre,
       p.ProductoNombre,
       v.Cantidad
FROM dbo.Link_Venta AS l
JOIN dbo.Hub_Cliente AS hc
  ON hc.HubClienteKey = l.HubClienteKey
JOIN dbo.BV_ClienteActual AS c
  ON c.ClienteID = hc.ClienteID
JOIN ProductoActual AS p
  ON p.HubProductoKey = l.HubProductoKey AND p.rn = 1
JOIN VentaActual AS v
  ON v.LinkVentaKey = l.LinkVentaKey AND v.rn = 1;
GO

SELECT * FROM dbo.Vista_Mart_Ventas ORDER BY VentaID;
```

Para responder a la pregunta **«¿cuántas unidades se han vendido por producto?»**, ejecuta:

```sql
SELECT ProductoNombre,
       SUM(Cantidad) AS UnidadesVendidas
FROM dbo.Vista_Mart_Ventas
GROUP BY ProductoNombre
ORDER BY UnidadesVendidas DESC;
```

**Resultado esperado:**

| ProductoNombre | UnidadesVendidas |
| --- | --- |
| Ratón | 4 |
| Teclado | 2 |

> Este Data Mart es una **vista de consumo simplificada**, no un esquema estrella completo. Permite comprender el recorrido hasta la capa analítica sin introducir todavía `FactVentas` y dimensiones dimensionales.
> 

## 9. Comprobación final

Ejecuta este bloque para comprobar el número de registros:

```sql
SELECT 'Hub_Cliente' AS Tabla, COUNT(*) AS Filas FROM dbo.Hub_Cliente
UNION ALL SELECT 'Hub_Producto', COUNT(*) FROM dbo.Hub_Producto
UNION ALL SELECT 'Sat_Cliente', COUNT(*) FROM dbo.Sat_Cliente
UNION ALL SELECT 'Sat_Producto', COUNT(*) FROM dbo.Sat_Producto
UNION ALL SELECT 'Link_Venta', COUNT(*) FROM dbo.Link_Venta
UNION ALL SELECT 'Sat_Venta', COUNT(*) FROM dbo.Sat_Venta;
```

| Tabla | Filas esperadas |
| --- | --- |
| Hub_Cliente | 2 |
| Hub_Producto | 2 |
| Sat_Cliente | 3 |
| Sat_Producto | 2 |
| Link_Venta | 3 |
| Sat_Venta | 3 |

## 10. Responde a las siguientes preguntas

1. ¿Qué información almacena un **Hub** y qué información almacena un **Satellite**?
2. ¿Por qué `Link_Venta` necesita referencias a los Hubs de cliente y producto?
3. ¿Qué ocurre con el valor antiguo del nombre de Ana después de insertar la nueva versión?
4. ¿Por qué el Business Vault puede usar una vista sin copiar físicamente los datos?
5. ¿Qué diferencia existe entre una vista de Data Mart y un Data Mart dimensional con tablas de hechos y dimensiones?
6. ¿Por qué `FechaCarga` es importante para la trazabilidad?

### Respuestas

**1. ¿Qué información almacena un Hub y qué información almacena un Satellite?**

un Hub almacena la identidad de una entidad de negocio, es decir, la clave de negocio y la información mínima necesaria para identificarla de forma única, como el `ClienteID` o el `ProductoID`. Un Satellite, en cambio, almacena la información descriptiva de esa entidad, como el nombre del cliente o del producto, y también su evolución en el tiempo. Es decir, el Hub dice quién es la entidad y el Satellite explica qué atributos tiene y cómo cambian.

**2. ¿Por qué `Link_Venta` necesita referencias a los Hubs de cliente y producto?**

Porque una venta no es solo un evento aislado: es la relación entre un cliente y un producto. Por eso `Link_Venta` necesita apuntar tanto al Hub de cliente como al Hub de producto para poder reconstruir esa asociación correctamente. Si no tuviéramos esas referencias, perderíamos el contexto de negocio de la venta y la relación entre entidades quedaría incompleta.

**3. ¿Qué ocurre con el valor antiguo del nombre de Ana después de insertar la nueva versión?**

El valor antiguo no se pierde, porque se conserva en `Sat_Cliente` como una versión anterior. El nuevo nombre se inserta en el Satellite con una `FechaCarga` diferente, y así mantenemos el histórico. Esto es exactamente lo que queremos en Data Vault: guardar los cambios de forma trazable sin sobrescribir el dato anterior.

**4. ¿Por qué el Business Vault puede usar una vista sin copiar físicamente los datos?**

Porque la vista solo consulta los datos ya existentes en los Hubs y Satellites. No crea una copia física adicional de la información, sino que define una lógica de negocio sobre los datos ya cargados. En la práctica, esto permite obtener la versión actual de un cliente o el nombre vigente sin duplicar información en otra tabla.

**5. ¿Qué diferencia existe entre una vista de Data Mart y un Data Mart dimensional con tablas de hechos y dimensiones?**

Una vista de Data Mart es una capa de consulta simplificada, orientada a consumo, que combina varias tablas para responder preguntas de negocio. Un Data Mart dimensional, en cambio, suele estar formado por tablas de hechos y dimensiones, organizadas para analizar métricas como ventas, cantidades o importes de una forma más eficiente y más apropiada para BI. En otras palabras, la vista es más simple y didáctica, mientras que el Data Mart dimensional está pensado para uso analítico más avanzado y escalable.

**6. ¿Por qué `FechaCarga` es importante para la trazabilidad?**

Porque permite saber cuándo se cargó cada versión de los datos. Esto es fundamental para auditoría, diagnóstico y control de calidad. Si cambia un nombre o un atributo, `FechaCarga` nos dice cuándo ocurrió el cambio y nos permite reconstruir el historial con precisión. Sin esa información, sería mucho más difícil saber qué versión estaba vigente en cada momento.

---
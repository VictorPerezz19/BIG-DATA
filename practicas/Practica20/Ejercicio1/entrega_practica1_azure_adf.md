# Práctica 1: Azure SQL Database → Vista → Azure Data Factory → ADLS Gen2

**Alumno:** Víctor
**Suscripción:** Azure for Students

---

## Resumen de recursos a crear

| Recurso | Nombre |
|---|---|
| Grupo de recursos | `rg-practica1` |
| Servidor SQL | `server-practica1` |
| Base de datos | `sqldb-ventas` |
| Cuenta de almacenamiento (ADLS Gen2) | `storageaccountpractica1` |
| Contenedor | `datalake` |
| Data Factory | `adf-practica1` |
| Linked Service SQL | `ls_azure_sql_ventas` |
| Linked Service ADLS | `ls_adls_gen2` |
| Dataset origen | `ds_sql_vw_ventas_extraccion` |
| Dataset destino | `ds_adls_raw_ventas_csv` |
| Pipeline | `pl_sql_ventas_to_adls_raw` |
| Actividad Copy | `cp_vw_ventas_to_raw` |
| Trigger | `trg_diario_ventas` |

---

## Fase 1. Crear Azure SQL Database

### Paso 1.1 Crear el grupo de recursos
1. Azure Portal → buscar **Grupos de recursos** → **Crear**.
2. Nombre: `rg-practica1`. Región: la disponible.
3. **Revisar y crear** → **Crear**.

📸 **EVIDENCIA 1.1:** grupo de recursos `rg-practica1` creado.

![alt text](img/evidencia_1_1_grupo_recursos_creado.png)


### Paso 1.2 Crear la base de datos y el servidor
1. Buscar **SQL database** → **Crear** → seleccionar **Free offer**.
2. Grupo de recursos: `rg-practica1`. Nombre de la base de datos: `sqldb-ventas`.
3. Servidor → **Crear nuevo**:
   - Nombre: `server-practica1`
   - Ubicación: la misma región
   - Autenticación: SQL
   - Usuario administrador: `practica`
   - Contraseña:  `Azure12345`
4. **OK** → configuración pequeña de desarrollo/pruebas, sin redundancias avanzadas.
5. **Revisar y crear** → **Crear**.

**EVIDENCIA 1.2:** despliegue completado (*Deployment details*).


![alt text](img/evidencia_1_1_grupo_recursos_creado.png)


### Paso 1.3 Configurar la conectividad
1. Abrir el servidor `server-practica1` (buscar **SQL servers**).
2. **Security → Networking**: Public access → **Selected networks**.
3. Firewall rules → **Add your client IPv4 address**.
4. Marcar **Allow Azure services and resources to access this server**.
5. **Save**.

📸 **EVIDENCIA 1.3:** pantalla de Networking con la IP añadida, la casilla marcada y guardado.

![alt text](img/evidencia_1_3_configuracion_red_firewall.png)

---

## Fase 2. Crear el modelo relacional

Modelo: `Clientes 1─N Ventas`, `Productos 1─N Ventas`, `Tiendas 1─N Ventas`.
Granularidad de `Ventas`: una fila = una línea de factura (`NumeroFactura` + `LineaFactura`).

### Paso 2.1 Conectarse al Query editor
1. Abrir `sqldb-ventas` → **Query editor (preview)**.
2. SQL authentication: login `practica` + contraseña → **Connect**.
3. **New Query** y ejecutar la prueba:

```sql
SELECT
    DB_NAME() AS BaseDeDatos,
    ORIGINAL_LOGIN() AS UsuarioConectado;
```

Resultado esperado: `sqldb-ventas` / `practica`.

📸 **EVIDENCIA 2.1:** resultado de la consulta de prueba.

![alt text](img/evidencia_2_1_consulta_conexion_sql.png)


### Paso 2.2 Ejecutar el script completo
Borra la consulta de prueba, pega el script del **Anexo A** y pulsa **Run**.
⚠️ El script elimina las tablas de la práctica si ya existen.

Crea: `dbo.Clientes`, `dbo.Productos`, `dbo.Tiendas`, `dbo.Ventas`, el esquema `etl`, la vista `etl.vw_ventas_extraccion`, índices y datos de ejemplo.

📸 **EVIDENCIA 2.2:** ejecución del script finalizada sin errores.

![alt text](img/evidencia_2_2_script_sql_ejecutado.png)


### Paso 2.3 Validaciones
Ejecuta cada consulta y captura el resultado.

```sql
SELECT COUNT(*) AS Clientes FROM dbo.Clientes;     -- esperado: 10
SELECT COUNT(*) AS Productos FROM dbo.Productos;   -- esperado: 12
SELECT COUNT(*) AS Tiendas FROM dbo.Tiendas;       -- esperado: 4
SELECT COUNT(*) AS Ventas FROM dbo.Ventas;         -- esperado: 30
SELECT COUNT(*) AS FilasVista FROM etl.vw_ventas_extraccion;  -- esperado: 30
SELECT TOP (10) * FROM etl.vw_ventas_extraccion;
```

📸 **EVIDENCIA 2.3a:** recuentos de Clientes, Productos, Tiendas y Ventas.

![alt text](img/evidencia_2_3a_recuentos_tablas.png)

📸 **EVIDENCIA 2.3b:** `FilasVista = 30` y `TOP (10)` de la vista.

![alt text](img/evidencia_2_3b_filas_vista_sql.png)

Consultas de comprobación de importes:

```sql
SELECT Categoria, SUM(ImporteNeto) AS VentasNetas
FROM etl.vw_ventas_extraccion
GROUP BY Categoria
ORDER BY VentasNetas DESC;

SELECT NombreTienda, Canal,
       COUNT(DISTINCT NumeroFactura) AS NumeroFacturas,
       SUM(ImporteNeto) AS VentasNetas
FROM etl.vw_ventas_extraccion
GROUP BY NombreTienda, Canal
ORDER BY VentasNetas DESC;

SELECT ClienteId, NombreCliente,
       COUNT(DISTINCT NumeroFactura) AS NumeroFacturas,
       SUM(ImporteNeto) AS VentasNetas
FROM etl.vw_ventas_extraccion
GROUP BY ClienteId, NombreCliente
ORDER BY VentasNetas DESC;
```

📸 **EVIDENCIA 2.3c:** resultados de las tres consultas de importes.

![alt text](img/evidencia_2_3c_consultas_importes.png)

---

## Fase 3. Crear Azure Data Lake Storage Gen2

### Paso 3.1 Crear la cuenta de almacenamiento
1. Buscar **Storage accounts** → **Crear**.
2. Grupo de recursos `rg-practica1`; nombre `storageaccountpractica1`; misma región.
3. Primary service: Azure Blob Storage or Azure Data Lake Storage Gen2; Performance: Standard; Redundancia: LRS.
4. Pestaña **Advanced**: activar **Enable hierarchical namespace**. SFTP, cross-tenant replication y NFS v3 desactivados; Access tier: Hot.
5. **Review + create** → **Create** → **Go to resource**.

📸 **EVIDENCIA 3.1a:** pestaña Advanced con *hierarchical namespace* activado.

![alt text](img/evidencia_3_1a_espacio_nombres_jerarquico.png)

📸 **EVIDENCIA 3.1b:** cuenta de almacenamiento desplegada.

![alt text](img/evidencia_3_1b_cuenta_almacenamiento_creada.png)

### Paso 3.2 Crear el contenedor
1. **Storage browser → Blob containers → + Container**.
2. Name: `datalake`; Anonymous access level: Private.
3. **Create**.

📸 **EVIDENCIA 3.2:** contenedor `datalake` creado.

![alt text](img/evidencia_3_2_contenedor_datalake.png)

### Paso 3.3 Crear la estructura inicial
Dentro de `datalake` crear el directorio `raw` y dentro de él `ventas`.

```
datalake/
└── raw/
    └── ventas/
```

📸 **EVIDENCIA 3.3:** estructura `raw/ventas` visible.

![alt text](img/evidencia_3_3_estructura_raw_ventas.png)

---

## Fase 4. Crear Azure Data Factory

1. Buscar **Data factories** → **Create**.
2. Grupo de recursos `rg-practica1`; nombre `adf-practica1`; misma región; versión V2.
3. No es necesario configurar Git.
4. **Review + create** → **Create** → **Go to resource** → **Launch Studio**.

📸 **EVIDENCIA 4.1:** recurso `adf-practica1` desplegado.

![alt text](img/evidencia_4_1_data_factory_desplegado.png)

📸 **EVIDENCIA 4.2:** Data Factory Studio abierto.

![alt text](img/evidencia_4_2_data_factory_studio.png)

---

## Fase 5. Autorizar a Data Factory sobre ADLS Gen2

1. En otra pestaña, abrir `storageaccountpractica1` → **Access control (IAM)**.
2. **Add → Add role assignment**.
3. Rol: **Storage Blob Data Contributor** → Next.
4. Assign access to: **Managed identity** → **Select members**.
   - Subscription: Azure for Students
   - Managed identity: Data factory
   - Seleccionar `adf-practica1` (debe pasar a *Selected members*)
5. **Select** → **Review + assign** (dos veces).
6. Esperar 1–2 minutos a que se propague el permiso.

📸 **EVIDENCIA 5.1:** asignación del rol configurada.

![alt text](img/evidencia_5_1_asignacion_rol_adls.png)

📸 **EVIDENCIA 5.2:** `adf-practica1` listado con el rol *Storage Blob Data Contributor* en IAM → Role assignments.

![alt text](img/evidencia_5_2_rol_adf_en_iam.png)

---

## Fase 6. Linked Service de Azure SQL Database

En ADF Studio: **Manage → Linked services → New → Azure SQL Database → Continue**.

| Campo | Valor |
|---|---|
| Nombre | `ls_azure_sql_ventas` |
| Version | 2.0 |
| Account selection method | From Azure subscription |
| Server name | `server-practica1` |
| Database name | `sqldb-ventas` |
| Authentication type | SQL Authentication |
| User name | `practica` |
| Contraseña | la del servidor |
| Encrypt | Mandatory |
| Trust server certificate | desactivado |

Pulsar **Test connection**; si sale *Connection successful* → **Create**.

📸 **EVIDENCIA 6:** configuración con *Connection successful* (sin mostrar la contraseña).

![alt text](img/evidencia_6_linked_service_sql.png)

---

## Fase 7. Linked Service de ADLS Gen2

**Manage → Linked services → New → Azure Data Lake Storage Gen2 → Continue**.

| Campo | Valor |
|---|---|
| Nombre | `ls_adls_gen2` |
| Integration runtime | AutoResolveIntegrationRuntime |
| Authentication type | System Assigned Managed Identity |
| Account selection method | From Azure subscription |
| Azure subscription | Azure for Students |
| Storage account name | `storageaccountpractica1` |
| Test connection | To linked service |

**Test connection** → *Connection successful* → **Create**.
Después: **Validate all** → **Publish all** → esperar *Successfully published*.

📸 **EVIDENCIA 7a:** configuración con *Connection successful*.

![alt text](img/evidencia_7a_linked_service_adls.png)

📸 **EVIDENCIA 7b:** publicación correcta (*Successfully published*) y los dos Linked Services listados.

![alt text](img/evidencia_7b_linked_services_publicados.png)

---

## Fase 8. Dataset de origen

**Author → Factory Resources → + → Dataset → Azure SQL Database → Continue**.

| Campo | Valor |
|---|---|
| Name | `ds_sql_vw_ventas_extraccion` |
| Linked service | `ls_azure_sql_ventas` |
| Table name | `etl.vw_ventas_extraccion` |
| Import schema | From connection/store |

Después: **Preview data**, comprobar la pestaña **Schema**, **Validate all** y **Publish all**.

📸 **EVIDENCIA 8a:** *Preview data* con filas de la vista.

![alt text](img/evidencia_8a_preview_dataset_origen.png)

📸 **EVIDENCIA 8b:** pestaña Schema con las columnas importadas.

![alt text](img/evidencia_8b_schema_dataset_origen.png)

📸 **EVIDENCIA 8c:** *Publishing complete*.

![alt text](img/evidencia_8c_dataset_publicado.png)

---

## Fase 9. Dataset de destino (CSV en ADLS Gen2)

**Author → + → Dataset → Azure Data Lake Storage Gen2 → Continue → DelimitedText → Continue**.

**Set properties:**
- Name: `ds_adls_raw_ventas_csv`
- Linked service: `ls_adls_gen2`
- File system: `datalake`; Directory y File name: vacíos
- **First row as header:** activado
- Import schema: **None**

**Parameters** (pestaña del dataset):

| Nombre | Tipo |
|---|---|
| `pDirectorio` | String |
| `pArchivo` | String |

**Connection:**
```
Directory: @dataset().pDirectorio
File:      @dataset().pArchivo
```

Finalmente **Validate all** → **Publish all**.

📸 **EVIDENCIA 9a:** propiedades del dataset.

![alt text](img/evidencia_9a_propiedades_dataset_destino.png)

📸 **EVIDENCIA 9b:** parámetros `pDirectorio` y `pArchivo`.

![alt text](img/evidencia_9b_parametros_dataset_destino.png)

📸 **EVIDENCIA 9c:** pestaña Connection con el contenido dinámico.

![alt text](img/evidencia_9c_conexion_dataset_destino.png)
![alt text](img/evidencia_9c_contenido_dinamico_directorio.png)
![alt text](img/evidencia_9c_contenido_dinamico_archivo.png)

---

## Fase 10. Crear el pipeline

1. **Author → Pipelines → … → New pipeline**. Nombre: `pl_sql_ventas_to_adls_raw`.
2. Arrastrar **Copy data** al lienzo; en General, nombre: `cp_vw_ventas_to_raw`.

### Source
- Source dataset: `ds_sql_vw_ventas_extraccion`
- Query type: **Query**

```sql
SELECT
    *,
    SYSUTCDATETIME() AS FechaExtraccionUtc
FROM etl.vw_ventas_extraccion;
```

### Sink
- Sink dataset: `ds_adls_raw_ventas_csv`
- `pDirectorio` (Add dynamic content):

```
@concat(
    'raw/ventas/fecha_carga=',
    formatDateTime(utcNow(),'yyyy-MM-dd')
)
```

- `pArchivo` (Add dynamic content):

```
@concat(
    'ventas_',
    formatDateTime(utcNow(),'yyyyMMdd_HHmmss'),
    '.csv'
)
```

### Mapping
**Import schemas** y comprobar que aparece `FechaExtraccionUtc` junto a `VentaId`, `NumeroFactura`, `FechaVenta`, `NombreCliente`, `NombreProducto`, `Cantidad`, `ImporteNeto`, etc.

### Prueba
**Validate** → **Debug** → esperar *Status: Succeeded*. Después **Validate all** → **Publish all**.

📸 **EVIDENCIA 10a:** pipeline con la actividad Copy en el lienzo.

![alt text](img/evidencia_10a_pipeline_copy_data.png)

📸 **EVIDENCIA 10b:** pestaña Source con la consulta.

![alt text](img/evidencia_10b_consulta_source.png)

📸 **EVIDENCIA 10c:** pestaña Sink con los dos parámetros dinámicos.

![alt text](img/evidencia_10c_parametros_sink.png)

📸 **EVIDENCIA 10d:** pestaña Mapping con `FechaExtraccionUtc`.

![alt text](img/evidencia_10d_mapping_fecha_extraccion.png)

📸 **EVIDENCIA 10e:** ejecución Debug con *Succeeded*.

![alt text](img/evidencia_10e_debug_succeeded.png)

---

## Fase 11. Verificar el archivo en ADLS Gen2

1. Cuenta de almacenamiento → **Storage browser → Blob containers → datalake**.
2. Navegar a `raw/ventas/fecha_carga=AAAA-MM-DD/` y comprobar que existe `ventas_AAAAMMDD_HHMMSS.csv`.
3. Abrirlo (**View/Edit**) o descargarlo y verlo en Excel/VS Code.
4. Comprobar: tiene encabezados, 30 filas de datos, los identificadores coinciden con Azure SQL, los importes son correctos y incluye `FechaExtraccionUtc`.

📸 **EVIDENCIA 11a:** ruta con el archivo generado.

![alt text](img/evidencia_11a_archivo_csv_en_adls.png)

📸 **EVIDENCIA 11b:** contenido del CSV (cabecera + filas).

![alt text](img/evidencia_11b_contenido_csv.png)

### Validación origen ↔ destino

| Comprobación | Esperado | Resultado obtenido |
|---|---|---|
| Filas en la vista SQL (`COUNT(*)`) | 30 | ____ |
| Copy activity: *Rows read* | 30 | ____ |
| Copy activity: *Rows copied* | 30 | ____ |
| CSV: filas de datos (sin cabecera) | 30 | ____ |

📸 **EVIDENCIA 11c:** detalle de la actividad Copy con *Rows read* y *Rows copied*.

![alt text](img/evidencia_11c_filas_copy_activity.png)

---

## Fase 12. Trigger programado y monitorización

### Crear el trigger
1. Abrir el pipeline → **Add trigger → New/Edit**.
2. Tipo **Schedule**:
   - Nombre: `trg_diario_ventas`
   - Frecuencia: cada 1 día
   - Hora: 02:00
   - Zona horaria: la indicada para el curso
3. **OK** (dos veces) → **Publish all → Publish**.
4. Comprobar en **Manage → Triggers** que el estado es *Started*.

📸 **EVIDENCIA 12a:** configuración del trigger.

![alt text](img/evidencia_12a_configuracion_trigger.png)

📸 **EVIDENCIA 12b:** trigger publicado en Manage → Triggers.

![alt text](img/evidencia_12b_trigger_publicado.png)

### Monitorización
- **Monitor → Pipeline runs → pestaña Triggered** (las ejecuciones de Debug aparecen en la pestaña Debug).
- **Monitor → Trigger runs** para ver el trigger `trg_diario_ventas`.
- Si hace falta probar sin esperar: **Add trigger → Trigger now**.

📸 **EVIDENCIA 12c:** ejecución en Monitor (Pipeline runs o Trigger runs) con *Succeeded*.

![alt text](img/evidencia_12c_monitorizacion_succeeded.png)

---

## Conclusiones y observaciones

- **Dificultades encontradas / errores resueltos:**
  _________________________________________________

- **Por qué se usa una vista desnormalizada en `raw`:** en esta práctica la vista solo une y proyecta columnas, sin agregar, filtrar ni aplicar reglas de negocio. En una arquitectura empresarial estricta, `raw` conservaría las tablas de origen por separado (`raw/clientes`, `raw/productos`, `raw/tiendas`, `raw/ventas`) y las uniones se harían en una capa *silver*.

- **Carga completa vs. incremental:** se usa carga completa porque solo hay 30 filas y se facilita la validación. La columna `FechaModificacion` permitiría una carga incremental con un *watermark*.

- **Seguridad:** para el laboratorio se usa autenticación SQL y *Allow Azure services*; en producción se usarían redes privadas, endpoints privados, identidad administrada y Azure Key Vault.

---

## Anexo A. Script SQL completo

```sql
SET NOCOUNT ON;

/* 1. ELIMINACIÓN DE OBJETOS PREVIOS */
IF OBJECT_ID(N'etl.vw_ventas_extraccion', N'V') IS NOT NULL
    DROP VIEW etl.vw_ventas_extraccion;
IF OBJECT_ID(N'dbo.Ventas', N'U') IS NOT NULL DROP TABLE dbo.Ventas;
IF OBJECT_ID(N'dbo.Clientes', N'U') IS NOT NULL DROP TABLE dbo.Clientes;
IF OBJECT_ID(N'dbo.Productos', N'U') IS NOT NULL DROP TABLE dbo.Productos;
IF OBJECT_ID(N'dbo.Tiendas', N'U') IS NOT NULL DROP TABLE dbo.Tiendas;

/* 2. ESQUEMA DE EXTRACCIÓN */
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = N'etl')
BEGIN
    EXEC(N'CREATE SCHEMA etl AUTHORIZATION dbo;');
END;

/* 3. CLIENTES */
CREATE TABLE dbo.Clientes
(
    ClienteId       INT IDENTITY(1,1) NOT NULL,
    Nombre          NVARCHAR(80) NOT NULL,
    Apellidos       NVARCHAR(120) NOT NULL,
    Email           NVARCHAR(255) NOT NULL,
    Ciudad          NVARCHAR(80) NOT NULL,
    Provincia       NVARCHAR(80) NOT NULL,
    Pais            CHAR(2) NOT NULL
        CONSTRAINT DF_Clientes_Pais DEFAULT ('ES'),
    FechaAlta       DATE NOT NULL
        CONSTRAINT DF_Clientes_FechaAlta
        DEFAULT (CONVERT(DATE, SYSUTCDATETIME())),
    Activo          BIT NOT NULL
        CONSTRAINT DF_Clientes_Activo DEFAULT (1),
    FechaCreacion   DATETIME2(0) NOT NULL
        CONSTRAINT DF_Clientes_FechaCreacion
        DEFAULT (SYSUTCDATETIME()),
    CONSTRAINT PK_Clientes PRIMARY KEY (ClienteId),
    CONSTRAINT UQ_Clientes_Email UNIQUE (Email)
);

/* 4. PRODUCTOS */
CREATE TABLE dbo.Productos
(
    ProductoId      INT IDENTITY(1,1) NOT NULL,
    SKU             NVARCHAR(30) NOT NULL,
    NombreProducto  NVARCHAR(150) NOT NULL,
    Categoria       NVARCHAR(80) NOT NULL,
    PrecioLista     DECIMAL(12,2) NOT NULL,
    Activo          BIT NOT NULL
        CONSTRAINT DF_Productos_Activo DEFAULT (1),
    FechaCreacion   DATETIME2(0) NOT NULL
        CONSTRAINT DF_Productos_FechaCreacion
        DEFAULT (SYSUTCDATETIME()),
    CONSTRAINT PK_Productos PRIMARY KEY (ProductoId),
    CONSTRAINT UQ_Productos_SKU UNIQUE (SKU),
    CONSTRAINT CK_Productos_PrecioLista CHECK (PrecioLista >= 0)
);

/* 5. TIENDAS */
CREATE TABLE dbo.Tiendas
(
    TiendaId        INT IDENTITY(1,1) NOT NULL,
    CodigoTienda    NVARCHAR(20) NOT NULL,
    NombreTienda    NVARCHAR(120) NOT NULL,
    Ciudad          NVARCHAR(80) NOT NULL,
    Provincia       NVARCHAR(80) NOT NULL,
    Canal           NVARCHAR(20) NOT NULL,
    Activa          BIT NOT NULL
        CONSTRAINT DF_Tiendas_Activa DEFAULT (1),
    FechaCreacion   DATETIME2(0) NOT NULL
        CONSTRAINT DF_Tiendas_FechaCreacion
        DEFAULT (SYSUTCDATETIME()),
    CONSTRAINT PK_Tiendas PRIMARY KEY (TiendaId),
    CONSTRAINT UQ_Tiendas_Codigo UNIQUE (CodigoTienda),
    CONSTRAINT CK_Tiendas_Canal CHECK (Canal IN (N'Física', N'Online'))
);

/* 6. VENTAS (una fila = una línea de factura) */
CREATE TABLE dbo.Ventas
(
    VentaId             BIGINT IDENTITY(1,1) NOT NULL,
    NumeroFactura       NVARCHAR(30) NOT NULL,
    LineaFactura        SMALLINT NOT NULL,
    FechaVenta          DATETIME2(0) NOT NULL,
    ClienteId           INT NOT NULL,
    ProductoId          INT NOT NULL,
    TiendaId            INT NOT NULL,
    Cantidad            SMALLINT NOT NULL,
    PrecioUnitario      DECIMAL(12,2) NOT NULL,
    DescuentoPct        DECIMAL(5,2) NOT NULL
        CONSTRAINT DF_Ventas_Descuento DEFAULT (0),
    ImporteBruto AS
    (
        CONVERT(DECIMAL(14,2), Cantidad * PrecioUnitario)
    ) PERSISTED,
    ImporteDescuento AS
    (
        CONVERT(DECIMAL(14,2),
            Cantidad * PrecioUnitario * (DescuentoPct / 100.0))
    ) PERSISTED,
    ImporteNeto AS
    (
        CONVERT(DECIMAL(14,2),
            Cantidad * PrecioUnitario * (1 - DescuentoPct / 100.0))
    ) PERSISTED,
    MetodoPago         NVARCHAR(30) NOT NULL,
    EstadoVenta        NVARCHAR(20) NOT NULL
        CONSTRAINT DF_Ventas_Estado DEFAULT (N'Completada'),
    FechaCreacion      DATETIME2(0) NOT NULL
        CONSTRAINT DF_Ventas_FechaCreacion
        DEFAULT (SYSUTCDATETIME()),
    FechaModificacion  DATETIME2(0) NOT NULL
        CONSTRAINT DF_Ventas_FechaModificacion
        DEFAULT (SYSUTCDATETIME()),
    CONSTRAINT PK_Ventas PRIMARY KEY (VentaId),
    CONSTRAINT UQ_Ventas_FacturaLinea UNIQUE (NumeroFactura, LineaFactura),
    CONSTRAINT FK_Ventas_Clientes FOREIGN KEY (ClienteId)
        REFERENCES dbo.Clientes (ClienteId),
    CONSTRAINT FK_Ventas_Productos FOREIGN KEY (ProductoId)
        REFERENCES dbo.Productos (ProductoId),
    CONSTRAINT FK_Ventas_Tiendas FOREIGN KEY (TiendaId)
        REFERENCES dbo.Tiendas (TiendaId),
    CONSTRAINT CK_Ventas_LineaFactura CHECK (LineaFactura > 0),
    CONSTRAINT CK_Ventas_Cantidad CHECK (Cantidad > 0),
    CONSTRAINT CK_Ventas_PrecioUnitario CHECK (PrecioUnitario >= 0),
    CONSTRAINT CK_Ventas_Descuento CHECK (DescuentoPct BETWEEN 0 AND 100),
    CONSTRAINT CK_Ventas_MetodoPago
        CHECK (MetodoPago IN (N'Tarjeta', N'Efectivo', N'Transferencia', N'PayPal')),
    CONSTRAINT CK_Ventas_Estado
        CHECK (EstadoVenta IN (N'Completada', N'Cancelada', N'Devuelta'))
);

/* 7. ÍNDICES */
CREATE INDEX IX_Ventas_FechaVenta ON dbo.Ventas (FechaVenta);
CREATE INDEX IX_Ventas_ClienteId ON dbo.Ventas (ClienteId);
CREATE INDEX IX_Ventas_ProductoId ON dbo.Ventas (ProductoId);
CREATE INDEX IX_Ventas_TiendaId ON dbo.Ventas (TiendaId);
CREATE INDEX IX_Ventas_FechaModificacion ON dbo.Ventas (FechaModificacion);

/* 8. DATOS DE CLIENTES */
INSERT INTO dbo.Clientes (Nombre, Apellidos, Email, Ciudad, Provincia, Pais, FechaAlta)
VALUES
(N'Ana',    N'López Martín',    N'ana.lopez@example.com',       N'Madrid',     N'Madrid',     'ES', '2025-10-10'),
(N'Carlos', N'García Pérez',    N'carlos.garcia@example.com',   N'Barcelona',  N'Barcelona',  'ES', '2025-10-15'),
(N'Lucía',  N'Martínez Ruiz',   N'lucia.martinez@example.com',  N'Valencia',   N'Valencia',   'ES', '2025-11-03'),
(N'Diego',  N'Sánchez Moreno',  N'diego.sanchez@example.com',   N'Sevilla',    N'Sevilla',    'ES', '2025-11-11'),
(N'Marta',  N'Ruiz Fernández',  N'marta.ruiz@example.com',      N'Bilbao',     N'Bizkaia',    'ES', '2025-12-01'),
(N'Javier', N'Torres Gómez',    N'javier.torres@example.com',   N'Zaragoza',   N'Zaragoza',   'ES', '2025-12-14'),
(N'Elena',  N'Navarro Gil',     N'elena.navarro@example.com',   N'Alicante',   N'Alicante',   'ES', '2026-01-05'),
(N'Pablo',  N'Romero Díaz',     N'pablo.romero@example.com',    N'Málaga',     N'Málaga',     'ES', '2026-01-17'),
(N'Sofía',  N'Díaz Ortega',     N'sofia.diaz@example.com',      N'Valladolid', N'Valladolid', 'ES', '2026-02-08'),
(N'Miguel', N'Castillo Molina', N'miguel.castillo@example.com', N'Murcia',     N'Murcia',     'ES', '2026-02-20');

/* 9. DATOS DE PRODUCTOS */
INSERT INTO dbo.Productos (SKU, NombreProducto, Categoria, PrecioLista)
VALUES
(N'P001', N'Portátil Pro 15',        N'Informática',    1049.90),
(N'P002', N'Monitor 27 pulgadas',    N'Informática',     239.90),
(N'P003', N'Teclado mecánico',       N'Accesorios',       49.90),
(N'P004', N'Ratón inalámbrico',      N'Accesorios',       24.90),
(N'P005', N'Auriculares Bluetooth',  N'Audio',            79.90),
(N'P006', N'Webcam Full HD',         N'Accesorios',       69.90),
(N'P007', N'Silla ergonómica',       N'Mobiliario',      189.00),
(N'P008', N'Mesa de oficina',        N'Mobiliario',      249.00),
(N'P009', N'Disco SSD 1 TB',         N'Almacenamiento',   89.90),
(N'P010', N'Router Wi-Fi 6',         N'Redes',           119.90),
(N'P011', N'Tablet 10 pulgadas',     N'Movilidad',       399.00),
(N'P012', N'Impresora multifunción', N'Impresión',       179.90);

/* 10. DATOS DE TIENDAS */
INSERT INTO dbo.Tiendas (CodigoTienda, NombreTienda, Ciudad, Provincia, Canal)
VALUES
(N'T001', N'Madrid Centro',      N'Madrid',    N'Madrid',    N'Física'),
(N'T002', N'Barcelona Diagonal', N'Barcelona', N'Barcelona', N'Física'),
(N'T003', N'Valencia Centro',    N'Valencia',  N'Valencia',  N'Física'),
(N'T004', N'Tienda Online',      N'Madrid',    N'Madrid',    N'Online');

/* 11. DATOS DE VENTAS (30 líneas, abril-junio 2026) */
INSERT INTO dbo.Ventas
(NumeroFactura, LineaFactura, FechaVenta, ClienteId, ProductoId, TiendaId,
 Cantidad, PrecioUnitario, DescuentoPct, MetodoPago, EstadoVenta)
VALUES
(N'F-2026-0001', 1, '2026-04-01T10:15:00',  1,  1, 1, 1,  999.90,  5.00, N'Tarjeta',       N'Completada'),
(N'F-2026-0001', 2, '2026-04-01T10:15:00',  1,  3, 1, 1,   49.90,  0.00, N'Tarjeta',       N'Completada'),
(N'F-2026-0002', 1, '2026-04-04T12:30:00',  2,  2, 2, 2,  229.90, 10.00, N'Tarjeta',       N'Completada'),
(N'F-2026-0003', 1, '2026-04-08T18:20:00',  3,  4, 4, 2,   24.90,  0.00, N'PayPal',        N'Completada'),
(N'F-2026-0003', 2, '2026-04-08T18:20:00',  3,  5, 4, 1,   79.90,  0.00, N'PayPal',        N'Completada'),
(N'F-2026-0004', 1, '2026-04-12T11:45:00',  4,  7, 3, 1,  189.00,  5.00, N'Tarjeta',       N'Completada'),
(N'F-2026-0005', 1, '2026-04-17T09:10:00',  5, 11, 4, 1,  399.00,  0.00, N'Transferencia', N'Completada'),
(N'F-2026-0005', 2, '2026-04-17T09:10:00',  5,  6, 4, 1,   69.90,  0.00, N'Transferencia', N'Completada'),
(N'F-2026-0006', 1, '2026-04-22T17:05:00',  6,  9, 1, 2,   89.90, 10.00, N'Efectivo',      N'Completada'),
(N'F-2026-0007', 1, '2026-04-27T13:40:00',  7, 10, 2, 1,  119.90,  0.00, N'Tarjeta',       N'Completada'),
(N'F-2026-0007', 2, '2026-04-27T13:40:00',  7,  3, 2, 2,   49.90,  0.00, N'Tarjeta',       N'Completada'),
(N'F-2026-0008', 1, '2026-05-02T16:25:00',  8,  8, 3, 1,  249.00,  5.00, N'Tarjeta',       N'Completada'),
(N'F-2026-0009', 1, '2026-05-06T20:15:00',  9, 12, 4, 1,  179.90, 15.00, N'PayPal',        N'Completada'),
(N'F-2026-0010', 1, '2026-05-10T10:00:00', 10,  2, 1, 1,  229.90,  0.00, N'Efectivo',      N'Completada'),
(N'F-2026-0010', 2, '2026-05-10T10:00:00', 10,  4, 1, 1,   24.90,  0.00, N'Efectivo',      N'Completada'),
(N'F-2026-0011', 1, '2026-05-15T12:50:00',  1,  5, 2, 2,   79.90, 10.00, N'Tarjeta',       N'Completada'),
(N'F-2026-0012', 1, '2026-05-19T19:30:00',  2,  6, 4, 1,   69.90,  0.00, N'PayPal',        N'Completada'),
(N'F-2026-0012', 2, '2026-05-19T19:30:00',  2,  9, 4, 1,   89.90,  0.00, N'PayPal',        N'Completada'),
(N'F-2026-0013', 1, '2026-05-24T11:20:00',  3, 11, 3, 1,  399.00,  5.00, N'Tarjeta',       N'Completada'),
(N'F-2026-0014', 1, '2026-05-29T15:10:00',  4,  1, 1, 1, 1049.90, 10.00, N'Tarjeta',       N'Completada'),
(N'F-2026-0014', 2, '2026-05-29T15:10:00',  4, 10, 1, 1,  119.90,  0.00, N'Tarjeta',       N'Completada'),
(N'F-2026-0015', 1, '2026-06-03T13:35:00',  5,  7, 2, 2,  189.00,  5.00, N'Transferencia', N'Completada'),
(N'F-2026-0016', 1, '2026-06-07T18:10:00',  6, 12, 4, 1,  179.90,  0.00, N'PayPal',        N'Completada'),
(N'F-2026-0016', 2, '2026-06-07T18:10:00',  6,  3, 4, 1,   49.90,  0.00, N'PayPal',        N'Completada'),
(N'F-2026-0017', 1, '2026-06-11T10:45:00',  7,  8, 3, 1,  249.00, 10.00, N'Tarjeta',       N'Completada'),
(N'F-2026-0018', 1, '2026-06-14T12:20:00',  8,  2, 2, 2,  239.90,  5.00, N'Tarjeta',       N'Completada'),
(N'F-2026-0018', 2, '2026-06-14T12:20:00',  8,  4, 2, 2,   24.90,  0.00, N'Tarjeta',       N'Completada'),
(N'F-2026-0019', 1, '2026-06-18T09:40:00',  9,  9, 1, 3,   89.90, 15.00, N'Efectivo',      N'Completada'),
(N'F-2026-0020', 1, '2026-06-20T21:05:00', 10,  5, 4, 1,   79.90,  0.00, N'PayPal',        N'Completada'),
(N'F-2026-0020', 2, '2026-06-20T21:05:00', 10,  6, 4, 1,   69.90,  0.00, N'PayPal',        N'Completada');

/* 12. VISTA DE EXTRACCIÓN */
EXEC(N'
CREATE OR ALTER VIEW etl.vw_ventas_extraccion
AS
SELECT
    v.VentaId, v.NumeroFactura, v.LineaFactura, v.FechaVenta,
    v.ClienteId,
    CONCAT(c.Nombre, N'' '', c.Apellidos) AS NombreCliente,
    c.Email AS EmailCliente,
    c.Ciudad AS CiudadCliente,
    c.Provincia AS ProvinciaCliente,
    c.Pais AS PaisCliente,
    v.ProductoId, p.SKU, p.NombreProducto, p.Categoria,
    v.TiendaId, t.CodigoTienda, t.NombreTienda, t.Canal,
    t.Ciudad AS CiudadTienda,
    t.Provincia AS ProvinciaTienda,
    v.Cantidad, v.PrecioUnitario, v.DescuentoPct,
    v.ImporteBruto, v.ImporteDescuento, v.ImporteNeto,
    v.MetodoPago, v.EstadoVenta, v.FechaCreacion, v.FechaModificacion
FROM dbo.Ventas AS v
INNER JOIN dbo.Clientes AS c ON v.ClienteId = c.ClienteId
INNER JOIN dbo.Productos AS p ON v.ProductoId = p.ProductoId
INNER JOIN dbo.Tiendas AS t ON v.TiendaId = t.TiendaId;
');

/* 13. VALIDACIONES */
SELECT N'Clientes' AS Entidad, COUNT(*) AS NumeroRegistros FROM dbo.Clientes
UNION ALL SELECT N'Productos', COUNT(*) FROM dbo.Productos
UNION ALL SELECT N'Tiendas', COUNT(*) FROM dbo.Tiendas
UNION ALL SELECT N'Ventas', COUNT(*) FROM dbo.Ventas;

SELECT TOP (20) * FROM etl.vw_ventas_extraccion ORDER BY VentaId;
```

---

## Anexo B. Lista de comprobación final

- [ ] Grupo de recursos `rg-practica1`
- [ ] Azure SQL Database `sqldb-ventas` y firewall configurado
- [ ] Script ejecutado: 10 / 12 / 4 / 30 filas y vista con 30 filas
- [ ] Cuenta ADLS Gen2 con espacio de nombres jerárquico, contenedor `datalake`, carpetas `raw/ventas`
- [ ] Data Factory `adf-practica1` con rol *Storage Blob Data Contributor*
- [ ] Linked Services `ls_azure_sql_ventas` y `ls_adls_gen2` con *Connection successful*
- [ ] Datasets de origen y destino publicados
- [ ] Pipeline `pl_sql_ventas_to_adls_raw` con Debug *Succeeded* y publicado
- [ ] CSV verificado (cabecera + 30 filas + `FechaExtraccionUtc`)
- [ ] Trigger `trg_diario_ventas` publicado y en estado *Started*
- [ ] Todas las capturas pegadas y sin contraseñas visibles


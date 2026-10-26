# Data Warehouse — `dwh_project`

Proyecto de un almacén de datos desarrollado con **Microsoft SQL Server**. El flujo
implementa una arquitectura por capas:

```text
Fuentes CSV → Bronze → Silver → Gold
```

- **Bronze**: réplica de los datos de origen sin transformar.
- **Silver**: datos limpiados, tipados y estandarizados.
- **Gold**: modelo dimensional en estrella con dimensiones y tabla de hechos.

## Autor

**Victor Perez**

## Estructura del proyecto

```text
dwh_project/
├── datasets/
│   ├── source_crm/
│   │   ├── cust_info.csv
│   │   ├── prd_info.csv
│   │   └── sales_details.csv
│   └── source_erp/
│       ├── CUST_AZ12.csv
│       ├── LOC_A101.csv
│       └── PX_CAT_G1V2.csv
├── docs/
│   ├── img/                       # Capturas y material gráfico
│   └── practica12.md              # Documentación detallada del proyecto
├── scripts/
│   ├── init_database.sql           # Crea DataWarehouse y sus esquemas
│   ├── bronze/
│   │   ├── ddl_bronze.sql         # Tablas de la capa Bronze
│   │   └── proc_load_bronze.sql   # Procedimiento bronze.load_bronze
│   ├── silver/
│   │   ├── ddl_silver.sql         # Tablas de la capa Silver
│   │   └── proc_load_silver.sql   # Procedimiento silver.load_silver
│   └── gold/
│       └── ddl_gold.sql            # Vistas del modelo dimensional
├── tests/
│   ├── quality_checks_silver.sql  # Controles de calidad de Silver
│   └── quality_checks_gold.sql    # Controles de calidad de Gold
└── README.md
```

## Requisitos

- Windows.
- Microsoft SQL Server con permisos para crear y eliminar la base de datos
  `DataWarehouse`.
- SQL Server Management Studio (SSMS) o Azure Data Studio.
- Permisos de lectura para la cuenta del servicio de SQL Server sobre la carpeta
  `datasets`.
- Los archivos CSV incluidos en `datasets/source_crm` y `datasets/source_erp`.

## Preparación

Los procedimientos de carga utilizan estas rutas:

```text
C:\sql\dwh_project\datasets\source_crm\cust_info.csv
C:\sql\dwh_project\datasets\source_crm\prd_info.csv
C:\sql\dwh_project\datasets\source_crm\sales_details.csv
C:\sql\dwh_project\datasets\source_erp\loc_a101.csv
C:\sql\dwh_project\datasets\source_erp\cust_az12.csv
C:\sql\dwh_project\datasets\source_erp\px_cat_g1v2.csv
```

Si el proyecto se encuentra en otra ubicación, hay que actualizar las rutas
absolutas de `scripts/bronze/proc_load_bronze.sql` antes de ejecutar la carga.
Windows no distingue mayúsculas y minúsculas en los nombres de archivo, por lo
que los nombres de los CSV del ERP son compatibles con los nombres usados por
el procedimiento.

## Ejecución

Abrir cada script en SSMS y ejecutarlo contra la misma instancia de SQL Server,
respetando este orden:

### 1. Crear la base de datos y los esquemas

Ejecutar:

```text
scripts/init_database.sql
```

Este script crea la base de datos `DataWarehouse` y los esquemas `bronze`,
`silver` y `gold`.

> **Advertencia:** si `DataWarehouse` ya existe, el script la elimina y la
> vuelve a crear. Se perderán todos los datos almacenados en esa base de datos.

### 2. Crear las tablas Bronze

Con la base de datos `DataWarehouse` seleccionada, ejecutar:

```text
scripts/bronze/ddl_bronze.sql
```

### 3. Crear y ejecutar la carga Bronze

Ejecutar:

```text
scripts/bronze/proc_load_bronze.sql
```

Después, cargar los CSV con:

```sql
USE DataWarehouse;
GO

EXEC bronze.load_bronze;
GO
```

El procedimiento limpia las tablas Bronze antes de insertar los datos mediante
`BULK INSERT`.

### 4. Crear y cargar la capa Silver

Ejecutar:

```text
scripts/silver/ddl_silver.sql
scripts/silver/proc_load_silver.sql
```

Después, iniciar la transformación:

```sql
USE DataWarehouse;
GO

EXEC silver.load_silver;
GO
```

### 5. Crear la capa Gold

Ejecutar:

```text
scripts/gold/ddl_gold.sql
```

La capa Gold está formada por vistas que consultan Silver. No necesita una
carga independiente después de crear las vistas.

## Controles de calidad

Ejecutar los controles después de cargar Silver y crear Gold:

```text
tests/quality_checks_silver.sql
tests/quality_checks_gold.sql
```

Los controles de Silver comprueban, entre otros aspectos:

- claves nulas o duplicadas;
- espacios no deseados;
- valores estandarizados;
- fechas inválidas o fuera de rango;
- coherencia entre ventas, cantidades y precios.

Los controles de Gold comprueban la integridad de las dimensiones, las claves
subrogadas y las relaciones con la tabla de hechos.

## Objetos principales

La base de datos `DataWarehouse` contiene:

```text
bronze.crm_cust_info
bronze.crm_prd_info
bronze.crm_sales_details
bronze.erp_cust_az12
bronze.erp_loc_a101
bronze.erp_px_cat_g1v2

silver.crm_cust_info
silver.crm_prd_info
silver.crm_sales_details
silver.erp_cust_az12
silver.erp_loc_a101
silver.erp_px_cat_g1v2

gold.dim_customers
gold.dim_products
gold.fact_sales
```

## Documentación

La explicación completa del análisis, las transformaciones y las evidencias
visuales está en [docs/practica12.md](docs/practica12.md). Las capturas usadas
por esa documentación se encuentran en [docs/img](docs/img).

## Notas de ejecución

- Ejecutar todos los scripts en la misma instancia de SQL Server.
- Comprobar que el servicio de SQL Server puede leer la carpeta de los CSV;
  tener acceso desde SSMS no siempre implica que lo tenga el servicio.
- Si `BULK INSERT` produce un error de acceso, conceder permisos de lectura a
  la cuenta del servicio de SQL Server sobre `C:\sql\dwh_project\datasets`.
- Las cargas Bronze y Silver son repetibles: vuelcan el contenido anterior
  antes de cargar el nuevo lote.

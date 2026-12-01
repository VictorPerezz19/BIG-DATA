# Prácticas de Azure Data Engineering

**Autor:** Víctor Pérez

## Estructura del repositorio

```text
Practica20/
├── README.md
├── Ejercicio1/
│   ├── entrega_practica1_azure_adf.md
│   ├── img/
│   └── sql/
│       ├── 01_schema_y_datos.sql.sql
│       ├── 02_validaciones.sql
│       └── 03_extraccion_adf.sql
├── Ejercicio2/
│   ├── entrega_practica2_cosmosdb_adf.md
│   ├── img/
│   └── json/
│       └── eventos_web.json
└── Ejercicio3/
    ├── entrega_practica3_blob_adls.md
    ├── img/
    └── csv/
        ├── ventas_2020.csv
        ├── ventas_2021.csv
        └── ventas_2022.csv
```

## Índice

- [Prácticas de Azure Data Engineering](#prácticas-de-azure-data-engineering)
  - [Estructura del repositorio](#estructura-del-repositorio)
  - [Índice](#índice)
  - [Descripción](#descripción)
  - [Ejercicios incluidos](#ejercicios-incluidos)
  - [Arquitectura general](#arquitectura-general)
    - [Ejercicio 1](#ejercicio-1)
    - [Ejercicio 2](#ejercicio-2)
    - [Ejercicio 3](#ejercicio-3)
  - [Tecnologías utilizadas](#tecnologías-utilizadas)
  - [Requisitos previos](#requisitos-previos)
  - [Contenido de cada ejercicio](#contenido-de-cada-ejercicio)
    - [Ejercicio 1: Azure SQL Database](#ejercicio-1-azure-sql-database)
    - [Ejercicio 2: Azure Cosmos DB](#ejercicio-2-azure-cosmos-db)
    - [Ejercicio 3: Blob Storage a ADLS Gen2](#ejercicio-3-blob-storage-a-adls-gen2)
  - [Recursos y nombres utilizados](#recursos-y-nombres-utilizados)
  - [Seguridad](#seguridad)
  - [Validación](#validación)
  - [Cómo consultar la entrega](#cómo-consultar-la-entrega)
  - [Convenciones](#convenciones)
  - [Estado y entregables](#estado-y-entregables)

## Descripción

Este repositorio contiene tres prácticas sobre ingesta y transferencia de datos en Azure. Las prácticas cubren Azure SQL Database, Azure Cosmos DB for NoSQL, Azure Blob Storage, Azure Data Lake Storage Gen2 y Azure Data Factory.

Cada ejercicio incluye:

- Una guía de instalación y configuración en Markdown.
- Capturas numeradas y organizadas en una carpeta `img`.
- Scripts o datos de ejemplo utilizados en el ejercicio.
- Evidencias de creación, publicación, ejecución y monitorización.
- Comprobaciones de los datos entre origen y destino.

## Ejercicios incluidos

| Ejercicio | Título | Origen | Destino | Formato |
|---|---|---|---|---|
| [Ejercicio 1](Ejercicio1/entrega_practica1_azure_adf.md) | Azure SQL Database → Vista → ADF → ADLS Gen2 | SQL Database y vista `etl.vw_ventas_extraccion` | ADLS Gen2, zona `raw/ventas` | CSV |
| [Ejercicio 2](Ejercicio2/entrega_practica2_cosmosdb_adf.md) | Cosmos DB for NoSQL → ADF → ADLS Gen2 | Contenedor documental `eventos` | ADLS Gen2, zona `raw/eventos` | JSON Lines |
| [Ejercicio 3](Ejercicio3/entrega_practica3_blob_adls.md) | Blob Storage → ADLS Gen2 | Contenedor `historico/ventas` | ADLS Gen2, zona `raw/ventas/historico` | Binary |

## Arquitectura general

### Ejercicio 1

```text
Azure SQL Database
    └── Vista vw_ventas_extraccion
            │
            ▼
Azure Data Factory
    └── Linked Services
        ├── Azure SQL Database
        └── ADLS Gen2
            │
            ▼
ADLS Gen2
    └── datalake/raw/ventas/*.csv
```

### Ejercicio 2

```text
Azure Cosmos DB for NoSQL
    └── db-eventos/eventos
            │
            ▼
Azure Data Factory
    └── Copy data
            │
            ▼
ADLS Gen2
    └── datalake/raw/eventos/fecha_carga=AAAA-MM-DD/*.json
```

### Ejercicio 3

```text
Azure Blob Storage
    └── historico/ventas/*.csv
            │
            ▼
Azure Data Factory
    └── Copy Binary
            │
            ▼
ADLS Gen2
    └── datalake/raw/ventas/historico/
        └── fecha_carga=AAAA-MM-DD/
            └── ejecucion=AAAAMMDD_HHMMSS/
```

## Tecnologías utilizadas

- Microsoft Azure
- Azure for Students
- Azure SQL Database
- Azure Cosmos DB for NoSQL
- Azure Blob Storage
- Azure Data Lake Storage Gen2
- Azure Data Factory
- System-Assigned Managed Identity
- Azure Storage roles y control de acceso
- SQL
- JSON
- CSV
- Markdown

## Requisitos previos

- Suscripción activa de Azure for Students.
- Permisos suficientes para crear recursos y roles de acceso.
- Acceso al Azure Portal.
- Azure Data Factory Studio.
- Azure Data Studio o SQL Server Management Studio para el Ejercicio 1.
- Visual Studio Code o un editor compatible con Markdown y JSON.

## Contenido de cada ejercicio

### Ejercicio 1: Azure SQL Database

La entrega incluye:

- Creación del grupo de recursos, SQL Server y SQL Database.
- Configuración del firewall y de la conectividad.
- Creación del modelo relacional.
- Script de esquema, datos y validaciones.
- Vista `etl.vw_ventas_extraccion`.
- Linked Services de SQL y ADLS Gen2.
- Dataset origen, dataset destino y actividad Copy.
- CSV generado en la zona `raw/ventas`.
- Configuración y monitorización de un trigger diario.

### Ejercicio 2: Azure Cosmos DB

La entrega incluye:

- Creación de la cuenta de Cosmos DB for NoSQL.
- Base de datos `db-eventos` y contenedor `eventos`.
- Clave de partición `/usuario_id`.
- Carga de 30 documentos JSON.
- Consultas de validación y comprobación del esquema flexible.
- Configuración de ADLS Gen2 y Data Factory.
- Managed Identity y rol `Storage Blob Data Contributor`.
- Copia sin importación de esquema ni mapeo explícito.
- Archivo JSON Lines en formato `Set of objects`.
- Ruta particionada por `fecha_carga`.
- Trigger diario y monitorización.

### Ejercicio 3: Blob Storage a ADLS Gen2

La entrega incluye:

- Blob Storage estándar como origen.
- Tres archivos históricos CSV.
- ADLS Gen2 como destino.
- Contenedor `historico` y carpeta virtual `ventas`.
- Carpetas `raw/ventas/historico`.
- Linked Services con Managed Identity.
- Rol `Storage Blob Data Reader` en el origen.
- Rol `Storage Blob Data Contributor` en el destino.
- Dataset Binary en origen y destino.
- Copia sin transformación ni mapeo.
- Particionado por `fecha_carga` y `ejecucion`.
- Ejecución manual y monitorización.

## Recursos y nombres utilizados

| Recurso | Ejercicio 1 | Ejercicio 2 | Ejercicio 3 |
|---|---|---|---|
| Grupo de recursos | `rg-practica1` | `rg-practica2` | `rg-practica3` |
| Data Factory | `adf-practica1` | `adf-practica2-victor` | `adf-practica3` |
| Contenedor | `datalake` | `datalake` | `historico` / `datalake` |

Los nombres de los recursos globales que lo requieren deben usar un identificador único. En el Ejercicio 2 se utilizan los sufijos identificativos `cosmos-practica2-victor`, `storagepractica2victor` y `adf-practica2-victor` para evitar colisiones de nombres.

## Seguridad

- Los secretos visibles en las capturas deben estar ocultos o eliminados.
- Los Linked Services de ADLS Gen2 utilizan System-Assigned Managed Identity.
- Se evita almacenar claves de cuenta en pipelines y datasets.
- El Ejercicio 1 usa autenticación SQL para fines académicos.
- En un entorno real se recomienda Azure Key Vault, redes privadas, endpoints privados y el principio de mínimo privilegio.
- Los permisos deben limitarse al contenedor o directorio necesario siempre que sea posible.

## Validación

Cada entrega debe permitir comprobar:

- La creación correcta de los recursos en Azure.
- Que los Linked Services muestran `Connection successful`.
- Que los datasets están publicados.
- Que las actividades Copy finalizan con estado `Succeeded`.
- Que el número de filas o documentos de origen coincide con el destino.
- Que la ruta y el nombre del archivo generado son correctos.
- Que los archivos se encuentran en la zona `raw`.
- Que las ejecuciones aparecen correctamente en la monitorización.
- Que las capturas no muestran claves, contraseñas o secretos.

## Cómo consultar la entrega

1. Abrir este README para entender la estructura completa.
2. Entrar en el ejercicio deseado.
3. Leer el archivo Markdown correspondiente.
4. Consultar las evidencias dentro de la carpeta `img`.
5. Revisar los scripts, datos o archivos adicionales incluidos en `sql`, `json` o `csv`.
6. Comprobar la lista final incluida al final de cada documento.

## Convenciones

- Los nombres de recursos utilizados en Azure se mantienen en los documentos.
- Las rutas de Azure se representan mediante barra lateral.
- Las carpetas de evidencias se nombran en español o mediante nombres descriptivos en inglés.
- Las imágenes se organizan por fase y por el contenido mostrado.
- Los valores dinámicos se representan con expresiones como `@utcNow()` o `@dataset()`.
- Los campos JSON y las columnas SQL conservan los nombres usados en los datos originales.

## Estado y entregables

- [x] Ejercicio 1: Azure SQL Database.
- [x] Ejercicio 2: Azure Cosmos DB for NoSQL.
- [x] Ejercicio 3: Azure Blob Storage.
- [x] Documentación Markdown.
- [x] Capturas organizadas por ejercicio.
- [x] Scripts SQL.
- [x] Archivo JSON de eventos.
- [x] Archivos CSV históricos.
- [x] Validaciones origen/destino.

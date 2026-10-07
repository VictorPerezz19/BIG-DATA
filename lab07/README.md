# Laboratorio 07 - AdventureWorksDB

Proyecto de base de datos SQL desarrollado por **Víctor Pérez Martínez**. El proyecto utiliza `Microsoft.Build.Sql` para definir, compilar y desplegar una base de datos compatible con Azure SQL Database.

## Descripción

El proyecto contiene:

- La tabla `dbo.InventoryLog` para registrar cambios de inventario.
- El procedimiento almacenado `dbo.uspLogInventoryChange`.
- Un workflow de GitHub Actions para compilar y desplegar el proyecto en Azure SQL Database.
- La guía del laboratorio y las capturas del proceso.

## Requisitos

- [Git](https://git-scm.com/downloads)
- [.NET SDK 8.0 o superior](https://dotnet.microsoft.com/download/dotnet/8.0)
- [GitHub CLI](https://cli.github.com/) para configurar el repositorio y los secretos
- La plantilla `Microsoft.Build.Sql.Templates`
- Una cuenta de Azure con una base de datos SQL para el despliegue

Instala la plantilla SQL con:

```bash
dotnet new install Microsoft.Build.Sql.Templates
```

## Estructura del proyecto

```text
lab07/
├── AdventureWorksDB/
│   ├── .github/
│   │   └── workflows/
│   │       └── build-deploy.yml
│   ├── StoredProcedures/
│   │   └── uspLogInventoryChange.sql
│   ├── Tables/
│   │   └── InventoryLog.sql
│   ├── .gitignore
│   ├── AdventureWorksDB.sqlproj
│   └── README.md
├── img/
│   ├── verificar-herramientas.png
│   ├── compilar-proyecto.png
│   └── ...
├── lab07.md
├── lab07.pdf
└── README.md
```

Los directorios `bin/` y `obj/` se generan durante la compilación y no deben subirse al repositorio.

## Preparar el proyecto

Accede a la carpeta del proyecto:

```bash
cd AdventureWorksDB
```

Si necesitas crear un proyecto SQL desde cero:

```bash
dotnet new sqlproj -tp SqlAzureV12
```

## Compilar

Ejecuta el siguiente comando desde `AdventureWorksDB`:

```bash
dotnet build
```

La compilación genera el archivo:

```text
bin/Debug/AdventureWorksDB.dacpac
```

## Despliegue automático

El workflow [`build-deploy.yml`](AdventureWorksDB/.github/workflows/build-deploy.yml) se ejecuta cuando se hace `push` a la rama `main`. Sus pasos principales son:

1. Descargar el repositorio.
2. Configurar .NET 8.
3. Compilar el proyecto SQL.
4. Instalar `SqlPackage`.
5. Publicar el archivo `.dacpac` en Azure SQL Database.

Configura el secreto de conexión en GitHub:

```bash
gh secret set SQL_CONNECTION_STRING
```

Cuando se solicite, introduce la cadena de conexión ADO.NET de Azure SQL Database. No guardes contraseñas ni cadenas de conexión en el código fuente.

## Comprobar el despliegue

Puedes verificar la tabla y el procedimiento almacenado con:

```sql
SELECT TABLE_SCHEMA, TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_NAME = 'InventoryLog';

SELECT ROUTINE_SCHEMA, ROUTINE_NAME
FROM INFORMATION_SCHEMA.ROUTINES
WHERE ROUTINE_NAME = 'uspLogInventoryChange';
```

Para consultar las columnas de la tabla:

```sql
SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'InventoryLog'
ORDER BY ORDINAL_POSITION;
```

## Despliegue manual

Instala `SqlPackage`:

```bash
dotnet tool install -g microsoft.sqlpackage
```

Después de compilar, publica el `.dacpac` con una cadena de conexión:

```bash
sqlpackage /Action:Publish /SourceFile:AdventureWorksDB/bin/Debug/AdventureWorksDB.dacpac /TargetConnectionString:"<CADENA_DE_CONEXION>"
```

## Documentación

La guía completa del laboratorio está disponible en [`lab07.md`](lab07.md) y las capturas se encuentran en [`img/`](img).

## Limpieza

Elimina los recursos de Azure que ya no necesites para evitar costes. Para eliminar el repositorio de GitHub:

```bash
gh repo delete AdventureWorksDB --yes
```

## Autor

**Víctor Pérez Martínez**

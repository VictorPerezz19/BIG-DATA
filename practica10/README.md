# SonoraDB · Ejercicios de SQL Server

**Autor:** Victor Perez

Colección de ejercicios prácticos sobre la base de datos `SonoraDB`. El proyecto trabaja con consultas SQL, creación de tablas mediante `CTAS`, tablas temporales, procedimientos almacenados y triggers.

## Estructura del proyecto

```text
practica10/
├── README.md
├── CTAS.md
├── TempTables.md
├── StoredProcedures.md
├── Triggers.md
└── img/
    └── Capturas de las ejecuciones y resultados
```

### Documentos

- [`CTAS.md`](./CTAS.md): creación de tablas a partir de consultas (`CREATE TABLE AS SELECT` y variantes de SQL Server).
- [`TempTables.md`](./TempTables.md): tablas temporales locales y globales, variables de tabla y alcance por lotes.
- [`StoredProcedures.md`](./StoredProcedures.md): procedimientos almacenados, parámetros, valores de salida, errores, transacciones y cargas.
- [`Triggers.md`](./Triggers.md): triggers DML y DDL, tablas `inserted` y `deleted`, auditoría, transacciones y validaciones.
- [`img/`](./img/): capturas utilizadas en los ejercicios, con nombres descriptivos.

## Requisitos

- Microsoft SQL Server 2019 o una versión posterior.
- SQL Server Management Studio (SSMS) o Azure Data Studio.
- Acceso a una base de datos llamada `SonoraDB`.
- El esquema y los datos iniciales de SonoraDB proporcionados para la práctica.

La base de datos debe partir de estos datos de referencia:

- 9 artistas.
- 10 usuarios.
- 15 canciones.
- 43 reproducciones.
- El lote de altas del 23/09 disponible en la tabla de staging o buzón correspondiente.

Los ejercicios utilizan objetos y nombres del esquema `dbo`, por ejemplo:

`artistas`, `usuarios`, `canciones`, `reproducciones`, `generos` y `empleados`.

> Este repositorio no incluye el script de creación y carga inicial de `SonoraDB`. Hay que ejecutarlo antes de comenzar la práctica.

## Puesta en marcha

### 1. Preparar la base de datos

1. Inicia SQL Server.
2. Abre SSMS o Azure Data Studio.
3. Ejecuta el script inicial de SonoraDB proporcionado en clase.
4. Comprueba que la base de datos y las tablas principales existen:

```sql
USE SonoraDB;
GO

SELECT DB_NAME() AS base_de_datos;

SELECT
    (SELECT COUNT(*) FROM dbo.artistas) AS artistas,
    (SELECT COUNT(*) FROM dbo.usuarios) AS usuarios,
    (SELECT COUNT(*) FROM dbo.canciones) AS canciones,
    (SELECT COUNT(*) FROM dbo.reproducciones) AS reproducciones;
```

El punto de partida esperado es `9` artistas, `10` usuarios, `15` canciones y `43` reproducciones, salvo que el documento indique una preparación distinta.

### 2. Abrir un documento de ejercicios

Abre uno de los documentos `.md` y copia los bloques marcados como:

```sql
...sentencias SQL...
```

Pégalos en una ventana de consulta conectada a SQL Server y selecciona la base de datos `SonoraDB`.

También puedes añadir al principio de la ventana:

```sql
USE SonoraDB;
GO
```

### 3. Ejecutar los ejercicios

Se recomienda seguir este orden:

1. `CTAS.md`
2. `TempTables.md`
3. `StoredProcedures.md`
4. `Triggers.md`

Ejecuta cada ejercicio de forma independiente y revisa la salida esperada que aparece debajo del enunciado. Cuando un ejercicio pida ejecutar instrucciones “de una en una”, no ejecutes todo el bloque de una sola vez: respeta el orden indicado para poder observar los errores y los efectos de cada sentencia.

## Consideraciones importantes

### Separador `GO`

`GO` no es una instrucción del motor de SQL Server; es un separador de lotes reconocido por SSMS y Azure Data Studio. Por eso los scripts deben ejecutarse desde una de estas herramientas o desde otra herramienta que soporte `GO`.

### Estado de la base de datos

Algunos ejercicios crean objetos permanentes en `SonoraDB`, como:

- procedimientos almacenados `dbo.usp_*`;
- triggers;
- tablas de auditoría;
- tablas auxiliares de cargas.

Otros ejercicios modifican datos temporalmente y después piden restaurar el punto de partida. Ejecuta siempre las instrucciones de limpieza indicadas al final de cada ejercicio.

Para repetir la práctica desde cero, vuelve a ejecutar el script inicial de SonoraDB antes de empezar. No borres tablas o procedimientos manualmente sin comprobar antes qué ejercicio los necesita.

### Triggers activos

Algunos triggers se mantienen activos porque los utilizan ejercicios posteriores. En particular, el trigger de validación de la fecha de alta de las reproducciones se reutiliza en los ejercicios 9 y 12 de `Triggers.md`. Sigue las instrucciones del documento y no lo elimines antes de tiempo.

### Imágenes

Las imágenes se referencian desde los documentos con rutas relativas:

```text
img/nombre-descriptivo.png
```

Si se mueve un documento fuera de la carpeta del proyecto, las rutas de las capturas dejarán de funcionar y será necesario actualizarlas.

## Comprobación rápida

Después de preparar la base de datos, esta consulta permite verificar que la conexión apunta al entorno correcto:

```sql
USE SonoraDB;
GO

SELECT
    SUSER_SNAME() AS login_sql_server,
    USER_NAME() AS usuario_base_datos,
    DB_NAME() AS base_de_datos,
    @@VERSION AS version_sql_server;
```

Antes de entregar la práctica, comprueba que:

- los documentos Markdown se abren correctamente;
- las imágenes se muestran desde `img/`;
- los scripts se han ejecutado en `SonoraDB`;
- se han ejecutado las instrucciones de limpieza solicitadas;
- la base de datos queda en el estado indicado por cada ejercicio.

## Tecnologías

- T-SQL.
- Microsoft SQL Server.
- SQL Server Management Studio o Azure Data Studio.
- Markdown para la documentación y las respuestas.

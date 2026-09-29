# Lab04: Desarrollo T-SQL con Azure SQL y GitHub Copilot

Este proyecto documenta un laboratorio de desarrollo SQL asistido por GitHub Copilot. El trabajo utiliza una base de datos de ejemplo **AdventureWorksLT** alojada en Azure SQL y Visual Studio Code como entorno de desarrollo.

## Objetivos

- Provisionar una base de datos Azure SQL con AdventureWorksLT.
- Conectar Visual Studio Code con la base de datos mediante la extensión SQL Server.
- Configurar instrucciones personalizadas para GitHub Copilot.
- Generar un procedimiento almacenado y una vista con T-SQL.
- Comprender una vista existente que utiliza una CTE recursiva.
- Revisar y optimizar una consulta SQL.

## Requisitos

- Una cuenta de Azure con permisos para crear una base de datos SQL.
- Una cuenta de GitHub con acceso a GitHub Copilot.
- Visual Studio Code.
- Las extensiones:
  - **GitHub Copilot Chat**.
  - **SQL Server (mssql)**.
- Un servidor de Azure SQL configurado para permitir la conexión desde la IP del cliente.

## Base de datos

La práctica utiliza la base de datos de ejemplo **AdventureWorksLT**. Para reproducir el laboratorio:

1. Crea una base de datos Azure SQL llamada `AdventureWorksLT`.
2. Selecciona **Sample** en la opción **Use existing data**.
3. Configura un endpoint público.
4. Permite el acceso de los servicios de Azure y añade la IP del cliente actual.
5. Conecta Visual Studio Code utilizando autenticación SQL.

No guardes contraseñas, cadenas de conexión ni credenciales en este repositorio.

## Contenido del proyecto

| Archivo o carpeta | Descripción |
| --- | --- |
| [`Lab04.md`](Lab04.md) | Memoria del laboratorio con la explicación de las capturas. |
| [`usp_GetCustomerOrderSummary.sql`](usp_GetCustomerOrderSummary.sql) | Procedimiento que devuelve el resumen de pedidos de uno o todos los clientes. |
| [`vw_ProductSalesAnalysis.sql`](vw_ProductSalesAnalysis.sql) | Vista con métricas de ventas agrupadas por producto y categoría. |
| [`query_optimization.sql`](query_optimization.sql) | Consulta utilizada para analizar mejoras de estilo y rendimiento. |
| [`.github/copilot-instructions.md`](.github/copilot-instructions.md) | Reglas personalizadas para la generación de T-SQL con Copilot. |
| [`img/`](img/) | Capturas de pantalla utilizadas como evidencia del laboratorio. |
| [`Lab04.pdf`](Lab04.pdf) | Versión PDF de la memoria, si se necesita consultar o entregar en ese formato. |

## Objetos SQL desarrollados

### Procedimiento almacenado

`usp_GetCustomerOrderSummary` acepta el parámetro opcional `@CustomerID`. Si el parámetro es `NULL`, devuelve los datos de todos los clientes. El resultado incluye:

- Nombre del cliente.
- Número total de pedidos.
- Importe total de los pedidos.
- Fecha del último pedido.

El procedimiento utiliza `SET NOCOUNT ON`, nombres de esquema explícitos, agregaciones y control de errores mediante `TRY...CATCH`.

### Vista de análisis

`vw_ProductSalesAnalysis` resume las ventas de cada producto y muestra:

- Producto y categoría.
- Cantidad total vendida.
- Ingresos totales.
- Precio medio de venta.
- Número de pedidos que contienen el producto.

### Optimización de consultas

`query_optimization.sql` parte de una consulta con `SELECT *` y uniones implícitas. La revisión propone utilizar columnas explícitas, sintaxis ANSI `JOIN`, alias claros, filtros parametrizados y análisis del plan de ejecución.

## Convenciones de desarrollo

Las instrucciones de [`.github/copilot-instructions.md`](.github/copilot-instructions.md) establecen las siguientes reglas:

- Usar nombres PascalCase para tablas y columnas.
- Utilizar nombres `usp_ActionEntity` para procedimientos.
- Utilizar nombres `vw_EntityDescription` para vistas.
- Incluir el esquema en las referencias a objetos SQL.
- Evitar `SELECT *`.
- Utilizar `INNER JOIN` y `LEFT JOIN` explícitos.
- No incluir credenciales reales en el código.

## Ejecución

Los scripts pueden abrirse en Visual Studio Code y ejecutarse desde una conexión activa a Azure SQL. Ejecuta cada archivo en el contexto de la base de datos `AdventureWorksLT` y verifica los permisos antes de crear o modificar objetos.

El procedimiento y la vista se crean con `CREATE OR ALTER`, por lo que pueden volver a ejecutarse para actualizar su definición.

## Limpieza

Cuando ya no necesites los recursos, elimina el grupo de recursos de Azure que se creó para el laboratorio. También puedes cerrar la sesión de GitHub Copilot desde Visual Studio Code.

## Resultado

El laboratorio demuestra un flujo completo de desarrollo T-SQL asistido por IA: configuración de Azure SQL, conexión desde Visual Studio Code, generación de código con instrucciones personalizadas, explicación de SQL existente y optimización de consultas.

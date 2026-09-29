# Laboratorio 04: Desarrollo T-SQL con Azure SQL y GitHub Copilot

## Introducción

En este laboratorio he configurado una base de datos de Azure SQL y he preparado Visual Studio Code para trabajar con GitHub Copilot y la extensión SQL Server (mssql). Después he utilizado Copilot para crear objetos T-SQL siguiendo unas instrucciones personalizadas, comprender una vista existente y mejorar una consulta con problemas de estilo y rendimiento.

## 1. Provisionamiento de Azure SQL Database

![Revisión de la configuración de Azure SQL Database](img/01-azure-sql-configuracion.png)

En la primera captura se muestra la página **Review + create** del portal de Azure. La configuración revisada corresponde a una base de datos llamada **AdventureWorksLT**, dentro de una suscripción y un grupo de recursos de Azure. También se observa que:

- El servidor se ha creado con autenticación SQL.
- El entorno de trabajo está configurado como **Development**.
- La redundancia del almacenamiento de copias de seguridad es local (**Locally-redundant backup storage**).
- Se permite el acceso de servicios de Azure y se ha añadido la dirección IP del cliente actual.
- En **Additional settings**, la opción **Use existing data** está establecida en **Sample**, por lo que se utiliza la base de datos de ejemplo AdventureWorksLT.

Esta revisión permite comprobar que los parámetros principales son correctos antes de crear el recurso.

## 2. Instalación de las extensiones de Visual Studio Code

![Extensión GitHub Copilot Chat](img/02-github-copilot-chat.png)

La segunda captura muestra la extensión **GitHub Copilot Chat**, publicada por GitHub. Esta extensión añade el panel de conversación desde el que se pueden realizar peticiones sobre código y recibir explicaciones o sugerencias de mejora.

![Extensión SQL Server (mssql)](img/03-sql-server-extension.png)

La tercera captura muestra la extensión **SQL Server (mssql)**, publicada por Microsoft. Esta extensión permite conectarse a SQL Server y Azure SQL desde Visual Studio Code, explorar los objetos de la base de datos y trabajar con archivos `.sql`.

![Cuenta de GitHub iniciada en Visual Studio Code](img/04-cuenta-github.png)

En la cuarta captura se ve la cuenta de GitHub iniciada en Visual Studio Code. Este paso confirma que Copilot está asociado a una cuenta con acceso al servicio.

## 3. Conexión con AdventureWorksLT

![Conexión a la base de datos desde SQL Server](img/05-conexion-azure-sql.png)

La quinta captura muestra el panel **SQL Server** con la conexión `victor` activa. Al expandir la conexión aparecen las carpetas de objetos de la base de datos, como **Tables**, **Views**, **Synonyms**, **Programmability**, **External Resources**, **Storage** y **Security**. Esto confirma que Visual Studio Code puede acceder a la base de datos y consultar su estructura.

## 4. Instrucciones personalizadas para Copilot

![Archivo copilot-instructions.md](img/06-instrucciones-copilot.png)

En la sexta captura se muestra el archivo `.github/copilot-instructions.md`. En él he definido las reglas que Copilot debe aplicar al generar T-SQL:

- Convenciones de nombres para tablas, columnas, procedimientos, vistas e índices.
- Uso de listas explícitas de columnas y prefijos de esquema.
- Uso de `INNER JOIN` y `LEFT JOIN` en lugar de sintaxis de unión implícita.
- Inclusión de `SET NOCOUNT ON` y bloques `TRY...CATCH` en procedimientos almacenados.
- Recomendaciones de seguridad, como utilizar consultas parametrizadas y no incluir credenciales.
- Inclusión de comentarios de cabecera y comentarios para la lógica compleja.

Estas instrucciones sirven como contexto permanente para que las respuestas de Copilot respeten un estilo T-SQL coherente.

## 5. Generación del procedimiento almacenado

![Generación de usp_GetCustomerOrderSummary con Copilot](img/07-procedimiento-copilot.png)

La séptima captura muestra Copilot Chat generando el procedimiento `usp_GetCustomerOrderSummary`. El procedimiento recibe el parámetro opcional `@CustomerID`; cuando es `NULL`, devuelve información de todos los clientes. El resultado incluye el nombre del cliente, el número total de pedidos, el importe total y la fecha del último pedido.

El código generado utiliza las tablas `SalesLT.Customer`, `SalesLT.SalesOrderHeader` y `SalesLT.SalesOrderDetail`. También incluye una agregación previa por pedido para evitar duplicar los importes al unir las líneas de detalle, una lista explícita de columnas, `SET NOCOUNT ON`, y control de errores mediante `TRY...CATCH` y `THROW`. El resultado final se guardó en `usp_GetCustomerOrderSummary.sql`.

## 6. Generación de la vista de análisis de ventas

![Generación de vw_ProductSalesAnalysis con Copilot](img/08-vista-copilot.png)

En la octava captura se observa la creación de `vw_ProductSalesAnalysis`. La vista resume el rendimiento de ventas de cada producto y devuelve:

- Nombre del producto y categoría.
- Cantidad total vendida mediante `SUM(OrderQty)`.
- Ingresos totales mediante `SUM(LineTotal)`.
- Precio medio de venta mediante `AVG(UnitPrice)`.
- Número de pedidos que contienen el producto mediante `COUNT(DISTINCT SalesOrderID)`.

La consulta utiliza las tablas del esquema `SalesLT`, aplica `INNER JOIN` para relacionar productos con sus detalles de pedido y `LEFT JOIN` para recuperar la categoría cuando existe. El código se guardó en `vw_ProductSalesAnalysis.sql` y fue validado sin errores.

## 7. Explicación de una vista existente y de una CTE recursiva

![Explicación de vGetAllCategories con Copilot](img/09-explicacion-cte.png)

La novena captura muestra la vista `SalesLT.vGetAllCategories` y la explicación proporcionada por Copilot. Esta vista obtiene las relaciones jerárquicas entre categorías de productos mediante una CTE recursiva llamada `CategoryCTE`.

La CTE funciona en dos partes:

1. La consulta ancla selecciona las categorías de nivel superior, que son las que tienen `ParentProductCategoryID IS NULL`.
2. La parte recursiva vuelve a unir `ProductCategory` con la propia CTE para localizar las categorías hijas cuyo padre coincide con una categoría ya encontrada.

La recursión continúa hasta recorrer todos los niveles disponibles. Finalmente, la consulta relaciona cada categoría hija con su categoría padre para mostrar los nombres de ambas. Esta explicación permite entender una consulta compleja sin tener que deducir individualmente el funcionamiento de cada bloque.

## 8. Optimización de una consulta

![Sugerencias de optimización de una consulta](img/10-optimizacion-consulta.png)

En la última captura se analiza la consulta almacenada en `query_optimization.sql`. La consulta original utiliza `SELECT *` y la sintaxis de unión implícita mediante varias tablas separadas por comas. Copilot propone una reescritura con:

- Columnas concretas en el `SELECT`, evitando devolver datos innecesarios.
- Sintaxis ANSI `INNER JOIN` con condiciones de unión explícitas.
- Una variable `@StartDate` para hacer más claro y reutilizable el filtro de fecha.
- Prefijos de esquema y alias legibles para cada tabla.
- Comparación del plan de ejecución y revisión de los índices antes de crear índices nuevos.

Estas mejoras hacen que la intención de la consulta sea más clara y pueden reducir el trabajo realizado por el motor, especialmente al devolver menos columnas y filtrar los pedidos por fecha de forma eficiente.

## Conclusión

He completado el flujo de trabajo del laboratorio: he creado una base de datos de ejemplo en Azure SQL, he configurado Visual Studio Code con las extensiones necesarias, he conectado el editor con la base de datos y he creado instrucciones personalizadas para Copilot. Además, he generado un procedimiento almacenado y una vista, he utilizado Copilot para explicar una CTE recursiva y he obtenido recomendaciones para optimizar una consulta T-SQL.

Los archivos SQL resultantes son:

- `usp_GetCustomerOrderSummary.sql`
- `vw_ProductSalesAnalysis.sql`
- `query_optimization.sql`
- `.github/copilot-instructions.md`
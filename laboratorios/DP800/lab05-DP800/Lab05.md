# Laboratorio 05: Implementar seguridad y cumplimiento con SQL

**Tiempo estimado:** 30 minutos

En este laboratorio se implementan dos controles de seguridad en Azure SQL Database:

- **Dynamic Data Masking (DDM):** oculta información sensible en los resultados para usuarios que no tienen permiso `UNMASK`.
- **Row-Level Security (RLS):** limita las filas que puede consultar un usuario según su región de ventas.

El resultado es una defensa en profundidad para proteger datos de empleados y clientes sin impedir el acceso autorizado.

> **Importante:** estos ejercicios requieren copiar y pegar código T-SQL. Verifica que el código se haya copiado correctamente antes de ejecutarlo.

## Objetivos

Al finalizar el laboratorio podrás:

1. Crear una base de datos Azure SQL para prácticas de seguridad.
2. Crear tablas con datos de empleados y clientes.
3. Configurar máscaras para SSN, salario, correo electrónico, teléfono y tarjeta de crédito.
4. Crear usuarios con permisos limitados y comprobar el enmascaramiento.
5. Configurar una función y una política de seguridad a nivel de fila.
6. Validar que cada representante solo vea los clientes de su región.

## Requisitos previos

- Una [suscripción de Azure](https://azure.microsoft.com/free).
- Visual Studio Code con la extensión **SQL Server (mssql)**, o SQL Server Management Studio.
- Conocimientos básicos de Azure SQL Database y T-SQL.

## 1. Crear una base de datos Azure SQL

1. Inicia sesión en el [portal de Azure](https://portal.azure.com/).
2. Abre **Azure SQL** y selecciona **SQL databases**.
3. Selecciona **+ Create** y después **SQL database**.
4. Configura los valores principales:

| Configuración | Valor |
| --- | --- |
| Subscription | Tu suscripción de Azure |
| Resource group | Selecciona uno existente o crea uno nuevo |
| Database name | `SecurityLabDB` |
| Server | Crea un servidor nuevo con autenticación SQL |
| Workload environment | `Development` |
| Backup storage redundancy | `Locally-redundant backup storage` |

5. En **Networking**, selecciona:

| Configuración | Valor |
| --- | --- |
| Connectivity method | `Public endpoint` |
| Allow Azure services and resources to access this server | `Yes` |
| Add current client IP address | `Yes` |

6. Selecciona **Review + create**, revisa la configuración y pulsa **Create**.
7. Cuando finalice el despliegue, abre el recurso de base de datos y conecta Visual Studio Code mediante la extensión SQL Server.

![Configuración final de la base de datos Azure SQL](img/01-azure-sql-database.png)

## 2. Crear las tablas de ejemplo

Abre una consulta conectada a `SecurityLabDB` y ejecuta el script [01-create-tables.sql](sql/01-create-tables.sql). El script crea las tablas `Employees` y `Customers` e inserta datos de prueba.

Las tablas contienen los siguientes datos sensibles:

- `Employees`: correo electrónico, SSN y salario.
- `Customers`: teléfono y número de tarjeta de crédito.
- `Customers.SalesRegion`: región utilizada posteriormente por RLS.

![Conexión a la base de datos en Visual Studio Code](img/02-database-connection.png)

![Creación de tablas e inserción de datos](img/03-create-tables.png)

## 3. Implementar Dynamic Data Masking

Dynamic Data Masking modifica los resultados de las consultas para usuarios sin `UNMASK`; no modifica los valores almacenados en las tablas.

Ejecuta el script [02-mask-sensitive-columns.sql](sql/02-mask-sensitive-columns.sql). Se aplican estas máscaras:

| Tabla y columna | Función | Resultado esperado |
| --- | --- | --- |
| `Employees.SSN` | `partial` | Muestra `XXX-XX-` y los últimos cuatro dígitos |
| `Employees.Salary` | `random` | Muestra un valor aleatorio entre 50 000 y 150 000 |
| `Employees.Email` | `email` | Conserva el primer carácter y el dominio enmascarado |
| `Customers.CreditCardNumber` | `partial` | Muestra solo los últimos cuatro dígitos |
| `Customers.Phone` | `partial` | Muestra solo los últimos cuatro dígitos |

![Aplicación de máscaras en Employees](img/04-mask-employees.png)

![Aplicación de máscaras en Customers](img/05-mask-customers.png)

### 3.1. Probar un usuario sin permiso UNMASK

Ejecuta el script [03-create-masked-viewer.sql](sql/03-create-masked-viewer.sql). Este script:

1. Crea el usuario `MaskedViewer` sin inicio de sesión.
2. Le concede únicamente `SELECT` sobre las tablas de práctica.
3. Ejecuta consultas como `MaskedViewer` mediante `EXECUTE AS USER`.
4. Revierte el contexto con `REVERT`.

El usuario `MaskedViewer` debe observar datos similares a estos:

- SSN: `XXX-XX-6789`.
- Correo: primer carácter visible y resto enmascarado.
- Salario: valor aleatorio.
- Teléfono y tarjeta: solo los últimos cuatro dígitos visibles.

El administrador, en cambio, debe ver los valores originales porque tiene permiso para desenmascarar los datos.

![Resultados con datos enmascarados y sin enmascarar](img/06-test-masked-viewer.png)

## 4. Implementar Row-Level Security

RLS filtra las filas devueltas por una consulta según la identidad del usuario. En este ejercicio, cada representante solo podrá ver los clientes de su región.

### 4.1. Crear los usuarios regionales

Ejecuta [05-create-regional-users.sql](sql/05-create-regional-users.sql). Se crean los usuarios `WestSalesRep` y `EastSalesRep`, y se les concede permiso `SELECT` sobre `Customers`.

![Creación de usuarios regionales](img/07-create-regional-users.png)

### 4.2. Crear el esquema y la función de predicado

Ejecuta [06-create-region-filter.sql](sql/06-create-region-filter.sql). La función `Security.fn_RegionFilter` compara `USER_NAME()` con `SalesRegion`:

- `WestSalesRep` puede consultar filas de la región `West`.
- `EastSalesRep` puede consultar filas de la región `East`.
- Otros usuarios conservan el valor de la fila, por lo que el administrador puede ver todas las regiones.

![Creación de la función de filtrado regional](img/08-create-region-filter.png)

### 4.3. Crear la política de seguridad

Ejecuta [07-create-security-policy.sql](sql/07-create-security-policy.sql) para asociar la función con `dbo.Customers` mediante un filtro de filas.

![Creación de CustomerRegionPolicy](img/09-create-security-policy.png)

### 4.4. Verificar el acceso por región

Ejecuta [08-test-row-level-security.sql](sql/08-test-row-level-security.sql). Los resultados esperados son:

| Usuario | Registros visibles |
| --- | --- |
| `WestSalesRep` | Northwind Traders y Fabrikam Inc |
| `EastSalesRep` | Adventure Works y Contoso Ltd |
| Administrador | Los cuatro clientes |

![Resultados de RLS para WestSalesRep, EastSalesRep y el administrador](img/10-test-row-level-security.png)

## 5. Limpieza

Si no vas a reutilizar la base de datos, ejecuta [09-cleanup.sql](sql/09-cleanup.sql) para eliminar:

- La política `CustomerRegionPolicy`.
- La función y el esquema `Security`.
- Los usuarios de prueba.
- Las tablas `Customers` y `Employees`.

Después, en el portal de Azure:

1. Abre el grupo de recursos utilizado para el laboratorio.
2. Selecciona **Delete resource group**.
3. Escribe el nombre del grupo de recursos para confirmar.
4. Selecciona **Delete**.

## Conclusión

En este laboratorio configuraste Azure SQL Database, protegiste columnas sensibles con Dynamic Data Masking y restringiste filas con Row-Level Security. Ambas características trabajan juntas para aplicar controles de seguridad en diferentes niveles de la base de datos: DDM protege el contenido de las columnas y RLS controla qué registros puede consultar cada usuario.
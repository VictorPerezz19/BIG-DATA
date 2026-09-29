# Laboratorio 05: Seguridad y cumplimiento con SQL

Este proyecto contiene un laboratorio práctico para implementar controles de seguridad en **Azure SQL Database**. Se utilizan **Dynamic Data Masking** para proteger columnas sensibles y **Row-Level Security** para limitar los registros visibles según la región del usuario.

## Contenido del laboratorio

- Creación de las tablas `Employees` y `Customers` con datos de prueba.
- Enmascaramiento de SSN, salario, correo electrónico, teléfono y tarjeta de crédito.
- Creación de un usuario sin permiso `UNMASK`.
- Creación de usuarios de ventas para las regiones `West` y `East`.
- Configuración de una función y una política de seguridad a nivel de fila.
- Validación del acceso de usuarios regionales y administradores.
- Limpieza de objetos y usuarios creados durante la práctica.

## Estructura del proyecto

```text
lab-05/
├── Lab05.md
├── Lab05.pdf                
├── README.md                         
├── img/                           
│   ├── 01-azure-sql-database.png
│   ├── 02-database-connection.png
│   ├── ...
│   └── 10-test-row-level-security.png
└── sql/                             
	├── 01-create-tables.sql
	├── 02-mask-sensitive-columns.sql
	├── 03-create-masked-viewer.sql
	├── 04-mask-customer-columns.sql
	├── 05-create-regional-users.sql
	├── 06-create-region-filter.sql
	├── 07-create-security-policy.sql
	├── 08-test-row-level-security.sql
	└── 09-cleanup.sql
```

## Requisitos

- Una [suscripción de Azure](https://azure.microsoft.com/free).
- Una base de datos Azure SQL llamada `SecurityLabDB` o un nombre equivalente.
- Visual Studio Code con la extensión **SQL Server (mssql)**, o SQL Server Management Studio.
- Permisos suficientes para crear tablas, usuarios, funciones y políticas de seguridad.

## Ejecución rápida

1. Crea una base de datos Azure SQL y conéctate a ella.
2. Abre los scripts de la carpeta `sql/` en orden numérico.
3. Ejecuta los scripts del `01` al `08`.
4. Revisa los resultados esperados en [Lab05.md](Lab05.md) y consulta las capturas de la carpeta `img/`.
5. Cuando termines, ejecuta [09-cleanup.sql](sql/09-cleanup.sql) para eliminar los objetos creados.

> Los scripts crean usuarios con `WITHOUT LOGIN` para realizar las pruebas dentro de la base de datos. No son cuentas de inicio de sesión del servidor.

## Guía completa

Consulta [Lab05.md](Lab05.md) para ver las instrucciones detalladas, la configuración recomendada del portal de Azure, las consultas SQL y los resultados esperados de cada etapa.

## Conceptos principales

### Dynamic Data Masking

Oculta valores sensibles en los resultados de las consultas para usuarios que no tienen permiso `UNMASK`. Los datos originales permanecen almacenados en las tablas.

### Row-Level Security

Aplica un filtro basado en `USER_NAME()` para que cada representante consulte únicamente los clientes de su región. El administrador puede consultar todas las regiones.

## Limpieza de recursos

Además de ejecutar `sql/09-cleanup.sql`, elimina el grupo de recursos de Azure si fue creado exclusivamente para este laboratorio. Esto evita mantener recursos innecesarios y posibles costes.

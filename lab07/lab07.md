# Guía del Laboratorio: Configuración y Despliegue de Proyectos de Base de Datos SQL

Este documento te servirá como guía paso a paso para completar el laboratorio. Puedes editar este archivo para ir pegando tus capturas de pantalla en las secciones indicadas.

---

## 1. Configurar el entorno de desarrollo

Configura Git, autentícate con GitHub e instala las plantillas de proyectos SQL.

Abre un terminal en Visual Studio Code (`Terminal` > `New Terminal`) y verifica que las herramientas requeridas estén instaladas ejecutando los siguientes comandos:

```bash
git --version
gh --version
dotnet --version
```

> *   **Git:** Descarga e instala desde https://git-scm.com/downloads.
> *   **GitHub CLI:** Descarga e instala desde https://cli.github.com.
> *   **.NET SDK 8.0+:** Descarga e instala desde https://dotnet.microsoft.com/download/dotnet/8.0.


**![Verificación de herramientas](img/verificar-herramientas.png)**

---

## 2. Configurar tu identidad de Git

```bash
git config --global user.name "Tu Nombre"
git config --global user.email "tu-email@ejemplo.com"
```

**![Configuración de identidad de Git](img/configurar-identidad-git.png)**

---

## 3. Autenticarse con GitHub

Usa la CLI de GitHub para iniciar sesión:

```bash
gh auth login
```
*Cuando se te solicite, selecciona `GitHub.com`, elige `HTTPS` como protocolo y autentícate a través del navegador.*

**![Autenticación en GitHub](img/autenticar-github.png)**

---

## 4. Instalar las plantillas de proyecto de base de datos SQL

```bash
dotnet new install Microsoft.Build.Sql.Templates
```

**![Instalación de plantillas SQL](img/instalar-plantillas-sql.png)**

---

## 5. Crear un proyecto de base de datos SQL

Crea una carpeta de proyecto e inicializa el proyecto SQL (navega al directorio donde quieres crearlo antes de ejecutar esto):

```bash
mkdir AdventureWorksDB
cd AdventureWorksDB
```

Inicializa el proyecto de base de datos SQL con Azure SQL Database como plataforma de destino:

```bash
dotnet new sqlproj -tp SqlAzureV12
```

### Crear la tabla
Crea una carpeta para almacenar las definiciones de las tablas:

```bash
mkdir Tables
```

En Visual Studio Code, abre la carpeta `AdventureWorksDB`. En el panel Explorador, haz clic derecho en la carpeta `Tables` y selecciona **Nuevo Archivo**. Nómbralo `InventoryLog.sql`, añade el siguiente contenido y guárdalo:

```sql
CREATE TABLE [dbo].[InventoryLog] (
    [LogID] INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    [ProductID] INT NOT NULL,
    [ChangeDate] DATETIME2 NOT NULL DEFAULT GETDATE(),
    [QuantityChange] INT NOT NULL,
    [ChangeType] NVARCHAR(20) NOT NULL
);
```

### Crear el procedimiento almacenado
Crea una carpeta para los procedimientos:

```bash
mkdir StoredProcedures
```

Crea un archivo llamado `uspLogInventoryChange.sql` dentro de `StoredProcedures` con el siguiente contenido:

```sql
CREATE PROCEDURE [dbo].[uspLogInventoryChange]
    @ProductID INT,
    @QuantityChange INT,
    @ChangeType NVARCHAR(20)
AS
BEGIN
    INSERT INTO [dbo].[InventoryLog] (ProductID, QuantityChange, ChangeType)
    VALUES (@ProductID, @QuantityChange, @ChangeType);
END;
```

**![Creación de la estructura del proyecto SQL](img/crear-estructura-proyecto-sql.png)**

---

## 6. Compilar el proyecto localmente

Desde el directorio `AdventureWorksDB`, ejecuta:

```bash
dotnet build
```

Verifica que en la salida aparezca una línea que termine con `AdventureWorksDB -> ...bin/Debug/AdventureWorksDB.dacpac`.

**![Compilación del proyecto](img/compilar-proyecto.png)**

---

## 7. Inicializar Git y crear un repositorio en GitHub

Asegúrate de estar en la carpeta `AdventureWorksDB`. Inicializa el repositorio:

```bash
git init -b main
```

Crea un archivo `.gitignore` en la raíz del proyecto para excluir carpetas de compilación:

```text
bin/
obj/
```

En la terminal, crea el repositorio en GitHub y vincúlalo a tu proyecto local:

```bash
gh repo create AdventureWorksDB --private --source=. --remote=origin
```

**![Inicialización de Git y creación del repositorio en GitHub](img/inicializar-git-y-crear-repositorio-github.png)**

---

## 8. Configurar los secretos de GitHub para el despliegue

*Elige la Opción A o la Opción B dependiendo de cómo esté configurado tu servidor SQL en Azure.*

### Opción A: Autenticación SQL (Por defecto)
1. Ve al portal de Azure, a tu recurso de base de datos SQL.
2. Selecciona **Cadenas de conexión (Connection strings)** y copia la cadena de la pestaña **ADO.NET (Autenticación SQL)**.
3. Reemplaza `{your_password}` con tu contraseña real.
4. En la terminal de VS Code, añade el secreto:

```bash
gh secret set SQL_CONNECTION_STRING
```
*Pega la cadena de conexión completa cuando se te solicite.*

**![Configuración del secreto de GitHub](img/configurar-secreto-github.png)**

---

## 9. Crear el flujo de trabajo (workflow) de GitHub Actions

Crea la estructura de carpetas:

```bash
mkdir -p .github/workflows
```

Crea un archivo llamado `build-deploy.yml` dentro de la carpeta `workflows`. Añade el contenido según la opción que elegiste arriba.

**Si elegiste la Opción A (Autenticación SQL):**

```yaml
name: Build and Deploy SQL Database Project

on:
  push:
    branches:
      - main

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Setup .NET SDK
        uses: actions/setup-dotnet@v4
        with:
          dotnet-version: '8.x'

      - name: Build SQL project
        run: dotnet build AdventureWorksDB.sqlproj

      - name: Install SqlPackage
        run: dotnet tool install -g microsoft.sqlpackage

      - name: Deploy to Azure SQL Database
        uses: azure/sql-action@v2.3
        with:
          connection-string: ${{ secrets.SQL_CONNECTION_STRING }}
          path: ./bin/Debug/AdventureWorksDB.dacpac
          action: publish
```

**![Creación del workflow de GitHub Actions](img/crear-workflow-github-actions.png)**

---

## 10. Hacer push y verificar el primer despliegue

Prepara, confirma y sube todos los archivos:

```bash
git add -A
git commit -m "Initial SQL project with InventoryLog table and CI/CD pipeline"
git push -u origin main
```

Abre el repositorio en tu navegador:

```bash
gh browse
```
Ve a la pestaña **Actions** y verifica que el flujo de trabajo se complete con un check verde.

**![Verificación del primer despliegue en GitHub](img/verificar-despliegue-github.png)**

Verifica la base de datos en Azure. Entra al editor de consultas (Query editor) y ejecuta:

```sql
SELECT TABLE_SCHEMA, TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_NAME = 'InventoryLog';

SELECT ROUTINE_SCHEMA, ROUTINE_NAME
FROM INFORMATION_SCHEMA.ROUTINES
WHERE ROUTINE_NAME = 'uspLogInventoryChange';
```

**![Verificación de la tabla InventoryLog](img/verificar-tabla-inventorylog.png)**
**![Verificación del procedimiento almacenado](img/verificar-rutina-almacenada.png)**

---

## 11. Hacer push a un cambio de esquema (Schema change)

Abre `Tables/InventoryLog.sql` en VS Code y añade una columna `Notes`:

```sql
CREATE TABLE [dbo].[InventoryLog] (
    [LogID] INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    [ProductID] INT NOT NULL,
    [ChangeDate] DATETIME2 NOT NULL DEFAULT GETDATE(),
    [QuantityChange] INT NOT NULL,
    [ChangeType] NVARCHAR(20) NOT NULL,
    [Notes] NVARCHAR(200) NULL
);
```

Compila, haz commit y push:

```bash
dotnet build
git add -A
git commit -m "Add Notes column to InventoryLog table"
git push
```

Espera a que termine el Action en GitHub y ejecuta esta consulta en Azure para verificar:

```sql
SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'InventoryLog'
ORDER BY ORDINAL_POSITION;
```

**![Verificación de las columnas de InventoryLog](img/verificar-columnas-tabla.png)**

---

## 12. Limpieza (Cleanup)

Para evitar costos, elimina los recursos creados.

Elimina el repositorio de GitHub:
```bash
gh repo delete AdventureWorksDB --yes
```

En el portal de Azure, navega a tu servidor SQL > `Networking` > `Firewall rules` y elimina la regla `AllowGitHubRunners`. Si ya no necesitas la base de datos, puedes eliminarla por completo desde el portal.

**![Eliminación del repositorio de GitHub](img/eliminar-repositorio-github.png)**
**![Eliminación de los recursos de Azure](img/eliminar-recursos-azure.png)**
 
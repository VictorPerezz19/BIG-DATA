# Ejercicio: Integrar soluciones SQL con servicios de Azure

**Tiempo estimado:** 30 minutos

## Requisitos previos
- Una suscripción de Azure
- Azure CLI instalado y con sesión iniciada en tu suscripción
- Visual Studio Code con la extensión de SQL Server (`mssql`) instalada (o SSMS)
- Acceso a una instancia de Azure SQL Database o SQL Server
- .NET SDK 8.0 o posterior instalado

---

## 1. Configurar la base de datos de ejemplo

### 1.1. Conectar y crear la base de datos
Conéctate a tu SQL Server o Azure SQL Database (`master`) y crea la base de datos `ProductCatalog`:

```sql
CREATE DATABASE ProductCatalog;
GO
```

Si estás usando SQL Server (no Azure SQL Database), cambia el contexto a la nueva base de datos:

```sql
USE ProductCatalog;
GO
```

> 📸 **Captura 1:** Creación de la base de datos `ProductCatalog` y conexión a la misma.
![alt text](img/captura-01.png)

### 1.2. Crear las tablas y la vista
Ejecuta el siguiente script para crear la tabla `Categories`, la tabla `Products` y la vista `ProductCatalogView`:

```sql
-- Create Categories table
CREATE TABLE dbo.Categories (
    CategoryID INT IDENTITY(1,1) PRIMARY KEY,
    CategoryName NVARCHAR(50) NOT NULL,
    Description NVARCHAR(200)
);

-- Create Products table
CREATE TABLE dbo.Products (
    ProductID INT IDENTITY(1,1) PRIMARY KEY,
    ProductName NVARCHAR(100) NOT NULL,
    CategoryID INT NOT NULL,
    UnitPrice DECIMAL(10,2) NOT NULL,
    UnitsInStock INT NOT NULL DEFAULT 0,
    Discontinued BIT NOT NULL DEFAULT 0,
    CONSTRAINT FK_Products_Categories 
        FOREIGN KEY (CategoryID) REFERENCES dbo.Categories(CategoryID)
);
GO

-- Create a view combining product and category information
CREATE VIEW dbo.ProductCatalogView AS
SELECT 
    p.ProductID,
    p.ProductName,
    c.CategoryName,
    p.UnitPrice,
    p.UnitsInStock,
    CASE 
        WHEN p.UnitsInStock = 0 THEN 'Out of Stock'
        WHEN p.UnitsInStock < 10 THEN 'Low Stock'
        ELSE 'Available'
    END AS StockStatus
FROM dbo.Products p
INNER JOIN dbo.Categories c ON p.CategoryID = c.CategoryID
WHERE p.Discontinued = 0;
GO
```

> 📸 **Captura 2:** Ejecución correcta de la creación de tablas y vista.
![alt text](img/captura-02.png)
Lo ejecute 2 vecees, por eso da error.

### 1.3. Insertar datos de ejemplo
Rellena las tablas con los datos de prueba:

```sql
-- Insert categories
INSERT INTO dbo.Categories (CategoryName, Description) VALUES
('Electronics', 'Electronic devices and accessories'),
('Clothing', 'Apparel and fashion items'),
('Home & Garden', 'Products for home improvement');

-- Insert products
INSERT INTO dbo.Products (ProductName, CategoryID, UnitPrice, UnitsInStock) VALUES
('Wireless Headphones', 1, 79.99, 50),
('USB-C Cable', 1, 12.99, 200),
('Laptop Stand', 1, 45.00, 5),
('Cotton T-Shirt', 2, 24.99, 100),
('Running Shoes', 2, 89.99, 0),
('Garden Hose', 3, 34.99, 25);
GO
```

> 📸 **Captura 3:** Inserción de datos de prueba completada.
![alt text](img/captura-03.png)

---

## 2. Instalar la CLI de Data API Builder

### 2.1. Instalar y verificar DAB CLI
Instala la herramienta CLI de forma global mediante .NET y comprueba la versión instalada:

```bash
dotnet tool install --global Microsoft.DataApiBuilder
dab --version
```

> 📸 **Captura 4:** Terminal mostrando la instalación y la versión con `dab --version`.
![alt text](img/captura-04.png)

---

## 3. Crear la configuración inicial

### 3.1. Crear el directorio del proyecto e inicializar la configuración
Crea la carpeta e inicializa el archivo `dab-config.json`:

```bash
mkdir product-catalog-api
cd product-catalog-api
dab init --database-type mssql --connection-string "@env('DATABASE_CONNECTION_STRING')" --host-mode development
```

### 3.2. Verificar el archivo `dab-config.json` inicial
Estructura base esperada del archivo generado:

```json
{
  "$schema": "[https://github.com/Azure/data-api-builder/releases/latest/download/dab.draft.schema.json](https://github.com/Azure/data-api-builder/releases/latest/download/dab.draft.schema.json)",
  "data-source": {
    "database-type": "mssql",
    "connection-string": "@env('DATABASE_CONNECTION_STRING')"
  },
  "runtime": {
    "rest": { "enabled": true, "path": "/api" },
    "graphql": { "enabled": true, "path": "/graphql" },
    "host": { "mode": "development" }
  },
  "entities": {}
}
```

> 📸 **Captura 5:** Comando `dab init` en la terminal y archivo `dab-config.json` inicial generado.
![alt text](img/captura-05.png)

---

## 4. Añadir entidades para las tablas

### 4.1. Añadir las entidades Category y Product mediante la CLI
Ejecuta los siguientes comandos para registrar las entidades y sus permisos:

```bash
dab add Category --source dbo.Categories --permissions "anonymous:read"
dab add Product --source dbo.Products --permissions "anonymous:read"
dab update Product --permissions "authenticated:*"
```

### 4.2. Verificar las entidades generadas en `dab-config.json`

```json
"entities": {
  "Category": {
    "source": { "object": "dbo.Categories", "type": "table" },
    "permissions": [
      { "role": "anonymous", "actions": ["read"] }
    ]
  },
  "Product": {
    "source": { "object": "dbo.Products", "type": "table" },
    "permissions": [
      { "role": "anonymous", "actions": ["read"] },
      { "role": "authenticated", "actions": ["*"] }
    ]
  }
}
```

> 📸 **Captura 6:** Comandos `dab add` / `dab update` y sección `entities` en `dab-config.json`.
![alt text](img/captura-06.png)


---

## 5. Configurar mapeos de campos y relaciones

### 5.1. Actualizar las entidades `Product` y `Category` en `dab-config.json`
Reemplaza las definiciones de `Product` y `Category` para incluir el mapeo de columnas y las relaciones (`one` / `many`):

```json
"Product": {
  "source": { "object": "dbo.Products", "type": "table" },
  "mappings": {
    "ProductID": "id",
    "ProductName": "name",
    "UnitPrice": "price",
    "UnitsInStock": "stockQuantity",
    "Discontinued": "isDiscontinued"
  },
  "relationships": {
    "category": {
      "cardinality": "one",
      "target.entity": "Category",
      "source.fields": ["CategoryID"],
      "target.fields": ["CategoryID"]
    }
  },
  "permissions": [
    { "role": "anonymous", "actions": ["read"] },
    { "role": "authenticated", "actions": ["*"] }
  ]
},
"Category": {
  "source": { "object": "dbo.Categories", "type": "table" },
  "relationships": {
    "products": {
      "cardinality": "many",
      "target.entity": "Product",
      "source.fields": ["CategoryID"],
      "target.fields": ["CategoryID"]
    }
  },
  "permissions": [
    { "role": "anonymous", "actions": ["read"] }
  ]
}
```

> 📸 **Captura 7:** Archivo `dab-config.json` actualizado con las secciones `mappings` y `relationships`.
![alt text](img/captura-07.png)

---

## 6. Añadir la vista como entidad de solo lectura

### 6.1. Añadir `ProductCatalogView` mediante la CLI

```bash
dab add ProductCatalog --source dbo.ProductCatalogView --source.type view --source.key-fields "ProductID" --permissions "anonymous:read"
```

### 6.2. Verificar la configuración de la vista en `dab-config.json`

```json
"ProductCatalog": {
  "source": {
    "object": "dbo.ProductCatalogView",
    "type": "view",
    "key-fields": ["ProductID"]
  },
  "graphql": { "operation": "query" },
  "permissions": [
    { "role": "anonymous", "actions": ["read"] }
  ]
}
```

> 📸 **Captura 8:** Entidad `ProductCatalog` (vista) añadida en `dab-config.json`.
![alt text](img/captura-08.png)

---

## 7. Probar localmente

### 7.1. Configurar la variable de entorno e iniciar DAB
Configura la variable de entorno `DATABASE_CONNECTION_STRING` según el método de autenticación de tu servidor SQL:

**Opción A: Autenticación de Microsoft Entra**
*PowerShell:*
```powershell
$env:DATABASE_CONNECTION_STRING="Server=your-server.database.windows.net;Database=ProductCatalog;Authentication=Active Directory Default;TrustServerCertificate=true"
```
*Bash:*
```bash
export DATABASE_CONNECTION_STRING="Server=your-server.database.windows.net;Database=ProductCatalog;Authentication=Active Directory Default;TrustServerCertificate=true"
```

**Opción B: Autenticación SQL**
*PowerShell:*
```powershell
$env:DATABASE_CONNECTION_STRING="Server=your-server.database.windows.net;Database=ProductCatalog;User Id=your-user;Password=your-password;TrustServerCertificate=true"
```
*Bash:*
```bash
export DATABASE_CONNECTION_STRING="Server=your-server.database.windows.net;Database=ProductCatalog;User Id=your-user;Password=your-password;TrustServerCertificate=true"
```

Inicia el servidor local de Data API Builder:

```bash
dab start
```

> 📸 **Captura 9:** Terminal ejecutando `dab start` con el servidor escuchando en `http://localhost:5000`.
![alt text](img/captura-09.png)

### 7.2. Probar el endpoint REST
Abre el navegador y entra en `http://localhost:5000/api/Product` para verificar la respuesta JSON con los nombres de campo mapeados (`id`, `name`, `price`, `stockQuantity`).

> 📸 **Captura 10:** Respuesta JSON en el navegador para `http://localhost:5000/api/Product`.
![alt text](img/captura-10.png)

### 7.3. Probar el endpoint GraphQL
Navega a `http://localhost:5000/graphql`, selecciona **Create Document** y ejecuta la siguiente consulta:

```graphql
query {
  products {
    items {
      id
      name
      price
      category {
        CategoryName
      }
    }
  }
}
```

> 📸 **Captura 11:** GraphQL Playground ejecutando la consulta y mostrando los productos junto con su categoría relacionada.
![alt text](img/captura-11.png)

---

## 8. Limpieza de recursos

Detén el servidor con `Ctrl+C` en la terminal y elimina la base de datos y el directorio del proyecto:

```sql
USE master;
GO
DROP DATABASE IF EXISTS ProductCatalog;
GO
```

```bash
cd ..
rm -rf product-catalog-api
```

> 📸 **Captura 12 (Opcional):** Eliminación de la base de datos y carpeta del proyecto.
![alt text](img/captura-13.png)
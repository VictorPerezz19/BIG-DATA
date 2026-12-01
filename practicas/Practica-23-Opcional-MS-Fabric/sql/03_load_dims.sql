-- Parte 3.3: carga inicial de dimensiones desde el SQL endpoint de LH_Silver (consulta entre bases de datos)
-- Clave surrogate con ROW_NUMBER; miembro desconocido -1 en cada dimensión

-- Dim_Product
INSERT INTO gold.Dim_Product
SELECT -1, 'UNKNOWN', 'Desconocido', 'Desconocido', 'Desconocido', 'Desconocido', 0;
INSERT INTO gold.Dim_Product
SELECT ROW_NUMBER() OVER (ORDER BY ProductCode), ProductCode, ProductName, Subcategory, Category, Brand, ListPrice
FROM LH_Silver.dbo.dim_producto_src;

-- Dim_Store
INSERT INTO gold.Dim_Store
SELECT -1, 'UNKNOWN', 'Desconocida', 'Desconocida', 'Desconocida';
INSERT INTO gold.Dim_Store
SELECT ROW_NUMBER() OVER (ORDER BY StoreCode), StoreCode, StoreName, City, Region
FROM LH_Silver.dbo.dim_tienda_src;

-- Dim_Customer (SCD2: carga inicial con IsCurrent = 1, ValidFrom 2024-01-01, ValidTo NULL)
INSERT INTO gold.Dim_Customer
SELECT -1, 'UNKNOWN', 'Desconocido', 'Desconocido', 'Desconocida', 'Desconocido', CAST('1900-01-01' AS date), NULL, 1;
INSERT INTO gold.Dim_Customer
SELECT ROW_NUMBER() OVER (ORDER BY CustomerCode), CustomerCode, FirstName, LastName, City, Country,
       CAST('2024-01-01' AS date), NULL, 1
FROM LH_Silver.dbo.dim_cliente_src;

SELECT 'Dim_Product' AS tabla, COUNT(*) AS filas FROM gold.Dim_Product
UNION ALL SELECT 'Dim_Store', COUNT(*) FROM gold.Dim_Store
UNION ALL SELECT 'Dim_Customer', COUNT(*) FROM gold.Dim_Customer;

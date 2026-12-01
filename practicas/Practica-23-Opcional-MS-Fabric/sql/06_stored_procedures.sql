-- Parte 4: procedimientos de carga reutilizables (los llamará el pipeline PL_Medallion)

-- 4.1 Dim_Product: SCD tipo 1 con MERGE (los cambios sobrescriben, sin histórico)
CREATE OR ALTER PROCEDURE gold.sp_Load_Dim_Product
AS
BEGIN
    MERGE gold.Dim_Product AS t
    USING (
        SELECT s.*,
               ROW_NUMBER() OVER (ORDER BY s.ProductCode)
                 + (SELECT MAX(ProductKey) FROM gold.Dim_Product) AS NewKey
        FROM LH_Silver.dbo.dim_producto_src AS s
    ) AS src
    ON t.ProductCode = src.ProductCode
    WHEN MATCHED AND (t.ProductName <> src.ProductName OR t.Subcategory <> src.Subcategory
                      OR t.Category <> src.Category OR t.Brand <> src.Brand
                      OR t.ListPrice <> src.ListPrice) THEN
        UPDATE SET ProductName = src.ProductName, Subcategory = src.Subcategory,
                   Category = src.Category, Brand = src.Brand, ListPrice = src.ListPrice
    WHEN NOT MATCHED BY TARGET THEN
        INSERT (ProductKey, ProductCode, ProductName, Subcategory, Category, Brand, ListPrice)
        VALUES (src.NewKey, src.ProductCode, src.ProductName, src.Subcategory, src.Category, src.Brand, src.ListPrice);
END;
GO

-- 4.2 Dim_Customer: SCD tipo 2 (caduca la versión vigente y crea una nueva si cambian City/Country/nombre)
CREATE OR ALTER PROCEDURE gold.sp_Load_Dim_Customer
AS
BEGIN
    -- 1) Caducar la versión vigente de los clientes que han cambiado
    UPDATE gold.Dim_Customer
    SET ValidTo = CAST(GETDATE() AS date), IsCurrent = 0
    WHERE IsCurrent = 1 AND CustomerCode <> 'UNKNOWN'
      AND EXISTS (
          SELECT 1 FROM LH_Silver.dbo.dim_cliente_src s
          WHERE s.CustomerCode = gold.Dim_Customer.CustomerCode
            AND (s.FirstName <> gold.Dim_Customer.FirstName OR s.LastName <> gold.Dim_Customer.LastName
                 OR s.City <> gold.Dim_Customer.City OR s.Country <> gold.Dim_Customer.Country));

    -- 2) Insertar versión vigente para clientes nuevos o recién caducados
    INSERT INTO gold.Dim_Customer
    SELECT ROW_NUMBER() OVER (ORDER BY s.CustomerCode) + (SELECT MAX(CustomerKey) FROM gold.Dim_Customer),
           s.CustomerCode, s.FirstName, s.LastName, s.City, s.Country,
           CAST(GETDATE() AS date), NULL, 1
    FROM LH_Silver.dbo.dim_cliente_src s
    WHERE NOT EXISTS (SELECT 1 FROM gold.Dim_Customer c
                      WHERE c.CustomerCode = s.CustomerCode AND c.IsCurrent = 1);
END;
GO

-- 4.3 Fact_Sales: recarga completa con lookup de claves (-1 si falla)
CREATE OR ALTER PROCEDURE gold.sp_Load_Fact_Sales
AS
BEGIN
    TRUNCATE TABLE gold.Fact_Sales;

    INSERT INTO gold.Fact_Sales
    SELECT v.OrderNumber, v.OrderLine,
           ISNULL(od.DateKey, -1), ISNULL(sd.DateKey, -1),
           ISNULL(p.ProductKey, -1), ISNULL(c.CustomerKey, -1), ISNULL(s.StoreKey, -1),
           v.Quantity, v.UnitPrice, v.DiscountAmount, v.GrossAmount, v.NetAmount
    FROM LH_Silver.dbo.ventas v
    LEFT JOIN gold.Dim_Date     od ON od.[Date]      = v.OrderDate
    LEFT JOIN gold.Dim_Date     sd ON sd.[Date]      = v.ShipDate
    LEFT JOIN gold.Dim_Product  p  ON p.ProductCode  = v.ProductCode
    LEFT JOIN gold.Dim_Customer c  ON c.CustomerCode = v.CustomerCode AND c.IsCurrent = 1
    LEFT JOIN gold.Dim_Store    s  ON s.StoreCode    = v.StoreCode;
END;
GO

-- Prueba: ejecutar los tres y comprobar que no cambia nada (idempotencia)
EXEC gold.sp_Load_Dim_Product;
EXEC gold.sp_Load_Dim_Customer;
EXEC gold.sp_Load_Fact_Sales;

SELECT 'Dim_Product' AS tabla, COUNT(*) AS filas FROM gold.Dim_Product
UNION ALL SELECT 'Dim_Customer', COUNT(*) FROM gold.Dim_Customer
UNION ALL SELECT 'Fact_Sales', COUNT(*) FROM gold.Fact_Sales;

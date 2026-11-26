-- Parte 3.4: carga de Fact_Sales desde LH_Silver.dbo.ventas con lookup de claves surrogate
-- Lookup fallido => miembro desconocido -1 (ISNULL); después se audita cuántos hubo.
INSERT INTO gold.Fact_Sales
SELECT
    v.OrderNumber,
    v.OrderLine,
    ISNULL(od.DateKey, -1)    AS OrderDateKey,
    ISNULL(sd.DateKey, -1)    AS ShipDateKey,
    ISNULL(p.ProductKey, -1)  AS ProductKey,
    ISNULL(c.CustomerKey, -1) AS CustomerKey,
    ISNULL(s.StoreKey, -1)    AS StoreKey,
    v.Quantity,
    v.UnitPrice,
    v.DiscountAmount,
    v.GrossAmount,
    v.NetAmount
FROM LH_Silver.dbo.ventas v
LEFT JOIN gold.Dim_Date     od ON od.[Date]      = v.OrderDate
LEFT JOIN gold.Dim_Date     sd ON sd.[Date]      = v.ShipDate
LEFT JOIN gold.Dim_Product  p  ON p.ProductCode  = v.ProductCode
LEFT JOIN gold.Dim_Customer c  ON c.CustomerCode = v.CustomerCode AND c.IsCurrent = 1
LEFT JOIN gold.Dim_Store    s  ON s.StoreCode    = v.StoreCode;

-- Auditoría: filas cargadas y lookups fallidos (esperado: 1200 y 0)
SELECT
    COUNT(*) AS filas,
    SUM(CASE WHEN OrderDateKey = -1 OR ShipDateKey = -1 OR ProductKey = -1
              OR CustomerKey = -1 OR StoreKey = -1 THEN 1 ELSE 0 END) AS lookups_fallidos
FROM gold.Fact_Sales;

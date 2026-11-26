-- DM_Ventas: datamart departamental de Ventas (vistas sobre WH_Gold)
CREATE SCHEMA ventas;
GO

CREATE VIEW ventas.vw_ventas_mensuales AS
SELECT d.[Year] AS Anio,
       d.[Month] AS Mes,
       d.MonthName AS NombreMes,
       SUM(f.NetAmount) AS VentasNetas,
       SUM(f.Quantity) AS Unidades,
       COUNT(DISTINCT f.OrderNumber) AS Pedidos
FROM WH_Gold.gold.Fact_Sales f
JOIN WH_Gold.gold.Dim_Date d ON d.DateKey = f.OrderDateKey
GROUP BY d.[Year], d.[Month], d.MonthName;
GO

CREATE VIEW ventas.vw_ventas_tienda AS
SELECT s.StoreName AS Tienda,
       s.Region,
       SUM(f.NetAmount) AS VentasNetas,
       SUM(f.Quantity) AS Unidades
FROM WH_Gold.gold.Fact_Sales f
JOIN WH_Gold.gold.Dim_Store s ON s.StoreKey = f.StoreKey
GROUP BY s.StoreName, s.Region;
GO

SELECT TOP 5 * FROM ventas.vw_ventas_mensuales ORDER BY Anio, Mes;

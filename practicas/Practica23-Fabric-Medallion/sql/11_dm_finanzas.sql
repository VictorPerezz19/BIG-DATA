-- DM_Finanzas: datamart departamental de Finanzas (margen y descuentos)
CREATE SCHEMA finanzas;
GO

CREATE VIEW finanzas.vw_descuentos_anuales AS
SELECT d.[Year] AS Anio,
       SUM(f.GrossAmount) AS VentasBrutas,
       SUM(f.DiscountAmount) AS Descuentos,
       SUM(f.NetAmount) AS VentasNetas,
       CAST(SUM(f.DiscountAmount) / NULLIF(SUM(f.GrossAmount), 0) AS decimal(9,4)) AS PctDescuento
FROM WH_Gold.gold.Fact_Sales f
JOIN WH_Gold.gold.Dim_Date d ON d.DateKey = f.OrderDateKey
GROUP BY d.[Year];
GO

CREATE VIEW finanzas.vw_ingresos_trimestre AS
SELECT d.[Year] AS Anio, d.[Quarter] AS Trimestre,
       SUM(f.NetAmount) AS VentasNetas
FROM WH_Gold.gold.Fact_Sales f
JOIN WH_Gold.gold.Dim_Date d ON d.DateKey = f.OrderDateKey
GROUP BY d.[Year], d.[Quarter];
GO

SELECT * FROM finanzas.vw_descuentos_anuales ORDER BY Anio;

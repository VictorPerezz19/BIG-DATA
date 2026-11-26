-- DM_Marketing: datamart departamental de Marketing (clientes y categorias)
CREATE SCHEMA marketing;
GO

CREATE VIEW marketing.vw_clientes_vigentes AS
SELECT CustomerCode, FirstName, LastName, City, Country
FROM WH_Gold.gold.Dim_Customer
WHERE IsCurrent = 1;
GO

CREATE VIEW marketing.vw_ventas_cliente AS
SELECT c.CustomerCode,
       c.FirstName + ' ' + c.LastName AS Cliente,
       c.City,
       COUNT(DISTINCT f.OrderNumber) AS Pedidos,
       SUM(f.NetAmount) AS VentasNetas
FROM WH_Gold.gold.Fact_Sales f
JOIN WH_Gold.gold.Dim_Customer c ON c.CustomerKey = f.CustomerKey
GROUP BY c.CustomerCode, c.FirstName, c.LastName, c.City;
GO

CREATE VIEW marketing.vw_ventas_categoria AS
SELECT p.Category AS Categoria, p.Brand AS Marca,
       SUM(f.NetAmount) AS VentasNetas,
       SUM(f.Quantity) AS Unidades
FROM WH_Gold.gold.Fact_Sales f
JOIN WH_Gold.gold.Dim_Product p ON p.ProductKey = f.ProductKey
GROUP BY p.Category, p.Brand;
GO

SELECT * FROM marketing.vw_ventas_categoria ORDER BY VentasNetas DESC;

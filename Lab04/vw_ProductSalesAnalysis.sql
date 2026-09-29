/*
	View:      vw_ProductSalesAnalysis
	Purpose:   Summarize product sales performance by product and category.
	Author:    GitHub Copilot
*/
CREATE OR ALTER VIEW [dbo].[vw_ProductSalesAnalysis]
AS
SELECT
	p.ProductID,
	p.Name AS ProductName,
	pc.Name AS ProductCategory,
	SUM(sod.OrderQty) AS TotalQuantitySold,
	SUM(sod.LineTotal) AS TotalRevenue,
	AVG(sod.UnitPrice) AS AverageSalePrice,
	COUNT(DISTINCT sod.SalesOrderID) AS NumberOfOrdersContainingProduct
FROM [SalesLT].[Product] AS p
INNER JOIN [SalesLT].[SalesOrderDetail] AS sod
	ON sod.ProductID = p.ProductID
LEFT JOIN [SalesLT].[ProductCategory] AS pc
	ON pc.ProductCategoryID = p.ProductCategoryID
GROUP BY
	p.ProductID,
	p.Name,
	pc.Name;
GO

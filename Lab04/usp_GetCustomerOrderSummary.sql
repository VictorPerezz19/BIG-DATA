/*
	Procedure: usp_GetCustomerOrderSummary
	Purpose:   Return order summary information for one customer or all customers.
	Author:    GitHub Copilot
*/
CREATE OR ALTER PROCEDURE [dbo].[usp_GetCustomerOrderSummary]
	@CustomerID INT = NULL
AS
BEGIN
	SET NOCOUNT ON;

	BEGIN TRY
		;WITH OrderSummary AS
		(
			SELECT
				soh.CustomerID,
				soh.SalesOrderID,
				soh.OrderDate,
				soh.TotalDue AS OrderAmount
			FROM [SalesLT].[SalesOrderHeader] AS soh
			INNER JOIN [SalesLT].[SalesOrderDetail] AS sod
				ON sod.SalesOrderID = soh.SalesOrderID
			GROUP BY
				soh.CustomerID,
				soh.SalesOrderID,
				soh.OrderDate,
				soh.TotalDue
		)
		SELECT
			c.CustomerID,
			CONCAT(c.FirstName, ' ', c.LastName) AS CustomerName,
			COUNT(os.SalesOrderID) AS TotalNumberOfOrders,
			COALESCE(SUM(os.OrderAmount), 0.00) AS TotalOrderAmount,
			MAX(os.OrderDate) AS LastOrderDate
		FROM [SalesLT].[Customer] AS c
		LEFT JOIN OrderSummary AS os
			ON os.CustomerID = c.CustomerID
		WHERE @CustomerID IS NULL
			OR c.CustomerID = @CustomerID
		GROUP BY
			c.CustomerID,
			c.FirstName,
			c.LastName;
	END TRY
	BEGIN CATCH
		THROW;
	END CATCH;
END;
GO

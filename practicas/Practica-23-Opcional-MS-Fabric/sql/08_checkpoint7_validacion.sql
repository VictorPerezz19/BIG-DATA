-- Checkpoint 7: totales T-SQL en WH_Gold para comparar con las medidas DAX de SM_Ventas
SELECT
    SUM(NetAmount)              AS VentasNetas,
    SUM(GrossAmount)            AS VentasBrutas,
    SUM(DiscountAmount)         AS DescuentoTotal,
    SUM(Quantity)               AS Unidades,
    COUNT(DISTINCT OrderNumber) AS NumPedidos,
    SUM(NetAmount) * 1.0 / COUNT(DISTINCT OrderNumber)  AS TicketMedio,
    SUM(DiscountAmount) * 1.0 / SUM(GrossAmount)        AS PctDescuento
FROM gold.Fact_Sales;

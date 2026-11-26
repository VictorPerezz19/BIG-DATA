-- Parte 3.5: restricciones PK/FK (NOT ENFORCED: Fabric no las valida, sirven de metadatos para el modelo) y vista de dimensión degenerada
ALTER TABLE gold.Dim_Date     ADD CONSTRAINT PK_Dim_Date     PRIMARY KEY NONCLUSTERED (DateKey)     NOT ENFORCED;
ALTER TABLE gold.Dim_Product  ADD CONSTRAINT PK_Dim_Product  PRIMARY KEY NONCLUSTERED (ProductKey)  NOT ENFORCED;
ALTER TABLE gold.Dim_Customer ADD CONSTRAINT PK_Dim_Customer PRIMARY KEY NONCLUSTERED (CustomerKey) NOT ENFORCED;
ALTER TABLE gold.Dim_Store    ADD CONSTRAINT PK_Dim_Store    PRIMARY KEY NONCLUSTERED (StoreKey)    NOT ENFORCED;
ALTER TABLE gold.Fact_Sales   ADD CONSTRAINT PK_Fact_Sales   PRIMARY KEY NONCLUSTERED (OrderNumber, OrderLine) NOT ENFORCED;

ALTER TABLE gold.Fact_Sales ADD CONSTRAINT FK_Fact_OrderDate FOREIGN KEY (OrderDateKey) REFERENCES gold.Dim_Date (DateKey)         NOT ENFORCED;
ALTER TABLE gold.Fact_Sales ADD CONSTRAINT FK_Fact_ShipDate  FOREIGN KEY (ShipDateKey)  REFERENCES gold.Dim_Date (DateKey)         NOT ENFORCED;
ALTER TABLE gold.Fact_Sales ADD CONSTRAINT FK_Fact_Product   FOREIGN KEY (ProductKey)   REFERENCES gold.Dim_Product (ProductKey)   NOT ENFORCED;
ALTER TABLE gold.Fact_Sales ADD CONSTRAINT FK_Fact_Customer  FOREIGN KEY (CustomerKey)  REFERENCES gold.Dim_Customer (CustomerKey) NOT ENFORCED;
ALTER TABLE gold.Fact_Sales ADD CONSTRAINT FK_Fact_Store     FOREIGN KEY (StoreKey)     REFERENCES gold.Dim_Store (StoreKey)       NOT ENFORCED;
GO

-- Dimensión degenerada: OrderNumber vive en la tabla de hechos; esta vista lo expone a nivel de pedido
CREATE VIEW gold.Dim_Order AS
SELECT
    OrderNumber,
    MIN(OrderDateKey) AS OrderDateKey,
    COUNT(*)          AS Lineas,
    SUM(NetAmount)    AS ImporteNetoPedido
FROM gold.Fact_Sales
GROUP BY OrderNumber;
GO

SELECT COUNT(*) AS pedidos, SUM(Lineas) AS lineas FROM gold.Dim_Order;
SELECT COUNT(*) AS restricciones FROM sys.key_constraints WHERE SCHEMA_NAME(schema_id) = 'gold'
UNION ALL
SELECT COUNT(*) FROM sys.foreign_keys WHERE SCHEMA_NAME(schema_id) = 'gold';

-- Parte 3.1: esquema gold y tablas del star schema en WH_Gold
-- Claves surrogate generadas con ROW_NUMBER en la carga (no IDENTITY); PK/FK NOT ENFORCED (se añaden después)
CREATE SCHEMA gold;
GO

CREATE TABLE gold.Dim_Date (
    DateKey int NOT NULL,
    [Date] date NOT NULL,
    [Year] int NOT NULL,
    [Quarter] int NOT NULL,
    [Month] int NOT NULL,
    MonthName varchar(20) NOT NULL,
    [Day] int NOT NULL,
    DayOfWeek int NOT NULL,
    DayName varchar(20) NOT NULL,
    IsWeekend bit NOT NULL
);
GO

CREATE TABLE gold.Dim_Product (
    ProductKey int NOT NULL,
    ProductCode varchar(20) NOT NULL,
    ProductName varchar(100) NOT NULL,
    Subcategory varchar(50) NOT NULL,
    Category varchar(50) NOT NULL,
    Brand varchar(50) NOT NULL,
    ListPrice decimal(18,2) NOT NULL
);
GO

CREATE TABLE gold.Dim_Customer (
    CustomerKey int NOT NULL,
    CustomerCode varchar(20) NOT NULL,
    FirstName varchar(50) NOT NULL,
    LastName varchar(50) NOT NULL,
    City varchar(50) NOT NULL,
    Country varchar(50) NOT NULL,
    ValidFrom date NOT NULL,
    ValidTo date NULL,
    IsCurrent bit NOT NULL
);
GO

CREATE TABLE gold.Dim_Store (
    StoreKey int NOT NULL,
    StoreCode varchar(20) NOT NULL,
    StoreName varchar(100) NOT NULL,
    City varchar(50) NOT NULL,
    Region varchar(50) NOT NULL
);
GO

CREATE TABLE gold.Fact_Sales (
    OrderNumber varchar(20) NOT NULL,
    OrderLine varchar(20) NOT NULL,
    OrderDateKey int NOT NULL,
    ShipDateKey int NOT NULL,
    ProductKey int NOT NULL,
    CustomerKey int NOT NULL,
    StoreKey int NOT NULL,
    Quantity int NOT NULL,
    UnitPrice decimal(18,2) NOT NULL,
    DiscountAmount decimal(18,2) NOT NULL,
    GrossAmount decimal(18,2) NOT NULL,
    NetAmount decimal(18,2) NOT NULL
);
GO

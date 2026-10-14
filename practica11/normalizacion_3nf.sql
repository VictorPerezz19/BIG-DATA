-- NORMALIZACIÓN EN 3NF - SCRIPT COMPLETO

------ Base datos
CREATE DATABASE NormalizacionVentas;
GO

USE NormalizacionVentas;
GO

------ Tabla inicial
CREATE TABLE Ventas_0NF (
    PedidoID INT PRIMARY KEY,
    ClienteNombre NVARCHAR(100),
    Ciudad NVARCHAR(100),
    Productos NVARCHAR(200),
    Cantidades NVARCHAR(100)
);

INSERT INTO Ventas_0NF
    (PedidoID, ClienteNombre, Ciudad, Productos, Cantidades)
VALUES
    (101, 'Ana García', 'Madrid', 'Teclado, Ratón', '1, 2'),
    (102, 'Luis Pérez', 'Sevilla', 'Monitor', '1'),
    (103, 'Ana García', 'Madrid', 'Teclado, Monitor', '2, 1');

SELECT * FROM Ventas_0NF;
GO

------ Primera forma
CREATE TABLE Ventas_1NF (
    PedidoID INT NOT NULL,
    ClienteID VARCHAR(10) NOT NULL,
    ClienteNombre NVARCHAR(100) NOT NULL,
    Ciudad NVARCHAR(100),
    ProductoID VARCHAR(10) NOT NULL,
    ProductoNombre NVARCHAR(100) NOT NULL,
    Cantidad INT NOT NULL,

    CONSTRAINT PK_Ventas_1NF
        PRIMARY KEY (PedidoID, ProductoID),

    CONSTRAINT CK_Ventas_1NF_Cantidad
        CHECK (Cantidad > 0)
);

INSERT INTO Ventas_1NF
    (PedidoID, ClienteID, ClienteNombre, Ciudad,
     ProductoID, ProductoNombre, Cantidad)
VALUES
    (101, 'C01', 'Ana García', 'Madrid', 'P01', 'Teclado', 1),
    (101, 'C01', 'Ana García', 'Madrid', 'P02', 'Ratón', 2),
    (102, 'C02', 'Luis Pérez', 'Sevilla', 'P03', 'Monitor', 1),
    (103, 'C01', 'Ana García', 'Madrid', 'P01', 'Teclado', 2),
    (103, 'C01', 'Ana García', 'Madrid', 'P03', 'Monitor', 1);

SELECT
    PedidoID,
    ClienteNombre,
    ProductoNombre,
    Cantidad
FROM Ventas_1NF
ORDER BY PedidoID, ProductoID;
GO

------ Segunda forma
CREATE TABLE Pedidos_2NF (
    PedidoID INT PRIMARY KEY,
    ClienteID VARCHAR(10) NOT NULL,
    ClienteNombre NVARCHAR(100) NOT NULL,
    Ciudad NVARCHAR(100)
);

CREATE TABLE Productos_2NF (
    ProductoID VARCHAR(10) PRIMARY KEY,
    ProductoNombre NVARCHAR(100) NOT NULL
);

CREATE TABLE DetallePedidos_2NF (
    PedidoID INT NOT NULL,
    ProductoID VARCHAR(10) NOT NULL,
    Cantidad INT NOT NULL,

    CONSTRAINT PK_Detalle_2NF
        PRIMARY KEY (PedidoID, ProductoID),

    CONSTRAINT FK_Detalle_Pedidos_2NF
        FOREIGN KEY (PedidoID)
        REFERENCES Pedidos_2NF(PedidoID),

    CONSTRAINT FK_Detalle_Productos_2NF
        FOREIGN KEY (ProductoID)
        REFERENCES Productos_2NF(ProductoID),

    CONSTRAINT CK_Detalle_2NF_Cantidad
        CHECK (Cantidad > 0)
);

INSERT INTO Pedidos_2NF
    (PedidoID, ClienteID, ClienteNombre, Ciudad)
SELECT DISTINCT
    PedidoID,
    ClienteID,
    ClienteNombre,
    Ciudad
FROM Ventas_1NF;

INSERT INTO Productos_2NF
    (ProductoID, ProductoNombre)
SELECT DISTINCT
    ProductoID,
    ProductoNombre
FROM Ventas_1NF;

INSERT INTO DetallePedidos_2NF
    (PedidoID, ProductoID, Cantidad)
SELECT
    PedidoID,
    ProductoID,
    Cantidad
FROM Ventas_1NF;

SELECT * FROM Pedidos_2NF;
SELECT * FROM Productos_2NF;
SELECT * FROM DetallePedidos_2NF;
GO

------ Consulta join
SELECT
    p.PedidoID,
    p.ClienteNombre,
    pr.ProductoNombre,
    d.Cantidad
FROM Pedidos_2NF AS p
INNER JOIN DetallePedidos_2NF AS d
    ON p.PedidoID = d.PedidoID
INNER JOIN Productos_2NF AS pr
    ON d.ProductoID = pr.ProductoID
ORDER BY p.PedidoID, pr.ProductoID;
GO

------ Tercera forma
CREATE TABLE Clientes_3NF (
    ClienteID VARCHAR(10) PRIMARY KEY,
    ClienteNombre NVARCHAR(100) NOT NULL,
    Ciudad NVARCHAR(100)
);

CREATE TABLE Productos_3NF (
    ProductoID VARCHAR(10) PRIMARY KEY,
    ProductoNombre NVARCHAR(100) NOT NULL
);

CREATE TABLE Pedidos_3NF (
    PedidoID INT PRIMARY KEY,
    ClienteID VARCHAR(10) NOT NULL,

    CONSTRAINT FK_Pedidos_Clientes_3NF
        FOREIGN KEY (ClienteID)
        REFERENCES Clientes_3NF(ClienteID)
);

CREATE TABLE DetallePedidos_3NF (
    PedidoID INT NOT NULL,
    ProductoID VARCHAR(10) NOT NULL,
    Cantidad INT NOT NULL,

    CONSTRAINT PK_Detalle_3NF
        PRIMARY KEY (PedidoID, ProductoID),

    CONSTRAINT FK_Detalle_Pedidos_3NF
        FOREIGN KEY (PedidoID)
        REFERENCES Pedidos_3NF(PedidoID),

    CONSTRAINT FK_Detalle_Productos_3NF
        FOREIGN KEY (ProductoID)
        REFERENCES Productos_3NF(ProductoID),

    CONSTRAINT CK_Detalle_3NF_Cantidad
        CHECK (Cantidad > 0)
);

INSERT INTO Clientes_3NF
    (ClienteID, ClienteNombre, Ciudad)
SELECT DISTINCT
    ClienteID,
    ClienteNombre,
    Ciudad
FROM Pedidos_2NF;

INSERT INTO Productos_3NF
    (ProductoID, ProductoNombre)
SELECT
    ProductoID,
    ProductoNombre
FROM Productos_2NF;

INSERT INTO Pedidos_3NF
    (PedidoID, ClienteID)
SELECT
    PedidoID,
    ClienteID
FROM Pedidos_2NF;

INSERT INTO DetallePedidos_3NF
    (PedidoID, ProductoID, Cantidad)
SELECT
    PedidoID,
    ProductoID,
    Cantidad
FROM DetallePedidos_2NF;

SELECT
    p.PedidoID,
    c.ClienteNombre,
    c.Ciudad,
    pr.ProductoNombre,
    d.Cantidad
FROM Pedidos_3NF AS p
INNER JOIN Clientes_3NF AS c
    ON p.ClienteID = c.ClienteID
INNER JOIN DetallePedidos_3NF AS d
    ON p.PedidoID = d.PedidoID
INNER JOIN Productos_3NF AS pr
    ON d.ProductoID = pr.ProductoID
ORDER BY p.PedidoID, pr.ProductoID;
GO

------ Actualizacion 2NF
UPDATE Pedidos_2NF
SET Ciudad = 'Valencia'
WHERE ClienteID = 'C01';

SELECT *
FROM Pedidos_2NF
WHERE ClienteID = 'C01';
GO

------ Actualizacion 3NF
UPDATE Clientes_3NF
SET Ciudad = 'Valencia'
WHERE ClienteID = 'C01';

SELECT *
FROM Clientes_3NF
WHERE ClienteID = 'C01';
GO

------ Resumen final
SELECT '0NF' AS FormaNormal, 1 AS NumeroTablas, 'CREATE TABLE, INSERT' AS Tecnica
UNION ALL
SELECT '1NF', 1, 'Clave compuesta, filas atomicas'
UNION ALL
SELECT '2NF', 3, 'PRIMARY KEY, FOREIGN KEY, DISTINCT'
UNION ALL
SELECT '3NF', 4, 'Nuevas entidades, JOIN';
GO

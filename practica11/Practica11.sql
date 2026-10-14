
USE PracticaDataVault;
GO

-- Parte 1: insertar la nueva venta en Stage

INSERT INTO dbo.Stage_Ventas
    (VentaID, ClienteID, ClienteNombre, ProductoID,
     ProductoNombre, FechaVenta, Cantidad, FechaCarga, RecordSource)
VALUES
    (4, 'C02', N'Luis Pérez', 'P01', N'Teclado', '2026-10-03', 5, '2026-10-14T10:30:00', 'TIENDA');
GO

SELECT *
FROM dbo.Stage_Ventas
WHERE VentaID = 4;
GO

-- Parte 2: insertar claves de negocio que no existan en los Hubs

-- Cliente nuevo o ya existente
INSERT INTO dbo.Hub_Cliente (ClienteID, FechaCarga, RecordSource)
SELECT s.ClienteID, s.FechaCarga, s.RecordSource
FROM (
    SELECT DISTINCT ClienteID, FechaCarga, RecordSource
    FROM dbo.Stage_Ventas
    WHERE VentaID = 4
) AS s
LEFT JOIN dbo.Hub_Cliente AS h
    ON h.ClienteID = s.ClienteID
WHERE h.ClienteID IS NULL;
GO

-- Producto nuevo o ya existente
INSERT INTO dbo.Hub_Producto (ProductoID, FechaCarga, RecordSource)
SELECT s.ProductoID, s.FechaCarga, s.RecordSource
FROM (
    SELECT DISTINCT ProductoID, FechaCarga, RecordSource
    FROM dbo.Stage_Ventas
    WHERE VentaID = 4
) AS s
LEFT JOIN dbo.Hub_Producto AS h
    ON h.ProductoID = s.ProductoID
WHERE h.ProductoID IS NULL;
GO

SELECT * FROM dbo.Hub_Cliente;
SELECT * FROM dbo.Hub_Producto;
GO

-- Parte 3: insertar versiones nuevas en Sat_Cliente

INSERT INTO dbo.Sat_Cliente
    (HubClienteKey, FechaCarga, ClienteNombre, RecordSource)
SELECT h.HubClienteKey,
       s.FechaCarga,
       s.ClienteNombre,
       s.RecordSource
FROM (
    SELECT DISTINCT ClienteID, ClienteNombre, FechaCarga, RecordSource
    FROM dbo.Stage_Ventas
    WHERE VentaID = 4
) AS s
JOIN dbo.Hub_Cliente AS h
    ON h.ClienteID = s.ClienteID
WHERE NOT EXISTS (
    SELECT 1
    FROM dbo.Sat_Cliente AS sc
    WHERE sc.HubClienteKey = h.HubClienteKey
      AND sc.ClienteNombre = s.ClienteNombre
      AND sc.FechaCarga = s.FechaCarga
);
GO

-- Parte 4: insertar versiones nuevas en Sat_Producto

INSERT INTO dbo.Sat_Producto
    (HubProductoKey, FechaCarga, ProductoNombre, RecordSource)
SELECT h.HubProductoKey,
       s.FechaCarga,
       s.ProductoNombre,
       s.RecordSource
FROM (
    SELECT DISTINCT ProductoID, ProductoNombre, FechaCarga, RecordSource
    FROM dbo.Stage_Ventas
    WHERE VentaID = 4
) AS s
JOIN dbo.Hub_Producto AS h
    ON h.ProductoID = s.ProductoID
WHERE NOT EXISTS (
    SELECT 1
    FROM dbo.Sat_Producto AS sp
    WHERE sp.HubProductoKey = h.HubProductoKey
      AND sp.ProductoNombre = s.ProductoNombre
      AND sp.FechaCarga = s.FechaCarga
);
GO

SELECT * FROM dbo.Sat_Cliente;
SELECT * FROM dbo.Sat_Producto;
GO

-- Parte 5: insertar el Link de venta solo si no existe

INSERT INTO dbo.Link_Venta
    (VentaID, HubClienteKey, HubProductoKey, FechaCarga, RecordSource)
SELECT s.VentaID,
       hc.HubClienteKey,
       hp.HubProductoKey,
       s.FechaCarga,
       s.RecordSource
FROM dbo.Stage_Ventas AS s
JOIN dbo.Hub_Cliente AS hc
    ON hc.ClienteID = s.ClienteID
JOIN dbo.Hub_Producto AS hp
    ON hp.ProductoID = s.ProductoID
WHERE s.VentaID = 4
  AND NOT EXISTS (
      SELECT 1
      FROM dbo.Link_Venta AS lv
      WHERE lv.VentaID = s.VentaID
  );
GO

SELECT * FROM dbo.Link_Venta WHERE VentaID = 4;
GO

-- Parte 6: insertar el Satellite de venta solo si no existe

INSERT INTO dbo.Sat_Venta
    (LinkVentaKey, FechaCarga, FechaVenta, Cantidad, RecordSource)
SELECT lv.LinkVentaKey,
       s.FechaCarga,
       s.FechaVenta,
       s.Cantidad,
       s.RecordSource
FROM dbo.Stage_Ventas AS s
JOIN dbo.Link_Venta AS lv
    ON lv.VentaID = s.VentaID
WHERE s.VentaID = 4
  AND NOT EXISTS (
      SELECT 1
      FROM dbo.Sat_Venta AS sv
      WHERE sv.LinkVentaKey = lv.LinkVentaKey
        AND sv.FechaCarga = s.FechaCarga
        AND sv.FechaVenta = s.FechaVenta
        AND sv.Cantidad = s.Cantidad
  );
GO

SELECT * FROM dbo.Sat_Venta WHERE LinkVentaKey IN (
    SELECT LinkVentaKey
    FROM dbo.Link_Venta
    WHERE VentaID = 4
);
GO

-- Parte 7: validación final

SELECT 'Stage_Ventas' AS Tabla, COUNT(*) AS Filas
FROM dbo.Stage_Ventas
WHERE VentaID = 4
UNION ALL
SELECT 'Hub_Cliente', COUNT(*)
FROM dbo.Hub_Cliente
WHERE ClienteID = 'C02'
UNION ALL
SELECT 'Hub_Producto', COUNT(*)
FROM dbo.Hub_Producto
WHERE ProductoID = 'P01'
UNION ALL
SELECT 'Link_Venta', COUNT(*)
FROM dbo.Link_Venta
WHERE VentaID = 4
UNION ALL
SELECT 'Sat_Venta', COUNT(*)
FROM dbo.Sat_Venta
WHERE LinkVentaKey IN (
    SELECT LinkVentaKey
    FROM dbo.Link_Venta
    WHERE VentaID = 4
);
GO

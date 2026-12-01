/* =========================================================
   PASO 2.1: PRUEBA DE CONEXIÓN (EVIDENCIA 2.1)
   ========================================================= */
SELECT
    DB_NAME() AS BaseDeDatos,
    ORIGINAL_LOGIN() AS UsuarioConectado;


/* =========================================================
   PASO 2.3a: RECUENTOS DE TABLAS (EVIDENCIA 2.3a)
   ========================================================= */
SELECT COUNT(*) AS Clientes FROM dbo.Clientes;     -- Esperado: 10
SELECT COUNT(*) AS Productos FROM dbo.Productos;   -- Esperado: 12
SELECT COUNT(*) AS Tiendas FROM dbo.Tiendas;       -- Esperado: 4
SELECT COUNT(*) AS Ventas FROM dbo.Ventas;         -- Esperado: 30


/* =========================================================
   PASO 2.3b: VALIDACIÓN DE LA VISTA (EVIDENCIA 2.3b)
   ========================================================= */
SELECT COUNT(*) AS FilasVista FROM etl.vw_ventas_extraccion; -- Esperado: 30
SELECT TOP (10) * FROM etl.vw_ventas_extraccion;


/* =========================================================
   PASO 2.3c: COMPROBACIÓN DE IMPORTES (EVIDENCIA 2.3c)
   ========================================================= */
-- 1. Ventas netas por categoría
SELECT Categoria, SUM(ImporteNeto) AS VentasNetas
FROM etl.vw_ventas_extraccion
GROUP BY Categoria
ORDER BY VentasNetas DESC;

-- 2. Facturas y ventas netas por tienda y canal
SELECT NombreTienda, Canal,
       COUNT(DISTINCT NumeroFactura) AS NumeroFacturas,
       SUM(ImporteNeto) AS VentasNetas
FROM etl.vw_ventas_extraccion
GROUP BY NombreTienda, Canal
ORDER BY VentasNetas DESC;

-- 3. Facturas y ventas netas por cliente
SELECT ClienteId, NombreCliente,
       COUNT(DISTINCT NumeroFactura) AS NumeroFacturas,
       SUM(ImporteNeto) AS VentasNetas
FROM etl.vw_ventas_extraccion
GROUP BY ClienteId, NombreCliente
ORDER BY VentasNetas DESC;
-- Parte 4.4: prueba SCD2. Tras cambiar C001 a Zaragoza en Silver (celda 5 de NB_02), ejecutar el procedimiento
EXEC gold.sp_Load_Dim_Customer;

-- Esperado: 2 filas para C001 (Madrid caducada con ValidTo e IsCurrent = 0, y Zaragoza vigente)
SELECT CustomerKey, CustomerCode, FirstName, LastName, City, ValidFrom, ValidTo, IsCurrent
FROM gold.Dim_Customer
WHERE CustomerCode = 'C001'
ORDER BY CustomerKey;

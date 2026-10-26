# Ejercicio 11 - Carga incremental en Data Vault

## Objetivo

Añadir una nueva venta al sistema sin volver a ejecutar los `INSERT` iniciales del Raw Vault ni generar duplicados en las tablas de negocio o histórico.

La nueva venta es:

- `VentaID`: 4
- `ClienteID`: C02
- `ProductoID`: P01
- `FechaVenta`: 2026-10-03
- `Cantidad`: 5
- `FechaCarga`: 2026-10-14T10:30:00
- `RecordSource`: TIENDA

---

## 1. Captura del Stage

Ejecuta la consulta de la nueva venta en `Stage_Ventas` y guarda la captura en este punto.

```sql
SELECT *
FROM dbo.Stage_Ventas
WHERE VentaID = 4;
```

![alt text](./img/image.png)

---

## 2. Captura de los Hubs

Comprueba si se han insertado las claves que faltaban en `Hub_Cliente` y `Hub_Producto`.

```sql
SELECT * FROM dbo.Hub_Cliente;
SELECT * FROM dbo.Hub_Producto;
```

![alt text](./img/image-1.png)

---

## 3. Captura de los Satellites

Comprueba si se han insertado solo las versiones nuevas en `Sat_Cliente` y `Sat_Producto`.

```sql
SELECT * FROM dbo.Sat_Cliente;
SELECT * FROM dbo.Sat_Producto;
```

![alt text](./img/image-2.png)

---

## 4. Captura del Link y del Satellite de ventas

Comprueba que el `Link_Venta` y `Sat_Venta` se han insertado solo para la nueva venta y sin duplicar la información existente.

```sql
SELECT * FROM dbo.Link_Venta WHERE VentaID = 4;
SELECT * FROM dbo.Sat_Venta WHERE LinkVentaKey IN (
    SELECT LinkVentaKey
    FROM dbo.Link_Venta
    WHERE VentaID = 4
);
```

![alt text](./img/image-3.png)

---

## 5. Validación final

Ejecuta la comprobación final y deja la captura final como evidencia de que la carga incremental ha funcionado.

```sql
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
```

![alt text](./img/image-4.png)

---

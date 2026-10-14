Vamos a crear un ejemplo sencillo de un **Data Mart de Ventas utilizando la metodología Kimball**, ejecutable directamente en **SQL Server Management Studio (SSMS)**. Es decir, pasar de una tabla `Stage` a un modelo dimensional (*Star Schema*) mediante SQL.

## 1. Escenario

Una pequeña tienda vende tres productos y quiere analizar:

- ¿Cuántas unidades se han vendido?
- ¿Cuánto dinero se ha facturado?
- ¿Qué producto genera más ventas?

Construiremos un Data Mart con **dos dimensiones y una tabla de hechos**.

```
Stage_Ventas
    |
    v
ETL con SQL (transformación y carga)
    |
    v
Data Mart de Ventas (Star Schema)
    |-- DimProducto
    |-- DimFecha
    `-- FactVentas
```

## 2. Crear la base de datos

```sql
CREATE DATABASE KimballTienda;
GO

USE KimballTienda;
GO
```

![Base de datos creada](./img/00-base-datos-kimball.png)

## 3. Crear Stage: recibir los datos

La tabla `Stage_Ventas` simula los datos procedentes de la aplicación de ventas.

```sql
CREATE TABLE Stage_Ventas (
    VentaID INT PRIMARY KEY,
    Fecha DATE,
    ProductoID INT,
    Producto NVARCHAR(50),
    Cantidad INT,
    Precio DECIMAL(10,2)
);

INSERT INTO Stage_Ventas VALUES
(1, '2026-10-01', 101, 'Teclado', 2, 25.00),
(2, '2026-10-01', 102, 'Ratón', 3, 15.00),
(3, '2026-10-02', 101, 'Teclado', 1, 25.00),
(4, '2026-10-02', 103, 'Monitor', 2, 150.00);

SELECT * FROM Stage_Ventas;
```

![Stage de ventas](./img/01-stage-ventas.png)

**Resultado de `Stage_Ventas`:**

| VentaID | Fecha | ProductoID | Producto | Cantidad | Precio |
| --- | --- | --- | --- | --- | --- |
| 1 | 2026-10-01 | 101 | Teclado | 2 | 25.00 |
| 2 | 2026-10-01 | 102 | Ratón | 3 | 15.00 |
| 3 | 2026-10-02 | 101 | Teclado | 1 | 25.00 |
| 4 | 2026-10-02 | 103 | Monitor | 2 | 150.00 |

Todavía no tenemos un modelo dimensional: solo hemos recibido los datos.

## 4. Crear las dimensiones

Las dimensiones contienen atributos descriptivos para analizar los hechos.

### 4.1. DimProducto

```sql
CREATE TABLE DimProducto (
    ProductoKey INT IDENTITY(1,1) PRIMARY KEY,
    ProductoID INT,
    Producto NVARCHAR(50)
);

INSERT INTO DimProducto (ProductoID, Producto)
SELECT DISTINCT ProductoID, Producto
FROM Stage_Ventas;

SELECT * FROM DimProducto;
```

![Dimensión Producto](./img/02-dim-producto.png)

**Resultado ilustrativo** (los valores generados por `IDENTITY` pueden variar de orden):

| ProductoKey | ProductoID | Producto |
| --- | --- | --- |
| 1 | 101 | Teclado |
| 2 | 102 | Ratón |
| 3 | 103 | Monitor |

`ProductoKey` es una **surrogate key** (clave sustituta generada para el Data Warehouse); `ProductoID` es la clave de negocio procedente del sistema de origen.

### 4.2. DimFecha

Para simplificar usamos fechas de tipo `DATE` como claves. En proyectos reales es habitual utilizar una clave entera `YYYYMMDD` e incluir atributos del calendario.

```sql
CREATE TABLE DimFecha (
    FechaKey DATE PRIMARY KEY
);

INSERT INTO DimFecha (FechaKey)
SELECT DISTINCT Fecha
FROM Stage_Ventas;

SELECT * FROM DimFecha;
```

![Dimensión Fecha](./img/03-dim-fecha.png)

FechaKey

---

2026-10-01

---

2026-10-02

---

## 5. Crear la tabla de hechos FactVentas

La tabla de hechos almacena medidas de negocio:

- `Cantidad`: unidades vendidas.
- `Importe`: dinero facturado.

La **granularidad (*grain*)** es una fila por cada venta registrada en `Stage_Ventas`.

```sql
CREATE TABLE FactVentas (
    VentaID INT PRIMARY KEY,
    FechaKey DATE NOT NULL,
    ProductoKey INT NOT NULL,
    Cantidad INT,
    Importe DECIMAL(12,2),

    FOREIGN KEY (FechaKey)
        REFERENCES DimFecha(FechaKey),

    FOREIGN KEY (ProductoKey)
        REFERENCES DimProducto(ProductoKey)
);
```

![Esquema de FactVentas](./img/04-fact-ventas-esquema.png)

## 6. Ejecutar el ETL: Stage → Data Mart

Leemos los datos de `Stage_Ventas`, buscamos las claves de las dimensiones, calculamos el importe e insertamos los resultados en la tabla de hechos.

```sql
INSERT INTO FactVentas
    (VentaID, FechaKey, ProductoKey, Cantidad, Importe)
SELECT
    s.VentaID,
    f.FechaKey,
    p.ProductoKey,
    s.Cantidad,
    s.Cantidad * s.Precio
FROM Stage_Ventas AS s
INNER JOIN DimProducto AS p
    ON s.ProductoID = p.ProductoID
INNER JOIN DimFecha AS f
    ON s.Fecha = f.FechaKey;
```

![ETL Kimball](./img/05-etl-kimball.png)

**¿Qué hace este ETL?**

1. Lee los registros desde Stage.
2. Busca la clave sustituta `ProductoKey` de cada producto.
3. Asocia cada venta con la fecha correspondiente.
4. Calcula `Importe = Cantidad × Precio`.
5. Inserta los resultados en `FactVentas`.

**Observación:** se realiza una transformación ETL sin crear tablas intermedias adicionales.

## 7. Consultar nuestro Data Mart

Calculamos las ventas por producto:

```sql
SELECT
    p.Producto,
    SUM(f.Cantidad) AS UnidadesVendidas,
    SUM(f.Importe) AS TotalVentas
FROM FactVentas AS f
INNER JOIN DimProducto AS p
    ON f.ProductoKey = p.ProductoKey
GROUP BY p.Producto
ORDER BY TotalVentas DESC;
```

![Consulta del Data Mart](./img/06-consulta-data-mart.png)

**Resultado esperado de la consulta:**

| Producto | UnidadesVendidas | TotalVentas |
| --- | --- | --- |
| Monitor | 2 | 300.00 |
| Teclado | 3 | 75.00 |
| Ratón | 3 | 45.00 |

El total general, calculado a partir de esos resultados, es de **8 unidades** y **420,00** de importe vendido.

### Ventas totales por producto

```
Monitor  | ████████████████████ 300,00
Teclado  | █████                 75,00
Ratón    | ███                   45,00
```

## 8. ¿Qué hemos aprendido de Kimball?

| Elemento | Objeto SQL Server | Función |
| --- | --- | --- |
| Stage | `Stage_Ventas` | Recibir los datos originales |
| Dimensión | `DimProducto` | Describir productos |
| Dimensión | `DimFecha` | Organizar las fechas |
| Hechos | `FactVentas` | Registrar cantidades e importes |
| ETL | `INSERT INTO ... SELECT` | Transformar y cargar los datos |
| Data Mart | Conjunto de dimensiones y hechos | Facilitar el análisis |

No hemos necesitado crear un EDW corporativo normalizado en 3NF ni tablas intermedias persistentes adicionales.

**¿Por qué es un ejemplo de Kimball?** Porque organizamos la información alrededor de un proceso de negocio —las ventas— usando tablas de hechos y dimensiones, en vez de comenzar con un EDW normalizado.

Este es un **Data Mart dimensional mínimo**. Una implementación empresarial de Kimball también consideraría dimensiones conformadas compartidas, cargas incrementales, cambios históricos (SCD) y controles de calidad.

> **Nota :** este script está diseñado para una primera ejecución secuencial en una base de datos nueva. Para ejecutarlo varias veces se necesitarían controles de existencia, prevención de duplicados y lógica de carga incremental. La inserción con `SELECT DISTINCT` supone que cada `ProductoID` tiene un único nombre coherente en Stage.
>
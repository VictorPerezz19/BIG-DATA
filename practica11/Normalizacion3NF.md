### 0. Preparación del entorno en SQL Server

Primero creamos una base de datos para realizar la práctica.

```sql
CREATE DATABASE NormalizacionVentas;
GO

USE NormalizacionVentas;
GO
```

![Entorno SQL Server](./img/00-entorno-sql-server.png)

### Tabla inicial sin normalizar (0NF)

Nuestra empresa almacena los pedidos y sus productos en una tabla llamada `Ventas_0NF`.

```sql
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
```

![Tabla inicial sin normalizar](./img/01-tabla-inicial-0nf.png)

**Resultado:**

| PedidoID | ClienteNombre | Ciudad | Productos | Cantidades |
| --- | --- | --- | --- | --- |
| 101 | Ana García | Madrid | Teclado, Ratón | 1, 2 |
| 102 | Luis Pérez | Sevilla | Monitor | 1 |
| 103 | Ana García | Madrid | Teclado, Monitor | 2, 1 |

El principal problema es que tenemos múltiples productos y cantidades almacenados en una misma celda como listas de texto.

Por ejemplo, para consultar los pedidos que contienen el producto `Ratón`, tendríamos que interpretar el texto contenido en `Productos`, en lugar de trabajar con una relación entre tablas.

---

## 1. Primera Forma Normal (1NF)

### ¿Qué debemos conseguir?

Una tabla en 1NF debe tener valores atómicos, sin grupos repetitivos, y cada fila debe ser identificable de manera única.

En nuestro ejemplo necesitamos:

1. Convertir cada producto vendido en una fila independiente.
2. Crear un identificador para cada cliente y producto.
3. Utilizar una clave primaria compuesta `(PedidoID, ProductoID)` para identificar las líneas de pedido.

### Paso 1. Crear la tabla en 1NF

```sql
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
```

![Creación de la tabla en 1NF](./img/02-ventas-1nf-creacion.png)

Observa dos aspectos importantes:

**`PRIMARY KEY (PedidoID, ProductoID)`:** estamos definiendo una clave primaria compuesta. Así podemos tener varias filas con el mismo `PedidoID`, siempre que correspondan a productos diferentes.

**`Cantidad INT`:** la cantidad ya es un valor numérico individual, no una lista de valores almacenada como texto.

### Paso 2. Insertar los datos normalizados

```sql
INSERT INTO Ventas_1NF
    (PedidoID, ClienteID, ClienteNombre, Ciudad,
     ProductoID, ProductoNombre, Cantidad)
VALUES
    (101, 'C01', 'Ana García', 'Madrid',
     'P01', 'Teclado', 1),

    (101, 'C01', 'Ana García', 'Madrid',
     'P02', 'Ratón', 2),

    (102, 'C02', 'Luis Pérez', 'Sevilla',
     'P03', 'Monitor', 1),

    (103, 'C01', 'Ana García', 'Madrid',
     'P01', 'Teclado', 2),

    (103, 'C01', 'Ana García', 'Madrid',
     'P03', 'Monitor', 1);
```

![Inserción de datos en 1NF](./img/03-ventas-1nf-insert.png)

Estos registros reproducen la información de `Ventas_0NF`, pero ahora están representados correctamente como filas individuales. En una migración real automatizaríamos esta transformación desde los datos originales, utilizando reglas para asociar cada producto con su cantidad.

### Paso 3. Comprobar la tabla

```sql
SELECT
    PedidoID,
    ClienteNombre,
    ProductoNombre,
    Cantidad
FROM Ventas_1NF
ORDER BY PedidoID, ProductoID;
```

![Consulta de la tabla en 1NF](./img/04-ventas-1nf-consulta.png)

| PedidoID | ClienteNombre | ProductoNombre | Cantidad |
| --- | --- | --- | --- |
| 101 | Ana García | Teclado | 1 |
| 101 | Ana García | Ratón | 2 |
| 102 | Luis Pérez | Monitor | 1 |
| 103 | Ana García | Teclado | 2 |
| 103 | Ana García | Monitor | 1 |

### ¿Qué problema sigue existiendo?

Aunque ya cumplimos la 1NF, almacenamos datos redundantes:

- `ProductoNombre` se repite en cada venta del mismo producto.
- `ClienteNombre` y `Ciudad` se repiten en cada línea de pedido.
- `Cantidad` depende de ambos identificadores: `PedidoID` y `ProductoID`.

Las dependencias funcionales relevantes son:

- `PedidoID → ClienteID`
- `ProductoID → ProductoNombre`
- `(PedidoID, ProductoID) → Cantidad`

Como algunos atributos dependen solo de una parte de la clave primaria compuesta, todavía no estamos en 2NF.

---

## 2. Segunda Forma Normal (2NF)

### ¿Qué debemos conseguir?

Para cumplir 2NF, una tabla debe estar en 1NF y cada atributo no clave debe depender de toda la clave candidata, sin dependencias parciales.

Dividiremos nuestra tabla en:

- `Pedidos_2NF`
- `Productos_2NF`
- `DetallePedidos_2NF`

El objetivo es que los atributos propios de un producto no dependan de una parte de la clave de `DetallePedidos`.

### Paso 1. Crear las tablas

```sql
-- Tabla de pedidos
CREATE TABLE Pedidos_2NF (
    PedidoID INT PRIMARY KEY,
    ClienteID VARCHAR(10) NOT NULL,
    ClienteNombre NVARCHAR(100) NOT NULL,
    Ciudad NVARCHAR(100)
);

-- Tabla de productos
CREATE TABLE Productos_2NF (
    ProductoID VARCHAR(10) PRIMARY KEY,
    ProductoNombre NVARCHAR(100) NOT NULL
);

-- Tabla de detalle de pedidos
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
```

![Creación de tablas en 2NF](./img/05-tablas-2nf-creacion.png)

Hemos trasladado los atributos a las tablas donde corresponden. Además, las claves foráneas (`FOREIGN KEY`) impiden insertar una línea de pedido que haga referencia a un pedido o producto inexistente.

### Paso 2. Migrar los datos desde la tabla 1NF

Aquí utilizaremos `SELECT DISTINCT`, una operación muy útil en ingeniería de datos para obtener combinaciones únicas.

Primero cargamos los pedidos:

```sql
INSERT INTO Pedidos_2NF
    (PedidoID, ClienteID, ClienteNombre, Ciudad)
SELECT DISTINCT
    PedidoID,
    ClienteID,
    ClienteNombre,
    Ciudad
FROM Ventas_1NF;
```

![Carga de pedidos en 2NF](./img/06-pedidos-2nf-insert.png)

Después cargamos los productos:

```sql
INSERT INTO Productos_2NF
    (ProductoID, ProductoNombre)
SELECT DISTINCT
    ProductoID,
    ProductoNombre
FROM Ventas_1NF;
```

![Carga de productos en 2NF](./img/07-productos-2nf-insert.png)

Finalmente cargamos los detalles:

```sql
INSERT INTO DetallePedidos_2NF
    (PedidoID, ProductoID, Cantidad)
SELECT
    PedidoID,
    ProductoID,
    Cantidad
FROM Ventas_1NF;
```

![Carga del detalle de pedidos 2NF](./img/08-detalle-2nf-insert.png)

**Importante:** `DISTINCT` elimina filas duplicadas, pero no resuelve conflictos entre datos. Si el mismo `ProductoID` aparece con dos nombres diferentes, primero debemos corregir esa inconsistencia. En este ejemplo partimos de datos coherentes.

### Paso 3. Comprobar las tres tablas

```sql
SELECT * FROM Pedidos_2NF;
SELECT * FROM Productos_2NF;
SELECT * FROM DetallePedidos_2NF;
```

![Consulta de las tablas en 2NF](./img/09-tablas-2nf-consulta.png)

**Pedidos_2NF**

| PedidoID | ClienteID | ClienteNombre | Ciudad |
| --- | --- | --- | --- |
| 101 | C01 | Ana García | Madrid |
| 102 | C02 | Luis Pérez | Sevilla |
| 103 | C01 | Ana García | Madrid |

**Productos_2NF**

| ProductoID | ProductoNombre |
| --- | --- |
| P01 | Teclado |
| P02 | Ratón |
| P03 | Monitor |

**DetallePedidos_2NF**

| PedidoID | ProductoID | Cantidad |
| --- | --- | --- |
| 101 | P01 | 1 |
| 101 | P02 | 2 |
| 102 | P03 | 1 |
| 103 | P01 | 2 |
| 103 | P03 | 1 |

### Paso 4. Recuperar los datos utilizando JOIN

Una duda habitual es: si dividimos los datos en varias tablas, ¿cómo volvemos a consultarlos juntos?

Utilizando `JOIN`:

```sql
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
```

![Consulta con JOIN en 2NF](./img/10-join-2nf.png)

Este resultado reconstruye la información de ventas sin necesidad de repetir el nombre de cada producto en la tabla de detalle.

### ¿Qué problema queda pendiente?

Observa que `Pedidos_2NF` sigue conteniendo:

`PedidoID`, `ClienteID`, `ClienteNombre`, `Ciudad`

Y existe esta dependencia:

`PedidoID → ClienteID → ClienteNombre, Ciudad`

Esto significa que los datos descriptivos del cliente dependen de `ClienteID`, que a su vez depende de `PedidoID`.

Es una **dependencia transitiva** que debemos eliminar para alcanzar 3NF.

---

## 3. Tercera Forma Normal (3NF)

### ¿Qué debemos conseguir?

Una tabla cumple 3NF si está en 2NF y, formalmente, para cada dependencia funcional no trivial `X → A`, se cumple al menos una de estas condiciones: `X` es superclave o `A` es un atributo primo (pertenece a alguna clave candidata).

En nuestro ejemplo práctico, esto implica eliminar la dependencia transitiva entre pedido y datos descriptivos del cliente.

Crearemos una tabla `Clientes_3NF` y dejaremos únicamente `ClienteID` como clave foránea en `Pedidos_3NF`.

### Paso 1. Crear el modelo final

```sql
-- 1. Clientes
CREATE TABLE Clientes_3NF (
    ClienteID VARCHAR(10) PRIMARY KEY,
    ClienteNombre NVARCHAR(100) NOT NULL,
    Ciudad NVARCHAR(100)
);

-- 2. Productos
CREATE TABLE Productos_3NF (
    ProductoID VARCHAR(10) PRIMARY KEY,
    ProductoNombre NVARCHAR(100) NOT NULL
);

-- 3. Pedidos
CREATE TABLE Pedidos_3NF (
    PedidoID INT PRIMARY KEY,
    ClienteID VARCHAR(10) NOT NULL,

    CONSTRAINT FK_Pedidos_Clientes_3NF
        FOREIGN KEY (ClienteID)
        REFERENCES Clientes_3NF(ClienteID)
);

-- 4. Detalle de pedidos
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
```

![Modelo final en 3NF](./img/11-modelo-final-3nf.png)

### Paso 2. Cargar los clientes

Extraemos los clientes únicos desde la tabla de pedidos en 2NF.

```sql
INSERT INTO Clientes_3NF
    (ClienteID, ClienteNombre, Ciudad)
SELECT DISTINCT
    ClienteID,
    ClienteNombre,
    Ciudad
FROM Pedidos_2NF;
```

![Carga de clientes en 3NF](./img/12-clientes-3nf-insert.png)

### Paso 3. Cargar productos y pedidos

```sql
-- Copiar productos
INSERT INTO Productos_3NF
    (ProductoID, ProductoNombre)
SELECT
    ProductoID,
    ProductoNombre
FROM Productos_2NF;

-- Copiar pedidos sin datos descriptivos del cliente
INSERT INTO Pedidos_3NF
    (PedidoID, ClienteID)
SELECT
    PedidoID,
    ClienteID
FROM Pedidos_2NF;
```

![Carga de productos y pedidos en 3NF](./img/13-productos-pedidos-3nf.png)

Observa que ya no incluimos `ClienteNombre` ni `Ciudad` en `Pedidos_3NF`.

### Paso 4. Cargar el detalle de pedidos

```sql
INSERT INTO DetallePedidos_3NF
    (PedidoID, ProductoID, Cantidad)
SELECT
    PedidoID,
    ProductoID,
    Cantidad
FROM DetallePedidos_2NF;
```

![Carga del detalle de pedidos en 3NF](./img/14-detalle-3nf-insert.png)

### Paso 5. Consultar el modelo normalizado

Ahora necesitamos cuatro tablas para reconstruir la información completa de las ventas:

```sql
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
```

![Consulta del modelo final en 3NF](./img/15-consulta-modelo-3nf.png)

El resultado conserva las cinco líneas originales de venta, pero los datos ahora están distribuidos correctamente en entidades relacionadas.

---

## 4. Verificar por qué 3NF es más conveniente

Imagina que la clienta Ana García cambia de ciudad y ahora vive en Valencia.

### Antes de 3NF

En la tabla `Pedidos_2NF` tendríamos que actualizar todos los pedidos históricos que contienen los datos descriptivos de Ana.

```sql
UPDATE Pedidos_2NF
SET Ciudad = 'Valencia'
WHERE ClienteID = 'C01';
```

![Actualización antes de 3NF](./img/16-update-2nf-before.png)

En este ejemplo se actualizan dos registros. En una empresa con miles de pedidos podrían verse afectadas miles de filas.

### Después de 3NF

Ahora basta con actualizar la información de la clienta una sola vez.

```sql
UPDATE Clientes_3NF
SET Ciudad = 'Valencia'
WHERE ClienteID = 'C01';

SELECT *
FROM Clientes_3NF
WHERE ClienteID = 'C01';
```

![Actualización después de 3NF](./img/17-update-3nf-after.png)

**Resultado:**

| ClienteID | ClienteNombre | Ciudad |
| --- | --- | --- |
| C01 | Ana García | Valencia |

Todos los pedidos relacionados consultarán automáticamente la ciudad actual de la clienta, porque utilizan la misma referencia `ClienteID`.

Este ejemplo supone que queremos almacenar la ciudad actual. Si necesitáramos conocer la ciudad que tenía la clienta en la fecha de cada pedido, deberíamos modelar también esa información histórica.

---

## 5. Resumen del proceso de normalización

1. **0NF — Datos sin normalizar:** una tabla contiene varios productos y cantidades en campos de texto.
2. **1NF — Valores atómicos:** convertimos cada producto vendido en una fila y establecemos la clave compuesta.
3. **2NF — Eliminar dependencias parciales:** separamos `Pedidos`, `Productos` y `DetallePedidos`.
4. **3NF — Eliminar dependencias transitivas:** separamos `Clientes` y utilizamos claves foráneas para relacionar las cuatro tablas.

| Forma normal | Número de tablas | Técnica SQL principal |
| --- | --- | --- |
| 0NF | 1 | `CREATE TABLE`, `INSERT` |
| 1NF | 1 | Clave primaria compuesta, filas atómicas |
| 2NF | 3 | `PRIMARY KEY`, `FOREIGN KEY`, `SELECT DISTINCT` |
| 3NF | 4 | Nuevas entidades, relaciones con `FOREIGN KEY`, `JOIN` |

## 6. Aplicación en un Enterprise Data Warehouse (EDW) de Inmon

En un proyecto real de ingeniería de datos, la normalización puede integrarse dentro de un proceso ETL/ELT.

Por ejemplo, podríamos recibir ventas desde un ERP y desde una tienda online, almacenarlas inicialmente en Stage y después transformarlas en entidades normalizadas dentro del EDW.

**Stage → EDW (3NF) → Data Mart**

- **Stage:** datos de sistemas de origen.
- **EDW (3NF):** `Clientes`, `Productos`, `Pedidos`, `DetallePedidos`.
- **Data Mart:** modelo dimensional con `FactVentas`, `DimClientes`, `DimProductos`.

En este escenario, nuestro modelo de cuatro tablas podría representar una parte del EDW. Posteriormente se construirían los Data Marts para responder preguntas como qué productos se venden más, qué clientes generan más ingresos o cómo evolucionan las ventas por región.

La diferencia fundamental es que **normalizar hasta 3NF busca una organización consistente de los datos, mientras que diseñar un Data Mart dimensional busca facilitar el análisis de negocio**.
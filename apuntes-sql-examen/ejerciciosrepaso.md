## Sección 1 · Consultas con JOIN

### Pregunta 1

El equipo de Datos va a construir la tabla de hechos de ventas internacionales. Antes de automatizar la carga, Tomás te pide comprobar a mano que las facturas cruzan correctamente con sus tres dimensiones: cliente, unidad y cuenta.

Muestra las facturas emitidas en el **T3 de 2026** a clientes de **fuera de España** cuyo importe sea de **al menos 80.000 €**.

- Columnas: `factura_id`, `fecha_emision`, `razon_social`, `pais`, `unidad` (nombre de la unidad), `cuenta` (nombre de la cuenta), `importe`.
- Orden: de mayor a menor importe.


```sql
SELECT f.factura_id, f.fecha_emision, c.razon_social, c.pais, u.nombre AS unidad, cu.nombre AS cuenta, f.importe
FROM facturas f
JOIN clientes c ON c.cliente_id = f.cliente_id
JOIN unidades u ON u.unidad_id = f.unidad_id
JOIN cuentas cu ON cu.cuenta_id = f.cuenta_id
WHERE f.fecha_emision BETWEEN '2026-07-01' AND '2026-09-30'
    AND f.importe > '80000'
    AND c.pais != 'ES'
ORDER BY f.importe DESC;
```

**Salida esperada:**

| factura_id | fecha_emision | razon_social | pais | unidad | cuenta | importe |
| --- | --- | --- | --- | --- | --- | --- |
| 56 | 2026-08-10 | Aceros Regiomontanos S.A. de C.V. | MX | Proyectos | Proyectos llave en mano | 128000.00 |
| 51 | 2026-07-16 | Aceros Regiomontanos S.A. de C.V. | MX | Ventas LatAm | Material eléctrico | 111800.00 |
| 64 | 2026-09-08 | Aceros Regiomontanos S.A. de C.V. | MX | Ventas LatAm | Herramienta industrial | 100400.00 |
| 52 | 2026-07-22 | Lusitana de Energia Lda. | PT | Ventas Iberia | Material eléctrico | 88200.00 |
| 57 | 2026-08-12 | Minera Sierra Alta S.A. de C.V. | MX | Ventas LatAm | Herramienta industrial | 88000.00 |

---

## Sección 2 · Subconsultas

### Pregunta 2

Antes de publicar la facturación en la capa de consumo, el pipeline debe señalar los valores atípicos para que alguien los revise.

Con una **subconsulta escalar**, lista las facturas cuyo importe supera **el doble del importe medio** de todas las facturas.

- Columnas: `factura_id`, `razon_social`, `fecha_emision`, `importe`.
- Orden: de mayor a menor importe.


```sql
SELECT factura_id, razon_social, fecha_emision, importe
FROM facturas f
JOIN clientes c ON c.cliente_id = f.cliente_id
WHERE importe > (
        SELECT AVG(importe) * 2  
        FROM facturas
)
ORDER BY f.importe DESC;
```

**Salida esperada:**

| factura_id | razon_social | fecha_emision | importe |
| --- | --- | --- | --- |
| 42 | Naviera Atlántida S.A. | 2026-06-15 | 211200.00 |
| 10 | Naviera Atlántida S.A. | 2026-02-10 | 184000.00 |
| 59 | Naviera Atlántida S.A. | 2026-08-25 | 176000.00 |
| 26 | Construcciones Peñalara S.A. | 2026-04-15 | 170000.00 |
| 28 | Naviera Atlántida S.A. | 2026-04-21 | 156800.00 |
| 43 | Minera Sierra Alta S.A. de C.V. | 2026-06-18 | 144600.00 |
| 33 | Hormigones del Sur S.A. | 2026-05-12 | 142400.00 |
| 9 | Minera Sierra Alta S.A. de C.V. | 2026-02-05 | 134000.00 |
| 49 | Hormigones del Sur S.A. | 2026-07-08 | 133600.00 |

### Pregunta 3

Riesgos sospecha que los cobros de la cartera que gestionan los empleados con puesto `Comercial` no están bien conciliados y pide una cifra de control antes de lanzar el proceso de conciliación.

**Sin usar `JOIN`**, con subconsultas anidadas a **tres niveles** (cobros → facturas → clientes → empleados), obtén por método de cobro el número de cobros y el importe total cobrado en facturas de clientes cuyo gestor tiene el puesto `Comercial`.

- Columnas: `metodo`, `cobros`, `importe_cobrado`.
- Orden: de mayor a menor importe cobrado.


```sql
SELECT metodo, COUNT(*) AS cobros, SUM(importe) AS importe_cobrado
FROM cobros 
WHERE factura_id IN (
    SELECT factura_id
    FROM facturas
    WHERE cliente_id IN (
        SELECT cliente_id
        FROM clientes
        WHERE gestor_id IN (
            SELECT empleado_id
            FROM empleados
            WHERE puesto = 'Comercial'
        )
    )
)
GROUP BY metodo
ORDER BY importe_cobrado DESC
```

**Salida esperada:**

| metodo | cobros | importe_cobrado |
| --- | --- | --- |
| Transferencia | 3 | 228000.00 |
| Domiciliación | 7 | 81000.00 |
| Pagaré | 2 | 66000.00 |

---

## Sección 3 · CTE

### Pregunta 4

El cálculo «importe cobrado por factura» se va a reutilizar en varios procesos del equipo, así que conviene aislarlo como un paso con nombre.

Define una **CTE** que obtenga el importe cobrado de cada factura y úsala para listar las facturas con **cobro parcial**: han recibido algún cobro, pero no están totalmente cobradas.

- Columnas: `factura_id`, `razon_social`, `importe`, `cobrado`, `pendiente`.
- Orden: de mayor a menor saldo pendiente y, en caso de empate, por `factura_id`.


```sql
WITH CobrosPorFactura AS (
    SELECT factura_id, SUM(importe) AS cobrado
    FROM cobros
    GROUP BY factura_id
)
SELECT 
    f.factura_id, 
    c.razon_social, 
    f.importe, 
    cpf.cobrado, 
    (f.importe - cpf.cobrado) AS pendiente
FROM facturas f
JOIN clientes c ON f.cliente_id = c.cliente_id
JOIN CobrosPorFactura cpf ON f.factura_id = cpf.factura_id
WHERE cpf.cobrado < f.importe 
ORDER BY pendiente DESC, f.factura_id ASC;
```

**Salida esperada:**

| factura_id | razon_social | importe | cobrado | pendiente |
| --- | --- | --- | --- | --- |
| 33 | Hormigones del Sur S.A. | 142400.00 | 40000.00 | 102400.00 |
| 42 | Naviera Atlántida S.A. | 211200.00 | 120000.00 | 91200.00 |
| 11 | Construcciones Peñalara S.A. | 108000.00 | 28000.00 | 80000.00 |
| 27 | Minera Sierra Alta S.A. de C.V. | 119000.00 | 50000.00 | 69000.00 |
| 16 | Hormigones del Sur S.A. | 117000.00 | 60000.00 | 57000.00 |
| 51 | Aceros Regiomontanos S.A. de C.V. | 111800.00 | 60000.00 | 51800.00 |
| 48 | Logística Moncayo S.L. | 63000.00 | 30000.00 | 33000.00 |
| 29 | Ferragens do Douro Lda. | 49000.00 | 24000.00 | 25000.00 |
| 41 | Talleres Ebro S.L. | 25200.00 | 12000.00 | 13200.00 |

### Pregunta 5

El equipo comercial quiere saber en qué países y segmentos de cliente se concentró la facturación del T3.

Resuélvelo como un pipeline de **CTE encadenadas**, donde cada una se apoya en la anterior:

1. `facturas_t3`: las facturas emitidas en el T3 de 2026.
2. `enriquecidas`: las facturas anteriores con el país y el segmento de su cliente.
3. `por_segmento`: número de facturas e importe por país y segmento.

La consulta final muestra las combinaciones de país y segmento que facturaron **200.000 € o más**.

- Columnas: `pais`, `segmento`, `facturas`, `importe`.
- Orden: de mayor a menor importe.


```sql
WITH facturas_t3 AS(
    SELECT factura_id, cliente_id
    FROM facturas
    WHERE fecha_emision BETWEEN '2026-07-01' AND '2026-09-30'
),
enriquecidas AS(
    SELECT f.factura_id, pais, segmento
    FROM facturas_t3 f
    JOIN clientes c ON c.cliente_id = f.cliente_id
),
por_segmento AS(
    SELECT COUNT(e.factura_id) AS facturas, SUM(f.importe) AS importe, e.pais, e.segmento
    FROM enriquecidas e
    JOIN facturas f ON f.factura_id = e.factura_id
    GROUP BY e.pais, e.segmento
) 
SELECT pais, segmento, facturas, importe
FROM por_segmento
WHERE importe > 200000
ORDER BY importe DESC;



-- CTE recursiva
```

**Salida esperada:**

| pais | segmento | facturas | importe |
| --- | --- | --- | --- |
| ES | Gran cuenta | 8 | 528000.00 |
| MX | Gran cuenta | 4 | 428200.00 |
| PT | Distribuidor | 3 | 214600.00 |

### Pregunta 6

Para la dimensión organizativa del modelo analítico hay que aplanar la jerarquía que guarda `dbo.unidades`, de modo que cada unidad lleve su profundidad y su ruta completa.

Con una **CTE recursiva** que parta de la unidad raíz, devuelve todas las unidades con su nivel (la raíz es el nivel 0) y su ruta, separando los nombres con `>`.

- Columnas: `unidad_id`, `nombre`, `tipo`, `nivel`, `ruta`.
- Orden: por `ruta`.


```sql
WITH nombre_cte AS (
    -- Miembro ancla: punto de partida
    SELECT 
    unidad_id,
    nombre,
    tipo,
    unidad_padre_id,
    0 AS nivel,
    CAST(nombre AS nvarchar(200)) AS ruta
    FROM unidades
    WHERE unidad_padre_id IS NULL
    UNION ALL
    -- Miembro recursivo: se une con la propia CTE
    SELECT 
    u.unidad_id,
    u.nombre,
    u.tipo,
    u.unidad_padre_id,
    c.nivel + 1,
    CAST(c.ruta + N' > ' + u.nombre AS nvarchar(200))
    FROM unidades AS u
    JOIN nombre_cte AS c ON u.unidad_padre_id = c.unidad_id
)
SELECT unidad_id, nombre, tipo, nivel, ruta
FROM nombre_cte
ORDER BY ruta
```

**Salida esperada:**

| unidad_id | nombre | tipo | nivel | ruta |
| --- | --- | --- | --- | --- |
| 1 | Grupo Cierzo | Grupo | 0 | Grupo Cierzo |
| 4 | Corporativo | División | 1 | Grupo Cierzo > Corporativo |
| 9 | Finanzas | Departamento | 2 | Grupo Cierzo > Corporativo > Finanzas |
| 16 | Control de Gestión | Centro de coste | 3 | Grupo Cierzo > Corporativo > Finanzas > Control de Gestión |
| 15 | Riesgos | Centro de coste | 3 | Grupo Cierzo > Corporativo > Finanzas > Riesgos |
| 10 | Tecnología | Departamento | 2 | Grupo Cierzo > Corporativo > Tecnología |
| 17 | Datos | Centro de coste | 3 | Grupo Cierzo > Corporativo > Tecnología > Datos |
| 2 | División Industrial | División | 1 | Grupo Cierzo > División Industrial |
| 5 | Comercial Industrial | Departamento | 2 | Grupo Cierzo > División Industrial > Comercial Industrial |
| 11 | Ventas Iberia | Centro de coste | 3 | Grupo Cierzo > División Industrial > Comercial Industrial > Ventas Iberia |
| 12 | Ventas LatAm | Centro de coste | 3 | Grupo Cierzo > División Industrial > Comercial Industrial > Ventas LatAm |
| 6 | Operaciones y Logística | Departamento | 2 | Grupo Cierzo > División Industrial > Operaciones y Logística |
| 14 | Almacén Monterrey | Centro de coste | 3 | Grupo Cierzo > División Industrial > Operaciones y Logística > Almacén Monterrey |
| 13 | Almacén Zaragoza | Centro de coste | 3 | Grupo Cierzo > División Industrial > Operaciones y Logística > Almacén Zaragoza |
| 3 | División Servicios | División | 1 | Grupo Cierzo > División Servicios |
| 7 | Mantenimiento | Departamento | 2 | Grupo Cierzo > División Servicios > Mantenimiento |
| 8 | Proyectos | Departamento | 2 | Grupo Cierzo > División Servicios > Proyectos |

---

## Sección 4 · Vistas

### Pregunta 7

Hugo Barrios, **Financial Analyst**, monta cada trimestre la cuenta de resultados del grupo en su herramienta de BI. No debe consultar las tablas base ni conocer cómo se cruzan.

Crea la vista `dbo.vw_cuenta_resultados` con una fila por ejercicio, trimestre y cuenta.

- Columnas: `ejercicio`, `trimestre`, `tipo`, `cuenta` (nombre de la cuenta), `importe`.
- La vista reúne los dos tipos de movimiento: las facturas (por `fecha_emision`) y los gastos (por `fecha`).


```sql
CREATE OR ALTER VIEW dbo.vw_cuenta_resultados AS

SELECT 
    p.ejercicio, 
    p.trimestre, 
    'Ingreso' AS tipo, 
    c.nombre AS cuenta, 
    SUM(f.importe) AS importe
FROM facturas f
JOIN cuentas c ON f.cuenta_id = c.cuenta_id
JOIN periodos p ON f.fecha_emision BETWEEN p.fecha_inicio AND p.fecha_fin
GROUP BY 
    p.ejercicio, 
    p.trimestre, 
    c.nombre

UNION ALL

-- BLOQUE 2: Salidas (Gastos)
SELECT 
    p.ejercicio, 
    p.trimestre, 
    'Gasto' AS tipo, 
    c.nombre AS cuenta, 
    SUM(g.importe) AS importe
FROM gastos g
JOIN cuentas c ON g.cuenta_id = c.cuenta_id
JOIN periodos p ON g.fecha BETWEEN p.fecha_inicio AND p.fecha_fin
GROUP BY 
    p.ejercicio, 
    p.trimestre, 
    c.nombre;


SELECT 
    trimestre, 
    tipo, 
    SUM(importe) AS importe
FROM dbo.vw_cuenta_resultados
GROUP BY 
    trimestre, 
    tipo
ORDER BY 
    trimestre, 
    tipo;
```

**Comprobación:** importe total por trimestre y tipo, ordenado por `trimestre` y `tipo`.

**Salida esperada de la comprobación:**

| trimestre | tipo | importe |
| --- | --- | --- |
| 1 | Gasto | 1426490.00 |
| 1 | Ingreso | 1483000.00 |
| 2 | Gasto | 1530590.00 |
| 2 | Ingreso | 1608400.00 |
| 3 | Gasto | 1330600.00 |
| 3 | Ingreso | 1306500.00 |

### Pregunta 8

Clara Mendiola, **Budget Analyst**, hace el seguimiento del presupuesto de gastos y necesita comparar cada línea presupuestada con lo realmente gastado.

Crea la vista `dbo.vw_presupuesto_gastos` con una fila por cada línea de `dbo.presupuestos` cuya cuenta sea de tipo `Gasto`.

- Columnas: `ejercicio`, `trimestre`, `unidad`, `cuenta`, `presupuesto`, `gasto_real`, `desviacion`.
- `gasto_real`: suma de los gastos del mismo trimestre, unidad y cuenta. Si una línea no tiene gastos, vale 0.
- `desviacion` = gasto real − presupuesto.
- Sugerencia: calcula primero, en una CTE, el gasto real por periodo, unidad y cuenta, y únelo después con el presupuesto.


```sql
CREATE OR ALTER VIEW dbo.vw_presupuesto_gastos AS

WITH GastoReal AS (
    -- Paso 1: Sumamos los gastos reales por periodo, unidad y cuenta
    SELECT 
        p.periodo_id,
        g.unidad_id,
        g.cuenta_id,
        SUM(g.importe) AS gasto_total
    FROM gastos g
    JOIN periodos p ON g.fecha BETWEEN p.fecha_inicio AND p.fecha_fin
    GROUP BY p.periodo_id, g.unidad_id, g.cuenta_id
)
-- Paso 2: Cruzamos los presupuestos con todas las tablas de nombres y con nuestra CTE
SELECT 
    per.ejercicio,
    per.trimestre,
    u.nombre AS unidad,
    c.nombre AS cuenta,
    pre.importe AS presupuesto,
    COALESCE(gr.gasto_total, 0) AS gasto_real,
    (COALESCE(gr.gasto_total, 0) - pre.importe) AS desviacion
FROM presupuestos pre
JOIN periodos per ON pre.periodo_id = per.periodo_id
JOIN unidades u ON pre.unidad_id = u.unidad_id
JOIN cuentas c ON pre.cuenta_id = c.cuenta_id
LEFT JOIN GastoReal gr 
    ON pre.periodo_id = gr.periodo_id 
    AND pre.unidad_id = gr.unidad_id 
    AND pre.cuenta_id = gr.cuenta_id
WHERE c.tipo = 'Gasto';

SELECT 
    unidad, 
    cuenta, 
    presupuesto, 
    gasto_real, 
    desviacion
FROM dbo.vw_presupuesto_gastos
WHERE ejercicio = 2026 
  AND trimestre = 3 
  AND desviacion > 5000
ORDER BY desviacion DESC;
```

**Comprobación:** líneas del T3 de 2026 cuyo gasto real supera al presupuesto en más de 5.000 €, de mayor a menor desviación.

**Salida esperada de la comprobación:**

| unidad | cuenta | presupuesto | gasto_real | desviacion |
| --- | --- | --- | --- | --- |
| Proyectos | Servicios profesionales | 60000.00 | 89000.00 | 29000.00 |
| Datos | Sueldos y salarios | 18900.00 | 30900.00 | 12000.00 |
| Datos | Licencias de software | 10500.00 | 20400.00 | 9900.00 |
| Ventas LatAm | Sueldos y salarios | 14700.00 | 23400.00 | 8700.00 |
| Almacén Monterrey | Compra de mercaderías | 165500.00 | 174000.00 | 8500.00 |
| Ventas Iberia | Publicidad y marketing | 12000.00 | 18200.00 | 6200.00 |

### Pregunta 9

Iván Calvo, **Risk Analyst**, revisa cada semana la exposición de crédito de los clientes y necesita una única fuente fiable para su informe.

Crea la vista `dbo.vw_riesgo_cliente` con una fila por cliente, **incluidos los que no tienen facturas**.

- Columnas: `cliente_id`, `razon_social`, `rating`, `limite_credito`, `exposicion`, `saldo_vencido`.
- `exposicion`: suma de los saldos pendientes del cliente (0 si no tiene facturas).
- `saldo_vencido`: parte de la exposición que corresponde a facturas con vencimiento anterior a la fecha de corte (0 si no tiene).
- Sugerencia: apóyate en dos CTE, una con el importe cobrado por factura y otra con el saldo pendiente de cada factura.


```sql
CREATE OR ALTER VIEW dbo.vw_riesgo_cliente AS

-- Se abre el bloque WITH una sola vez
WITH CobrosFactura AS (
    SELECT 
        factura_id, 
        SUM(importe) AS cobrado
    FROM cobros
    GROUP BY factura_id
), -- <-- Solo una coma separa la primera CTE de la segunda

SaldosFactura AS (
    SELECT 
        f.cliente_id,
        f.factura_id,
        (f.importe - COALESCE(cf.cobrado, 0)) AS saldo_pendiente,
        
        CASE 
            WHEN f.fecha_vencimiento < CURRENT_TIMESTAMP THEN (f.importe - COALESCE(cf.cobrado, 0))
            ELSE 0 
        END AS saldo_vencido_factura
    FROM facturas f
    LEFT JOIN CobrosFactura cf ON f.factura_id = cf.factura_id
)

-- Consulta principal de la vista
SELECT 
    c.cliente_id,
    c.razon_social,
    c.rating,
    c.limite_credito,
    COALESCE(SUM(sf.saldo_pendiente), 0) AS exposicion,
    COALESCE(SUM(sf.saldo_vencido_factura), 0) AS saldo_vencido
FROM clientes c
LEFT JOIN SaldosFactura sf ON c.cliente_id = sf.cliente_id
GROUP BY 
    c.cliente_id,
    c.razon_social,
    c.rating,
    c.limite_credito;

    SELECT 
    razon_social, 
    rating, 
    limite_credito, 
    exposicion, 
    saldo_vencido
FROM dbo.vw_riesgo_cliente
WHERE exposicion > limite_credito
ORDER BY exposicion DESC;
```

**Comprobación:** clientes cuya exposición supera su límite de crédito, de mayor a menor exposición.

**Salida esperada de la comprobación:**

| razon_social | rating | limite_credito | exposicion | saldo_vencido |
| --- | --- | --- | --- | --- |
| Construcciones Peñalara S.A. | D | 400000.00 | 468600.00 | 468600.00 |
| Envases Tapatíos S.A. de C.V. | D | 100000.00 | 113800.00 | 113800.00 |

---

## Sección 5 · SELECT INTO

> En SQL Server, el patrón CTAS (`CREATE TABLE ... AS SELECT`) se escribe con `SELECT ... INTO`.
> 

### Pregunta 10

El equipo de BI va a probar un cuadro de mando nuevo y necesita una copia estática de la facturación del T3 para no trabajar sobre `dbo.facturas`.

Con una instrucción **`SELECT ... INTO`**, crea la tabla `dbo.facturas_2026_t3` con las facturas emitidas en el T3 de 2026.

- Columnas: `factura_id`, `cliente_id`, `fecha_emision`, `fecha_vencimiento`, `importe`.
- El script debe poder ejecutarse varias veces sin dar error.


```sql
DROP TABLE IF EXISTS dbo.facturas_2026_t3;

SELECT factura_id, cliente_id, fecha_emision, fecha_vencimiento, importe
INTO dbo.facturas_2026_t3 
FROM dbo.facturas
WHERE fecha_emision BETWEEN '2026-07-01' AND '2026-09-30' 

SELECT 
    COUNT(factura_id) AS facturas,
    SUM(importe) AS importe_total,
    MIN(fecha_emision) AS primera_emision,
    MAX(fecha_emision) AS ultima_emision
FROM dbo.facturas_2026_t3;
```

**Comprobación:** número de facturas, importe total y fechas de la primera y la última emisión de la tabla creada.

**Salida esperada de la comprobación:**

| facturas | importe_total | primera_emision | ultima_emision |
| --- | --- | --- | --- |
| 21 | 1306500.00 | 2026-07-06 | 2026-09-30 |

### Pregunta 11

La capa de consumo necesita una tabla de facturas con el cliente ya resuelto y el estado de cobro calculado, para que BI no tenga que cruzar tablas en cada informe.

Con **`SELECT ... INTO`**, crea la tabla `dbo.facturas_enriquecidas` con una fila por factura.

- Columnas: `factura_id`, `razon_social`, `pais`, `fecha_emision`, `importe`, `cobrado`, `pendiente`, `estado_cobro`.
- `estado_cobro` vale `Sin cobro` si la factura no ha recibido ningún cobro, `Cobro parcial` si ha recibido alguno pero queda saldo pendiente y `Cobrada` si no queda saldo.
- El script debe poder ejecutarse varias veces sin dar error.


```sql
-- 1. Hacemos el script seguro (idempotente)
DROP TABLE IF EXISTS dbo.facturas_enriquecidas;

-- 2. Preparamos el total cobrado por factura en una CTE
WITH CobrosAgrupados AS (
    SELECT 
        factura_id, 
        SUM(importe) AS total_cobrado
    FROM cobros
    GROUP BY factura_id
)
-- 3. Creamos la tabla y la rellenamos
SELECT 
    f.factura_id,
    c.razon_social,
    c.pais,
    f.fecha_emision,
    f.importe,
    COALESCE(ca.total_cobrado, 0) AS cobrado,
    (f.importe - COALESCE(ca.total_cobrado, 0)) AS pendiente,
    
    -- Lógica de los estados de cobro
    CASE 
        WHEN COALESCE(ca.total_cobrado, 0) = 0 THEN 'Sin cobro'
        WHEN COALESCE(ca.total_cobrado, 0) >= f.importe THEN 'Cobrada'
        ELSE 'Cobro parcial'
    END AS estado_cobro

INTO dbo.facturas_enriquecidas

FROM facturas f
JOIN clientes c ON f.cliente_id = c.cliente_id
-- LEFT JOIN vital para no perder las facturas 'Sin cobro'
LEFT JOIN CobrosAgrupados ca ON f.factura_id = ca.factura_id;

SELECT 
    estado_cobro,
    COUNT(factura_id) AS facturas,
    SUM(importe) AS importe,
    SUM(pendiente) AS pendiente
FROM dbo.facturas_enriquecidas
GROUP BY estado_cobro
ORDER BY facturas DESC;
```

**Comprobación:** por cada `estado_cobro`, número de facturas, importe facturado y saldo pendiente, de mayor a menor número de facturas.

**Salida esperada de la comprobación:**

| estado_cobro | facturas | importe | pendiente |
| --- | --- | --- | --- |
| Cobrada | 38 | 1784900.00 | 0.00 |
| Sin cobro | 21 | 1666400.00 | 1666400.00 |
| Cobro parcial | 9 | 946600.00 | 522600.00 |

---

## Sección 6 · Tablas temporales

### Pregunta 12

Tesorería pide dos cifras sobre los cobros del T3. Las dos salen del mismo cruce de tablas y no quieres calcularlo dos veces ni dejar ningún objeto nuevo en la base de datos.

Crea la **tabla temporal** `#cobros_t3` con los cobros cuya fecha de cobro cae en el T3 de 2026.

- Columnas: `cobro_id`, `razon_social`, `fecha_cobro`, `importe`, `metodo`.

A partir de la tabla temporal, obtén:

- **Consulta A:** número de cobros e importe cobrado por método, de mayor a menor importe.
- **Consulta B:** los tres clientes con mayor importe cobrado en el trimestre.


```sql
DROP TABLE IF EXISTS #cobros_t3;



SELECT c.cobro_id, cl.razon_social, c.fecha_cobro, c.importe, c.metodo
INTO #cobros_t3
FROM cobros c
JOIN facturas f ON f.factura_id = c.factura_id
JOIN clientes cl ON cl.cliente_id = f.cliente_id
WHERE c.fecha_cobro BETWEEN '2026-07-01' AND '2026-09-30' 

SELECT metodo, COUNT(*) AS cobros, SUM(importe) AS importe_cobrado
FROM #cobros_t3
GROUP BY metodo
ORDER BY importe_cobrado DESC


SELECT TOP 3 razon_social, SUM(importe) AS importe_cobrado
FROM #cobros_t3
GROUP BY razon_social
ORDER BY importe_cobrado DESC
```

**Salida esperada de la consulta A:**

| metodo | cobros | importe_cobrado |
| --- | --- | --- |
| Transferencia | 10 | 483400.00 |
| Confirming | 2 | 276800.00 |
| Domiciliación | 5 | 85900.00 |
| Pagaré | 2 | 64000.00 |

**Salida esperada de la consulta B:**

| razon_social | importe_cobrado |
| --- | --- |
| Naviera Atlántida S.A. | 301800.00 |
| Lusitana de Energia Lda. | 160600.00 |
| Aceros Regiomontanos S.A. de C.V. | 153400.00 |

### Pregunta 13

El banco ha enviado el lote de cobros de principios de octubre, que está en `dbo.stg_cobros` tal como ha llegado. Antes de cargarlo hay que depurarlo. En esta pregunta **no se carga nada**: `dbo.cobros` no debe modificarse.

Resuélvelo con **tablas temporales**, en tres pasos:

1. `#lote_unico`: el lote sin filas repetidas.
2. `#lote_valido`: las filas de `#lote_unico` que cumplen las tres condiciones siguientes:
    - Su `cobro_id` todavía no existe en `dbo.cobros`.
    - Su factura existe en `dbo.facturas`.
    - Su importe es mayor que 0.
3. A partir de las tablas temporales:
    - **Consulta A:** número de filas de `dbo.stg_cobros`, de `#lote_unico` y de `#lote_valido`, con las columnas `etapa` y `filas`, de mayor a menor número de filas.
    - **Consulta B:** el contenido de `#lote_valido`, ordenado por `cobro_id`.


```sql
DROP TABLE IF EXISTS #lote_unico;
SELECT DISTINCT *
INTO #lote_unico
FROM dbo.stg_cobros

SELECT DISTINCT *
INTO #lote_valido
FROM #lote_unico u
WHERE NOT EXISTS (SELECT 1 FROM dbo.cobros c WHERE c.cobro_id = u.cobro_id)
    
    -- 2. Su factura existe en dbo.facturas
    AND EXISTS (SELECT 1 FROM dbo.facturas f WHERE f.factura_id = u.factura_id)
    
    -- 3. Su importe es mayor que 0
    AND u.importe > 0; 

-- ==========================================
-- CONSULTA A: Recuento de filas por etapa
-- ==========================================
SELECT 'dbo.stg_cobros' AS etapa, COUNT(*) AS filas 
FROM dbo.stg_cobros

UNION ALL

SELECT '#lote_unico' AS etapa, COUNT(*) AS filas 
FROM #lote_unico

UNION ALL

SELECT '#lote_valido' AS etapa, COUNT(*) AS filas 
FROM #lote_valido

ORDER BY filas DESC; -- Ordenado de mayor a menor número de filas

-- ==========================================
-- CONSULTA B: Contenido del lote válido
-- ==========================================
SELECT *
FROM #lote_valido
ORDER BY cobro_id;
```

**Salida esperada de la consulta A:**

| etapa | filas |
| --- | --- |
| stg_cobros | 10 |
| #lote_unico | 9 |
| #lote_valido | 5 |

**Salida esperada de la consulta B:**

| cobro_id | factura_id | fecha_cobro | importe | metodo |
| --- | --- | --- | --- | --- |
| 49 | 41 | 2026-10-01 | 13200.00 | Transferencia |
| 50 | 42 | 2026-10-01 | 91200.00 | Confirming |
| 51 | 48 | 2026-10-02 | 16000.00 | Transferencia |
| 54 | 16 | 2026-10-02 | 57000.00 | Pagaré |
| 55 | 63 | 2026-10-02 | 15400.00 | Domiciliación |

---

## Sección 7 · Decisiones de diseño

### Pregunta 14

El equipo de Datos va a restringir el acceso a la información financiera: solo podrán consultarla las personas que dependen, **directa o indirectamente**, del CFO (Álvaro Montes). La consulta que obtiene esa lista se ejecutará cada noche y debe seguir funcionando **sin modificarla** aunque la organización añada o elimine niveles de mando.

Tienes dos técnicas para recorrer la jerarquía de `dbo.empleados`: **subconsultas** o **CTE**. Solo una de las dos cumple el requisito.

1. Indica cuál eliges y explica en dos o tres líneas por qué la otra no es válida.
2. Escribe la consulta que devuelve los empleados que dependen del CFO, sin incluirle a él.
- Columnas: `nombre`, `puesto`, `nivel` (quienes dependen directamente del CFO son el nivel 1).
- Orden: por `nivel` y `nombre`.


```sql
WITH Jerarquia AS (
    -- 1. Caso base: Encontramos al CFO y le asignamos el nivel 0
    SELECT 
        empleado_id, 
        nombre, 
        puesto, 
        0 AS nivel
    FROM dbo.empleados 
    WHERE nombre = 'Álvaro Montes'
    
    UNION ALL
    
    -- 2. Caso recursivo: Empleados cuyo jefe está en el nivel anterior
    SELECT 
        e.empleado_id, 
        e.nombre, 
        e.puesto, 
        j.nivel + 1
    FROM dbo.empleados e
    JOIN Jerarquia j ON e.jefe_id = j.empleado_id
)
-- 3. Consulta final: Excluimos al CFO (nivel 0) y ordenamos
SELECT 
    nombre, 
    puesto, 
    nivel
FROM Jerarquia
WHERE nivel > 0 
ORDER BY nivel, nombre;
```

**Salida esperada:**

| nombre | puesto | nivel |
| --- | --- | --- |
| Nerea Azcona | Controller | 1 |
| Patricia Soler | Head of Risk | 1 |
| Clara Mendiola | Budget Analyst | 2 |
| Hugo Barrios | Financial Analyst | 2 |
| Iván Calvo | Risk Analyst | 2 |

### Pregunta 15

El lunes se cargará en `dbo.cobros` el lote de cobros de octubre. Antes, Tesorería quiere conservar la **foto de cobros a cierre del T3**: el importe cobrado a cada cliente hasta el 30/09/2026. Los requisitos son tres:

1. La foto **no debe cambiar** cuando se carguen cobros nuevos.
2. Debe **seguir existiendo en enero**, para compararla con el cierre del T4, y cualquier analista debe poder consultarla desde su propia sesión.
3. Debe crearse y cargarse en **una sola instrucción**.

Tienes tres opciones: una **vista**, una tabla creada con **`SELECT ... INTO`** o una **tabla temporal**. Solo una cumple los tres requisitos.

1. Indica cuál eliges y explica por qué las otras dos no son válidas.
2. Impleméntala con el nombre `cierre_cobros_2026_t3`.
- Columnas: `cliente_id`, `razon_social`, `importe_cobrado`, `fecha_foto` (30/09/2026).


```sql
-- Buena práctica heredada del ejercicio 10: permitir que se ejecute varias veces sin error
DROP TABLE IF EXISTS dbo.cierre_cobros_2026_t3;

SELECT 
    c.cliente_id,
    c.razon_social,
    SUM(cb.importe) AS importe_cobrado,
    CAST('2026-09-30' AS DATE) AS fecha_foto
INTO dbo.cierre_cobros_2026_t3
FROM dbo.clientes c
JOIN dbo.facturas f ON c.cliente_id = f.cliente_id
JOIN dbo.cobros cb ON f.factura_id = cb.factura_id
WHERE cb.fecha_cobro <= '2026-09-30'
GROUP BY 
    c.cliente_id,
    c.razon_social;
```

**Comprobación:** contenido del objeto creado, de mayor a menor importe cobrado.

**Salida esperada de la comprobación:**

| cliente_id | razon_social | importe_cobrado | fecha_foto |
| --- | --- | --- | --- |
| 4 | Naviera Atlántida S.A. | 535800.00 | 2026-09-30 |
| 9 | Aceros Regiomontanos S.A. de C.V. | 354000.00 | 2026-09-30 |
| 7 | Lusitana de Energia Lda. | 321600.00 | 2026-09-30 |
| 2 | Hormigones del Sur S.A. | 264000.00 | 2026-09-30 |
| 10 | Minera Sierra Alta S.A. de C.V. | 184000.00 | 2026-09-30 |
| 12 | Hospital San Lorenzo | 156800.00 | 2026-09-30 |
| 13 | Logística Moncayo S.L. | 102800.00 | 2026-09-30 |
| 1 | Talleres Ebro S.L. | 70900.00 | 2026-09-30 |
| 5 | Bodegas Valdeolmos S.L. | 69500.00 | 2026-09-30 |
| 8 | Ferragens do Douro Lda. | 66000.00 | 2026-09-30 |
| 3 | Electro Montajes Rioja S.L. | 55500.00 | 2026-09-30 |
| 6 | Construcciones Peñalara S.A. | 28000.00 | 2026-09-30 |






# 1. Funciones de Agregación y Agrupación

## SUM() y GROUP BY
* **Estructura:** `SELECT columna_agrupar, SUM(columna_a_sumar) FROM tabla GROUP BY columna_agrupar;`
* **Para qué se utiliza:** Suma los valores numéricos de una columna para cada grupo de datos definido en el `GROUP BY`.
* **Cómo detectarlo:** El enunciado pide el "importe total por trimestre y tipo", "suma de los gastos", o "importe cobrado por método". Siempre que te pidan un total agrupado por categorías.
* **Ejemplo:**
```sql
SELECT trimestre, tipo, SUM(importe) AS importe
FROM dbo.vw_cuenta_resultados
GROUP BY trimestre, tipo;
```

## COUNT()
* **Estructura:** `COUNT(columna)` o `COUNT(*)`
* **Para qué se utiliza:** Cuenta el número de filas o registros.
* **Cómo detectarlo:** Palabras clave como "número de facturas", "número de cobros", "número de filas de la tabla".
* **Ejemplo:**
```sql
SELECT COUNT(*) AS filas FROM dbo.stg_cobros;
```

## AVG()
* **Estructura:** `AVG(columna)`
* **Para qué se utiliza:** Calcula la media aritmética (promedio) de una columna numérica.
* **Cómo detectarlo:** El enunciado menciona explícitamente "el importe medio", "el promedio".
* **Ejemplo:**
```sql
SELECT AVG(importe) * 2 FROM facturas;
```

---

# 2. Cruces y Uniones de Tablas

## JOIN (o INNER JOIN)
* **Estructura:** `FROM tabla_A JOIN tabla_B ON tabla_A.id = tabla_B.id`
* **Para qué se utiliza:** Cruza los datos de dos tablas, manteniendo solo las filas que tienen coincidencia en ambas.
* **Cómo detectarlo:** Frases como "comprobar que cruzan correctamente con sus dimensiones", "obtén las facturas con el país de su cliente".
* **Ejemplo:**
```sql
FROM facturas f
JOIN clientes c ON c.cliente_id = f.cliente_id
```

## LEFT JOIN
* **Estructura:** `FROM tabla_A LEFT JOIN tabla_B ON tabla_A.id = tabla_B.id`
* **Para qué se utiliza:** Cruza tablas manteniendo todas las filas de la primera tabla (la izquierda), incluso si no tienen coincidencia en la segunda (rellenando con nulos).
* **Cómo detectarlo:** Es la clave cuando el enunciado dice "incluidos los que no tienen facturas", "si una línea no tiene gastos".
* **Ejemplo:**
```sql
FROM clientes c
LEFT JOIN SaldosFactura sf ON c.cliente_id = sf.cliente_id
```

## UNION ALL
* **Estructura:** `SELECT ... UNION ALL SELECT ...`
* **Para qué se utiliza:** Pega o apila los resultados de dos o más consultas una debajo de la otra. Deben tener el mismo número de columnas.
* **Cómo detectarlo:** Cuando te piden "reunir dos tipos de movimientos" (ingresos y gastos de tablas distintas) o "apilar recuentos por etapa".
* **Ejemplo:**
```sql
SELECT '#lote_unico' AS etapa, COUNT(*) AS filas FROM #lote_unico
UNION ALL
SELECT '#lote_valido' AS etapa, COUNT(*) AS filas FROM #lote_valido
```

---

# 3. Filtros Avanzados (Cláusula WHERE)

## BETWEEN ... AND ...
* **Estructura:** `WHERE columna BETWEEN valor1 AND valor2`
* **Para qué se utiliza:** Filtra registros que caen dentro de un rango inclusivo (fechas, números).
* **Cómo detectarlo:** "Facturas emitidas en el T3 de 2026" (implica un rango de fechas de inicio a fin).
* **Ejemplo:**
```sql
WHERE f.fecha_emision BETWEEN '2026-07-01' AND '2026-09-30'
```

## IN (...)
* **Estructura:** `WHERE columna IN (SELECT ...)`
* **Para qué se utiliza:** Filtra registros cuyo valor coincida con alguno de los elementos de una lista o subconsulta.
* **Cómo detectarlo:** Te piden navegar por jerarquías o cruzar datos "sin usar JOIN" (mediante subconsultas anidadas).
* **Ejemplo:**
```sql
WHERE factura_id IN (SELECT factura_id FROM facturas WHERE ...)
```

## EXISTS y NOT EXISTS
* **Estructura:** `WHERE EXISTS (SELECT 1 FROM tabla WHERE ...)`
* **Para qué se utiliza:** Comprueba si una subconsulta devuelve al menos una fila (`EXISTS`) o si está completamente vacía (`NOT EXISTS`).
* **Cómo detectarlo:** El enunciado dice literalmente "todavía no existe en dbo.cobros" o "su factura existe en dbo.facturas".
* **Ejemplo:**
```sql
WHERE NOT EXISTS (SELECT 1 FROM dbo.cobros c WHERE c.cobro_id = u.cobro_id)
```

---

# 4. Transformación y Control de Nulos

## COALESCE()
* **Estructura:** `COALESCE(columna, valor_por_defecto)`
* **Para qué se utiliza:** Devuelve el primer valor que no sea nulo. Ideal para reemplazar nulos por ceros.
* **Cómo detectarlo:** Cuando te dicen "si no tiene, vale 0" o "si no tiene facturas, la exposición es 0".
* **Ejemplo:**
```sql
COALESCE(SUM(sf.saldo_pendiente), 0) AS exposicion
```

## CASE WHEN
* **Estructura:** `CASE WHEN condicion THEN valor1 ELSE valor2 END`
* **Para qué se utiliza:** Crea lógica condicional (como un if-else en programación) para crear nuevas categorías sobre la marcha.
* **Cómo detectarlo:** Cuando te dictan reglas lógicas: "estado_cobro vale 'Sin cobro' si no ha recibido pagos, 'Cobrada' si no queda saldo...".
* **Ejemplo:**
```sql
CASE 
    WHEN COALESCE(ca.total_cobrado, 0) = 0 THEN 'Sin cobro'
    WHEN COALESCE(ca.total_cobrado, 0) >= f.importe THEN 'Cobrada'
    ELSE 'Cobro parcial'
END AS estado_cobro
```

## CAST()
* **Estructura:** `CAST(columna AS tipo_de_dato)`
* **Para qué se utiliza:** Cambia el tipo de dato de una columna temporalmente (ej. de texto a fecha, o ajustando el tamaño de texto).
* **Cómo detectarlo:** Cuando insertas un texto literal que debe ser tratado como fecha ("30/09/2026") o cuando concatenas cadenas largas en una CTE recursiva.
* **Ejemplo:**
```sql
CAST('2026-09-30' AS DATE) AS fecha_foto
```

---

# 5. Estructuras de Consultas y Vistas

## WITH ... AS (...) (CTE - Common Table Expression)
* **Estructura:** `WITH NombreCTE AS (SELECT ...) SELECT * FROM NombreCTE;`
* **Para qué se utiliza:** Crea una tabla temporal en memoria solo durante la ejecución de la consulta. Ayuda a leer el código por pasos.
* **Cómo detectarlo:** "Resuélvelo como un pipeline de CTE encadenadas", "calcula primero en una CTE y únelo después", o "el cálculo se va a reutilizar como un paso con nombre".
* **Ejemplo:**
```sql
WITH CobrosPorFactura AS (
    SELECT factura_id, SUM(importe) AS cobrado FROM cobros GROUP BY factura_id
)
SELECT * FROM CobrosPorFactura;
```

## CTE Recursiva
* **Estructura:** Un `WITH` que contiene una consulta base, un `UNION ALL`, y una segunda consulta que hace `JOIN` sobre sí misma.
* **Para qué se utiliza:** Recorrer árboles jerárquicos (organigramas, carpetas, rutas).
* **Cómo detectarlo:** "Aplanar la jerarquía", "recorrer la jerarquía", "personas que dependen directa o indirectamente del CFO", "aunque la organización añada niveles".

## CREATE OR ALTER VIEW
* **Estructura:** `CREATE OR ALTER VIEW nombre_vista AS SELECT ...`
* **Para qué se utiliza:** Guarda una consulta en la base de datos como si fuera una tabla virtual. No guarda datos, solo la lógica.
* **Cómo detectarlo:** "Crea la vista dbo.vw_..." o cuando un perfil de negocio necesita consultar datos pero "no debe consultar las tablas base ni conocer cómo se cruzan".

---

# 6. Creación y Manejo de Tablas

## SELECT ... INTO
* **Estructura:** `SELECT columnas INTO dbo.nueva_tabla FROM tabla_origen`
* **Para qué se utiliza:** Crea una tabla física nueva permanente en la base de datos y la rellena de una sola vez.
* **Cómo detectarlo:** "Necesita una copia estática", "foto a cierre de trimestre que no debe cambiar y debe existir en enero", "Debe crearse y cargarse en una sola instrucción".
* **Ejemplo:**
```sql
SELECT factura_id, importe INTO dbo.facturas_2026_t3 FROM dbo.facturas;
```

## Tablas Temporales (#)
* **Estructura:** `#nombre_tabla`
* **Para qué se utiliza:** Tablas físicas que se borran automáticamente al cerrar la sesión.
* **Cómo detectarlo:** Te piden "no dejar ningún objeto nuevo en la base de datos" o "resuélvelo con tablas temporales".
* **Ejemplo:**
```sql
SELECT * INTO #cobros_t3 FROM cobros;
```

## DROP TABLE IF EXISTS
* **Estructura:** `DROP TABLE IF EXISTS nombre_tabla;`
* **Para qué se utiliza:** Borra una tabla antes de crearla para evitar errores si ya existía. (Idempotencia).
* **Cómo detectarlo:** "El script debe poder ejecutarse varias veces sin dar error".
* **Ejemplo:**
```sql
DROP TABLE IF EXISTS dbo.facturas_enriquecidas;
```

---

# 7. Ordenación, Limpieza y Otros

## ORDER BY ... DESC/ASC y TOP
* **Estructura:** `SELECT TOP N ... ORDER BY columna DESC`
* **Para qué se utiliza:** `ORDER BY` ordena los resultados. `TOP` recorta las filas resultantes quedándose con las primeras.
* **Cómo detectarlo:** "Orden: de mayor a menor importe", "los tres clientes con mayor importe" (Esto te obliga a usar `TOP 3` junto con `ORDER BY DESC`).
* **Ejemplo:**
```sql
SELECT TOP 3 razon_social, SUM(importe)
FROM clientes
GROUP BY razon_social
ORDER BY SUM(importe) DESC;
```

## DISTINCT
* **Estructura:** `SELECT DISTINCT * FROM tabla`
* **Para qué se utiliza:** Elimina las filas exactas duplicadas del resultado.
* **Cómo detectarlo:** "el lote sin filas repetidas", "depurarlo".
* **Ejemplo:**
```sql
SELECT DISTINCT * INTO #lote_unico FROM dbo.stg_cobros;
```
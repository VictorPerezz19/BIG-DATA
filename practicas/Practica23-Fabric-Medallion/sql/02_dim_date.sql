-- Parte 3.2: Dim_Date 2024-01-01 .. 2027-12-31 (1461 días) + miembro desconocido -1 = 1462 filas
INSERT INTO gold.Dim_Date
SELECT -1, CAST('1900-01-01' AS date), 1900, 1, 1, 'Unknown', 1, 1, 'Unknown', 0;

WITH n AS (
    SELECT TOP (1461) ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) - 1 AS i
    FROM (VALUES (0),(1),(2),(3),(4),(5),(6),(7),(8),(9)) a(x)
    CROSS JOIN (VALUES (0),(1),(2),(3),(4),(5),(6),(7),(8),(9)) b(x)
    CROSS JOIN (VALUES (0),(1),(2),(3),(4),(5),(6),(7),(8),(9)) c(x)
    CROSS JOIN (VALUES (0),(1),(2),(3),(4),(5),(6),(7),(8),(9)) d(x)
),
d AS (SELECT DATEADD(day, i, CAST('2024-01-01' AS date)) AS dt, i FROM n)
INSERT INTO gold.Dim_Date
SELECT
    YEAR(dt) * 10000 + MONTH(dt) * 100 + DAY(dt),
    dt, YEAR(dt), DATEPART(quarter, dt), MONTH(dt), DATENAME(month, dt), DAY(dt),
    (i + 0) % 7 + 1,                       -- 2024-01-01 es lunes: 1=lunes ... 7=domingo
    DATENAME(weekday, dt),
    CASE WHEN (i % 7) >= 5 THEN 1 ELSE 0 END
FROM d;

SELECT COUNT(*) AS filas, MIN([Date]) AS desde, MAX([Date]) AS hasta FROM gold.Dim_Date WHERE DateKey <> -1;
SELECT COUNT(*) AS total_con_desconocido FROM gold.Dim_Date;

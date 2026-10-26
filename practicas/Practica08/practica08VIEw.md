# Parte 02 · Ejercicios de refuerzo

> Todos los ejercicios se resuelven sobre `SonoraDB` con el entorno preparado al inicio de la clase (43 reproducciones y 10 usuarios) y las vistas de la teoría ya creadas. Recuerda: una reproducción es válida si es de tipo `Canción` y tiene al menos 30 segundos escuchados. Los ejercicios que modifican datos se hacen dentro de `BEGIN TRAN` ... `ROLLBACK`, ejecutando cada bloque separado por `GO` de uno en uno.
> 

### Ejercicio 1

El equipo comercial vende los huecos publicitarios y quiere una vista `dbo.vw_anuncios` con las reproducciones de tipo `Anuncio`: identificador de reproducción, usuario, fecha y hora, y dispositivo. Después, consulta la vista para obtener cuántos anuncios se han emitido por dispositivo y a cuántos usuarios distintos. Ordena por número de anuncios descendente y por dispositivo.

**Salida esperada de la consulta:**

| dispositivo | anuncios | usuarios |
| --- | --- | --- |
| Móvil | 3 | 2 |
| Web | 3 | 2 |

Creacion VIEW
```sql
CREATE VIEW dbo.vw_anuncios AS
SELECT 
    reproduccion_id, 
    usuario_id, 
    fecha_hora, 
    dispositivo
FROM dbo.reproducciones
WHERE tipo_contenido = N'Anuncio';
```
consulta

```sql
SELECT 
    dispositivo,
    COUNT(reproduccion_id) AS anuncios,
    COUNT(DISTINCT usuario_id) AS usuarios 
FROM dbo.vw_anuncios
GROUP BY dispositivo
ORDER BY anuncios DESC, dispositivo ASC;
```
![alt text](img/vista_anuncios.png)
### Ejercicio 2

Crea la vista `dbo.vw_usuarios_pago` con los usuarios de los planes `Premium` y `Familiar`, sin la columna `email`. Consulta la vista ordenando por fecha de alta.

**Salida esperada:**

| usuario_id | nombre_usuario | pais | plan_suscripcion | fecha_alta |
| --- | --- | --- | --- | --- |
| 3 | juanpi | MX | Premium | 2024-11-20 |
| 1 | alexbeats | ES | Premium | 2025-01-10 |
| 4 | sofi.trap | AR | Familiar | 2026-02-14 |
| 8 | vale_indie | AR | Premium | 2026-05-05 |
| 6 | lucia.m | ES | Premium | 2026-09-01 |
| 10 | kiara_perreo | PR | Premium | 2026-09-21 |

Creacion VIEW
```sql
CREATE VIEW dbo.vw_usuarios_pago AS (
	SELECT usuario_id, nombre_usuario, pais, plan_suscripcion, fecha_alta
	FROM usuarios
	WHERE plan_suscripcion = 'Premium' OR plan_suscripcion = 'Familiar')
```
consulta

```sql
SELECT usuario_id, nombre_usuario, pais, plan_suscripcion, fecha_alta
FROM dbo.vw_usuarios_pago
ORDER BY fecha_alta;
```

![alt text](img/vista_usuarios_pago.png)

### Ejercicio 3

Producto estudia por qué los usuarios saltan canciones. Crea la vista `dbo.vw_saltos` con las reproducciones de tipo `Canción` de menos de 30 segundos: identificador, usuario, canción, fecha y hora, y segundos escuchados. Después, consulta la vista uniéndola con `usuarios` y `canciones` para mostrar el nombre de usuario, el título, los segundos escuchados y la fecha y hora, ordenado por fecha y hora.

**Salida esperada de la consulta:**

| nombre_usuario | titulo | segundos_escuchados | fecha_hora |
| --- | --- | --- | --- |
| sofi.trap | Diamantes Rotos | 20 | 2026-09-15 17:33:00 |
| lucia.m | Verano en Bucle | 15 | 2026-09-16 12:08:00 |
| sofi.trap | Sin Cobertura | 22 | 2026-09-21 18:30:00 |
| vale_indie | Corriente Alterna | 12 | 2026-09-22 07:30:00 |
| alexbeats | Sin Cobertura | 25 | 2026-09-22 10:00:00 |

Creacion VIEW
```sql
CREATE VIEW dbo.vw_saltos AS (
    SELECT r.reproduccion_id, r.usuario_id, r.cancion_id, r.fecha_hora, r.segundos_escuchados
    FROM reproducciones r
    WHERE r.tipo_contenido = 'Canción' AND r.segundos_escuchados < 30
);
```
consulta

```sql
SELECT 
    u.nombre_usuario, 
    c.titulo, 
    v.segundos_escuchados, 
    v.fecha_hora
FROM dbo.vw_saltos v
JOIN usuarios u ON v.usuario_id = u.usuario_id
JOIN canciones c ON v.cancion_id = c.cancion_id
ORDER BY v.fecha_hora;
```

![alt text](img/vista_saltos.png)
La salida es distinta

### Ejercicio 4

El equipo editorial necesita una ficha de catálogo. Crea la vista `dbo.vw_catalogo_detalle` con el identificador y el título de la canción, el nombre del artista (`artista`), el país del artista (`pais_artista`), el nombre del género (`genero`), la duración en segundos (`duracion_seg`) y la duración en minutos con un decimal (`duracion_min`). Consulta las canciones de artistas españoles ordenadas por título. ¿Por qué no aparece Sara Cometa, que es española?

El INNER JOIN exige que haya coincidencias exactas en ambas tablas para mostrar un resultado. Esto significa que, aunque Sara Cometa esté registrada como artista española, aún no tiene ninguna canción asociada en la tabla de canciones

**Salida esperada de la consulta:**

| titulo | artista | genero | duracion_seg | duracion_min |
| --- | --- | --- | --- | --- |
| Forja | Hierro Fundido | Metal | 305 | 5.1 |
| Neón | Luna Roja | Pop | 201 | 3.4 |
| Rimas de Barrio | Verso Libre | Hip Hop | 214 | 3.6 |
| Verano en Bucle | Luna Roja | Pop | 185 | 3.1 |

Creacion VIEW
```sql
CREATE VIEW dbo.vw_catalogo_detalle AS (
    SELECT 
        c.cancion_id, 
        c.titulo, 
        a.nombre AS artista,      
        a.pais AS pais_artista,    
        g.nombre AS genero,        
        c.duracion_seg, 
        CAST((c.duracion_seg / 60.0) AS DECIMAL(10, 1)) AS duracion_min    
        FROM canciones c
    INNER JOIN artistas a ON a.artista_id = c.artista_id
    INNER JOIN generos g ON g.genero_id = a.genero_id
)
```
consulta

```sql
SELECT titulo, artista, genero, duracion_seg, duracion_min
FROM dbo.vw_catalogo_detalle
WHERE pais_artista = 'ES'
```

![alt text](img/vista_catalogo_detalle.png)

### Ejercicio 5

Un compañero ha intentado crear esta vista para el equipo de producto y no consigue que funcione:

```sql
CREATE VIEW dbo.vw_canciones_por_dispositivo
AS
SELECT dispositivo, COUNT(*)
FROM dbo.reproducciones
WHERE tipo_contenido = N'Canción'
GROUP BY dispositivo
ORDER BY COUNT(*) DESC;
```

Explica los dos problemas, corrige la vista (la columna del conteo debe llamarse `reproducciones`) y escribe la consulta que la usa ordenada de más a menos reproducciones.

Falta el AS, en SQL Server, para poder guardar una vista, todas las columnas deben tener un nombre explícito. La expresión COUNT(*) genera una columna anónima, lo que lanza un error. Es necesario asignarle el alias solicitado usando AS reproducciones.

En SQL Server, no se puede usar la cláusula ORDER BY dentro de un CREATE VIEW a menos que vaya acompañada de modificadores como TOP u OFFSET. El ordenamiento debe hacerse siempre en la consulta final que llama a la vista, no en su estructura interna.

**Salida esperada de la consulta:**

| dispositivo | reproducciones |
| --- | --- |
| Móvil | 21 |
| Web | 7 |
| Smart TV | 5 |
| Escritorio | 4 |

Creacion VIEW
```sql
CREATE VIEW dbo.vw_canciones_por_dispositivo AS
SELECT 
    dispositivo, 
    COUNT(*) AS reproducciones
FROM dbo.reproducciones
WHERE tipo_contenido = N'Canción'
GROUP BY dispositivo;
```
consulta

```sql
SELECT dispositivo, reproducciones
FROM vw_canciones_por_dispositivo
ORDER BY reproducciones DESC;
```

![alt text](img/vista_canciones_por_dispositivo.png)
la salida es distinta

### Ejercicio 6

Crea la vista `dbo.vw_kpi_usuario` con una fila por usuario, **incluidos los que no tienen actividad**: identificador, nombre de usuario, plan, país, número de reproducciones válidas (`reproducciones_validas`), minutos escuchados con un decimal (`minutos`) y fecha y hora de su última reproducción válida (`ultima_reproduccion_valida`). Reutiliza `dbo.vw_reproducciones_validas`. Después, con dos consultas sobre la vista:

a) Obtén los usuarios sin ninguna reproducción válida.

**Salida esperada:**

| nombre_usuario | plan_suscripcion | reproducciones_validas | minutos | ultima_reproduccion_valida |
| --- | --- | --- | --- | --- |
| vale_indie | Premium | 0 | 0.0 | NULL |

b) Obtén los usuarios de pago ordenados por minutos de mayor a menor.

**Salida esperada:**

| nombre_usuario | plan_suscripcion | reproducciones_validas | minutos |
| --- | --- | --- | --- |
| juanpi | Premium | 6 | 28.7 |
| alexbeats | Premium | 6 | 17.3 |
| lucia.m | Premium | 4 | 12.1 |
| sofi.trap | Familiar | 4 | 11.3 |
| kiara_perreo | Premium | 1 | 2.9 |
| vale_indie | Premium | 0 | 0.0 |

Creacion VIEW
```sql
CREATE VIEW dbo.vw_kpi_usuario AS (
    SELECT 
        u.usuario_id,
        u.nombre_usuario,
        u.plan_suscripcion,
        u.pais,
        COUNT(r.reproduccion_id) AS reproducciones_validas,
        CAST((SUM(c.duracion_seg) / 60.0) AS DECIMAL(10, 1)) AS minutos,
        MAX(r.fecha_hora) AS ultima_reproduccion_valida
    FROM usuarios u
    INNER JOIN reproducciones r ON r.usuario_id = u.usuario_id
    INNER JOIN canciones c ON r.cancion_id = c.cancion_id
    GROUP BY 
        u.usuario_id,
        u.nombre_usuario,
        u.plan_suscripcion,
        u.pais
);
```
consulta a 

```sql
SELECT nombre_usuario, plan_suscripcion, reproducciones_validas, minutos, ultima_reproduccion_valida
FROM dbo.vw_kpi_usuario
WHERE ultima_reproduccion_valida IS NULL
```
consulta b 

```sql
SELECT nombre_usuario, plan_suscripcion, reproducciones_validas, minutos, ultima_reproduccion_valida
FROM dbo.vw_kpi_usuario
WHERE plan_suscripcion = 'Premium' OR plan_suscripcion = 'Familiar'
```

![alt text](img/vista_kpi_usuario.png)
LAS salidas no coinciden
### Ejercicio 7

Recursos Humanos consulta el organigrama varias veces por semana. Guarda la CTE recursiva del organigrama en la vista `dbo.vw_organigrama` con el identificador, el nombre, el puesto, el nivel (el CEO es nivel 0) y la ruta desde el CEO (`Irene Salas > Tomás Vidal > ...`). Con la vista:

a) Obtén las personas que dependen, directa o indirectamente, de Raúl Benet, ordenadas por nombre.

**Salida esperada:**

| nombre | puesto | nivel |
| --- | --- | --- |
| Carmen Lozano | Data Analyst | 3 |
| Elena Ruiz | Data Engineer | 3 |
| Pablo Ortega | Data Engineer | 3 |

b) Obtén cuántos empleados hay en cada nivel.

**Salida esperada:**

| nivel | empleados |
| --- | --- |
| 0 | 1 |
| 1 | 2 |
| 2 | 3 |
| 3 | 4 |

Creacion VIEW
```sql
CREATE VIEW dbo.vw_organigrama AS 
WITH Organigrama AS (
    SELECT 
        e.empleado_id,
        e.nombre,
        e.puesto,
        0 AS nivel,
        CAST(e.nombre AS VARCHAR(MAX)) AS ruta
    FROM empleados e
    WHERE e.jefe_id IS NULL

    UNION ALL

    SELECT
        e.empleado_id,
        e.nombre,
        e.puesto,
        o.nivel + 1,
        CAST(o.ruta + ' > ' + e.nombre AS VARCHAR(MAX))
    FROM empleados e
    INNER JOIN Organigrama o ON e.jefe_id = o.empleado_id
)
SELECT 
    empleado_id, 
    nombre, 
    puesto, 
    nivel, 
    ruta 
FROM Organigrama;
```

consulta a 

```sql
SELECT nombre, puesto, nivel
FROM dbo.vw_organigrama
WHERE ruta LIKE '%Raúl Benet%'
```

![alt text](img/vista_organigrama_dependientes_raul.png)

consulta b 

```sql
SELECT nivel, COUNT(*) AS empleados
FROM dbo.vw_organigrama
GROUP BY nivel
```

![alt text](img/vista_organigrama_niveles.png)

### Ejercicio 8

El equipo de lanzamientos solo debe gestionar canciones publicadas en 2026. Crea la vista `dbo.vw_canciones_2026` con todas las columnas de `canciones` (escritas de forma explícita), filtrada por `fecha_lanzamiento >= '2026-01-01'` y con `WITH CHECK OPTION`. Antes de ejecutar las siguientes sentencias, **predice** el resultado de cada una. Después, ejecútalas una a una dentro de una transacción y deshaz los cambios al final.

```sql
-- a)
UPDATE dbo.vw_canciones_2026 SET duracion_seg = 170 WHERE titulo = N'Humo Violeta';
-- b)
UPDATE dbo.vw_canciones_2026 SET fecha_lanzamiento = '2025-12-15' WHERE titulo = N'Humo Violeta';
-- c)
UPDATE dbo.vw_canciones_2026 SET duracion_seg = 210 WHERE titulo = N'Neón';
-- d)
INSERT INTO dbo.vw_canciones_2026 (cancion_id, titulo, artista_id, genero_id, duracion_seg, fecha_lanzamiento)
VALUES (116, N'Eco Antiguo', 9, 2, 190, '2025-10-01');
-- e)
INSERT INTO dbo.vw_canciones_2026 (cancion_id, titulo, artista_id, genero_id, duracion_seg, fecha_lanzamiento)
VALUES (117, N'Primer Vuelo', 9, 2, 195, '2026-10-02');
```

**Salida esperada:**

| Sentencia | Resultado |
| --- | --- |
| a) | `(1 row affected)` |
| b) | `Msg 550` |
| c) | `(0 rows affected)` |
| d) | `Msg 550` |
| e) | `(1 row affected)` |

Tras el `ROLLBACK`, `SELECT COUNT(*) FROM dbo.canciones;` devuelve **15** y Humo Violeta conserva sus 167 segundos.

Creacion VIEW
```sql
CREATE VIEW dbo.vw_canciones_2026 AS 
	SELECT cancion_id, titulo, artista_id, genero_id, duracion_seg, fecha_lanzamiento
	FROM canciones
	WHERE fecha_lanzamiento >= '2026-01-01' 
	WITH CHECK OPTION
```
![alt text](img/vista_canciones_2026.png)
### Ejercicio 9

Usando la vista `dbo.vw_catalogo_detalle` del Ejercicio 4, que une `canciones`, `artistas` y `generos`, predice qué ocurre con cada sentencia. Después ejecútalas una a una dentro de una transacción (separadas por `GO`) y, antes del `ROLLBACK`, consulta las canciones cuyo artista empiece por `Luna Roja`.

```sql
-- a)
UPDATE dbo.vw_catalogo_detalle SET duracion_seg = 205 WHERE titulo = N'Neón';
-- b)
UPDATE dbo.vw_catalogo_detalle
SET titulo = N'Neón (Remix)', artista = N'Luna Roja & DJ Coral'
WHERE titulo = N'Neón';
-- c)
UPDATE dbo.vw_catalogo_detalle SET duracion_min = 3.5 WHERE titulo = N'Neón';
-- d)
UPDATE dbo.vw_catalogo_detalle SET artista = N'Luna Roja Oficial' WHERE titulo = N'Neón';
```

**Salida esperada:**

| Sentencia | Resultado |
| --- | --- |
| a) | `(1 row affected)` |
| b) | `Msg 4405` |
| c) | `Msg 4406` |
| d) | `(1 row affected)` |

**Consulta antes del `ROLLBACK`:**

| titulo | artista | duracion_seg |
| --- | --- | --- |
| Neón | Luna Roja Oficial | 205 |
| Verano en Bucle | Luna Roja Oficial | 185 |

¿Por qué ha cambiado también el artista de Verano en Bucle si el `UPDATE` filtraba por Neón?

![alt text](img/vista_catalogo_detalle_actualizacion.png)

### Ejercicio 10

Un compañero quiere proteger la ficha de artistas con `SCHEMABINDING`, pero su vista no se crea:

```sql
CREATE OR ALTER VIEW dbo.vw_artistas_ficha
WITH SCHEMABINDING
AS
SELECT *
FROM artistas AS a
JOIN dbo.generos AS g ON g.genero_id = a.genero_id;
```

a) Identifica los tres problemas y corrige la vista para que devuelva el identificador del artista, su nombre (`artista`), su país y el nombre de su género (`genero`). Consulta los artistas españoles ordenados por nombre.

Uso de SELECT *: La opción de ligado de esquema prohíbe devolver todas las columnas automáticamente. Deben nombrarse una a una explícitamente

Nombres de un solo nivel:: Es obligatorio usar nombres de objeto de dos partes en el FROM y los JOIN 

Faltan AS, como ambas tablas tienen columnas que pueden llamarse igual, hay que diferenciarlas indicando explícitamente de qué tabla provienen y usar AS para que la vista devuelva las columnas artista y genero que pide el enunciado.

```sql
CREATE OR ALTER VIEW dbo.vw_artistas_ficha
WITH SCHEMABINDING
AS
SELECT 
    a.artista_id,
    a.nombre AS artista,
    a.pais,
    g.nombre AS genero
FROM dbo.artistas AS a
LEFT JOIN dbo.generos AS g ON g.genero_id = a.genero_id; 

GO

SELECT artista, pais, genero
FROM dbo.vw_artistas_ficha
WHERE pais = 'ES'
ORDER BY artista;
```
**Salida esperada:**

| artista | pais | genero |
| --- | --- | --- |
| Hierro Fundido | ES | Metal |
| Luna Roja | ES | Pop |
| Sara Cometa | ES | Pop |
| Verso Libre | ES | Hip Hop |
![alt text](img/vista_artistas_ficha.png)
b) Intenta ampliar la columna `nombre` de `artistas` a `nvarchar(150)`. ¿Qué ocurre y por qué aparecen dos vistas en los mensajes?

**Salida esperada:** un `Msg 5074` por cada vista enlazada que usa la columna (`vw_artistas_ficha` y `vw_catalogo_canciones`, del Ejemplo 11) seguido de `Msg 4922`.
![alt text](img/schemabinding_alter_artistas_error.png)
c) Con `sys.dm_sql_referencing_entities`, obtén las vistas que dependen directamente de `dbo.artistas`, ordenadas por nombre. ¿Cuáles de ellas impiden el cambio del apartado b) y cuáles no? ¿Por qué?

```sql
SELECT referencing_schema_name, referencing_entity_name
FROM sys.dm_sql_referencing_entities('dbo.artistas', 'OBJECT')
ORDER BY referencing_entity_name;
```

**Salida esperada** (si has creado otros objetos sobre `artistas`, aparecerán también):

| referencing_schema_name | referencing_entity_name |
| --- | --- |
| dbo | vw_artistas_ficha |
| dbo | vw_catalogo_canciones |
| dbo | vw_catalogo_detalle |
| dbo | vw_kpi_cancion |
| dbo | vw_reproducciones_detalle |

![alt text](img/dependencias_artistas.png)
Salida dif
### Ejercicio 11

El panel de dispositivos de Producto se refresca cada minuto. Un compañero ha preparado esta vista para materializarla, pero al crear el índice SQL Server la rechaza:

```sql
DROP VIEW IF EXISTS dbo.vw_ix_consumo_dispositivo;
GO

CREATE VIEW dbo.vw_ix_consumo_dispositivo
WITH SCHEMABINDING
AS
SELECT dispositivo,
       AVG(segundos_escuchados) AS media_segundos
FROM dbo.reproducciones
WHERE tipo_contenido = N'Canción'
  AND segundos_escuchados >= 30
GROUP BY dispositivo;
GO

CREATE UNIQUE CLUSTERED INDEX IX_vw_ix_consumo_dispositivo
    ON dbo.vw_ix_consumo_dispositivo (dispositivo);
```

a) Explica por qué falla y corrígela para que guarde el número de reproducciones válidas (`reproducciones_validas`) y los segundos totales (`segundos`) por dispositivo. Crea el índice.

No se puede usar la función de agregación AVG(). Además, cuando usas un GROUP BY en una vista indexada, SQL Server obliga a incluir la función COUNT_BIG(*) para que el motor pueda llevar la cuenta exacta de las filas agrupadas y actualizar el índice de forma eficiente.

```sql
DROP VIEW IF EXISTS dbo.vw_ix_consumo_dispositivo;
GO

CREATE VIEW dbo.vw_ix_consumo_dispositivo
WITH SCHEMABINDING
AS
SELECT 
    dispositivo,
    COUNT_BIG(*) AS reproducciones_validas,   
    SUM(segundos_escuchados) AS segundos     
FROM dbo.reproducciones
WHERE tipo_contenido = N'Canción'
  AND segundos_escuchados >= 30
GROUP BY dispositivo;
GO

CREATE UNIQUE CLUSTERED INDEX IX_vw_ix_consumo_dispositivo
    ON dbo.vw_ix_consumo_dispositivo (dispositivo);
GO
```

b) Consulta la vista con `NOEXPAND` calculando los minutos y la media de segundos por reproducción, ambos con un decimal. Ordena por reproducciones descendente y por dispositivo.

```sql
SELECT 
    dispositivo, 
    reproducciones_validas,
    CAST((segundos / 60.0) AS DECIMAL(10, 1)) AS minutos,
    CAST((segundos * 1.0 / reproducciones_validas) AS DECIMAL(10, 1)) AS media_segundos
FROM dbo.vw_ix_consumo_dispositivo WITH (NOEXPAND)
ORDER BY reproducciones_validas DESC, dispositivo;
```

**Salida esperada:**

| dispositivo | reproducciones_validas | minutos | media_segundos |
| --- | --- | --- | --- |
| Móvil | 17 | 54.0 | 190.5 |
| Web | 7 | 25.9 | 221.7 |
| Escritorio | 4 | 21.5 | 321.8 |
| Smart TV | 4 | 12.1 | 181.5 |

![alt text](img/vista_indexada_consumo_dispositivo.png)

c) Dentro de una transacción, inserta la reproducción 44 (usuario 6, canción 102, `'2026-09-22 21:00'`, 201 segundos, `Smart TV`, `Canción`), consulta la fila de `Smart TV` de la vista y deshaz el cambio.

```sql
BEGIN TRAN;

INSERT INTO dbo.reproducciones 
    (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido)
VALUES 
    (44, 6, 102, '2026-09-22 21:00:00', 201, N'Smart TV', N'Canción');

SELECT 
    dispositivo, 
    reproducciones_validas, 
    segundos
FROM dbo.vw_ix_consumo_dispositivo WITH (NOEXPAND)
WHERE dispositivo = N'Smart TV';

ROLLBACK TRAN;
GO
```

**Salida esperada antes del `ROLLBACK`:**

| dispositivo | reproducciones_validas | segundos |
| --- | --- | --- |
| Smart TV | 5 | 927 |

![alt text](img/vista_indexada_smart_tv_transaccion.png)

# Parte 03. Caso de estudio Sonora: las vistas para el cuadro de mando

## Contexto

El informe del martes funcionó. El comité de dirección de Sonora vio las cifras de la semana y tomó una decisión: a partir de ahora quiere un **cuadro de mando en Power BI** que se actualice solo, en lugar de pedir cifras por mensaje cada semana.

Carmen Lozano (Data Analyst) se encargará del cuadro de mando. Antes de que conecte Power BI, Raúl Benet (Head of Data) te envía este mensaje:

> *"Carmen va a conectar Power BI esta semana y no quiero que el cuadro de mando lea las tablas directamente. Prepárale un conjunto de vistas, todas con el prefijo `vw_bi_`, que sean lo único que use. Las reglas de negocio tienen que estar dentro de las vistas, no en Power BI, para que no haya dos versiones de 'reproducción válida'. Aprovecha también para resolver dos peticiones que tengo pendientes: Laura quiere que su equipo de LATAM pueda corregir datos de sus usuarios sin tocar los de España, y Hugo quiere ampliar un campo de `usuarios`. Todo en un script que se pueda ejecutar varias veces."*
> 

Todo el trabajo se hace sobre `SonoraDB`.

**Reglas de negocio de Sonora:**

- Una reproducción es **válida** cuando es de tipo `Canción` y se han escuchado al menos **30 segundos**. Por debajo es un **salto**.
- Los **géneros principales** son los hijos directos del género raíz `Música`. Cada subgénero, a cualquier profundidad, cuenta para su género principal.
- Los **mercados LATAM** son México (`MX`), Argentina (`AR`), Colombia (`CO`) y Puerto Rico (`PR`).
- La **semana de análisis** del cuadro de mando va del 16/09/2026 al 22/09/2026, ambos incluidos.

---

## Preparación

Ejecuta este script antes de empezar. Garantiza el punto de partida (43 reproducciones y 10 usuarios) aunque no hayas hecho las cargas de clases anteriores. Es idempotente.

```sql
USE SonoraDB;
GO

-- 1. Cargas de la clase de subconsultas y CTE
INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido)
SELECT s.reproduccion_id, s.usuario_id, s.cancion_id, s.fecha_hora,
       s.segundos_escuchados, s.dispositivo, s.tipo_contenido
FROM dbo.stg_reproducciones AS s
WHERE NOT EXISTS (SELECT 1 FROM dbo.reproducciones AS r WHERE r.reproduccion_id = s.reproduccion_id);

INSERT INTO dbo.usuarios (usuario_id, nombre_usuario, email, pais, plan_suscripcion, fecha_alta)
SELECT s.usuario_id, s.nombre_usuario, s.email, s.pais, s.plan_suscripcion, s.fecha_alta
FROM dbo.stg_usuarios AS s
WHERE NOT EXISTS (SELECT 1 FROM dbo.usuarios AS u WHERE u.usuario_id = s.usuario_id);
GO

-- 2. Lote del 22/09
DROP TABLE IF EXISTS dbo.stg_reproducciones_2209;

CREATE TABLE dbo.stg_reproducciones_2209 (
    reproduccion_id      int,
    usuario_id           int,
    cancion_id           int,
    fecha_hora           datetime2(0),
    segundos_escuchados  int,
    dispositivo          nvarchar(20),
    tipo_contenido       nvarchar(10)
);

INSERT INTO dbo.stg_reproducciones_2209
    (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido) VALUES
(37, 5,  NULL, '2026-09-21 22:00', 30,  N'Móvil', N'Anuncio'),
(38, 5,  104,  '2026-09-21 22:01', 190, N'Móvil', N'Canción'),
(39, 8,  106,  '2026-09-22 07:30', 12,  N'Móvil', N'Canción'),
(40, 10, 103,  '2026-09-22 09:00', 176, N'Móvil', N'Canción'),
(41, 9,  NULL, '2026-09-22 09:10', 30,  N'Web',   N'Anuncio'),
(42, 9,  111,  '2026-09-22 09:11', 356, N'Web',   N'Canción'),
(43, 1,  114,  '2026-09-22 10:00', 25,  N'Móvil', N'Canción');

INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido)
SELECT s.reproduccion_id, s.usuario_id, s.cancion_id, s.fecha_hora,
       s.segundos_escuchados, s.dispositivo, s.tipo_contenido
FROM dbo.stg_reproducciones_2209 AS s
WHERE NOT EXISTS (SELECT 1 FROM dbo.reproducciones AS r WHERE r.reproduccion_id = s.reproduccion_id);
GO

-- 3. Comprobación
SELECT (SELECT COUNT(*) FROM dbo.reproducciones) AS reproducciones,
       (SELECT COUNT(*) FROM dbo.usuarios)       AS usuarios;
```

**Salida esperada:**

| reproducciones | usuarios |
| --- | --- |
| 43 | 10 |

---

## Requerimientos

### Requerimiento 1. Tabla de hechos de reproducciones válidas

**Solicitado por:** Carmen Lozano (Data Analyst)

Crea la vista `dbo.vw_bi_hechos_reproduccion`: **una fila por reproducción válida** con todo lo que el cuadro de mando necesita para filtrar y agrupar sin hacer ningún `JOIN` en Power BI: identificador de la reproducción, fecha (solo el día, sin hora), fecha y hora, identificador y nombre del usuario, país del usuario, plan, título de la canción, artista, género, género principal, dispositivo y segundos escuchados.

La vista debe ser independiente de las vistas creadas en clase (solo lee tablas) y debe resolver el género principal internamente. Comprueba que tiene exactamente una fila por reproducción válida y entrega el resumen por país del usuario: reproducciones, oyentes distintos y minutos con un decimal.

#### Creación de la vista

```sql
CREATE OR ALTER VIEW dbo.vw_bi_hechos_reproduccion
AS
WITH JerarquiaGeneros AS (
    SELECT
        g.genero_id,
        g.nombre AS genero,
        g.genero_id AS id_principal,
        g.nombre AS genero_principal
    FROM dbo.generos g
    INNER JOIN dbo.generos padre ON g.genero_padre_id = padre.genero_id
    WHERE padre.nombre = 'Música'

    UNION ALL

    SELECT
        hijo.genero_id,
        hijo.nombre AS genero,
        j.id_principal,
        j.genero_principal
    FROM dbo.generos hijo
    INNER JOIN JerarquiaGeneros j ON hijo.genero_padre_id = j.genero_id
)
SELECT
    r.reproduccion_id,
    CAST(r.fecha_hora AS DATE) AS fecha,
    r.fecha_hora,
    u.usuario_id,
    u.nombre_usuario,
    u.pais,
    u.plan_suscripcion,
    c.titulo,
    a.nombre AS artista,
    g.genero,
    g.genero_principal,
    r.dispositivo,
    r.segundos_escuchados
FROM dbo.reproducciones r
INNER JOIN dbo.usuarios u ON r.usuario_id = u.usuario_id
INNER JOIN dbo.canciones c ON r.cancion_id = c.cancion_id
INNER JOIN dbo.artistas a ON c.artista_id = a.artista_id
INNER JOIN JerarquiaGeneros g ON c.genero_id = g.genero_id
WHERE r.tipo_contenido = 'Canción'
  AND r.segundos_escuchados >= 30;
```

#### Consulta de comprobación: resumen por país

```sql
SELECT
    pais,
    COUNT(*) AS reproducciones,
    COUNT(DISTINCT usuario_id) AS oyentes_distintos,
    ROUND(CAST(SUM(segundos_escuchados) AS FLOAT) / 60, 1) AS minutos
FROM dbo.vw_bi_hechos_reproduccion
GROUP BY pais;
```

![alt text](img/vista_bi_hechos_por_pais.png)

### Requerimiento 2. Evolución diaria

**Solicitado por:** Carmen Lozano (Data Analyst)

Crea la vista `dbo.vw_bi_kpi_diario` con una fila por día: reproducciones válidas, oyentes distintos y minutos escuchados con un decimal. Debe construirse sobre la vista del Requerimiento 1. Entrega la consulta que usará Power BI para mostrar la semana de análisis, ordenada por fecha.

#### Creación de la vista

```sql
CREATE OR ALTER VIEW dbo.vw_bi_kpi_diario
AS
SELECT
    fecha,
    COUNT(*) AS reproducciones_validas,
    COUNT(DISTINCT usuario_id) AS oyentes_distintos,
    ROUND(CAST(SUM(segundos_escuchados) AS FLOAT) / 60, 1) AS minutos_escuchados
FROM dbo.vw_bi_hechos_reproduccion
GROUP BY fecha;
```

#### Consulta para Power BI: semana de análisis

```sql
SELECT *
FROM dbo.vw_bi_kpi_diario
WHERE fecha BETWEEN '2026-09-16' AND '2026-09-22'
ORDER BY fecha;
```

![alt text](img/vista_bi_kpi_diario.png)

### Requerimiento 3. Indicadores por género principal

**Solicitado por:** Nuria Campos (CMO)

Crea la vista `dbo.vw_bi_kpi_genero_principal` con el acumulado histórico de cada género principal: reproducciones válidas, oyentes distintos y minutos con un decimal. Deben aparecer los cuatro géneros principales aunque alguno no tenga actividad. Entrega la consulta ordenada por reproducciones de mayor a menor.

#### Creación de la vista

```sql
CREATE OR ALTER VIEW dbo.vw_bi_kpi_genero_principal
AS
WITH GenerosPrincipales AS (
    SELECT g.nombre AS genero_principal
    FROM dbo.generos g
    INNER JOIN dbo.generos padre ON g.genero_padre_id = padre.genero_id
    WHERE padre.nombre = 'Música'
)
SELECT
    gp.genero_principal,
    COUNT(h.reproduccion_id) AS reproducciones_validas,
    COUNT(DISTINCT h.usuario_id) AS oyentes_distintos,
    ISNULL(ROUND(CAST(SUM(h.segundos_escuchados) AS FLOAT) / 60, 1), 0.0) AS minutos
FROM GenerosPrincipales gp
LEFT JOIN dbo.vw_bi_hechos_reproduccion h
    ON gp.genero_principal = h.genero_principal
GROUP BY gp.genero_principal;
```

#### Consulta ordenada

```sql
SELECT *
FROM dbo.vw_bi_kpi_genero_principal
ORDER BY reproducciones_validas DESC;
```

![alt text](img/vista_bi_kpi_genero_principal.png)

### Requerimiento 4. Rendimiento de canciones

**Solicitado por:** equipo de relación con sellos

Los sellos quieren saber qué canciones "enganchan" y cuáles se saltan. Crea la vista `dbo.vw_bi_rendimiento_canciones` con todas las canciones del catálogo: título, artista, fecha de lanzamiento, reproducciones totales de la canción (válidas o no), reproducciones válidas, saltos y **tasa de salto** (porcentaje de saltos sobre el total, con un decimal). Una canción sin reproducciones debe aparecer con tasa `NULL`, no con un error de división entre cero. Entrega la consulta de las canciones con algún salto, ordenadas por tasa de salto descendente.

#### Creación de la vista

```sql
CREATE OR ALTER VIEW dbo.vw_bi_rendimiento_canciones
AS
SELECT
    c.titulo,
    a.nombre AS artista,
    c.fecha_lanzamiento,
    COUNT(r.reproduccion_id) AS reproducciones_totales,
    SUM(CASE WHEN r.tipo_contenido = 'Canción' AND r.segundos_escuchados >= 30 THEN 1 ELSE 0 END) AS reproducciones_validas,
    SUM(CASE WHEN r.tipo_contenido = 'Canción' AND r.segundos_escuchados < 30 THEN 1 ELSE 0 END) AS saltos,
    CASE
        WHEN COUNT(CASE WHEN r.tipo_contenido = 'Canción' THEN 1 END) = 0 THEN NULL
        ELSE ROUND(CAST(SUM(CASE WHEN r.tipo_contenido = 'Canción' AND r.segundos_escuchados < 30 THEN 1 ELSE 0 END) AS FLOAT) * 100.0
             / COUNT(CASE WHEN r.tipo_contenido = 'Canción' THEN 1 END), 1)
    END AS tasa_salto
FROM dbo.canciones c
INNER JOIN dbo.artistas a ON c.artista_id = a.artista_id
LEFT JOIN dbo.reproducciones r ON c.cancion_id = r.cancion_id
GROUP BY c.cancion_id, c.titulo, a.nombre, c.fecha_lanzamiento;
```

#### Consulta para el equipo de relación con sellos

```sql
SELECT *
FROM dbo.vw_bi_rendimiento_canciones
WHERE saltos > 0
ORDER BY tasa_salto DESC;
```

![alt text](img/vista_bi_rendimiento_canciones.png)

### Requerimiento 5. Mantenimiento de usuarios LATAM

**Solicitado por:** Laura Gil (Marketing)

El equipo de Marketing LATAM tiene que poder corregir el plan y el país de sus usuarios, pero nunca ver emails ni tocar usuarios de otros mercados, ni siquiera por error. Crea la vista `dbo.vw_usuarios_latam` (no lleva el prefijo `vw_bi_` porque no es para el cuadro de mando, sino para mantenimiento) con identificador, nombre de usuario, país, plan y fecha de alta de los usuarios LATAM, y garantiza que ninguna modificación hecha a través de ella pueda sacar a un usuario del ámbito LATAM.

Entrega el listado de la vista ordenado por país y nombre, y demuestra dentro de una transacción que se deshace al final:

- **a)** Se puede cambiar el plan de nachox a `Premium`.
- **b)** No se puede cambiar el país de juanpi a `ES`.
- **c)** Un intento de modificar a marta_rock (España) a través de la vista no afecta a ninguna fila.

#### Creación de la vista

```sql
CREATE OR ALTER VIEW dbo.vw_usuarios_latam
AS
SELECT
    usuario_id,
    nombre_usuario,
    pais,
    plan_suscripcion,
    fecha_alta
FROM dbo.usuarios
WHERE pais IN ('MX', 'AR', 'CO', 'PR')
WITH CHECK OPTION;
```

#### Listado ordenado

```sql
SELECT *
FROM dbo.vw_usuarios_latam
ORDER BY pais, nombre_usuario;
```

#### Transacción de demostración

```sql
BEGIN TRAN;

UPDATE dbo.vw_usuarios_latam
SET plan_suscripcion = 'Premium'
WHERE nombre_usuario = 'nachox';

BEGIN TRY
    UPDATE dbo.vw_usuarios_latam
    SET pais = 'ES'
    WHERE nombre_usuario = 'juanpi';
END TRY
BEGIN CATCH
    PRINT 'Error esperado (WITH CHECK OPTION): ' + ERROR_MESSAGE();
END CATCH;

UPDATE dbo.vw_usuarios_latam
SET plan_suscripcion = 'Premium'
WHERE nombre_usuario = 'marta_rock';
PRINT 'Filas afectadas marta_rock: ' + CAST(@@ROWCOUNT AS VARCHAR);

ROLLBACK TRAN;
```

![alt text](img/vista_usuarios_latam_transaccion.png)

### Requerimiento 6. La página principal, blindada

**Solicitado por:** Carmen Lozano (Data Analyst) y Hugo Marín (Backend Lead)

La página principal del cuadro de mando muestra el consumo por país y plan, y Carmen no quiere que deje de funcionar porque alguien cambie una tabla sin avisar. Crea la vista `dbo.vw_bi_consumo_pais_plan` **enlazada al esquema** con el país del usuario, el plan, las reproducciones válidas y los minutos con un decimal. Entrega la consulta ordenada por minutos de mayor a menor.

Después, responde a Hugo: Backend quiere lanzar el plan `Premium Estudiante Anual` (24 caracteres) y necesita ampliar `usuarios.plan_suscripcion` de `nvarchar(20)` a `nvarchar(30)`. Ejecuta el `ALTER TABLE`, explica qué ocurre y describe los pasos para hacer el cambio sin dejar el cuadro de mando roto.

#### Creación de la vista

```sql
CREATE OR ALTER VIEW dbo.vw_bi_consumo_pais_plan
WITH SCHEMABINDING
AS
SELECT
    u.pais,
    u.plan_suscripcion,
    COUNT_BIG(*) AS reproducciones_validas,
    ISNULL(ROUND(CAST(SUM(r.segundos_escuchados) AS FLOAT) / 60, 1), 0.0) AS minutos
FROM dbo.reproducciones r
INNER JOIN dbo.usuarios u ON r.usuario_id = u.usuario_id
WHERE r.tipo_contenido = 'Canción'
  AND r.segundos_escuchados >= 30
GROUP BY u.pais, u.plan_suscripcion;
```

#### Consulta para el cuadro de mando

```sql
SELECT *
FROM dbo.vw_bi_consumo_pais_plan
ORDER BY minutos DESC;
```

![alt text](img/vista_bi_consumo_pais_plan.png)

#### Respuesta a Hugo: alteración de la tabla

Al intentar ejecutar la siguiente sentencia, SQL Server devolverá un error. Esto ocurre porque la vista `vw_bi_consumo_pais_plan` fue creada con `SCHEMABINDING`, lo que bloquea estructuralmente las columnas subyacentes referenciadas para garantizar que los objetos dependientes no se rompan.

```sql
ALTER TABLE dbo.usuarios
ALTER COLUMN plan_suscripcion nvarchar(30);
```

Pasos para hacer el cambio sin romper el cuadro de mando:

1. Eliminar temporalmente el blindaje de la vista (usar `ALTER VIEW` quitando `WITH SCHEMABINDING` o hacer `DROP VIEW`).
2. Ejecutar el `ALTER TABLE` sobre `dbo.usuarios` para ampliar el campo a `nvarchar(30)`.
3. Volver a crear o alterar la vista incluyendo nuevamente `WITH SCHEMABINDING` para restaurar el blindaje. Como Power BI lee la vista y no la tabla, los usuarios no notarán la interrupción si los tres pasos se envuelven en una misma transacción.

### Requerimiento 7. Mapa de dependencias

**Solicitado por:** Raúl Benet (Data)

Raúl quiere saber qué habría que tocar si un día cambia la regla de reproducción válida. Con `sys.dm_sql_referencing_entities`, obtén:

- **a)** Las vistas `vw_bi_` que leen directamente la tabla `dbo.reproducciones`.
- **b)** Las vistas que leen directamente `dbo.vw_bi_hechos_reproduccion`.

#### Consulta del apartado a

```sql
SELECT referencing_schema_name, referencing_entity_name
FROM sys.dm_sql_referencing_entities('dbo.reproducciones', 'OBJECT')
WHERE referencing_entity_name LIKE 'vw_bi_%';
```

#### Consulta del apartado b

```sql
SELECT referencing_schema_name, referencing_entity_name
FROM sys.dm_sql_referencing_entities('dbo.vw_bi_hechos_reproduccion', 'OBJECT');
```

![alt text](img/vista_bi_mapa_dependencias.png)
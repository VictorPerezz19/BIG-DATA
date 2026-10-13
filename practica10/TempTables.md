# Parte 02 · Ejercicios de refuerzo

> Todos los ejercicios se resuelven sobre `SonoraDB` con el punto de partida de la clase (43 reproducciones, 10 usuarios y 15 canciones). Recuerda: una reproducción es **válida** si es de tipo `Canción` y tiene al menos 30 segundos escuchados, y la semana de análisis va del 16/09/2026 al 22/09/2026. Todos los scripts deben poder ejecutarse varias veces en la misma ventana sin error, y ninguno debe crear objetos en `SonoraDB`.
> 

### Ejercicio 1

El equipo de relación con sellos va a hacer varias consultas sobre los lanzamientos de este año. Guarda en la tabla temporal `#lanzamientos_2026` las canciones lanzadas en 2026, con su identificador, su título, el nombre del artista y la fecha de lanzamiento. Después, consulta sobre ella cuántos lanzamientos tiene cada artista, ordenados de más a menos y, en caso de empate, por nombre.

**Salida esperada:** `(9 rows affected)` al crear la tabla, y la consulta devuelve:

| artista | lanzamientos |
| --- | --- |
| MC Brisa | 3 |
| Nébula | 3 |
| DJ Coral | 1 |
| Los Voltios | 1 |
| Luna Roja | 1 |

![Lanzamientos de 2026 por artista](img/ejercicio-01-lanzamientos-2026.png)

### Ejercicio 2

Finanzas necesita trabajar durante la mañana con la lista de usuarios de pago (planes `Premium` y `Familiar`). Crea con `CREATE TABLE` la tabla temporal `#usuarios_pago`, con el identificador como clave primaria, el nombre de usuario, el país y el plan, y llénala con un `INSERT ... SELECT`. Consulta cuántos usuarios de pago hay por país, de más a menos y por país en caso de empate. Por último, ejecuta de nuevo solo el `INSERT` y explica qué ocurre.

**Salida esperada:** `(6 rows affected)` al llenar la tabla, y la consulta devuelve:

| pais | usuarios_pago |
| --- | --- |
| AR | 2 |
| ES | 2 |
| MX | 1 |
| PR | 1 |

![Usuarios de pago por país](img/ejercicio-02-usuarios-pago.png)

### Ejercicio 3

Hugo Marín ha escrito este script para revisar las canciones de más de cinco minutos. La primera vez funciona y devuelve 4. Cuando lo ejecuta por segunda vez en la misma ventana, falla.

```sql
SELECT cancion_id, titulo, duracion_seg
INTO #largas
FROM dbo.canciones
WHERE duracion_seg > 300;

SELECT COUNT(*) AS canciones_largas FROM #largas;
```

Explica qué error aparece y por qué, y corrige el script para que se pueda ejecutar todas las veces que haga falta. Responde también: si Hugo abre una ventana nueva y ejecuta allí el script original, sin corregir, ¿falla la primera vez?

![Error al crear una tabla temporal existente](img/ejercicio-03-tabla-largas-corregida.png)
Esto ocurre porque la instrucción intenta crear la tabla, pero en la segunda ejecución dentro de la misma sesión, la tabla temporal local ya existe

**Salida esperada del script corregido, en cualquier ejecución:**

canciones_largas

---

4

---

Hay que poner el DROP TABLE IF EXISTS
![Recuento de canciones largas](img/ejercicio-03-recuento-canciones-largas.png)

### Ejercicio 4

Sin ejecutarlo, indica qué devuelve cada uno de los tres lotes de este script. Después ejecútalo para comprobarlo.

```sql
DROP TABLE IF EXISTS #paises;

CREATE TABLE #paises (pais char(2) NOT NULL);
DECLARE @paises TABLE (pais char(2) NOT NULL);

INSERT INTO #paises (pais) VALUES ('ES'), ('MX');
INSERT INTO @paises (pais) VALUES ('ES'), ('MX');

SELECT COUNT(*) AS a FROM #paises;
SELECT COUNT(*) AS b FROM @paises;
GO

SELECT COUNT(*) AS c FROM #paises;
SELECT COUNT(*) AS d FROM @paises;
GO

SELECT COUNT(*) AS e FROM #paises;
GO
```

**Salida esperada:** el primer lote devuelve `a = 2` y `b = 2`. El segundo lote no devuelve ningún resultado, solo un error. El tercer lote devuelve `e = 2`.

-Primer lote (hasta el primer GO): Crea ambas tablas temporales, inserta 2 filas en cada una y devuelve el conteo. Resultados: a = 2 y b = 2.

-Segundo lote (entre el primer y el segundo GO): Fallará. Las variables de tabla (@paises) solo existen en el lote (batch) donde se declaran. Tras el primer GO, @paises desaparece, provocando un error de sintaxis, mientras que #paises sí sobrevive.

-Tercer lote: Sigue reconociendo la tabla temporal #paises, que pertenece a la sesión completa. Devolverá e = 2.

![Tablas temporales y variables por lotes](img/ejercicio-04-tablas-temporales-por-lotes.png)
![Error de variable de tabla fuera del lote](img/ejercicio-04-error-variable-tabla.png)

### Ejercicio 5

Carmen va a responder tres preguntas sobre **todas** las reproducciones válidas del histórico, no solo las de la semana. Guarda esas reproducciones en `#validas` (identificador, usuario, canción, segundos y dispositivo) y responde, usando siempre esa tabla:

a) Reproducciones válidas y minutos (con un decimal) por país del usuario, ordenado por reproducciones de mayor a menor.

b) Títulos de las canciones del catálogo que no tienen ninguna reproducción válida, por orden alfabético.

c) Usuarios que no tienen ninguna reproducción válida, con su plan.

**Salida esperada:** `(32 rows affected)` al crear la tabla.

a)

| pais | reproducciones | minutos |
| --- | --- | --- |
| ES | 15 | 48.4 |
| MX | 9 | 38.3 |
| AR | 4 | 11.3 |
| CO | 3 | 12.4 |
| PR | 1 | 2.9 |

b)

titulo

---

Latido

---

Sin Cobertura

---

c)

| nombre_usuario | plan_suscripcion |
| --- | --- |
| vale_indie | Premium |

![Reproducciones válidas por país](img/ejercicio-05-reproducciones-validas.png)

### Ejercicio 6

Finanzas quiere estimar los royalties de la semana de análisis por plan. La tarifa no está en ninguna tabla de Sonora: se pagan **0,08 €** por cada minuto válido escuchado por un usuario `Premium` o `Familiar` y **0,02 €** por cada minuto válido de un usuario `Free`. Guarda las tarifas en una variable de tabla `@tarifas` y calcula, a partir de `#validas_semana` (la tabla del Ejemplo 1; si ya no existe en tu sesión, vuelve a crearla), los minutos con un decimal, la tarifa y el importe con dos decimales por plan. Ordena por importe de mayor a menor.

**Salida esperada:**

| plan_suscripcion | minutos | euros_minuto | importe |
| --- | --- | --- | --- |
| Premium | 39.5 | 0.08 | 3.16 |
| Free | 29.3 | 0.02 | 0.59 |
| Familiar | 5.6 | 0.08 | 0.45 |

![Royalties por plan](img/ejercicio-06-royalties-por-plan.png)

### Ejercicio 7

El equipo editorial quiere clasificar el catálogo por duración para montar playlists, sin modificar la tabla `canciones`. Copia en `#catalogo` el identificador, el título y la duración de todas las canciones. Añade una columna `formato` y rellénala: `Corta` si dura menos de 180 segundos, `Estándar` si dura entre 180 y 300 (ambos incluidos) y `Larga` si dura más de 300. Muestra cuántas canciones hay de cada formato, de más a menos y por formato en caso de empate. Después borra de `#catalogo` las canciones cortas y comprueba cuántas filas quedan en `#catalogo` y cuántas en `canciones`.

**Salida esperada:**

| formato | canciones |
| --- | --- |
| Estándar | 7 |
| Corta | 4 |
| Larga | 4 |

Tras el borrado:

| filas_catalogo_temporal | filas_canciones |
| --- | --- |
| 11 | 15 |

![Catálogo clasificado por duración](img/ejercicio-07-catalogo-por-duracion.png)

### Ejercicio 8

Nuria Campos quiere revisar desde su equipo las cifras por artista de la semana de análisis antes de la reunión con los sellos. Publica en una tabla temporal global `##artistas_semana` el nombre de cada artista, sus reproducciones válidas de la semana y sus minutos con un decimal. Después abre una segunda ventana de consulta y, desde ella, muestra solo los artistas con más de una reproducción, ordenados por reproducciones de mayor a menor.

Responde además:

a) ¿Qué le ocurre a la consulta de Nuria si cierras la primera ventana?
si cierro la primera ventana (y nadie más está usando la tabla), la tabla temporal global ##artistas_semana se elimina automáticamente por SQL Server y la segunda ventana ya no podrá consultarla.
b) ¿Por qué no sería buena idea incluir en esta tabla el email de los oyentes de cada artista?
Las tablas temporales globales (##) son accesibles y visibles por todos los usuarios conectados al mismo servidor SQL. Exponer información de identificación personal (PII) como el email, vulnera drásticamente la privacidad y seguridad de los datos.

**Salida esperada:** `(8 rows affected)` al crear la tabla. Desde la segunda ventana:

| artista | reproducciones | minutos |
| --- | --- | --- |
| MC Brisa | 9 | 26.0 |
| Los Voltios | 4 | 14.4 |
| Luna Roja | 3 | 9.5 |
| Verso Libre | 2 | 7.1 |

![Artistas de la semana](img/ejercicio-08-artistas-semana.png)

### Ejercicio 9

Finanzas está simulando una subida de precio del plan Premium. Sin ejecutarlo, indica qué devuelven las dos consultas finales de este script. Después ejecútalo completo, de una vez, para comprobarlo.

```sql
DROP TABLE IF EXISTS #precios;

CREATE TABLE #precios (
    plan_suscripcion  nvarchar(20)  NOT NULL PRIMARY KEY,
    precio_mes        decimal(5,2)  NOT NULL
);

INSERT INTO #precios (plan_suscripcion, precio_mes)
VALUES (N'Premium', 10.99), (N'Familiar', 17.99);

DECLARE @cambios TABLE (
    plan_suscripcion  nvarchar(20)  NOT NULL,
    precio_nuevo      decimal(5,2)  NOT NULL
);

BEGIN TRAN;

    UPDATE #precios
    SET precio_mes = 11.99
    WHERE plan_suscripcion = N'Premium';

    INSERT INTO @cambios (plan_suscripcion, precio_nuevo)
    VALUES (N'Premium', 11.99);

ROLLBACK;

SELECT plan_suscripcion, precio_mes FROM #precios ORDER BY plan_suscripcion;

SELECT plan_suscripcion, precio_nuevo FROM @cambios;
```

La primera consulta muestra Familiar 17.99 y Premium 10.99. Porque el ROLLBACK deshace todas las acciones ocurridas dentro de la transacción. Las tablas temporales locales (#) soportan el control transaccional, por lo que el UPDATE se revierte.

La segunda consulta mostrará Premium 11.99. Porque las variables de tabla (@) no son sensibles a las transacciones. Los cambios que se les aplican (como el INSERT dentro del TRAN) prevalecen incluso si se hace un ROLLBACK.

**Salida esperada:**

| plan_suscripcion | precio_mes |
| --- | --- |
| Familiar | 17.99 |
| Premium | 10.99 |

| plan_suscripcion | precio_nuevo |
| --- | --- |
| Premium | 11.99 |

![Transacción de precios y variable de cambios](img/ejercicio-09-transaccion-precios.png)

### Ejercicio 10

Varias consultas del equipo necesitan saber a qué **género principal** pertenece cada género (los géneros principales son los hijos directos de `Música`, y cada subgénero, a cualquier profundidad, cuenta para su género principal). Recorrer el árbol con una CTE recursiva en cada consulta es repetir código. Calcula el árbol una sola vez y guárdalo en `#arbol_generos`, con el identificador de cada género y el nombre de su género principal. Después, usando esa tabla, responde:

a) ¿Cuántas canciones del catálogo hay en cada género principal? Ordena de más a menos y por nombre en caso de empate.

b) ¿Cuántas reproducciones válidas (de todo el histórico) y cuántos minutos, con un decimal, tiene cada género principal? Ordena por reproducciones de mayor a menor.

**Salida esperada:** `(12 rows affected)` al crear la tabla.

a)

| genero_principal | canciones |
| --- | --- |
| Urbano | 7 |
| Electrónica | 3 |
| Rock | 3 |
| Pop | 2 |

b)

| genero_principal | reproducciones | minutos |
| --- | --- | --- |
| Urbano | 17 | 50.5 |
| Rock | 7 | 25.4 |
| Electrónica | 5 | 28.0 |
| Pop | 3 | 9.5 |

![Canciones por género principal](img/ejercicio-10-canciones-por-genero.png)
![Reproducciones por género principal](img/ejercicio-10-reproducciones-por-genero.png)

### Ejercicio 11

Los sellos han enviado el lote de novedades que se publican el viernes 25/09. Está en `dbo.stg_canciones_2509` y hay que prepararlo antes de cargarlo en `canciones`. Aterriza el lote en la tabla temporal `#novedades` sin duplicados exactos, comprueba que no queda ningún `cancion_id` repetido y descarta las canciones que ya existen en el catálogo. Muestra lo que queda, ordenado por identificador.

**Salida esperada:** `(6 rows affected)` al aterrizar, 0 filas en la comprobación de repetidos y `(1 row affected)` al descartar. Quedan:

| cancion_id | titulo | artista_id | duracion_seg |
| --- | --- | --- | --- |
| 116 | Órbita | 9 | 192 |
| 117 | Asfalto Mojado | 8 | 221 |
| 118 | Voltaje | 4 | 0 |
| 119 | Bruma | 15 | 240 |
| 120 | Cumbia Digital | 7 | 263 |

![Novedades sin duplicados](img/ejercicio-11-novedades.png)

### Ejercicio 12

Continúa con `#novedades`. El equipo de catálogo ha fijado dos reglas, que se aplican en este orden:

1. El artista debe existir en `artistas`. Motivo de rechazo: `Artista inexistente`.
2. La duración debe ser mayor que cero. Motivo de rechazo: `Duración no válida`.

Aparta en `#novedades_rechazadas` las canciones que incumplen cada regla, con su identificador, su título y el motivo, y quítalas de `#novedades`. Después carga las canciones limpias en `canciones` dentro de una transacción, comprueba cuántas canciones hay en el catálogo y deshaz la transacción para conservar el punto de partida.

**Salida esperada de los rechazos:**

| cancion_id | titulo | motivo |
| --- | --- | --- |
| 118 | Voltaje | Duración no válida |
| 119 | Bruma | Artista inexistente |

**Salida esperada de la carga:** `(3 rows affected)`. Dentro de la transacción, `canciones` tiene 18 filas. Después del `ROLLBACK`, vuelve a tener 15.

![Novedades rechazadas y carga revertida](img/ejercicio-12-novedades-rechazadas.png)

---
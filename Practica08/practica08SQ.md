#### Investiga los casos de uso habituales de las subconsultas en Ingeniería de Datos

1. Uber: Sesionización de eventos y análisis de embudos
En Uber, un caso de uso clásico para las subconsultas y funciones de ventana es la "sesionización", que consiste en tomar un flujo masivo de eventos desordenados (abrir la aplicación, solicitar viaje, asignación de conductor, finalización del viaje) y agruparlos en una sesión de viaje coherente. Por ejemplo, los ingenieros de datos construyen consultas donde una subconsulta interna ordena y empareja las marcas de tiempo de los usuarios, y la consulta externa aísla los viajes en los que la brecha temporal entre la solicitud del cliente y la aceptación del conductor superó los 90 segundos, agrupando luego esos problemas de latencia por ciudad y hora del día.   

2. Netflix: Identificación de usuarios VIP y métricas de contenido
Netflix utiliza subconsultas en sus flujos de datos para analizar métricas de visualización complejas cruzando el estado de facturación con el historial de streaming. Un patrón de uso habitual es utilizar subconsultas para pre-agregar miles de millones de registros de visualización y filtrar a los clientes con suscripciones activas que han consumido más de un número específico de episodios de una serie (por ejemplo, "Stranger Things") en los últimos 30 días. La subconsulta aísla y totaliza el tiempo de visualización por cuenta antes de hacer un JOIN con la dimensión de usuarios, lo que les permite identificar a sus usuarios más activos o "VIP" sin colapsar la memoria del clúster.

### Ejemplo 1. Subconsulta escalar en `WHERE`

> **Pregunta de negocio:** ¿Qué canciones del catálogo duran más que la media?
> 

**Paso 1.** Resolver la pregunta interna por separado:

```sql
SELECT AVG(duracion_seg) FROM dbo.canciones;
```

Devuelve **232**. 

Ojo: la media real es 232,2, pero `AVG` sobre una columna `int` devuelve un `int` y trunca los decimales.

**Paso 2.** Usar ese valor dentro de la consulta principal:

```sql
SELECT titulo, duracion_seg
FROM dbo.canciones
WHERE duracion_seg > (SELECT AVG(duracion_seg) FROM dbo.canciones)
ORDER BY duracion_seg DESC;
```

**Salida esperada:**

| titulo | duracion_seg |
| --- | --- |
| Fábrica 4AM | 412 |
| Marea Alta | 356 |
| Latido | 330 |
| Forja | 305 |
| Corriente Alterna | 234 |

![alt text](img/subconsulta_escalar_where_media_catalogo.png)

### Ejemplo 2. Subconsulta escalar en `SELECT`

> **Pregunta de negocio:** para las canciones de Luna Roja (artista 1), ¿Cuánto se desvía su duración de la media del catálogo?
> 

```sql
SELECT titulo,
       duracion_seg,
       (SELECT AVG(duracion_seg) FROM dbo.canciones) AS media_catalogo,
       duracion_seg - (SELECT AVG(duracion_seg) FROM dbo.canciones) AS diferencia
FROM dbo.canciones
WHERE artista_id = 1;
```

**Salida esperada:**

| titulo | duracion_seg | media_catalogo | diferencia |
| --- | --- | --- | --- |
| Verano en Bucle | 185 | 232 | -47 |
| Neón | 201 | 232 | -31 |

![alt text](img/subconsulta_escalar_select_diferencia_media.png)

> Para obtener la media con decimales basta con forzar un tipo decimal: `AVG(duracion_seg * 1.0)` devuelve **232.200000**. En ingeniería de datos este truncamiento silencioso es una fuente clásica de errores en informes.
> 

### Ejemplo 3. Subconsulta de lista con `IN` (y subconsultas anidadas)

**Pregunta de negocio:** Marketing quiere enviar una notificación a los usuarios que han escuchado alguna canción de **Nébula**.

**Paso 1.** La consulta más interna obtiene el `artista_id` de Nébula (5).
**Paso 2.** La siguiente obtiene las canciones de ese artista (108, 109, 114).
**Paso 3.** La siguiente obtiene los usuarios que han reproducido alguna de esas canciones.
**Paso 4.** La consulta externa muestra los datos de esos usuarios.

```sql
SELECT nombre_usuario, plan_suscripcion
FROM dbo.usuarios
WHERE usuario_id IN (
    SELECT usuario_id
    FROM dbo.reproducciones
    WHERE cancion_id IN (
        SELECT cancion_id
        FROM dbo.canciones
        WHERE artista_id = (SELECT artista_id FROM dbo.artistas WHERE nombre = N'Nébula')
    )
)
ORDER BY nombre_usuario;
```

**Salida esperada:**

| nombre_usuario | plan_suscripcion |
| --- | --- |
| alexbeats | Premium |
| lucia.m | Premium |
| sofi.trap | Familiar |

> `IN` elimina duplicados de forma natural: alexbeats ha escuchado varias veces a Nébula, pero aparece una sola vez. Con un `JOIN` habría que añadir `DISTINCT`.
> 

![alt text](img/subconsulta_in_lista_nebula_usuarios.png)

### Ejemplo 4. Tabla derivada en `FROM`

**Pregunta de negocio:** ¿qué usuarios han reproducido 5 o más canciones?

**Paso 1.** La tabla derivada `t` calcula cuántas canciones ha reproducido cada usuario.
**Paso 2.** La consulta externa trata `t` como una tabla más: la une con `usuarios` y filtra.

```sql
SELECT u.nombre_usuario, u.plan_suscripcion, t.num_reproducciones
FROM (
    SELECT usuario_id, COUNT(*) AS num_reproducciones
    FROM dbo.reproducciones
    WHERE tipo_contenido = N'Canción'
    GROUP BY usuario_id
) AS t
JOIN dbo.usuarios AS u ON u.usuario_id = t.usuario_id
WHERE t.num_reproducciones >= 5
ORDER BY t.num_reproducciones DESC, u.nombre_usuario;
```

**Salida esperada:**

| nombre_usuario | plan_suscripcion | num_reproducciones |
| --- | --- | --- |
| alexbeats | Premium | 6 |
| juanpi | Premium | 5 |
| sofi.trap | Familiar | 5 |

![alt text](img/tabla_derivada_reproducciones_usuario.png)

### Ejemplo 5. Subconsulta correlacionada

**Pregunta de negocio:** Para cada usuario, ¿cuál fue su última reproducción?

**Paso 1.** Para cada fila `r` de la consulta externa, la subconsulta busca la fecha máxima **de ese mismo usuario** (`r2.usuario_id = r.usuario_id`).
**Paso 2.** Solo se quedan las filas cuya fecha coincide con esa fecha máxima.

```sql
SELECT u.nombre_usuario, r.fecha_hora, c.titulo
FROM dbo.reproducciones AS r
JOIN dbo.usuarios AS u ON u.usuario_id = r.usuario_id
LEFT JOIN dbo.canciones AS c ON c.cancion_id = r.cancion_id
WHERE r.fecha_hora = (
    SELECT MAX(r2.fecha_hora)
    FROM dbo.reproducciones AS r2
    WHERE r2.usuario_id = r.usuario_id
)
ORDER BY r.fecha_hora;
```

**Salida esperada:**

| nombre_usuario | fecha_hora | titulo |
| --- | --- | --- |
| sofi.trap | 2026-09-18 20:03:00 | Perreo Lunar |
| dani_dj | 2026-09-19 02:15:00 | Fábrica 4AM |
| lucia.m | 2026-09-19 11:00:00 | Diamantes Rotos |
| nachox | 2026-09-19 13:40:00 | Perreo Lunar |
| alexbeats | 2026-09-20 09:05:00 | Perreo Lunar |
| juanpi | 2026-09-20 10:30:00 | Rimas de Barrio |
| marta_rock | 2026-09-20 18:01:00 | Corriente Alterna |

> `vale_indie` no aparece porque no tiene reproducciones. Conceptualmente, la subconsulta se evalúa una vez por cada fila externa; el optimizador suele reescribirla de forma eficiente, pero en tablas grandes conviene revisar el plan de ejecución (lo veremos en la Sesión 13).
> 

![alt text](img/subconsulta_correlacionada_ultima_reproduccion.png)

### Ejemplo 6. `EXISTS`

**Pregunta de negocio:** ¿qué artistas han publicado al menos una canción en 2026?

```sql
SELECT a.nombre, a.pais
FROM dbo.artistas AS a
WHERE EXISTS (
    SELECT 1
    FROM dbo.canciones AS c
    WHERE c.artista_id = a.artista_id
      AND c.fecha_lanzamiento >= '2026-01-01'
)
ORDER BY a.nombre;
```

**Salida esperada:**

| nombre | pais |
| --- | --- |
| DJ Coral | CO |
| Los Voltios | AR |
| Luna Roja | ES |
| MC Brisa | PR |
| Nébula | MX |

> `EXISTS` se detiene en cuanto encuentra la primera fila que cumple la condición. No le importa cuántas canciones haya: solo si hay alguna.
> 

![alt text](img/exists_artistas_canciones_2026.png)

### Ejemplo 7. La trampa de `NOT IN` con valores `NULL`

**Pregunta de negocio:** ¿Qué canciones del catálogo no se han reproducido nunca?

**Paso 1.** El primer intento con `NOT IN`:

```sql
SELECT cancion_id, titulo
FROM dbo.canciones
WHERE cancion_id NOT IN (SELECT cancion_id FROM dbo.reproducciones);
```

**Salida:** 0 filas. Sin error y sin aviso.

![alt text](img/not_in_nulos_salida_vacia.png)

**Paso 2.** Entender por qué. La subconsulta devuelve también los `NULL` de los anuncios. `NOT IN (101, 103, NULL, ...)` equivale a `cancion_id <> 101 AND cancion_id <> 103 AND cancion_id <> NULL ...`, y cualquier comparación con `NULL` da `UNKNOWN`. Como la condición completa nunca llega a ser `TRUE`, no se devuelve ninguna fila.

**Paso 3.** La versión correcta con `NOT EXISTS`, que no se ve afectada por los `NULL`:

```sql
SELECT c.cancion_id, c.titulo
FROM dbo.canciones AS c
WHERE NOT EXISTS (
    SELECT 1
    FROM dbo.reproducciones AS r
    WHERE r.cancion_id = c.cancion_id
);
```

**Salida esperada:**

| cancion_id | titulo |
| --- | --- |
| 114 | Sin Cobertura |
| 115 | Latido |

> **Regla práctica:** para “lo que no está en”, usa `NOT EXISTS`. Si usas `NOT IN`, filtra los nulos dentro de la subconsulta (`WHERE cancion_id IS NOT NULL`). Este fallo es especialmente peligroso en pipelines porque no rompe nada: simplemente deja de cargar datos.
> 

![alt text](img/not_exists_canciones_no_reproducidas.png)

### Ejemplo 8. `NOT EXISTS` como anti-join para la carga incremental

**Contexto de ingeniería de datos:** el lote del 21/09 está en `stg_reproducciones`. La app reenvía a veces filas que ya se cargaron (las 32 y 33). Hay que cargar solo las nuevas y que la carga pueda repetirse sin duplicar.

**Paso 1.** Identificar las filas del staging que aún no están en destino:

```sql
SELECT s.reproduccion_id, s.usuario_id, s.cancion_id, s.fecha_hora
FROM dbo.stg_reproducciones AS s
WHERE NOT EXISTS (
    SELECT 1
    FROM dbo.reproducciones AS r
    WHERE r.reproduccion_id = s.reproduccion_id
)
ORDER BY s.reproduccion_id;
```

**Salida esperada:**

| reproduccion_id | usuario_id | cancion_id | fecha_hora |
| --- | --- | --- | --- |
| 34 | 6 | 113 | 2026-09-21 08:00:00 |
| 35 | 4 | 114 | 2026-09-21 18:30:00 |
| 36 | 3 | 110 | 2026-09-21 21:00:00 |
| 37 | 5 | NULL | 2026-09-21 22:00:00 |
| 38 | 5 | 104 | 2026-09-21 22:01:00 |

![alt text](img/carga_incremental_nuevas_reproducciones_consulta.png)

**Paso 2.** Convertir esa consulta en la carga:

```sql
INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido)
SELECT s.reproduccion_id, s.usuario_id, s.cancion_id, s.fecha_hora,
       s.segundos_escuchados, s.dispositivo, s.tipo_contenido
FROM dbo.stg_reproducciones AS s
WHERE NOT EXISTS (
    SELECT 1
    FROM dbo.reproducciones AS r
    WHERE r.reproduccion_id = s.reproduccion_id
);
```

**Salida esperada (pestaña Messages de SSMS):** `(5 rows affected)`. La tabla `reproducciones` pasa de 33 a 38 filas.

![alt text](img/carga_incremental_resultado_inicial.png)

**Paso 3.** Ejecutar la misma carga una segunda vez: `(0 rows affected)`. La carga es **idempotente**: repetirla no duplica datos. Este patrón es la base de la carga incremental que automatizaremos en las próximas sesiones.

![alt text](img/carga_incremental_resultado_idempotente.png)

> **A partir de aquí, todos los ejemplos y ejercicios asumen que esta carga ya se ha realizado** (38 reproducciones).
>

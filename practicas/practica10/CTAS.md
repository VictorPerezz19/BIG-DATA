# Parte 02 · Ejercicios de refuerzo

> Todos los ejercicios se resuelven sobre `SonoraDB` con el punto de partida de la clase (43 reproducciones y 10 usuarios). Recuerda: una reproducción es **válida** si es de tipo `Canción` y tiene al menos 30 segundos escuchados. Todos los scripts deben poder ejecutarse varias veces sin error.
> 

### Ejercicio 1

El equipo de catálogo va a corregir a mano varios nombres de artistas. Antes de que empiece, crea una copia completa de `artistas` en la tabla `artistas_copia` y comprueba cuántas filas tiene.

**Salida esperada:** `(9 rows affected)` al crear la tabla, y la comprobación devuelve:

![Copia de artistas y recuento de filas](img/ejercicio-01-copia-artistas.png)

### Ejercicio 2

Laura Gil quiere una tabla solo con los usuarios de los mercados de Latinoamérica (México `MX`, Argentina `AR`, Colombia `CO` y Puerto Rico `PR`) para su equipo. Crea la tabla `usuarios_latam` con el identificador, el nombre de usuario, el país y el plan. No incluyas el email ni la fecha de alta. Consulta el resultado ordenado por país y nombre de usuario.

**Salida esperada:**

| usuario_id | nombre_usuario | pais | plan_suscripcion |
| --- | --- | --- | --- |
| 4 | sofi.trap | AR | Familiar |
| 8 | vale_indie | AR | Premium |
| 5 | dani_dj | CO | Free |
| 3 | juanpi | MX | Premium |
| 7 | nachox | MX | Free |
| 10 | kiara_perreo | PR | Premium |

![Tabla de usuarios de Latinoamérica](img/ejercicio-02-usuarios-latam.png)

### Ejercicio 3

Mañana llega un lote de altas de usuarios. Crea la tabla `stg_usuarios_2309`, vacía y con las mismas columnas que `usuarios`. Después comprueba que no tiene filas y lista los nombres de sus columnas con `INFORMATION_SCHEMA.COLUMNS`.

Responde además, sin ejecutar nada: ¿podrías insertar dos veces una fila con `usuario_id = 1` en `stg_usuarios_2309`? ¿Y una fila con el `email` a `NULL`?

**Salida esperada:** `(0 rows affected)` al crear la tabla, `filas` vale 0 y las columnas son:

---

usuario_id

---

nombre_usuario

---

email

---

pais

---

plan_suscripcion

---

fecha_alta

---

![Tabla de staging y columnas de usuarios](img/ejercicio-03-stg-usuarios-columnas.png)

### Ejercicio 4

El equipo comercial quiere analizar por separado los anuncios emitidos. Crea la tabla `anuncios_emitidos` con el identificador de la reproducción, el usuario, la fecha y hora y el dispositivo de cada reproducción de tipo `Anuncio`. Escribe el script de forma que pueda ejecutarse dos veces seguidas sin error y compruébalo. Consulta el resultado ordenado por identificador.

**Salida esperada:**

| reproduccion_id | usuario_id | fecha_hora | dispositivo |
| --- | --- | --- | --- |
| 5 | 2 | 2026-09-14 10:06:00 | Web |
| 12 | 5 | 2026-09-15 21:00:00 | Móvil |
| 19 | 7 | 2026-09-16 16:24:00 | Móvil |
| 32 | 2 | 2026-09-20 18:00:00 | Web |
| 37 | 5 | 2026-09-21 22:00:00 | Móvil |
| 41 | 9 | 2026-09-22 09:10:00 | Web |

![Tabla de anuncios emitidos](img/ejercicio-04-anuncios-emitidos.png)

### Ejercicio 5

Marketing quiere saber de qué países son los artistas que escucha cada mercado. Un compañero ha escrito este CTAS para cruzar el país del usuario con el país del artista en las reproducciones válidas, pero no funciona:

```sql
SELECT u.pais, a.pais, COUNT(*)
INTO dbo.cruce_paises
FROM dbo.reproducciones AS r
JOIN dbo.usuarios  AS u ON u.usuario_id = r.usuario_id
JOIN dbo.canciones AS c ON c.cancion_id = r.cancion_id
JOIN dbo.artistas  AS a ON a.artista_id = c.artista_id
WHERE r.tipo_contenido = N'Canción'
  AND r.segundos_escuchados >= 30
GROUP BY u.pais, a.pais;
```

Explica los dos problemas que tiene y corrígelo. La tabla debe tener las columnas `pais_usuario`, `pais_artista` y `reproducciones`. Muestra las 5 combinaciones con más reproducciones, desempatando por país del usuario y país del artista.

**Salida esperada:** la tabla tiene 16 filas y las 5 primeras son:

| pais_usuario | pais_artista | reproducciones |
| --- | --- | --- |
| ES | PR | 5 |
| ES | ES | 4 |
| AR | PR | 3 |
| ES | AR | 3 |
| MX | ES | 3 |

![Cruce de países de usuarios y artistas](img/ejercicio-05-cruce-paises.png)

### Ejercicio 6

El equipo editorial quiere una ficha de cada canción para preparar playlists por duración. Crea la tabla `canciones_ficha` con:

- `cancion_id` y `titulo`, tal cual.
- `duracion_min`: la duración en minutos con un decimal, de tipo `decimal(4,1)`.
- `categoria`: `Larga` si dura 300 segundos o más, `Media` si dura entre 180 y 299, y `Corta` en el resto de casos. Tipo `nvarchar(10)`.

Comprueba los tipos creados con `INFORMATION_SCHEMA.COLUMNS` y cuenta las canciones de cada categoría.

**Salida esperada de los tipos:**

| COLUMN_NAME | DATA_TYPE | CHARACTER_MAXIMUM_LENGTH | NUMERIC_PRECISION | NUMERIC_SCALE |
| --- | --- | --- | --- | --- |
| cancion_id | int | NULL | 10 | 0 |
| titulo | nvarchar | 150 | NULL | NULL |
| duracion_min | decimal | NULL | 4 | 1 |
| categoria | nvarchar | 10 | NULL | NULL |

**Salida esperada del recuento:**

| categoria | canciones |
| --- | --- |
| Corta | 4 |
| Larga | 4 |
| Media | 7 |

![Ficha de canciones y categorías por duración](img/ejercicio-06-ficha-canciones-categorias.png)

### Ejercicio 7

Carmen Lozano va a revisar los lanzamientos recientes antes de proponerlos para portada. Crea la tabla `seguimiento_lanzamientos` con las canciones lanzadas desde el 01/08/2026 (identificador, título y fecha de lanzamiento) y tres columnas de seguimiento:

- `estado`: empieza con el valor `Sin revisar`. Debe admitir textos de hasta 30 caracteres.
- `revisado_por`: empieza vacía. Guardará nombres de hasta 100 caracteres.
- `fecha_revision`: empieza vacía. Guardará fechas.

Después registra la primera revisión: Galaxia Dembow pasa a estado `Revisado: apta para portada`, revisada por Carmen Lozano el 23/09/2026. Consulta la tabla ordenada por fecha de lanzamiento.

**Salida esperada:** `(3 rows affected)` al crear la tabla, `(1 row affected)` en la actualización y:

| cancion_id | titulo | fecha_lanzamiento | estado | revisado_por | fecha_revision |
| --- | --- | --- | --- | --- | --- |
| 108 | Humo Violeta | 2026-08-22 | Sin revisar | NULL | NULL |
| 113 | Galaxia Dembow | 2026-09-04 | Revisado: apta para portada | Carmen Lozano | 2026-09-23 |
| 114 | Sin Cobertura | 2026-09-18 | Sin revisar | NULL | NULL |

![Seguimiento de lanzamientos](img/ejercicio-07-seguimiento-lanzamientos.png)

### Ejercicio 8

Una distribuidora digital necesita el catálogo de Sonora en una sola tabla, sin identificadores internos de artista ni de género. Crea la tabla `catalogo_completo` con una fila por canción y las columnas `cancion_id`, `titulo`, `artista`, `pais_artista`, `genero` y `genero_padre` (el nombre del género del que cuelga el género de la canción). Después, usando solo la tabla nueva, cuenta las canciones por `genero_padre`, de mayor a menor y, en caso de empate, por nombre.

**Salida esperada:** `(15 rows affected)` al crear la tabla y:

| genero_padre | canciones |
| --- | --- |
| Urbano | 6 |
| Electrónica | 3 |
| Rock | 3 |
| Música | 2 |
| Reguetón | 1 |

![Catálogo completo y canciones por género padre](img/ejercicio-08-catalogo-completo.png)

### Ejercicio 9

El equipo de producto quiere una tabla con la actividad de cada usuario para segmentar mensajes dentro de la app. Crea la tabla `actividad_usuarios` con una fila por usuario (deben aparecer los 10) y las columnas `usuario_id`, `nombre_usuario`, `plan_suscripcion`, `validas` (reproducciones válidas), `saltos` (canciones con menos de 30 segundos escuchados) y `anuncios`. Calcula los tres recuentos en una CTE y crea la tabla a partir de ella. Consulta el resultado ordenado por identificador.

**Salida esperada:**

| usuario_id | nombre_usuario | plan_suscripcion | validas | saltos | anuncios |
| --- | --- | --- | --- | --- | --- |
| 1 | alexbeats | Premium | 6 | 1 | 0 |
| 2 | marta_rock | Free | 4 | 0 | 2 |
| 3 | juanpi | Premium | 6 | 0 | 0 |
| 4 | sofi.trap | Familiar | 4 | 2 | 0 |
| 5 | dani_dj | Free | 3 | 0 | 2 |
| 6 | lucia.m | Premium | 4 | 1 | 0 |
| 7 | nachox | Free | 3 | 0 | 1 |
| 8 | vale_indie | Premium | 0 | 1 | 0 |
| 9 | pau.synth | Free | 1 | 0 | 1 |
| 10 | kiara_perreo | Premium | 1 | 0 | 0 |

![Actividad de usuarios](img/ejercicio-09-actividad-usuarios.png)

### Ejercicio 10

Recursos Humanos consulta el organigrama a menudo y no quiere depender de una consulta recursiva. Con una CTE recursiva sobre `empleados`, crea la tabla `organigrama_plano` con `empleado_id`, `nombre`, `puesto`, `nivel` (el CEO es nivel 0) y `ruta` (con el formato `Irene Salas > Tomás Vidal > ...`). Después, usando solo la tabla nueva y sin recursión:

![Consultas del organigrama plano](img/ejercicio-10-organigrama-consultas.png)

a) Cuenta los empleados de cada nivel.
b) Lista, con `LIKE` sobre la ruta, a Raúl Benet y a todas las personas que dependen de él, ordenadas por nivel y nombre.

**Salida esperada:** `(10 rows affected)` al crear la tabla.

a)

| nivel | empleados |
| --- | --- |
| 0 | 1 |
| 1 | 2 |
| 2 | 3 |
| 3 | 4 |

b)

| nombre | puesto | nivel |
| --- | --- | --- |
| Raúl Benet | Head of Data | 2 |
| Carmen Lozano | Data Analyst | 3 |
| Elena Ruiz | Data Engineer | 3 |
| Pablo Ortega | Data Engineer | 3 |

![Equipo de Raúl Benet](img/ejercicio-10-equipo-raul-benet.png)

### Ejercicio 11

Dirección quiere ver en qué países tiene Sonora presencia, ya sea por usuarios o por artistas. Crea la tabla `personas_por_pais` uniendo con `UNION ALL` los usuarios y los artistas, con tres columnas: `pais`, `tipo` (`Usuario` o `Artista`, de tipo `nvarchar(10)`) y `nombre`. Después, usando solo la tabla nueva, obtén por cada país cuántos usuarios y cuántos artistas hay, ordenando por número de usuarios de mayor a menor y por país.

**Salida esperada:** `(19 rows affected)` al crear la tabla y:

| pais | usuarios | artistas |
| --- | --- | --- |
| ES | 4 | 4 |
| AR | 2 | 1 |
| MX | 2 | 1 |
| CO | 1 | 1 |
| PR | 1 | 1 |
| DE | 0 | 1 |

![Personas agrupadas por país](img/ejercicio-11-personas-por-pais.png)

### Ejercicio 12

Finanzas cierra hoy el recuento de usuarios por plan y necesita que esa cifra no cambie aunque después haya altas o cambios de plan.

a) Crea la tabla `foto_usuarios_plan` con el plan y el número de usuarios de cada uno.
b) Dentro de una transacción que termine en `ROLLBACK`, pasa a nachox al plan Premium y, antes de deshacer, escribe una consulta que compare la foto con el recuento actual y muestre solo los planes cuya cifra ha cambiado.

**Salida esperada de a):**

| plan_suscripcion | usuarios |
| --- | --- |
| Premium | 5 |
| Free | 4 |
| Familiar | 1 |

**Salida esperada de b):**

| plan_suscripcion | usuarios_foto | usuarios_ahora |
| --- | --- | --- |
| Free | 4 | 3 |
| Premium | 5 | 6 |

![Comparación de la foto de usuarios por plan](img/ejercicio-12-comparacion-foto-plan.png)

### Ejercicio 13

La app va a mostrar también un ranking de artistas, en la tabla `ranking_artistas`, que se recalculará entero en cada carga. Escribe un script re-ejecutable que:

1. Construya `ranking_artistas_nueva` con `artista_id`, `artista`, `reproducciones_validas` y `oyentes` (usuarios distintos con alguna reproducción válida del artista).
2. Valide que la tabla nueva tiene filas y que no hay ningún `artista_id` repetido.
3. Sustituya `ranking_artistas` por la tabla nueva dentro de una transacción y le añada la clave primaria `PK_ranking_artistas`.

Ejecuta el script completo dos veces y consulta el ranking ordenado por reproducciones de mayor a menor y por nombre de artista.

**Salida esperada de la validación:**

| filas | ids_repetidos |
| --- | --- |
| 8 | 0 |

**Salida esperada del ranking:**

| artista | reproducciones_validas | oyentes |
| --- | --- | --- |
| MC Brisa | 12 | 6 |
| Los Voltios | 5 | 2 |
| DJ Coral | 3 | 3 |
| Luna Roja | 3 | 2 |
| Nébula | 3 | 3 |
| Hierro Fundido | 2 | 2 |
| Kaiser Beats | 2 | 2 |
| Verso Libre | 2 | 2 |

![Validación del ranking de artistas](img/ejercicio-13-validacion-ranking.png)
![Ranking de artistas](img/ejercicio-13-ranking-artistas.png)
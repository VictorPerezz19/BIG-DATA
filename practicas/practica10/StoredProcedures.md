# Parte 02 Â· Ejercicios de refuerzo

> **Antes de empezar, ejecuta otra vez el script del punto de partida.** Devuelve `reproducciones` a 43 filas, `usuarios` a 10 y deja en el buzÃ³n el lote del 23/09. Los procedimientos y las tablas creados en la teorÃ­a se conservan.
> 

> Recuerda: una reproducciÃ³n es **vÃ¡lida** si es de tipo `CanciÃ³n` y tiene al menos 30 segundos escuchados, y la semana de anÃ¡lisis va del 16/09/2026 al 22/09/2026. Todos los procedimientos se crean en `dbo`, con el prefijo `usp_`, con `CREATE OR ALTER` y con `SET NOCOUNT ON`.
> 

### Ejercicio 1

Finanzas pregunta cada pocos dÃ­as cuÃ¡ntos usuarios hay en cada plan. Crea el procedimiento `dbo.usp_usuarios_por_plan`, sin parÃ¡metros, que devuelva el plan y el nÃºmero de usuarios, ordenado de mÃ¡s a menos. EjecÃºtalo.

**Salida esperada:**

| plan_suscripcion | usuarios |
| --- | --- |
| Premium | 5 |
| Free | 4 |
| Familiar | 1 |

![Usuarios por plan de suscripción](img/ejercicio-01-usuarios-por-plan.png)

### Ejercicio 2

El equipo de relaciÃ³n con sellos consulta a menudo el catÃ¡logo de un artista concreto. Crea `dbo.usp_canciones_de_artista`, que reciba el nombre del artista y devuelva el tÃ­tulo, la duraciÃ³n en segundos y la fecha de lanzamiento de sus canciones, ordenadas por fecha de lanzamiento. EjecÃºtalo para `MC Brisa`.

DespuÃ©s ejecÃºtalo para `Los Planetas`, que no estÃ¡ en el catÃ¡logo. Â¿QuÃ© devuelve? Â¿Es fÃ¡cil distinguir, desde fuera, entre "el artista no existe" y "el artista existe y no tiene canciones"?

**Salida esperada para MC Brisa:**

| titulo | duracion_seg | fecha_lanzamiento |
| --- | --- | --- |
| Calle 23 | 190 | 2026-03-15 |
| Perreo Lunar | 176 | 2026-07-01 |
| Galaxia Dembow | 158 | 2026-09-04 |

![Canciones de MC Brisa](img/ejercicio-02-canciones-de-mc-brisa.png)

### Ejercicio 3

Sin ejecutarlas, indica quÃ© ocurre con cada una de estas cinco llamadas al procedimiento `dbo.usp_top_canciones` tal como quedÃ³ en el Ejemplo 4 (parÃ¡metros `@desde`, `@hasta`, `@top = 3` y `@plan = NULL`, en ese orden). DespuÃ©s ejecÃºtalas de una en una para comprobarlo.

```sql
-- a)
EXEC dbo.usp_top_canciones '2026-09-16';

-- b)
EXEC dbo.usp_top_canciones @plan = N'Familiar', @hasta = '2026-09-23', @desde = '2026-09-16';

-- c)
EXEC dbo.usp_top_canciones '2026-09-16', '2026-09-23', N'Free';

-- d)
EXEC dbo.usp_top_canciones @desde = '2026-09-16', '2026-09-23';

-- e)
EXEC dbo.usp_top_canciones '2026-09-23', '2026-09-16';
```

a) Genera un error porque falta el parÃ¡metro obligatorio @hasta.

![Error por falta del parámetro hasta](img/ejercicio-03-error-parametro-hasta.png)

b) Se ejecuta correctamente y devuelve 2 filas. El orden de los parÃ¡metros no importa si se pasan por nombre.

![Ejecución con parámetros nombrados](img/ejercicio-03-parametros-nombrados-correctos.png)

c) Genera un error de conversiÃ³n de tipos porque se estÃ¡ pasando el texto 'Free' al parÃ¡metro @top que espera un INT.

![Error de conversión del parámetro top](img/ejercicio-03-error-conversion-parametro-top.png)

d) Genera un error de sintaxis porque no se pueden mezclar parÃ¡metros por posiciÃ³n despuÃ©s de haber utilizado parÃ¡metros por nombre.

![Error al mezclar parámetros nombrados y posicionales](img/ejercicio-03-error-mezcla-parametros.png)

e) Se ejecuta sin errores pero devuelve 0 filas, ya que la fecha @desde es posterior a @hasta y ninguna fila cumplirÃ¡ la condiciÃ³n >= desde AND < hasta.

![Consulta con periodo invertido sin resultados](img/ejercicio-03-periodo-invertido-sin-resultados.png)

**Salida esperada:** tres de las cinco llamadas dan error, cada una con un `Msg` distinto. Una devuelve dos filas. Otra no da error y devuelve cero filas.

### Ejercicio 4

Marketing prepara campaÃ±as de bienvenida. Crea `dbo.usp_altas_desde`, con un parÃ¡metro obligatorio `@desde` (fecha) y un parÃ¡metro opcional `@pais` que, si no se indica, no filtra. Devuelve el nombre de usuario, el paÃ­s, el plan y la fecha de alta de los usuarios dados de alta desde esa fecha, ordenados por fecha de alta y nombre de usuario.

EjecÃºtalo para las altas desde el 01/01/2026, primero sin paÃ­s y despuÃ©s solo para EspaÃ±a.

![Altas de usuarios desde una fecha](img/ejercicio-04-altas-desde-fecha.png)

**Salida esperada sin paÃ­s:**

| nombre_usuario | pais | plan_suscripcion | fecha_alta |
| --- | --- | --- | --- |
| sofi.trap | AR | Familiar | 2026-02-14 |
| vale_indie | AR | Premium | 2026-05-05 |
| dani_dj | CO | Free | 2026-08-30 |
| lucia.m | ES | Premium | 2026-09-01 |
| kiara_perreo | PR | Premium | 2026-09-21 |
| pau.synth | ES | Free | 2026-09-21 |

**Salida esperada para EspaÃ±a:**

| nombre_usuario | pais | plan_suscripcion | fecha_alta |
| --- | --- | --- | --- |
| lucia.m | ES | Premium | 2026-09-01 |
| pau.synth | ES | Free | 2026-09-21 |

### Ejercicio 5

El equipo de atenciÃ³n al cliente necesita, dentro de sus propios scripts, las cifras de actividad de un usuario. Crea `dbo.usp_actividad_usuario`, que reciba el nombre de usuario y devuelva, en dos parÃ¡metros de salida, sus reproducciones vÃ¡lidas de todo el histÃ³rico y sus minutos con un decimal. El procedimiento no debe devolver ninguna tabla.

LlÃ¡malo para `alexbeats` y muestra las dos variables. DespuÃ©s llÃ¡malo para `vale_indie` y para un usuario que no existe, `fantasma`. Â¿Se puede distinguir un caso del otro?

![Actividad del usuario alexbeats](img/ejercicio-05-actividad-alexbeats.png)

**Salida esperada para alexbeats:**

| reproducciones | minutos |
| --- | --- |
| 6 | 17.3 |

**Salida esperada para vale_indie y para fantasma:**

| reproducciones | minutos |
| --- | --- |
| 0 | 0.0 |

### Ejercicio 6

Marketing quiere saber en quÃ© segmento cae un usuario en un periodo. Crea `dbo.usp_segmento_usuario`, con los parÃ¡metros `@nombre_usuario`, `@desde` y `@hasta`, que haga lo siguiente:

- Si el usuario no existe, escribe en Messages `Usuario no encontrado:`  seguido del nombre, y termina con cÃ³digo de retorno 1.
- Si existe, calcula sus minutos vÃ¡lidos del periodo (con un decimal) y le asigna un segmento: `Intensivo` si son 10 o mÃ¡s, `Habitual` si son 6 o mÃ¡s, `Ocasional` si son mÃ¡s de 0 y `Sin actividad` si son 0.
- Devuelve una fila con el nombre, los minutos y el segmento, y termina con cÃ³digo de retorno 0.

PruÃ©balo con la semana de anÃ¡lisis para `lucia.m`, `marta_rock`, `sofi.trap`, `vale_indie` y `fantasma`, recogiendo el cÃ³digo de retorno.

> DespuÃ©s de un `ELSE` se puede escribir otro `IF`. AsÃ­ se encadenan mÃ¡s de dos casos.
> 

![Segmento del usuario lucia.m](img/ejercicio-06-segmento-lucia-m.png)
![Segmento del usuario marta_rock](img/ejercicio-06-segmento-marta-rock.png)
![Segmento del usuario sofi.trap](img/ejercicio-06-segmento-sofi-trap.png)

**Salida esperada:**

| nombre_usuario | minutos | segmento |
| --- | --- | --- |
| lucia.m | 12.1 | Intensivo |

| nombre_usuario | minutos | segmento |
| --- | --- | --- |
| marta_rock | 7.2 | Habitual |

| nombre_usuario | minutos | segmento |
| --- | --- | --- |
| sofi.trap | 5.6 | Ocasional |

| nombre_usuario | minutos | segmento |
| --- | --- | --- |
| vale_indie | 0.0 | Sin actividad |

Para `fantasma`, ningÃºn resultado, el mensaje `Usuario no encontrado: fantasma` y cÃ³digo de retorno 1.

### Ejercicio 7

Producto quiere una tabla con las cifras de cada dÃ­a de un periodo, **incluidos los dÃ­as sin actividad**. Ya existe un procedimiento que calcula las cifras de un periodo cualquiera: `dbo.usp_cifras_periodo`, del Ejemplo 5.

Crea `dbo.usp_cifras_por_dia`, con los parÃ¡metros `@desde` y `@hasta`, que recorra el periodo dÃ­a a dÃ­a con un `WHILE`. En cada vuelta debe llamar a `dbo.usp_cifras_periodo` para ese dÃ­a, recoger sus dos parÃ¡metros de salida y guardarlos en una variable de tabla. Al terminar, devuelve la variable de tabla ordenada por dÃ­a.

EjecÃºtalo del 20/09/2026 al 25/09/2026 (este Ãºltimo, sin incluir).

![Consulta de cifras por día](img/ejercicio-07-cifras-por-dia-consulta.png)
![Resultados de cifras por día](img/ejercicio-07-cifras-por-dia-resultados.png)

**Salida esperada:**

| dia | reproducciones | minutos |
| --- | --- | --- |
| 2026-09-20 | 3 | 10.4 |
| 2026-09-21 | 3 | 10.9 |
| 2026-09-22 | 2 | 8.9 |
| 2026-09-23 | 0 | 0.0 |
| 2026-09-24 | 0 | 0.0 |

### Ejercicio 8

Sin ejecutarlo, indica quÃ© filas devuelve el `SELECT` final de este script. DespuÃ©s ejecÃºtalo para comprobarlo.

Paso 1 (inicio)

Paso 4 (en el CATCH)

Paso 6 (Â¿y esta?)

Paso 7 (fin del script)

Devuelve estas cuatro filas porque el fallo de inserciÃ³n de NULL genera el error 515 (no 2627). Al no haber BEGIN...END agrupando el bloque debajo del IF ERROR_NUMBER() = 2627, la lÃ­nea condicional es exclusivamente la del paso 5. El paso 6 se ejecuta siempre que se entre al CATCH.

```sql
DROP TABLE IF EXISTS #pasos;

CREATE TABLE #pasos (
    paso   int           NOT NULL PRIMARY KEY,
    texto  nvarchar(30)  NOT NULL
);

BEGIN TRY
    INSERT INTO #pasos (paso, texto) VALUES (1, N'inicio');
    INSERT INTO #pasos (paso, texto) VALUES (2, NULL);
    INSERT INTO #pasos (paso, texto) VALUES (3, N'despuÃ©s del fallo');
END TRY
BEGIN CATCH
    INSERT INTO #pasos (paso, texto) VALUES (4, N'en el CATCH');

    IF ERROR_NUMBER() = 2627
        INSERT INTO #pasos (paso, texto) VALUES (5, N'clave duplicada');
        INSERT INTO #pasos (paso, texto) VALUES (6, N'Â¿y esta?');
END CATCH;

INSERT INTO #pasos (paso, texto) VALUES (7, N'fin del script');

SELECT paso, texto FROM #pasos ORDER BY paso;
```

Responde ademÃ¡s: Â¿quÃ© cambia si se aÃ±ade una lÃ­nea con `THROW;` justo antes de `END CATCH;`?

Si se aÃ±ade THROW;, se relanza el error original hacia el llamador. La ejecuciÃ³n se interrumpe inmediatamente en ese punto. El paso 6 sÃ­ se insertarÃ­a (porque va antes del THROW), pero el paso 7 no se ejecutarÃ­a, y el SELECT final tampoco llegarÃ­a a ejecutarse dentro de este mismo script, abortando el lote.

![Manejo de errores con CATCH sin THROW](img/ejercicio-08-catch-sin-throw.png)

**Salida esperada:** el `SELECT` devuelve cuatro filas.

### Ejercicio 9

El equipo de catÃ¡logo da de alta artistas nuevos varias veces por semana y a veces se equivoca con el gÃ©nero. Crea `dbo.usp_alta_artista`, con los parÃ¡metros de entrada `@nombre`, `@pais` y `@genero` (el **nombre** del gÃ©nero, no su identificador) y un parÃ¡metro de salida `@artista_id`. El procedimiento debe:

- Lanzar el error 50010 (`El gÃ©nero indicado no existe.`) si el gÃ©nero no estÃ¡ en `generos`.
- Lanzar el error 50011 (`Ya existe un artista con ese nombre.`) si el nombre ya estÃ¡ en `artistas`.
- Calcular el identificador nuevo como el mayor `artista_id` existente mÃ¡s 1, insertar el artista y devolver el identificador.

PruÃ©balo con estas tres llamadas, en este orden: `Aurora Boreal` (`ES`) con el gÃ©nero `Synthwave`; `Aurora Boreal` (`ES`) con el gÃ©nero `House`; y otra vez la segunda llamada. Al terminar, borra el artista creado para conservar el punto de partida.

![Alta de artista con validación de género y nombre](img/ejercicio-09-alta-artista-errores.png)

**Salida esperada:** la primera llamada da el error **Msg 50010**. La segunda devuelve el identificador **10** y el artista queda asÃ­:

| artista_id | nombre | pais | genero_id |
| --- | --- | --- | --- |
| 10 | Aurora Boreal | ES | 11 |

La tercera da el error **Msg 50011**.

### Ejercicio 10

Cuando un usuario se da de baja, Sonora debe borrar sus reproducciones, dejar constancia de la baja y borrar al usuario. Las tres cosas, o ninguna. Hugo MarÃ­n ha escrito esta versiÃ³n. Ejecuta el script completo:

```sql
DROP TABLE IF EXISTS dbo.bajas_usuarios;

CREATE TABLE dbo.bajas_usuarios (
    usuario_id      int           NOT NULL PRIMARY KEY,
    nombre_usuario  nvarchar(50)  NOT NULL,
    motivo          nvarchar(30)  NOT NULL,
    fecha_baja      datetime2(0)  NOT NULL DEFAULT SYSDATETIME(),
    CONSTRAINT CK_bajas_usuarios_motivo
        CHECK (motivo IN (N'Solicitud del usuario', N'Impago', N'Fraude'))
);
GO

CREATE OR ALTER PROCEDURE dbo.usp_baja_usuario
    @nombre_usuario  nvarchar(50),
    @motivo          nvarchar(30)
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @usuario_id int;

    SET @usuario_id = (SELECT usuario_id FROM dbo.usuarios WHERE nombre_usuario = @nombre_usuario);

    BEGIN TRAN;

        DELETE FROM dbo.reproducciones
        WHERE usuario_id = @usuario_id;

        INSERT INTO dbo.bajas_usuarios (usuario_id, nombre_usuario, motivo)
        VALUES (@usuario_id, @nombre_usuario, @motivo);

        DELETE FROM dbo.usuarios
        WHERE usuario_id = @usuario_id;

    COMMIT;
END;
GO
```

a) Un agente de soporte tramita la baja de `pau.synth` con el motivo `Se ha cansado`. Ejecuta la llamada y comprueba cuÃ¡ntas filas hay en `reproducciones`, en `usuarios` y en `bajas_usuarios`. Explica quÃ© ha ocurrido.

Las cifras quedan en reproducciones: 41, usuarios: 9, bajas: 0. Como no hay un manejo explÃ­cito de errores con TRY...CATCH ni un XACT_ABORT ON, cuando el INSERT en bajas_usuarios falla (por violar el CHECK del motivo), SQL Server cancela esa instrucciÃ³n concreta, pero continÃºa ejecutando el resto de la transacciÃ³n. El primer DELETE y el segundo DELETE se ejecutan con Ã©xito y se hace el COMMIT. Esto deja a la base de datos en un estado inconsistente.

b) Ejecuta el script del punto de partida para recuperar al usuario y sus reproducciones.

c) Reescribe el procedimiento con la plantilla de la secciÃ³n 5. AÃ±ade una validaciÃ³n que lance el error 50020 (`El usuario no existe.`) antes de abrir la transacciÃ³n. Repite la llamada del apartado a) y vuelve a contar.

![Baja de usuario con motivo no admitido](img/ejercicio-10-baja-usuario-motivo-no-admitido.png)

d) Tramita la baja de `pau.synth` con el motivo `Solicitud del usuario` y cuenta por Ãºltima vez. DespuÃ©s ejecuta otra vez el script del punto de partida.

![Baja de usuario con motivo admitido](img/ejercicio-10-baja-usuario-motivo-admitido.png)

**Salida esperada:**

| Apartado | reproducciones | usuarios | bajas |
| --- | --- | --- | --- |
| a) VersiÃ³n de Hugo, motivo no admitido | 41 | 9 | 0 |
| c) VersiÃ³n con plantilla, motivo no admitido | 43 | 10 | 0 |
| d) VersiÃ³n con plantilla, motivo admitido | 41 | 9 | 1 |

### Ejercicio 11

El procedimiento `dbo.usp_refrescar_resumen_diario` del Ejemplo 10 tiene dos carencias para ir a producciÃ³n: su `DELETE` y su `INSERT` no van en una transacciÃ³n, y no deja rastro en el log. ReescrÃ­belo para que:

- Anote cada ejecuciÃ³n en `dbo.log_cargas` (la tabla del Ejemplo 13), con el proceso, el inicio, el fin, las filas insertadas, el estado y, si falla, el mensaje de error.
- Mantenga la validaciÃ³n del periodo con el error 50001. Una llamada con un periodo no vÃ¡lido tambiÃ©n debe quedar anotada, con estado `Error`.
- Ejecute el `DELETE` y el `INSERT` como una sola operaciÃ³n.
- Vuelva a lanzar cualquier error.

PruÃ©balo con la semana de anÃ¡lisis y despuÃ©s con las fechas al revÃ©s. Consulta las dos Ãºltimas filas del log.

Responde ademÃ¡s: sin la transacciÃ³n, Â¿quÃ© verÃ­an los cuadros de mando si el `INSERT` fallara justo despuÃ©s del `DELETE`?

**Salida esperada de las dos Ãºltimas filas del log, de la mÃ¡s reciente a la mÃ¡s antigua:**

| proceso | filas_insertadas | estado | mensaje_error |
| --- | --- | --- | --- |
| usp_refrescar_resumen_diario | NULL | Error | Periodo no vÃ¡lido: @desde debe ser anterior a @hasta. |
| usp_refrescar_resumen_diario | 7 | OK | NULL |

### Ejercicio 12

RaÃºl revisa cinco fragmentos de cÃ³digo que van a ejecutarse dentro de procedimientos de carga. Sin ejecutarlos, indica para cada uno si es **idempotente** (ejecutarlo dos veces deja los datos igual que ejecutarlo una) y, si no lo es, quÃ© ocurre en la segunda ejecuciÃ³n y cÃ³mo lo arreglarÃ­as.

```sql
-- A
INSERT INTO dbo.resumen_diario (dia, reproducciones, oyentes, minutos)
SELECT CAST(fecha_hora AS date), COUNT(*), COUNT(DISTINCT usuario_id),
       CAST(SUM(segundos_escuchados) / 60.0 AS decimal(8,1))
FROM dbo.reproducciones
WHERE tipo_contenido = N'CanciÃ³n' AND segundos_escuchados >= 30
  AND fecha_hora >= '2026-09-16' AND fecha_hora < '2026-09-23'
GROUP BY CAST(fecha_hora AS date);

-- B: los sellos avisan de que a las canciones de Los Voltios les faltan 5 segundos de intro
UPDATE dbo.canciones
SET duracion_seg = duracion_seg + 5
WHERE artista_id = 4;

-- C
UPDATE dbo.usuarios
SET pais = 'PR'
WHERE nombre_usuario = N'kiara_perreo';

-- D
DELETE FROM dbo.stg_reproducciones_app
WHERE fecha_hora < '2026-09-23';

-- E
INSERT INTO dbo.log_cargas (proceso, inicio, estado)
VALUES (N'usp_carga_nocturna', SYSDATETIME(), N'En curso');
```

**Salida esperada:** dos fragmentos son idempotentes, dos no lo son y deben arreglarse, y uno no lo es y **no debe** arreglarse.

A: NO es idempotente. Si lo ejecutas dos veces, duplica las filas del resumen para esos dÃ­as. Arreglo: Hacer un DELETE previo para el tramo de fechas a cargar.

![INSERT no idempotente del resumen diario](img/ejercicio-12-no-idempotente-insert-resumen.png)

B: NO es idempotente. Suma 5 segundos adicionales a la duraciÃ³n cada vez que se ejecuta. Arreglo: Usar una actualizaciÃ³n con un valor absoluto (SET duracion_seg = nueva_duracion_calculada) o cruzar con una tabla donde se apunte si la correcciÃ³n ya se ha aplicado.

![UPDATE no idempotente de duración](img/ejercicio-12-no-idempotente-suma-duracion.png)

C: SÃ es idempotente. Actualizar 'PR' con 'PR' deja los datos exactamente igual.

![UPDATE idempotente del país](img/ejercicio-12-idempotente-actualizacion-pais.png)

D: SÃ es idempotente. La primera vez borra las filas. Las siguientes veces no encuentra ninguna fila para borrar, por lo que no hace nada.

![DELETE idempotente de staging](img/ejercicio-12-idempotente-borrado-staging.png)

E: NO es idempotente, ya que inserta una fila nueva cada vez. Sin embargo, NO debe arreglarse, porque el objetivo de una tabla de log es precisamente dejar constancia histÃ³rica de cada intento de ejecuciÃ³n, sea repetido o no.

![INSERT histórico del log de cargas](img/ejercicio-12-log-historico-no-idempotente.png)

### Ejercicio 13

Convierte en un procedimiento completo la carga de altas de usuarios que hicimos a mano en la clase de tablas temporales. El lote estÃ¡ en `dbo.stg_usuarios_2309`. Crea la tabla de rechazos con este script:

```sql
DROP TABLE IF EXISTS dbo.rechazos_altas;

CREATE TABLE dbo.rechazos_altas (
    log_id          int           NOT NULL,
    usuario_id      int           NULL,
    nombre_usuario  nvarchar(50)  NULL,
    motivo          nvarchar(60)  NOT NULL
);
GO
```

Crea `dbo.usp_cargar_usuarios`, sin parÃ¡metros, con las cuatro etapas del Ejemplo 16:

1. Anota el inicio en `dbo.log_cargas`.
2. Lleva el lote a una tabla temporal sin duplicados exactos y sin usuarios ya existentes. El plan `Family` se corrige a `Familiar`. Cada fila se valida, en este orden: sin email, motivo `Email vacÃ­o`; con un plan que no sea `Free`, `Premium` o `Familiar`, motivo `Plan no reconocido`.
3. En una transacciÃ³n, guarda los rechazos en `dbo.rechazos_altas` y carga las altas correctas en `usuarios`.
4. Anota el final en el log, con las filas leÃ­das, insertadas y rechazadas. Si algo falla, anota el error y vuelve a lanzarlo.

EjecÃºtalo dos veces y consulta las dos Ãºltimas filas del log, los rechazos y el nÃºmero de usuarios. Al terminar, borra los usuarios cargados (`usuario_id > 10`).

**Salida esperada de las dos Ãºltimas filas del log, en orden de ejecuciÃ³n:**

| proceso | filas_leidas | filas_insertadas | filas_rechazadas | estado |
| --- | --- | --- | --- | --- |
| usp_cargar_usuarios | 8 | 4 | 2 | OK |
| usp_cargar_usuarios | 8 | 0 | 2 | OK |

**Salida esperada de los rechazos de la primera ejecuciÃ³n:**

| usuario_id | nombre_usuario | motivo |
| --- | --- | --- |
| 13 | rober.mx | Plan no reconocido |
| 14 | cami_ar | Email vacÃ­o |

La tabla `usuarios` queda con 14 filas despuÃ©s de las dos ejecuciones.

![Log de carga de usuarios](img/ejercicio-13-carga-usuarios-log.png)
![Rechazos de altas de usuarios](img/ejercicio-13-rechazos-altas.png)

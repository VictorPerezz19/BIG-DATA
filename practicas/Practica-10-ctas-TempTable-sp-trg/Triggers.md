### Ejercicio 1

El equipo de catÃ¡logo quiere saber en quÃ© momento se da de alta cada artista. Crea la tabla con este script:

```sql
DROP TABLE IF EXISTS dbo.altas_artistas;

CREATE TABLE dbo.altas_artistas (
    artista_id  int            NOT NULL,
    nombre      nvarchar(100)  NOT NULL,
    fecha_alta  datetime2(0)   NOT NULL DEFAULT SYSDATETIME()
);
GO
```

Crea el trigger `dbo.trg_artistas_alta`, que anote en esa tabla cada artista nuevo. DespuÃ©s, da de alta **en una sola instrucciÃ³n** a Aurora Boreal (identificador 10, `ES`, gÃ©nero 11) y a TrÃ­o MagnÃ©tico (identificador 11, `MX`, gÃ©nero 9) y consulta `altas_artistas`.

Para terminar, borra a los dos artistas. Â¿Cambia algo en `altas_artistas`? Â¿Por quÃ©? DespuÃ©s borra el trigger.

![Auditoría de altas de artistas](img/ejercicio-01-auditoria-altas-artistas.png)

**Salida esperada:**

| artista_id | nombre |
| --- | --- |
| 10 | Aurora Boreal |
| 11 | TrÃ­o MagnÃ©tico |

**Respuesta:** No cambia nada; las dos filas siguen en `altas_artistas`. El trigger `trg_artistas_alta` estÃ¡ definido Ãºnicamente para `AFTER INSERT`, por lo que un `DELETE` sobre `dbo.artistas` no lo dispara ni modifica la tabla de auditorÃ­a.

### Ejercicio 2

Crea este trigger de prueba:

```sql
CREATE OR ALTER TRIGGER dbo.trg_canciones_aviso
ON dbo.canciones
AFTER UPDATE, DELETE
AS
BEGIN
    PRINT N'>> trg_canciones_aviso';
END;
GO
```

Sin ejecutarlas, indica cuÃ¡les de estas seis instrucciones hacen aparecer el aviso. DespuÃ©s ejecÃºtalas de una en una, en este orden, para comprobarlo.

```sql
-- a)
UPDATE dbo.canciones SET duracion_seg = duracion_seg WHERE artista_id = 2;

-- b)
UPDATE dbo.canciones SET titulo = N'Sin tÃ­tulo' WHERE cancion_id = 500;

-- c)
INSERT INTO dbo.canciones (cancion_id, titulo, artista_id, genero_id, duracion_seg, fecha_lanzamiento)
VALUES (116, N'Prueba', 1, 2, 100, '2026-09-25');

-- d)
DELETE FROM dbo.canciones WHERE cancion_id = 103;

-- e)
DELETE FROM dbo.canciones WHERE cancion_id = 116;

-- f)
UPDATE dbo.artistas SET pais = pais WHERE artista_id = 2;
```

Al terminar, borra el trigger.

**Salida esperada:** el aviso aparece **tres** veces. Una de las seis instrucciones da error.

**Respuesta:** Hacen aparecer el aviso las instrucciones **a), b) y e)**.

- **a) SÃ­:** Es un `UPDATE` sobre `canciones` y afecta a 2 filas.
- **b) SÃ­:** Es un `UPDATE` sobre `canciones`. Aunque afecte a 0 filas, la instrucciÃ³n dispara el trigger igualmente.
- **c) No:** Es un `INSERT`, y el trigger solo escucha `UPDATE, DELETE`.
- **d) No (da error):** Falla antes por la restricciÃ³n `FOREIGN KEY` (`Msg 547`), ya que la canciÃ³n 103 tiene reproducciones. Un trigger `AFTER` no llega a dispararse si la instrucciÃ³n falla en las restricciones.
- **e) SÃ­:** Es un `DELETE` vÃ¡lido sobre la canciÃ³n 116, que no tiene reproducciones.
- **f) No:** Modifica la tabla `dbo.artistas`, no `dbo.canciones`.

![Aviso del trigger al actualizar canciones](img/ejercicio-02-aviso-update-canciones.png)
![Error al borrar una canción con reproducciones](img/ejercicio-02-error-borrado-cancion.png)

### Ejercicio 3

Un trigger `AFTER INSERT, UPDATE, DELETE` sobre `dbo.usuarios` se dispara con cada una de estas cinco instrucciones. Sin ejecutarlas, indica cuÃ¡ntas filas hay en `inserted` y cuÃ¡ntas en `deleted` en cada caso. Considera cada instrucciÃ³n por separado, sobre el punto de partida.

```sql
-- a)
UPDATE dbo.usuarios SET pais = 'ES' WHERE pais = 'ES';

-- b)
DELETE FROM dbo.usuarios WHERE usuario_id > 10;

-- c)
INSERT INTO dbo.usuarios (usuario_id, nombre_usuario, email, pais, plan_suscripcion, fecha_alta) VALUES
(11, N'teo.bass',  N'teo.bass@mail.com',  'ES', N'Free',    '2026-09-24'),
(12, N'ines_wave', N'ines.wave@mail.com', 'CO', N'Premium', '2026-09-24');

-- d)
UPDATE dbo.usuarios SET plan_suscripcion = N'Premium' WHERE plan_suscripcion = N'Free' AND pais = 'MX';

-- e)
UPDATE dbo.usuarios SET email = email;
```

Para comprobarlo, crea la tabla `dbo.conteo_trigger` con este script y un trigger `dbo.trg_usuarios_conteo` que guarde en ella, cada vez que se dispare, el nÃºmero de filas de `inserted` y de `deleted`. Ejecuta cada instrucciÃ³n dentro de una transacciÃ³n que termine en `ROLLBACK`, consultando la tabla antes de deshacer. Al terminar, borra el trigger y la tabla.

```sql
DROP TABLE IF EXISTS dbo.conteo_trigger;

CREATE TABLE dbo.conteo_trigger (
    filas_inserted  int NOT NULL,
    filas_deleted   int NOT NULL
);
GO
```

**Salida esperada:**

| InstrucciÃ³n | filas_inserted | filas_deleted |
| --- | --- | --- |
| a) | 4 | 4 |
| b) | 0 | 0 |
| c) | 2 | 0 |
| d) | 1 | 1 |
| e) | 10 | 10 |

**Respuesta:**

- **a):** `inserted`: **4**; `deleted`: **4**. Es un `UPDATE` de los 4 usuarios de EspaÃ±a.
- **b):** `inserted`: **0**; `deleted`: **0**. Es un `DELETE` que no encuentra ningÃºn usuario con `id > 10`.
- **c):** `inserted`: **2**; `deleted`: **0**. Es un `INSERT` de 2 usuarios nuevos.
- **d):** `inserted`: **1**; `deleted`: **1**. Es un `UPDATE` que afecta solo a `nachox`, el Ãºnico usuario `Free` de MÃ©xico.
- **e):** `inserted`: **10**; `deleted`: **10**. Es un `UPDATE` sin `WHERE` que toca los 10 usuarios de la tabla.

![Resultados del conteo del trigger de usuarios](img/ejercicio-03-resultados-conteo-trigger.png)
![Conteo de filas en inserted y deleted](img/ejercicio-03-conteo-inserted-deleted.png)

### Ejercicio 4

DirecciÃ³n quiere un registro de los cambios de puesto de la plantilla. Crea la tabla con este script:

```sql
DROP TABLE IF EXISTS dbo.historial_puestos;

CREATE TABLE dbo.historial_puestos (
    cambio_id        int IDENTITY(1,1) NOT NULL PRIMARY KEY,
    empleado_id      int            NOT NULL,
    puesto_anterior  nvarchar(50)   NOT NULL,
    puesto_nuevo     nvarchar(50)   NOT NULL,
    fecha_cambio     datetime2(0)   NOT NULL DEFAULT SYSDATETIME()
);
GO
```

Crea el trigger `dbo.trg_empleados_historial_puestos`, que anote una fila por cada empleado cuyo puesto cambie **de verdad**. PruÃ©balo con estas tres instrucciones y consulta el historial ordenado por `empleado_id`:

```sql
-- PromociÃ³n de los dos Data Engineer
UPDATE dbo.empleados SET puesto = N'Senior Data Engineer' WHERE puesto = N'Data Engineer';

-- ReorganizaciÃ³n: Carmen Lozano pasa a depender del CTO
UPDATE dbo.empleados SET jefe_id = 2 WHERE nombre = N'Carmen Lozano';

-- Un UPDATE que menciona el puesto y no lo cambia
UPDATE dbo.empleados SET puesto = puesto;
```

Al terminar, borra el trigger y devuelve la plantilla a su estado original con este script:

```sql
DROP TRIGGER IF EXISTS dbo.trg_empleados_historial_puestos;

UPDATE dbo.empleados SET puesto = N'Data Engineer' WHERE empleado_id IN (5, 6);
UPDATE dbo.empleados SET jefe_id = 4 WHERE empleado_id = 7;
```

![Historial de cambios de puesto](img/ejercicio-04-historial-cambios-puesto.png)
![Actualizaciones del historial de empleados](img/ejercicio-04-actualizacion-empleados.png)

**Salida esperada:**

| empleado_id | puesto_anterior | puesto_nuevo |
| --- | --- | --- |
| 5 | Data Engineer | Senior Data Engineer |
| 6 | Data Engineer | Senior Data Engineer |

### Ejercicio 5

La pantalla "Lo mÃ¡s escuchado" de la app lee una tabla con el total de reproducciones de cada canciÃ³n. Pablo Ortega ha escrito un trigger para mantenerla al dÃ­a. Ejecuta su script:

```sql
DROP TABLE IF EXISTS dbo.contador_canciones;

SELECT c.cancion_id,
       (SELECT COUNT(*) FROM dbo.reproducciones AS r WHERE r.cancion_id = c.cancion_id) AS total
INTO dbo.contador_canciones
FROM dbo.canciones AS c;
GO

CREATE OR ALTER TRIGGER dbo.trg_reproducciones_contador
ON dbo.reproducciones
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE dbo.contador_canciones
    SET total = total + 1
    WHERE cancion_id = (SELECT cancion_id FROM inserted);
END;
GO
```

a) Inserta esta reproducciÃ³n y consulta el total de *Perreo Lunar* (canciÃ³n 103), que partÃ­a de 7:

```sql
INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido)
VALUES (44, 1, 103, '2026-09-23 08:00', 176, N'MÃ³vil', N'CanciÃ³n');
```

b) Inserta este lote y explica quÃ© ocurre. Â¿CuÃ¡ntas filas tiene `reproducciones`?

```sql
INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido) VALUES
(45, 4, 103,  '2026-09-23 09:00', 176, N'MÃ³vil',      N'CanciÃ³n'),
(46, 6, 103,  '2026-09-23 09:30', 176, N'Smart TV',   N'CanciÃ³n'),
(47, 3, 108,  '2026-09-23 10:00', 167, N'Escritorio', N'CanciÃ³n'),
(48, 5, NULL, '2026-09-23 10:05', 30,  N'MÃ³vil',      N'Anuncio');
```

c) Reescribe el trigger para que funcione con cualquier nÃºmero de filas. Repite el lote del apartado b) y consulta los totales de las canciones 103 y 108.

d) Borra las reproducciones de prueba (`reproduccion_id > 43`). Â¿QuÃ© total marca ahora el contador para *Perreo Lunar*? Â¿CuÃ¡ntas reproducciones tiene de verdad? Explica la diferencia y quÃ© dice este resultado sobre mantener totales con triggers.

Al terminar, borra el trigger y la tabla `dbo.contador_canciones`.

```sql
DROP TABLE IF EXISTS dbo.contador_canciones;

SELECT c.cancion_id,
       (SELECT COUNT(*) FROM dbo.reproducciones AS r WHERE r.cancion_id = c.cancion_id) AS total
INTO dbo.contador_canciones
FROM dbo.canciones AS c;
GO

CREATE OR ALTER TRIGGER dbo.trg_reproducciones_contador
ON dbo.reproducciones
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE dbo.contador_canciones
    SET total = total + 1
    WHERE cancion_id = (SELECT cancion_id FROM inserted);
END;
GO

-- Apartado a) Inserta 1 reproducciÃ³n y consulta
INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido)
VALUES (44, 1, 103, '2026-09-23 08:00', 176, N'MÃ³vil', N'CanciÃ³n');
GO

SELECT 'a)' AS Apartado,
       (SELECT total FROM dbo.contador_canciones WHERE cancion_id = 103) AS [Total de la canciÃ³n 103],
       (SELECT total FROM dbo.contador_canciones WHERE cancion_id = 108) AS [Total de la canciÃ³n 108],
       (SELECT COUNT(*) FROM dbo.reproducciones) AS [Filas en reproducciones];
GO

-- Apartado b) Inserta lote de 4 filas (Falla con Msg 512 por subconsulta escalar con >1 fila)
INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido) VALUES
(45, 4, 103,  '2026-09-23 09:00', 176, N'MÃ³vil',      N'CanciÃ³n'),
(46, 6, 103,  '2026-09-23 09:30', 176, N'Smart TV',   N'CanciÃ³n'),
(47, 3, 108,  '2026-09-23 10:00', 167, N'Escritorio', N'CanciÃ³n'),
(48, 5, NULL, '2026-09-23 10:05', 30,  N'MÃ³vil',      N'Anuncio');
GO

SELECT 'b)' AS Apartado,
       (SELECT total FROM dbo.contador_canciones WHERE cancion_id = 103) AS [Total de la canciÃ³n 103],
       (SELECT total FROM dbo.contador_canciones WHERE cancion_id = 108) AS [Total de la canciÃ³n 108],
       (SELECT COUNT(*) FROM dbo.reproducciones) AS [Filas en reproducciones];
GO

-- Apartado c) Reescribir el trigger para conjuntos y repetir lote de b)
CREATE OR ALTER TRIGGER dbo.trg_reproducciones_contador
ON dbo.reproducciones
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE cc
    SET cc.total = cc.total + i.nuevas
    FROM dbo.contador_canciones AS cc
    JOIN (
        SELECT cancion_id, COUNT(*) AS nuevas
        FROM inserted
        WHERE cancion_id IS NOT NULL
        GROUP BY cancion_id
    ) AS i ON i.cancion_id = cc.cancion_id;
END;
GO

INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido) VALUES
(45, 4, 103,  '2026-09-23 09:00', 176, N'MÃ³vil',      N'CanciÃ³n'),
(46, 6, 103,  '2026-09-23 09:30', 176, N'Smart TV',   N'CanciÃ³n'),
(47, 3, 108,  '2026-09-23 10:00', 167, N'Escritorio', N'CanciÃ³n'),
(48, 5, NULL, '2026-09-23 10:05', 30,  N'MÃ³vil',      N'Anuncio');
GO

SELECT 'c)' AS Apartado,
       (SELECT total FROM dbo.contador_canciones WHERE cancion_id = 103) AS [Total de la canciÃ³n 103],
       (SELECT total FROM dbo.contador_canciones WHERE cancion_id = 108) AS [Total de la canciÃ³n 108],
       (SELECT COUNT(*) FROM dbo.reproducciones) AS [Filas en reproducciones];
GO

-- Apartado d) Borrar las reproducciones de prueba y comprobar descuadre
DELETE FROM dbo.reproducciones
WHERE reproduccion_id > 43;
GO

SELECT 'd)' AS Apartado,
       (SELECT total FROM dbo.contador_canciones WHERE cancion_id = 103) AS [Total de la canciÃ³n 103],
       (SELECT total FROM dbo.contador_canciones WHERE cancion_id = 108) AS [Total de la canciÃ³n 108],
       (SELECT COUNT(*) FROM dbo.reproducciones) AS [Filas en reproducciones],
       (SELECT COUNT(*) FROM dbo.reproducciones WHERE cancion_id = 103) AS [Reales de 103 en reproducciones];
GO

DROP TRIGGER IF EXISTS dbo.trg_reproducciones_contador;
DROP TABLE IF EXISTS dbo.contador_canciones;
GO
```

![Contador de reproducciones por canción](img/ejercicio-05-contador-reproducciones.png)

**Salida esperada:**

| Apartado | Total de la canciÃ³n 103 | Total de la canciÃ³n 108 | Filas en `reproducciones` |
| --- | --- | --- | --- |
| a) | 8 | 2 | 44 |
| b) | 8 | 2 | 44 |
| c) | 10 | 3 | 48 |
| d) | 10 | 3 | 43 |

**Respuesta del apartado b):** La instrucciÃ³n falla con el error `Msg 512` (*Subquery returned more than 1 value*) y se deshace por completo, dejando `reproducciones` con **44 filas**: las 43 iniciales mÃ¡s la del apartado a). Ocurre porque `WHERE cancion_id = (SELECT cancion_id FROM inserted)` usa un operador `=` que exige un Ãºnico valor escalar, pero `inserted` trae 4 filas.

**Respuesta del apartado d):** Tras borrar las reproducciones de prueba, el contador sigue marcando **10** para *Perreo Lunar* (canciÃ³n 103), pero en `dbo.reproducciones` solo tiene **7** de verdad. La diferencia se debe a que el trigger solo contempla `AFTER INSERT` y no descuenta nada en los `DELETE` ni ajusta los `UPDATE`. Esto demuestra que mantener tablas resumen con triggers es frÃ¡gil: cualquier operaciÃ³n no cubierta o desactivaciÃ³n puntual puede descuadrar el total para siempre frente a recalcularlo con un procedimiento.

### Ejercicio 6

CatÃ¡logo quiere auditar `artistas`: altas, cambios y bajas en una misma tabla. CrÃ©ala con este script:

```sql
DROP TABLE IF EXISTS dbo.aud_artistas;

CREATE TABLE dbo.aud_artistas (
    auditoria_id  int IDENTITY(1,1) NOT NULL PRIMARY KEY,
    operacion     char(1)        NOT NULL CHECK (operacion IN ('I', 'U', 'D')),
    artista_id    int            NOT NULL,
    nombre        nvarchar(100)  NOT NULL,
    fecha         datetime2(0)   NOT NULL DEFAULT SYSDATETIME(),
    usuario_bd    nvarchar(128)  NOT NULL DEFAULT USER_NAME()
);
GO
```

Crea **un Ãºnico** trigger, `dbo.trg_artistas_auditoria`, que atienda a las tres operaciones y anote una fila por artista afectado: `I` con el nombre nuevo en las altas, `U` con el nombre nuevo en los cambios y `D` con el nombre que tenÃ­a en las bajas.

PruÃ©balo con estas cuatro instrucciones, en este orden, y consulta la auditorÃ­a ordenada por `operacion` y `artista_id`:

```sql
INSERT INTO dbo.artistas (artista_id, nombre, pais, genero_id) VALUES
(10, N'Aurora Boreal',  'ES', 11),
(11, N'TrÃ­o MagnÃ©tico', 'MX', 9);

UPDATE dbo.artistas SET nombre = N'Aurora Boreal & CÃ­a' WHERE artista_id = 10;

UPDATE dbo.artistas SET pais = 'PT' WHERE artista_id = 999;

DELETE FROM dbo.artistas WHERE artista_id IN (10, 11);
```

Al terminar, borra el trigger.

```sql
DROP TABLE IF EXISTS dbo.aud_artistas;

CREATE TABLE dbo.aud_artistas (
    auditoria_id  int IDENTITY(1,1) NOT NULL PRIMARY KEY,
    operacion     char(1)        NOT NULL CHECK (operacion IN ('I', 'U', 'D')),
    artista_id    int            NOT NULL,
    nombre        nvarchar(100)  NOT NULL,
    fecha         datetime2(0)   NOT NULL DEFAULT SYSDATETIME(),
    usuario_bd    nvarchar(128)  NOT NULL DEFAULT USER_NAME()
);
GO

CREATE OR ALTER TRIGGER dbo.trg_artistas_auditoria
ON dbo.artistas
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (SELECT 1 FROM inserted) AND EXISTS (SELECT 1 FROM deleted)
    BEGIN
        INSERT INTO dbo.aud_artistas (operacion, artista_id, nombre)
        SELECT 'U', i.artista_id, i.nombre
        FROM inserted AS i;
    END
    ELSE IF EXISTS (SELECT 1 FROM inserted)
    BEGIN
        INSERT INTO dbo.aud_artistas (operacion, artista_id, nombre)
        SELECT 'I', i.artista_id, i.nombre
        FROM inserted AS i;
    END
    ELSE IF EXISTS (SELECT 1 FROM deleted)
    BEGIN
        INSERT INTO dbo.aud_artistas (operacion, artista_id, nombre)
        SELECT 'D', d.artista_id, d.nombre
        FROM deleted AS d;
    END
END;
GO

INSERT INTO dbo.artistas (artista_id, nombre, pais, genero_id) VALUES
(10, N'Aurora Boreal',  'ES', 11),
(11, N'TrÃ­o MagnÃ©tico', 'MX', 9);

UPDATE dbo.artistas SET nombre = N'Aurora Boreal & CÃ­a' WHERE artista_id = 10;

UPDATE dbo.artistas SET pais = 'PT' WHERE artista_id = 999;

DELETE FROM dbo.artistas WHERE artista_id IN (10, 11);

SELECT operacion, artista_id, nombre
FROM dbo.aud_artistas
ORDER BY operacion, artista_id;
GO

DROP TRIGGER IF EXISTS dbo.trg_artistas_auditoria;
GO
```
![Auditoría de operaciones sobre artistas](img/ejercicio-06-auditoria-artistas.png)

**Salida esperada:**

| operacion | artista_id | nombre |
| --- | --- | --- |
| D | 10 | Aurora Boreal & CÃ­a |
| D | 11 | TrÃ­o MagnÃ©tico |
| I | 10 | Aurora Boreal |
| I | 11 | TrÃ­o MagnÃ©tico |
| U | 10 | Aurora Boreal & CÃ­a |

### Ejercicio 7

Hugo MarÃ­n avisa de que algunos mÃ³viles con el reloj mal configurado envÃ­an reproducciones con fechas imposibles: **anteriores a la fecha de alta del usuario**. Crea el trigger `dbo.trg_reproducciones_fecha_alta`, sobre las inserciones en `reproducciones`, que las rechace con el error 50130 y el texto `Hay reproducciones anteriores a la fecha de alta de su usuario.`

PruÃ©balo con estas tres inserciones, de una en una, y cuenta las filas de `reproducciones` despuÃ©s de cada una:

```sql
-- a) pau.synth se dio de alta el 21/09
INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido)
VALUES (44, 9, 103, '2026-09-20 10:00', 176, N'Web', N'CanciÃ³n');

-- b) kiara_perreo se dio de alta el 21/09
INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido) VALUES
(44, 6,  101, '2026-09-23 09:00', 185, N'Smart TV', N'CanciÃ³n'),
(45, 10, 113, '2026-09-20 23:50', 158, N'MÃ³vil',    N'CanciÃ³n'),
(46, 2,  107, '2026-09-23 10:00', 198, N'Web',      N'CanciÃ³n');

-- c)
INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido) VALUES
(44, 6,  101, '2026-09-23 09:00', 185, N'Smart TV', N'CanciÃ³n'),
(46, 2,  107, '2026-09-23 10:00', 198, N'Web',      N'CanciÃ³n');
```

**No borres el trigger:** lo usan los ejercicios 9 y 12.

![Rechazo por reproducción anterior al alta](img/ejercicio-07-error-fecha-alta.png)
![Inserción válida tras comprobar la fecha de alta](img/ejercicio-07-insercion-valida-fecha-alta.png)

**Salida esperada:**

| InserciÃ³n | Resultado | Filas en `reproducciones` |
| --- | --- | --- |
| a) | Error Msg 50130 | 43 |
| b) | Error Msg 50130 | 43 |
| c) | `(2 rows affected)` | 45 |

### Ejercicio 8

RaÃºl Benet reparte ocho reglas entre el equipo. Para cada una, indica sin escribir cÃ³digo si se resuelve con una **restricciÃ³n** (y cuÃ¡l) o si hace falta un **trigger**, y por quÃ©.

a) Los segundos escuchados de una reproducciÃ³n no pueden ser negativos.

b) No puede haber dos usuarios con el mismo email.

c) Toda canciÃ³n debe pertenecer a un artista que exista.

d) Una reproducciÃ³n no puede ser anterior a la fecha de alta de su usuario.

e) El plan de un usuario solo puede ser `Free`, `Premium` o `Familiar`.

f) Cada cambio de paÃ­s de un usuario debe quedar anotado con su fecha y su autor.

g) La duraciÃ³n de una canciÃ³n no puede reducirse mÃ¡s de un 10 % en un solo cambio.

h) El tÃ­tulo de una canciÃ³n es obligatorio.

**Salida esperada:** cinco reglas se resuelven con una restricciÃ³n y tres necesitan un trigger.

**Respuesta:**

- **a) RestricciÃ³n `CHECK`:** `CHECK (segundos_escuchados >= 0)`, porque solo evalÃºa una columna de la misma fila.
- **b) RestricciÃ³n `UNIQUE`** sobre `email`, porque garantiza la unicidad en la propia tabla.
- **c) RestricciÃ³n `FOREIGN KEY`:** `artista_id` debe apuntar a `dbo.artistas`, garantizando la integridad referencial.
- **d) Trigger (`AFTER INSERT, UPDATE`):** requiere comparar columnas de dos tablas distintas (`reproducciones.fecha_hora` y `usuarios.fecha_alta`), algo que un `CHECK` no puede hacer.
- **e) RestricciÃ³n `CHECK`:** `CHECK (plan_suscripcion IN (N'Free', N'Premium', N'Familiar'))`, porque comprueba valores permitidos en la misma fila.
- **f) Trigger (`AFTER UPDATE`):** una restricciÃ³n solo valida, mientras que aquÃ­ hay que insertar filas de auditorÃ­a en otra tabla.
- **g) Trigger (`AFTER UPDATE`):** es una regla de transiciÃ³n que necesita comparar el valor nuevo (`inserted.duracion_seg`) con el valor antiguo (`deleted.duracion_seg`), y un `CHECK` no conoce el valor anterior.
- **h) RestricciÃ³n `NOT NULL`** en la columna `titulo`, porque impide valores nulos directamente en la definiciÃ³n de la tabla.



### Ejercicio 9

Con el trigger del Ejercicio 7 activo, responde **sin ejecutar** a los apartados a) y b). DespuÃ©s ejecÃºtalos para comprobarlo.

a) Â¿QuÃ© devuelve la consulta final?

```sql
BEGIN TRAN;

    INSERT INTO dbo.artistas (artista_id, nombre, pais, genero_id)
    VALUES (10, N'Aurora Boreal', 'ES', 11);

    INSERT INTO dbo.reproducciones
        (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido)
    VALUES (47, 9, 103, '2026-09-20 10:00', 176, N'Web', N'CanciÃ³n');

    INSERT INTO dbo.artistas (artista_id, nombre, pais, genero_id)
    VALUES (11, N'TrÃ­o MagnÃ©tico', 'MX', 9);

COMMIT;
GO

SELECT @@TRANCOUNT AS transacciones_abiertas,
       (SELECT COUNT(*) FROM dbo.artistas) AS artistas;
```

b) Â¿Y ahora, con las mismas tres inserciones sin `BEGIN TRAN` ni `COMMIT`?

```sql
INSERT INTO dbo.artistas (artista_id, nombre, pais, genero_id)
VALUES (10, N'Aurora Boreal', 'ES', 11);

INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido)
VALUES (47, 9, 103, '2026-09-20 10:00', 176, N'Web', N'CanciÃ³n');

INSERT INTO dbo.artistas (artista_id, nombre, pais, genero_id)
VALUES (11, N'TrÃ­o MagnÃ©tico', 'MX', 9);
GO

SELECT COUNT(*) AS artistas FROM dbo.artistas;
```

DespuÃ©s de comprobarlo, borra los artistas de prueba (`artista_id > 9`).

c) Escribe un bloque `TRY ... CATCH` que intente la inserciÃ³n de la reproducciÃ³n 47 y muestre, en una fila, el nÃºmero del error, el objeto donde se ha producido y su mensaje.

![Transacción completa deshecha por el trigger](img/ejercicio-09-transaccion-abortada.png)
![Inserciones independientes con error del trigger](img/ejercicio-09-transacciones-independientes.png)

**Salida esperada:**

| Apartado | Resultado |
| --- | --- |
| a) | 0 transacciones abiertas y 9 artistas |
| b) | 10 artistas |
| c) | 50130 Â· dbo.trg_reproducciones_fecha_alta Â· Hay reproducciones anteriores a la fecha de alta de su usuario. |

**Respuesta del apartado a):** Devuelve **0 transacciones abiertas y 9 artistas**. Como las tres instrucciones estÃ¡n envueltas en un `BEGIN TRAN`, cuando la segunda inserciÃ³n dispara el `THROW` del trigger, se deshace la transacciÃ³n completa, incluido el alta del artista 10, y se aborta el lote antes de llegar al artista 11.

**Respuesta del apartado b):** Devuelve **10 artistas**. Al no haber `BEGIN TRAN` explÃ­cito, cada `INSERT` es su propia transacciÃ³n independiente: el artista 10 se inserta y se confirma; luego falla la reproducciÃ³n 47 en el trigger, lo cual deshace esa reproducciÃ³n y aborta el lote entero, impidiendo que se ejecute el `INSERT` del artista 11.

### Ejercicio 10

El formulario de registro de la web envÃ­a los datos tal como llegan y deja cada lote en `dbo.altas_web`. Crea las tablas con este script:

```sql
DROP TABLE IF EXISTS dbo.altas_web;
DROP TABLE IF EXISTS dbo.altas_web_rechazadas;

CREATE TABLE dbo.altas_web (
    email             nvarchar(150)  NOT NULL PRIMARY KEY,
    pais              char(2)        NOT NULL,
    plan_suscripcion  nvarchar(20)   NOT NULL
        CHECK (plan_suscripcion IN (N'Free', N'Premium', N'Familiar')),
    fecha_registro    datetime2(0)   NOT NULL DEFAULT SYSDATETIME()
);

CREATE TABLE dbo.altas_web_rechazadas (
    email             nvarchar(150)  NULL,
    pais              char(2)        NULL,
    plan_suscripcion  nvarchar(20)   NULL,
    motivo            nvarchar(60)   NOT NULL,
    fecha             datetime2(0)   NOT NULL DEFAULT SYSDATETIME()
);
GO
```

a) Inserta el primer lote y explica quÃ© ocurre. Â¿CuÃ¡ntas filas quedan en `altas_web`?

```sql
INSERT INTO dbo.altas_web (email, pais, plan_suscripcion) VALUES
(N'teo.bass@mail.com',  'ES', N'Free'),
(N'ines.wave@mail.com', 'CO', N'Family'),
(N'rober.mx@mail.com',  'MX', N'Premiun');
```

b) Crea el trigger `dbo.trg_altas_web_entrada`, de tipo `INSTEAD OF INSERT`, para que **ninguna fila tumbe a las demÃ¡s**. Debe:

- Corregir el plan `Family` a `Familiar` y el plan `Gratis` a `Free`.
- Apartar en `altas_web_rechazadas` las filas cuyo plan siga sin ser vÃ¡lido, con el motivo `Plan no reconocido`.
- Apartar las filas cuyo email ya estÃ© en `altas_web`, con el motivo `Email ya registrado`.
- Insertar el resto en `altas_web`.

Puedes dar por hecho que un mismo lote no trae el mismo email dos veces.

c) Repite el primer lote. DespuÃ©s inserta este segundo lote y consulta las dos tablas, ordenadas por email:

```sql
INSERT INTO dbo.altas_web (email, pais, plan_suscripcion) VALUES
(N'teo.bass@mail.com', 'ES', N'Premium'),
(N'lola.pop@mail.com', 'ES', N'Gratis');
```

```sql
DROP TABLE IF EXISTS dbo.altas_web;
DROP TABLE IF EXISTS dbo.altas_web_rechazadas;

CREATE TABLE dbo.altas_web (
    email             nvarchar(150)  NOT NULL PRIMARY KEY,
    pais              char(2)        NOT NULL,
    plan_suscripcion  nvarchar(20)   NOT NULL
        CHECK (plan_suscripcion IN (N'Free', N'Premium', N'Familiar')),
    fecha_registro    datetime2(0)   NOT NULL DEFAULT SYSDATETIME()
);

CREATE TABLE dbo.altas_web_rechazadas (
    email             nvarchar(150)  NULL,
    pais              char(2)        NULL,
    plan_suscripcion  nvarchar(20)   NULL,
    motivo            nvarchar(60)   NOT NULL,
    fecha             datetime2(0)   NOT NULL DEFAULT SYSDATETIME()
);
GO

-- Apartado a) Insertar primer lote (Error esperado Msg 547 por CHECK constraint)
INSERT INTO dbo.altas_web (email, pais, plan_suscripcion) VALUES
(N'teo.bass@mail.com',  'ES', N'Free'),
(N'ines.wave@mail.com', 'CO', N'Family'),
(N'rober.mx@mail.com',  'MX', N'Premiun');
GO

SELECT COUNT(*) AS [Filas en altas_web (tras a)] FROM dbo.altas_web;
GO

-- Apartado b) Crear el trigger INSTEAD OF INSERT
CREATE OR ALTER TRIGGER dbo.trg_altas_web_entrada
ON dbo.altas_web
INSTEAD OF INSERT
AS
BEGIN
    SET NOCOUNT ON;

    -- 1. Apartar las filas cuyo plan (incluso tras traducir Family/Gratis) no sea vÃ¡lido
    INSERT INTO dbo.altas_web_rechazadas (email, pais, plan_suscripcion, motivo)
    SELECT i.email,
           i.pais,
           CASE
               WHEN i.plan_suscripcion = N'Family' THEN N'Familiar'
               WHEN i.plan_suscripcion = N'Gratis' THEN N'Free'
               ELSE i.plan_suscripcion
           END,
           N'Plan no reconocido'
    FROM inserted AS i
    WHERE CASE
              WHEN i.plan_suscripcion = N'Family' THEN N'Familiar'
              WHEN i.plan_suscripcion = N'Gratis' THEN N'Free'
              ELSE i.plan_suscripcion
          END NOT IN (N'Free', N'Premium', N'Familiar');

    -- 2. Apartar las filas con plan vÃ¡lido pero cuyo email ya exista en altas_web
    INSERT INTO dbo.altas_web_rechazadas (email, pais, plan_suscripcion, motivo)
    SELECT i.email,
           i.pais,
           CASE
               WHEN i.plan_suscripcion = N'Family' THEN N'Familiar'
               WHEN i.plan_suscripcion = N'Gratis' THEN N'Free'
               ELSE i.plan_suscripcion
           END,
           N'Email ya registrado'
    FROM inserted AS i
    WHERE CASE
              WHEN i.plan_suscripcion = N'Family' THEN N'Familiar'
              WHEN i.plan_suscripcion = N'Gratis' THEN N'Free'
              ELSE i.plan_suscripcion
          END IN (N'Free', N'Premium', N'Familiar')
      AND EXISTS (SELECT 1 FROM dbo.altas_web AS a WHERE a.email = i.email);

    -- 3. Insertar el resto en altas_web con el plan ya normalizado
    INSERT INTO dbo.altas_web (email, pais, plan_suscripcion)
    SELECT i.email,
           i.pais,
           CASE
               WHEN i.plan_suscripcion = N'Family' THEN N'Familiar'
               WHEN i.plan_suscripcion = N'Gratis' THEN N'Free'
               ELSE i.plan_suscripcion
           END
    FROM inserted AS i
    WHERE CASE
              WHEN i.plan_suscripcion = N'Family' THEN N'Familiar'
              WHEN i.plan_suscripcion = N'Gratis' THEN N'Free'
              ELSE i.plan_suscripcion
          END IN (N'Free', N'Premium', N'Familiar')
      AND NOT EXISTS (SELECT 1 FROM dbo.altas_web AS a WHERE a.email = i.email);
END;
GO

-- Apartado c) Repetir el primer lote, insertar el segundo y consultar ambas tablas
INSERT INTO dbo.altas_web (email, pais, plan_suscripcion) VALUES
(N'teo.bass@mail.com',  'ES', N'Free'),
(N'ines.wave@mail.com', 'CO', N'Family'),
(N'rober.mx@mail.com',  'MX', N'Premiun');

INSERT INTO dbo.altas_web (email, pais, plan_suscripcion) VALUES
(N'teo.bass@mail.com', 'ES', N'Premium'),
(N'lola.pop@mail.com', 'ES', N'Gratis');

SELECT email, pais, plan_suscripcion
FROM dbo.altas_web
ORDER BY email;

SELECT email, pais, plan_suscripcion, motivo
FROM dbo.altas_web_rechazadas
ORDER BY email;
GO
```
![Altas web aceptadas y rechazadas](img/ejercicio-10-altas-web-rechazadas.png)

**Salida esperada del apartado a):** error **Msg 547** y 0 filas en `altas_web`.

**Respuesta del apartado a):** Falla con el error **`Msg 547`** porque `Family` y `Premiun` incumplen la restricciÃ³n `CHECK` de `plan_suscripcion`. Al ser una Ãºnica instrucciÃ³n `INSERT` de tres filas, la restricciÃ³n rechaza la instrucciÃ³n entera y quedan **0 filas** en `altas_web`; ni siquiera entra `teo.bass@mail.com`, que sÃ­ tenÃ­a `Free`.

**Salida esperada del apartado c), tabla `altas_web`:**

| email | pais | plan_suscripcion |
| --- | --- | --- |
| ines.wave@mail.com | CO | Familiar |
| lola.pop@mail.com | ES | Free |
| teo.bass@mail.com | ES | Free |

**Salida esperada del apartado c), tabla `altas_web_rechazadas`:**

| email | pais | plan_suscripcion | motivo |
| --- | --- | --- | --- |
| rober.mx@mail.com | MX | Premiun | Plan no reconocido |
| teo.bass@mail.com | ES | Premium | Email ya registrado |

### Ejercicio 11

Carmen Lozano (Data Analyst) estÃ¡ cansada de enterarse por los usuarios de que alguien ha retocado una vista de la capa de consumo. Crea la tabla con este script:

```sql
DROP TABLE IF EXISTS dbo.log_vistas;

CREATE TABLE dbo.log_vistas (
    cambio_id   int IDENTITY(1,1) NOT NULL PRIMARY KEY,
    fecha       datetime2(0)   NOT NULL DEFAULT SYSDATETIME(),
    usuario_bd  nvarchar(128)  NOT NULL DEFAULT USER_NAME(),
    evento      nvarchar(100)  NOT NULL,
    vista       nvarchar(128)  NULL
);
GO
```

a) Crea el trigger de base de datos `trg_ddl_vistas`, que anote en ella cada creaciÃ³n, modificaciÃ³n y borrado de una vista. PruÃ©balo con este script y consulta la tabla:

```sql
CREATE VIEW dbo.v_prueba_ddl
AS
SELECT usuario_id, nombre_usuario FROM dbo.usuarios;
GO

CREATE OR ALTER VIEW dbo.v_prueba_ddl
AS
SELECT usuario_id, nombre_usuario, pais FROM dbo.usuarios;
GO

DROP VIEW dbo.v_prueba_ddl;
GO
```

b) Sin ejecutar nada: si alguien borrara la tabla `dbo.log_vistas` y dejara el trigger, Â¿quÃ© pasarÃ­a la prÃ³xima vez que alguien intentara crear una vista en `SonoraDB`?

c) Borra el trigger. Recuerda que un trigger de base de datos se borra indicando `ON DATABASE`.

![Registro de cambios en vistas](img/ejercicio-11-auditoria-vistas.png)

**Salida esperada del apartado a):**

| cambio_id | usuario_bd | evento | vista |
| --- | --- | --- | --- |
| 1 | dbo | CREATE_VIEW | v_prueba_ddl |
| 2 | dbo | ALTER_VIEW | v_prueba_ddl |
| 3 | dbo | DROP_VIEW | v_prueba_ddl |

**Respuesta del apartado b):** La prÃ³xima vez que alguien intentara crear, alterar o borrar cualquier vista en `SonoraDB`, el trigger `trg_ddl_vistas` se dispararÃ­a e intentarÃ­a hacer un `INSERT` en `dbo.log_vistas`. Al no existir la tabla, el trigger fallarÃ­a con `Msg 208: Invalid object name 'dbo.log_vistas'` y desharÃ­a la creaciÃ³n o modificaciÃ³n de la vista, impidiendo trabajar con vistas en toda la base de datos hasta que se restaure la tabla o se desactive o borre el trigger.

### Ejercicio 12

Sonora ha comprado una pequeÃ±a plataforma de streaming y hay que cargar reproducciones **histÃ³ricas** de usuarios que ya eran clientes de aquella plataforma antes de darse de alta en Sonora. El trigger del Ejercicio 7 las rechaza todas. RaÃºl autoriza una carga con el trigger desactivado.

a) Consulta en el inventario los triggers de `reproducciones` y su estado.

b) Desactiva `trg_reproducciones_fecha_alta` y comprueba su estado.

c) Carga las dos reproducciones histÃ³ricas:

```sql
INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido) VALUES
(51, 6,  102, '2026-08-15 21:00', 201, N'Smart TV', N'CanciÃ³n'),
(52, 10, 103, '2026-09-10 18:00', 176, N'MÃ³vil',    N'CanciÃ³n');
```

d) Vuelve a activar el trigger y comprueba su estado. Â¿Ha protestado al activarse?

e) Escribe una consulta que liste las reproducciones que hoy incumplen la regla del trigger, con el nombre del usuario y su fecha de alta.

f) Explica quÃ© diferencia hay entre lo que garantiza este trigger y lo que garantizarÃ­a una restricciÃ³n, y quÃ© deberÃ­a quedar anotado despuÃ©s de un mantenimiento como este.

Al terminar, borra las reproducciones de prueba (`reproduccion_id > 43`) y el trigger.

![Trigger de fecha de alta deshabilitado](img/ejercicio-12-trigger-deshabilitado.png)
![Reproducciones históricas cargadas](img/ejercicio-12-reproducciones-historicas.png)

**Salida esperada del apartado b):**

| name | sobre | is_disabled |
| --- | --- | --- |
| trg_reproducciones_fecha_alta | reproducciones | 1 |

**Salida esperada del apartado e):**

| reproduccion_id | nombre_usuario | fecha_hora | fecha_alta |
| --- | --- | --- | --- |
| 51 | lucia.m | 2026-08-15 21:00:00 | 2026-09-01 |
| 52 | kiara_perreo | 2026-09-10 18:00:00 | 2026-09-21 |

**Respuesta del apartado d):** No, el trigger **no protesta al volver a activarse**. `ENABLE TRIGGER` solo lo reactiva para futuras instrucciones; no revisa las filas que ya estÃ¡n guardadas en la tabla.

**Respuesta del apartado f):** Un trigger solo garantiza que los datos cumplan la regla en el momento en que se insertan o modifican mientras el trigger estÃ¡ activo, pero no garantiza que todas las filas actuales de la tabla la cumplan, porque pudo estar desactivado o crearse despuÃ©s. Una restricciÃ³n (`CHECK` o `FOREIGN KEY`), en cambio, comprueba los datos existentes al crearse o reactivarse (`WITH CHECK`). DespuÃ©s de un mantenimiento asÃ­, debe quedar documentado en el registro de operaciones cuÃ¡ndo se desactivÃ³ y reactivÃ³ el trigger, quiÃ©n lo autorizÃ³, el motivo y quÃ© filas histÃ³ricas quedaron exentas de la regla.

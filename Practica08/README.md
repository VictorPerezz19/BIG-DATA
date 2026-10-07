# Práctica 08 · SQL Server

![SQL Server](https://img.shields.io/badge/SQL%20Server-2025-red)
![Documentación](https://img.shields.io/badge/documentación-Markdown-blue)

## Autor

**Victor Perez Martinez**

## Descripción

Repositorio de documentación y ejercicios de SQL Server centrados en:

- Subconsultas.
- CTE simples y recursivas.
- Tablas derivadas.
- Cargas incrementales idempotentes.
- Vistas SQL Server.
- Vistas enlazadas al esquema.
- Consultas analíticas para cuadros de mando.
- Mantenimiento controlado mediante vistas.
- Mapeo de dependencias entre objetos.

El caso de estudio principal utiliza la base de datos `SonoraDB`.

## Estructura del repositorio

```text
Practica08/
├── README.md
├── practica08SQ.md
├── practica08CTE.md
├── practica08VIEw.md
└── img/
    ├── subconsulta_escalar_where_media_catalogo.png
    ├── cte_arbol_generos.png
    ├── vista_bi_hechos_por_pais.png
    └── ...
```

### Documentos

| Archivo | Contenido |
| --- | --- |
| `practica08SQ.md` | Investigación, ejemplos y ejercicios de subconsultas. |
| `practica08CTE.md` | Ejemplos de CTE, CTE recursivas y ejercicios relacionados. |
| `practica08VIEw.md` | Ejercicios de vistas y caso de estudio Sonora para Power BI. |
| `img/` | Capturas utilizadas en la documentación, con nombres descriptivos. |

## Requisitos

- Windows.
- SQL Server 2025 o una versión compatible.
- SQL Server Management Studio 22 (SSMS 22) o equivalente.
- Permisos para crear bases de datos, tablas, vistas y objetos auxiliares.
- Una base de datos llamada `SonoraDB` con las tablas utilizadas en los ejercicios.
- Para el ejemplo de fabricación, una base de datos `RPG_Crafting` con las tablas `Objeto` y `Receta`.
- Un visor Markdown compatible con imágenes relativas.

## Preparación de SQL Server

1. Instala SQL Server y SQL Server Management Studio.
2. Inicia el servicio de SQL Server.
3. Abre SSMS y conéctate a la instancia correspondiente.
4. Comprueba que existe la base de datos `SonoraDB`.
5. Selecciona `SonoraDB` antes de ejecutar las consultas del caso de estudio:

```sql
USE SonoraDB;
GO
```

6. Comprueba que existen las tablas principales:

```sql
SELECT name
FROM sys.tables
ORDER BY name;
```

Las tablas utilizadas habitualmente son:

- `usuarios`
- `reproducciones`
- `canciones`
- `artistas`
- `generos`
- `empleados`
- `stg_usuarios`
- `stg_reproducciones`

## Orden recomendado de ejecución

### 1. Subconsultas

Consulta `practica08SQ.md` para revisar los ejemplos y ejecutar los ejercicios de subconsultas. La carga incremental del Ejemplo 8 debe ejecutarse antes de los ejercicios que esperan trabajar con 38 reproducciones.

### 2. CTE

Consulta `practica08CTE.md` para ejecutar:

1. CTE simples.
2. CTE encadenadas.
3. CTE recursivas.
4. Generación de fechas.
5. Agregaciones sobre jerarquías.
6. Ejercicios de organización y géneros.

### 3. Vistas

Consulta `practica08VIEw.md` para ejecutar los ejercicios de vistas y el caso de estudio de Sonora. En el caso de estudio, la preparación deja el entorno con:

- 43 reproducciones.
- 10 usuarios.

Los bloques que modifican datos deben ejecutarse dentro de transacciones y deshacerse con `ROLLBACK` cuando así lo indique el ejercicio.

## Reglas de negocio principales

- Una reproducción válida es de tipo `Canción` y tiene al menos 30 segundos escuchados.
- Una reproducción inferior a 30 segundos se considera un salto.
- Los géneros principales son los hijos directos del género raíz `Música`.
- Los subgéneros pertenecen al género principal de sus antecesores.
- Los mercados LATAM son `MX`, `AR`, `CO` y `PR`.
- La semana de análisis comprende del `2026-09-16` al `2026-09-22`, ambos días incluidos.

## Ejecución segura de cambios

Para probar sentencias `INSERT`, `UPDATE` o `DELETE` sin conservar los cambios:

```sql
BEGIN TRAN;

SELECT DB_NAME() AS base_de_datos;

ROLLBACK TRAN;
```

Para los ejercicios que incluyen varios bloques separados por `GO`, ejecútalos uno a uno y comprueba el resultado antes de continuar.

> No ejecutes cargas incrementales varias veces sin comprobar que utilizan `NOT EXISTS` o una estrategia equivalente de idempotencia.

## Vistas principales del caso de estudio

El caso de estudio crea vistas con el prefijo `vw_bi_` para que el cuadro de mando pueda consumirlas sin consultar directamente las tablas:

- `dbo.vw_bi_hechos_reproduccion`
- `dbo.vw_bi_kpi_diario`
- `dbo.vw_bi_kpi_genero_principal`
- `dbo.vw_bi_rendimiento_canciones`
- `dbo.vw_bi_consumo_pais_plan`

También se utiliza la vista de mantenimiento:

- `dbo.vw_usuarios_latam`

El mapa de dependencias se obtiene mediante consultas a las vistas de sistema de SQL Server.

## Visualización de las imágenes

Las imágenes están almacenadas en `img/` y se referencian mediante rutas relativas desde los archivos Markdown. Los nombres describen el ejercicio, la vista o la consulta que aparece en cada captura.

Si una imagen no se muestra, comprueba que:

1. El archivo existe dentro de `img/`.
2. La referencia utiliza el formato `img/nombre_del_archivo.png`.
3. El nombre coincide exactamente, incluyendo mayúsculas y minúsculas.
4. El archivo Markdown se está abriendo desde la carpeta `Practica08`.

## Convenciones utilizadas

- Nombres de objetos SQL con el esquema `dbo`.
- Alias explícitos para tablas y columnas.
- `CREATE OR ALTER VIEW` cuando el objeto debe poder ejecutarse varias veces.
- `NOT EXISTS` para cargas incrementales y comprobaciones de ausencia.
- `WITH CHECK OPTION` para limitar modificaciones realizadas a través de vistas.
- `SCHEMABINDING` para proteger vistas frente a cambios estructurales incompatibles.
- Fechas en formato ISO: `YYYY-MM-DD`.
- Bloques SQL documentados con Markdown.

## Comprobaciones útiles

### Verificar la base de datos actual

```sql
SELECT DB_NAME() AS base_de_datos_actual;
```

### Consultar las vistas creadas

```sql
SELECT
    SCHEMA_NAME(v.schema_id) AS esquema,
    v.name AS vista
FROM sys.views AS v
ORDER BY v.name;
```

### Consultar dependencias de una tabla

```sql
SELECT
    referencing_schema_name,
    referencing_entity_name
FROM sys.dm_sql_referencing_entities('dbo.reproducciones', 'OBJECT')
ORDER BY referencing_entity_name;
```

## Notas

- Las salidas mostradas en los Markdown dependen del estado inicial de las bases de datos.
- Si los datos han sido modificados previamente, las cantidades pueden no coincidir con las salidas esperadas.
- Los ejercicios con transacciones deben finalizar con `ROLLBACK` cuando se indique para conservar el estado inicial.
- Power BI no forma parte de los archivos del repositorio; las vistas documentadas representan la capa de acceso preparada para conectarlo.

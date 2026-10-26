# Laboratorio 06: Optimizar el rendimiento de consultas

**Autor:** [Víctor Pérez Martínez]

## Descripción

Este laboratorio analiza y mejora el rendimiento de consultas en una base de datos Azure SQL usando planes de ejecución, índices, DMV y Query Store.

Durante el ejercicio se realizan las siguientes actividades:

- Aprovisionamiento de una base de datos Azure SQL con AdventureWorksLT.
- Creación y carga de la tabla `OrderHistory`.
- Configuración de Query Store.
- Identificación y creación de un índice faltante.
- Análisis de consultas costosas mediante DMV.
- Simulación y corrección de una regresión causada por parameter sniffing.
- Aplicación de una sugerencia de Query Store.
- Identificación y resolución de un bloqueo entre sesiones.
- Limpieza de los objetos creados durante el laboratorio.

## Requisitos

- Suscripción activa de Azure.
- Acceso para crear una base de datos Azure SQL y un servidor SQL.
- SQL Server Management Studio (SSMS).
- Conocimientos básicos de Azure SQL y T-SQL.
- Conexión a Internet para acceder al portal de Azure.

## Cómo abrir el laboratorio

1. Descarga o clona esta carpeta en tu equipo.
2. Abre la carpeta `Lab06` en Visual Studio Code o en otro editor de Markdown.
3. Abre el archivo [`lab06.md`](lab06.md).
4. Sigue las instrucciones en orden desde la sección **1. Aprovisionar una base de datos Azure SQL**.
5. Ejecuta los scripts SQL en SSMS, conectado a la base de datos `AdventureWorksLT`.

También puedes abrir [`lab06.md`](lab06.md) directamente desde el explorador de archivos. Para visualizar correctamente el formato Markdown, se recomienda usar la vista previa de Markdown de Visual Studio Code.

## Estructura del proyecto

```text
Lab06/
├── README.md
├── lab06.md
├── lab06.pdf
└── img/
    ├── aggregation-query-execution-plan.png
    ├── aggregation-query-results.png
    ├── azure-sql-database-overview.png
    ├── azure-sql-review-create.png
    ├── blocked-sessions-dmv.png
    ├── blocking-session-details.png
    ├── cleanup-completed.png
    ├── dmv-top-cpu-queries.png
    ├── missing-index-execution-plan.png
    ├── orderhistory-count-80000.png
    ├── orderhistory-index-seek-plan.png
    ├── pending-orders-results.png
    ├── query-store-forced-plan.png
    └── query-store-read-write-status.png
```

## Organización de las imágenes

Las capturas de pantalla se encuentran en la carpeta `img/`. Sus nombres describen el resultado o la acción que muestran y están referenciadas desde [`lab06.md`](lab06.md).

No es necesario abrir las imágenes manualmente para realizar el laboratorio, pero deben permanecer dentro de `img/` para que los enlaces del documento funcionen correctamente.

## Archivo principal

El contenido completo del laboratorio se encuentra en [`lab06.md`](lab06.md).

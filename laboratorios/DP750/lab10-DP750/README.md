# Laboratorio 10: Pipelines de datos con Azure Databricks

Guía práctica para diseñar e implementar un pipeline de reservas con arquitectura
Medallion (Bronze, Silver y Gold), manejo de errores, parámetros y orquestación
mediante Lakeflow Jobs.

## Autor

Víctor Pérez

## Estructura del proyecto

```text
lab-10/
├── README.md
├── lab10.md
└── img/
    ├── 01-ejercicio-ingesta-bronze.png
    ├── 02-configuracion-catalogo-databricks.png
    ├── 03-generacion-datos-reservas.png
    ├── 04-escritura-tabla-bronze.png
    ├── 05-limpieza-tabla-silver.png
    ├── 06-rendimiento-por-propiedad.png
    ├── 07-rendimiento-por-canal.png
    ├── 08-lectura-segura-tablas.png
    ├── 09-resultado-pipeline.png
    ├── 10-filtro-booking-status.png
    ├── 11-valores-de-tarea.png
    ├── 12-tareas-del-job.png
    ├── 13-notificacion-de-fallo.png
    ├── 14-ejecucion-del-job.png
    └── 15-flujo-condicional-calidad.png
```

## Requisitos

- Suscripción de Azure con un workspace **Azure Databricks Premium**.
- Permisos para crear catálogos y esquemas en Unity Catalog.
- Acceso a un entorno con **Serverless compute** o un clúster disponible.
- Conocimientos básicos de PySpark y Spark SQL.

## Cómo ejecutar el laboratorio

1. Abre `lab10.md` y accede al workspace de Azure Databricks.
2. Importa el notebook oficial desde:
   <https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/10-design-implement-data-pipelines.ipynb>
3. Selecciona **Serverless compute** y ejecuta las celdas en el orden indicado.
4. Completa los retos para crear las tablas Bronze, Silver y Gold.
5. Configura y ejecuta el **Lakeflow Job** siguiendo la Parte 2 de `lab10.md`.

Si el catálogo `hospitality_lab` ya existe o no tienes permisos sobre él,
utiliza un nombre único, por ejemplo `hospitality_lab_victor`, y sustituye ese
nombre en las celdas del notebook.

## Limpieza opcional

Para eliminar los recursos creados en Unity Catalog:

```sql
DROP CATALOG IF EXISTS hospitality_lab CASCADE;
```

Si utilizaste un catálogo personalizado, reemplaza `hospitality_lab` por su
nombre antes de ejecutar la sentencia.

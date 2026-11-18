# Lab 11: Implement Lakeflow Jobs with Azure Databricks

Laboratorio de ingeniería de datos sobre la automatización de un pipeline
Medallion (`Bronze` → `Silver` → `Gold`) mediante Lakeflow Jobs en Azure
Databricks.

## Autor

- **Víctor Pérez Martínez**
- Módulo: Implement Data Engineering Solutions using Azure Databricks (DP-750)

## Contenido del proyecto

```text
lab-11/
├── README.md
├── lab11.md
└── img/
    ├── 01-configuracion-notebook.png
    ├── 02-catalogo-esquemas.png
    ├── 03-volumen-descarga-datos.png
    ├── 04-esquema-carga-cdr.png
    ├── 05-tabla-bronze-escrita.png
    ├── 06-datos-bronze.png
    ├── 07-limpieza-tabla-silver.png
    ├── 08-conteo-registros-silver.png
    ├── 09-agregacion-tabla-gold.png
    ├── 10-finalizacion-task-values.png
    ├── 11-configuracion-job.png
    ├── 12-politica-reintentos.png
    └── 13-ejecucion-job-exitosa.png
```

## Requisitos

- Suscripción de Azure con acceso a un workspace de Azure Databricks.
- Permisos para crear catálogos, esquemas, volúmenes y tablas en Unity Catalog.
- Cómputo **Serverless** habilitado.
- Un SQL warehouse Serverless para la tarea SQL del Job.

## Cómo ejecutar el laboratorio

1. Abrir el workspace de Azure Databricks.
2. Ir a **Workspace**, seleccionar la carpeta de trabajo y usar **Import** →
   **URL**.
3. Importar el notebook oficial:

   ```text
   https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/11-implement-lakeflow-jobs.ipynb
   ```

4. Seleccionar cómputo **Serverless** y ejecutar las celdas del notebook en
   orden.
5. Comprobar la creación del catálogo `telconnect_lab` y de los esquemas
   `bronze`, `silver` y `gold`.
6. Crear el Lakeflow Job `TelConnect CDR Pipeline` con:
   - Tarea `process_cdrs` de tipo Notebook.
   - Parámetro `processing_date` con valor
     `{{job.trigger.time.iso_date}}`.
   - Tarea SQL `summarize_gold` dependiente de `process_cdrs`.
7. Configurar el trigger deseado. El laboratorio muestra un trigger de llegada
   de archivos y una programación diaria a las 02:00 (`Europe/Amsterdam`).
8. Configurar notificaciones de fallo, dos reintentos con intervalo de 60
   segundos y los timeouts indicados en [lab11.md](lab11.md).
9. Ejecutar el Job con **Run now** y revisar el resultado desde **Runs**.

## Resultado esperado

El notebook descarga los CDR, crea las capas Bronze, Silver y Gold, y publica
`gold_row_count` como `taskValue`. La tarea SQL resume la tabla
`telconnect_lab.gold.network_summary`.

## Documentación

La explicación completa, el código de las celdas y las capturas del proceso
están en [lab11.md](lab11.md).

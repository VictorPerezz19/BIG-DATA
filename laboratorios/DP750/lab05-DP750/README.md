# Lab 05 - Govern Unity Catalog Objects

Laboratorio práctico del módulo DP-750 sobre gobierno de datos con
**Unity Catalog** en Azure Databricks. El proyecto documenta la creación de
objetos de datos, el etiquetado de activos, las políticas de retención, el
linaje, la auditoría y la limpieza del entorno.

## Autor

- **Victor Perez**

## Requisitos

- Suscripción de Azure con acceso a un workspace de **Azure Databricks**.
- Metastore de Unity Catalog configurado.
- Permisos para crear y eliminar catálogos, esquemas y tablas.
- Permiso para utilizar un recurso de cómputo **Serverless**.
- Acceso a las vistas de sistema necesarias para las consultas de linaje y
  auditoría:
  - `system.access.table_lineage`
  - `system.access.audit`

> Las consultas de linaje y auditoría pueden devolver
> `INSUFFICIENT_PERMISSIONS` si el usuario no tiene permisos sobre
> `system.access`.

## Ejecución

Este proyecto no es una aplicación ejecutable localmente. Se ejecuta como un
laboratorio SQL en Azure Databricks:

1. Abre un workspace de Azure Databricks.
2. Importa o abre el notebook oficial del laboratorio DP-750.
3. Selecciona un recurso de cómputo Serverless.
4. Ejecuta las celdas en orden.
5. Sustituye `automotive_catalog_victor` por un nombre de catálogo disponible
   si fuera necesario.
6. Revisa las evidencias y resultados documentados en [lab05.md](lab05.md).
7. Ejecuta la sección **Cleanup** al finalizar para eliminar los recursos
   creados.

## Contenido del laboratorio

1. Conexión del notebook a Serverless Compute.
2. Creación del catálogo `automotive_catalog_victor`.
3. Creación del esquema `governance_lab`.
4. Creación y carga de:
   - `customer_registrations`
   - `vehicle_telemetry`
5. Etiquetado de tablas y columnas con metadatos de gobierno.
6. Configuración de retención de datos en Delta Lake.
7. Simulación de una solicitud de supresión GDPR.
8. Ejecución de `VACUUM`.
9. Habilitación de Predictive Optimization.
10. Exploración visual y consulta SQL del linaje y del historial.
11. Consultas de auditoría y permisos.
12. Limpieza del catálogo y del esquema.

## Estructura del proyecto

```text
lab05-DP750/
├── README.md
├── lab05.md
└── img/
    ├── notebook_conectado_computo.png
    ├── catalogo_creado.png
    ├── esquema_tablas_datos_insertados.png
    ├── etiquetas_tabla_configuradas.png
    ├── etiquetas_columnas_pii_aplicadas.png
    ├── verificacion_table_tags.png
    ├── verificacion_column_tags.png
    ├── propiedades_retencion_delta.png
    ├── registros_eliminados_verificacion.png
    ├── vacuum_completado.png
    ├── optimizacion_predictiva.png
    ├── grafo_linaje.png
    ├── historial_tabla_ui.png
    ├── historial_describe_sql.png
    ├── error_permisos_table_lineage.png
    ├── error_permisos_auditoria_accesos.png
    ├── error_permisos_cambios_permisos.png
    ├── error_permisos_resumen_actividad.png
    └── limpieza_recursos.png
```

## Recursos creados

```text
automotive_catalog_victor
└── governance_lab
    ├── customer_registrations
    └── vehicle_telemetry
```

## Documentación y evidencias

La memoria completa del laboratorio, las sentencias SQL y las capturas de
ejecución están disponibles en [lab05.md](lab05.md).

# Lab 12: Desarrollo del ciclo de vida en Azure Databricks

Este proyecto documenta la implementación de prácticas SDLC en Azure Databricks
para un pipeline de procesamiento de pedidos.

## Contenido

- Pruebas unitarias y de integración con `pytest`.
- Configuración de un Declarative Automation Bundle (DAB).
- Validación, planificación, despliegue y verificación mediante Databricks CLI.
- Evidencias visuales organizadas en la carpeta [`img/`](img/).

## Estructura

```text
lab12-DP750/
├── entrega_lab12_databricks_sdlc.md
├── README.md
└── img/
    ├── 01a_importar_notebook.png
    ├── ...
    └── 16_bundle_destroy_opcional.png
```

## Requisitos previos

- Workspace de Azure Databricks Premium.
- Permisos para crear jobs.
- PowerShell.
- Databricks CLI instalada y autenticada.
- Acceso al notebook del curso DP-750.

## Guía de trabajo

Consulta [`entrega_lab12_databricks_sdlc.md`](entrega_lab12_databricks_sdlc.md)
para seguir todos los pasos y consultar las evidencias:

1. Importar el notebook y seleccionar Serverless compute.
2. Ejecutar los ejercicios de pruebas con `pytest`.
3. Crear y configurar el bundle `order-pipeline-bundle`.
4. Validar, planificar y desplegar el bundle en el target `dev`.
5. Verificar el job y sus tareas en Databricks.

## Resultado esperado

El bundle crea un job con dos tareas:

1. `validate-data`
2. `transform-data`, dependiente de `validate-data`

La validación debe finalizar con `Validation OK!` y el despliegue con
`Deployment complete!`.

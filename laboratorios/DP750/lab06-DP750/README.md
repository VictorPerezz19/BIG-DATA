# Lab 06 - Data Modeling with Azure Databricks

Práctica de modelado de datos para **Northbank Financial** usando Azure
Databricks, Unity Catalog y Delta Lake. El laboratorio implementa un modelo
dimensional, una dimensión histórica SCD Tipo 2, Change Data Feed y
recuperación mediante Delta Time Travel.

## Autor

**Victor Pérez**

## Contenido del proyecto

```text
lab06-DP750/
├── README.md
├── lab06.md
└── img/
    ├── 01-creacion-catalogo-esquema-silver.png
    ├── 02-creacion-dim-customer.png
    ├── 03-creacion-fact-transactions.png
    ├── ...
    └── 19-verificacion-montos-restaurados.png
```

- [`lab06.md`](lab06.md): informe técnico con el código SQL/PySpark, pasos y
  evidencias de cada ejercicio.
- [`img/`](img/): capturas de pantalla renombradas según la operación que
  muestran.

## Requisitos

- Workspace de **Azure Databricks** con un clúster activo.
- Unity Catalog habilitado y permisos para crear el catálogo
  `banking_lab` y el esquema `silver`.
- Runtime de Databricks compatible con Delta Lake, Liquid Clustering y Change
  Data Feed.
- Acceso a un notebook de Databricks con celdas Python/PySpark y SQL.

No se necesitan dependencias de Python ni servicios locales adicionales.

## Ejecución

1. Abre o crea un notebook en el workspace de Azure Databricks.
2. Sigue [`lab06.md`](lab06.md) en orden, desde el Ejercicio 1 hasta el
   Ejercicio 4.
3. Ejecuta cada celda de Python/PySpark y SQL en el contexto indicado.
4. Comprueba que se crean `banking_lab.silver.dim_customer` y
   `banking_lab.silver.fact_transactions`.
5. Para reproducir las evidencias, ejecuta las consultas de verificación y
   compáralas con las capturas de [`img/`](img/).

## Funcionalidades implementadas

- Catálogo `banking_lab` y esquema `silver`.
- Tabla `dim_customer` con SCD Tipo 2, identidad, Liquid Clustering y CDF.
- Tabla `fact_transactions` con Liquid Clustering y CDF.
- Carga y actualización de clientes mediante `MERGE` e `INSERT`.
- Auditoría de transacciones con `table_changes`.
- Consulta de versiones históricas y restauración con Delta Time Travel.

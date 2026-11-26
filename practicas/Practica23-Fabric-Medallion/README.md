# Práctica 23

**Autor:** Víctor Pérez Martínez
**Workspace:** `WS-DP600-Lab-VPM` (el nombre `WS-DP600-Lab` ya existía en el tenant, ver [Error 1](docs/registro_errores.md))

> Todas las capturas muestran fecha, hora y perfil.

## Índice
0. Preparación → `img/00_preparacion`
1. Bronze: ingesta → `img/01_bronze`, `notebooks/`
2. Silver: limpieza → `img/02_silver`, `notebooks/`
3. Gold: star schema → `img/03_gold`, `sql/`
4. Procedimientos y SCD tipo 2 → `img/04_procedimientos_scd2`
5. Semantic model y DAX → `img/05_semantic_model`, `dax/`
6. Informe Power BI → `img/06_informe`
7. Pipeline PL_Medallion → `img/07_pipeline`
8. Extra: tres datamarts departamentales → `img/08_extras`, `sql/`
9. Extra: Real-Time Intelligence → `img/08_extras`, `kql/`
10. Conclusiones
- Errores y soluciones → [`docs/registro_errores.md`](docs/registro_errores.md)

## 0. Preparación

### 0.1 Trial y workspace
| Paso | Captura |
|------|---------|
| Error: nombre `WS-DP600-Lab` no disponible | ![](img/00_preparacion/01_error_nombre_workspace.png) |
| Nombre `WS-DP600-Lab-VPM` disponible | ![](img/00_preparacion/02_nombre_disponible.png) |
| Workspace creado | ![](img/00_preparacion/03_workspace_creado.png) |
| Error: tipo Power BI Pro → cambiado a Prueba de Fabric | ![](img/00_preparacion/04_tipo_workspace_prueba_fabric.png) |

### 0.2 Ítems
| Paso | Captura |
|------|---------|
| Nuevo Lakehouse `LH_Bronze` (esquemas desactivados) | ![](img/00_preparacion/05_nuevo_lakehouse_bronze.png) |
| `LH_Bronze` creado | ![](img/00_preparacion/06_lh_bronze_creado.png) |

Creé `LH_Silver` y `WH_Gold` con la misma configuración. Lista final del workspace:

![](img/00_preparacion/07_checkpoint0_workspace_items.png)

## 1. Capa Bronze: ingesta

Notebook `NB_01_Bronze_Ingesta` ([código](notebooks/NB_01_Bronze_Ingesta.py)) con `LH_Bronze` como lakehouse por defecto. La única modificación es que cambio la ruta que usa `WS-DP600-Lab-VPM` (ver [Error 1](docs/registro_errores.md)).

| Paso | Captura |
|------|---------|
| Salida de la ejecución: productos 10, clientes 6, tiendas 3, ventas 1.225 filas | ![](img/01_bronze/08_nb01_salida_ok.png) |
| `Files/raw` con las 4 carpetas | ![](img/01_bronze/09_files_raw_4_carpetas.png) |

Los datos se dejan tal cual llegan (duplicados, nulos, dos formatos de fecha) como es en la capa bronze.

## 2. Capa Silver: limpieza

Notebook `NB_02_Silver_Limpieza` ([código](notebooks/NB_02_Silver_Limpieza.py)) con `LH_Silver` por defecto. Lee los CSV de Bronze (ruta ABFS con `WS-DP600-Lab-VPM`), elimina duplicados y filas `TEST-`, rellena nulos (`Sin subcategoría`, `Sin marca`), convierte las fechas de los dos formatos a `date`, castea a `decimal` y calcula `GrossAmount`/`NetAmount`.

| Paso | Captura |
|------|---------|
| Salida: 4 tablas Delta creadas | ![](img/02_silver/10_nb02_tablas_delta_creadas.png) |
| `Silver ventas: 1200 filas (esperado: 1200)` y nulos de producto corregidos | ![](img/02_silver/11_nb02_ventas_1200_filas.png) |
| Punto de control 2: `LH_Silver` → Tables con 4 tablas | ![](img/02_silver/12_checkpoint2_lh_silver_tablas.png) |

## 3. Capa Gold: star schema en WH_Gold

Scripts en `sql/`: [01_gold_ddl.sql](sql/01_gold_ddl.sql), [02_dim_date.sql](sql/02_dim_date.sql), [03_load_dims.sql](sql/03_load_dims.sql), [04_load_fact.sql](sql/04_load_fact.sql). genero las tablas surrogate con `ROW_NUMBER()` y cada dimensión tiene su miembro desconocido `-1`. Para leer `LH_Silver` desde el warehouse puse (`+ Almacenes`). `Fact_Sales` resuelve las claves con `LEFT JOIN` + `ISNULL(..., -1)` y una consulta que cuenta los lookups fallidos.

| Paso | Captura |
|------|---------|
| Esquema `gold` con las 5 tablas (4 dimensiones + `Fact_Sales`) | ![](img/03_gold/13_gold_ddl_5_tablas.png) |
| `Dim_Date`: 1461 días (2024-2027) + miembro -1 = 1462 filas | ![](img/03_gold/14_dim_date_1462.png) |
| Punto de control 3: Product 10, Store 4, Customer 7 | ![](img/03_gold/15_checkpoint3_dims_10_4_7.png) |
| Punto de control 4: `Fact_Sales` 1200 filas, 0 lookups fallidos | ![](img/03_gold/16_checkpoint4_fact_1200_0_fallidos.png) |
| Restricciones PK/FK `NOT ENFORCED` (5 + 5) y vista `gold.Dim_Order` ([05_constraints_view.sql](sql/05_constraints_view.sql)) | ![](img/03_gold/17_constraints_y_vista_dim_order.png) |

## 4. Procedimientos de carga y SCD

Script [06_stored_procedures.sql](sql/06_stored_procedures.sql): `gold.sp_Load_Dim_Product` (SCD tipo 1 con `MERGE`), `gold.sp_Load_Dim_Customer` (SCD tipo 2: caduca la versión vigente y crea otra) y `gold.sp_Load_Fact_Sales` (recarga completa con lookups). Al ejecutarlos sobre datos sin cambios las cifras se mantienen (10, 7 y 1200), es decir, son idempotentes.

| Paso | Captura |
|------|---------|
| Creación y ejecución de los 3 procedimientos: Product 10, Customer 7, Fact 1200 | ![](img/04_procedimientos_scd2/18_stored_procedures_ok.png) |
| Prueba SCD2: en Silver, Ana García (C001) pasa de Madrid a Zaragoza (celda 5 de `NB_02`) | ![](img/04_procedimientos_scd2/19_silver_c001_zaragoza.png) |
| Punto de control 5: tras `EXEC gold.sp_Load_Dim_Customer`, C001 tiene 2 filas: Madrid caducada (`ValidTo` 2026-11-24, `IsCurrent` 0) y Zaragoza vigente (`ValidTo` NULL, `IsCurrent` 1) | ![](img/04_procedimientos_scd2/20_checkpoint5_scd2_c001_2_filas.png) |

Importante para mi: la celda 5 de `NB_02` es una prueba manual. Cambia a la cliente C001 de Madrid a Zaragoza solo en Silver (Bronze no se toca) para comprobar que el SCD tipo 2 detecta el cambio. Si se vuelve a ejecutar el notebook entero, la celda 4 recarga Silver desde Bronze y C001 vuelve a Madrid, así que el cambio se pierde.

Tras la prueba, C001 tiene dos filas en `Dim_Customer`: la antigua (Madrid, caducada) y la nueva (Zaragoza, vigente, clave 7). `sp_Load_Fact_Sales` busca la clave del cliente con `IsCurrent = 1`, por lo que las ventas de C001 se asignan a la fila vigente (clave 7).

## 5. Modelo semántico SM_Ventas (Direct Lake)

Modelo `SM_Ventas` en modo Direct Lake sobre SQL con las 5 tablas de `WH_Gold`. Para editarlo hay que pasar de "Visualización" a "Edición" (el modelo se convierte al formato de almacenamiento grande). Apliqué los cambios con scripts TMDL, usando `ref table` para no reemplazar las tablas Direct Lake.

| Paso | Captura |
|------|---------|
| Diálogo "Nuevo modelo semántico" desde `WH_Gold` | ![](img/05_semantic_model/21_nuevo_modelo_sm_ventas.png) |
| `SM_Ventas` creado con las 5 tablas | ![](img/05_semantic_model/22_sm_ventas_creado.png) |
| Relaciones ([01_relaciones.tmdl](tmdl/01_relaciones.tmdl)): 4 activas y `Fact_ShipDate` inactiva (rol de fecha de envío, se usa con `USERELATIONSHIP`) | ![](img/05_semantic_model/23_relaciones_estrella.png) |

Medidas y jerarquía:
- [02_medidas_jerarquia.tmdl](tmdl/02_medidas_jerarquia.tmdl): Ventas Netas, Ventas Brutas, Descuento Total, Unidades, Num Pedidos y la jerarquía Categoría > Subcategoría > Producto.
- [03_medidas_derivadas.tmdl](tmdl/03_medidas_derivadas.tmdl): Ticket Medio, % Descuento, Ventas Netas por Envio (`USERELATIONSHIP`), YTD, Año Anterior y Var % vs Año Anterior.
- Marqué Dim_Date como tabla de fechas.
- Las apliqué en dos scripts porque el editor valida cada script contra el modelo ya existente y las medidas derivadas referencian a las base (lo he puesto en el registro de errores).

Validación: mismas cifras en DAX ([04_validacion_medidas.dax](tmdl/04_validacion_medidas.dax)) y en T-SQL ([08_checkpoint7_validacion.sql](sql/08_checkpoint7_validacion.sql)).

| Origen | Captura |
|--------|---------|
| DAX en `SM_Ventas`: 1537141,92 / 1617375,4 / 80233,48 / 3609 / 1200 / 1280,95 / 0,05 | ![](img/05_semantic_model/24_validacion_dax.png) |
| Punto de control 7: T-SQL en `WH_Gold`, mismos valores (ticket medio 1280,951600; descuento 0,049607) | ![](img/05_semantic_model/25_checkpoint7_tsql_vs_dax.png) |

## 6. Informe RPT_Ventas

Informe de tres páginas sobre `SM_Ventas`:

| Página | Contenido | Captura |
|--------|-----------|---------|
| 1 | 4 tarjetas KPI, ventas por mes, ventas por categoría, segmentador de año | ![](img/06_informe/26_informe_pagina1.png) |
| 2 | Matriz y ventas por región | ![](img/06_informe/27_informe_pagina2.png) |
| 3 | Líneas: ventas por fecha de pedido vs. fecha de envío (relación inactiva con `USERELATIONSHIP`) | ![](img/06_informe/28_informe_pagina3.png) |

## 7. Orquestación: pipeline PL_Medallion

Encadena con dependencias "al completar correctamente": `NB_01_Bronze_Ingesta` → `NB_02_Silver_Limpieza` → `SP_Load_Dim_Product` → `SP_Load_Dim_Customer` → `SP_Load_Fact_Sales` → `Refresh_SM_Ventas` → `Email_Notificacion` (Outlook, me avisa en mi cuenta con el correo).

| Origen | Captura |
|--------|---------|
| Primera ejecución: 6 actividades en Correcto | ![](img/07_pipeline/29_pipeline_ejecucion_ok.png) |
| Ejecución final: 7 actividades en Correcto | ![](img/07_pipeline/30_pipeline_7actividades_ok.png) |
| Correo recibido "PL_Medallion completado" | ![](img/07_pipeline/31_correo_recibido.png) |

## 8. Extra: tres "datamarts" departamentales

Fabric ya no permite crear Datamarts. Asi que implemente como tres warehouses departamentales que exponen vistas de solo lectura sobre `WH_Gold`.

| Datamart | Vistas | Script | Captura |
|----------|--------|--------|---------|
| `DM_Ventas` | `ventas.vw_ventas_mensuales`, `ventas.vw_ventas_tienda` | `sql/09_dm_ventas.sql` | ![](img/08_extras/32_dm_ventas.png) |
| `DM_Marketing` | `marketing.vw_clientes_vigentes`, `vw_ventas_cliente`, `vw_ventas_categoria` | `sql/10_dm_marketing.sql` | ![](img/08_extras/33_dm_marketing.png) |
| `DM_Finanzas` | `finanzas.vw_descuentos_anuales`, `finanzas.vw_ingresos_trimestre` | `sql/11_dm_finanzas.sql` | ![](img/08_extras/34_dm_finanzas.png) |

## 9. Extra: Real-Time Intelligence (caso en tiempo real)

Caso análogo al medallion, pero con datos en streaming: estaciones de bicicletas que emiten eventos continuamente.

| Elemento | Nombre | Función |
|---|---|---|
| Eventhouse + base KQL | EH_Ventas_RT | Almacén de eventos de baja latencia |
| Eventstream | ES_Ventas_Stream | Origen de ejemplo *Bicycles* → destino Eventhouse |
| Tabla | bicicletas_rt | BikepointID, Street, Neighbourhood, Latitude, Longitude, No_Bikes, No_Empty_Docks |
| Queryset | EH_Ventas_RT_queryset | Consultas KQL (`kql/12_rti_bicicletas.kql`) |

Consulta final: estaciones, bicis, huecos y eventos por barrio (19 barrios; p. ej. Strand 698 bicis en 10 estaciones, Mile End 625, Chelsea 565).

![Resultados KQL](img/08_extras/35_kql_resultados.png)

Eventstream publicado: origen *Bicycles* → stream `ES_Ventas_Stream` → destino Eventhouse, con vista previa de datos JSON en vivo (BikepointID, Street, Neighbourhood, Latitude...). El destino `e8a48d26-...` es la ingesta directa que creé desde la base KQL y es la que alimenta `bicicletas_rt`. El destino "Eventhouse" con icono de aviso es un resto de la primera configuración (esto lo puse en la incidencia 8 por si se quiere revisar) que no se usa.

![Eventstream](img/08_extras/36_eventstream.png)

## 10. Conclusiones

Este apartado es por asi decirlo un resumen de lo que hice en todo el proyecto.

- Construí una arquitectura medallion en Fabric: Bronze (CSV) → Silver (Delta) → Gold (star schema con SCD tipo 2) → modelo semántico Direct Lake → informe de 3 páginas, orquestado con un pipeline de 7 actividades con aviso por correo.
- Cumplí Los ocho puntos de control y las medidas DAX coinciden con las consultas T-SQL sobre `WH_Gold`.
- Extras: tres warehouses departamentales (los Datamarts están retirados) y un caso de Real-Time Intelligence con Eventstream, Eventhouse y consultas KQL.
- Documente 9 errores/incidencias con causa y solución (`docs/registro_errores.md`). Los más relevantes: nombre de workspace duplicado en el tenant, tipo de capacidad del workspace, relaciones TMDL sin procesar, conexiones sin autenticar en el pipeline y destino sin conectar en el Eventstream.
- Tarjetas: las tarjetas del informe muestran "4 mil" por las unidades de visualización automáticas(deberian ser 3609 pero lo pone redondeado).

## Puntos de control
| # | Esperado | Resultado | Captura |
|---|----------|-----------|---------|
| 0 | 3 ítems + 2 SQL endpoints | ✔ 5 elementos (LH_Bronze, LH_Silver, WH_Gold + 2 endpoints) | `img/00_preparacion/07_checkpoint0_workspace_items.png` |
| 1 | 4 carpetas en Files/raw; ventas 1.225 filas | ✔ 4 carpetas; ventas 1.225 filas | `img/01_bronze/08_...` y `09_...` |
| 2 | 4 tablas Delta; ventas 1.200 filas | ✔ 4 tablas; ventas 1.200 filas | `img/02_silver/11_...` y `12_...` |
| 3 | Product=10, Store=4, Customer=7 | ✔ 10, 4 y 7 | `img/03_gold/15_...` |
| 4 | Fact 1.200 filas, 0 lookups fallidos | ✔ 1200 filas, 0 fallidos | `img/03_gold/16_...` |
| 5 | C001: 2 filas (Madrid/Zaragoza) | ✔ 2 filas, Madrid caducada y Zaragoza vigente | `img/04_procedimientos_scd2/20_...` |
| 6 | 7 actividades en verde | ✔ 7 actividades en Correcto y correo recibido | `img/07_pipeline/30_...` y `31_...` |
| 7 | Medidas DAX = consulta T-SQL | ✔ Mismos valores (netas 1537141,92; brutas 1617375,40; descuento 80233,48; 3609 uds; 1200 pedidos) | `img/05_semantic_model/24_...` y `25_...` |

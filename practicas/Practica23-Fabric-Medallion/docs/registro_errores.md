# Registro de errores

## Error 1 – Nombre de workspace no disponible
- **Causa:** el enunciado pide el nombre `WS-DP600-Lab`, pero los nombres de workspace son únicos en todo el tenant de Tajamar y otro usuario ya lo había creado.
- **Solución:** usar un nombre propio, `WS-DP600-Lab-VPM` (VPM = iniciales). Capturas: error en `img/00_preparacion/01_error_nombre_workspace.png` y nombre disponible en `img/00_preparacion/02_nombre_disponible.png`.

## Error 2 – Lakehouse y Warehouse no aparecen en "Nuevo elemento"
- **Causa:** el workspace se creó con el tipo de licencia **Power BI Pro**, que solo admite elementos de Power BI, no elementos de Fabric.
- **Solución:** cambié el tipo de workspace a **Prueba de Fabric** (capacidad Trial FTL64, región Spain Central). Captura: `img/00_preparacion/04_tipo_workspace_prueba_fabric.png`.
- **Resultado:** aparecen Lakehouse, Warehouse, Cuaderno y Canalización.

## Observación: relaciones TMDL sin procesar en el modelo semántico
- **Mensaje:** "Resolver el error para ver los resultados" al ejecutar la consulta DAX de validación.
- **Causa:** las relaciones se habían creado con un script TMDL y el modelo no se había actualizado después, así que no estaban procesadas.
- **Solución:** actualizar el modelo (reframe de Direct Lake) con el icono "Actualizar ahora" de `SM_Ventas` en la lista del área de trabajo. Tras eso la consulta devolvió los resultados. Captura: `img/05_semantic_model/24_validacion_dax.png`.
- **Nota:** no es un fallo de Fabric; lo dejo como información para tener en cuenta que, tras cambiar relaciones, hay que actualizar el modelo manualmente.

## Observación: medidas dependientes en el mismo script TMDL
- **Causa:** el editor valida cada script contra el modelo existente, y las medidas derivadas referenciaban a medidas que aún no existían (se creaban en el mismo script).
- **Solución:** dividir en dos scripts (medidas base + jerarquía, y después las derivadas). La medida `Var % vs Año Anterior` la hice con `VAR` para no depender de otra medida del mismo script.

## Observación: `ref column` no admite propiedades (TMDL)
- **Mensaje:** "a reference object cannot have any properties".
- **Causa:** se añadieron propiedades a una referencia `ref column` en lugar de a la definición de la columna.
- **Solución:** mover las propiedades a la definición `column` de la tabla.
- **Nota:** al igual que lo anterior, no es un fallo de Fabric, sino un error mío al escribir el script.

## Error 3: visual con "Ventas Netas Año Anterior" sin mostrarse
- **Mensaje:** "No se puede mostrar este objeto visual".
- **Causa probable:** la inteligencia de tiempo necesita una columna de fecha continua/tabla de fechas marcada; el eje era texto (MonthName).
- **Solución:** quitar la medida y usar `Ventas Netas por Envio` (USERELATIONSHIP) en la página 3. Captura: `img/06_informe/28_informe_pagina3.png`.
- **Nota:** lo usé como alternativa para mostrar una comparación visual, ya que con MonthName no funcionaba.

## Error 4: "Error al actualizar las tablas – Internal error" en la actividad de refresco
- **Mensaje:** "Error al actualizar las tablas – Internal error".
- **Causa:** faltaba la conexión (PowerBIDatasets) autenticada.
- **Solución:** crear la conexión iniciando sesión con la cuenta de la organización. Igual para Outlook (conexión creada con inicio de sesión manual). Captura: `img/07_pipeline/30_pipeline_7actividades_ok.png`.

## Incidencia 5: los Datamarts ya no se pueden crear
- **Causa:** los datamarts de Power BI se están retirando en favor de Fabric Warehouse.
- **Solución:** crear tres warehouses departamentales (DM_Ventas, DM_Marketing, DM_Finanzas) con vistas sobre WH_Gold. Capturas: `img/08_extras/32_dm_ventas.png`, `img/08_extras/33_dm_marketing.png` y `img/08_extras/34_dm_finanzas.png`.
- **Nota:** lo hice así para simular lo que es un datamart realmente, aunque no se llame asi.

## Incidencia 6: Eventstream no se publica ("Missing configuration")
- **Mensaje:** "Esta operación necesita una entrada para funcionar".
- **Causa:** el destino (Eventhouse) no estaba conectado al flujo del Eventstream.
- **Solución:** arrastrar desde el conector derecho del flujo hasta el destino y volver a publicar.
- **Captura relacionada:** `img/08_extras/36_eventstream.png`. El aviso que se ve en el destino "Eventhouse" es el resto de la primera configuración, que no se usa; la ingesta funciona por el otro destino.

## Incidencia 7: KQL "Failed to resolve scalar expression named 'Timestamp'"
- **Causa:** la tabla no tiene columna `Timestamp`; el esquema solo trae BikepointID, Street, Neighbourhood, Latitude, Longitude, No_Bikes, No_Empty_Docks.
- **Solución:** comprobar con `| getschema` y usar `ingestion_time()` para la hora de carga. Captura: `img/08_extras/35_kql_resultados.png`.
- **Nota:** la consulta devolvió 0 filas justo tras publicar; tras unos segundos llegó la ingesta y salieron 19 barrios.
# Práctica 3: Ingesta EL de archivos históricos, Azure Blob Storage → ADLS Gen2

**Alumno/a:** Víctor
**Suscripción:** Azure for Students

---

## Contexto y arquitectura

Ingesta **EL (Extract–Load)** de archivos históricos: se copian tal cual (formato **Binary**, sin interpretar columnas ni transformar) desde un Blob Storage estándar (origen) hacia la zona `raw` de un ADLS Gen2 (destino), usando Azure Data Factory con **Managed Identity**.

```
Blob Storage (historico/ventas/*.csv)
        │  Azure Data Factory (Copy, Binary)
        ▼
ADLS Gen2 (datalake/raw/ventas/historico/fecha_carga=.../ejecucion=.../)
```

## Resumen de recursos a crear

| Recurso | Nombre |
|---|---|
| Grupo de recursos | `rg-practica3` |
| Storage origen (Blob estándar) | `stblobpractica3<identificador>` |
| Contenedor origen | `historico` (carpeta `ventas/`) |
| Storage destino (ADLS Gen2) | `stadlspractica3<identificador>` |
| Contenedor destino | `datalake` (`raw/ventas/historico/`) |
| Data Factory | `adf-practica3` |
| Linked Service origen | `ls_blob_historico_practica3` |
| Linked Service destino | `ls_adls_practica3` |
| Dataset origen (Binary) | `ds_blob_historico_ventas_bin` |
| Dataset destino (Binary) | `ds_adls_raw_ventas_bin` |
| Pipeline | `pl_blob_historico_to_adls_raw` |
| Actividad Copy | `cp_ventas_historicas_to_raw` |

---

## Fase 1. Preparar los archivos

Descarga los tres CSV del enlace del enunciado:

- `ventas_2020.csv`
- `ventas_2021.csv`
- `ventas_2022.csv`

📸 **EVIDENCIA 1:** los tres archivos en tu carpeta local (con su tamaño).

![Archivos CSV locales](img/01_archivos_csv_locales.png)

---

## Fase 2. Crear el grupo de recursos

1. Azure Portal → **Resource groups** → **Create**.
2. Resource group: `rg-practica3`. Region: una permitida por la suscripción.
3. **Review + create** → **Create**.

📸 **EVIDENCIA 2:** grupo de recursos `rg-practica3` creado.

![Grupo de recursos creado](img/02_grupo_recursos_creado.png)

---

## Fase 3. Crear Azure Blob Storage como origen

### Paso 3.1 Crear la cuenta
1. **Storage accounts** → **Create**.
2. Configurar:

| Campo | Valor |
|---|---|
| Resource group | `rg-practica3` |
| Storage account name | `stblobpractica3<identificador>` |
| Region | la misma región |
| Performance | Standard |
| Redundancy | LRS |
| Primary service | Azure Blob Storage |

3. Pestaña **Advanced**: dejar **desactivado** *Enable hierarchical namespace* (almacenamiento de objetos estándar, no Data Lake).
4. Acceso de red público desde todas las redes (laboratorio).
5. **Review + create** → **Create**.

📸 **EVIDENCIA 3.1a:** pestaña Advanced con *hierarchical namespace* **desactivado**.

![Storage Blob sin namespace jerárquico](img/03_1a_blob_namespace_jerarquico_desactivado.png)

📸 **EVIDENCIA 3.1b:** cuenta `stblobpractica3...` desplegada.

![Storage Blob desplegado](img/03_1b_storage_blob_desplegado.png)

### Paso 3.2 Crear el contenedor
**Data storage → Containers → + Container**. Name: `historico`; Public access level: Private → **Create**.

📸 **EVIDENCIA 3.2:** contenedor `historico` creado.

![Contenedor historico creado](img/03_2_contenedor_historico_creado.png)

### Paso 3.3 Subir los archivos
1. Abrir `historico`; usar la carpeta virtual `ventas/`.
2. Subir `ventas_2020.csv`, `ventas_2021.csv` y `ventas_2022.csv`.

```
historico/
└── ventas/
    ├── ventas_2020.csv
    ├── ventas_2021.csv
    └── ventas_2022.csv
```

📸 **EVIDENCIA 3.3:** los tres archivos dentro de `historico/ventas/`.

![Archivos en historico/ventas](img/03_3_archivos_en_historico_ventas.png)

---

## Fase 4. Crear ADLS Gen2 como destino

### Paso 4.1 Crear la cuenta
1. **Storage accounts** → **Create**.
2. Configurar:

| Campo | Valor |
|---|---|
| Resource group | `rg-practica3` |
| Storage account name | `stadlspractica3<identificador>` |
| Region | la misma región |
| Performance | Standard |
| Redundancy | LRS |

3. Pestaña **Advanced**: **activar** *Enable hierarchical namespace* (convierte la cuenta en ADLS Gen2).
4. Acceso de red público desde todas las redes (laboratorio).
5. **Review + create** → **Create**.

📸 **EVIDENCIA 4.1a:** pestaña Advanced con *hierarchical namespace* **activado**.

![ADLS con namespace jerárquico](img/04_1a_adls_namespace_jerarquico_activado.png)

📸 **EVIDENCIA 4.1b:** cuenta `stadlspractica3...` desplegada.

![Storage ADLS desplegado](img/04_1b_storage_adls_desplegado.png)

### Paso 4.2 Crear el file system y la estructura
1. **Data storage → Containers → + Container**: crear `datalake`.
2. Dentro, crear:

```
raw/
└── ventas/
    └── historico/
```

ADF creará después las subcarpetas de fecha y ejecución.

📸 **EVIDENCIA 4.2:** estructura `raw/ventas/historico` dentro de `datalake`.

![Estructura raw/ventas/historico](img/04_2_estructura_raw_ventas_historico.png)

---

## Fase 5. Crear Azure Data Factory

1. **Data factories** → **Create**.
2. Configurar: Resource group `rg-practica3`; Name `adf-practica3`; misma región; Version V2; Git configuration: *Configure later*.
3. **Review + create** → **Create**.
4. Al terminar → **Go to resource** → **Launch Studio**.

📸 **EVIDENCIA 5a:** recurso `adf-practica3` desplegado.

![Data Factory desplegado](img/05a_data_factory_desplegado.png)

📸 **EVIDENCIA 5b:** Data Factory Studio abierto.

![Data Factory Studio abierto](img/05b_data_factory_studio_abierto.png)

---

## Fase 6. Autorizar la identidad administrada de ADF

> Un **Linked Service** representa la conexión; la **Managed Identity** es el mecanismo de autenticación que usa esa conexión.

### Paso 6.1 Permiso de lectura en el origen
1. Abrir `stblobpractica3...` → **Access control (IAM)**.
2. **Add → Add role assignment** → rol **Storage Blob Data Reader**.
3. Members: **Managed identity** → tipo *Data Factory* → seleccionar `adf-practica3`.
4. **Review + assign**.

📸 **EVIDENCIA 6.1:** asignación del rol *Storage Blob Data Reader* sobre el storage de origen.

![Rol Storage Blob Data Reader en origen](img/06_1_rol_blob_data_reader_origen.png)

### Paso 6.2 Permiso de escritura en el destino
1. Abrir `stadlspractica3...` → **Access control (IAM)**.
2. Añadir el rol **Storage Blob Data Contributor** asignado a la managed identity de `adf-practica3`.
3. Esperar 1–5 minutos a que se propaguen los permisos.

📸 **EVIDENCIA 6.2:** asignación del rol *Storage Blob Data Contributor* sobre el storage de destino.

![Rol Storage Blob Data Contributor en destino](img/06_2_rol_blob_data_contributor_destino.png)

> **Nota:** en el laboratorio la asignación es a nivel de cuenta. En producción se limitaría al contenedor o directorio necesario y se complementaría con ACL de ADLS Gen2.

---

## Fase 7. Linked Service del Blob Storage de origen

ADF Studio → **Manage → Linked services → New → Azure Blob Storage → Continue**.

| Campo | Valor |
|---|---|
| Name | `ls_blob_historico_practica3` |
| Authentication type | System-assigned managed identity |
| Account selection method | From Azure subscription |
| Azure subscription | la del curso |
| Storage account name | `stblobpractica3...` |

**Test connection** → *Connection successful* → **Create**.

📸 **EVIDENCIA 7:** configuración con *Connection successful*.

![Linked Service Blob con conexión correcta](img/07_linked_service_blob_connection_successful.png)

---

## Fase 8. Linked Service de ADLS Gen2

**Manage → Linked services → New → Azure Data Lake Storage Gen2 → Continue**.

| Campo | Valor |
|---|---|
| Name | `ls_adls_practica3` |
| Authentication type | System-assigned managed identity |
| Account selection method | From Azure subscription |
| Azure subscription | la del curso |
| Storage account name | `stadlspractica3...` |

**Test connection** → **Create**.

📸 **EVIDENCIA 8:** configuración con *Connection successful*.

![Linked Service ADLS con conexión correcta](img/08_linked_service_adls_connection_successful.png)

---

## Fase 9. Dataset Binary de origen

Se usa **Binary** para que ADF copie los bytes sin analizarlos ni reescribirlos.

**Author → Datasets → New dataset → Azure Blob Storage → Binary**.

| Campo | Valor |
|---|---|
| Name | `ds_blob_historico_ventas_bin` |
| Linked service | `ls_blob_historico_practica3` |
| Container | `historico` |
| Directory | `ventas` |
| File | vacío |

Comprobar con el botón **Browse** que se llega a los archivos. **Validate all** → **Publish all**. No se importa esquema (Binary no interpreta columnas).

📸 **EVIDENCIA 9a:** propiedades del dataset.

![Dataset Binary de origen](img/09a_dataset_binary_origen.png)

📸 **EVIDENCIA 9b:** navegación con *Browse* mostrando los archivos.

![Browse de archivos de origen](img/09b_browse_archivos_origen.png)

---

## Fase 10. Dataset Binary de destino

**Author → Datasets → New dataset → Azure Data Lake Storage Gen2 → Binary**.

| Campo | Valor |
|---|---|
| Name | `ds_adls_raw_ventas_bin` |
| Linked service | `ls_adls_practica3` |
| File system | `datalake` |

**Parameters:**

| Name | Type | Default value |
|---|---|---|
| `pDirectorio` | String | `raw/ventas/historico` |

**Connection:** Directory con contenido dinámico:
```
@dataset().pDirectorio
```
Nombre de archivo vacío (se conserva el del origen). **Validate all** → **Publish all**.

📸 **EVIDENCIA 10a:** propiedades del dataset.

![Dataset Binary de destino](img/10a_dataset_binary_destino.png)

📸 **EVIDENCIA 10b:** parámetro `pDirectorio` y pestaña Connection.

![Parámetro pDirectorio y conexión](img/10b_parametro_pDirectorio_connection.png)

---

## Fase 11. Crear el pipeline

### Paso 11.1 Pipeline
**Author → Pipelines → New pipeline**. Nombre: `pl_blob_historico_to_adls_raw`.

### Paso 11.2 Actividad Copy
Arrastrar **Copy data** al lienzo; nombre: `cp_ventas_historicas_to_raw`.

### Paso 11.3 Source
- Source dataset: `ds_blob_historico_ventas_bin`
- File path type: **Wildcard file path**
- Wildcard folder path: vacío (el dataset ya apunta a `ventas/`; si la interfaz lo exige, usar `ventas`)
- Wildcard file name: `ventas_*.csv`
- Recursive: desactivado
- Delete files after completion: desactivado

### Paso 11.4 Sink
- Sink dataset: `ds_adls_raw_ventas_bin`
- `pDirectorio` (Add dynamic content):

```
@concat(
  'raw/ventas/historico/fecha_carga=',
  formatDateTime(utcNow(),'yyyy-MM-dd'),
  '/ejecucion=',
  formatDateTime(utcNow(),'yyyyMMdd_HHmmss')
)
```

- Copy behavior: **Preserve hierarchy**
- Staging desactivado (pestaña Settings)

Resultado esperado:
```
datalake/
└── raw/
    └── ventas/
        └── historico/
            └── fecha_carga=AAAA-MM-DD/
                └── ejecucion=AAAAMMDD_HHMMSS/
                    ├── ventas_2020.csv
                    ├── ventas_2021.csv
                    └── ventas_2022.csv
```

### Paso 11.5 Mapping
En una copia Binary **no existe mapeo de columnas**; esa ausencia confirma que no se transforman los datos.

📸 **EVIDENCIA 11a:** pipeline con la actividad Copy en el lienzo.

![Pipeline con actividad Copy](img/11a_pipeline_actividad_copy.png)

📸 **EVIDENCIA 11b:** pestaña Source (wildcard `ventas_*.csv`).

![Source con wildcard de ventas](img/11b_source_wildcard_ventas.png)

📸 **EVIDENCIA 11c:** pestaña Sink con el contenido dinámico y *Preserve hierarchy*.

![Sink con contenido dinámico](img/11c_sink_contenido_dinamico.png)

---

## Fase 12. Validar y ejecutar en modo Debug

1. **Validate all** y corregir errores.
2. **Debug** y esperar a *Status: Succeeded*.
3. Abrir el **Output** de la actividad Copy y revisar (referencia del enunciado):

| Métrica | Esperado | Obtenido |
|---|---|---|
| `filesRead` | 3 | ____ |
| `filesWritten` | 3 | ____ |
| `dataRead` | 43627 | ____ |
| `dataWritten` | 43627 | ____ |
| `errors` | `[]` | ____ |

> Una copia Binary no muestra *Rows read / Rows copied* porque ADF no interpreta filas.

📸 **EVIDENCIA 12a:** ejecución Debug con *Succeeded*.

![Debug con estado Succeeded](img/12a_debug_succeeded.png)

📸 **EVIDENCIA 12b:** Output de la actividad Copy (filesRead, filesWritten, dataRead, dataWritten).

![Métricas de salida de Copy](img/12b_copy_output_metricas.png)

---

## Fase 13. Publicar

**Publish all** → revisar los cambios pendientes → **Publish**. Se guardan pipeline, datasets y Linked Services como versión desplegada.

📸 **EVIDENCIA 13:** publicación correcta.

![Publicación correcta](img/13_publicacion_correcta.png)

---

## Fase 14. Verificar los archivos en ADLS Gen2

1. Abrir `stadlspractica3...` → **Storage browser**.
2. Navegar a `datalake/raw/ventas/historico/fecha_carga=AAAA-MM-DD/ejecucion=AAAAMMDD_HHMMSS/`.
3. Comprobar que existen `ventas_2020.csv`, `ventas_2021.csv` y `ventas_2022.csv`.
4. Descargar o abrir uno y verificar:
   - se conserva la cabecera;
   - hay **60 registros** de datos (según el enunciado);
   - las fechas corresponden al año del archivo;
   - no se han añadido ni eliminado columnas;
   - los nombres de archivo no han cambiado.

📸 **EVIDENCIA 14a:** ruta con los tres archivos.

![Archivos en el destino ADLS](img/14a_archivos_destino_adls.png)

📸 **EVIDENCIA 14b:** contenido de uno de los CSV (cabecera y filas).

![Contenido del CSV en destino](img/14b_contenido_csv_destino.png)

### Validación origen ↔ destino

| Comprobación | Esperado | Resultado obtenido |
|---|---|---|
| Archivos en el origen (`historico/ventas/`) | 3 | ____ |
| Archivos en el destino | 3 | ____ |
| Tamaño total origen = destino (bytes) | iguales | ____ |
| Registros de datos por archivo | 60 | ____ |
| Cabecera conservada | Sí | ____ |

---

## Fase 15. Ejecutar como carga histórica

Es una carga histórica **puntual**, así que se lanza manualmente:

1. Abrir el pipeline publicado.
2. **Add trigger → Trigger now**.
3. Confirmar la ejecución.

No hace falta un trigger diario para tres archivos estáticos. Si llegaran nuevos históricos, se podría añadir un trigger programado, un trigger basado en eventos de Blob Storage, un proceso de archivo/cuarentena o una tabla de control de archivos ya procesados.

📸 **EVIDENCIA 15a:** menú *Add trigger → Trigger now*.

![Menú Trigger now](img/15a_trigger_now.png)

📸 **EVIDENCIA 15b:** confirmación de la ejecución.

![Confirmación de ejecución](img/15b_confirmacion_ejecucion.png)

---

## Fase 16. Monitorización

1. **Monitor → Pipeline runs**.
2. Pestaña **Triggered** (ejecuciones por *Trigger now* o trigger). La pestaña **Debug** muestra solo las de prueba.
3. Localizar `pl_blob_historico_to_adls_raw` y abrir la actividad `cp_ventas_historicas_to_raw`.
4. Revisar: Status, Files read, Files written, Data read, Data written, Duration, Throughput (**Details** / **Output**).

📸 **EVIDENCIA 16a:** Pipeline runs → Triggered con *Succeeded*.

![Pipeline runs Triggered con Succeeded](img/16a_pipeline_runs_triggered_succeeded.png)

📸 **EVIDENCIA 16b:** Details u Output de `cp_ventas_historicas_to_raw`.

![Monitorización y salida de Copy](img/16b_monitorizacion_copy_output.png)

---

## Conclusiones y observaciones

- **Dificultades encontradas / errores resueltos:**
  - Se añadieron sufijos identificativos (`victor`) en las cuentas de almacenamiento (`stblobpractica3victor`, `stadlspractica3victor`) y en Data Factory (`adf-practica3-victor`) para evitar colisiones de nombres globales en Azure.
  - Se configuró correctamente la autenticación sin credenciales explícitas mediante System-Assigned Managed Identity, asignando el rol *Storage Blob Data Reader* en el origen y *Storage Blob Data Contributor* en el destino con el principio de mínimo privilegio.
  - Se utilizó el formato *Binary* tanto en origen como en destino junto con la expresión dinámica de particionado por `fecha_carga` y `ejecucion` para garantizar una copia bit a bit idempotente sin sobrescrituras.

- **Por qué formato Binary:** la ingesta es EL, no hay transformación. Binary copia los bytes tal cual, conserva el nombre y el contenido, y no depende del esquema de los CSV.

- **Estructura de la zona `raw`:** `fecha_carga=` y `ejecucion=` permiten conservar cada carga por separado y reejecutar sin sobrescribir.

- **Seguridad:** ambos Linked Services usan **Managed Identity**, sin claves en el pipeline: *Storage Blob Data Reader* en el origen (solo lectura) y *Storage Blob Data Contributor* en el destino (escritura). Es mínimo privilegio por recurso; en producción se afinaría a contenedor/directorio y ACL.

- **Carga puntual vs. recurrente:** se usa *Trigger now* porque son tres archivos estáticos.

---

## Anexo. Lista de comprobación final

- [ ] Grupo de recursos `rg-practica3`
- [ ] Storage de origen **sin** namespace jerárquico, contenedor `historico`, 3 CSV en `ventas/`
- [ ] Storage de destino **con** namespace jerárquico, contenedor `datalake`, carpetas `raw/ventas/historico`
- [ ] Data Factory `adf-practica3`
- [ ] Roles: *Storage Blob Data Reader* (origen) y *Storage Blob Data Contributor* (destino) para la identidad de ADF
- [ ] Linked Services `ls_blob_historico_practica3` y `ls_adls_practica3` con *Connection successful*
- [ ] Datasets Binary de origen y destino publicados
- [ ] Pipeline `pl_blob_historico_to_adls_raw`: Debug *Succeeded* (3 leídos / 3 escritos) y publicado
- [ ] Archivos verificados en `fecha_carga=.../ejecucion=.../`
- [ ] Ejecución con *Trigger now* revisada en Monitor → Triggered
- [ ] Todas las capturas pegadas

# Práctica 2: Azure Cosmos DB for NoSQL → Azure Data Factory → ADLS Gen2

**Alumno/a:** Víctor
**Suscripción:** Azure for Students

---

## Resumen de recursos a crear

| Recurso | Nombre |
|---|---|
| Grupo de recursos | `rg-practica2` |
| Cuenta Cosmos DB (NoSQL) | `cosmos-practica2-victor` |
| Base de datos / Contenedor | `db-eventos` / `eventos` |
| Clave de partición | `/usuario_id` |
| Cuenta de almacenamiento (ADLS Gen2) | `storagepractica2victor` |
| Contenedor ADLS | `datalake` |
| Data Factory | `adf-practica2-victor` |
| Linked Service Cosmos | `ls_cosmos_eventos` |
| Linked Service ADLS | `ls_adls_practica2` |
| Dataset origen | `ds_cosmos_eventos` |
| Dataset destino | `ds_adls_raw_eventos_json` |
| Pipeline | `pl_cosmos_eventos_to_adls_raw` |
| Actividad Copy | `cp_eventos_to_raw` |
| Trigger | `trg_diario_eventos` |

---

## Modelo documental (conceptos de la práctica)

```
Cuenta Cosmos DB
└── Base de datos: db-eventos
    └── Contenedor: eventos
        └── Documentos JSON
```

- **Granularidad:** un documento = un evento producido por un usuario en un instante (`Usuario 1 ─── N Eventos`).
- **Clave de partición `/usuario_id`:** todos los documentos tienen `usuario_id`, hay varios usuarios (distribuye la carga) y permite consultar la actividad de un usuario.
- **Esquema flexible:** todos los documentos comparten `id`, `usuario_id`, `evento`, `pagina`, `fecha`, `dispositivo`, `navegador`, `canal`; otros campos (`importe`, `termino`, `error`, `contexto`, `campania`, `red_social`…) aparecen solo cuando hacen falta.
- **Fechas:** se guardan como texto ISO 8601 (`2024-01-10T10:00:00Z`) porque JSON no tiene tipo fecha nativo.

---

## Fase 1. Crear Azure Cosmos DB for NoSQL

### Paso 1.1 Crear el grupo de recursos
1. Azure Portal → **Resource groups** → **Create**.
2. Nombre: `rg-practica2`. Región: una permitida por la suscripción.
3. **Review + create** → **Create**.

📸 **EVIDENCIA 1.1:** grupo de recursos `rg-practica2` creado.

![Grupo de recursos creado](img/01-grupo-recursos-creado.png)

### Paso 1.2 Crear la cuenta de Cosmos DB
1. Buscar **Azure Cosmos DB** → **Create**.
2. Elegir la API **Azure Cosmos DB for NoSQL** (no MongoDB, Cassandra, Gremlin ni Table) → **Create**.

### Paso 1.3 Configurar la cuenta

| Campo | Valor |
|---|---|
| Workload type | Learning |
| Subscription | Azure for Students |
| Resource group | `rg-practica2` |
| Account name | `cosmos-practica2-victor` |
| Location | la misma región de la práctica |
| Availability Zones | Disable |
| Capacity mode | Provisioned throughput |
| Apply Free Tier Discount | Apply |
| Limit total account throughput | Activado |

- **Next: Global Distribution:** dejar ambas opciones desactivadas (Multi-region Writes no es necesario).
- **Next: Networking:** Connectivity method *All networks*; Connection security *TLS 1.2*.
- **Next: Backup Policy** → **Security** → **Review + create** → **Create**.

📸 **EVIDENCIA 1.3a:** pestaña Basics con la configuración.

![Configuración Basics de Cosmos DB](img/02-cosmos-db-basics.png)

📸 **EVIDENCIA 1.3b:** Global Distribution y Networking.

![Global Distribution y Networking de Cosmos DB](img/03-cosmos-db-global-distribution-networking.png)

📸 **EVIDENCIA 1.3c:** cuenta `cosmos-practica2-victor` desplegada.

![Cuenta Cosmos DB desplegada](img/04-cosmos-db-cuenta-desplegada.png)

---

## Fase 2. Crear el modelo documental

### Paso 2.1 Crear la base de datos y el contenedor
1. Abrir Cosmos DB → **Data Explorer** → **New Container**.
2. Configurar:

| Campo | Valor |
|---|---|
| Database id | Create new → `db-eventos` |
| Container id | `eventos` |
| Partition key | `/usuario_id` (con la barra inicial) |
| Container throughput | Manual |
| RU/s | 400 |
| Unique keys | no añadir |
| Analytical store | Desactivado |

3. No añadir clave de partición jerárquica. **OK**.

📸 **EVIDENCIA 2.1a:** formulario New Container configurado.

![Formulario New Container configurado](img/05-cosmos-db-nuevo-contenedor-configurado.png)

📸 **EVIDENCIA 2.1b:** `db-eventos` → `eventos` visible en Data Explorer.

![Contenedor eventos visible en Data Explorer](img/07-db-eventos-contenedor-eventos.png)

### Paso 2.2 Preparar los documentos de ejemplo
Crear en local el archivo [`eventos_web.json`](json/eventos_web.json) con el contenido del **Anexo A** (30 documentos).

📸 **EVIDENCIA 2.2:** archivo `eventos_web.json` abierto (por ejemplo en VS Code).

![Archivo eventos_web.json abierto en el editor](img/06-eventos-web-json-abierto.png)

### Paso 2.3 Cargar los documentos
1. Data Explorer → `db-eventos` → `eventos` → **Items**.
2. **Upload Item** → elegir `eventos_web.json` → **Upload**.
3. Esperar y pulsar **Refresh**. Resultado esperado: **30 items**.

📸 **EVIDENCIA 2.3a:** diálogo de Upload Item con el archivo.

![Diálogo Upload Item con eventos_web.json](img/08-upload-item-eventos-web-json.png)

📸 **EVIDENCIA 2.3b:** 30 items cargados en el contenedor.

![30 items cargados en el contenedor Cosmos DB](img/09-cosmos-db-30-items-cargados.png)

### Paso 2.4 Validar la carga
En Data Explorer → **New SQL Query**. Ejecuta cada consulta y captura el resultado.

**Comprobación 1. Total de documentos** (esperado: 30)
```sql
SELECT VALUE COUNT(1)
FROM c
```
📸 **EVIDENCIA 2.4.1:**

![Consulta SQL que cuenta el total de documentos](img/10-consulta-total-documentos.png)

**Comprobación 2. Mostrar documentos**
```sql
SELECT *
FROM c
```
📸 **EVIDENCIA 2.4.2:**

![Consulta SQL que muestra los documentos](img/11-consulta-mostrar-documentos.png)

**Comprobación 3. Un usuario** (esperado: 4 eventos de `u001`)
```sql
SELECT *
FROM c
WHERE c.usuario_id = "u001"
```
📸 **EVIDENCIA 2.4.3:**

![Consulta SQL de los eventos del usuario u001](img/12-consulta-eventos-u001.png)

**Comprobación 4. Clics**
```sql
SELECT
    c.id,
    c.usuario_id,
    c.pagina,
    c.fecha,
    c.producto_id
FROM c
WHERE c.evento = "click"
```
📸 **EVIDENCIA 2.4.4:**

![Consulta SQL de los eventos de tipo clic](img/13-consulta-clics.png)

**Comprobación 5. Conteo por tipo de evento**
```sql
SELECT
    c.evento,
    COUNT(1) AS numero_eventos
FROM c
GROUP BY c.evento
```
📸 **EVIDENCIA 2.4.5:**

![Consulta SQL con el conteo por tipo de evento](img/14-consulta-conteo-tipos-evento.png)

**Comprobación 6. Campos opcionales** (demuestra el esquema flexible)
```sql
SELECT
    c.id,
    c.evento,
    c.campania,
    c.error,
    c.contexto,
    c.importe
FROM c
WHERE
    IS_DEFINED(c.campania)
    OR IS_DEFINED(c.error)
    OR IS_DEFINED(c.contexto)
    OR IS_DEFINED(c.importe)
```
📸 **EVIDENCIA 2.4.6:**

![Consulta SQL de campos opcionales del esquema flexible](img/15-consulta-campos-opcionales.png)

**Comprobación 7. Fechas ISO 8601**
```sql
SELECT VALUE c.fecha
FROM c
WHERE IS_DEFINED(c.fecha)
ORDER BY c.fecha ASC
```
📸 **EVIDENCIA 2.4.7:**

![Consulta SQL de fechas en formato ISO 8601](img/16-consulta-fechas-iso8601.png)

---

## Fase 3. Crear Azure Data Lake Storage Gen2

### Paso 3.1 Crear la cuenta de almacenamiento
1. Buscar **Storage accounts** → **Create**.
2. Configurar: Resource group `rg-practica2`; nombre `storagepractica2victor`; misma región; Primary service *Azure Blob Storage or Azure Data Lake Storage Gen2*; Performance *Standard*; Redundancy *LRS*.
3. Pestaña **Advanced**: activar **Enable hierarchical namespace**. SFTP: Disabled; NFS v3: Disabled; Access tier: Hot.
4. **Review + create** → **Create** → **Go to resource**.

📸 **EVIDENCIA 3.1a:** pestaña Advanced con *hierarchical namespace* activado.

![Configuración Advanced con hierarchical namespace activado](img/17-adls-advanced-hierarchical-namespace.png)

📸 **EVIDENCIA 3.1b:** cuenta `storagepractica2victor` desplegada.

![Cuenta ADLS Gen2 desplegada](img/18-adls-cuenta-desplegada.png)

### Paso 3.2 Crear el contenedor
**Storage browser → Blob containers → Add container**. Name: `datalake`; Anonymous access level: Private → **Create**.

📸 **EVIDENCIA 3.2:** contenedor `datalake` creado.

![Contenedor datalake creado](img/19-adls-contenedor-datalake.png)

### Paso 3.3 Crear la estructura inicial
Dentro de `datalake`, crear el directorio `raw` y dentro de él `eventos`.

```
datalake/
└── raw/
    └── eventos/
```

📸 **EVIDENCIA 3.3:** estructura `raw/eventos` visible.

![Estructura raw/eventos creada en datalake](img/20-adls-estructura-raw-eventos.png)

---

## Fase 4. Crear Azure Data Factory

1. Buscar **Data factories** → **Create** (V2).
2. Resource group `rg-practica2`; nombre `adf-practica2-victor`; misma región; versión V2. Sin Git.
3. **Review + create** → **Create** → **Go to resource** → **Launch Studio**.

📸 **EVIDENCIA 4.1:** recurso `adf-practica2-victor` desplegado.

![Recurso Data Factory desplegado](img/21-adf-cuenta-desplegada.png)

📸 **EVIDENCIA 4.2:** Data Factory Studio abierto.

![Azure Data Factory Studio abierto](img/22-adf-studio-abierto.png)

---

## Fase 5. Autorizar a Data Factory sobre ADLS Gen2

1. En otra pestaña, abrir `storagepractica2victor` → **Access control (IAM)**.
2. **Add → Add role assignment**.
3. Rol: **Storage Blob Data Contributor** → Next.
4. Assign access to: **Managed identity** → **Select members**:
   - Managed identity: Data factory
   - Select: `adf-practica2-victor`
5. **Select** → **Next** → **Review + assign** (dos veces).
6. Esperar 1–2 minutos a que se propague.

📸 **EVIDENCIA 5.1:** asignación del rol configurada.

![Asignación de rol Storage Blob Data Contributor configurada](img/23-adls-asignacion-rol-data-contributor.png)

📸 **EVIDENCIA 5.2:** `adf-practica2-victor` con el rol *Storage Blob Data Contributor* en Role assignments.

![Role assignment de Data Factory sobre ADLS](img/24-adf-role-assignment-data-contributor.png)

> **Nota de producción:** en lugar de un rol amplio sobre toda la cuenta, se aplicaría mínimo privilegio con ACL de ADLS Gen2: `datalake/` → Execute; `datalake/raw/` → Execute; `datalake/raw/eventos/` → Read + Write + Execute (más una ACL por defecto para que los nuevos archivos hereden los permisos).

---

## Fase 6. Linked Service de Azure Cosmos DB

### Paso 6.1 Abrir Linked Services
ADF Studio → **Manage → Linked services → New** → buscar **Azure Cosmos DB for NoSQL** (no el de MongoDB) → **Continue**.

### Paso 6.2 Localizar la clave
En el portal: cuenta Cosmos DB → **Keys** → ubicar URI y PRIMARY KEY.
⚠️ No compartas ni captures la clave.

📸 **EVIDENCIA 6.2:** pantalla Keys **con la clave tapada u ocultada**.

![Pantalla Keys de Cosmos DB con la clave ocultada](img/25-cosmos-db-key-configuracion-oculta.png)

### Paso 6.3 Configurar

| Campo | Valor |
|---|---|
| Name | `ls_cosmos_eventos` |
| Integration runtime | AutoResolveIntegrationRuntime |
| Authentication type | Account key |
| Account selection method | From Azure subscription |
| Azure subscription | la del curso |
| Cosmos DB account name | `cosmos-practica2-victor` |
| Database name | `db-eventos` |

**Test connection** → *Connection successful* → **Create**.

📸 **EVIDENCIA 6.3:** configuración con *Connection successful* (sin mostrar la clave).

![Linked Service Cosmos DB con Connection successful](img/26-linked-service-cosmos-conexion-exitosa.png)

---

## Fase 7. Linked Service de ADLS Gen2

**Manage → Linked services → New → Azure Data Lake Storage Gen2 → Continue**.

| Campo | Valor |
|---|---|
| Name | `ls_adls_practica2` |
| Authentication type | System-assigned managed identity |
| Account selection method | From Azure subscription |
| Azure subscription | la del curso |
| Storage account name | `storagepractica2victor` |
| Test connection | To linked service |

**Test connection** → *Connection successful* → **Create** → **Validate all** → **Publish all**.

📸 **EVIDENCIA 7a:** configuración con *Connection successful*.

![Linked Service ADLS con managed identity y Connection successful](img/27-linked-service-adls-configuracion-conexion-exitosa.png)

📸 **EVIDENCIA 7b:** publicación correcta y los dos Linked Services listados.

![Linked Services publicados en Data Factory](img/28-linked-services-publicados.png)

---

## Fase 8. Dataset de origen

**Author → Datasets → New dataset → Azure Cosmos DB for NoSQL → Continue**.

| Campo | Valor |
|---|---|
| Name | `ds_cosmos_eventos` |
| Linked service | `ls_cosmos_eventos` |
| Container | `eventos` |
| Import schema | **None** |

*Import schema = None* porque Cosmos DB es documental y los eventos tienen campos distintos; se copian los documentos tal cual, sin esquema fijo.

Después: **Preview data** (pueden aparecer `_ts`, `_etag`, etc.: son metadatos del sistema, no campos del evento) → **Validate all** → **Publish all**.

📸 **EVIDENCIA 8a:** propiedades del dataset.

![Propiedades del dataset de origen Cosmos DB](img/29-dataset-cosmos-propiedades.png)

📸 **EVIDENCIA 8b:** *Preview data* con documentos.

![Preview data del dataset Cosmos DB](img/30-dataset-cosmos-preview-data.png)

📸 **EVIDENCIA 8c:** publicación correcta.

![Publicación correcta del dataset Cosmos DB](img/31-dataset-cosmos-publicacion.png)

---

## Fase 9. Dataset de destino (JSON en ADLS Gen2)

### Paso 9.1 Crear el dataset
**Author → Datasets → New dataset → Azure Data Lake Storage Gen2 → JSON → Continue**.

| Campo | Valor |
|---|---|
| Name | `ds_adls_raw_eventos_json` |
| Linked service | `ls_adls_practica2` |
| File system | `datalake` |
| Directory / File | vacíos |
| Import schema | None |

### Paso 9.2 Parámetros (pestaña Parameters)

| Nombre | Tipo |
|---|---|
| `pDirectorio` | String |
| `pArchivo` | String |

### Paso 9.3 Parametrizar la ruta (pestaña Connection)
```
Directory: @dataset().pDirectorio
File name: @dataset().pArchivo
```
**Validate all** → **Publish all**.

📸 **EVIDENCIA 9a:** propiedades del dataset.

![Propiedades del dataset destino ADLS JSON](img/32-dataset-adls-propiedades.png)

📸 **EVIDENCIA 9b:** parámetros `pDirectorio` y `pArchivo`.

![Parámetros pDirectorio y pArchivo del dataset](img/33-dataset-adls-parametros.png)

📸 **EVIDENCIA 9c:** pestaña Connection con el contenido dinámico.

![Connection del dataset con el parámetro pDirectorio](img/34-dataset-adls-connection-directorio.png)
![Connection del dataset con el parámetro pArchivo](img/35-dataset-adls-connection-archivo.png)

---

## Fase 10. Crear el pipeline

### Paso 10.1 Pipeline y actividad Copy
1. **Author → Pipelines → New pipeline**. Nombre: `pl_cosmos_eventos_to_adls_raw`.
2. Arrastrar **Copy data** al lienzo; en General, nombre: `cp_eventos_to_raw`.

### Paso 10.2 Source
- Source dataset: `ds_cosmos_eventos`
- Se lee el contenedor completo (sin consulta personalizada).
- Pulsar **Preview data** para verificar.
- La propiedad `detectDatetime` (por defecto `true`) interpreta fechas automáticamente; en `raw` interesa conservar `"fecha"` como cadena.

### Paso 10.3 Sink
- Sink dataset: `ds_adls_raw_eventos_json`
- `pDirectorio`:
```
@concat(
    'raw/eventos/fecha_carga=',
    formatDateTime(utcNow(),'yyyy-MM-dd')
)
```
- `pArchivo`:
```
@concat(
    'eventos_',
    formatDateTime(utcNow(),'yyyyMMdd_HHmmss'),
    '.json'
)
```
- **File pattern: Set of objects** (un documento por línea).

### Paso 10.4 Mapping
No definir mapeo explícito: sin renombrar, eliminar ni convertir tipos (esquema flexible).

### Paso 10.5 Validar y ejecutar
**Validate** → **Debug** → *Status: Succeeded* → abrir el Output de Copy y comprobar `rowsRead: 30`, `rowsCopied: 30`, `filesWritten: 1`.
Después: **Validate all** → **Publish all** → **Publish**.

📸 **EVIDENCIA 10a:** pipeline con la actividad Copy en el lienzo.

![Pipeline Copy data con la actividad en el lienzo](img/36-pipeline-copy-data-lienzo.png)

📸 **EVIDENCIA 10b:** pestaña Source (con Preview data).

![Pestaña Source con Preview data](img/37-pipeline-copy-source-preview.png)

📸 **EVIDENCIA 10c:** pestaña Sink con los parámetros dinámicos y *Set of objects*.

![Pestaña Sink con ruta dinámica y Set of objects](img/38-pipeline-copy-sink-parametros-json.png)

📸 **EVIDENCIA 10d:** pestaña Mapping (sin mapeo).

![Pestaña Mapping sin mapeo explícito](img/39-pipeline-copy-mapping-sin-mapeo.png)

📸 **EVIDENCIA 10e:** ejecución Debug con *Succeeded*.

![Ejecución Debug de la actividad Copy con Succeeded](img/40-pipeline-copy-debug-succeeded.png)

📸 **EVIDENCIA 10f:** Output de la actividad Copy (rowsRead / rowsCopied / filesWritten).

![Output de Copy con filas y archivos escritos](img/41-pipeline-copy-output-contadores.png)

---

## Fase 11. Verificar el archivo en ADLS Gen2

1. Cuenta de almacenamiento → **Storage browser → datalake**.
2. Navegar a `raw/eventos/fecha_carga=AAAA-MM-DD/` y comprobar que existe `eventos_AAAAMMDD_HHMMSS.json`.
3. Abrirlo con **View/Edit** o descargarlo y comprobar que contiene los documentos JSON.

📸 **EVIDENCIA 11a:** ruta con el archivo generado.

![Ruta del archivo JSON generado en ADLS](img/42-adls-ruta-archivo-generado.png)

📸 **EVIDENCIA 11b:** contenido del JSON.

![Contenido del archivo JSON generado](img/43-adls-contenido-json-generado.png)

### Validación origen ↔ destino

| Comprobación | Esperado | Resultado obtenido |
|---|---|---|
| Documentos en Cosmos (`COUNT(1)`) | 30 | ____ |
| Copy: `rowsRead` | 30 | ____ |
| Copy: `rowsCopied` | 30 | ____ |
| Copy: `filesWritten` | 1 | ____ |
| Documentos en el JSON (líneas) | 30 | ____ |

---

## Fase 12. Trigger programado y monitorización

### Crear el trigger
1. Abrir el pipeline → **Add trigger → New/Edit**.
2. Tipo **Schedule**: Name `trg_diario_eventos`; Recurrence cada 1 día; Time 02:00; Time zone la indicada para el curso.
3. **OK** (confirmar asociación con el pipeline) → **Publish all**.
4. Comprobar en **Manage → Triggers** que está en estado *Started*.

📸 **EVIDENCIA 12a:** configuración del trigger.

![Configuración del trigger Schedule](img/44-trigger-configuracion-programada.png)

📸 **EVIDENCIA 12b:** trigger *Started* en Manage → Triggers.

![Trigger programado con estado Started](img/45-trigger-iniciado.png)

### Monitorización
- **Monitor → Pipeline runs → pestaña Triggered** (Debug muestra solo las ejecuciones de prueba). Pulsa **Refresh** si no aparece.
- Entrar en la ejecución → actividad `cp_eventos_to_raw` → **Details** o icono **Output** (Rows read, Rows copied, Data read/written, Files written, Duration, Throughput).
- **Monitor → Trigger runs**: nombre del trigger, hora de activación, pipeline iniciado, estado.
- Para que el trigger se ejecute: publicado, *Started*, hora alcanzada, pipeline publicado y Linked Services válidos.

📸 **EVIDENCIA 12c:** ejecución en Pipeline runs → Triggered con *Succeeded*.

![Monitor Pipeline runs con ejecución Succeeded](img/46-monitor-pipeline-runs-succeeded.png)

📸 **EVIDENCIA 12d:** detalle/Output de `cp_eventos_to_raw` de la ejecución del trigger.

![Output de Copy en la ejecución del trigger](img/47-monitor-copy-output-trigger.png)

📸 **EVIDENCIA 12e:** Monitor → Trigger runs con `trg_diario_eventos`.

![Monitor Trigger runs con el trigger diario](img/48-monitor-trigger-runs.png)

📸 **EVIDENCIA 12f:** archivo generado por el trigger en `raw/eventos/fecha_carga=.../`.

![Archivo generado por el trigger en la ruta particionada](img/49-adls-archivo-generado-por-trigger.png)

---

## Actividad complementaria: Linked Service vs. Managed Identity

> **Pregunta del enunciado:** ¿Cuál es la diferencia entre Linked Service y Managed Identity? ¿En qué casos se aplica una u otra?

**Linked Service.** Es un objeto de Azure Data Factory que define **la conexión** con un servicio externo (Cosmos DB, Azure SQL, ADLS Gen2…): a qué servicio conectar, con qué integration runtime y con qué método de autenticación. Es como una cadena de conexión reutilizable por datasets y pipelines. Responde a la pregunta **"¿a dónde y cómo me conecto?"**.

**Managed Identity.** Es una **identidad de Microsoft Entra ID** que Azure asigna y gestiona automáticamente a un recurso (aquí, Data Factory). Ese recurso puede recibir permisos (roles RBAC o ACL) sobre otros servicios sin que existan contraseñas ni claves que almacenar o rotar. Responde a la pregunta **"¿quién soy y qué tengo permitido hacer?"**.

**Relación entre ambos.** No son alternativas del mismo nivel: la Managed Identity es **uno de los métodos de autenticación** que puede usar un Linked Service. Otros métodos son la clave de cuenta, la autenticación SQL o un service principal.

| | Linked Service | Managed Identity |
|---|---|---|
| Qué es | Definición de la conexión en ADF | Identidad de Entra ID de un recurso |
| Función | Indica destino, runtime y credenciales | Autentica y autoriza sin secretos |
| Dónde se configura | ADF Studio → Manage → Linked services | Recurso Azure + asignación de roles en el destino |
| Credenciales | Depende del método elegido | No hay secretos que gestionar |

**Cuándo se aplica cada una en esta práctica**
- **ADLS Gen2 → Managed Identity.** El Linked Service `ls_adls_practica2` usa *System-assigned managed identity*; por eso fue necesario asignar a `adf-practica2-victor` el rol *Storage Blob Data Contributor* en `storagepractica2victor`. Es la opción recomendada: sin claves y con mínimo privilegio.
- **Cosmos DB → Account key.** El Linked Service `ls_cosmos_eventos` usa la clave de cuenta por simplicidad del laboratorio. Es un secreto que hay que proteger y rotar; en producción se preferiría Managed Identity (con roles de datos de Cosmos DB) o guardar la clave en Azure Key Vault.

**Criterio general:** siempre hace falta un Linked Service para conectar ADF con un servicio. Se elige Managed Identity como autenticación cuando el servicio destino la soporta (entornos reales, producción, seguridad), y la clave/cadena de conexión o usuario y contraseña solo en laboratorios o cuando el servicio no admite identidad administrada, idealmente protegidas con Key Vault.

---

## Conclusiones y observaciones

- Se emplearon nombres con sufijo identificativo (`cosmos-practica2-victor`, `storagepractica2victor`, `adf-practica2-victor`) para evitar colisiones de nombres globales en Azure.
- Se desactivó la importación de esquema (*Import schema = None*) en los datasets y se dejó vacío el *Mapping* en la actividad Copy para preservar el esquema flexible de Cosmos DB y almacenar los registros en formato JSON Lines (*Set of objects*).
- Se configuró el acceso a ADLS Gen2 mediante *System-Assigned Managed Identity* con el rol *Storage Blob Data Contributor* y rutas dinámicas particionadas por `fecha_carga` para evitar sobrescrituras.

#### - **Dificultades encontradas / errores resueltos:**
  _________________________________________________

- **Cosmos DB vs. Azure SQL (Práctica 1):** en la Práctica 1 el origen era una vista relacional estable (esquema importado, CSV, mapeo de columnas). Aquí el origen es documental con esquema flexible (sin importar esquema, sin mapeo, JSON con un documento por línea).

- **Zona `raw`:** se conserva el dato lo más fiel posible al origen, sin transformar; la limpieza y estructuración se hacen en capas posteriores.

- **Seguridad:** en el laboratorio se usa clave de cuenta y red abierta (*All networks*); en producción se usarían identidad administrada, redes/endpoints privados y mínimo privilegio (ACL).

---

## Anexo A. Contenido de `eventos_web.json` (30 documentos)

```json
[
  {"id":"evt-0001","usuario_id":"u001","evento":"page_view","pagina":"/inicio","fecha":"2024-01-10T09:58:12Z","dispositivo":"desktop","navegador":"Edge","canal":"organico"},
  {"id":"evt-0002","usuario_id":"u001","evento":"click","pagina":"/producto/101","fecha":"2024-01-10T10:00:00Z","dispositivo":"desktop","navegador":"Edge","canal":"organico","producto_id":"101","elemento":"boton_ver_detalle"},
  {"id":"evt-0003","usuario_id":"u001","evento":"add_to_cart","pagina":"/producto/101","fecha":"2024-01-10T10:01:25Z","dispositivo":"desktop","navegador":"Edge","canal":"organico","producto_id":"101","cantidad":1},
  {"id":"evt-0004","usuario_id":"u001","evento":"purchase","pagina":"/checkout/confirmacion","fecha":"2024-01-10T10:05:42Z","dispositivo":"desktop","navegador":"Edge","canal":"organico","pedido_id":"p-9001","importe":79.9,"moneda":"EUR"},
  {"id":"evt-0005","usuario_id":"u002","evento":"page_view","pagina":"/inicio","fecha":"2024-01-10T10:12:03Z","dispositivo":"mobile","navegador":"Chrome","canal":"campania","campania":"invierno_2024"},
  {"id":"evt-0006","usuario_id":"u002","evento":"search","pagina":"/buscar","fecha":"2024-01-10T10:13:15Z","dispositivo":"mobile","navegador":"Chrome","canal":"campania","termino":"zapatillas","resultados":24},
  {"id":"evt-0007","usuario_id":"u002","evento":"click","pagina":"/producto/205","fecha":"2024-01-10T10:14:10Z","dispositivo":"mobile","navegador":"Chrome","canal":"campania","producto_id":"205","elemento":"imagen_producto"},
  {"id":"evt-0008","usuario_id":"u002","evento":"add_to_cart","pagina":"/producto/205","fecha":"2024-01-10T10:15:37Z","dispositivo":"mobile","navegador":"Chrome","canal":"campania","producto_id":"205","cantidad":2},
  {"id":"evt-0009","usuario_id":"u003","evento":"login","pagina":"/login","fecha":"2024-01-10T11:02:19Z","dispositivo":"tablet","navegador":"Safari","canal":"directo","resultado":"correcto"},
  {"id":"evt-0010","usuario_id":"u003","evento":"page_view","pagina":"/mi-cuenta","fecha":"2024-01-10T11:03:01Z","dispositivo":"tablet","navegador":"Safari","canal":"directo","duracion_ms":18450},
  {"id":"evt-0011","usuario_id":"u003","evento":"logout","pagina":"/mi-cuenta","fecha":"2024-01-10T11:08:44Z","dispositivo":"tablet","navegador":"Safari","canal":"directo"},
  {"id":"evt-0012","usuario_id":"u004","evento":"page_view","pagina":"/categoria/electronica","fecha":"2024-01-10T12:20:08Z","dispositivo":"desktop","navegador":"Firefox","canal":"referencia","referente":"blog-tecnologia.example"},
  {"id":"evt-0013","usuario_id":"u004","evento":"click","pagina":"/producto/310","fecha":"2024-01-10T12:21:17Z","dispositivo":"desktop","navegador":"Firefox","canal":"referencia","producto_id":"310","elemento":"ficha_tecnica"},
  {"id":"evt-0014","usuario_id":"u004","evento":"error","pagina":"/producto/310","fecha":"2024-01-10T12:21:19Z","dispositivo":"desktop","navegador":"Firefox","canal":"referencia","error":{"codigo":"JS-500","mensaje":"No se pudo cargar la recomendación"}},
  {"id":"evt-0015","usuario_id":"u005","evento":"page_view","pagina":"/ofertas","fecha":"2024-01-11T08:15:55Z","dispositivo":"mobile","navegador":"Chrome","canal":"email","campania":"newsletter_enero"},
  {"id":"evt-0016","usuario_id":"u005","evento":"click","pagina":"/producto/115","fecha":"2024-01-11T08:16:20Z","dispositivo":"mobile","navegador":"Chrome","canal":"email","producto_id":"115","elemento":"banner_oferta"},
  {"id":"evt-0017","usuario_id":"u005","evento":"wishlist_add","pagina":"/producto/115","fecha":"2024-01-11T08:17:02Z","dispositivo":"mobile","navegador":"Chrome","canal":"email","producto_id":"115"},
  {"id":"evt-0018","usuario_id":"u006","evento":"page_view","pagina":"/inicio","fecha":"2024-01-11T09:30:11Z","dispositivo":"desktop","navegador":"Edge","canal":"organico","contexto":{"idioma":"es-ES","pais":"ES"}},
  {"id":"evt-0019","usuario_id":"u006","evento":"search","pagina":"/buscar","fecha":"2024-01-11T09:31:03Z","dispositivo":"desktop","navegador":"Edge","canal":"organico","termino":"mochila","resultados":12},
  {"id":"evt-0020","usuario_id":"u006","evento":"click","pagina":"/producto/420","fecha":"2024-01-11T09:31:58Z","dispositivo":"desktop","navegador":"Edge","canal":"organico","producto_id":"420","elemento":"resultado_busqueda"},
  {"id":"evt-0021","usuario_id":"u007","evento":"page_view","pagina":"/ayuda/envios","fecha":"2024-01-11T15:40:07Z","dispositivo":"mobile","navegador":"Safari","canal":"directo"},
  {"id":"evt-0022","usuario_id":"u007","evento":"chat_open","pagina":"/ayuda/envios","fecha":"2024-01-11T15:41:33Z","dispositivo":"mobile","navegador":"Safari","canal":"directo","agente_virtual":"support-bot-v2"},
  {"id":"evt-0023","usuario_id":"u007","evento":"chat_close","pagina":"/ayuda/envios","fecha":"2024-01-11T15:44:28Z","dispositivo":"mobile","navegador":"Safari","canal":"directo","resuelto":true,"duracion_ms":175000},
  {"id":"evt-0024","usuario_id":"u008","evento":"page_view","pagina":"/producto/501","fecha":"2024-01-12T07:50:09Z","dispositivo":"desktop","navegador":"Chrome","canal":"campania","campania":"retargeting_enero","producto_id":"501"},
  {"id":"evt-0025","usuario_id":"u008","evento":"add_to_cart","pagina":"/producto/501","fecha":"2024-01-12T07:51:22Z","dispositivo":"desktop","navegador":"Chrome","canal":"campania","campania":"retargeting_enero","producto_id":"501","cantidad":1},
  {"id":"evt-0026","usuario_id":"u008","evento":"remove_from_cart","pagina":"/carrito","fecha":"2024-01-12T07:53:10Z","dispositivo":"desktop","navegador":"Chrome","canal":"campania","producto_id":"501","cantidad":1},
  {"id":"evt-0027","usuario_id":"u009","evento":"login","pagina":"/login","fecha":"2024-01-12T18:03:47Z","dispositivo":"mobile","navegador":"Edge","canal":"directo","resultado":"fallido","motivo":"credenciales_invalidas"},
  {"id":"evt-0028","usuario_id":"u009","evento":"login","pagina":"/login","fecha":"2024-01-12T18:04:35Z","dispositivo":"mobile","navegador":"Edge","canal":"directo","resultado":"correcto"},
  {"id":"evt-0029","usuario_id":"u010","evento":"page_view","pagina":"/categoria/hogar","fecha":"2024-01-12T20:10:18Z","dispositivo":"tablet","navegador":"Safari","canal":"social","red_social":"instagram"},
  {"id":"evt-0030","usuario_id":"u010","evento":"click","pagina":"/producto/608","fecha":"2024-01-12T20:11:02Z","dispositivo":"tablet","navegador":"Safari","canal":"social","red_social":"instagram","producto_id":"608","elemento":"imagen_producto"}
]
```

---

## Anexo B. Lista de comprobación final

- [ ] Grupo de recursos `rg-practica2`
- [ ] Cuenta Cosmos DB `cosmos-practica2-victor` (NoSQL, Free Tier)
- [ ] Base `db-eventos`, contenedor `eventos`, clave `/usuario_id`, 400 RU/s
- [ ] 30 documentos cargados y consultas de validación ejecutadas
- [ ] Cuenta ADLS Gen2 `storagepractica2victor` con espacio de nombres jerárquico, contenedor `datalake`, carpetas `raw/eventos`
- [ ] Data Factory `adf-practica2-victor` con rol *Storage Blob Data Contributor*
- [ ] Linked Services `ls_cosmos_eventos` y `ls_adls_practica2` con *Connection successful*
- [ ] Datasets de origen y destino publicados
- [ ] Pipeline `pl_cosmos_eventos_to_adls_raw`: Debug *Succeeded* (30 leídas / 30 copiadas / 1 archivo) y publicado
- [ ] JSON verificado en `raw/eventos/fecha_carga=.../`
- [ ] Trigger `trg_diario_eventos` publicado, *Started*, y ejecución revisada en Monitor
- [ ] Actividad complementaria respondida con tus palabras
- [ ] Todas las capturas pegadas, sin claves visibles

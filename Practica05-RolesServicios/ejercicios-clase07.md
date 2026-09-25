# Resolución Clase 07: Conceptos de Datos y Servicios en Azure

---

## PARTE 1 — Explorar conceptos de datos

### Ejercicio 1 — Clasifica las fuentes
*Clasifica cada fuente como estructurada, semiestructurada o no estructurada y justifica tu respuesta.*

1. **Exportación diaria del ERP de compras en CSV:** 
   * Estructurado. Un archivo CSV se representa en filas y columnas siguiendo un esquema fijo donde todos los registros comparten los mismos campos.
2. **Lecturas de temperatura de las cámaras frigoríficas enviadas cada 30 segundos en JSON:** 
   * Semiestructurado. Utiliza formato JSON, el cual tiene una estructura flexible que permite campos anidados o distintos entre cada registro.
3. **Grabaciones MP3 del servicio de atención al cliente:** 
   * No estructurado. Es un archivo de audio, que no tiene un esquema interno que un sistema pueda interpretar directamente en forma de tabla.
4. **Tabla Empleados de la base de datos de RR. HH.:** 
   * Estructurado. Esta dentro de una base de datos relacional y sigue un esquema fijo de tabla con los mismos campos y tipos de datos para todas las filas.
5. **Logs de acceso de la tienda online:** 
   * Semiestructurado. Los eventos o clics de la web suelen tener una estructura flexible para acomodar distintos tipos de interacciones, a menudo almacenados en formatos como JSON.
6. **Fotografías de los lineales tomadas por los reponedores:** 
   * No estructurado. Las imágenes carecen de un esquema interno estructurado predefinido.
7. **¿Que es un ERP y en que se diferencia de un CRM?** 
   * La principal diferencia es que el CRM se relaciona con la oportunidad comercial y el cliente, mientras que el ERP asume finalmente la operación del negocio una vez que se ejecuta la venta.

---

### Ejercicio 2 — Elige el formato
*Para cada escenario de Grupo Alimenta, elige el formato más adecuado y justifica la decisión.*

1. **Un proveedor pequeño nos envía cada semana su tarifa de precios y solo sabe trabajar con Excel:**
   * **CSV:** Es un formato universal que puede ser abierto y generado por cualquier herramienta, incluyendo Excel, facilitando la exportación en texto plano para el proveedor.
2. **Almacenar 5 años de líneas de ticket para que los analistas estudien la estacionalidad de ventas por familia de producto:**
   * **Parquet:** Es un formato de almacenamiento columnar que sirve bien para la analítica. Reduce el tamaño mediante compresión nativa y acelera las consultas permitiendo lecturas selectivas de las columnas que se necesiten.
3. **Tabla de socios de fidelización que se actualiza a diario y sobre la que el DPO exige poder ver cómo estaba hace un mes:**
   * **Delta Lake:** Añade un registro de transacciones ACID y versionado de datos sobre los ficheros Parquet. Esto permite cumplir con la exigencia del DPO.
4. **Flujo continuo de lecturas de temperatura de las cámaras frigoríficas:**
   * **Avro:** Es un formato orientado a filas muy eficiente para escribir registros rápidamente.
5. **Recepción de pedidos de compra con un gran proveedor que usa EDI:**
   * **XML:** Sigue siendo el formato estándar utilizado en integraciones empresariales con sistemas heredados, como el EDI con proveedores.

---

### Ejercicio 3 — OLTP u OLAP
*Indica si cada necesidad corresponde a un sistema transaccional o analítico.*

1. **Aplicar un cupón de descuento en la caja:** 
   * **OLTP (Transaccional):** Es una operación rápida orientada a operar el negocio, caracterizada por una latencia muy baja ya que el cliente está esperando en la caja.
2. **Calcular la evolución de las ventas de productos ecológicos en los últimos 3 años:** 
   * **OLAP (Analítico):** Trabaja sobre un gran volumen de datos históricos realizando lecturas masivas y agregaciones para entender el negocio.
3. **Consultar si queda aceite de oliva en la tienda de Valencia ahora mismo:** 
   * **OLTP (Transaccional):** Es una consulta sobre datos actuales necesaria para las transacciones diarias.
4. **Detectar qué tiendas tienen más roturas de stock los lunes:** 
   * **OLAP (Analítico):** Para analizar información histórica agregada para responder a preguntas de negocio e identificar patrones de comportamiento.
5. **Actualizar la dirección de entrega de un pedido online en curso:** 
   * **OLTP (Transaccional):** Se trata de una escritura pequeña para actualizar un dato actual, lo cual es propio de las operaciones diarias transaccionales.

---

## PARTE 2 — Roles y servicios de datos en Azure

### Ejercicio 4 — ¿Qué rol es responsable?

1. **El informe de ventas lleva dos días sin actualizarse porque ha fallado la carga nocturna:** 
   * **Ingeniero de datos (Data Engineer):** Es el responsable de construir y mantener los pipelines de datos para que operen sin errores.
2. **Hay que restaurar la base de datos de la tienda online tras un borrado accidental:** 
   * **Administrador de bases de datos (DBA):** Entre sus responsabilidades está definir políticas de copias de seguridad y recuperación ante desastres.
3. **Dirección quiere un nuevo gráfico de margen por familia de producto en el cuadro de mando:** 
   * **Analista de datos (Data Analyst):** Se encarga de explorar, analizar y visualizar datos para generar información útil, como informes y cuadros de mando.
4. **Atención al cliente quiere un asistente que responda "¿cuándo llega mi pedido?":** 
   * **Ingeniero de IA (AI Engineer):** Construye e integra soluciones inteligentes basadas en IA, como aplicaciones de chat sobre los datos de la empresa.
5. **Hay que enmascarar los teléfonos de los socios antes de que lleguen a la capa analítica:** 
   * **Ingeniero de datos (Data Engineer):** Es responsable de la privacidad y de implementar el enmascaramiento de datos sensibles en los pipelines.
6. **Marketing quiere saber qué socios tienen mayor probabilidad de dejar de comprar en los próximos 3 meses:** 
   * **Científico de datos (Data Scientist):** Su objetivo es convertir los datos en predicciones y patrones mediante modelado predictivo y machine learning.
7. **Se debe decidir si la plataforma se construye en Fabric, en Databricks o combinando ambos:** 
   * **Arquitecto de datos (Data Architect):** Diseña la visión global de la arquitectura, define la estructura y selecciona las tecnologías y servicios.
8. **Dos departamentos presentan en el comité cifras distintas de "venta neta" para el mismo mes:** 
   * **Analytics Engineer:** Asegura que los datos se conviertan en métricas de negocio consistentes, fiables y reutilizables, definiendo una única versión de la verdad.

---

### Ejercicio 5 — Diagramas de Arquitectura de Capas

![Diagramas de Arquitectura](image.png)

#### 1. Databricks (Implementación nativa/AWS)
* **Explicación de componentes:** Databricks funciona como el motor central de cómputo (Lakehouse) operando directamente sobre el almacenamiento en la nube (S3 en este caso). Gestiona todo el procesamiento, las transformaciones ACID con Delta Lake y la capa semántica, separando el almacenamiento del cómputo.
* **Casos de éxito:** **Rivian** y **Condé Nast** utilizan Databricks sobre AWS para unificar sus cargas de ingeniería de datos, ciencia de datos y analítica en una única plataforma colaborativa.

#### 2. Microsoft Fabric (Enteramente dentro de Fabric)
* **Explicación de componentes:** Toda la arquitectura se ejecuta en un modelo SaaS unificado. Desde la ingesta hasta el consumo, los datos no abandonan el entorno de Fabric, eliminando la necesidad de mover datos o aprovisionar infraestructura, ya que todas las cargas comparten OneLake.
* **Casos de éxito:** **Zeiss** y **T-Mobile** han adoptado Microsoft Fabric para democratizar el acceso a los datos, reduciendo drásticamente los tiempos de integración gracias al modelo unificado SaaS y la integración directa con Power BI.

#### 3. AWS (Amazon Web Services)
* **Explicación de componentes:** Solución nativa del ecosistema AWS que combina el almacenamiento barato y escalable de S3 con motores de procesamiento serverless (Glue) o clústeres gestionados (EMR), culminando en Redshift para consultas analíticas de alto rendimiento.
* **Casos de éxito:** **Netflix** y **Airbnb** basan sus masivos lagos de datos en S3 y procesan petabytes de información utilizando EMR, Kinesis y Redshift para analítica en tiempo real y recomendación de contenidos.

#### 4. GCP (Google Cloud Platform)
* **Explicación de componentes:** Stack caracterizado por su fuerte enfoque en el procesamiento unificado y la potencia de BigQuery, que permite analizar petabytes de datos con SQL estándar sin gestionar infraestructura.
* **Casos de éxito:** **Spotify** y **Twitter (X)** migraron enormes cargas de trabajo a GCP para aprovechar Dataflow y BigQuery, logrando escalar sus recomendaciones y analítica de usuarios a nivel global con latencias mínimas.

#### 5. Herramientas Open Source
* **Explicación de componentes:** Arquitectura completamente libre de dependencias de proveedor (vendor lock-in). MinIO aporta el almacenamiento de objetos, Spark y Flink transforman los datos, y Trino actúa como un motor de consultas SQL distribuido ultrarrápido sobre el Data Lake.
* **Casos de éxito:** **Uber** y **LinkedIn** (creadores originales de herramientas como Kafka y Pinot) utilizan ecosistemas fuertemente basados en Open Source para manejar volúmenes de datos que desafían los límites de las soluciones comerciales estándar.

---

#### 6. Ecosistema Snowflake, dbt y DuckDB
**¿En qué casos se utilizan y en qué capas se pueden incluir?**
*   **Snowflake:** Data Warehouse / Data Cloud como servicio (SaaS). Se usa en la capa de Analítica y Almacenamiento. Destaca por separar cómputo y almacenamiento, ideal para grandes empresas.
*   **dbt:** Herramienta de transformación. Se ubica en la capa de Procesamiento/Modelado. Permite a los Analytics Engineers escribir transformaciones en SQL estándar con prácticas de desarrollo de software (control de versiones, testing).
*   **DuckDB:** Base de datos analítica "en proceso" (in-process). Es el equivalente a SQLite pero para cargas OLAP. Se usa en análisis local, aplicaciones de borde (edge), o plataformas de datos ligeras, leyendo archivos Parquet directamente a gran velocidad.

**Explicación de los 3 diagramas combinados:**
*   **Variante 1 (Modern Data Stack clásico):** Los datos llegan a Snowflake vía herramientas como Fivetran. dbt no procesa los datos por sí mismo, sino que orquesta y envía comandos SQL a Snowflake para que este ejecute las transformaciones. Es el estándar actual para equipos que priorizan metodologías ágiles.
*   **Variante 2 (Plataforma Ligera / Local):** DuckDB lee ficheros Parquet desde el disco local o S3. dbt compila los modelos SQL y DuckDB los ejecuta a velocidades altísimas en una sola máquina. Ideal para startups o analítica de escritorio donde la nube completa es innecesaria.
*   **Variante 3 (Lakehouse Abierta):** En lugar de guardar los datos en el formato propietario de Snowflake, se utiliza el estándar abierto Apache Iceberg en el Data Lake. Snowflake se conecta para computar, y dbt orquesta el modelado. Garantiza a las grandes corporaciones la soberanía total de sus datos.
---

### Sección 10: Caso práctico — Plataforma de datos de Grupo Alimenta

1. **Clasificación:** 
   * *TPV / ERP:* Estructurado, OLTP (sistema transaccional operativo continuo).
   * *App fidelización:* Semiestructurado (JSON), OLTP / Stream de eventos (alta concurrencia de lectura/escritura web).
   * *Sensores IoT:* Semiestructurado, Stream (flujo continuo de telemetría).
   * *Tarifas FTP:* Estructurado (CSV), Fichero (carga por lotes semanal).
   * *Facturas PDF:* No estructurado, Fichero.
   * *Meteorología API:* Semiestructurado (JSON devuelto por REST), Fichero / Extracción por lotes diaria.

2. **Arquitectura:** 
   * **Ingesta:** Azure Data Factory (cargas batch de ERP, FTP, API, PDF) y Azure Event Hubs (streaming de IoT y App).
   * **Almacenamiento (Data Lake):** Azure Data Lake Storage Gen2 centralizado con arquitectura Medallón (Bronze, Silver, Gold).
   * **Procesamiento:** Azure Databricks (Spark). 
   * **Justificación del stack:** Se opta por una combinación de Databricks y ADLS Gen2 frente a una solución puramente Fabric debido a la necesidad de procesamiento avanzado de datos no estructurados (PDF con OCR) y orquestación compleja de streaming (sensores cada 30s) combinada con IA predictiva, donde el control fino de los clústeres de Spark en Databricks aporta ventaja.

3. **Formatos:** 
   * **Capa Bronze:** Formatos nativos (CSV, JSON, PDF) y Avro para flujos de streaming. *Justificación:* Mantiene la fidelidad exacta del origen sin transformar, actuando como histórico inmutable.
   * **Capa Silver:** Delta Lake. *Justificación:* Aporta esquemas estrictos, permite actualizaciones continuas (CDC) y facilita el borrado para cumplir normas de privacidad (RGPD).
   * **Capa Gold:** Delta Lake. *Justificación:* Alta compresión y rendimiento extremo columnar para lecturas selectivas analíticas desde Power BI o modelos predictivos.

4. **Modelo Gold:** 
   * *Tabla de Hechos:* `Fact_Ventas`
   * *Granularidad:* A nivel de línea de ticket (cada fila es un producto específico vendido dentro de un ticket de caja).
   * *Medidas:* Unidades vendidas, importe bruto, importe descuento aplicado, margen de beneficio, indicador de rotura (0/1).
   * *Dimensiones:* 
     1. `Dim_Fecha` (Día, mes, año, festivo, condiciones meteorológicas).
     2. `Dim_Tienda` (ID, ciudad, provincia, m2, presencia de cámara frigorífica).
     3. `Dim_Producto` (SKU, descripción, familia, coste proveedor).
     4. `Dim_Socio` (ID fidelización, segmento, preferencias anonimizadas).

5. **Roles:** 
   * **Arquitecto de datos:** Diseña la arquitectura ADLS Gen2, define el linaje en capas Medallón y elige Databricks/Event Hubs como servicios base.
   * **Ingeniero de datos:** Construye pipelines en Data Factory, conecta Event Hubs y programa el paso crudo hasta la capa Silver.
   * **Analytics Engineer:** Aplica reglas de negocio uniendo ventas (Silver) con dimensiones para construir el modelo en estrella (Capa Gold).
   * **Científico de datos:** Extrae históricos de mermas, entrena el modelo de ML de previsión de demanda y devuelve las predicciones.
   * **Analista de datos:** Conecta Power BI a la capa Gold para el cuadro de mando de margen y roturas.
   * **Ingeniero de IA:** Utiliza los tickets y datos de envíos para contextualizar el asistente de atención al cliente en Foundry.
   * **DBA:** Mantiene el rendimiento de Azure SQL (TPV/ERP origen) garantizando que las extracciones no penalicen la operación de la tienda.

6. **Métricas (Analytics Engineer):** 
   * *Definición de "rotura de stock":* Un producto se considera en "rotura" cuando su stock lógico disponible en el ERP para una tienda específica cae a cero o valores negativos durante el horario comercial, figurando como "activo" en el catálogo de dicha tienda.
   * *Pruebas de calidad:*
     1. **Unicidad:** Comprobar que la clave primaria compuesta (`id_ticket` + `id_linea`) no tiene duplicados en `Fact_Ventas`.
     2. **Integridad referencial:** Asegurar que cada `id_producto` y `id_tienda` de `Fact_Ventas` existe obligatoriamente en las tablas `Dim_Producto` y `Dim_Tienda` (sin huérfanos).

7. **Ciencia de datos:** 
   * *Tablas/Variables necesarias:* `Fact_Ventas` (cantidades vendidas), `Dim_Producto` (familia "frescos"), `Dim_Fecha` (festivos, clima) e históricos de inventario/mermas desde la capa Silver.
   * *Método de escritura:* Las predicciones se escriben como una nueva tabla Delta en la capa Gold (`Gold_Prediccion_Demanda`). Mediante un pipeline inverso (Reverse ETL), estas sugerencias se insertan en las tablas del ERP operativo para que el jefe de tienda las visualice.

8. **Gobierno:** 
   * *Estrategia por capa:* En **Bronze**, los datos (incluyendo teléfono/correo) entran crudos con acceso bloqueado. En **Silver**, se aplica enmascaramiento dinámico o hashing a correos/teléfonos y se crea una clave subrogada (`id_socio_anon`). En **Gold**, los PII no existen; la dimensión de socios solo contiene atributos analíticos.
   * *Purview:* Mapea la arquitectura, clasifica con etiquetas de "Sensibilidad Alta" las columnas de teléfono/email en Bronze, define políticas de acceso y mantiene el linaje visible para auditorías de RGPD.

9. **IA:** 
   * *Datos necesarios para Foundry:* Datos transaccionales en tiempo cuasi-real de pedidos online (ubicación, retrasos), perfiles de cliente e histórico, y FAQs indexadas.
   * *Requisitos de calidad:* **Baja latencia** (los estados del pedido deben actualizarse en menos de 1 minuto en la capa de consumo) y **Completitud** (campos como estado de pedido o fecha de entrega no pueden contener nulos para evitar alucinaciones del LLM).

---

### Sección 12: Repaso de conceptos (Test)

1. **Un fichero donde cada evento puede tener campos distintos y anidados es un ejemplo de dato:**
    - a) Estructurado
    - **b) Semiestructurado**
    - c) No estructurado
    - d) Binario

2. **¿Qué formato almacena juntos los valores de cada columna y es el estándar de facto de los lakehouses?**
    - a) Avro
    - b) CSV
    - **c) Parquet**
    - d) XML

3. **¿Qué aporta Delta Lake sobre Parquet?**
    - a) Legibilidad humana
    - **b) Un registro de transacciones con ACID y versionado**
    - c) Almacenamiento orientado a filas
    - d) Soporte exclusivo para imágenes

4. **Si una transacción crea un pedido pero falla la reserva de stock y se deshace todo, se está garantizando la:**
    - a) Durabilidad
    - **b) Atomicidad**
    - c) Consistencia
    - d) Disponibilidad

5. **En el patrón ELT, las transformaciones se realizan:**
    - a) Antes de extraer
    - b) En un servidor intermedio
    - **c) En el sistema de destino**
    - d) En la aplicación de origen

6. **¿Qué capa de la arquitectura medallón contiene datos limpios, deduplicados y con tipos estandarizados?**
    - a) Bronze
    - **b) Silver**
    - c) Gold
    - d) Platinum

7. **¿Qué rol es el responsable de monitorizar que los pipelines de carga se ejecutan correctamente?**
    - a) DBA
    - b) Analista de datos
    - **c) Ingeniero de datos**
    - d) Ingeniero de IA

8. **¿Qué característica de Azure Storage permite usarlo como data lake?**
    - a) File shares
    - b) Tables
    - **c) Espacio de nombres jerárquico sobre Blob**
    - d) Colas

9. **¿Cuál es la opción recomendada de orquestación cuando todo el trabajo de datos se realiza dentro de Microsoft Fabric?**
    - a) Azure Data Factory
    - **b) Fabric Data Factory**
    - c) Azure Stream Analytics
    - d) Azure Data Explorer

10. **¿Qué servicio usarías para trazar el linaje de un dato desde el TPV hasta un informe de Power BI?**
    - a) Microsoft Foundry
    - b) Azure Cosmos DB
    - **c) Microsoft Purview**
    - d) Azure Databricks

11. **Microsoft Fabric se ofrece como:**
    - a) IaaS
    - b) PaaS
    - **c) SaaS**
    - d) On-premises

12. **Una empresa necesita detectar en tiempo real cámaras frigoríficas que superan un umbral de temperatura. ¿Qué servicio encaja mejor?**
    - a) Power BI
    - **b) Azure Stream Analytics**
    - c) Azure SQL Managed Instance
    - d) Microsoft Purview

13. **¿Qué rol es responsable de que la métrica "venta neta" tenga una única definición oficial, probada y documentada?**
    - a) DBA
    - **b) Analytics engineer**
    - c) Ingeniero de IA
    - d) Científico de datos

14. **¿Qué rol construiría un modelo para predecir qué clientes dejarán de comprar en los próximos meses?**
    - a) Analista de datos
    - b) Arquitecto de datos
    - **c) Científico de datos**
    - d) DBA

15. **¿Qué rol decide si la plataforma de la empresa se organiza por dominios y qué servicios se usan en cada capa?**
    - **a) Arquitecto de datos**
    - b) Analytics engineer
    - c) Analista de datos
    - d) Ingeniero de IA
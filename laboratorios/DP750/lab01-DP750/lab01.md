# Laboratorio 01: Explorar Azure Databricks

En este laboratorio, darás tus primeros pasos con Azure Databricks en el contexto de CityMoves Transit, una autoridad de transporte público regional que gestiona servicios de autobús, tranvía y tren en toda un área metropolitana. Como ingeniero de datos recién incorporado, tu objetivo es familiarizarte con el espacio de trabajo de Azure Databricks antes de sumergirte en las canalizaciones de datos y la analítica en laboratorios posteriores.

Al final de este laboratorio, habrás:
- Navegado por las áreas clave de la interfaz de usuario (UI) del espacio de trabajo de Azure Databricks.
- Subido un conjunto de datos de muestra utilizando la interfaz de ingesta de datos.
- Explorando las características de los notebooks, incluyendo celdas de código Python, comandos mágicos de SQL y documentación en Markdown.

Este laboratorio debería tomar aproximadamente 45 minutos para completarse.

## Requisitos previos
Antes de comenzar este laboratorio, asegúrate de tener:
- Un espacio de trabajo de Azure Databricks Premium aprovisionado (según el *Laboratorio 00: Configurar tu entorno de Azure Databricks*).
- Familiaridad con la navegación básica del portal de Azure.
- No se requiere experiencia previa con Databricks.

---

## Ejercicio 1: Navegar por la interfaz de usuario del espacio de trabajo de Azure Databricks

Antes de escribir cualquier código, exploremos el entorno de Azure Databricks. Familiarizarte con la interfaz de usuario te ayudará a trabajar de manera más eficiente a lo largo de este curso.

### Tarea 1: Explorar la barra lateral del espacio de trabajo

1. En tu espacio de trabajo de Azure Databricks, mira la barra lateral izquierda. Identifica las siguientes secciones:
   - **Workspace (Espacio de trabajo)** — tus carpetas personales y compartidas para notebooks y archivos.
   - **Recents (Recientes)** — objetos abiertos recientemente.
   - **Catalog (Catálogo)** — tus activos de datos de Unity Catalog (tablas, volúmenes, esquemas).
   - **Jobs & Pipelines (Trabajos y Canalizaciones)** — flujos de trabajo automatizados.
   - **Compute (Proceso)** — gestión de clústeres y almacenes SQL.
   - **Marketplace** — datos y soluciones de socios.

> ![alt text](img/barra-lateral-espacio-trabajo.png)

2. Haz clic en **+ New** (+ Nuevo) en la parte superior de la barra lateral y revisa los tipos de objetos que puedes crear (notebooks, consultas, clústeres, paneles, etc.). No crees nada todavía — esto es solo para explorar.

> ![alt text](img/menu-nuevo-objetos-databricks.png)

3. Usa la barra de **Search** (Búsqueda) en la parte superior para buscar `routes`. No aparecerá nada todavía, pero usarás esto más adelante para localizar activos de datos después de la ingesta.

### Tarea 2: Explorar Genie Code

Genie Code es un programador en pareja impulsado por IA integrado directamente en Azure Databricks. Puede generar código, explicar errores, sugerir mejoras y responder preguntas — todo sin salir de la interfaz de usuario. Se espera y te animamos a que lo uses a lo largo de este laboratorio y en todos los laboratorios futuros.

1. Desde la página de inicio de Azure Databricks, haz clic en el icono de **Genie Code** (el icono de destellos ✨) en la esquina superior derecha de la página para abrir el panel de Genie Code.

> ![alt text](img/panel-genie-code.png)

2. Escribe el siguiente prompt en la caja de texto y observa la respuesta:
   > **What can I do with Azure Databricks as a data engineer?**
   
   *(¿Qué puedo hacer con Azure Databricks como ingeniero de datos?)*

3. Revisa la respuesta. Nota cómo Genie Code proporciona orientación contextual y consciente del espacio de trabajo.

> ![alt text](img/respuesta-genie-code-ingeniero-datos.png)

💡 *A partir de este punto, siempre que se te pida escribir código o SQL, usa Genie Code. Describe lo que quieres en lenguaje sencillo, luego adapta y ejecuta la sugerencia.*

### Tarea 3: Subir un conjunto de datos de transporte de muestra

CityMoves Transit ha proporcionado un archivo CSV con información de rutas. Tu tarea es subirlo al espacio de trabajo usando la interfaz de ingesta de datos para que esté disponible para laboratorios posteriores.

**Antes de subirlo**, necesitas un volumen de Unity Catalog para almacenar el archivo. Sigue estos pasos para crear uno:

1. En la barra lateral del espacio de trabajo de Databricks, haz clic en **Catalog** (Catálogo).
2. En el Explorador de Catálogo, expande el catálogo `adb-dp750`, luego expande el esquema `default`.
3. Haz clic en el menú **⋮** junto a `default`, luego selecciona **Create > Volume** (Crear > Volumen).
4. Ingresa `lab_data` como el nombre del volumen, deja el tipo como **Managed** (Administrado), y haz clic en **Create** (Crear).

> ![alt text](img/volumen-lab-data-vacio.png)

**Ahora sube el archivo de datos:**

1. En la barra lateral del espacio de trabajo de Databricks, haz clic en **+ New** (+ Nuevo), luego selecciona **Add or upload data** (Agregar o subir datos).
2. En la interfaz de subida de datos, selecciona **Upload files** (Subir archivos).

> ![alt text](img/dialogo-subir-archivos-volumen.png)

3. Descarga el archivo desde la siguiente URL (haz clic derecho y "Guardar como"), luego haz clic en **Browse** (Examinar) para seleccionarlo en la interfaz:
   [https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/data/routes.csv](https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/data/routes.csv)
4. Cuando se te pida un destino, selecciona el volumen que acabas de crear: `adb-dp750 > default > lab_data`.

> ![alt text](img/archivo-routes-seleccionado-para-subir.png)

5. Después de que se complete la subida, navega a **Catalog** (Catálogo) en la barra lateral izquierda y localiza el archivo subido. Expande la jerarquía del catálogo (`adb-dp750 > default > lab_data`) para verificar que `routes.csv` esté visible.

> ![alt text](img/routes-csv-en-volumen.png)

*Nota: No necesitas consultar ni cargar los datos en este laboratorio. El objetivo es simplemente familiarizarte con el flujo de trabajo de subida. Trabajarás con estos datos en laboratorios posteriores.*

---

## Importar el notebook del laboratorio

Ahora que el archivo de datos está subido, importa el notebook del laboratorio a tu espacio de trabajo de Databricks.

1. En tu espacio de trabajo de Azure Databricks, haz clic en **Workspace** (Espacio de trabajo) en la barra lateral izquierda.
2. Navega a o crea una carpeta donde quieras guardar el laboratorio (por ejemplo, `01-explore-azure-databricks`).
3. Haz clic en el menú **⋮** (kebab) junto a la carpeta, o haz clic derecho sobre ella, luego selecciona **Import** (Importar).
4. Elige **URL**, ingresa la siguiente URL y haz clic en **Import** (Importar):
   [https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/01-explore-azure-databricks.ipynb](https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/01-explore-azure-databricks.ipynb)

> ![alt text](img/notebook-importado-databricks.png)

5. Abre el notebook importado. En el selector de proceso (compute) en la parte superior del notebook, elige **Serverless compute** (Proceso sin servidor).

> ![alt text](img/selector-compute-serverless.png)

---

## Continuar en el notebook

Has completado los ejercicios basados en la interfaz de usuario. Ahora abre el notebook importado `01-explore-azure-databricks.ipynb` y continúa con los ejercicios prácticos de codificación.

**Asegúrate de que 'Serverless compute' esté seleccionado antes de ejecutar cualquier celda.**

> ![alt text](img/ejercicio-python-ejecutado.png)
> ![alt text](img/ejercicio-sql-resultado.png)
> ![alt text](img/ejercicio-markdown-documentado.png)
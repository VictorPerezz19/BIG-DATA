# Laboratorio 02: Seleccionar y Configurar Cómputo en Azure Databricks

En este laboratorio trabajarás como ingeniero de datos en **HealthBridge Analytics**, una organización sanitaria regional que procesa a diario millones de registros de pacientes: desde ingresos hospitalarios y resultados analíticos hasta datos de facturación y cumplimiento normativo. Tu equipo se apoya en Azure Databricks para ejecutar canalizaciones de datos, análisis ad-hoc y cargas de trabajo de validación.

Antes de procesar cualquier dato, debes asegurarte de contar con los recursos de cómputo adecuados: un clúster optimizado para desarrollo interactivo y las librerías necesarias debidamente instaladas.

Al finalizar este laboratorio, habrás:
- Creado y configurado un clúster de uso general (*all-purpose*) con ajustes de rendimiento, Databricks Runtime y aceleración Photon.
- Instalado una librería a nivel de clúster (*cluster-scoped*) desde la interfaz gráfica de Databricks.
- Instalado librerías a nivel de cuaderno (*notebook-scoped*) mediante `%pip install` verificando su correcta instalación.
- Generado y analizado datos sintéticos de pacientes usando la librería instalada.

**Duración estimada:** 30 minutos.

---

## Requisitos previos
- Espacio de trabajo de Azure Databricks Premium aprovisionado.
- Permisos de administrador de metastore/workspace o usuario con permisos de creación de clústeres.
- Familiaridad básica con la interfaz de Azure Databricks.

---

## Importar el Notebook

1. En la barra lateral izquierda del espacio de trabajo de Azure Databricks, selecciona **Workspace** (Espacio de trabajo).
2. Navega o crea la carpeta donde guardarás las prácticas (por ejemplo, tu carpeta personal o `Labs/`).
3. Haz clic en el menú desplegable **⋮** (o clic derecho en la carpeta) y selecciona **Import** (Importar).
4. Elige **URL**, pega la siguiente dirección y pulsa **Import**:
   > `https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/02-select-and-configure-compute.ipynb`

*(Añade aquí una captura del cuadro de diálogo de importación del notebook)*
> ![alt text](img/introduccion-librerias-notebook-scoped.png)

5. Abre el notebook importado. Lo asociarás al cómputo *Serverless* más adelante.

---

**AQUI HAY PROBLEMAS PARA CREAR LOS COMPUTE YA QUE LA SUBSCRIPCION DE ESTUDIANTES NO LO PERMITE**
![alt text](img/error-cuota-cpu-compute.png)
Por eso dejo la documentacion hasta que se pueda seguir con la practica

## Ejercicio 1: Crear y Configurar un Clúster All-Purpose

El equipo de ingeniería de datos requiere un clúster estándar compartido para tareas de desarrollo interactivo. Configurarás este recurso adaptado a las cargas analíticas del sector sanitario.

### Tarea 1.1: Crear un nuevo clúster de uso general

1. En la barra lateral izquierda, selecciona **Compute** (Cómputo).
2. Haz clic en el botón superior **Create compute** (Crear cómputo).
3. Asegúrate de desactivar el formulario simple: cambia el selector **Simple form** a **OFF**.
4. En el formulario de configuración, establece los siguientes valores:
   - **Cluster name:** `healthbridge-dev`
   - **Policy:** `Unrestricted`
   - **Cluster mode:** `Multi node`
   - **Access mode:** `Standard` *(anteriormente: Shared)*

*No pulses en Create todavía; continúa con la Tarea 1.2.*

### Tarea 1.2: Configurar rendimiento y Databricks Runtime

Dentro del mismo formulario de configuración:

1. En **Databricks Runtime version**, selecciona la versión **LTS** (*Long Term Support*) más reciente disponible.
2. En **Worker type**, selecciona una instancia optimizada para memoria (por ejemplo, serie **E** de máquinas virtuales Azure).
3. En la sección **Worker**, habilita **Autoscaling** y define:
   - **Minimum workers:** `1`
   - **Maximum workers:** `3`
4. En la sección **Auto termination**, actívala e introduce un tiempo de inactividad de **15** minutos.
5. Sube al inicio del formulario para verificar que la casilla **Photon Acceleration** está activada.
6. Haz clic en **Create compute**.

7. Espera unos minutos hasta que el estado del clúster pase a **Running** (círculo verde).

---

## Ejercicio 2: Instalar una Librería a Nivel de Clúster (Cluster-Scoped)

El equipo utiliza la librería `faker` para sintetizar datos de pacientes. La instalaremos directamente en el clúster `healthbridge-dev` para que esté disponible en cualquier cuaderno asociado a él.

### Tarea 2.1: Instalar faker como librería de clúster

1. En la página **Compute**, haz clic sobre tu clúster **healthbridge-dev**.
2. Selecciona la pestaña **Libraries** (Librerías).
3. Haz clic en el botón **Install new** (Instalar nueva).
4. Configura los parámetros:
   - **Library source:** `PyPI`
   - **Package:** `faker==40.8.0`
5. Haz clic en **Install**.

6. Espera a que el estado de la librería cambie a **Installed** (Instalada).

---

## Detener o Eliminar el Clúster

Una vez comprobada la instalación, el clúster `healthbridge-dev` ya no será necesario para las tareas restantes. Para evitar costes de máquinas virtuales:

1. Ve a **Compute** en la barra lateral izquierda.
2. Localiza la fila de **healthbridge-dev**.
3. Haz clic en **Terminate** (icono de parada cuadrado) o en el menú **⋮** y selecciona **Delete** (Eliminar).

---

## Ejercicio 3: Trabajar con Librerías en un Notebook

Los ejercicios restantes se completarán directamente en el cuaderno interactivo utilizando cómputo *Serverless*.

### Conectar el notebook a Serverless Compute

1. Abre el cuaderno importado al inicio.
2. En el menú selector de cómputo superior derecho, selecciona **Serverless compute**.

*(Añade aquí una captura del notebook conectado a Serverless)*
> ![alt text](img/instalacion-faker-notebook-entorno.png)

3. Ejecuta los ejercicios correspondientes dentro del notebook:
   - **Instalación con `%pip`:** instalación de dependencias aisladas a nivel de sesión.
   - **Generación de datos de pacientes:** uso de `faker` para crear un dataset sintético sanitario y exploración con DataFrames.

## Ejercicio 3: Instalar Librerías a Nivel de Cuaderno (Notebook-Scoped)

En lugar de crear un clúster para cada variación de librerías, podemos instalarlas con alcance exclusivo a la sesión de este notebook usando cómputo Serverless.

### Conectar el notebook a Serverless Compute
1. Abre el cuaderno `02-select-and-configure-compute` importado al inicio.
2. En el menú selector de cómputo superior derecho, selecciona **Serverless compute**.

### Tarea 3.1: Instalar la librería faker a nivel de notebook
1. En la primera celda de código, ejecuta el comando mágico `%pip` fijando la versión:
```python
%pip install faker==40.8.0
```

![alt text](img/instalacion-faker-notebook.png)

### Tarea 3.2: Verificar la instalación
1. Ejecuta el código de comprobación con la clase Faker para generar un nombre y fecha de nacimiento aleatorios:

```python
from faker import Faker

fake = Faker()

print(f"Name: {fake.name()}")
print(f"Date of Birth: {fake.date_of_birth()}")
```

![alt text](img/verificacion-faker.png)

## Ejercicio 4: Generar y Analizar Datos Sintéticos de Pacientes

### Tarea 4.1: Generar un DataFrame Spark de ingresos hospitalarios
1. Genera 100 registros sintéticos cumpliendo los rangos de fechas (1940-2005 para nacimiento y 2023-2025 para ingreso) y códigos diagnósticos permitidos (I21, J18, E11, K80, N39).
2. Convierte la colección en un PySpark DataFrame y renderiza los 10 primeros resultados con `display()`.

![alt text](img/dataframe-ingresos-pacientes.png)

### Tarea 4.2: Analizar ingresos por código de diagnóstico
1. Agrupa los registros por la columna `diagnosis_code`.
2. Cuenta la frecuencia de cada código y ordena los resultados de forma descendente.
3. Visualiza el resumen generado.

![alt text](img/resumen-ingresos-diagnostico.png)
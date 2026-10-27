# Laboratorio 02: Seleccionar y configurar cómputo en Azure Databricks

**Autor:** Victor Perez  
**Duración estimada:** 30 minutos  
**Plataforma:** Azure Databricks

## Descripción

Este proyecto documenta un laboratorio de Azure Databricks orientado a la configuración de recursos de cómputo y al uso de librerías en notebooks.

Durante el laboratorio se trabaja con el escenario ficticio de **HealthBridge Analytics**, una organización sanitaria que procesa datos de pacientes. Las actividades incluyen:

- Crear y configurar un clúster de uso general (*all-purpose*).
- Activar Photon y configurar el escalado automático.
- Instalar `faker` como librería de ámbito de clúster.
- Instalar `faker` como librería de ámbito de notebook mediante `%pip`.
- Generar datos sintéticos de pacientes.
- Crear y analizar un DataFrame de PySpark agrupado por código diagnóstico.

## Estructura del proyecto

```text
lab02-DP750/
├── README.md
├── lab02.md
├── lab02.pdf
└── img/
    ├── dataframe-ingresos-pacientes.png
    ├── error-cuota-cpu-compute.png
    ├── instalacion-faker-notebook-entorno.png
    ├── instalacion-faker-notebook.png
    ├── introduccion-librerias-notebook-scoped.png
    ├── resumen-ingresos-diagnostico.png
    └── verificacion-faker.png
```

## Requisitos

- Suscripción activa de Azure.
- Espacio de trabajo de Azure Databricks, preferiblemente en la edición Premium.
- Permisos para crear clústeres o recursos de cómputo.
- Acceso a un navegador web.
- Conocimientos básicos de Azure Databricks y notebooks.

No es necesario instalar Python, PySpark ni `faker` en el equipo local. Las dependencias se instalan y ejecutan dentro de Azure Databricks.

## Puesta en marcha

### 1. Consultar la documentación

Abre [lab02.md](lab02.md) para seguir las instrucciones completas. También está disponible la versión exportada en [lab02.pdf](lab02.pdf).

### 2. Importar el notebook

En Azure Databricks:

1. Abre **Workspace**.
2. Selecciona la carpeta donde quieras guardar el laboratorio.
3. Elige **Import** y selecciona **URL**.
4. Importa el siguiente notebook:

```text
https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/02-select-and-configure-compute.ipynb
```

### 3. Configurar el cómputo

Si la suscripción lo permite, crea un clúster con estos valores principales:

- **Nombre:** `healthbridge-dev`
- **Modo:** `Multi node`
- **Access mode:** `Standard`
- **Runtime:** versión LTS más reciente
- **Workers:** mínimo `1`, máximo `3`
- **Auto termination:** `15` minutos
- **Photon:** activado

Después, instala la librería `faker==40.8.0` desde **Libraries > Install new > PyPI**.

### 4. Ejecutar el notebook

1. Abre el notebook importado.
2. Selecciona **Serverless compute** o conecta el clúster `healthbridge-dev`.
3. Ejecuta las celdas en orden.
4. Para la instalación a nivel de notebook, ejecuta:

```python
%pip install faker==40.8.0
```

5. Comprueba la instalación generando un nombre y una fecha de nacimiento con `Faker`.
6. Ejecuta la generación y el análisis del DataFrame de ingresos hospitalarios.

## Datos generados

El ejercicio genera 100 registros sintéticos con:

- Fechas de nacimiento entre 1940 y 2005.
- Fechas de ingreso entre 2023 y 2025.
- Códigos diagnósticos permitidos: `I21`, `J18`, `E11`, `K80` y `N39`.

Los datos son ficticios y se utilizan únicamente con fines educativos.

## Limitación conocida

Las suscripciones estudiantiles pueden impedir la creación de recursos de cómputo por falta de cuota de CPU. En ese caso, el laboratorio puede consultarse y documentarse, pero será necesario disponer de una suscripción con cuota disponible o de un entorno Databricks autorizado para ejecutar los ejercicios.

Para evitar costes, termina o elimina el clúster cuando finalices la práctica.


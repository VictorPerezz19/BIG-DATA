# Lab 12: Implementar procesos de ciclo de vida de desarrollo en Azure Databricks

**Alumno/a:** Victor Perez

---

## Objetivo

Adoptar prácticas de ciclo de vida de desarrollo (SDLC) sobre un pipeline de procesamiento de pedidos (lee pedidos en bruto, elimina registros inválidos, normaliza códigos de estado y calcula totales con impuestos):

| Parte | Tema | Dónde |
|---|---|---|
| 1 | Pruebas unitarias e integración con `pytest` | Notebook en Databricks (Serverless) |
| 2 | Configurar un Declarative Automation Bundle (DAB) | PowerShell local |
| 3 | Validar, planificar, desplegar y verificar con la CLI | PowerShell local + UI del workspace |

**Requisitos previos:** workspace Azure Databricks Premium (Lab 00) y permiso para crear jobs.

---

## Parte 1. Estrategia de pruebas (notebook)

### Paso 1.1 Importar el notebook
1. En el workspace → **Workspace** → navegar o crear una carpeta.
2. Menú ⋮ de la carpeta → **Import**.
3. Elegir **URL**, pegar:
   `https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/12-implement-development-lifecycle-processes-in-azure-databricks.ipynb`
4. **Import**, abrir el notebook y en el selector de cómputo elegir **Serverless compute**.

📸 **EVIDENCIA 1.1a:** diálogo de importación o notebook importado en la carpeta.

![Importación del notebook](img/01a_importar_notebook.png)

📸 **EVIDENCIA 1.1b:** notebook abierto con *Serverless* seleccionado.

![Notebook con Serverless seleccionado](img/01b_notebook_serverless.png)

### Paso 1.2 Ejercicio 1: instalar pytest y revisar `transforms.py`
Instalar `pytest` y revisar el módulo `transforms.py` que se va a probar.

📸 **EVIDENCIA 1.2:** celdas del Ejercicio 1 ejecutadas (instalación de pytest y módulo `transforms.py`).

![Instalación de pytest](img/02a_instalar_pytest.png)
![Revisión del módulo transforms.py](img/02b_revisar_modulo_transforms.png)
![Ejercicio 1 completado](img/02c_ejercicio_1_completado.png)

### Paso 1.3 Ejercicio 2: pruebas unitarias con fixtures
Escribir un test por cada función de transformación usando fixtures de pytest.

📸 **EVIDENCIA 1.3a:** código de los fixtures y de los tests unitarios.

![Código de los tests unitarios](img/03a_tests_unitarios.png)

```python
%%writefile /tmp/lab12/test_transforms.py
import pytest
import pandas as pd
import sys
sys.path.insert(0, '/tmp/lab12')
from transforms import filter_valid_orders, normalize_status, calculate_total_with_tax

# 🤖 Genie Code prompt:
# "Help me write pytest unit tests for pandas functions called filter_valid_orders,
#  normalize_status, and calculate_total_with_tax. Include a fixture that returns
#  a sample DataFrame with 5 rows."


@pytest.fixture
def sample_orders():
    # TODO: Create and return a pandas DataFrame with these values:
    # order_id:    [1001,        1002,      None,        1004,        1005        ]
    # customer_id: ['C001',      'C002',    'C003',      None,        'C005'      ]
    # status:      ['Completed', 'PENDING', 'cancelled', 'completed', '  Pending  ']
    # total:       [150.00,      200.50,    75.00,       300.00,      125.75      ]
    return pd.DataFrame({
        'order_id':    [1001, 1002, None, 1004, 1005],
        'customer_id': ['C001', 'C002', 'C003', None, 'C005'],
        'status':      ['Completed', 'PENDING', 'cancelled', 'completed', '  Pending  '],
        'total':       [150.00, 200.50, 75.00, 300.00, 125.75],
    })


# ── Tests for filter_valid_orders ─────────────────────────────────────────────

def test_filter_removes_null_order_id(sample_orders):
    # TODO: Call filter_valid_orders(sample_orders)
    # Assert that the result contains no null values in the 'order_id' column.
    result = filter_valid_orders(sample_orders)
    assert result['order_id'].notna().all()


def test_filter_removes_null_customer_id(sample_orders):
    # TODO: Call filter_valid_orders(sample_orders)
    # Assert that the result contains no null values in the 'customer_id' column.
    result = filter_valid_orders(sample_orders)
    assert result['customer_id'].notna().all()


def test_filter_retains_correct_row_count(sample_orders):
    # TODO: Call filter_valid_orders(sample_orders)
    # Assert that exactly 3 rows are returned (rows with order_id 1001, 1002, 1005).
    result = filter_valid_orders(sample_orders)
    assert len(result) == 3
    assert sorted(result['order_id'].astype(int).tolist()) == [1001, 1002, 1005]


# ── Tests for normalize_status ────────────────────────────────────────────────

def test_normalize_status_lowercases_values(sample_orders):
    # TODO: Call normalize_status(sample_orders)
    # Assert that every value in the 'status' column equals its .lower() equivalent.
    result = normalize_status(sample_orders)
    assert (result['status'] == result['status'].str.lower()).all()


def test_normalize_status_strips_whitespace(sample_orders):
    # TODO: Call normalize_status(sample_orders)
    # Assert that every value in the 'status' column equals its .strip() equivalent.
    result = normalize_status(sample_orders)
    assert (result['status'] == result['status'].str.strip()).all()


# ── Tests for calculate_total_with_tax ────────────────────────────────────────

def test_calculate_total_with_tax_adds_column(sample_orders):
    # TODO: Call calculate_total_with_tax(sample_orders)
    # Assert that a column named 'total_with_tax' exists in the result.
    result = calculate_total_with_tax(sample_orders)
    assert 'total_with_tax' in result.columns


def test_calculate_total_with_tax_default_rate(sample_orders):
    # TODO: Call calculate_total_with_tax(sample_orders) with the default rate (0.21).
    # Assert that the first row's total_with_tax equals round(150.00 * 1.21, 2).
    result = calculate_total_with_tax(sample_orders)
    assert result['total_with_tax'].iloc[0] == pytest.approx(round(150.00 * 1.21, 2))


def test_calculate_total_with_tax_custom_rate(sample_orders):
    # TODO: Call calculate_total_with_tax(sample_orders, tax_rate=0.10).
    # Assert that the second row's total_with_tax equals round(200.50 * 1.10, 2).
    result = calculate_total_with_tax(sample_orders, tax_rate=0.10)
    assert result['total_with_tax'].iloc[1] == pytest.approx(round(200.50 * 1.10, 2))
  ```

📸 **EVIDENCIA 1.3b:** salida de pytest con los tests pasando (*passed*).

![Tests unitarios pasando](img/03b_pytest_tests_unitarios_pasando.png)

### Paso 1.4 Ejercicio 3: test de integración
Escribir un test que ejecute el pipeline completo sobre datos creados con una sesión de Spark.

📸 **EVIDENCIA 1.4a:** código del test de integración.

![Código del test de integración](img/04a_test_integracion.png)

📸 **EVIDENCIA 1.4b:** salida de pytest con **todos** los tests (unitarios + integración) pasando.

![Todos los tests pasando](img/04b_pytest_todos_los_tests_pasando.png)

> Completa los tres ejercicios antes de pasar a la Parte 2.

---

## Parte 2. Configurar un Declarative Automation Bundle

Los DAB definen recursos de Databricks (jobs, pipelines, notebooks) como infraestructura como código en YAML, haciendo los despliegues repetibles y auditables.

### Paso 2.1 Instalar la Databricks CLI
En PowerShell local:

```powershell
winget install Databricks.DatabricksCLI
```
Cierra y vuelve a abrir PowerShell y verifica:

```powershell
databricks --version
```
Resultado esperado: se imprime la versión (por ejemplo `Databricks CLI v0.x.x`).

📸 **EVIDENCIA 2.1:** salida de `databricks --version`.

![Versión de Databricks CLI](img/05_version_databricks_cli.png)

### Paso 2.2 Autenticar la CLI en el workspace
```powershell
databricks auth login --host https://<tu-workspace-url>
```
Sustituye la URL por la de tu workspace (ej. `https://adb-1234567890123456.7.azuredatabricks.net`). En *profile name* pulsa Enter (DEFAULT); se abre el navegador, inicia sesión y aprueba.

Resultado esperado: `Profile DEFAULT was successfully saved`.

📸 **EVIDENCIA 2.2:** mensaje de perfil guardado.

![Autenticación de Databricks CLI](img/06_autenticacion_databricks_cli.png)

### Paso 2.3 Crear el directorio del proyecto
```powershell
mkdir ~/order-pipeline-bundle; cd ~/order-pipeline-bundle
mkdir notebooks, resources
ls
```
Resultado esperado: el prompt termina en `order-pipeline-bundle` y existen las carpetas `notebooks` y `resources`.

📸 **EVIDENCIA 2.3:** salida de `ls` con las dos subcarpetas.

![Estructura del bundle](img/07_estructura_bundle.png)

### Paso 2.4 Crear `databricks.yml`
Abre la carpeta en un editor (`code .` en VS Code o `notepad databricks.yml`) y crea el archivo `databricks.yml` en la **raíz** de `order-pipeline-bundle` (no dentro de `notebooks` ni `resources`).

Requisitos:
- Bundle `order-pipeline-bundle`.
- Variables: `environment` (default `development`) y `cluster_policy_id` (con descripción y default `""`).
- Job `order-pipeline-job` con nombre `${var.environment}-order-pipeline` y dos tareas de notebook: `validate-data` (`./notebooks/validate.py`) y `transform-data` (depende de `validate-data`, `./notebooks/transform.py`).
- Targets: `dev` (default, modo development, `environment = development`) y `prod` (modo production, con su propio host y `environment = production`).

Solución completa (comprueba tu versión contra esta; la indentación es de 2 espacios, sin tabuladores):

```yaml
bundle:
  name: order-pipeline-bundle

variables:
  environment:
    description: The deployment environment name
    default: development
  cluster_policy_id:
    description: ID of the cluster policy to apply to job clusters
    default: ""

resources:
  jobs:
    order-pipeline-job:
      name: ${var.environment}-order-pipeline
      tasks:
        - task_key: validate-data
          notebook_task:
            notebook_path: ./notebooks/validate.py
        - task_key: transform-data
          depends_on:
            - task_key: validate-data
          notebook_task:
            notebook_path: ./notebooks/transform.py

targets:
  dev:
    default: true
    mode: development
    variables:
      environment: development
  prod:
    mode: production
    workspace:
      host: https://adb-0000000000000000.0.azuredatabricks.net
    variables:
      environment: production
```

> El `host` de `prod` es un marcador de posición (la validación y el despliegue de este lab se hacen sobre `dev`).

Comprueba el contenido:
```powershell
Get-Content databricks.yml
```

📸 **EVIDENCIA 2.4a:** `databricks.yml` abierto en el editor (con las tres secciones `TODO` completadas).

![databricks.yml en el editor](img/08_databricks_yml_editor.png)

📸 **EVIDENCIA 2.4b:** salida de `Get-Content databricks.yml`.

![Contenido de databricks.yml](img/09_contenido_databricks_yml.png)

### Paso 2.5 Crear los notebooks de apoyo
La validación exige que cada notebook referenciado exista y empiece con `# Databricks notebook source`, guardado en **UTF-8 sin BOM**. Usa:

```powershell
[System.IO.File]::WriteAllLines("$PWD\notebooks\validate.py",  @("# Databricks notebook source", "# validate"))
[System.IO.File]::WriteAllLines("$PWD\notebooks\transform.py", @("# Databricks notebook source", "# transform"))
```
> No uses `Set-Content` ni `Out-File`: pueden añadir BOM o usar UTF-16 y provocar el error *"… is not a notebook"*.

Comprueba:
```powershell
Get-Content notebooks/validate.py
```

📸 **EVIDENCIA 2.5:** `Get-Content notebooks/validate.py` mostrando `# Databricks notebook source` en la línea 1 (y la carpeta `notebooks` con los dos archivos).

![Notebooks de apoyo](img/10_notebooks_de_apoyo.png)

---

## Parte 3. Desplegar y verificar con la CLI

Ejecuta todos los comandos desde `order-pipeline-bundle` (si cerraste PowerShell: `cd ~/order-pipeline-bundle`).

### Paso 3.1 Validar el bundle
```powershell
databricks bundle validate
```
Resultado esperado: resumen con Name `order-pipeline-bundle`, Target `dev`, ruta del workspace y `Validation OK!`.

📸 **EVIDENCIA 3.1:** salida con `Validation OK!`.

![Validación del bundle correcta](img/11_bundle_validate_ok.png)

### Paso 3.2 Previsualizar el plan de despliegue
```powershell
databricks bundle plan
databricks bundle plan -t dev
```
Resultado esperado: el plan indica que `order-pipeline-job` se **creará** (aún no existe) y no se cambia nada en el workspace.

📸 **EVIDENCIA 3.2:** salida de `databricks bundle plan`.

![Plan de despliegue](img/12_bundle_plan.png)

### Paso 3.3 Desplegar el bundle
```powershell
databricks bundle deploy -t dev
```
La CLI sube los notebooks y crea el job en *Jobs & Pipelines* con el prefijo `[dev <usuario>]` (modo development).

Resultado esperado: `Deployment complete!` sin errores.

📸 **EVIDENCIA 3.3:** salida del despliegue.

![Despliegue del bundle](img/13_bundle_deploy.png)

### Paso 3.4 Verificar los recursos desplegados
```powershell
databricks bundle summary
```
Resultado esperado: lista `order-pipeline-job` con una URL directa. Ábrela en el navegador (o ve a *Jobs & Pipelines*) y comprueba que:
- el job aparece con el prefijo `[dev <tu-usuario>]`;
- tiene las dos tareas `validate-data` y `transform-data`, con `transform-data` dependiendo de `validate-data` en el grafo.

📸 **EVIDENCIA 3.4a:** salida de `databricks bundle summary`.

![Resumen del bundle desplegado](img/14_bundle_summary.png)

📸 **EVIDENCIA 3.4b:** job en *Jobs & Pipelines* con el prefijo `[dev <usuario>]`.

![Job en Jobs & Pipelines](img/15_job_en_jobs_pipelines.png)


### Paso 3.5 Limpieza (opcional)
```powershell
databricks bundle destroy -t dev
```
Confirma cuando lo pida. Resultado esperado: se informa de que los recursos se han destruido y el job desaparece de *Jobs & Pipelines*.

📸 **EVIDENCIA 3.5 (si lo haces):** salida de `bundle destroy` y/o el job eliminado de la lista.

![Destrucción opcional del bundle](img/16_bundle_destroy_opcional.png)

---
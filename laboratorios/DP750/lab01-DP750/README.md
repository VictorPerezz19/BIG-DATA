# Lab 01 - Explorar Azure Databricks

## Autor

**Victor Perez**

## Descripción

Laboratorio introductorio del curso **DP-750: Implementar soluciones de ingeniería de datos con Azure Databricks**.

El objetivo es familiarizarse con la interfaz de Azure Databricks, crear un volumen de Unity Catalog, cargar un archivo CSV y ejecutar un notebook con ejemplos de Python, SQL y Markdown.

## Estructura del proyecto

```text
lab01-DP750/
├── README.md
├── lab01.md
└── img/
    ├── archivo-routes-seleccionado-para-subir.png
    ├── barra-lateral-espacio-trabajo.png
    ├── dialogo-subir-archivos-volumen.png
    ├── ejercicio-markdown-documentado.png
    ├── ejercicio-python-ejecutado.png
    ├── ejercicio-sql-resultado.png
    ├── menu-nuevo-objetos-databricks.png
    ├── notebook-importado-databricks.png
    ├── panel-genie-code.png
    ├── respuesta-genie-code-ingeniero-datos.png
    ├── routes-csv-en-volumen.png
    ├── selector-compute-serverless.png
    └── volumen-lab-data-vacio.png
```

- `lab01.md`: instrucciones completas del laboratorio.
- `img/`: capturas de pantalla de apoyo.
- `README.md`: información general y pasos para ejecutar el laboratorio.

## Requisitos previos

- Suscripción de Azure activa.
- Workspace de Azure Databricks Premium aprovisionado.
- Acceso al catálogo `adb-dp750`.
- Navegador web actualizado.
- No se requiere instalación local de Python, Node.js ni dependencias adicionales.

## Cómo ejecutar el laboratorio

Este proyecto no se ejecuta mediante un comando local. Se realiza desde Azure Databricks:

1. Abre el workspace de Azure Databricks.
2. En **Catalog**, crea el volumen administrado `adb-dp750 > default > lab_data`.
3. Descarga `routes.csv` desde:

   <https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/data/routes.csv>

4. En Azure Databricks, selecciona **New > Add or upload data > Upload files**.
5. Sube `routes.csv` al volumen `adb-dp750 > default > lab_data`.
6. Importa el notebook desde la siguiente URL:

   <https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/01-explore-azure-databricks.ipynb>

7. Abre el notebook importado y selecciona **Serverless compute**.
8. Ejecuta las celdas del notebook y completa los ejercicios de Python, SQL y Markdown.

Para consultar instrucciones detalladas y capturas de pantalla, abre [lab01.md](lab01.md).

## Resultado esperado

Al finalizar, deberás haber:

- Explorado las principales secciones de la interfaz de Azure Databricks.
- Creado el volumen `lab_data` en Unity Catalog.
- Cargado y verificado el archivo `routes.csv`.
- Importado y ejecutado el notebook `01-explore-azure-databricks.ipynb` usando Serverless compute.

## Duración estimada

Aproximadamente 45 minutos.

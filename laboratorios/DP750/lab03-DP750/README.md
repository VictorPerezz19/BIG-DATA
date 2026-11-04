# Laboratorio 03: Unity Catalog en Azure Databricks

## Informacion del proyecto

- **Proyecto:** Lakeside University Analytics Platform
- **Laboratorio:** Crear y organizar objetos en Unity Catalog
- **Autor:** AlumnoM_AI
- **Rol:** Data Engineer
- **Plataforma:** Azure Databricks
- **Catalogo creado:** `edu_dev`

## Descripcion

Este proyecto documenta la creacion y organizacion de un espacio de nombres completo en Unity Catalog para un entorno de desarrollo. El laboratorio implementa una arquitectura medallion con los esquemas `bronze`, `silver` y `gold`, junto con tablas, relaciones, volumenes, vistas, una vista materializada y una funcion SQL definida por el usuario.

La guia completa del procedimiento se encuentra en [lab3.md](lab3.md).

## Requisitos

- Suscripcion activa de Azure.
- Un workspace de Azure Databricks.
- Permisos para crear catalogos, esquemas, tablas, vistas, funciones y volumenes en Unity Catalog.
- Acceso a compute Serverless o a un recurso de compute compatible.
- Navegador web para acceder a Azure Databricks.

## Fuente del notebook

El notebook utilizado en el laboratorio se importa desde la siguiente URL:

```text
https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/03-create-and-organize-objects-in-unity-catalog.ipynb
```

## Estructura del proyecto

```text
lab03/
|-- README.md
|-- lab3.md
`-- img/
    |-- despliegue-completado.png
    |-- notebook-importado.png
    |-- compute-serverless-seleccionado.png
    |-- catalogo-edu-dev-creado.png
    |-- tabla-students-creada.png
    |-- tabla-courses-creada.png
    |-- tabla-enrollments-creada.png
    |-- volumen-raw-files-creado.png
    `-- ... (25 capturas en total)
```

## Como ejecutar el laboratorio

1. Accede al workspace de Azure Databricks.
2. Abre o crea una carpeta para el laboratorio.
3. Importa el notebook desde la URL indicada en [lab3.md](lab3.md).
4. Selecciona **Serverless compute**.
5. Ejecuta las celdas en orden, de arriba hacia abajo.
6. Comprueba los resultados de cada ejercicio antes de continuar con el siguiente.
7. Consulta [lab3.md](lab3.md) para ver el detalle de cada paso y las capturas de evidencia.

## Objetos creados

El laboratorio crea los siguientes recursos en Unity Catalog:

```text
edu_dev/
|-- bronze/
|   `-- raw_files/                 Volumen gestionado con students.csv
|-- silver/
|   |-- students                  Tabla de estudiantes
|   |-- courses                   Tabla de cursos
|   |-- enrollments                Tabla de matriculaciones
|   |-- vw_student_enrollments     Vista estandar
|   `-- get_grade_classification   Funcion SQL de clasificacion de notas
`-- gold/
    `-- vw_department_enrollment_stats  Vista materializada por departamento
```

Tambien se aplican etiquetas de gobierno al catalogo:

- `environment = development`
- `university = lakeside`
- `data_classification = internal`

## Limpieza

Para eliminar el catalogo y sus objetos cuando el laboratorio haya terminado, ejecuta en una celda SQL:

```sql
DROP CATALOG IF EXISTS edu_dev CASCADE;
```

La eliminacion del workspace de Azure Databricks es una operacion independiente y permanente. Realizala solo cuando ya no necesites conservar el notebook ni sus resultados.

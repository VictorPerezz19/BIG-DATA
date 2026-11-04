# Laboratorio 03: Crear y Organizar Objetos en Unity Catalog

**Proyecto:** Lakeside University Analytics Platform  
**Rol:** Data Engineer  
**Objetivo:** Diseñar e implementar un espacio de nombres (namespace) completo en Unity Catalog para el entorno de desarrollo, incluyendo catálogos, esquemas (medallion), tablas, vistas y funciones.

---

## Fase 1: Importación del Notebook de Laboratorio

**Paso 1.1: Navegar al Workspace**
1. Inicia sesión en tu entorno de Azure Databricks.
2. En la barra lateral izquierda, haz clic en **Workspace**.
3. Navega hasta tu carpeta personal (Home) o crea una nueva carpeta para los laboratorios.

![alt text](img/despliegue-completado.png)

**Paso 1.2: Importar el Notebook desde URL**
1. Haz clic en el menú de tres puntos (**⋮**) o clic derecho sobre tu carpeta.
2. Selecciona **Import**.
3. Elige la opción **URL** e introduce el siguiente enlace:
   `https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/03-create-and-organize-objects-in-unity-catalog.ipynb`
4. Haz clic en **Import**.

![alt text](img/notebook-importado.png)

**Paso 1.3: Configurar el Compute**
1. Abre el notebook recién importado.
2. En el selector de clústeres (compute) en la parte superior izquierda, selecciona **Serverless compute**.

![alt text](img/compute-serverless-seleccionado.png)

---

## Fase 2: Ejecución de Ejercicios en el Notebook (1 al 6)

*Nota: En esta fase, ejecutarás las celdas del notebook una por una. Apóyate en el asistente "Genie Code" si lo necesitas. A continuación, los momentos clave para capturar.*

**Paso 2.1: Creación del Catálogo y Esquemas**
1. Lee las instrucciones de las primeras celdas y ejecútalas para crear el catálogo `edu_dev` y los esquemas *medallion* (bronze, silver, gold).

![alt text](img/consulta-storage-root.png)
![alt text](img/catalogo-edu-dev-creado.png)

**Paso 2.2: Creación de Tablas (Primary/Foreign Keys) y Volúmenes**
1. Continúa ejecutando las celdas que crean las tablas gestionadas para estudiantes, cursos y matriculaciones (`enrollments`), asegurándote de que se aplican las restricciones (constraints).
2. Ejecuta la celda correspondiente para crear el volumen gestionado y cargar el archivo CSV.

![alt text](img/tabla-students-creada.png)
![alt text](img/tabla-courses-creada.png)
![alt text](img/tabla-enrollments-creada.png)
![alt text](img/datos-enrollments-insertados.png)

**Paso 2.3: Vistas y Funciones SQL**
1. Ejecuta las celdas para compilar la vista estándar (`vw_student_enrollments`) y la vista materializada (`vw_department_enrollment_stats`).
2. Ejecuta la celda para crear la función escalar SQL de clasificación de notas.
3. Finaliza el notebook aplicando etiquetas (tags) con comandos `ALTER`.

![alt text](img/vista-student-enrollments-creada.png)
![alt text](img/vista-materializada-departments-creada.png)
![alt text](img/estadisticas-departamentos-consultadas.png)

**Paso 2.4: Ejercicio 4 — Creación de Volumen y Gestión de Archivos**
1. Ejecuta el comando DDL para aprovisionar el volumen gestionado `raw_files` dentro del esquema `bronze`:
   ```sql
   CREATE VOLUME IF NOT EXISTS edu_dev.bronze.raw_files;
   ```
2. Ejecuta la celda preconfigurada en Python para escribir el archivo `students.csv` en la ruta `/Volumes/edu_dev/bronze/raw_files/`.
3. Ejecuta la celda en PySpark para cargar el archivo en un DataFrame y proyectar el resultado:
   ```python
   df = spark.read.csv("/Volumes/edu_dev/bronze/raw_files/students.csv", header=True, inferSchema=True)
   display(df)
   ```

![alt text](img/volumen-raw-files-creado.png)
![alt text](img/students-csv-escrito-en-volumen.png)
![alt text](img/students-csv-cargado-en-dataframe.png)

**Paso 2.5: Ejercicio 5 — Funciones Definidas por el Usuario (UDF) en SQL**
1. Ejecuta el bloque SQL para compilar la función escalar de clasificación de calificaciones (`get_grade_classification`):
   ```sql
   CREATE OR REPLACE FUNCTION edu_dev.silver.get_grade_classification(grade DECIMAL(4,2))
   RETURNS STRING
   RETURN CASE 
       WHEN grade >= 8.5 THEN 'A'
       WHEN grade >= 7.0 THEN 'B'
       WHEN grade >= 5.5 THEN 'C'
       WHEN grade >= 4.0 THEN 'D'
       ELSE 'F'
   END;
   ```
2. Ejecuta la consulta que invoca la función para generar la columna calculada sobre los datos de matriculación:
   ```sql
   SELECT 
       enrollment_id,
       student_id,
       course_id,
       semester,
       grade,
       edu_dev.silver.get_grade_classification(grade) AS grade_classification
   FROM edu_dev.silver.enrollments;
   ```

![alt text](img/udf-clasificacion-notas-creada.png)
![alt text](img/clasificacion-notas-consultada.png)

**Paso 2.6: Ejercicio 6 — Operaciones DDL y Gobernanza de Metadatos**
1. Ejecuta el comando DDL para extender el esquema de la tabla `students` añadiendo la columna de teléfono:
   ```sql
   ALTER TABLE edu_dev.silver.students ADD COLUMN phone_number STRING;
   ```
2. Aplica los metadatos y etiquetas de gobernanza institucional al catálogo:
   ```sql
   ALTER CATALOG edu_dev SET TAGS (
       'environment' = 'development',
       'university' = 'lakeside',
       'data_classification' = 'internal'
   );
   ```
3. Ejecuta las consultas provistas para la verificación final del esquema, descripción de tablas y etiquetas:
   ```sql
   SHOW TABLES IN edu_dev.silver;
   DESCRIBE TABLE edu_dev.silver.students;
   DESCRIBE CATALOG EXTENDED edu_dev;
   SELECT * FROM system.information_schema.catalog_tags WHERE catalog_name = 'edu_dev';
   ```

![alt text](img/columna-phone-number-anadida.png)
![alt text](img/etiquetas-catalogo-aplicadas.png)
![alt text](img/tablas-schema-silver-verificadas.png)
![alt text](img/tabla-students-descrita.png)
![alt text](img/catalogo-edu-dev-descrito.png)
![alt text](img/etiquetas-catalogo-verificadas.png)

---

> **Nota:** Si visualizas el mensaje *"Skipped / Command skipped"* en tu notebook, se debe a que se ejecutó una acción global (*Run all*) o se disparó una celda posterior antes de que finalizaran las dependencias previas. Para solucionarlo, sitúate en cada celda desde el Task 4.1 y pulsa **Shift + Enter** secuencialmente en orden descendente.

---

## Fase 3: Limpieza del Entorno (Opcional)

Si decides limpiar los recursos para no incurrir en costes o mantener tu entorno limpio, ejecuta lo siguiente en una nueva celda del notebook:

```sqlg
DROP CATALOG IF EXISTS edu_dev CASCADE;
```

![alt text](img/catalogo-edu-dev-eliminado.png)
![alt text](img/workspace-databricks-eliminado.png)
# Ejercicio 3: Exploración de Azure Cosmos DB
**Explore Azure Cosmos DB**

---

## 1. Creación de una cuenta de Cosmos DB

En esta sección, creamos nuestra primera base de datos NoSQL aprovisionando una cuenta de Azure Cosmos DB for NoSQL, diseñada específicamente para almacenar y consultar datos estructurados en formato JSON.

**Pasos realizados:**
* Se buscó "Azure Cosmos DB" en el portal y se seleccionó la opción "Azure Cosmos DB for NoSQL".
* Se configuró el tipo de carga de trabajo (Workload Type) como "Learning" para mantener bajos los costes.
* Se asignó un nombre único a la cuenta y se seleccionó el modo de capacidad "Provisioned throughput".
* Se deshabilitaron las zonas de disponibilidad y se procedió a validar y crear el recurso.

>
![alt text](img/image.png)

**Explicación:**
Elegimos la API **Azure Cosmos DB for NoSQL** porque nos permite almacenar documentos con esquemas flexibles en formato JSON y, al mismo tiempo, consultarlos utilizando un lenguaje muy familiar similar a SQL. Se configuró el tipo de carga de trabajo como **Learning** porque aplica automáticamente configuraciones predeterminadas ideales para principiantes, simplificando el despliegue y garantizando que los costes se mantengan al mínimo.

---

## 2. Creación de una base de datos de muestra

Utilizamos la herramienta "Data Explorer" integrada en el portal de Azure para generar rápidamente una estructura inicial de base de datos sin necesidad de diseñar un esquema previo.

**Pasos realizados:**
* Se accedió a la pestaña "Data Explorer" en el menú izquierdo de la cuenta de Cosmos DB.
* Se seleccionó la opción "Launch quick start".
* Se confirmó la creación automática de la base de datos `SampleDB` y el contenedor `SampleContainer` con la clave de partición `/categoryId`.

>
![alt text](img/image-1.png)

**Explicación:**
Una **clave de partición (Partition Key)** es una propiedad (en este caso, `categoryId`) que Cosmos DB utiliza para agrupar elementos relacionados lógicamente. Tras bambalinas, Azure distribuye estos grupos en distintos recursos de almacenamiento y computación. Elegir una buena clave de partición es una de las decisiones de diseño más importantes, ya que garantiza que la base de datos mantenga su rapidez y rendimiento a medida que crece.

---

## 3. Visualización y creación de elementos

Una vez creada la base de datos, exploramos los elementos existentes (que representan productos) y procedimos a insertar un nuevo documento JSON manualmente.

**Pasos realizados:**
* Se expandió la base de datos `SampleDB` y el contenedor `SampleContainer` para acceder a la sección "Items".
* Se hizo clic en "New Item" para crear un documento en blanco.
* Se modificó el JSON introduciendo los datos de un nuevo producto (Road Helmet) y se guardó.

```json
{
    "name": "Road Helmet,45",
    "id": "123456789",
    "categoryId": "123456789",
    "SKU": "AB-1234-56",
    "description": "The product called \"Road Helmet,45\" ",
    "price": 48.74
}
```

**Explicación:**
A diferencia de las bases de datos relacionales con tablas rígidas, Cosmos DB almacena los elementos como documentos JSON, lo que permite añadir o modificar campos libremente según la necesidad del escenario. Al guardar nuestro documento, Cosmos DB añade automáticamente propiedades del sistema (como _rid para identificación interna del recurso o _ts para la marca de tiempo) que son necesarias para que el motor interno pueda gestionar, indexar y optimizar los datos correctamente.

![alt text](img/image-2.png)

---

## 4. Consulta de la base de datos

Con el documento creado, utilizamos el editor SQL integrado para realizar consultas sobre la base de datos NoSQL y filtrar la información.

**Pasos realizados:**
* Se abrió una nueva pestaña de consulta haciendo clic en el icono "New SQL Query".
* Se ejecutó la consulta por defecto `SELECT * FROM c` para visualizar todos los documentos del contenedor.
* Se modificó la consulta introduciendo la cláusula `WHERE` y la función `CONTAINS` para filtrar un producto específico.

```sql
SELECT * FROM c WHERE CONTAINS(c.name, "Helmet")
```

**Explicación:**
La API NoSQL de Cosmos DB permite utilizar una sintaxis idéntica a SQL para interrogar bases de datos no relacionales basadas en documentos JSON. En este caso, la función `CONTAINS` evalúa la propiedad `name` de cada documento (`c.name`) y actúa como un filtro de texto dinámico. Devuelve exclusivamente los archivos JSON enteros cuyo campo de nombre incluya la palabra "Helmet", facilitando búsquedas rápidas sin necesidad de indexaciones complejas adicionales.

![alt text](img/image-3.png)

---

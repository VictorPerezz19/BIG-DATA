# Práctica 06: Exploración de servicios de Azure

**Autor:** Víctor Pérez

## Entorno de Desarrollo

- **Plataforma nube:** Microsoft Azure
- **Cliente gráfico:** Portal de Azure y Azure Data Studio / SSMS
- **Servicios principales:** Azure SQL Database, Azure Storage y Azure Cosmos DB
- **Base de datos de muestra:** `Dealership` y `SampleDB`

## Instrucciones para reproducir el trabajo

Para preparar el entorno y ejecutar los ejercicios, sigue estos pasos:

1. **Creación del recurso:** Accede al portal de Azure y crea los recursos indicados para cada ejercicio: un servidor y una base de datos SQL, una cuenta de almacenamiento y una cuenta de Cosmos DB.
2. **Configuración inicial:** Ajusta los parámetros básicos del servicio (grupo de recursos, región, tipo de carga de trabajo, redundancia y acceso de red) según se indica en cada ejercicio.
3. **Ejecución de la práctica:** Abre la base de datos o el editor de consultas correspondiente y ejecuta los pasos documentados en cada archivo `.md` para crear tablas, cargar datos, consultar información y comprobar el comportamiento del servicio.
4. **Limpieza final:** Elimina el grupo de recursos al terminar para evitar costes innecesarios en la suscripción.

## Temas cubiertos

1. **Azure SQL Database:** Aprovisionamiento de una base de datos relacional, creación de tablas `Manufacturer` y `Vehicle`, inserción de datos de muestra y consultas con `SELECT`, `WHERE`, `ORDER BY` y `INNER JOIN`.
2. **Azure Storage:** Exploración de Blob Storage, Data Lake Storage Gen2 y Azure Files, así como la gestión de contenedores, carpetas virtuales y directorios jerárquicos.
3. **Azure Cosmos DB:** Creación de una cuenta NoSQL, base de datos y contenedor, inserción de documentos JSON, uso de consultas SQL-like con `SELECT * FROM c` y filtro con `CONTAINS`.
4. **Gestión de recursos:** Eliminación del grupo de recursos para cerrar el laboratorio de forma segura y evitar consumo de costes.

## Estructura del repositorio

El proyecto se organiza en tres ejercicios independientes, cada uno con su documento y sus capturas:

```text
practica06/
├── Ej1/
│   ├── practica-06_ej1.md
│   └── img/
├── Ej2/
│   ├── practica-06_ej2.md
│   └── img/
├── Ej3/
│   ├── practica-06_ej3.md
│   └── img/
├── README.md
```

## Descripción de los ejercicios

- **Ejercicio 1:** Exploración de servicios de base de datos relacionales de Azure con Azure SQL Database.
- **Ejercicio 2:** Exploración de Azure Storage, incluyendo Blob Storage, Data Lake Storage Gen2 y Azure Files.
- **Ejercicio 3:** Exploración de Azure Cosmos DB para bases de datos NoSQL con documentos JSON.

Este repositorio recoge la práctica completa de despliegue y exploración de servicios de almacenamiento y bases de datos en Microsoft Azure, siguiendo una estructura modular por ejercicio y con evidencias visuales en carpetas `img`.

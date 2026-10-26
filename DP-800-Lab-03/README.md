# Laboratorio SQL: Trabajar con datos JSON y Funciones de Ventana

**Autor:** Víctor Pérez

## Entorno de Desarrollo
* **Motor de base de datos:** SQL Server 2019+ (o Azure SQL Database)
* **Cliente gráfico:** SQL Server Management Studio (SSMS)
* **Base de datos de muestra:** `AdventureWorksLT`

## Instrucciones para reproducir el trabajo

Para preparar el entorno y ejecutar los ejercicios, sigue estos pasos desde SSMS:
1. **Conexión correcta:** Conéctate a tu instancia local de SQL Server y asegúrate de que la base de datos `AdventureWorksLT` esté restaurada. 
2. **Selección de base de datos:** Abre una "Nueva Consulta" (New Query) y ejecuta `USE AdventureWorksLT;` al inicio de tus scripts para asegurar que las consultas se apliquen en el esquema correcto.
3. **Ejecución de los scripts:** Ejecuta paso a paso los bloques de código T-SQL documentados en la práctica. Durante el proceso transformarás datos relacionales a formato JSON, crearás estructuras anidadas, calcularás rangos con funciones de ventana y finalmente harás la operación inversa parseando texto JSON hacia tablas relacionales.

## Temas cubiertos
1. **Generación de JSON Simple:** Uso de la cláusula `FOR JSON PATH` para transformar registros de la tabla `Product` en un array de objetos JSON.
2. **Estructuras JSON Anidadas:** Implementación de la función `JSON_OBJECT` para agrupar datos relacionados (categorías) dentro de sub-objetos en la salida principal.
3. **Funciones de Ventana (Window Functions):** Uso de `ROW_NUMBER()` combinado con `PARTITION BY` dentro de una Expresión de Tabla Común (CTE) para clasificar y rankear los productos más caros por categoría.
4. **Formateo Avanzado:** Uso de `ROOT('TopProducts')` para envolver la salida JSON dentro de un elemento raíz estructurado.
5. **Parseo de JSON a Tablas (OPENJSON):** Conversión de texto JSON crudo (simulando una actualización de precios) en formato tabular utilizando `OPENJSON` y la cláusula `WITH` para definir el esquema y los tipos de datos.
6. **Integración Relacional:** Uso de `INNER JOIN` para combinar los datos tabulares extraídos del JSON virtual con las tablas físicas de la base de datos, calculando métricas en tiempo real (diferencia de precios).

## Estructura del repositorio

Los archivos del proyecto están organizados de la siguiente manera:

```text
DP-800-LAB-03)
├── img/                           <-- (Carpeta con las capturas de pantalla de SSMS)
├── lab-03.md                    <-- (Documentación de la práctica en formato Markdown)
├── lab-03.pdf                   <-- (Documentación exportada con evidencias visuales)
└── README.md                      <-- (Este archivo explicativo)
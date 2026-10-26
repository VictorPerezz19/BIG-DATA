# Laboratorio SQL: Trabajar con datos JSON y Funciones de Ventana

**Base de datos utilizada:** `AdventureWorksLT`

## 1. Conectar a AdventureWorksLT
Asegúrate de que la base de datos de muestra AdventureWorksLT esté restaurada y disponible en tu instancia de SQL. Al ejecutar las consultas de verificación, cada una debería devolver hasta cinco filas de datos de muestra. El primer conjunto de resultados muestra los productos (ID, nombre y precio) y el segundo muestra las categorías de productos. Si alguna consulta falla, confirma que tienes acceso de lectura y que la base está correctamente restaurada.

![alt text](img/image.png)

---

## 2. Construir salida JSON a partir de datos de productos
El equipo de marketing necesita la información de los productos en formato JSON para un catálogo web. Para ello, se crea un objeto JSON simple a partir de la tabla de productos utilizando la cláusula `FOR JSON PATH`. Esta consulta filtra los productos que tienen color y formatea automáticamente los resultados como un array JSON, donde cada fila se convierte en un objeto cuyas propiedades coinciden con los nombres de las columnas.

---

## 3. Crear JSON anidado con categorías de productos
Para mejorar la estructura, se añade la información de la categoría como un objeto anidado. Utilizando la función `JSON_OBJECT`, se construye una propiedad "Category" que contiene internamente el ID y el nombre de la categoría. Este enfoque permite mantener agrupados los datos relacionados directamente en la salida estructurada.

![alt text](img/image-1.png)
![alt text](img/image-3.png)

---

## 4. Combinar JSON con una CTE y función de ventana
A continuación, se crea un reporte más complejo que clasifica los productos por precio dentro de su respectiva categoría y exporta el resultado como JSON. 

Primero, se utiliza una Expresión de Tabla Común (CTE) junto con la función de ventana `ROW_NUMBER()`. La cláusula `PARTITION BY` reinicia el contador para cada categoría y `ORDER BY ListPrice DESC` asigna el rango número 1 al producto más caro. La consulta externa filtra los resultados para mostrar solo los 3 productos principales de cada categoría. 

Finalmente, se formatea la salida agregando `FOR JSON PATH, ROOT('TopProducts')`, lo cual envuelve todo el array JSON dentro de un elemento raíz con nombre, facilitando su lectura en aplicaciones externas.

![alt text](img/image-4.png)
![alt text](img/image-5.png)

---

## 5. Analizar (parsear) datos JSON con OPENJSON
En esta fase se practica la lectura de datos JSON para convertirlos nuevamente en filas y columnas. 

Primero, se simula la recepción de una actualización de precios en formato JSON. Utilizando la función `OPENJSON` y la cláusula `WITH`, se define el esquema de salida mapeando cada propiedad JSON (como `$.ProductID`) a una columna con su tipo de dato correspondiente (como `INT` o `DECIMAL`).

Para finalizar, se combinan estos datos JSON directamente con la tabla física de productos mediante un `INNER JOIN`. Como `OPENJSON` actúa como una tabla virtual, permite visualizar el precio actual del catálogo junto a la nueva propuesta de precio extraída del JSON, calculando además la diferencia entre ambos.

![alt text](img/image-6.png)
![alt text](img/image-7.png)
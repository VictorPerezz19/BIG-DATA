
# Clase 21 

# Ejercicio Propuesto P1: **Sistema de análisis de envíos logísticos**

## Enunciado

> 📖 Una empresa de logística recibe diariamente pedidos de envío. Cada pedido tiene un identificador, un destino y un peso, pero **el coste de transporte depende del tipo de envío**.
El equipo de Ingeniería de Datos quiere analizar estos pedidos sin modificar los registros originales. Para ello, debes construir un programa que combine:

- **Programación orientada a objetos:** para representar los envíos.
- **Herencia y polimorfismo:** para calcular sus costes según el tipo.
- **Comprehensions:** para filtrar y transformar colecciones de objetos.
- **Programación funcional:** para pasar funciones como argumentos y crear funciones que devuelvan otras funciones.
El resultado será un pequeño informe con los envíos caros, los tipos de envío disponibles y los importes finales tras aplicar un descuento.

## Reglas del negocio

Todos los envíos incluyen los siguientes datos:

| Atributo | Descripción |
| --- | --- |
| `envio_id` | Identificador único, por ejemplo `E01` |
| `destino` | Ciudad de destino |
| `peso` | Peso del paquete en kilogramos |

Hay tres modalidades, con las siguientes tarifas:

| Tipo de envío | Regla para calcular el coste (€) |
| --- | --- |
| Nacional | `peso * 2 + 3` |
| Internacional | `peso * 2 + 15` |
| Urgente | `(peso * 2) * 1.5` |

> **Importante:** Las tarifas son ficticias y se utilizan únicamente con fines educativos. Los importes se expresan en euros.

## Parte A. Crear la jerarquía de clases

### A.1. Superclase `Envio`

Implementa una clase `Envio` que:

25. Reciba `envio_id`, `destino` y `peso` en su constructor.
26. Almacene esos datos como atributos de instancia.
27. Implemente `calcular_coste()` con la tarifa base `peso * 2`.
28. Implemente `mostrar_informacion()`, que devuelva un **string** con el identificador, el destino y el peso.
### A.2. Subclases

Crea tres clases hijas de `Envio`:

- `EnvioNacional`
- `EnvioInternacional`
- `EnvioUrgente`
Cada subclase debe sobrescribir `calcular_coste()` para aplicar su tarifa. **Usa ****`super().calcular_coste()`** para obtener el coste base, sin repetir el cálculo `peso * 2`.

No es necesario añadir atributos nuevos a estas subclases ni redefinir sus constructores.

![Imagen](images/practica-16-oop-y-programacion-funcional/image-002.png)

## Parte B. Crear objetos y aplicar polimorfismo

Una vez implementadas las clases, crea **exactamente estos siete objetos**, en el orden indicado:

```python
# Ejecuta este bloque después de definir las cuatro clases.
envios = [
    EnvioNacional("E01", "Madrid", 2),
    EnvioInternacional("E02", "París", 3),
    EnvioUrgente("E03", "Sevilla", 4),
    EnvioNacional("E04", "Valencia", 5),
    EnvioInternacional("E05", "Roma", 1),
    EnvioUrgente("E06", "Bilbao", 2),
    EnvioNacional("E07", "Málaga", 1),
]
```

Recorre la colección y muestra para cada objeto su identificador y su coste. Debes utilizar **la misma llamada ****`envio.calcular_coste()`** independientemente de la clase concreta del objeto.

**Pregunta para responder en un comentario de código:** ¿Por qué esta llamada ejecuta una versión diferente de `calcular_coste()` dependiendo del objeto?

## Parte C. Aplicar comprehensions

Resuelve los tres apartados **sin utilizar ****`for`**** convencionales para construir las colecciones**. Puedes usar `for` dentro de las comprehensions.

### C.1. List comprehension: envíos de coste elevado

Crea una lista `envios_caros` con los **identificadores** de los envíos cuyo coste sea **mayor o igual a 12 €**.

Usa `calcular_coste()` dentro de la condición.

### C.2. Set comprehension: modalidades utilizadas

Crea un conjunto `tipos_envio` con los nombres de las clases de los objetos que aparecen en `envios`.

Pista: puedes obtener el nombre de la clase de un objeto con `type(objeto).__name__`.

### C.3. Dictionary comprehension: costes por envío

Crea un diccionario `costes_por_envio` que relacione cada `envio_id` con su coste calculado. Incluye **todos** los envíos.

## Parte D. Aplicar programación funcional

### D.1. Funciones como argumentos

Implementa la siguiente función genérica:

```python
def aplicar_operacion(funcion, valor):
    # Completar
    pass
```

Debe recibir una función y un valor, ejecutar la función recibida sobre ese valor y devolver el resultado.

Después, crea una función `redondear_euros(importe)` que devuelva el importe redondeado a dos decimales.

Comprueba que puedes llamar a `aplicar_operacion(redondear_euros, 12.345)` y obtener `12.35`.

### D.2. Función que devuelve otra función

Implementa `crear_descuento(porcentaje)`. Esta función debe **devolver otra función** que reciba un importe y aplique el descuento indicado.

Ejemplo del comportamiento requerido:

```python
descontar_10 = crear_descuento(10)
print(descontar_10(100))  # 90.0
```

La función interna debe conservar el porcentaje recibido por la función externa.

### D.3. Combinación de programación funcional y dictionary comprehension

Construye `costes_con_descuento`, un nuevo diccionario que:

29. Incluya **solo** los envíos cuyo coste original sea mayor o igual a 12 €.
30. Use el identificador del envío como clave.
31. Use como valor el coste tras aplicar un **10 % de descuento**.
32. Calcule ese valor combinando `aplicar_operacion()`, la función creada con `crear_descuento(10)` y `redondear_euros()`.
33. No modifique ningún objeto ni el diccionario `costes_por_envio`.
> Puedes realizar las dos operaciones sobre el valor con llamadas anidadas a `aplicar_operacion()`.

## Parte E. Mostrar el informe final

El programa debe imprimir los siguientes apartados, en este orden:

34. Coste calculado de cada envío.
35. Identificadores de `envios_caros`.
36. Modalidades de `tipos_envio`.
37. Diccionario `costes_por_envio`.
38. Diccionario `costes_con_descuento`.
Para presentar `tipos_envio` de forma ordenada, utiliza `sorted(tipos_envio)`; el conjunto original no tiene un orden garantizado.

### Resultados esperados

Puedes utilizar estos resultados para comprobar tu implementación. **No son una solución del código**.

```plain text
E01: 7.0 €
E02: 21.0 €
E03: 12.0 €
E04: 13.0 €
E05: 17.0 €
E06: 6.0 €
E07: 5.0 €

Envíos caros: ['E02', 'E03', 'E04', 'E05']

Tipos de envío: ['EnvioInternacional', 'EnvioNacional', 'EnvioUrgente']

Costes por envío: {'E01': 7.0, 'E02': 21.0, 'E03': 12.0, 'E04': 13.0, 'E05': 17.0, 'E06': 6.0, 'E07': 5.0}

Costes con descuento: {'E02': 18.9, 'E03': 10.8, 'E04': 11.7, 'E05': 15.3}
```

## 8. Restricciones

- Deben existir **cuatro clases**: una superclase y tres subclases.
- Las tres subclases deben usar **herencia, sobrescritura de métodos y ****`super()`**.
- El cálculo del coste debe realizarse mediante **polimorfismo**; evita cadenas de `if/elif` que comprueben el tipo de envío.
- Debes emplear al menos **una list comprehension, una set comprehension y dos dictionary comprehensions**.
- Debes incluir **una función que reciba otra función** y **una función que devuelva otra función**.
- No utilices `map()`, `filter()`, `reduce()`, Pandas ni bibliotecas externas: trabaja con los conceptos estudiados.
- Los objetos y los datos originales no deben modificarse durante la generación del informe.
---

# Ejercicio propuesto P2. Procesamiento de pedidos de una tienda online

### Enunciado

> 📖 Una tienda online almacena los pedidos recibidos durante una jornada en una lista de diccionarios. El departamento de análisis necesita seleccionar los pedidos completados, calcular su importe con impuestos y obtener el total de facturación correspondiente.
Desarrolla un programa en Python utilizando **funciones ****`lambda`**** y las funciones de orden superior ****`filter()`****, ****`map()`**** y ****`reduce()`**.

### Datos iniciales

```python
pedidos = [
    {"pedido_id": "P001", "cliente": "Ana", "importe": 120.0, "estado": "completado"},
    {"pedido_id": "P002", "cliente": "Luis", "importe": 80.0, "estado": "pendiente"},
    {"pedido_id": "P003", "cliente": "Marta", "importe": 250.0, "estado": "completado"},
    {"pedido_id": "P004", "cliente": "Pedro", "importe": 60.0, "estado": "cancelado"},
    {"pedido_id": "P005", "cliente": "Lucía", "importe": 150.0, "estado": "completado"},
]
```

### Actividades

39. **Filtrado con ****`filter()`**. Obtén una nueva lista que contenga únicamente los pedidos cuyo `estado` sea `"completado"`. Utiliza una función `lambda` como criterio de selección.
40. **Transformación con ****`map()`**. A partir de los pedidos completados, genera una nueva lista de diccionarios con los campos `pedido_id`, `cliente` e `importe_final`. El `importe_final` será el importe original más un **21 % de IVA**. Redondea el resultado a dos decimales. No modifiques los diccionarios originales.
41. **Acumulación con ****`reduce()`**. Calcula la suma de todos los `importe_final` de los pedidos completados. Usa un acumulador inicial de `0`.
42. **Función ****`lambda`**** independiente**. Define una función `lambda` que reciba un importe y devuelva `"Alto"` si es mayor o igual a 200 €, y `"Normal"` en caso contrario. Aplícala a los importes finales mediante `map()` para generar una lista de clasificaciones.
43. **Presentación**. Muestra los pedidos completados, los pedidos transformados, las clasificaciones y la facturación total.
### Requisitos

- Utiliza `lambda` al menos en las operaciones de filtrado, transformación y clasificación.
- Utiliza obligatoriamente `filter()`, `map()` y `reduce()`.
- Importa `reduce` desde `functools`.
- Convierte a lista los resultados de `filter()` y `map()` cuando necesites mostrarlos o reutilizarlos.
- Mantén sin cambios la lista original `pedidos`.
### Comprobaciones

Al ejecutar el programa, verifica que:

- Se seleccionan **3 pedidos completados**.
- Los importes finales son **145.20 €, 302.50 € y 181.50 €**, en el mismo orden que los pedidos originales.
- La facturación total con IVA es **629.20 €**.
- Las clasificaciones son **`["Normal", "Alto", "Normal"]`**.
---

# Ejercicio propuesto P3. Análisis de ejecuciones de pipelines de datos

> 📖
### Enunciado

Un equipo de ingeniería de datos registra la duración, el volumen procesado y el resultado de las ejecuciones de varios pipelines ETL. El objetivo es elaborar un pequeño informe con las ejecuciones correctas, los datos procesados y el consumo de tiempo de ejecución.

Desarrolla el procesamiento utilizando **`lambda`****, ****`filter()`****, ****`map()`****, ****`reduce()`**** y ****`sorted()`**, evitando modificar los registros originales.

### Datos iniciales

```python
ejecuciones = [
    {"pipeline": "ventas", "duracion_min": 18, "registros": 12000, "estado": "ok"},
    {"pipeline": "clientes", "duracion_min": 32, "registros": 8000, "estado": "ok"},
    {"pipeline": "inventario", "duracion_min": 12, "registros": 0, "estado": "error"},
    {"pipeline": "facturas", "duracion_min": 45, "registros": 15000, "estado": "ok"},
    {"pipeline": "devoluciones", "duracion_min": 26, "registros": 4000, "estado": "ok"},
    {"pipeline": "proveedores", "duracion_min": 15, "registros": 0, "estado": "error"},
]
```

### Actividades

44. **Filtrado de ejecuciones exitosas**. Usa `filter()` y una función `lambda` para obtener únicamente los registros cuyo `estado` sea `"ok"`.
45. **Detección de ejecuciones lentas**. A partir de las ejecuciones exitosas, crea otra lista con aquellas cuya duración sea **superior a 25 minutos**.
46. **Transformación de datos**. Utiliza `map()` y `lambda` para crear una nueva lista de diccionarios con estos campos:
- `pipeline`: nombre del pipeline.
- `duracion_min`: duración original.
- `duracion_seg`: duración convertida a segundos.
- `registros`: número de registros procesados.
47. **Total de registros procesados**. Utiliza `reduce()` con valor inicial `0` para sumar los registros de todas las ejecuciones exitosas.
48. **Tiempo total de procesamiento**. Utiliza otra llamada a `reduce()` para sumar la duración, en minutos, de las ejecuciones exitosas.
49. **Ordenación**. Ordena los pipelines exitosos de **mayor a menor duración** mediante `sorted()` y una función `lambda` aplicada al parámetro `key`.
50. **Informe final**. Muestra el número de ejecuciones exitosas, los pipelines lentos, la lista transformada, el total de registros, el tiempo acumulado y los nombres de los pipelines ordenados por duración.
### Requisitos

- Utiliza **al menos dos llamadas a ****`filter()`**, una a `map()`, dos a `reduce()` y una a `sorted()`.
- Emplea funciones `lambda` en las operaciones anteriores.
- Usa `list()` para materializar los resultados que corresponda.
- No utilices bibliotecas externas como `pandas` o `numpy`.
- No modifiques la lista original `ejecuciones`.
### Comprobaciones

Al ejecutar el programa, verifica que:

- Existen **4 ejecuciones exitosas**.
- Los pipelines lentos son **`clientes`****, ****`facturas`**** y ****`devoluciones`**.
- Se procesaron **39 000 registros** en las ejecuciones exitosas.
- El tiempo total de estas ejecuciones es **121 minutos**.
- El orden de mayor a menor duración es: **`facturas`****, ****`clientes`****, ****`devoluciones`****, ****`ventas`**.
---

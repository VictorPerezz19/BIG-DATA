# 🧗🏽‍♂️ Practica 16 - OOP y Programación Funcional

# Clase 20: 

> Ejercicio 1 . Tomando como referencia el ejemplo anterior crear una Superclase llamada Vehículo con sus respectivos atributos comunes. Luego crear al menos tres subclases (con sus atributos adicionales) del tipo: Coche, Moto, Camión, Autobús. Crear por lo menos un objeto de cada subclase y muestra en pantalla los resultados.

# Ejercicio P1. Sistema de gestión de empleados

### Enunciado

> Una empresa tecnológica necesita desarrollar un programa para gestionar la información de sus empleados. Actualmente cuenta con tres tipos de trabajadores: desarrolladores, analistas de datos y administradores de sistemas.

Debes desarrollar una estructura de clases basada en herencia que permita representar a los distintos trabajadores sin repetir atributos ni métodos comunes.

### Requisitos

1. Crear una superclase `Empleado` con los atributos `id_empleado`, `nombre`, `salario_base` y `departamento`.
2. Implementar un método `mostrar_informacion()` que muestre los datos del empleado.
3. Crear tres subclases:
- `Desarrollador`: añadir los atributos `lenguaje_principal` y `nivel`.
- `AnalistaDatos`: añadir los atributos `herramienta_bi` y `especialidad`.
- `AdministradorSistemas`: añadir los atributos `sistema_operativo` y `certificacion`.
4. Sobrescribir `mostrar_informacion()` en las tres subclases para incluir sus atributos específicos.
5. Crear al menos dos objetos de cada subclase.
6. Almacenar los seis objetos en una única lista llamada `empleados`.
7. Recorrer la lista e imprimir la información de todos los empleados.
### Salida esperada (orientativa)

```plain text
ID: E001
Nombre: Ana López
Departamento: Desarrollo
Salario base: 2800 €
Lenguaje principal: Python
Nivel: Senior

ID: E002
Nombre: Carlos Pérez
Departamento: Datos
Salario base: 2600 €
Herramienta BI: Power BI
Especialidad: Análisis de ventas

ID: E003
Nombre: Laura Gómez
Departamento: Infraestructura
Salario base: 2900 €
Sistema operativo: Linux
Certificación: AZ-104
```

La salida anterior representa únicamente tres empleados de ejemplo. Tu programa debe mostrar los seis.

---

# Ejercicio P2. Refactorización de un sistema de dispositivos IoT

### Enunciado

> Una empresa especializada en soluciones de *Smart Agriculture* ha desarrollado un programa para gestionar los dispositivos IoT instalados en diferentes explotaciones agrícolas.
El programa funciona, pero presenta un problema de diseño: **todos los tipos de sensores se representan mediante una única clase**, que contiene atributos que no corresponden a todos los dispositivos.

Tu tarea consiste en **refactorizar el código utilizando herencia**, creando una superclase y cuatro clases hijas.

### Código original que debes refactorizar

```python
class DispositivoIoT:
    def __init__(
        self,
        device_id,
        nombre,
        ubicacion,
        tipo,
        valor,
        unidad,
        profundidad=None,
        calibracion=None,
        altitud=None,
        precision=None,
        orientacion=None,
        velocidad_maxima=None,
        capacidad=None,
        nivel_bateria=None
    ):
        self.device_id = device_id
        self.nombre = nombre
        self.ubicacion = ubicacion
        self.tipo = tipo
        self.valor = valor
        self.unidad = unidad

        self.profundidad = profundidad
        self.calibracion = calibracion
        self.altitud = altitud
        self.precision = precision
        self.orientacion = orientacion
        self.velocidad_maxima = velocidad_maxima
        self.capacidad = capacidad
        self.nivel_bateria = nivel_bateria

    def mostrar_informacion(self):
        print("ID:", self.device_id)
        print("Nombre:", self.nombre)
        print("Ubicación:", self.ubicacion)
        print("Tipo:", self.tipo)
        print("Valor:", self.valor, self.unidad)

        if self.tipo == "HUMEDAD":
            print("Profundidad:", self.profundidad)
            print("Calibración:", self.calibracion)

        elif self.tipo == "TEMPERATURA":
            print("Altitud:", self.altitud)
            print("Precisión:", self.precision)

        elif self.tipo == "VIENTO":
            print("Orientación:", self.orientacion)
            print("Velocidad máxima:", self.velocidad_maxima)

        elif self.tipo == "TANQUE":
            print("Capacidad:", self.capacidad)
            print("Nivel de batería:", self.nivel_bateria)


sensor1 = DispositivoIoT(
    "DEV001", "Sensor de suelo", "Parcela A",
    "HUMEDAD", 45, "%",
    profundidad=30, calibracion="Automática"
)

sensor2 = DispositivoIoT(
    "DEV002", "Sensor ambiental", "Parcela B",
    "TEMPERATURA", 26, "°C",
    altitud=650, precision=0.5
)

sensor3 = DispositivoIoT(
    "DEV003", "Anemómetro", "Parcela C",
    "VIENTO", 18, "km/h",
    orientacion="Norte", velocidad_maxima=80
)

sensor4 = DispositivoIoT(
    "DEV004", "Tanque principal", "Parcela A",
    "TANQUE", 75, "%",
    capacidad=5000, nivel_bateria=90
)

dispositivos = [sensor1, sensor2, sensor3, sensor4]

for dispositivo in dispositivos:
    dispositivo.mostrar_informacion()
    print("-" * 40)
```

### Requisitos de refactorización

Debes transformar el programa original en una estructura de cinco clases:

![Imagen](images/practica-16-oop-y-programacion-funcional/image-001.png)

La clase `DispositivoIoT` debe contener únicamente los atributos compartidos por todos los dispositivos: `device_id`, `nombre`, `ubicacion`, `valor` y `unidad`.

También debe implementar el método `mostrar_informacion()`.

Cada subclase debe añadir exclusivamente los atributos que necesita:

| Subclase | Atributos adicionales |
| --- | --- |
| `SensorHumedad` | `profundidad`, `calibracion` |
| `SensorTemperatura` | `altitud`, `precision` |
| `SensorViento` | `orientacion`, `velocidad_maxima` |
| `SensorTanque` | `capacidad`, `nivel_bateria` |

Cada subclase debe sobrescribir el método `mostrar_informacion()` para mostrar los atributos comunes y los específicos de su dispositivo.

8. Crear al menos dos objetos de cada subclase, obteniendo un total de ocho dispositivos.
9. Almacenar todos los objetos en una única lista llamada `dispositivos`.
10. Recorrer la lista y ejecutar `mostrar_informacion()` para cada dispositivo.
11. Utilizar `isinstance()` para identificar el tipo de dispositivo y mostrar un mensaje personalizado.
12. Comprobar que los objetos no contienen atributos innecesarios utilizando `vars()`.
### Salida esperada (orientativa)

```plain text
ID: DEV001
Nombre: Sensor de suelo
Ubicación: Parcela A
Valor: 45 %
Profundidad: 30 cm
Calibración: Automática
Categoría: Sensor de humedad
----------------------------------------

ID: DEV002
Nombre: Sensor ambiental
Ubicación: Parcela B
Valor: 26 °C
Altitud: 650 m
Precisión: 0.5 °C
Categoría: Sensor de temperatura
----------------------------------------
```

**Resultado esperado:** El nuevo programa debe conservar la funcionalidad original, eliminar los atributos innecesarios y aprovechar la herencia para reducir la duplicación de código.

---

# Ejercicio P3. Gestión de recursos de un laboratorio de Big Data

### Enunciado

> Un centro de formación tecnológica necesita desarrollar una aplicación para gestionar los recursos informáticos utilizados en sus laboratorios de Big Data e Inteligencia Artificial.
El laboratorio dispone de ordenadores, servidores y dispositivos de procesamiento Edge AI.

Debes implementar un sistema basado en herencia para organizar estos recursos, consultar su información y calcular su consumo eléctrico.

### Requisitos

Desarrollar una clase `RecursoComputacional` con los siguientes atributos:

- `id_recurso`: identificador único.
- `nombre`: nombre del equipo.
- `fabricante`: fabricante del dispositivo.
- `potencia_w`: potencia eléctrica en vatios.
- `horas_uso`: horas acumuladas de funcionamiento.
La superclase debe incluir estos métodos:

- `mostrar_informacion()`: muestra los atributos comunes.
- `calcular_consumo()`: devuelve el consumo eléctrico acumulado en kWh, calculado como `(potencia_w * horas_uso) / 1000`.
| Subclase | Atributos específicos |
| --- | --- |
| `Ordenador` | `procesador`, `ram_gb`, `sistema_operativo` |
| `Servidor` | `num_cpu`, `ram_gb`, `almacenamiento_tb` |
| `DispositivoEdge` | `modelo_gpu`, `memoria_gpu_gb`, `tipo_inferencia` |

Cada subclase debe sobrescribir el método `mostrar_informacion()` para mostrar sus atributos específicos.

13. Crear al menos dos objetos de cada subclase.
14. Guardar todos los objetos en una lista `recursos`.
15. Recorrer la lista para mostrar la información de cada recurso.
16. Calcular el consumo eléctrico individual de cada dispositivo.
17. Calcular el consumo total acumulado de todos los recursos.
18. Utilizar `isinstance()` para contar cuántos objetos hay de cada subclase.
19. Identificar qué dispositivo tiene el mayor consumo eléctrico.
### Salida esperada (orientativa)

```plain text
========== LABORATORIO BIG DATA ==========

Recurso: PC-01
Tipo: Ordenador
Fabricante: Dell
Procesador: Intel Core i7
RAM: 32 GB
Sistema operativo: Windows 11
Consumo acumulado: 12.5 kWh

Recurso: SRV-01
Tipo: Servidor
Fabricante: HPE
Número de CPU: 2
RAM: 128 GB
Almacenamiento: 4 TB
Consumo acumulado: 42.0 kWh

========== RESUMEN DEL LABORATORIO ==========

Ordenadores: 2
Servidores: 2
Dispositivos Edge: 2

Consumo total: 78.5 kWh
Dispositivo de mayor consumo: SRV-01
```

> Los valores anteriores son orientativos y deben corresponder a los datos de los objetos que crees.

> 📖 Ejercicio 2. Crea 2 ejemplos de polimorfismo mediante ***duck typing***** .**

# Ejercicio P4: Polimorfismo en un sistema de procesamiento de datos

> 📖
## 📌 Enunciado

Una empresa de Ingeniería de Datos necesita desarrollar una aplicación que permita procesar archivos procedentes de diferentes fuentes.

Actualmente, la empresa trabaja con tres formatos de archivos: **CSV, JSON y TXT**.

Cada tipo de archivo requiere un procesamiento diferente, pero todos deben permitir ejecutar una misma acción: `procesar()`.

Debes desarrollar una solución utilizando **programación orientada a objetos, herencia simple y polimorfismo**, sin utilizar `super()` ni herencia múltiple.

## Parte A. Crear la superclase

Crea una clase llamada `ArchivoDatos` que contenga los siguientes atributos:

| Atributo | Descripción |
| --- | --- |
| `nombre` | Nombre del archivo. |
| `tamano` | Tamaño del archivo en MB. |

La clase debe implementar estos métodos:

- `mostrar_informacion()`: muestra el nombre y el tamaño del archivo.
- `procesar()`: muestra el mensaje `"Procesamiento genérico de archivo"`.
## Parte B. Crear las subclases

Crea tres clases hijas que hereden de `ArchivoDatos`.

Cada clase debe sobrescribir el método `procesar()` para mostrar un comportamiento diferente.

| Subclase | Comportamiento de `procesar()` |
| --- | --- |
| `ArchivoCSV` | Lee registros separados por comas y los transforma en filas. |
| `ArchivoJSON` | Interpreta objetos JSON y extrae sus propiedades. |
| `ArchivoTXT` | Lee las líneas de texto y realiza una limpieza básica. |

Cada clase hija debe utilizar los atributos heredados `nombre` y `tamano`.

## Parte C. Crear los objetos

Crea los siguientes objetos:

```python
archivo1 = ArchivoCSV("ventas.csv", 15)
archivo2 = ArchivoJSON("sensores.json", 8)
archivo3 = ArchivoTXT("logs.txt", 25)
```

## Parte D. Aplicar polimorfismo

Crea una función llamada `ejecutar_procesamiento()` que reciba un objeto de cualquiera de las tres subclases.

La función debe ejecutar los métodos:

```python
archivo.mostrar_informacion()
archivo.procesar()
```

**Importante:** La función no debe utilizar `if`, `elif`, `isinstance()` ni `type()` para determinar qué clase de archivo está procesando.

## Parte E. Procesar múltiples archivos

Crea una lista que contenga los tres objetos anteriores.

Recorre la lista utilizando un bucle `for` y llama a la función `ejecutar_procesamiento()` para cada objeto.

### Salida esperada

```plain text
Nombre: ventas.csv
Tamaño: 15 MB
Procesando archivo CSV: ventas.csv
Leyendo registros separados por comas...

Nombre: sensores.json
Tamaño: 8 MB
Procesando archivo JSON: sensores.json
Extrayendo propiedades de los objetos JSON...

Nombre: logs.txt
Tamaño: 25 MB
Procesando archivo TXT: logs.txt
Leyendo líneas y realizando limpieza básica...
```

## Parte F. Ampliación del sistema

La empresa comienza a recibir archivos de un nuevo formato: **XML**.

Debes incorporar una nueva clase llamada `ArchivoXML` que herede de `ArchivoDatos`.

Esta clase debe sobrescribir `procesar()` para mostrar:

```plain text
Procesando archivo XML: configuracion.xml
Analizando etiquetas y atributos XML...
```

Crea un objeto `ArchivoXML`, añádelo a la lista anterior y comprueba que puede procesarse correctamente.

**Condición importante:** No puedes modificar la función `ejecutar_procesamiento()` para incorporar el nuevo formato.

## Preguntas 

20. ¿Qué métodos heredan las clases hijas de `ArchivoDatos`?
21. ¿Por qué las subclases sobrescriben el método `procesar()`?
22. ¿Dónde se aplica exactamente el polimorfismo en este ejercicio?
23. ¿Por qué no necesitamos utilizar `if` o `elif` para identificar cada tipo de archivo?
24. ¿Qué ventaja ofrece el polimorfismo cuando incorporamos la clase `ArchivoXML`?
---

> **Restricciones del ejercicio:** se permite herencia simple, sobrescritura de métodos, listas de objetos y funciones que reciben objetos como argumentos. No se permite utilizar `super()`, herencia múltiple ni estructuras condicionales para seleccionar el comportamiento de cada subclase.

**Nota:** No es necesario leer archivos reales del disco. El procesamiento se simulará mostrando los mensajes correspondientes mediante `print()`.

---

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


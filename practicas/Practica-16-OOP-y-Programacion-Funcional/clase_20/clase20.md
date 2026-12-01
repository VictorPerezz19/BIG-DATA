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

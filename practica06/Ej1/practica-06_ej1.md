# Ejercicio 1: Exploración de servicios de base de datos relacionales de Azure
**Explore Azure SQL Database**

---

## 1. Aprovisionamiento del recurso Azure SQL Database

En esta sección, creamos un servidor de base de datos y una base de datos vacía para almacenar la información de nuestro concesionario de coches ficticio.

**Pasos realizados:**
* Se buscó y seleccionó el recurso "Azure SQL" en el Marketplace.
* Se configuró la base de datos `Dealership` bajo un nuevo grupo de recursos.
* Se creó un nuevo servidor con autenticación SQL.
* Se configuró el acceso de red como "Public endpoint" y se añadió la IP del cliente actual al firewall.
* Se revisaron y confirmaron los ajustes, finalizando la implementación.

>
![alt text](img/image-1.png)

**Explicación:**
Se han aprovisionado tres recursos principales en Azure: un **grupo de recursos** (como contenedor lógico), un **servidor lógico de SQL** (`servidor-dealership-victor`) y una **base de datos individual vacía** (`Dealership`). La configuración de red para permitir la IP del cliente actual es obligatoria porque el firewall de Azure bloquea las conexiones externas no deseadas de forma predeterminada. Al añadir la IP, se crea una regla en el firewall que otorga acceso a este equipo específico para poder conectarse al editor de consultas y ejecutar los scripts SQL durante la práctica.

---

## 2. Creación de tablas y adición de datos de muestra

Una vez creada la base de datos, accedimos al "Editor de consultas (versión preliminar)" para interactuar con ella mediante sentencias SQL. 

Primero, creamos las tablas relacionales `Manufacturer` (Fabricante) y `Vehicle` (Vehículo):

```sql
CREATE TABLE Manufacturer
(
    ManufacturerID   INT          PRIMARY KEY,
    ManufacturerName NVARCHAR(50) NOT NULL,
    Country          NVARCHAR(50)
);

CREATE TABLE Vehicle
(
    VehicleID      INT            PRIMARY KEY,
    ModelName      NVARCHAR(50)   NOT NULL,
    ManufacturerID INT            NOT NULL,
    ModelYear      INT,
    BodyType       NVARCHAR(30),
    ListPrice      DECIMAL(10, 2),
    FOREIGN KEY (ManufacturerID) REFERENCES Manufacturer(ManufacturerID)
);
```

> 
![alt text](img/image-2.png)

Posteriormente, insertamos los datos de prueba en ambas tablas:

>
![alt text](img/imagen-3.png)

**Explicación:**
* Una clave primaria (Primary Key) es un campo que identifica de forma única cada fila dentro de una tabla. En nuestro ejemplo, ManufacturerID asegura que no existan dos fabricantes con el mismo número identificador, y VehicleID hace lo mismo para cada coche.

* Una clave foránea (Foreign Key) es un campo en una tabla que hace referencia a la clave primaria de otra tabla, estableciendo un vínculo entre ambas. En este caso, la columna ManufacturerID dentro de la tabla Vehicle actúa como clave foránea, conectando cada vehículo con su fabricante correspondiente en la tabla Manufacturer. Esto es lo que hace que la base de datos sea "relacional".

---

## 3. Consulta de los datos

Con la base de datos poblada, realizamos varias consultas para explorar la información.

### Consulta General
Se ejecutó `SELECT * FROM Vehicle;` para ver todos los datos de los vehículos.

>
![alt text](img/imagen-4.png)

### Filtrado y Ordenación
Filtramos los vehículos que cuestan menos de $30,000 y los ordenamos por precio usando las cláusulas `WHERE` y `ORDER BY`.

```sql
SELECT ModelName, BodyType, ListPrice
FROM Vehicle
WHERE ListPrice < 30000
ORDER BY ListPrice;
```

>
![alt text](img/image-5.png)

### Combinación de Tablas (JOIN)
Finalmente, combinamos la tabla de vehículos con la de fabricantes usando `INNER JOIN` para ver el nombre del modelo junto al nombre y país de su fabricante.

```sql
SELECT
    v.ModelName,
    m.ManufacturerName,
    m.Country,
    v.ListPrice
FROM Vehicle AS v
INNER JOIN Manufacturer AS m
    ON v.ManufacturerID = m.ManufacturerID
ORDER BY m.ManufacturerName;
```

>
![alt text](img/image-6.png)

**Explicación:**
* [AÑADE TU EXPLICACIÓN AQUÍ: Comenta qué hace exactamente la instrucción JOIN y por qué es útil en bases de datos relacionales]*

---

## 4. Limpieza de recursos

Para evitar costes innecesarios, se procedió a eliminar todos los recursos creados durante esta práctica.

**Pasos realizados:**
* Se navegó al grupo de recursos creado al inicio.
* Se seleccionó "Eliminar grupo de recursos", confirmando la acción con el nombre del grupo.

>
![alt text](img/image-7.png)

**Explicación:**
* Borrar el grupo de recursos entero es la mejor práctica al finalizar un laboratorio porque actúa como un contenedor lógico para múltiples servicios. Al eliminar el grupo, Azure elimina automáticamente y en un solo paso todos los recursos dependientes que contiene en su interior (el servidor SQL, la base de datos, las configuraciones de red y almacenamiento). Esto garantiza que no quede ningún servicio ejecutándose en segundo plano que pueda generar costes imprevistos o consumir cuota de la suscripción.
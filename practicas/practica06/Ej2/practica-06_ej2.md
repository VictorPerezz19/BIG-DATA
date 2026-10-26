## 1. Aprovisionamiento de una cuenta de Azure Storage

En esta sección, creamos una cuenta de Azure Storage que servirá como contenedor principal para todos los servicios de almacenamiento no relacional (blobs, archivos, colas y tablas).

**Pasos realizados:**
* Se creó un nuevo grupo de recursos.
* Se configuró una cuenta de almacenamiento con rendimiento Estándar y redundancia LRS (Locally-redundant storage).
* Se desactivaron las opciones de "Soft delete" en la protección de datos para evitar conflictos posteriores con el espacio de nombres jerárquico.

> 
![alt text](img/image.png)

**Explicación:**
* Un **Storage Account** (Cuenta de almacenamiento) es el recurso principal que proporciona un espacio de nombres único en Azure para agrupar y administrar los datos. Se eligió el rendimiento **Estándar** y la redundancia **LRS** (Almacenamiento con redundancia local) porque es la opción más económica y adecuada para este entorno de prueba. LRS mantiene tres copias sincrónicas de los datos dentro de un único centro de datos físico en la región principal, lo que ofrece la durabilidad necesaria para el laboratorio sin incurrir en los costes adicionales de la replicación geográfica.

---

## 2. Exploración de Blob Storage

En esta sección, creamos un contenedor para almacenar datos blob y observamos cómo funcionan las carpetas virtuales en un espacio de nombres plano (Flat namespace).

**Pasos realizados:**
* Se creó un contenedor llamado `data` con nivel de acceso Privado.
* Se subió el archivo `product1.json` especificando una ruta de carpeta virtual (`product_data`).
* Se comprobó que, al usar un espacio de nombres plano, las carpetas son solo prefijos en el nombre del archivo y no objetos reales que se puedan administrar.

>
![alt text](img/image-1.png)
![alt text](img/image-2.png)

**Explicación:**
* En un Blob Storage tradicional con un espacio de nombres plano (Flat namespace), las carpetas no existen físicamente como objetos reales. Cuando creamos la "carpeta" `product_data`, en realidad solo le indicamos a Azure que añada ese prefijo al nombre del archivo (quedando internamente como `product_data/product1.json`). Al ser carpetas virtuales, la interfaz gráfica simula su existencia visualmente, pero no podemos interactuar con ellas a nivel de sistema; por eso no aparecen opciones para modificar sus permisos de acceso (ACLs) ni para renombrarlas sin tener que copiar y borrar los blobs individuales uno a uno.

---

## 3. Exploración de Azure Data Lake Storage Gen2

En esta sección, actualizamos la cuenta de almacenamiento para habilitar el espacio de nombres jerárquico (Hierarchical namespace), transformando las carpetas virtuales en directorios reales.

**Pasos realizados:**
* Se ejecutó el proceso "Data Lake Gen2 upgrade" desde la configuración de la cuenta.
* Se subió un segundo archivo (`product2.json`) a la carpeta `product_data`.
* Se verificó que ahora la carpeta cuenta con opciones de gestión (como renombrar o modificar permisos mediante ACLs).

![alt text](img/image-3.png)
![alt text](img/image-4.png)

**Explicación:**
* Habilitar el **Espacio de nombres jerárquico (Hierarchical namespace)** transforma la cuenta de Blob Storage tradicional en un Data Lake Gen2, convirtiendo las carpetas virtuales en directorios reales. Esto aporta dos ventajas fundamentales: permite realizar operaciones a nivel de directorio de forma segura y atómica (como renombrar una carpeta al instante sin tener que reescribir todos los archivos que contiene) y proporciona un control de acceso granular mediante Listas de Control de Acceso (ACL) similares a las de Linux. Esto es esencial para organizar grandes volúmenes de datos y para cargas de trabajo de análisis Big Data con herramientas como Spark o Hadoop.

---

## 4. Exploración de Azure Files

En esta sección, configuramos un recurso compartido de archivos en la nube que actúa como una unidad de red tradicional.

**Pasos realizados:**
* Se creó un "Classic file share" llamado `files` con el nivel "Transaction optimized".
* Se desactivó la copia de seguridad para este entorno de laboratorio.
* Se exploró el panel "Connect" para revisar los scripts de montaje para Windows, Linux y macOS.

![alt text](img/image-5.png)

**Explicación:**
* **Azure Files** proporciona recursos compartidos de archivos en la nube totalmente administrados a los que se puede acceder mediante protocolos estándar (como SMB o NFS). A diferencia de Blob Storage, que está diseñado para el almacenamiento de objetos mediante API REST, Azure Files está pensado principalmente para escenarios de **"lift-and-shift"** (migración directa). Esto significa que si una empresa tiene aplicaciones heredadas que dependen de un sistema de archivos tradicional (leyendo y escribiendo en una unidad de red mapeada, como por ejemplo la "Z:"), pueden migrar a la nube usando Azure Files sin necesidad de reescribir el código de la aplicación. Actúa como un complemento a Blob Storage, soportando bloqueos de archivos nativos del sistema operativo y permitiendo el acceso híbrido desde máquinas virtuales, contenedores o servidores locales.

---

## 5. Limpieza de recursos

Para finalizar la práctica y evitar incurrir en costes adicionales en la suscripción, se eliminaron los recursos utilizados.

**Pasos realizados:**
* Se navegó al grupo de recursos creado al inicio de la práctica.
* Se seleccionó "Eliminar grupo de recursos", confirmando la acción al escribir el nombre del grupo.

![alt text](img/image-6.png)

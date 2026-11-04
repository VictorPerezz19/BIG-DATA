# Lab 04 - Protección de objetos en Unity Catalog

## Autor

**Víctor Pérez Martínez**

## Descripción

Este repositorio contiene la documentación y las evidencias del laboratorio 04
del curso **DP-750T00 - Implement Data Engineering Solutions using Azure
Databricks**.

El laboratorio muestra cómo proteger objetos de datos en **Unity Catalog** y
cómo administrar secretos mediante **Azure Key Vault**. El escenario se basa en
la plataforma de datos de NorthMart Retail.

## Objetivos

- Crear un catálogo, un esquema y una tabla en Unity Catalog.
- Conceder permisos a un grupo de usuarios de Databricks.
- Aplicar filtrado de filas según la región del usuario.
- Aplicar y retirar una máscara sobre una columna con información personal.
- Crear un Azure Key Vault y configurar una política de acceso.
- Crear un secret scope en Databricks respaldado por Azure Key Vault.
- Recuperar secretos desde Python y SQL sin exponer su valor.
- Limpiar todos los objetos creados durante el laboratorio.

## Requisitos

Para realizar el laboratorio se necesita:

- Una suscripción activa de Microsoft Azure.
- Un workspace de Azure Databricks con permisos suficientes para:
  - Crear y modificar objetos de Unity Catalog.
  - Administrar grupos y permisos.
  - Crear un secret scope.
- Acceso al Portal de Azure para crear y configurar un Key Vault.
- Permisos para crear una política de acceso con las operaciones `Get` y `List`
  sobre secretos.
- Un entorno de Databricks con **Serverless compute** o un compute compatible
  con las operaciones del laboratorio.
- Una cuenta de usuario que pueda añadirse al grupo de analistas.

## Cómo ejecutar el laboratorio

Este repositorio no contiene una aplicación para ejecutar con `npm`, `pip` o
un comando local. Las instrucciones y las consultas se ejecutan en Azure
Databricks.

### 1. Preparar Databricks

1. Accede a tu workspace de Azure Databricks.
2. Crea el grupo `retail-analysts` y añade tu usuario como miembro.
3. Importa el notebook oficial desde esta URL:

   <https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/04-secure-unity-catalog-objects.ipynb>

4. Abre el notebook importado.
5. Selecciona **Serverless compute** o un recurso de cómputo compatible.
6. Ejecuta las celdas en el orden indicado por el notebook.

### 2. Configurar Azure Key Vault

En el Portal de Azure:

1. Crea un Key Vault en la misma región que Databricks.
2. Usa el nivel de precios **Standard**.
3. Configura el modelo de permisos como **Vault access policy**.
4. Añade una política para tu usuario con permisos de secretos:
   - `Get`
   - `List`
5. Crea el secreto:

   - **Nombre:** `loyalty-api-key`
   - **Valor:** utiliza el valor indicado por el laboratorio o uno de prueba
     equivalente.

6. Copia el **Vault URI** y el **Resource ID** del Key Vault.

### 3. Crear el secret scope

En Databricks, abre la URL siguiente sustituyendo el dominio por el de tu
workspace:

```text
https://<url-del-workspace-de-databricks>#secrets/createScope
```

Configura el scope con estos valores:

- **Scope Name:** `retail-kv-scope`
- **Manage Principal:** `All workspace users`
- **DNS Name:** Vault URI de Azure Key Vault
- **Resource ID:** Resource ID de Azure Key Vault

Después, ejecuta las celdas del notebook correspondientes al acceso al
secreto:

```python
secrets = dbutils.secrets.list("retail-kv-scope")
api_key = dbutils.secrets.get(
    scope="retail-kv-scope",
    key="loyalty-api-key",
)
```

El valor del secreto debe aparecer redactado por Databricks. No debe
almacenarse en este repositorio ni imprimirse de forma que quede expuesto.

## Contenido del laboratorio

### Ejercicio 1: Control de acceso

Se crean los objetos principales:

- Catálogo: `retail_catalog`
- Esquema: `retail_catalog.security_lab`
- Tabla: `retail_catalog.security_lab.customers`
- Grupo: `retail-analysts-victor`

Al grupo se le conceden los privilegios necesarios para usar el catálogo, usar
el esquema y consultar la tabla.

### Ejercicio 2: Filtrado por filas

Se crea la función `region_filter`, que permite consultar los registros de la
región `North` y contempla el acceso completo del usuario autorizado. Después,
la función se aplica como filtro de filas sobre la columna `region`.

### Ejercicio 3: Enmascaramiento de columnas

Se crea la función `mask_email` para proteger la columna `email`. La máscara
devuelve el correo real al usuario autorizado y un valor anonimizado al resto
de usuarios.

### Ejercicio 4: Secretos de Azure Key Vault

Se configura un secret scope de Databricks vinculado a Azure Key Vault. El
secreto `loyalty-api-key` se recupera mediante Python y SQL sin guardar la
clave directamente en el código.

## Estructura del proyecto

```text
lab04-DP750/
├── README.md
├── lab04.md
├── notebook.md
└── img/
    ├── aplicar-filtro-filas.png
    ├── aplicar-mascara-email.png
    ├── ...
    └── verificacion-privilegios-tabla.png
```

### Archivos principales

- **`README.md`**: información general, requisitos, ejecución y estructura del
  proyecto.
- **`lab04.md`**: guía paso a paso para preparar Databricks, Azure Key Vault y
  el secret scope.
- **`notebook.md`**: evidencias de la ejecución de las tareas SQL y Python del
  laboratorio.
- **`img/`**: capturas de pantalla utilizadas por los dos documentos Markdown.

## Limpieza de recursos

Al finalizar, ejecuta la sección de limpieza del notebook para eliminar los
objetos de Unity Catalog creados durante la práctica:

```sql
ALTER TABLE retail_catalog.security_lab.customers DROP ROW FILTER;
ALTER TABLE retail_catalog.security_lab.customers
  ALTER COLUMN email DROP MASK;
DROP TABLE IF EXISTS retail_catalog.security_lab.customers;
DROP FUNCTION IF EXISTS retail_catalog.security_lab.region_filter;
DROP FUNCTION IF EXISTS retail_catalog.security_lab.mask_email;
DROP SCHEMA IF EXISTS retail_catalog.security_lab;
DROP CATALOG IF EXISTS retail_catalog CASCADE;
```

También elimina el Key Vault y el secret scope si ya no son necesarios, de
acuerdo con las políticas de tu suscripción de Azure.

## Seguridad

- No subas secretos reales al repositorio.
- No incluyas valores de API keys en capturas, notebooks o documentación.
- Usa `dbutils.secrets.get` o `secret()` para recuperar secretos.
- Comprueba que las salidas aparecen como `[REDACTED]`.
- Elimina los recursos de Azure al terminar para evitar costes innecesarios.

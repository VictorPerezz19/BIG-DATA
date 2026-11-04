# Evidencias del Notebook: Lab 04 - Secure Unity Catalog Objects

---

## Ejercicio 1: Control de Acceso (Access Control)

### Task 1.1: Creación del Catálogo, Esquema y Tabla
**Código ejecutado:**
```python
# Creación de retail_catalog, security_lab y carga de datos en customers
```
> 📸 **Captura Task 1.1 (Salida de creación y carga de customers):**
> ![Creación del catálogo y esquema](img/creacion-catalogo-esquema.png)
> ![Creación y carga de la tabla customers](img/creacion-tabla-customers.png)

---

### Task 1.2: Concesión de Privilegios al Grupo
**Código a poner en la celda:**
```sql
GRANT USE CATALOG ON CATALOG retail_catalog TO `retail-analysts-victor`;
GRANT USE SCHEMA ON SCHEMA retail_catalog.security_lab TO `retail-analysts-victor`;
GRANT SELECT ON TABLE retail_catalog.security_lab.customers TO `retail-analysts-victor`;
```
> 📸 **Captura Task 1.2 (Resultado de ejecución de GRANTs):**
> ![Concesión de privilegios al grupo](img/concesion-privilegios-grupo.png)

---

### Task 1.3: Verificación de Permisos
**Código a poner en la celda:**
```sql
SHOW GRANTS ON TABLE retail_catalog.security_lab.customers;
```
> 📸 **Captura Task 1.3 (Tabla de SHOW GRANTS con SELECT para retail-analysts-victor):**
> ![Verificación de privilegios de la tabla](img/verificacion-privilegios-tabla.png)

---

## Ejercicio 2: Filtrado por Filas (Row Filtering)

### Task 2.1: Crear la Función de Filtro por Región
**Código a poner en la celda:**
```sql
CREATE OR REPLACE FUNCTION retail_catalog.security_lab.region_filter(region STRING)
RETURN region = 'North' OR current_user() = 'victor.perez@tajamar365.com';
```
> 📸 **Captura Task 2.1 (Creación exitosa de la función region_filter):**
> ![Creación de la función de filtro por región](img/funcion-filtro-region.png)

---

### Task 2.2: Aplicar el Filtro de Fila a la Tabla
**Código a poner en la celda:**
```sql
ALTER TABLE retail_catalog.security_lab.customers
SET ROW FILTER retail_catalog.security_lab.region_filter ON (region);
```
> 📸 **Captura Task 2.2 (Salida del ALTER TABLE SET ROW FILTER):**
> ![Aplicación del filtro de filas](img/aplicar-filtro-filas.png)

---

### Task 2.3: Probar el Filtro de Filas
**Código a poner en la celda:**
```sql
SELECT current_user();

SELECT * FROM retail_catalog.security_lab.customers;
```
> 📸 **Captura Task 2.3 (Resultado mostrando las 6 filas con tu usuario):**
> ![Prueba del filtro de filas](img/prueba-filtro-filas.png)

---

### Task 2.4: Eliminar el Filtro de Filas
**Código a poner en la celda:**
```sql
ALTER TABLE retail_catalog.security_lab.customers DROP ROW FILTER;

SELECT * FROM retail_catalog.security_lab.customers;
```
> 📸 **Captura Task 2.4 (Resultado tras eliminar el filtro):**
> ![Eliminación del filtro de filas](img/eliminar-filtro-filas.png)

---

## Ejercicio 3: Enmascaramiento de Columnas (Column Masking)

### Task 3.1: Crear la Función de Máscara de Email
**Código a poner en la celda:**
```sql
CREATE OR REPLACE FUNCTION retail_catalog.security_lab.mask_email(email STRING)
RETURN CASE 
  WHEN current_user() = 'victor.perez@tajamar365.com' THEN email 
  ELSE '***@***.com' 
END;
```
> 📸 **Captura Task 3.1 (Creación de la función mask_email):**
> ![Creación de la función de máscara de email](img/funcion-mascara-email.png)

---

### Task 3.2: Aplicar la Máscara a la Columna Email
**Código a poner en la celda:**
```sql
ALTER TABLE retail_catalog.security_lab.customers 
ALTER COLUMN email SET MASK retail_catalog.security_lab.mask_email;
```
> 📸 **Captura Task 3.2 (Salida del ALTER COLUMN SET MASK):**
> ![Aplicación de la máscara de email](img/aplicar-mascara-email.png)

---

### Task 3.3: Probar el Enmascaramiento de Email
**Código a poner en la celda:**
```sql
SELECT * FROM retail_catalog.security_lab.customers;
```
> 📸 **Captura Task 3.3 (Consulta con correos visibles para tu usuario):**
> ![Prueba del enmascaramiento de email](img/prueba-mascara-email.png)

---

### Task 3.4: Eliminar la Máscara de Columna
**Código a poner en la celda:**
```sql
ALTER TABLE retail_catalog.security_lab.customers 
ALTER COLUMN email DROP MASK;

SELECT * FROM retail_catalog.security_lab.customers;
```
> 📸 **Captura Task 3.4 (Tabla con máscara retirada):**
> ![Eliminación de la máscara de email](img/eliminar-mascara-email.png)

---

## Ejercicio 4: Secretos de Azure Key Vault

### Task 4.1: Listar los Secretos del Scope
**Código a poner en la celda:**
```python
secrets = dbutils.secrets.list("retail-kv-scope")
display(secrets)
```
> 📸 **Captura Task 4.1 (Salida listando loyalty-api-key sin mostrar valor):**
> ![Listado de secretos del scope](img/listar-secretos-scope.png)

---

### Task 4.2: Recuperar y Comprobar Redacción en Python
**Código a poner en la celda:**
```python
api_key = dbutils.secrets.get(scope="retail-kv-scope", key="loyalty-api-key")
print(api_key)
```
> 📸 **Captura Task 4.2 (Salida en consola mostrando [REDACTED]):**
> ![Recuperación del secreto con salida redactada](img/recuperar-secreto-redacted.png)

---

### Task 4.3: Usar el Secreto en una Cadena de Conexión
**Código a poner en la celda:**
```python
conn_string = f"https://loyalty.northmart.com/api?key={api_key}"
print(conn_string)
```
> 📸 **Captura Task 4.3 (Salida con URL mostrando la clave como [REDACTED]):**
> ![Cadena de conexión con secreto redactado](img/cadena-conexion-secreto-redacted.png)

---

### Task 4.4: Recuperar el Secreto mediante SQL
**Código a poner en la celda:**
```sql
SELECT secret('retail-kv-scope', 'loyalty-api-key') AS retrieved_secret;
```
> 📸 **Captura Task 4.4 (Resultado SQL mostrando [REDACTED]):**
> ![Recuperación del secreto mediante SQL con salida redactada](img/secreto-sql-redacted.png)

---

## Cleanup (Limpieza del Laboratorio)

**Código a poner en la celda:**
```sql
-- Remove all lab objects
ALTER TABLE retail_catalog.security_lab.customers DROP ROW FILTER;
ALTER TABLE retail_catalog.security_lab.customers ALTER COLUMN email DROP MASK;
DROP TABLE IF EXISTS retail_catalog.security_lab.customers;
DROP FUNCTION IF EXISTS retail_catalog.security_lab.region_filter;
DROP FUNCTION IF EXISTS retail_catalog.security_lab.mask_email;
DROP SCHEMA IF EXISTS retail_catalog.security_lab;
DROP CATALOG IF EXISTS retail_catalog CASCADE;
```
> 📸 **Captura Cleanup (Ejecución de limpieza de objetos):**
> ![Limpieza de los objetos del laboratorio](img/limpieza-objetos-laboratorio.png)
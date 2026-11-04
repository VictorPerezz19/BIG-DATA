# Laboratorio 04: Proteger objetos en Unity Catalog

**Curso:** DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks

## 📖 Escenario y Objetivos

Eres ingeniero de datos en NorthMart Retail. Tu equipo gestiona una plataforma de datos centralizada en Azure Databricks. El equipo de seguridad ha planteado los siguientes requisitos:

* Los analistas regionales solo deben ver los datos de su propia región.
* Las direcciones de correo electrónico de los clientes (información de identificación personal o PII) deben estar enmascaradas.
* Las claves API nunca deben almacenarse en notebooks ni en el código.

**Objetivos:**

* Conceder permisos a nivel de esquema a un grupo de Databricks.
* Aplicar una función de filtrado de filas para restringir los registros por región.
* Aplicar una máscara de columna para proteger la información personal (PII).
* Crear un Azure Key Vault, guardar un secreto y vincularlo a Databricks.

---

## 🛠️ Paso 1: Importar el notebook del laboratorio

1. En tu área de trabajo (Workspace) de Azure Databricks, selecciona **Workspace** en la barra lateral izquierda.
2. Navega o crea una carpeta donde quieras guardar este laboratorio.
3. Haz clic en el **menú de los tres puntos (⋮)** junto a la carpeta y selecciona **Import** (Importar).
4. Elige la opción **URL**, introduce el siguiente enlace y haz clic en **Import**:
   `https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/04-secure-unity-catalog-objects.ipynb`
5. Abre el notebook importado y, en el selector de proceso (compute) de la parte superior, elige **Serverless compute**.

> 🖼️ **Captura de pantalla - Importación del Notebook:**
> ![Importación del notebook en Databricks](img/importacion-notebook-databricks.png)

---

## 🛠️ Paso 2: Crear un grupo en Databricks (Antes de abrir el notebook)

1. En el entorno de Databricks, haz clic en tu nombre de usuario (arriba a la derecha) → **Settings** (Configuración).
2. Ve a **Identity and access** (Identidad y acceso) → **Groups** (Grupos) → selecciona **Manage** (Administrar) → **Add group** (Añadir grupo).
3. Nombra al grupo `retail-analysts` y haz clic en **Save** (Guardar).
4. Una vez creado el grupo, añade tu propia cuenta de usuario como miembro.
   *(Nota: Este grupo representa al equipo de analistas regionales de NorthMart Retail).*

> 🖼️ **Captura de pantalla - Creación del grupo retail-analysts:**
> ![Grupo retail-analysts con el usuario añadido](img/grupo-retail-analysts-victor.png)

---

## 🛠️ Paso 3: Crear un Azure Key Vault

1. Abre el **Portal de Azure** y selecciona **Crear un recurso**.
2. Busca **Key Vault** y selecciona **Crear**.
3. Configura el Key Vault con los siguientes datos:
   * **Grupo de recursos (Resource group):** usa el grupo de recursos de tu laboratorio.
   * **Nombre del Key vault:** `kv-northmart-<tus-iniciales>` *(debe ser un nombre único a nivel mundial)*.
   * **Región:** la misma región que tu entorno de Databricks.
   * **Nivel de precios (Pricing tier):** Estándar.
4. En la pestaña de **Configuración de acceso (Access configuration)**, establece el Modelo de permisos en **Directiva de acceso del almacén (Vault access policy)**.
5. Haz clic en **Revisar y crear (Review + create)**, y luego en **Crear**.

> 🖼️ **Captura de pantalla - Creación del Key Vault en Azure:**
> ![Resumen del Key Vault creado](img/resumen-key-vault.png)

---

## 🛠️ Paso 4: Añadir una política de acceso para tu usuario

1. Una vez implementado el Key Vault, ábrelo en el portal.
2. Selecciona **Directivas de acceso (Access policies)** → **Crear**.
3. En **Permisos de secretos (Secret permissions)**, selecciona **Obtener (Get)** y **Enumerar (List)**.
4. En **Entidad de seguridad (Principal)**, busca y selecciona tu propia cuenta de usuario de Azure.
5. Haz clic en **Crear** para guardar la política.

> 🖼️ **Captura de pantalla - Configuración de la Política de Acceso:**
> ![Permisos de secretos de la política de acceso](img/permisos-politica-acceso-key-vault.png)
> ![Revisión y creación de la política de acceso](img/revision-politica-acceso-key-vault.png)

---

## 🛠️ Paso 5: Añadir un secreto

1. Dentro de tu Key Vault, ve a **Secretos (Secrets)** → **Generar/Importar**.
2. Configura lo siguiente:
   * **Nombre:** `loyalty-api-key`
   * **Valor:** `NORTHMART-LOYALTY-2026-SECURE`
3. Haz clic en **Crear**.

> 🖼️ **Captura de pantalla - Creación del Secreto:**
> ![Secreto loyalty-api-key creado](img/secreto-loyalty-api-key.png)
---

## 🛠️ Paso 6: Anotar los detalles del Key Vault

Antes de salir del Key Vault, ve a la sección de **Propiedades (Properties)** y copia los siguientes datos (los necesitarás para el siguiente paso):

* **URI del almacén (DNS Name):** (ejemplo: *https://kv-northmart-abc.vault.azure.net/*)
* **ID del recurso (Resource ID):** (ejemplo: */subscriptions/xxxxxxxx/resourceGroups/rg-lab/...*)

> 🖼️ **Captura de pantalla - Detalles del Key Vault (URI y Resource ID):**
> *(Pega tu imagen aquí)*
> ![Propiedades del Key Vault con URI y Resource ID](img/propiedades-key-vault-uri-resource-id.png)

---

## 🛠️ Paso 7: Crear un ámbito de secretos (secret scope) en Databricks

1. En tu navegador, ve a esta dirección: `https://<url-de-tu-workspace-de-databricks>#secrets/createScope`
   *(⚠️ Importante: La letra 'S' en createScope debe ser mayúscula. Asegúrate de quitar cualquier barra '/' al final de tu URL de Databricks).*
2. Configura el ámbito (scope):
   * **Scope Name:** `retail-kv-scope`
   * **Manage Principal:** All workspace users
   * **DNS Name:** pega el URI del almacén (Vault URI) que copiaste en el Paso 6.
   * **Resource ID:** pega el ID del recurso (Resource ID) que copiaste en el Paso 6.
3. Haz clic en **Crear (Create)**.

> 🖼️ **Captura de pantalla - Secret Scope creado en Databricks:**
> ![Secret scope retail-kv-scope creado](img/secret-scope-retail-kv-scope-creado.png)

---

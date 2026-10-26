# Práctica de Laboratorio: Implementación de búsqueda inteligente con consultas full-text, vectoriales e híbridas

**Tiempo estimado:** 45 minutos
**Objetivo:** Implementar diferentes enfoques de búsqueda en Azure SQL Database creando índices full-text, ejecutando búsquedas vectoriales usando embeddings almacenados y combinando ambas técnicas mediante búsqueda híbrida con Reciprocal Rank Fusion (RRF).

---

## 1. Requisitos Previos
* Suscripción de Azure con acceso aprobado a Azure OpenAI.
* Visual Studio Code con la extensión SQL Server (mssql) o SQL Server Management Studio (SSMS).
* Conocimientos básicos de Azure SQL Database y T-SQL.

---

## 2. Aprovisionar una base de datos Azure SQL

1. Acceder al portal de Azure y buscar **Azure SQL**.
2. Crear una nueva base de datos SQL con los siguientes datos:
   * **Resource group:** Seleccionar o crear uno nuevo.
   * **Database name:** `AdventureWorksLT`
   * **Server:** Crear uno nuevo.
   * **Authentication:** Usar Microsoft Entra-only o SQL Authentication según la política.
3. Configurar **Compute + storage**: Cambiar a Hyperscale y nivel de cómputo Serverless.
4. En **Networking**: Seleccionar "Public endpoint" y añadir la IP del cliente actual al Firewall.
5. En **Additional settings**: Usar datos existentes configurado en **Sample** para crear la base de datos de ejemplo `AdventureWorksLT`.
6. Revisar y Crear.

> **Captura 1 — Despliegue completado de la base de datos Azure SQL:**
> 
> ![Configuración de la base de datos Azure SQL](img/01-configuracion-base-datos.png)
> ![Despliegue completado de la base de datos Azure SQL](img/02-despliegue-base-datos.png)

---

## 3. Crear proyecto en Foundry y desplegar modelos de Azure OpenAI

### Crear el proyecto
1. Acceder a Microsoft Foundry y crear un nuevo proyecto (ej. `proj-sqlailab`).
2. Seleccionar la misma suscripción y grupo de recursos que la base de datos.

### Desplegar modelos
1. Desplegar el modelo de chat: Buscar y desplegar **`gpt-5.4-mini`** con configuración por defecto.
2. Desplegar el modelo de embeddings: Buscar y desplegar **`text-embedding-3-small`** con configuración por defecto.

> **Captura 2 — Modelos gpt-5-mini y text-embedding-3-small desplegados en Foundry:**
> 
> ![Creación del proyecto en Microsoft Foundry](img/03-creacion-proyecto-foundry.png)
> ![Despliegue del modelo gpt-5-mini](img/04-despliegue-modelo-gpt-5-mini.png)
> ![Despliegue del modelo text-embedding-3-small](img/05-despliegue-modelo-embeddings.png)
> 

---

## 4. Obtener el endpoint de Azure OpenAI

1. En el portal de Azure, ir al recurso de Foundry creado.
2. Navegar a **Resource Management > Keys and Endpoint**.
3. En la pestaña **OpenAI**, copiar la URL del endpoint (ej. `https://proj-sqlailab-resource.openai.azure.com/`).

---

## 5. Configurar el acceso mediante Identidad Administrada (Managed Identity)

1. En el portal de Azure, ir al Servidor SQL lógico.
2. En **Security > Identity**, activar la **System assigned managed identity**.
3. Ir al recurso de Azure OpenAI, sección **Access control (IAM)**.
4. Añadir una asignación de rol: **Cognitive Services OpenAI User**.
5. Asignar este rol a la Identidad Administrada del servidor SQL.

> **Captura 4 — Configuración de la identidad administrada y asignación del rol al servidor SQL en IAM:**
> 
> ![Revisión de la asignación del rol Cognitive Services OpenAI User](img/06-revision-asignacion-rol-openai.png)
> ![Identidad administrada del servidor SQL](img/07-identidad-administrada-servidor-sql.png)
> ![Asignación del rol de OpenAI al servidor SQL](img/08-asignacion-rol-openai-servidor-sql.png)

---

## 6. Crear la tabla ProductReview

Conectarse a la base de datos `AdventureWorksLT` a través de VS Code o SSMS y ejecutar el script `product-reviews-insert.sql` para poblar la tabla con 140 reseñas.

Comprobación:
```sql
SELECT COUNT(*) AS TotalReviews FROM dbo.ProductReview;
GO
```

> **Captura 5 — Ejecución del script y comprobación de las 140 filas:**
>
>Script creacion 
>![Inserción de las reseñas de productos](img/09-insercion-product-reviews.png)
>![Verificación de las 140 reseñas](img/10-verificacion-140-resenas.png)


---

## 7. Crear credencial e modelo externo para embeddings

Crear la Master Key y la credencial apuntando al endpoint de OpenAI. Sustituir `<your-openai-endpoint>` por el nombre real del recurso.

```sql
-- Create a database master key if one doesn't exist
IF NOT EXISTS (SELECT * FROM sys.symmetric_keys WHERE name = '##MS_DatabaseMasterKey##')
    CREATE MASTER KEY ENCRYPTION BY PASSWORD = '<your strong password here>';
GO

-- Create a credential using Managed Identity
CREATE DATABASE SCOPED CREDENTIAL [https://<your-openai-endpoint>.openai.azure.com]
WITH IDENTITY = 'Managed Identity', SECRET = '{"resourceid":"https://cognitiveservices.azure.com"}';
GO
```

Configurar el modelo externo:

```sql
CREATE EXTERNAL MODEL my_embedding_model
WITH (
    LOCATION = 'https://<your-openai-endpoint>.openai.azure.com/openai/deployments/text-embedding-3-small/embeddings?api-version=2024-10-21',
    API_FORMAT = 'Azure OpenAI',
    MODEL_TYPE = EMBEDDINGS,
    MODEL = 'text-embedding-3-small',
    CREDENTIAL = [https://<your-openai-endpoint>.openai.azure.com]
);
GO
```

> **Captura 6 — Creación exitosa de la credencial y el modelo externo:**
> 
> ![Creación de la credencial y del modelo externo de embeddings](img/11-creacion-credencial-modelo-embeddings.png)

---

## 8. Añadir columna vectorial y generar embeddings

Añadir la columna a la tabla:
```sql
ALTER TABLE dbo.ProductReview
ADD ReviewVector VECTOR(1536);
GO
```

Generar los embeddings procesando por lotes (ejecutar script del laboratorio que actualiza las filas en lotes de 30 mediante `AI_GENERATE_EMBEDDINGS`).

Verificar que se han generado:
```sql
SELECT 
    COUNT(*) AS TotalReviews,
    COUNT(ReviewVector) AS ReviewsWithEmbeddings
FROM dbo.ProductReview;
GO
```

Habilitar características en preview y crear índice vectorial (DiskANN):
```sql
ALTER DATABASE SCOPED CONFIGURATION SET PREVIEW_FEATURES = ON;
GO
ALTER DATABASE SCOPED CONFIGURATION SET ALLOW_STALE_VECTOR_INDEX = ON;
GO
CREATE VECTOR INDEX IX_Review_ReviewVector
ON dbo.ProductReview(ReviewVector)
WITH (METRIC = 'cosine', TYPE = 'DISKANN');
GO
```

> **Captura 7 — Resultados de la generación de embeddings y creación del índice DiskANN:**
> 
> ![Añadir la columna vectorial](img/12-anadir-columna-vectorial.png)
> ![Generación de embeddings por lotes](img/13-generacion-embeddings-lotes.png)
> ![Creación del índice vectorial DiskANN](img/14-indice-vectorial-diskann.png)

---

## 9. Crear un índice Full-Text

```sql
CREATE FULLTEXT CATALOG ProductReviewCatalog AS DEFAULT;
GO

CREATE FULLTEXT INDEX ON dbo.ProductReview
(
    ReviewTitle LANGUAGE 1033,
    ReviewText LANGUAGE 1033
)
KEY INDEX PK_ProductReview
ON ProductReviewCatalog
WITH (CHANGE_TRACKING AUTO);
GO
```

Verificar estado:
```sql
SELECT 
    OBJECTPROPERTY(OBJECT_ID('dbo.ProductReview'), 'TableFullTextPopulateStatus') AS PopulateStatus,
    OBJECTPROPERTY(OBJECT_ID('dbo.ProductReview'), 'TableHasActiveFulltextIndex') AS HasActiveIndex;
GO
```

> **Captura 8 — Verificación del índice Full-Text creado y poblado:**
> 
> ![Creación y verificación del índice Full-Text](img/15-indice-full-text.png)

---

## 10. Búsqueda con predicados Full-Text

Pruebas con `CONTAINS` (palabra exacta) y `FREETEXT` (frases con inflexiones):

```sql
-- FREETEXT example
SELECT TOP 10
    r.ReviewTitle,
    r.ReviewText,
    r.Rating,
    p.Name AS ProductName
FROM dbo.ProductReview r
INNER JOIN SalesLT.Product p ON r.ProductID = p.ProductID
WHERE FREETEXT(r.ReviewText, 'warm gloves for cold winter commuting');
GO
```

> **Captura 9 — Resultados de las consultas Full-Text:**
> 
> ![Resultados de la primera consulta Full-Text](img/16-resultados-full-text-1.png)
> ![Resultados de la segunda consulta Full-Text](img/17-resultados-full-text-2.png)

---

## 11. Búsqueda con similitud vectorial

Pruebas con `VECTOR_DISTANCE` (búsqueda exacta) y `VECTOR_SEARCH` (ANN optimizado):

```sql
-- Approximate vector search
DECLARE @searchText NVARCHAR(1000) = 'something to keep me visible when riding at night';
DECLARE @searchVector VECTOR(1536);
SELECT @searchVector = AI_GENERATE_EMBEDDINGS(@searchText USE MODEL my_embedding_model);

SELECT
    p.Name AS ProductName,
    r.ReviewTitle,
    r.ReviewText,
    r.Rating,
    pc.Name AS Category,
    vs.distance AS Distance
FROM VECTOR_SEARCH(
    TABLE = dbo.ProductReview AS r,
    COLUMN = ReviewVector,
    SIMILAR_TO = @searchVector,
    METRIC = 'cosine',
    TOP_N = 5
) AS vs
INNER JOIN SalesLT.Product p ON r.ProductID = p.ProductID
INNER JOIN SalesLT.ProductCategory pc ON p.ProductCategoryID = pc.ProductCategoryID
ORDER BY vs.distance;
GO
```

> **Captura 10 — Resultados de la consulta de similitud semántica (Vector Search):**
> 
> ![Resultados de la búsqueda vectorial](img/18-busqueda-vectorial.png)

---

## 12. Búsqueda Híbrida (Full-Text + Vectorial)

Uso de CTEs y el algoritmo Reciprocal Rank Fusion (RRF) para combinar resultados por palabra clave y semántica. (Ejecutar el script proporcionado en el laboratorio buscando `'durable tires that resist punctures on rough terrain'`).

> **Captura 11 — Resultados de la consulta combinada (RRF_Score):**
> 
> ![Resultados de la búsqueda híbrida con RRF](img/19-busqueda-hibrida-rrf.png)

---

## 13. Comparación de los tres enfoques

Ejecución de la misma frase (`'comfortable bike for long weekend rides with the family'`) utilizando:
1. Solo Full-Text.
2. Solo Vector Search.
3. Búsqueda Híbrida.

> **Captura 12 — Comparativa lado a lado de los tres enfoques en SSMS/VS Code:**
> 
> ![Comparativa de búsqueda Full-Text, vectorial e híbrida](img/20-comparativa-enfoques.png)

### Conclusiones de la comparativa:
* **Full-text:** Funciona mejor para coincidencias exactas de palabras clave.
* **Vector Search:** Capta el significado semántico y palabras relacionadas (búsqueda conceptual).
* **Búsqueda Híbrida:** Ofrece lo mejor de ambos mundos, otorgando mayor puntuación a los documentos que destacan en ambos métodos de búsqueda.

---
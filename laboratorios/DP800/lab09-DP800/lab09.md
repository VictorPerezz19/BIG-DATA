# Ejercicio: Generar y actualizar embeddings en Azure SQL Database

**Tiempo estimado:** 30 minutos

## Requisitos previos
- Suscripción de Azure con acceso a Azure OpenAI.
- Visual Studio Code con la extensión SQL Server (`mssql`) o SSMS.
- Familiaridad básica con Azure SQL Database y T-SQL.

---

## 1. Provisionar la base de datos Azure SQL (Opcional si ya la tienes)
*(Si ya tienes la base de datos `AdventureWorksLT` aprovisionada, omite este paso).*

Crea una base de datos SQL desde el portal de Azure con el nombre `AdventureWorksLT`, seleccionando el entorno de desarrollo (Development) con *Serverless* y activando el uso de datos de ejemplo (Sample) en la pestaña "Additional settings".

> 📸 **Captura 1:** Base de datos `AdventureWorksLT` creada en el portal de Azure.
![alt text](img/01_base_datos_azure_sql.png)

---

## 2. Crear proyecto en Foundry y desplegar modelos Azure OpenAI
*(Si ya tienes un recurso de Azure OpenAI con `gpt-5.4-mini` y `text-embedding-3-small`, omite este paso).*

Crea un proyecto en Microsoft Foundry y despliega ambos modelos:
- Modelo Chat: `gpt-5.4-mini`
- Modelo Embeddings: `text-embedding-3-small`

Ve a Resource Management > Keys and Endpoint en la pestaña **OpenAI** y guarda la URL de tu endpoint (ej. `https://tu-endpoint.openai.azure.com/`).

> 📸 **Captura 2:** Modelos desplegados correctamente y/o Endpoint visible en el portal.
![alt text](img/02_foundry_modelos_1.png)
![alt text](img/02_foundry_modelos_2.png)
![alt text](img/02_foundry_modelos_3.png)

---

## 3. Configurar acceso con Identidad Administrada

1. Ve a tu servidor lógico de SQL en Azure > Security > Identity. Activa la **System assigned managed identity**.
2. Ve a tu recurso de Azure OpenAI > Access control (IAM) > Add role assignment.
3. Asigna el rol **Cognitive Services OpenAI User** a la identidad administrada de tu servidor SQL. *(Nota: puede tardar hasta 5 minutos en aplicarse).*

> 📸 **Captura 3:** Asignación del rol `Cognitive Services OpenAI User` completada.
![alt text](img/03_identity_1.png)
![alt text](img/03_identity_2.png)

---

## 4. Crear la tabla ProductReview

Conéctate a tu base de datos en VS Code o SSMS y ejecuta el script `product-reviews-insert.sql` para crear y poblar la tabla. Verifica que se ha creado correctamente:

```sql
SELECT COUNT(*) AS TotalReviews FROM dbo.ProductReview;
GO
```

> 📸 **Captura 4:** Ejecución del `SELECT COUNT(*)` mostrando 140 filas.
![Captura 4 - Crear tabla](capturas/04_table_count.png)

---

## 5. Crear la credencial de base de datos y el modelo externo

Reemplaza `<your strong password here>` con una contraseña segura y `<your-openai-endpoint>` con el nombre de tu endpoint (solo el subdominio antes de `.openai.azure.com`).

```sql
-- Create a database master key if one doesn't exist
IF NOT EXISTS (SELECT * FROM sys.symmetric_keys WHERE name = '##MS_DatabaseMasterKey##')
    CREATE MASTER KEY ENCRYPTION BY PASSWORD = '<your strong password here>';
GO

-- Create a credential using Managed Identity
CREATE DATABASE SCOPED CREDENTIAL [https://<your-openai-endpoint>.openai.azure.com]
WITH IDENTITY = 'Managed Identity', SECRET = '{"resourceid":"[https://cognitiveservices.azure.com](https://cognitiveservices.azure.com)"}';
GO

-- Create an external model reference for embeddings
CREATE EXTERNAL MODEL my_embedding_model
WITH (
    LOCATION = 'https://<your-openai-endpoint>[.openai.azure.com/openai/deployments/text-embedding-3-small/embeddings?api-version=2024-10-21](https://.openai.azure.com/openai/deployments/text-embedding-3-small/embeddings?api-version=2024-10-21)',
    API_FORMAT = 'Azure OpenAI',
    MODEL_TYPE = EMBEDDINGS,
    MODEL = 'text-embedding-3-small',
    CREDENTIAL = [https://<your-openai-endpoint>.openai.azure.com]
);
GO
```

> 📸 **Captura 5:** Ejecución correcta del script de creación de credencial y modelo externo.
![alt text](img/05_credencial_1.png)
![alt text](img/05_credencial_2.png)
![alt text](img/05_credencial_3.png)

---

## 6. Añadir una columna vectorial y generar embeddings

Añade la columna para almacenar los vectores y realiza una prueba con un solo registro:

```sql
-- Add a vector column to store review text embeddings
ALTER TABLE dbo.ProductReview
ADD ReviewVector VECTOR(1536);
GO

-- Test embedding generation on a single review
SELECT TOP 1
    r.ReviewID,
    r.ReviewTitle,
    AI_GENERATE_EMBEDDINGS(
        r.ReviewTitle + ': ' + r.ReviewText
        USE MODEL my_embedding_model
    ) AS TestEmbedding
FROM dbo.ProductReview r;
GO
```

> 📸 **Captura 6:** Array de números flotantes devueltos tras probar `AI_GENERATE_EMBEDDINGS` con una sola fila.
![Captura 6 - Test Embedding](capturas/06_test_embedding.png)

Genera los embeddings para todas las reseñas por lotes (esto puede tardar un par de minutos):

```sql
-- Generate embeddings in batches to avoid API rate limits
DECLARE @batchSize INT = 30;
DECLARE @rowsUpdated INT = 1;
DECLARE @retryCount INT;
DECLARE @maxRetries INT = 3;

WHILE @rowsUpdated > 0
BEGIN
    SET @retryCount = 0;

    RETRY:
    BEGIN TRY
        UPDATE TOP (@batchSize) r
        SET r.ReviewVector = AI_GENERATE_EMBEDDINGS(
            p.Name + ' - ' + r.ReviewTitle + ': ' + r.ReviewText
            USE MODEL my_embedding_model)
        FROM dbo.ProductReview r
        INNER JOIN SalesLT.Product p ON r.ProductID = p.ProductID
        WHERE r.ReviewVector IS NULL;

        SET @rowsUpdated = @@ROWCOUNT;

        -- Brief pause between batches to respect API rate limits
        IF @rowsUpdated > 0
            WAITFOR DELAY '00:00:02';
    END TRY
    BEGIN CATCH
        SET @retryCount += 1;
        IF @retryCount <= @maxRetries
        BEGIN
            PRINT 'Rate limited. Retrying in 5 seconds... (Attempt ' 
                + CAST(@retryCount AS NVARCHAR(10)) + ' of ' 
                + CAST(@maxRetries AS NVARCHAR(10)) + ')';
            WAITFOR DELAY '00:00:05';
            GOTO RETRY;
        END
        ELSE
            THROW;
    END CATCH
END
GO
```

> 📸 **Captura 7:** Ejecución exitosa del script de procesamiento por lotes para todos los embeddings.
![alt text](img/07_embeddings_1.png)
![alt text](img/07_embeddings_3.png)
![alt text](img/07_embeddings_2.png)

---

## 7. Verificar e inspeccionar los embeddings generados

Comprueba cuántas reseñas tienen vectores y valida sus propiedades:

```sql
-- Verify embedding counts
SELECT 
    COUNT(*) AS TotalReviews,
    COUNT(ReviewVector) AS ReviewsWithEmbeddings,
    COUNT(*) - COUNT(ReviewVector) AS ReviewsMissingEmbeddings
FROM dbo.ProductReview;
GO

-- Check vector metadata
SELECT TOP 1
    r.ReviewID,
    r.ReviewTitle,
    VECTORPROPERTY(r.ReviewVector, 'Dimensions') AS VectorDimensions,
    VECTORPROPERTY(r.ReviewVector, 'BaseType') AS VectorBaseType,
    DATALENGTH(r.ReviewVector) AS VectorSizeBytes
FROM dbo.ProductReview r
WHERE r.ReviewVector IS NOT NULL;
GO

-- View a sample embedding
SELECT TOP 1
    r.ReviewID,
    r.ReviewTitle,
    LEFT(CAST(r.ReviewVector AS NVARCHAR(MAX)), 200) AS EmbeddingPreview
FROM dbo.ProductReview r
WHERE r.ReviewVector IS NOT NULL;
GO
```

> 📸 **Captura 8:** Resultado de las tres consultas (conteo, metadatos y muestra de vectores limitados a 200 caracteres).
![alt text](img/08_verificacion_1.png)
![alt text](img/08_verificacion_2.png)
![alt text](img/08_verificacion_3.png)

---

## 8. Validar embeddings con búsqueda vectorial básica

Compara una búsqueda por similitud vectorial con una búsqueda por palabras clave (`LIKE`):

```sql
-- Find reviews semantically similar to a question
DECLARE @searchText NVARCHAR(1000) = 'Which tires last the longest and resist punctures?';
DECLARE @searchVector VECTOR(1536);

-- Generate an embedding for the search text
SELECT @searchVector = AI_GENERATE_EMBEDDINGS(@searchText USE MODEL my_embedding_model);

-- Find the 5 closest reviews by cosine distance
SELECT TOP 5
    p.Name AS ProductName,
    r.ReviewTitle,
    r.ReviewText,
    r.Rating,
    VECTOR_DISTANCE('cosine', @searchVector, r.ReviewVector) AS Distance
FROM dbo.ProductReview r
INNER JOIN SalesLT.Product p ON r.ProductID = p.ProductID
ORDER BY Distance;
GO

-- Keyword search for comparison
SELECT TOP 5
    p.Name AS ProductName,
    r.ReviewTitle,
    r.ReviewText,
    r.Rating
FROM dbo.ProductReview r
INNER JOIN SalesLT.Product p ON r.ProductID = p.ProductID
WHERE r.ReviewText LIKE '%puncture%';
GO
```

> 📸 **Captura 9:** Resultados de ambas búsquedas mostrando la diferencia entre significado semántico y coincidencia exacta de texto.
![alt text](img/09_busqueda_vectorial.png)

---

## 9. Mantenimiento y actualización de embeddings

Demuestra cómo se desincronizan los embeddings cuando cambian los datos y cómo arreglarlo.

1. **Comprobar antes del cambio**:
```sql
DECLARE @searchVector VECTOR(1536);
SELECT @searchVector = AI_GENERATE_EMBEDDINGS('warm winter cycling gloves' USE MODEL my_embedding_model);

SELECT r.ReviewID, r.ReviewTitle, r.ReviewText, VECTOR_DISTANCE('cosine', @searchVector, r.ReviewVector) AS DistanceBefore
FROM dbo.ProductReview r WHERE r.ReviewID = 124;
GO
```

2. **Actualizar el texto y verificar que el embedding está obsoleto**:
```sql
UPDATE dbo.ProductReview
SET ReviewText = 'These tires are the most puncture-resistant tires I have ever used. Over 3000 miles with zero flats on rough gravel roads.',
    ReviewTitle = N'Indestructible tires'
WHERE ReviewID = 124;
GO

DECLARE @searchVector VECTOR(1536);
SELECT @searchVector = AI_GENERATE_EMBEDDINGS('warm winter cycling gloves' USE MODEL my_embedding_model);

SELECT r.ReviewID, r.ReviewTitle, r.ReviewText, VECTOR_DISTANCE('cosine', @searchVector, r.ReviewVector) AS DistanceAfterTextChange
FROM dbo.ProductReview r WHERE r.ReviewID = 124;
GO
```

> 📸 **Captura 10:** Demostración del texto modificado pero con una distancia que sigue coincidiendo con "guantes de invierno" por tener el vector obsoleto.
![alt text](img/10_mantenimiento_1.png)
![alt text](img/10_mantenimiento_2.png)
![alt text](img/10_mantenimiento_3.png)

3. **Regenerar el vector y restaurar la base de datos**:
```sql
-- Regenerate the embedding to match the updated text
UPDATE r
SET r.ReviewVector = AI_GENERATE_EMBEDDINGS(p.Name + ' - ' + r.ReviewTitle + ': ' + r.ReviewText USE MODEL my_embedding_model)
FROM dbo.ProductReview r INNER JOIN SalesLT.Product p ON r.ProductID = p.ProductID WHERE r.ReviewID = 124;
GO

-- Restore the original review text and regenerate the embedding
UPDATE dbo.ProductReview
SET ReviewTitle = N'Warm hands well below freezing',
    ReviewText = N'Rode through an entire winter with the Full-Finger Gloves and never had cold fingers even at minus 5 degrees with wind chill. The fleece lining is cozy without being bulky and I can still operate my brake levers precisely. Essential cold weather gear.'
WHERE ReviewID = 124;
GO

UPDATE r
SET r.ReviewVector = AI_GENERATE_EMBEDDINGS(p.Name + ' - ' + r.ReviewTitle + ': ' + r.ReviewText USE MODEL my_embedding_model)
FROM dbo.ProductReview r INNER JOIN SalesLT.Product p ON r.ProductID = p.ProductID WHERE r.ReviewID = 124;
GO
```

> 📸 **Captura 11:** Restauración completada del registro a su estado original (necesario para los siguientes laboratorios).

![alt text](img/11_restauracion_final.png)

---

## 10. Limpieza (Opcional)
No borres los recursos si planeas continuar con los siguientes laboratorios (9, 10 y 11). Si has terminado por completo, elimina el Grupo de Recursos desde el portal de Azure.

![alt text](img/12_limpieza.png)

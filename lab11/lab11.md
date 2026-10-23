# Memoria de Práctica: Implementación de Soluciones RAG en Azure SQL Database

**Autor:** Víctor Pérez Martínez  
**Entorno:** Azure SQL Database (Serverless), Azure OpenAI Service (Microsoft Foundry), VS Code / SSMS  
**Tiempo estimado:** 45 minutos  

---

**Importante: nos saltamos los 4 primeros apartados, ya que se realizaron en el anterior lab**

## 1. Introducción y Arquitectura de la Solución

En esta práctica se diseña e implementa una solución completa de **Generación Aumentada por Recuperación (RAG)** ejecutada íntegramente desde el motor de base de datos **Azure SQL Database**.

El pipeline RAG implementado consta de tres etapas fundamentales:
1. **Retrieval (R):** La consulta en lenguaje natural se transforma en vector mediante `text-embedding-3-small` y se ejecuta una búsqueda por aproximación de vecinos más cercanos (**ANN**) mediante `VECTOR_SEARCH` sobre el índice **DiskANN**.
2. **Augmentation (A):** Las reseñas de clientes más relevantes recuperadas se formatean dinámicamente como un objeto/array JSON y se ensamblan junto con el *system prompt* y la pregunta del usuario.
3. **Generation (G):** La base de datos invoca el procedimiento de sistema `sp_invoke_external_rest_endpoint` para enviar el payload enriquecido al modelo de lenguaje (`gpt-5-mini` o `gpt-5.4-mini`) en Azure OpenAI, retornando una respuesta aterrizada (*grounded*) estrictamente en los datos de la base de datos.

---

## 2. Aprovisionamiento e Infraestructura Base

> **Nota de reutilización:** Se reutilizan los recursos aprovisionados previamente: servidor lógico `victorserverlab10.database.windows.net`, base de datos `AdventureWorksLT` y el recurso de OpenAI `proj-sqlailab10victor-resource`.

* **Servidor SQL:** `victorserverlab10` (Ubicación: Spain Central)
* **Base de datos:** `AdventureWorksLT` (Cómputo Serverless)
* **Modelos en Microsoft Foundry:**
  * Embeddings: `text-embedding-3-small`
  * Chat Completions: `gpt-5-mini`

---

## 3. Seguridad y Credenciales de Ámbito de Base de Datos

Se utiliza la **Identidad Administrada Asignada por el Sistema** del servidor SQL con el rol `Cognitive Services OpenAI User`.

```sql
-- 1. Crear Master Key si no existe
IF NOT EXISTS (SELECT 1 FROM sys.symmetric_keys WHERE name = '##MS_DatabaseMasterKey##')
    CREATE MASTER KEY ENCRYPTION BY PASSWORD = 'TuPasswordFuerte123!';
GO

-- 2. Credencial de base de datos vinculada a la Managed Identity
CREATE DATABASE SCOPED CREDENTIAL [https://proj-sqlailab10victor-resource.openai.azure.com]
WITH IDENTITY = 'Managed Identity', 
     SECRET = '{"resourceid":"https://cognitiveservices.azure.com"}';
GO

-- 3. Referencia de modelo externo para generación de embeddings
CREATE EXTERNAL MODEL my_embedding_model
WITH (
    LOCATION = 'https://proj-sqlailab10victor-resource.openai.azure.com/openai/deployments/text-embedding-3-small/embeddings?api-version=2024-10-21',
    API_FORMAT = 'Azure OpenAI',
    MODEL_TYPE = EMBEDDINGS,
    MODEL = 'text-embedding-3-small',
    CREDENTIAL = [https://proj-sqlailab10victor-resource.openai.azure.com]
);
GO
```

---

## 4. Estructura de Datos, Embeddings e Índice DiskANN

La tabla `dbo.ProductReview` almacena las 140 reseñas. Se verifica la presencia del vector de 1536 dimensiones y la configuración del índice vectorial DiskANN.

```sql
-- Comprobación del volumen de reseñas con embeddings generados
SELECT 
    COUNT(*) AS TotalReviews,
    COUNT(ReviewVector) AS ReviewsWithEmbeddings
FROM dbo.ProductReview;
GO

-- Habilitar características previas y permitir tabla escribible
ALTER DATABASE SCOPED CONFIGURATION SET PREVIEW_FEATURES = ON;
GO
ALTER DATABASE SCOPED CONFIGURATION SET ALLOW_STALE_VECTOR_INDEX = ON;
GO

-- Creación del índice vectorial aproximado DiskANN
CREATE VECTOR INDEX IX_Review_ReviewVector
ON dbo.ProductReview(ReviewVector)
WITH (METRIC = 'cosine', TYPE = 'DISKANN');
GO
```

---

## 5. Fase de Recuperación (Retrieval) y Formato JSON

La pregunta del usuario se vectoriza en tiempo de ejecución con `AI_GENERATE_EMBEDDINGS`. `VECTOR_SEARCH` recupera los 5 registros semánticamente más cercanos y se serializan mediante `FOR JSON PATH`.

```sql
DECLARE @userQuestion NVARCHAR(1000) = 'What mountain bike can handle really technical rocky trails?';
DECLARE @questionVector VECTOR(1536);

-- Generación del vector para la pregunta
SELECT @questionVector = AI_GENERATE_EMBEDDINGS(@userQuestion USE MODEL my_embedding_model);

-- Recuperación ANN formateada en JSON
SELECT TOP 5
    p.Name AS ProductName,
    p.ListPrice,
    pc.Name AS Category,
    r.Rating,
    r.ReviewTitle,
    r.ReviewText,
    vs.distance AS Distance
FROM VECTOR_SEARCH(
    TABLE = dbo.ProductReview AS r,
    COLUMN = ReviewVector,
    SIMILAR_TO = @questionVector,
    METRIC = 'cosine'
) AS vs
INNER JOIN SalesLT.Product p 
    ON r.ProductID = p.ProductID
INNER JOIN SalesLT.ProductCategory pc 
    ON p.ProductCategoryID = pc.ProductCategoryID
ORDER BY vs.distance
FOR JSON PATH;
GO
```

> **Captura 4 — Contexto recuperado en formato JSON:**
> 
> ![Contexto recuperado en formato JSON](img/contexto-recuperado-json.png)

---

## 6. Fase de Aumento (Augmentation)

Se construye el payload JSON completo que espera la API de Chat Completions utilizando las funciones nativas `JSON_OBJECT` y `JSON_ARRAY`.

```sql
DECLARE @userQuestion NVARCHAR(1000) = 'What is the best bike for commuting to work in rainy weather?';
DECLARE @questionVector VECTOR(1536);
DECLARE @context NVARCHAR(MAX);
DECLARE @payload NVARCHAR(MAX);

-- 1. Generar vector de búsqueda
SELECT @questionVector = AI_GENERATE_EMBEDDINGS(@userQuestion USE MODEL my_embedding_model);

-- 2. Recuperar contexto relacional y vectorial
SET @context = (
    SELECT TOP 5
        p.Name AS ProductName,
        p.ListPrice,
        pc.Name AS Category,
        r.Rating,
        r.ReviewTitle,
        r.ReviewText
    FROM VECTOR_SEARCH(
        TABLE = dbo.ProductReview AS r,
        COLUMN = ReviewVector,
        SIMILAR_TO = @questionVector,
        METRIC = 'cosine'
    ) AS vs
    INNER JOIN SalesLT.Product p 
        ON r.ProductID = p.ProductID
    INNER JOIN SalesLT.ProductCategory pc 
        ON p.ProductCategoryID = pc.ProductCategoryID
    ORDER BY vs.distance
    FOR JSON PATH
);

-- 3. Construcción del Prompt Aumentado
SET @payload = JSON_OBJECT(
    'messages': JSON_ARRAY(
        JSON_OBJECT(
            'role': 'system', 
            'content': 'You are an Adventure Works product assistant. Answer questions using only the provided product reviews and data. Mention specific customer experiences from the reviews when relevant. Be concise and helpful. If the data does not contain enough information, say so.'
        ),
        JSON_OBJECT(
            'role': 'user', 
            'content': 'Product reviews: ' + ISNULL(@context, '[]') + CHAR(10) + CHAR(10) + 'Customer question: ' + @userQuestion
        )
    ),
    'max_tokens': CAST(500 AS INT),
    'temperature': 0.5
);

SELECT @payload AS AugmentedPrompt;
GO
```

> **Captura 5 — Estructura del Prompt Aumentado (Payload JSON):**
> 
> ![Estructura del prompt aumentado en formato JSON](img/prompt-aumentado-payload-json.png)

---

## 7. Fase de Generación (Generation) y Pipeline Completo

Se envía la solicitud HTTP externa a Azure OpenAI invocando `sp_invoke_external_rest_endpoint` y se extrae el texto de la respuesta con `JSON_VALUE`.

```sql
DECLARE @userQuestion NVARCHAR(1000) = 'Which tires last the longest and resist punctures?';
DECLARE @questionVector VECTOR(1536);
DECLARE @context NVARCHAR(MAX);
DECLARE @payload NVARCHAR(MAX);
DECLARE @response NVARCHAR(MAX);
DECLARE @returnValue INT;

-- 1. Embedding
SELECT @questionVector = AI_GENERATE_EMBEDDINGS(@userQuestion USE MODEL my_embedding_model);

-- 2. Retrieval
SET @context = (
    SELECT TOP 5
        p.Name AS ProductName,
        p.ListPrice,
        pc.Name AS Category,
        r.Rating,
        r.ReviewTitle,
        r.ReviewText
    FROM VECTOR_SEARCH(
        TABLE = dbo.ProductReview AS r,
        COLUMN = ReviewVector,
        SIMILAR_TO = @questionVector,
        METRIC = 'cosine'
    ) AS vs
    INNER JOIN SalesLT.Product p 
        ON r.ProductID = p.ProductID
    INNER JOIN SalesLT.ProductCategory pc 
        ON p.ProductCategoryID = pc.ProductCategoryID
    ORDER BY vs.distance
    FOR JSON PATH
);

-- 3. Augmentation
SET @payload = JSON_OBJECT(
    'messages': JSON_ARRAY(
        JSON_OBJECT(
            'role': 'system', 
            'content': 'You are an Adventure Works product assistant. Answer questions using only the provided product reviews and data. Mention specific customer experiences from the reviews when relevant. Be concise and helpful. If the data does not contain enough information, say so.'
        ),
        JSON_OBJECT(
            'role': 'user', 
            'content': 'Product reviews: ' + ISNULL(@context, '[]') + CHAR(10) + CHAR(10) + 'Customer question: ' + @userQuestion
        )
    ),
    'max_tokens': CAST(500 AS INT),
    'temperature': 0.5
);

-- 4. Generation (Llamada al endpoint del modelo desplegado)
EXECUTE @returnValue = sp_invoke_external_rest_endpoint
    @url = N'https://proj-sqlailab10victor-resource.openai.azure.com/openai/deployments/gpt-5-mini/chat/completions?api-version=2024-10-21',
    @method = 'POST',
    @payload = @payload,
    @credential = [https://proj-sqlailab10victor-resource.openai.azure.com],
    @response = @response OUTPUT;

-- 5. Extracción de respuesta
IF @returnValue = 0
BEGIN
    DECLARE @answer NVARCHAR(MAX);
    SET @answer = JSON_VALUE(@response, '$.result.choices[0].message.content');
    SELECT @answer AS AssistantResponse;
END
ELSE
BEGIN
    SELECT 
        @returnValue AS HttpStatus,
        JSON_VALUE(@response, '$.response.status.http.description') AS ErrorDescription;
END
GO
```

> **Captura 6 — Ejecución del pipeline RAG y respuesta generada:**
> 
> ![Ejecución del pipeline RAG y respuesta generada](img/pipeline-rag-respuesta-generada.png)

Error de modelo, al no tener tokens suficientes

---

## 8. Creación del Stored Procedure Reutilizable

Se encapsula toda la lógica RAG en el procedimiento `dbo.AskProductQuestion`.

```sql
CREATE OR ALTER PROCEDURE dbo.AskProductQuestion
    @Question NVARCHAR(1000),
    @Answer NVARCHAR(MAX) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @questionVector VECTOR(1536);
    DECLARE @context NVARCHAR(MAX);
    DECLARE @payload NVARCHAR(MAX);
    DECLARE @response NVARCHAR(MAX);
    DECLARE @returnValue INT;

    -- Paso 1: Vectorizar pregunta
    SELECT @questionVector = AI_GENERATE_EMBEDDINGS(@Question USE MODEL my_embedding_model);

    -- Paso 2: Recuperación ANN
    SET @context = (
        SELECT TOP 5
            p.Name AS ProductName,
            p.ListPrice,
            pc.Name AS Category,
            r.Rating,
            r.ReviewTitle,
            r.ReviewText
        FROM VECTOR_SEARCH(
            TABLE = dbo.ProductReview AS r,
            COLUMN = ReviewVector,
            SIMILAR_TO = @questionVector,
            METRIC = 'cosine'
        ) AS vs
        INNER JOIN SalesLT.Product p 
            ON r.ProductID = p.ProductID
        INNER JOIN SalesLT.ProductCategory pc 
            ON p.ProductCategoryID = pc.ProductCategoryID
        ORDER BY vs.distance
        FOR JSON PATH
    );

    IF @context IS NULL
    BEGIN
        SET @Answer = 'No reviews found matching your query. Please try a different question.';
        RETURN;
    END

    -- Paso 3: Construcción de prompt aumentado
    SET @payload = JSON_OBJECT(
        'messages': JSON_ARRAY(
            JSON_OBJECT(
                'role': 'system', 
                'content': 'You are an Adventure Works product assistant. Follow these rules:
Answer only using the provided product reviews and data
Reference specific customer experiences from the reviews when relevant
Include star ratings to help the customer assess product quality
Keep responses under 150 words
Suggest related products when relevant'
            ),
            JSON_OBJECT(
                'role': 'user', 
                'content': 'Product reviews: ' + @context + CHAR(10) + CHAR(10) + 'Customer question: ' + @Question
            )
        ),
        'max_tokens': CAST(500 AS INT),
        'temperature': 0.5
    );

    -- Paso 4: Invocación del modelo
    EXECUTE @returnValue = sp_invoke_external_rest_endpoint
        @url = N'https://proj-sqlailab10victor-resource.openai.azure.com/openai/deployments/gpt-5-mini/chat/completions?api-version=2024-10-21',
        @method = 'POST',
        @payload = @payload,
        @credential = [https://proj-sqlailab10victor-resource.openai.azure.com],
        @response = @response OUTPUT;

    -- Paso 5: Manejo de respuestas y errores HTTP
    IF @returnValue = 0
        SET @Answer = JSON_VALUE(@response, '$.result.choices[0].message.content');
    ELSE IF @returnValue = 429
        SET @Answer = 'The service is currently busy. Please try again in a moment.';
    ELSE IF @returnValue IN (401, 403)
        SET @Answer = 'Authentication failed. Please check the credential configuration.';
    ELSE
        SET @Answer = 'Unable to process your question at this time. HTTP status: ' + CAST(@returnValue AS NVARCHAR(10));
END;
GO
```

> **Captura 7 — Compilación del Stored Procedure `dbo.AskProductQuestion`:**
> 
> ![Compilación del procedimiento almacenado](img/compilacion-stored-procedure.png)

---

## 9. Pruebas y Validación del Asistente

### Prueba 1: Seguridad y luces para conducción nocturna
```sql
DECLARE @response NVARCHAR(MAX);

EXEC dbo.AskProductQuestion
    @Question = 'I ride before sunrise and after dark. What lights actually work well?',
    @Answer = @response OUTPUT;

SELECT @response AS AssistantResponse;
GO
```

> **Captura 8 — Resultado de Prueba 1 (Luces nocturnas):**
> 
> ![Resultado de la prueba de luces nocturnas con error](img/prueba-luces-nocturnas-error.png)

Error: Unable to process your question at this time. HTTP status: 400 - Unsupported parameter: 'max_tokens' is not supported with this model. Use 'max_completion_tokens' instead. 

> ![Resultado corregido de la prueba de luces nocturnas](img/prueba-luces-nocturnas-exitosa.png)

Para solucionar el error anterior aumente los tokens de 500 a 2000 y ahora si funciona
---

### Prueba 2: Mantenimiento de bicicletas
```sql
DECLARE @response NVARCHAR(MAX);

EXEC dbo.AskProductQuestion
    @Question = 'How do I keep my bike maintained between shop visits?',
    @Answer = @response OUTPUT;

SELECT @response AS AssistantResponse;
GO
```

> **Captura 9 — Resultado de Prueba 2 (Mantenimiento):**
> 
> ![Resultado de la prueba de mantenimiento de bicicletas](img/prueba-mantenimiento-bicicletas.png)

---

### Prueba 3: Quejas y problemas frecuentes reportados por usuarios
```sql
DECLARE @response NVARCHAR(MAX);

EXEC dbo.AskProductQuestion
    @Question = 'What are the most common problems or complaints people have with their bikes?',
    @Answer = @response OUTPUT;

SELECT @response AS AssistantResponse;
GO
```

> **Captura 10 — Resultado de Prueba 3 (Quejas frecuentes):**
> 
> ![Resultado de la prueba de quejas frecuentes](img/prueba-quejas-frecuentes.png)

---

## 10. Conclusiones

* La integración nativa de funciones vectoriales en Azure SQL (`VECTOR`, `VECTOR_SEARCH` y DiskANN) permite realizar operaciones de recuperación semántica sin depender de bases de datos vectoriales dedicadas externas.
* El patrón RAG resuelve el problema de las alucinaciones al forzar al LLM a fundamentar sus respuestas en datos reales de reseñas de clientes procedentes de la base de datos operacional.
* La encapsulación mediante procedimientos almacenados y `sp_invoke_external_rest_endpoint` permite que cualquier aplicación cliente (web, microservicio o backend) consuma capacidades de IA generativa mediante simples comandos T-SQL sin necesidad de gestionar la lógica RAG en capas intermedias.
# Solución RAG en Azure SQL Database

Práctica de implementación de un asistente de productos basado en **Retrieval-Augmented Generation (RAG)** usando Azure SQL Database, Azure OpenAI Service y las funciones vectoriales nativas de SQL Server.

## Autor

**Víctor Pérez Martínez**

## Descripción

El proyecto implementa un flujo RAG en tres fases:

1. **Retrieval:** convierte la pregunta del usuario en un vector con `text-embedding-3-small` y recupera las reseñas más similares mediante `VECTOR_SEARCH` y un índice `DiskANN`.
2. **Augmentation:** combina las reseñas recuperadas con las instrucciones del sistema y la pregunta del usuario en un payload JSON.
3. **Generation:** envía el payload a un despliegue de Azure OpenAI mediante `sp_invoke_external_rest_endpoint` y devuelve una respuesta fundamentada en los datos de `AdventureWorksLT`.

La lógica reutilizable queda encapsulada en el procedimiento:

```sql
dbo.AskProductQuestion
```

## Estructura del proyecto

```text
lab11/
├── README.md
├── lab11.md
├── lab11.pdf
└── img/
    ├── compilacion-stored-procedure.png
    ├── contexto-recuperado-json.png
    ├── pipeline-rag-respuesta-generada.png
    ├── prompt-aumentado-payload-json.png
    ├── prueba-luces-nocturnas-error.png
    ├── prueba-luces-nocturnas-exitosa.png
    ├── prueba-mantenimiento-bicicletas.png
    └── prueba-quejas-frecuentes.png
```

### Archivos principales

- **`lab11.md`**: memoria completa de la práctica, con el código T-SQL, las explicaciones y las capturas.
- **`lab11.pdf`**: versión PDF de la memoria.
- **`img/`**: capturas de las consultas, del payload y de las pruebas del asistente.
- **`README.md`**: documentación de instalación y ejecución.

## Requisitos

- Suscripción de Azure con permisos para administrar:
  - Azure SQL Database.
  - Azure OpenAI Service / Microsoft Foundry.
- Un servidor lógico de Azure SQL Database con una base de datos `AdventureWorksLT`.
- Azure SQL Database en una versión que soporte:
  - Tipo `VECTOR`.
  - `AI_GENERATE_EMBEDDINGS`.
  - `VECTOR_SEARCH`.
  - Índices vectoriales `DiskANN`.
  - `sp_invoke_external_rest_endpoint`.
- SQL Server Management Studio (SSMS), Azure Data Studio o una extensión SQL para VS Code.
- Una identidad administrada asignada por el sistema al servidor SQL.
- Permiso `Cognitive Services OpenAI User` para esa identidad administrada sobre el recurso de Azure OpenAI.
- Dos despliegues disponibles en Azure OpenAI:
  - `text-embedding-3-small`, para embeddings.
  - `gpt-5-mini`, para generación de respuestas.

## Configuración de Azure

La práctica utiliza estos recursos de referencia:

| Recurso | Valor |
|---|---|
| Servidor SQL | `victorserverlab10.database.windows.net` |
| Base de datos | `AdventureWorksLT` |
| Región | Spain Central |
| Recurso Azure OpenAI | `proj-sqlailab10victor-resource` |
| Modelo de embeddings | `text-embedding-3-small` |
| Modelo de chat | `gpt-5-mini` |

Si se utilizan recursos distintos, hay que sustituir sus nombres en los bloques T-SQL de [lab11.md](./lab11.md), especialmente en:

- La URL del recurso de Azure OpenAI.
- La URL del despliegue de embeddings.
- La URL del despliegue de chat.
- La credencial de ámbito de base de datos.

## Preparación de la base de datos

### 1. Conectar a Azure SQL Database

Conéctate a `AdventureWorksLT` usando SSMS, Azure Data Studio o VS Code. Ejecuta los bloques de [lab11.md](./lab11.md) en el orden en que aparecen.

Los cuatro primeros apartados de la memoria reutilizan recursos creados en un laboratorio anterior. Si se parte de una base de datos nueva, primero hay que crear o cargar las tablas `SalesLT.Product`, `SalesLT.ProductCategory` y `dbo.ProductReview`, incluyendo las reseñas y la columna vectorial `ReviewVector`.

### 2. Configurar la identidad y la credencial

Asigna al servidor SQL una identidad administrada asignada por el sistema y otórgale el rol:

```text
Cognitive Services OpenAI User
```

El rol debe concederse sobre el recurso de Azure OpenAI utilizado por la base de datos.

Después, ejecuta en la base de datos:

```sql
IF NOT EXISTS (
    SELECT 1
    FROM sys.symmetric_keys
    WHERE name = '##MS_DatabaseMasterKey##'
)
    CREATE MASTER KEY ENCRYPTION BY PASSWORD = 'Usa-una-password-segura';
GO

CREATE DATABASE SCOPED CREDENTIAL
    [https://<recurso>.openai.azure.com]
WITH
    IDENTITY = 'Managed Identity',
    SECRET = '{"resourceid":"https://cognitiveservices.azure.com"}';
GO
```

Sustituye `<recurso>` por el nombre real de tu recurso de Azure OpenAI. No publiques la contraseña de la master key ni la incluyas en el repositorio.

### 3. Crear el modelo externo de embeddings

Adapta y ejecuta el bloque de `CREATE EXTERNAL MODEL` incluido en [lab11.md](./lab11.md):

```sql
CREATE EXTERNAL MODEL my_embedding_model
WITH (
    LOCATION = 'https://<recurso>.openai.azure.com/openai/deployments/<deployment-embeddings>/embeddings?api-version=2024-10-21',
    API_FORMAT = 'Azure OpenAI',
    MODEL_TYPE = EMBEDDINGS,
    MODEL = 'text-embedding-3-small',
    CREDENTIAL = [https://<recurso>.openai.azure.com]
);
GO
```

### 4. Comprobar los embeddings y crear el índice

Comprueba que `dbo.ProductReview` contiene reseñas con embeddings y ejecuta la configuración del índice:

```sql
SELECT
    COUNT(*) AS TotalReviews,
    COUNT(ReviewVector) AS ReviewsWithEmbeddings
FROM dbo.ProductReview;
GO

ALTER DATABASE SCOPED CONFIGURATION SET PREVIEW_FEATURES = ON;
GO

ALTER DATABASE SCOPED CONFIGURATION SET ALLOW_STALE_VECTOR_INDEX = ON;
GO

CREATE VECTOR INDEX IX_Review_ReviewVector
ON dbo.ProductReview(ReviewVector)
WITH (METRIC = 'cosine', TYPE = 'DISKANN');
GO
```

Si el índice ya existe, no vuelvas a crearlo; comprueba su estado o elimina y recrea únicamente el índice si fuera necesario.

## Ejecución

### Ejecución completa del pipeline

Ejecuta primero los apartados de **Retrieval**, **Augmentation** y **Generation** de [lab11.md](./lab11.md) para comprobar cada fase por separado.

En los payloads destinados a `gpt-5-mini`, utiliza el parámetro compatible con el modelo:

```sql
'max_completion_tokens': CAST(2000 AS INT)
```

En lugar de:

```sql
'max_tokens': CAST(500 AS INT)
```

El modelo `gpt-5-mini` puede devolver el error HTTP 400 `Unsupported parameter: 'max_tokens'`. La memoria incluye una captura del error y de la ejecución corregida.

### Crear el procedimiento almacenado

Ejecuta el apartado **Creación del Stored Procedure Reutilizable** de [lab11.md](./lab11.md). Esto creará:

```sql
dbo.AskProductQuestion
```

El procedimiento:

1. Genera el embedding de la pregunta.
2. Recupera las cinco reseñas más similares.
3. Construye el prompt aumentado.
4. Invoca el modelo de Azure OpenAI.
5. Devuelve la respuesta mediante el parámetro `@Answer`.

### Realizar una consulta

Una vez creado el procedimiento, ejecuta:

```sql
DECLARE @response NVARCHAR(MAX);

EXEC dbo.AskProductQuestion
    @Question = 'How do I keep my bike maintained between shop visits?',
    @Answer = @response OUTPUT;

SELECT @response AS AssistantResponse;
GO
```

También puedes probar las consultas incluidas en la memoria:

- Luces para conducir antes del amanecer o después de anochecer.
- Mantenimiento de bicicletas.
- Quejas y problemas frecuentes de los usuarios.

## Solución de problemas

### Error 400 con `max_tokens`

Para `gpt-5-mini`, cambia `max_tokens` por `max_completion_tokens` y aumenta el límite, por ejemplo:

```sql
'max_completion_tokens': CAST(2000 AS INT)
```

### Error 401 o 403

Comprueba que:

1. La identidad administrada está habilitada en el servidor SQL.
2. Tiene el rol `Cognitive Services OpenAI User`.
3. El nombre del recurso y la credencial coinciden exactamente.
4. El modelo externo usa la URL correcta del despliegue.

### No se recuperan reseñas

Comprueba que:

- `dbo.ProductReview` contiene filas.
- `ReviewVector` no es `NULL`.
- Los vectores tienen 1536 dimensiones.
- El índice `IX_Review_ReviewVector` se creó sobre la columna correcta.
- La base de datos seleccionada es `AdventureWorksLT`.

### Error al crear funciones vectoriales

Verifica que la región, el nivel de servicio y la versión de Azure SQL Database soportan las funcionalidades vectoriales utilizadas por la práctica. Algunas características pueden estar en vista previa y requerir la configuración:

```sql
ALTER DATABASE SCOPED CONFIGURATION SET PREVIEW_FEATURES = ON;
GO
```

## Seguridad

- No subas contraseñas, claves API, cadenas de conexión ni secretos al repositorio.
- Usa identidad administrada siempre que sea posible.
- Sustituye los valores de ejemplo antes de ejecutar el código en otro entorno.
- Limita los permisos de la identidad administrada al recurso y las operaciones necesarias.
- Si una credencial queda expuesta, revócala y genera una nueva inmediatamente.

## Referencias del proyecto

- [Memoria completa de la práctica](./lab11.md)
- [Versión PDF](./lab11.pdf)

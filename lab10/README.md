# Laboratorio 10: Búsqueda inteligente en Azure SQL

Práctica de laboratorio para implementar búsquedas **Full-Text**, vectoriales e híbridas en Azure SQL Database utilizando embeddings de Azure OpenAI y el algoritmo Reciprocal Rank Fusion (RRF).

## Autor

**Victor Pérez**

## Descripción

Este proyecto documenta la creación de una base de datos `AdventureWorksLT` en Azure SQL Database y la configuración de búsquedas inteligentes sobre reseñas de productos:

- Búsqueda por palabras clave con índices Full-Text.
- Búsqueda semántica mediante embeddings y `VECTOR_SEARCH`.
- Búsqueda híbrida combinando Full-Text y vectores mediante RRF.

La guía completa del laboratorio se encuentra en [lab10.md](lab10.md). También está disponible una versión PDF en [lab10.pdf](lab10.pdf).

## Estructura del proyecto

```text
lab10/
├── README.md
├── lab10.md
├── lab10.pdf
├── product-reviews-insert.sql
└── img/
    ├── 01-configuracion-base-datos.png
    ├── 02-despliegue-base-datos.png
    ├── 03-creacion-proyecto-foundry.png
    ├── ...
    └── 20-comparativa-enfoques.png
```

### Archivos principales

- `README.md`: descripción, requisitos y pasos para ejecutar el laboratorio.
- `lab10.md`: documentación detallada paso a paso, con capturas de pantalla.
- `lab10.pdf`: versión exportada de la documentación.
- `product-reviews-insert.sql`: crea `dbo.ProductReview` e inserta las 140 reseñas utilizadas en las consultas.
- `img/`: capturas de pantalla organizadas y nombradas según la operación que documentan.

## Requisitos

- Suscripción de Azure activa.
- Azure SQL Database con una base de datos basada en el ejemplo `AdventureWorksLT`.
- Acceso aprobado a Azure OpenAI/Microsoft Foundry.
- Un modelo de chat desplegado, por ejemplo `gpt-5-mini`.
- Un modelo de embeddings desplegado:
  - `text-embedding-3-small`
  - 1536 dimensiones
- Visual Studio Code con la extensión **SQL Server (mssql)** o SQL Server Management Studio.
- Permisos para:
  - Crear y modificar tablas, credenciales y modelos externos.
  - Crear índices Full-Text y vectoriales.
  - Configurar la identidad administrada del servidor SQL.

## Configuración previa en Azure

Antes de ejecutar las consultas:

1. Crea la base de datos `AdventureWorksLT` usando los datos de ejemplo `AdventureWorksLT`.
2. Configura el endpoint público y permite la IP del cliente en el firewall.
3. Crea un proyecto en Microsoft Foundry.
4. Despliega `text-embedding-3-small`.
5. Activa la identidad administrada asignada por el sistema en el servidor lógico de Azure SQL.
6. Asigna al servidor SQL el rol **Cognitive Services OpenAI User** sobre el recurso de Azure OpenAI.
7. Copia el endpoint del recurso de Azure OpenAI.

## Cómo ejecutar el laboratorio

### 1. Conectarse a Azure SQL

Abre `lab10.md` o el archivo `product-reviews-insert.sql` en VS Code/SSMS y conéctate a la base de datos `AdventureWorksLT`.

### 2. Crear y poblar la tabla de reseñas

Ejecuta:

```text
product-reviews-insert.sql
```

El script crea `dbo.ProductReview` e inserta 140 filas. Comprueba el resultado con:

```sql
SELECT COUNT(*) AS TotalReviews
FROM dbo.ProductReview;
GO
```

> **Importante:** el script elimina `dbo.ProductReview` si ya existe. No lo ejecutes en una tabla que contenga datos que quieras conservar.

### 3. Crear la credencial y el modelo externo

En la sección correspondiente de `lab10.md`, sustituye:

```text
<your-openai-endpoint>
```

por el nombre real del recurso de Azure OpenAI y ejecuta el bloque SQL para:

- Crear la Master Key.
- Crear la credencial con Managed Identity.
- Crear `my_embedding_model`.

No guardes claves, contraseñas ni secretos reales en el repositorio.

### 4. Generar embeddings y crear el índice vectorial

Ejecuta las consultas de la sección **8. Añadir columna vectorial y generar embeddings** de `lab10.md`:

1. Añadir `ReviewVector VECTOR(1536)`.
2. Generar embeddings por lotes con `AI_GENERATE_EMBEDDINGS`.
3. Comprobar que las 140 reseñas tienen embedding.
4. Activar las características de preview necesarias.
5. Crear el índice vectorial DiskANN.

La comprobación esperada es:

```text
TotalReviews       ReviewsWithEmbeddings
140                140
```

### 5. Crear el índice Full-Text

Ejecuta el bloque de la sección **9. Crear un índice Full-Text** de `lab10.md` y verifica que:

```text
PopulateStatus = 1
HasActiveIndex = 1
```

### 6. Ejecutar las búsquedas

Ejecuta en orden las consultas incluidas en `lab10.md`:

1. Búsqueda Full-Text con `CONTAINS` y `FREETEXT`.
2. Búsqueda vectorial con `VECTOR_DISTANCE` y `VECTOR_SEARCH`.
3. Búsqueda híbrida con Full-Text, vectores y RRF.
4. Comparación de los tres enfoques.

## Resultado esperado

Al finalizar, la base de datos debe contener:

- La tabla `dbo.ProductReview` con 140 reseñas.
- La columna `ReviewVector` con embeddings generados.
- El índice vectorial `IX_Review_ReviewVector`.
- El catálogo e índice Full-Text de `ProductReview`.
- El modelo externo `my_embedding_model`.

Las consultas deben permitir comparar:

- **Full-Text:** coincidencias exactas y variaciones lingüísticas.
- **Vector Search:** similitud semántica.
- **Búsqueda híbrida:** combinación de relevancia léxica y semántica.

## Notas de seguridad y costes

- No publiques claves de Azure, contraseñas, endpoints privados ni tokens en el repositorio.
- La identidad administrada evita almacenar una clave de API para acceder a Azure OpenAI.
- Azure SQL Database y Azure OpenAI pueden generar costes. Detén o elimina los recursos cuando termines la práctica si ya no los necesitas.
- La creación de embeddings puede tardar varios minutos y consumir cuota del modelo.


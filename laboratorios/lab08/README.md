# Lab 09 - Generación y actualización de embeddings en Azure SQL Database

## Autor
- Autor: Victor Perez 

## Descripción
Este proyecto contiene la guía práctica para:
- provisionar una base de datos Azure SQL,
- crear y configurar un modelo externo de embeddings en Azure OpenAI,
- generar embeddings para datos de reseñas,
- validar búsquedas vectoriales,
- actualizar y re-generar embeddings tras cambios en los datos.

La documentación principal está en [lab09.md](lab09.md).

## Estructura del proyecto

```text
lab09/
├── README.md
├── lab09.md
├── lab09.pdf
└── img/
    ├── 01_base_datos_azure_sql.png
    ├── 02_foundry_modelos_1.png
    ├── 02_foundry_modelos_2.png
    ├── 02_foundry_modelos_3.png
    ├── 03_identity_1.png
    ├── 03_identity_2.png
    ├── 05_credencial_1.png
    ├── 05_credencial_2.png
    ├── 05_credencial_3.png
    ├── 07_embeddings_1.png
    ├── 07_embeddings_2.png
    ├── 07_embeddings_3.png
    ├── 08_verificacion_1.png
    ├── 08_verificacion_2.png
    ├── 08_verificacion_3.png
    ├── 09_busqueda_vectorial.png
    ├── 10_mantenimiento_1.png
    ├── 10_mantenimiento_2.png
    ├── 10_mantenimiento_3.png
    ├── 11_restauracion_final.png
    └── 12_limpieza.png
```

## Requisitos previos
- Suscripción de Azure activa.
- Acceso a Azure OpenAI.
- Azure SQL Database creada o disponible.
- Visual Studio Code.
- Extensión SQL Server (`mssql`) para VS Code o SSMS.
- Conocimientos básicos de T-SQL y Azure.

## Requisitos de software
- VS Code
- Extensión SQL Server para VS Code
- Git (opcional, para clonación y control de versiones)
- Navegador web para acceder al portal de Azure

## Cómo ejecutar / usar el proyecto
1. Abre la carpeta del proyecto en VS Code.
2. Revisa la guía principal en [lab09.md](lab09.md).
3. Sigue los pasos del laboratorio en orden:
   - provisionar Azure SQL,
   - configurar Azure OpenAI,
   - crear la tabla `dbo.ProductReview`,
   - crear la credencial y el modelo externo,
   - generar embeddings,
   - validar la búsqueda vectorial,
   - actualizar y regenerar los embeddings.
4. Si usas VS Code, conecta la base de datos con la extensión SQL Server y ejecuta los scripts T-SQL que aparecen en la guía.
5. Si necesitas ver capturas de apoyo, consulta la carpeta [img](img).

## Variables / configuración a adaptar
Antes de ejecutar los scripts, reemplaza los valores que se indican en la guía, por ejemplo:
- `<your strong password here>`
- `<your-openai-endpoint>`
- endpoint real de Azure OpenAI

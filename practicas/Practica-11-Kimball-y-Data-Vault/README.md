# Práctica 11 - Modelado de Datos

## Autor

Victor Perez

## Descripción del proyecto

Este repositorio contiene una serie de ejercicios de modelado y normalización de datos en SQL Server, centrados en tres enfoques principales:

- Data Vault
- Kimball (modelo dimensional)
- Normalización en 3NF

La práctica incluye scripts SQL, documentación explicativa y capturas de ejemplo para entender cómo se diseñan y cargan distintos tipos de modelos de datos en bases de datos relacionales.

## Estructura del proyecto

```text
practica11/
├── README.md
├── DataVault.md
├── DataVault.sql
├── Ejercicio11.md
├── Kimball.md
├── Kimball.sql
├── Normalizacion3NF.md
├── normalizacion_3nf.sql
├── Practica11.sql
├── img/
│   ├── image.png
│   ├── image-1.png
│   ├── image-2.png
│   ├── image-3.png
│   └── image-4.png
└── ...
```

## ¿Qué incluye cada archivo?

- `DataVault.md`: explicación teórica del modelo Data Vault.
- `DataVault.sql`: script para crear y cargar el modelo Data Vault en SQL Server.
- `Ejercicio11.md`: ejercicio de carga incremental en Data Vault.
- `Kimball.md`: explicación del enfoque dimensional de Kimball.
- `Kimball.sql`: script para crear el esquema dimensional y las tablas de hechos.
- `Normalizacion3NF.md`: explicación de la normalización a 3NF.
- `normalizacion_3nf.sql`: script de diseño y carga en 3NF.
- `Practica11.sql`: script de validación/carga incremental para la venta nueva en Data Vault.
- `img/`: imágenes de apoyo y evidencia.

## Requisitos

Antes de ejecutar el proyecto necesitas:

- SQL Server 2025 o una versión compatible
- SQL Server Management Studio (SSMS)
- Permisos para crear bases de datos y ejecutar scripts T-SQL

## Cómo ejecutar el proyecto

### 1. Abrir SQL Server Management Studio

Conéctate a tu instancia local o de laboratorio de SQL Server.

### 2. Ejecutar los scripts según el ejercicio

#### Opción A: Data Vault

1. Abre `DataVault.sql`.
2. Ejecuta el script en una base de datos con nombre `PracticaDataVault`.
3. Si quieres validar la carga incremental, usa `Practica11.sql` y/o sigue la guía de `Ejercicio11.md`.

#### Opción B: Kimball

1. Abre `Kimball.sql`.
2. Ejecuta el script completo.
3. La base de datos creada será `KimballTienda`.

#### Opción C: Normalización 3NF

1. Abre `normalizacion_3nf.sql`.
2. Ejecuta el script completo.
3. La base de datos creada será `NormalizacionVentas`.

## Orden recomendado de trabajo

1. Leer la documentación correspondiente (`DataVault.md`, `Kimball.md`, `Normalizacion3NF.md`).
2. Ejecutar el script SQL del modelo.
3. Revisar los resultados en las consultas finales.
4. Comparar el diseño con los ejemplos visuales de la carpeta `img/`.

## Observaciones importantes

- Algunos scripts crean bases de datos nuevas si no existen.
- No ejecutes varios scripts sobre la misma base de datos sin revisar si ya existen tablas creadas.
- Si repites un ejercicio, puede ser necesario limpiar o recrear la base de datos antes de volver a ejecutar el script.

## Resultado esperado

Al finalizar, deberías tener una comprensión clara de:

- cómo se modela un Data Vault,
- cómo se construye un esquema dimensional con Kimball,
- y cómo una base de datos se normaliza hasta 3NF.

---

Si quieres, puedo dejarte este README ya personalizado con tu nombre real y con un formato más profesional para entregar como proyecto final.

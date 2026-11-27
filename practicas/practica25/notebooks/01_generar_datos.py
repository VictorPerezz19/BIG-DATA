# Databricks notebook source
# MAGIC %md
# MAGIC # 01 · Generación de datos sintéticos — TechVentas S.L.
# MAGIC Práctica 25 · Azure Databricks (Serverless, Python)

# COMMAND ----------

# Verificar entorno
print(f"Spark version: {spark.version}")
import sys
print(f"Python version: {sys.version.split()[0]}")

# COMMAND ----------

# Rutas base. El catálogo se lee dinámicamente (cada workspace tiene el suyo)
catalog = spark.sql("SELECT current_catalog()").first()[0]
print(f"Catálogo de trabajo: {catalog}")
assert catalog not in ("hive_metastore", "spark_catalog"), "El workspace no tiene Unity Catalog activado"
schema, volumen = "default", "techventas"

spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.{schema}")
spark.sql(f"CREATE VOLUME IF NOT EXISTS {catalog}.{schema}.{volumen}")

ruta_base = f"/Volumes/{catalog}/{schema}/{volumen}"
for sub in ["raw/ventas", "raw/clientes", "raw/productos", "bronze", "silver", "gold"]:
    dbutils.fs.mkdirs(f"{ruta_base}/{sub}")

print(f"ruta_base = {ruta_base}")
display(dbutils.fs.ls(ruta_base))

# COMMAND ----------

# Generar CLIENTES
import random
from pyspark.sql.types import *

rnd = random.Random(42)  # semilla fija → resultados reproducibles

nombres = ["Ana García","Carlos López","María Martínez","José Rodríguez",
           "Laura Sánchez","Miguel González","Carmen Pérez","Antonio Fernández",
           "Isabel Jiménez","Francisco Álvarez","Elena Díaz","Manuel Moreno",
           "Pilar Ruiz","David Herrera","Rosa Romero","Javier Navarro",
           "Lucia Torres","Pablo Domínguez","Marta Vázquez","Sergio Ramos"]
ciudades  = ["Madrid","Barcelona","Valencia","Sevilla","Bilbao",
             "Zaragoza","Málaga","Murcia","Alicante","Valladolid"]
segmentos = ["Premium","Estándar","Básico"]

clientes = []
for cid in range(1, 101):
    mes, dia = rnd.randint(1, 12), rnd.randint(1, 28)
    clientes.append((cid, rnd.choice(nombres), rnd.choice(ciudades), rnd.choice(segmentos),
                     20 + rnd.randrange(50), f"2023-{mes:02d}-{dia:02d}", rnd.random() > 0.1))

df_clientes = spark.createDataFrame(
    clientes, "cliente_id int, nombre string, ciudad string, segmento string, edad int, fecha_registro string, activo boolean")
(df_clientes.coalesce(1).write.mode("overwrite")
    .option("header", "true").csv(f"{ruta_base}/raw/clientes"))

print(f"✅ {len(clientes)} clientes generados")
display(df_clientes)

# COMMAND ----------

# Generar PRODUCTOS
catalogo = {
    "Deportes": [("Bicicleta Estática Domyos", 299.99), ("Mancuernas Ajustables 20kg", 79.99),
                 ("Esterilla de Yoga Premium", 39.99), ("Zapatillas Running Nike", 119.99),
                 ("Casco Ciclismo Scott Supra", 89.99)],
    "Electrónica": [("Smartphone Samsung Galaxy A54", 349.99), ("Auriculares Sony WH-1000XM5", 279.99),
                    ("Tablet iPad Air", 699.99), ("Smartwatch Garmin Venu 2", 299.99),
                    ("Portátil Lenovo IdeaPad", 549.99)],
    "Hogar": [("Robot aspirador iRobot Roomba", 299.99), ("Cafetera DeLonghi Magnifica", 449.99),
              ("Freidora de Aire Philips", 89.99), ("Purificador de Aire Dyson", 499.99),
              ("Robot de Cocina Thermomix TM6", 1299.99)],
    "Moda": [("Chaqueta The North Face", 179.99), ("Mochila Samsonite Guardit", 89.99),
             ("Gafas Ray-Ban Aviator", 149.99), ("Reloj Casio G-Shock", 109.99),
             ("Bolso Loewe Puzzle Mini", 1450.00)],
}

productos, id_prod = [], 1
for cat in sorted(catalogo):
    for nombre, precio in catalogo[cat]:
        productos.append((id_prod, nombre, cat, precio, 10 + rnd.randrange(490), f"Proveedor_{rnd.randrange(10)+1}"))
        id_prod += 1

df_productos = spark.createDataFrame(
    productos, "producto_id int, nombre string, categoria string, precio_base double, stock int, proveedor string")
(df_productos.coalesce(1).write.mode("overwrite")
    .option("header", "true").csv(f"{ruta_base}/raw/productos"))

print(f"✅ {len(productos)} productos generados")
display(df_productos)

# COMMAND ----------

# Generar VENTAS con datos sucios intencionados (todo String):
# ~5% fechas dd/MM/yyyy, ~3% cliente_id "NULL", ~2% cantidades -1, ~2% precios negativos, ~2% IDs duplicados
canales = ["Web", "App Móvil", "Tienda Física", "Teléfono"]
estados = ["Completado", "Completado", "Completado", "Devuelto", "Pendiente"]

ventas = []
for i in range(1, 2001):
    mes, dia = rnd.randint(1, 12), rnd.randint(1, 28)
    fecha = f"{dia:02d}/{mes:02d}/2024" if rnd.random() < 0.05 else f"2024-{mes:02d}-{dia:02d}"
    cliente_id = "NULL" if rnd.random() < 0.03 else str(rnd.randint(1, 100))
    cantidad = "-1" if rnd.random() < 0.02 else str(rnd.randint(1, 5))
    precio = "-99.99" if rnd.random() < 0.02 else f"{10.0 + rnd.random() * 1290.0:.2f}"
    venta_id = f"V{i-1}" if rnd.random() < 0.02 else f"V{i}"   # duplicado
    ventas.append((venta_id, fecha, cliente_id, str(rnd.randint(1, 20)), cantidad, precio,
                   f"{float(rnd.randrange(31)):.2f}", rnd.choice(canales), rnd.choice(estados)))

df_ventas = spark.createDataFrame(
    ventas, "venta_id string, fecha string, cliente_id string, producto_id string, cantidad string, "
            "precio_unitario string, descuento string, canal string, estado string")
(df_ventas.coalesce(1).write.mode("overwrite")
    .option("header", "true").csv(f"{ruta_base}/raw/ventas"))

print(f"✅ {len(ventas)} ventas generadas (con ~10% datos sucios)")
print("\n📊 Distribución de estados:")
df_ventas.groupBy("estado").count().orderBy("estado").show()

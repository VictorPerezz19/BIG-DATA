# Databricks notebook source
# MAGIC %md
# MAGIC # 05 · Funcionalidades avanzadas de Delta Lake

# COMMAND ----------

from pyspark.sql import functions as F

catalog = spark.sql("SELECT current_catalog()").first()[0]

# Time Travel: historial de versiones
spark.sql(f"DESCRIBE HISTORY {catalog}.silver.ventas").select("version", "timestamp", "operation").show(10, truncate=False)

# COMMAND ----------

# Leer la versión 0 (la inicial) y la actual
df_v0 = spark.read.option("versionAsOf", 0).table(f"{catalog}.silver.ventas")
df_actual = spark.table(f"{catalog}.silver.ventas")

print(f"Versión 0: {df_v0.count()} registros")
print(f"Versión actual: {df_actual.count()} registros")

# COMMAND ----------

# MERGE: actualizar el estado de varias ventas
from delta.tables import DeltaTable

actualizaciones = spark.createDataFrame(
    [("V5", "Completado"), ("V12", "Completado"), ("V23", "Devuelto")],
    "venta_id string, nuevo_estado string")

delta_tabla = DeltaTable.forName(spark, f"{catalog}.silver.ventas")
(delta_tabla.alias("origen")
    .merge(actualizaciones.alias("upd"), "origen.venta_id = upd.venta_id")
    .whenMatchedUpdate(set={"estado": "upd.nuevo_estado"})
    .execute())

print("MERGE ejecutado")
(spark.table(f"{catalog}.silver.ventas")
    .filter(F.col("venta_id").isin("V5", "V12", "V23"))
    .select("venta_id", "estado").show())

# COMMAND ----------

# OPTIMIZE: compactar ficheros pequeños
spark.sql(f"OPTIMIZE {catalog}.silver.ventas")
print("OPTIMIZE ejecutado")
spark.sql(f"DESCRIBE DETAIL {catalog}.silver.ventas").select("format", "numFiles", "sizeInBytes").show(truncate=False)

# COMMAND ----------

# Inventario completo del Delta Lake
print("=" * 65)
print("INVENTARIO COMPLETO DEL DELTA LAKE — TechVentas S.L.")
print("=" * 65)

tablas = [
    ("Bronze", "ventas", f"{catalog}.bronze.ventas"),
    ("Bronze", "clientes", f"{catalog}.bronze.clientes"),
    ("Bronze", "productos", f"{catalog}.bronze.productos"),
    ("Silver", "ventas", f"{catalog}.silver.ventas"),
    ("Silver", "clientes", f"{catalog}.silver.clientes"),
    ("Silver", "productos", f"{catalog}.silver.productos"),
    ("Gold", "ventas_mensual_cat", f"{catalog}.gold.ventas_mensual_categoria"),
    ("Gold", "kpi_segmento", f"{catalog}.gold.kpi_segmento"),
    ("Gold", "ranking_productos", f"{catalog}.gold.ranking_productos"),
    ("Gold", "ventas_canal", f"{catalog}.gold.ventas_canal"),
]
for capa, nombre, tabla in tablas:
    n = spark.table(tabla).count()
    print(f"  [{capa:<6}] {nombre:<24} → {n:6d} registros")
print("=" * 65)

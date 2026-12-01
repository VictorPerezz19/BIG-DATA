# Databricks notebook source
# MAGIC %md
# MAGIC # 02 · Capa BRONZE — Ingesta raw

# COMMAND ----------

from pyspark.sql import functions as F
import datetime

catalog = spark.sql("SELECT current_catalog()").first()[0]
ruta_base = f"/Volumes/{catalog}/default/techventas"
print(f"=== BRONZE: {datetime.datetime.now()} ===")
print(f"ruta_base = {ruta_base}")

# COMMAND ----------

# En Bronze se conserva TODO tal cual viene de la fuente; solo se añaden metadatos de auditoría
df_ventas_bronze = (spark.read
    .option("header", "true")
    .option("inferSchema", "false")          # todo String, no se infieren tipos en Bronze
    .csv(f"{ruta_base}/raw/ventas")
    .withColumn("_ingesta_ts", F.current_timestamp())
    .withColumn("_ingesta_fecha", F.current_date())
    .withColumn("_fuente", F.lit("erp_ventas_v2"))
    .withColumn("_pipeline", F.lit("batch_diario")))

df_ventas_bronze.write.format("delta").mode("overwrite").save(f"{ruta_base}/bronze/ventas")

print(f"✅ Bronze/ventas: {df_ventas_bronze.count()} registros")
df_ventas_bronze.printSchema()

# COMMAND ----------

# Clientes
(spark.read.option("header", "true").option("inferSchema", "false")
    .csv(f"{ruta_base}/raw/clientes")
    .withColumn("_ingesta_ts", F.current_timestamp())
    .withColumn("_fuente", F.lit("crm_sistema"))
    .write.format("delta").mode("overwrite").save(f"{ruta_base}/bronze/clientes"))
print("✅ Bronze/clientes guardado")

# Productos
(spark.read.option("header", "true").option("inferSchema", "false")
    .csv(f"{ruta_base}/raw/productos")
    .withColumn("_ingesta_ts", F.current_timestamp())
    .withColumn("_fuente", F.lit("erp_sistema"))
    .write.format("delta").mode("overwrite").save(f"{ruta_base}/bronze/productos"))
print("✅ Bronze/productos guardado")

# COMMAND ----------

# Registrar en Unity Catalog como tablas managed
bronze_schema = "bronze"
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.{bronze_schema}")

for tabla in ["ventas", "clientes", "productos"]:
    (spark.read.format("delta").load(f"{ruta_base}/bronze/{tabla}")
        .write.format("delta").mode("overwrite")
        .saveAsTable(f"{catalog}.{bronze_schema}.{tabla}"))

print("Tablas Bronze registradas en Unity Catalog:")
spark.sql(f"SHOW TABLES IN {catalog}.{bronze_schema}").show()

spark.sql(f"""
  SELECT estado, COUNT(*) AS total
  FROM {catalog}.{bronze_schema}.ventas
  GROUP BY estado ORDER BY total DESC
""").show()

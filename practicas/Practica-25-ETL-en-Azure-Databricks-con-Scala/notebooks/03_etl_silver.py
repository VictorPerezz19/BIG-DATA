# Databricks notebook source
# MAGIC %md
# MAGIC # 03 · Capa SILVER — Limpieza y transformación

# COMMAND ----------

from pyspark.sql import functions as F

catalog = spark.sql("SELECT current_catalog()").first()[0]
print("=== SILVER: Limpieza y estandarización ===")

# COMMAND ----------

bronze = "bronze"
df_ventas_bronze    = spark.table(f"{catalog}.{bronze}.ventas")
df_clientes_bronze  = spark.table(f"{catalog}.{bronze}.clientes")
df_productos_bronze = spark.table(f"{catalog}.{bronze}.productos")

print(f"Bronze Ventas: {df_ventas_bronze.count()}")
print(f"Bronze Clientes: {df_clientes_bronze.count()}")
print(f"Bronze Productos: {df_productos_bronze.count()}")

# COMMAND ----------

# Silver CLIENTES
df_clientes_silver = (df_clientes_bronze
    .withColumn("cliente_id", F.col("cliente_id").cast("int"))
    .withColumn("edad", F.col("edad").cast("int"))
    .withColumn("activo", F.col("activo").cast("boolean"))
    .withColumn("fecha_registro", F.to_date("fecha_registro", "yyyy-MM-dd"))
    .withColumn("ciudad", F.trim("ciudad"))
    .withColumn("segmento", F.trim("segmento"))
    .drop("_ingesta_ts", "_fuente")
    .filter(F.col("cliente_id").isNotNull() & F.col("edad").between(18, 100)))

print(f"Silver Clientes: {df_clientes_silver.count()}")
display(df_clientes_silver.limit(5))

# COMMAND ----------

# Silver PRODUCTOS
df_productos_silver = (df_productos_bronze
    .withColumn("producto_id", F.col("producto_id").cast("int"))
    .withColumn("precio_base", F.col("precio_base").cast("double"))
    .withColumn("stock", F.col("stock").cast("int"))
    .withColumn("nombre", F.trim("nombre"))
    .withColumn("categoria", F.trim("categoria"))
    .drop("_ingesta_ts", "_fuente")
    .filter(F.col("producto_id").isNotNull() & (F.col("precio_base") > 0)))

print(f"Silver Productos: {df_productos_silver.count()}")
display(df_productos_silver)

# COMMAND ----------

# Silver VENTAS: filtrar inválidos
# (serverless trae ANSI activado: se usa try_cast para que un valor no numérico dé NULL en vez de error)
df_filtradas = (df_ventas_bronze
    .filter(F.col("cliente_id") != "NULL")
    .filter(F.expr("try_cast(cantidad AS int)") > 0)
    .filter(F.expr("try_cast(precio_unitario AS double)") > 0)
    .dropDuplicates(["venta_id"]))

print(f"Tras filtrar: {df_filtradas.count()} (de {df_ventas_bronze.count()})")

# COMMAND ----------

# Silver VENTAS: normalizar fechas (dd/MM/yyyy y yyyy-MM-dd → date)
df_fechas = (df_filtradas
    .withColumn("fecha_ok",
        F.when(F.col("fecha").contains("/"), F.to_date("fecha", "dd/MM/yyyy"))
         .otherwise(F.to_date("fecha", "yyyy-MM-dd")))
    .filter(F.col("fecha_ok").isNotNull()))

print(f"Con fecha válida: {df_fechas.count()}")

# COMMAND ----------

# Silver VENTAS: tipos e importes
df_ventas_silver = (df_fechas
    .withColumn("cliente_id", F.col("cliente_id").cast("int"))
    .withColumn("producto_id", F.col("producto_id").cast("int"))
    .withColumn("cantidad", F.col("cantidad").cast("int"))
    .withColumn("precio_unitario", F.col("precio_unitario").cast("double"))
    .withColumn("descuento_pct", F.col("descuento").cast("double"))
    .withColumn("importe_bruto", F.round(F.col("cantidad") * F.col("precio_unitario"), 2))
    .withColumn("importe_descuento", F.round(F.col("importe_bruto") * F.col("descuento_pct") / 100.0, 2))
    .withColumn("importe_neto", F.round(F.col("importe_bruto") - F.col("importe_descuento"), 2))
    .withColumn("anyo", F.year("fecha_ok"))
    .withColumn("mes", F.month("fecha_ok"))
    .withColumn("trimestre", F.quarter("fecha_ok"))
    .withColumn("dia_semana", F.dayofweek("fecha_ok"))
    .select("venta_id", F.col("fecha_ok").alias("fecha"), "anyo", "mes", "trimestre", "dia_semana",
            "cliente_id", "producto_id", "cantidad", "precio_unitario", "descuento_pct",
            "importe_bruto", "importe_descuento", "importe_neto", "canal", "estado", "_ingesta_fecha"))

print(f"Silver Ventas: {df_ventas_silver.count()} registros")
display(df_ventas_silver.limit(10))

# COMMAND ----------

# Guardar Silver en Unity Catalog
silver = "silver"
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.{silver}")

df_ventas_silver.write.format("delta").mode("overwrite").saveAsTable(f"{catalog}.{silver}.ventas")
df_clientes_silver.write.format("delta").mode("overwrite").saveAsTable(f"{catalog}.{silver}.clientes")
df_productos_silver.write.format("delta").mode("overwrite").saveAsTable(f"{catalog}.{silver}.productos")

print("Tablas Silver en Unity Catalog:")
spark.sql(f"SHOW TABLES IN {catalog}.{silver}").show()

# COMMAND ----------

# Informe de calidad de datos
bronze_total = df_ventas_bronze.count()
silver_total = spark.table(f"{catalog}.{silver}.ventas").count()
eliminados = bronze_total - silver_total

print("=" * 55)
print("INFORME DE CALIDAD — VENTAS")
print("=" * 55)
print(f"  Bronze (entrada): {bronze_total:6d}  (100.0%)")
print(f"  Silver (salida):  {silver_total:6d}  ({silver_total * 100.0 / bronze_total:.1f}%)")
print(f"  Eliminados:       {eliminados:6d}  ({eliminados * 100.0 / bronze_total:.1f}%)")
print("=" * 55)

spark.sql(f"""
  SELECT mes, COUNT(*) AS ventas, ROUND(SUM(importe_neto), 2) AS facturacion
  FROM {catalog}.{silver}.ventas
  GROUP BY mes ORDER BY mes
""").show()

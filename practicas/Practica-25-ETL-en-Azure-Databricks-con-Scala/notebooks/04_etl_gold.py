# Databricks notebook source
# MAGIC %md
# MAGIC # 04 · Capa GOLD — KPIs de negocio

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.window import Window

catalog = spark.sql("SELECT current_catalog()").first()[0]
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.gold")
print("=== GOLD: KPIs de negocio ===")

# COMMAND ----------

# JOIN enriquecido (sin .cache(): no soportado en serverless)
df_v = spark.table(f"{catalog}.silver.ventas")
df_c = spark.table(f"{catalog}.silver.clientes")
df_p = spark.table(f"{catalog}.silver.productos")

df_completo = (df_v.join(df_c, "cliente_id").join(df_p, "producto_id")
    .select(df_v["venta_id"], df_v["fecha"], df_v["anyo"], df_v["mes"], df_v["trimestre"],
            df_c["nombre"].alias("cliente"), df_c["ciudad"], df_c["segmento"],
            df_p["nombre"].alias("producto"), df_p["categoria"],
            df_v["cantidad"], df_v["importe_bruto"], df_v["importe_neto"],
            df_v["canal"], df_v["estado"]))

print(f"Dataset enriquecido: {df_completo.count()} registros")
display(df_completo.limit(5))

completadas = df_completo.filter(F.col("estado") == "Completado")

# COMMAND ----------

# Gold 1: Ventas por mes y categoría
gold_mensual = (completadas
    .groupBy("anyo", "mes", "trimestre", "categoria")
    .agg(F.count("venta_id").alias("num_ventas"),
         F.sum("cantidad").alias("unidades"),
         F.round(F.sum("importe_neto"), 2).alias("facturacion_neta"),
         F.round(F.avg("importe_neto"), 2).alias("ticket_medio"),
         F.round(F.sum("importe_bruto") - F.sum("importe_neto"), 2).alias("descuentos"))
    .orderBy("anyo", "mes", "categoria"))

gold_mensual.write.format("delta").mode("overwrite").saveAsTable(f"{catalog}.gold.ventas_mensual_categoria")
print("Gold 1: Ventas mensual por categoría")
display(gold_mensual)

# COMMAND ----------

# Gold 2: KPIs por segmento y ciudad
gold_segmento = (completadas
    .groupBy("segmento", "ciudad")
    .agg(F.countDistinct("venta_id").alias("transacciones"),
         F.countDistinct("cliente").alias("clientes_activos"),
         F.round(F.sum("importe_neto"), 2).alias("revenue_total"),
         F.round(F.avg("importe_neto"), 2).alias("pedido_medio"),
         F.round(F.sum("importe_neto") / F.countDistinct("cliente"), 2).alias("clv_medio"))
    .orderBy(F.col("revenue_total").desc()))

gold_segmento.write.format("delta").mode("overwrite").saveAsTable(f"{catalog}.gold.kpi_segmento")
print("Gold 2: KPIs por segmento")
display(gold_segmento)

# COMMAND ----------

# Gold 3: Ranking de productos por categoría
gold_ranking = (completadas
    .groupBy("producto", "categoria")
    .agg(F.sum("cantidad").alias("unidades_vendidas"),
         F.count("venta_id").alias("pedidos"),
         F.round(F.sum("importe_neto"), 2).alias("revenue"),
         F.round(F.avg("importe_neto"), 2).alias("precio_medio"))
    .withColumn("ranking", F.rank().over(Window.partitionBy("categoria").orderBy(F.col("revenue").desc())))
    .orderBy("categoria", "ranking"))

gold_ranking.write.format("delta").mode("overwrite").saveAsTable(f"{catalog}.gold.ranking_productos")
print("Gold 3: Ranking de productos")
display(gold_ranking)

# COMMAND ----------

# Gold 4: Ventas por canal y mes
gold_canal = (completadas
    .groupBy("canal", "mes")
    .agg(F.count("venta_id").alias("ventas"),
         F.round(F.sum("importe_neto"), 2).alias("facturacion"),
         F.round(F.avg("importe_neto"), 2).alias("ticket_medio"))
    .orderBy("canal", "mes"))

gold_canal.write.format("delta").mode("overwrite").saveAsTable(f"{catalog}.gold.ventas_canal")
print("Gold 4: Ventas por canal")
display(gold_canal)

# COMMAND ----------

# Resumen ejecutivo
total_fact = spark.sql(f"SELECT ROUND(SUM(facturacion_neta), 2) FROM {catalog}.gold.ventas_mensual_categoria").first()[0]
top_cat = spark.sql(f"""
  SELECT categoria FROM {catalog}.gold.ventas_mensual_categoria
  GROUP BY categoria ORDER BY SUM(facturacion_neta) DESC LIMIT 1""").first()[0]
top_canal = spark.sql(f"""
  SELECT canal FROM {catalog}.gold.ventas_canal
  GROUP BY canal ORDER BY SUM(facturacion) DESC LIMIT 1""").first()[0]

print("=" * 55)
print("RESUMEN EJECUTIVO — TechVentas S.L. 2024")
print("=" * 55)
print(f"  Facturación total:    EUR {total_fact:,.2f}")
print(f"  Categoría top:        {top_cat}")
print(f"  Canal principal:      {top_canal}")
print("=" * 55)

spark.sql(f"SHOW TABLES IN {catalog}.gold").show()

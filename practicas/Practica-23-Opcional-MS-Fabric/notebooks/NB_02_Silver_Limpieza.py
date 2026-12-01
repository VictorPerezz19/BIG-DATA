# NB_02_Silver_Limpieza  -  Silver: limpiar y conformar
# Lakehouse por defecto: LH_Silver. Se lee de LH_Bronze por ruta ABFS.

# ===================== Celda 1: leer desde Bronze =====================
BRONZE = "abfss://WS-DP600-Lab-VPM@onelake.dfs.fabric.microsoft.com/LH_Bronze.Lakehouse/Files/raw"

def leer(nombre):
    return (spark.read.option("header", True).option("inferSchema", True)
                 .csv(f"{BRONZE}/{nombre}"))

b_prod = leer("productos")
b_cli  = leer("clientes")
b_tie  = leer("tiendas")
b_ven  = leer("ventas")

print(b_ven.count(), "líneas en bronze")

# ===================== Celda 2: limpiar productos y clientes =====================
from pyspark.sql import functions as F

s_prod = (b_prod
    .dropDuplicates(["ProductCode"])
    .withColumn("Subcategory", F.coalesce("Subcategory", F.lit("Sin subcategoría")))
    .withColumn("Brand",       F.coalesce("Brand",       F.lit("Sin marca")))
    .withColumn("ListPrice",   F.col("ListPrice").cast("decimal(10,2)"))
)

s_cli = (b_cli
    .dropDuplicates(["CustomerCode"])
    .withColumn("Email", F.coalesce("Email", F.lit("desconocido@example.com")))
    .withColumn("FullName", F.concat_ws(" ", "FirstName", "LastName"))
)

s_tie = b_tie.dropDuplicates(["StoreCode"])

display(s_prod)

# ===================== Celda 3: limpiar ventas =====================
s_ven = (b_ven
    .dropDuplicates(["OrderNumber", "OrderLine"])
    .filter(~F.col("OrderNumber").startswith("TEST-"))
    .withColumn("OrderDate", F.to_date("OrderDate", "yyyy-MM-dd"))
    .withColumn("ShipDate",  F.to_date("ShipDate",  "dd/MM/yyyy"))
    .withColumn("Quantity",       F.col("Quantity").cast("int"))
    .withColumn("UnitPrice",      F.col("UnitPrice").cast("decimal(10,2)"))
    .withColumn("DiscountAmount", F.col("DiscountAmount").cast("decimal(10,2)"))
    .withColumn("GrossAmount", (F.col("Quantity") * F.col("UnitPrice")).cast("decimal(12,2)"))
    .withColumn("NetAmount",   (F.col("Quantity") * F.col("UnitPrice") - F.col("DiscountAmount")).cast("decimal(12,2)"))
    .filter(F.col("OrderDate").isNotNull() & F.col("ProductCode").isNotNull())
)

print("Silver ventas:", s_ven.count(), "filas (esperado: 1200)")
display(s_ven.limit(10))

# ===================== Celda 4: escribir tablas Delta =====================
for nombre, df in [("dim_producto_src", s_prod), ("dim_cliente_src", s_cli),
                   ("dim_tienda_src", s_tie),   ("ventas", s_ven)]:
    df.write.mode("overwrite").format("delta").saveAsTable(nombre)
    print(f"✔ Tabla Delta creada: {nombre}")

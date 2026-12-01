from functools import reduce

# DATOS INICIALES

ejecuciones = [
    {"pipeline": "ventas", "duracion_min": 18, "registros": 12000, "estado": "ok"},
    {"pipeline": "clientes", "duracion_min": 32, "registros": 8000, "estado": "ok"},
    {"pipeline": "inventario", "duracion_min": 12, "registros": 0, "estado": "error"},
    {"pipeline": "facturas", "duracion_min": 45, "registros": 15000, "estado": "ok"},
    {"pipeline": "devoluciones", "duracion_min": 26, "registros": 4000, "estado": "ok"},
    {"pipeline": "proveedores", "duracion_min": 15, "registros": 0, "estado": "error"},
]

# FILTRADO DE EJECUCIONES EXITOSAS (filter #1)

ejecuciones_ok = list(
    filter(lambda e: e["estado"] == "ok", ejecuciones)
)

# DETECCIÓN DE EJECUCIONES LENTAS (filter #2)

# Filtramos sobre ejecuciones_ok aquellas que superan los 25 minutos
ejecuciones_lentas = list(
    filter(lambda e: e["duracion_min"] > 25, ejecuciones_ok)
)

# TRANSFORMACIÓN DE DATOS (map)

# Generamos diccionarios nuevos con la duración también en segundos, sin tocar los originales
ejecuciones_transformadas = list(
    map(
        lambda e: {
            "pipeline": e["pipeline"],
            "duracion_min": e["duracion_min"],
            "duracion_seg": e["duracion_min"] * 60,
            "registros": e["registros"],
        },
        ejecuciones_ok,
    )
)

# TOTAL DE REGISTROS PROCESADOS (reduce #1)

total_registros = reduce(
    lambda acc, e: acc + e["registros"],
    ejecuciones_ok,
    0,
)

# TIEMPO TOTAL DE PROCESAMIENTO (reduce #2)

tiempo_total_min = reduce(
    lambda acc, e: acc + e["duracion_min"],
    ejecuciones_ok,
    0,
)


# ORDENACIÓN DE MAYOR A MENOR DURACIÓN (sorted)

# sorted() devuelve una lista nueva ordenada; reverse=True ordena de mayor a menor
ejecuciones_ordenadas = sorted(
    ejecuciones_ok,
    key=lambda e: e["duracion_min"],
    reverse=True,
)


#  INFORME FINAL

if __name__ == "__main__":
    nombres_lentos = [e["pipeline"] for e in ejecuciones_lentas]
    nombres_ordenados = [e["pipeline"] for e in ejecuciones_ordenadas]

    print(" INFORME DE PIPELINES ETL ")
    print(f"Número de ejecuciones exitosas: {len(ejecuciones_ok)}")
    print(f"Pipelines lentos (> 25 min): {nombres_lentos}")

    print("\n Detalle de ejecuciones exitosas transformadas")
    for item in ejecuciones_transformadas:
        print(item)

    print(f"\nTotal de registros procesados: {total_registros:,}".replace(",", " "))
    print(f"Tiempo acumulado de ejecución: {tiempo_total_min} minutos")
    print(f"Pipelines ordenados por duración (desc): {nombres_ordenados}")
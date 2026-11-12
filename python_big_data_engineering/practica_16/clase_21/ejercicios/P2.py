from functools import reduce

# DATOS INICIALES

pedidos = [
    {"pedido_id": "P001", "cliente": "Ana", "importe": 120.0, "estado": "completado"},
    {"pedido_id": "P002", "cliente": "Luis", "importe": 80.0, "estado": "pendiente"},
    {"pedido_id": "P003", "cliente": "Marta", "importe": 250.0, "estado": "completado"},
    {"pedido_id": "P004", "cliente": "Pedro", "importe": 60.0, "estado": "cancelado"},
    {"pedido_id": "P005", "cliente": "Lucía", "importe": 150.0, "estado": "completado"},
]

#  FILTRADO CON filter() Y lambda

# filter() devuelve un iterador; lo envolvemos en list() para poder reutilizarlo e imprimirlo.
pedidos_completados = list(
    filter(lambda p: p["estado"] == "completado", pedidos)
)

#  TRANSFORMACIÓN CON map() Y lambda

# Creamos un nuevo diccionario por cada pedido (sin mutar los diccionarios de 'pedidos')
# aplicando el 21 % de IVA (* 1.21) y redondeando a 2 decimales.
pedidos_transformados = list(
    map(
        lambda p: {
            "pedido_id": p["pedido_id"],
            "cliente": p["cliente"],
            "importe_final": round(p["importe"] * 1.21, 2),
        },
        pedidos_completados,
    )
)

#  ACUMULACIÓN CON reduce()

# 'acc' es el acumulador (iniciado en 0) y 'p' es cada diccionario de pedidos_transformados.
facturacion_total = reduce(
    lambda acc, p: acc + p["importe_final"],
    pedidos_transformados,
    0,
)

# FUNCIÓN LAMBDA INDEPENDIENTE Y map()

clasificar_importe = lambda importe: "Alto" if importe >= 200 else "Normal"

clasificaciones = list(
    map(lambda p: clasificar_importe(p["importe_final"]), pedidos_transformados)
)

# PRESENTACIÓN DE RESULTADOS

if __name__ == "__main__":
    print(" PEDIDOS COMPLETADOS ")
    for p in pedidos_completados:
        print(p)

    print("\n PEDIDOS TRANSFORMADOS (CON 21 % IVA) ")
    for p in pedidos_transformados:
        print(p)

    print(f"\nClasificaciones: {clasificaciones}")
    print(f"Facturación total con IVA: {facturacion_total:.2f} €")
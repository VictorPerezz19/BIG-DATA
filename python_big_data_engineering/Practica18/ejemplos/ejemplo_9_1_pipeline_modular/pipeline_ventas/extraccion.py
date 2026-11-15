def leer_registros(texto):
    lineas = texto.strip().split("\n")
    for linea in lineas[1:]:
        yield linea

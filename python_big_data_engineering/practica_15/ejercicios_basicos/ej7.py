class Valoracion:
    def __init__(self, texto):
        # 1. Separamos el texto por la barra '/' con .split("/")
        #    Ej: "4,5/5" se convierte en la lista ["4,5", "5"]
        #    Tomamos la primera posición [0], que es "4,5".
        parte_nota = texto.split("/")[0]

        # 2. Reemplazamos la coma decimal por un punto con .replace(",", ".")
        #    Ej: "4,5" pasa a ser "4.5".
        parte_nota = parte_nota.replace(",", ".")

        # 3. Lo convertimos a float y lo guardamos en el atributo privado __nota
        self.__nota = float(parte_nota)

    def __float__(self):
        # Se activa cuando alguien hace float(v)
        return self.__nota 

    def __int__(self):
        # Se activa cuando alguien hace int(v)
        # round() redondea al entero más próximo (ej: 4.5 -> 4 o 2.4 -> 2)
        return int(round(self.__nota))

    def __bool__(self):
        # Se activa cuando se evalúa como booleano (bool(v) o en un 'if v:')
        # Devuelve False si es 0.0 (sin valorar) y True en cualquier otro caso
        return self.__nota != 0

    def __str__(self):
        # Se activa cuando alguien hace str(v) o print(v)
        # Obtenemos las estrellas llenas usando el método __int__ (int(self))
        estrellas_llenas = int(self)
        # El resto hasta 5 son estrellas vacías
        estrellas_vacias = 5 - estrellas_llenas

        # Multiplicar un string por un número lo repite esa cantidad de veces
        estrellas = ("★" * estrellas_llenas) + ("☆" * estrellas_vacias)

        # Montamos el texto final: "★★★★☆ (4.5)"
        return estrellas + " (" + str(self.__nota) + ")"


# Código de prueba
respuestas = ["4,5/5", "3/5", "0/5", "2,4/5", "5/5", "0/5"]
valoraciones = [Valoracion(r) for r in respuestas]

for v in valoraciones:
    print(str(v), float(v), int(v), bool(v))

# 'if v' llama internamente a v.__bool__(); descarta las notas que sean 0
validas = [v for v in valoraciones if v]
print("Respuestas válidas:", len(validas), "de", len(valoraciones))
print("Media:", round(sum([float(v) for v in validas]) / len(validas), 2))
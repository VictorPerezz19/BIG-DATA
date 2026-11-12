from typing import Callable

# PARTE A: Jerarquía de clases (Herencia y super())

class Envio:
    def __init__(self, envio_id: str, destino: str, peso: float) -> None:
        self.envio_id = envio_id
        self.destino = destino
        self.peso = peso

    def calcular_coste(self) -> float:
        # Tarifa base (la devolvemos en float para mantener consistencia en los cálculos)
        return float(self.peso * 2)

    def mostrar_informacion(self) -> str:
        return f"ID: {self.envio_id} | Destino: {self.destino} | Peso: {self.peso} kg"


class EnvioNacional(Envio):
    # No definimos __init__ porque hereda directamente el de Envio
    def calcular_coste(self) -> float:
        # super().calcular_coste() devuelve peso * 2
        return super().calcular_coste() + 3


class EnvioInternacional(Envio):
    def calcular_coste(self) -> float:
        return super().calcular_coste() + 15


class EnvioUrgente(Envio):
    def calcular_coste(self) -> float:
        return super().calcular_coste() * 1.5

# PARTE D: Programación funcional (Funciones de orden superior y Closures)

def aplicar_operacion(funcion: Callable[[float], float], valor: float) -> float:
    # Ejecuta la función recibida como parámetro sobre el valor
    return funcion(valor)


def redondear_euros(importe: float) -> float:
    return round(importe, 2)

def crear_descuento(porcentaje: float) -> Callable[[float], float]:
    # Closure (clausura): la función interna 'aplicar_descuento' recuerda el valor
    # de 'porcentaje' incluso después de que crear_descuento haya terminado de ejecutarse.
    def aplicar_descuento(importe: float) -> float:
        return importe * (1 - porcentaje / 100)

    return aplicar_descuento

# EJECUCIÓN PRINCIPAL (Partes B, C, D y E)

if __name__ == "__main__":
    # Parte B: Creación exacta de los 7 objetos
    envios = [
        EnvioNacional("E01", "Madrid", 2),
        EnvioInternacional("E02", "París", 3),
        EnvioUrgente("E03", "Sevilla", 4),
        EnvioNacional("E04", "Valencia", 5),
        EnvioInternacional("E05", "Roma", 1),
        EnvioUrgente("E06", "Bilbao", 2),
        EnvioNacional("E07", "Málaga", 1),
    ]

    # Parte E.1 y Parte B: Recorrido polimórfico
    for envio in envios:
        print(f"{envio.envio_id}: {envio.calcular_coste()} €")

    # RESPUESTA A LA PREGUNTA (PARTE B):
    # ¿Por qué esta llamada ejecuta una versión diferente de calcular_coste() dependiendo del objeto?
    # Debido al polimorfismo y al enlace dinámico (dynamic dispatch) de Python. Aunque todos los 
    # objetos están almacenados en la misma lista y se invoca exactamente la misma interfaz 
    # (envio.calcular_coste()), en tiempo de ejecución Python inspecciona la clase real de cada 
    # instancia (MRO - Method Resolution Order) y ejecuta el método sobrescrito en su subclase 
    # específica (EnvioNacional, EnvioInternacional o EnvioUrgente) en lugar del método base de Envio.

    # Parte C.1: List comprehension (envíos con coste >= 12 €)
    envios_caros = [e.envio_id for e in envios if e.calcular_coste() >= 12]

    # Parte C.2: Set comprehension (modalidades únicas utilizadas)
    tipos_envio = {type(e).__name__ for e in envios}

    # Parte C.3: Dictionary comprehension (mapa de id -> coste original)
    costes_por_envio = {e.envio_id: e.calcular_coste() for e in envios}

    # Parte D.2: Instanciamos la función de descuento del 10 %
    descontar_10 = crear_descuento(10)

    # Parte D.3: Dictionary comprehension combinada con programación funcional
    # Filtramos los envíos >= 12 €, aplicamos el descuento del 10 % y redondeamos a 2 decimales
    # anidando aplicar_operacion(), sin alterar los objetos ni costes_por_envio.
    costes_con_descuento = {
        e.envio_id: aplicar_operacion(
            redondear_euros,
            aplicar_operacion(descontar_10, e.calcular_coste())
        )
        for e in envios
        if e.calcular_coste() >= 12
    }

    # Parte E.2 a E.5: Impresión del informe final en el orden exacto
    print(f"\nEnvíos caros: {envios_caros}")
    print(f"\nTipos de envío: {sorted(tipos_envio)}")
    print(f"\nCostes por envío: {costes_por_envio}")
    print(f"\nCostes con descuento: {costes_con_descuento}")
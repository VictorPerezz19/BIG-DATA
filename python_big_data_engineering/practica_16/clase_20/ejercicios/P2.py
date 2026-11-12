
# SUPERCLASE (Atributos y métodos comunes)

class DispositivoIoT:
    def __init__(self, device_id: str, nombre: str, ubicacion: str, valor: float, unidad: str) -> None:
        # Fíjate que ya NO existe el atributo 'tipo' ni los parámetros opcionales en None.
        self.device_id = device_id
        self.nombre = nombre
        self.ubicacion = ubicacion
        self.valor = valor
        self.unidad = unidad

    def mostrar_informacion(self) -> None:
        print(f"ID: {self.device_id}")
        print(f"Nombre: {self.nombre}")
        print(f"Ubicación: {self.ubicacion}")
        print(f"Valor: {self.valor} {self.unidad}")

# SUBCLASES (Hijas directas de DispositivoIoT)

class SensorHumedad(DispositivoIoT):
    def __init__(self, device_id: str, nombre: str, ubicacion: str, valor: float, unidad: str,
                 profundidad: int, calibracion: str) -> None:
        super().__init__(device_id, nombre, ubicacion, valor, unidad)
        self.profundidad = profundidad
        self.calibracion = calibracion

    def mostrar_informacion(self) -> None:
        super().mostrar_informacion()
        print(f"Profundidad: {self.profundidad} cm")
        print(f"Calibración: {self.calibracion}")


class SensorTemperatura(DispositivoIoT):
    def __init__(self, device_id: str, nombre: str, ubicacion: str, valor: float, unidad: str,
                 altitud: int, precision: float) -> None:
        super().__init__(device_id, nombre, ubicacion, valor, unidad)
        self.altitud = altitud
        self.precision = precision

    def mostrar_informacion(self) -> None:
        super().mostrar_informacion()
        print(f"Altitud: {self.altitud} m")
        print(f"Precisión: {self.precision} °C")


class SensorViento(DispositivoIoT):
    def __init__(self, device_id: str, nombre: str, ubicacion: str, valor: float, unidad: str,
                 orientacion: str, velocidad_maxima: float) -> None:
        super().__init__(device_id, nombre, ubicacion, valor, unidad)
        self.orientacion = orientacion
        self.velocidad_maxima = velocidad_maxima

    def mostrar_informacion(self) -> None:
        super().mostrar_informacion()
        print(f"Orientación: {self.orientacion}")
        print(f"Velocidad máxima: {self.velocidad_maxima} km/h")


class SensorTanque(DispositivoIoT):
    def __init__(self, device_id: str, nombre: str, ubicacion: str, valor: float, unidad: str,
                 capacidad: int, nivel_bateria: int) -> None:
        super().__init__(device_id, nombre, ubicacion, valor, unidad)
        self.capacidad = capacidad
        self.nivel_bateria = nivel_bateria

    def mostrar_informacion(self) -> None:
        super().mostrar_informacion()
        print(f"Capacidad: {self.capacidad} L")
        print(f"Nivel de batería: {self.nivel_bateria} %")

# EJECUCIÓN, ISINSTANCE() Y VARS()

if __name__ == "__main__":
    # 1. Creamos 2 objetos de cada subclase (8 dispositivos en total)
    hum1 = SensorHumedad("DEV001", "Sensor de suelo", "Parcela A", 45, "%", 30, "Automática")
    hum2 = SensorHumedad("DEV002", "Sensor radicular", "Parcela B", 52, "%", 50, "Manual")

    temp1 = SensorTemperatura("DEV003", "Sensor ambiental", "Parcela B", 26, "°C", 650, 0.5)
    temp2 = SensorTemperatura("DEV004", "Sensor invernadero", "Parcela D", 31, "°C", 640, 0.2)

    viento1 = SensorViento("DEV005", "Anemómetro norte", "Parcela C", 18, "km/h", "Norte", 80)
    viento2 = SensorViento("DEV006", "Anemómetro sur", "Parcela A", 22, "km/h", "Suroeste", 95)

    tanque1 = SensorTanque("DEV007", "Tanque principal", "Parcela A", 75, "%", 5000, 90)
    tanque2 = SensorTanque("DEV008", "Depósito auxiliar", "Parcela C", 40, "%", 2000, 65)

    # 2. Almacenamos los 8 objetos en una única lista
    dispositivos = [hum1, hum2, temp1, temp2, viento1, viento2, tanque1, tanque2]

    # 3 y 4. Recorremos la lista, mostramos info y clasificamos con isinstance()
    for dispositivo in dispositivos:
        dispositivo.mostrar_informacion()

        # Comprobación de tipo en tiempo de ejecución para el mensaje personalizado
        if isinstance(dispositivo, SensorHumedad):
            print("Categoría: Sensor de humedad")
        elif isinstance(dispositivo, SensorTemperatura):
            print("Categoría: Sensor de temperatura")
        elif isinstance(dispositivo, SensorViento):
            print("Categoría: Sensor de viento")
        elif isinstance(dispositivo, SensorTanque):
            print("Categoría: Sensor de tanque")

        print("-" * 40)

    # 5. Comprobación con vars() de que no existen atributos basura en None
    print("\n AUDITORÍA DE ATRIBUTOS CON vars() ")
    print("Atributos de hum1:", vars(hum1))
    print("Atributos de tanque1:", vars(tanque1))
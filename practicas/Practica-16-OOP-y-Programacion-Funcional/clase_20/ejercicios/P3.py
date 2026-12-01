# SUPERCLASE
class RecursoComputacional:
    def __init__(self, id_recurso: str, nombre: str, fabricante: str,
                 potencia_w: float, horas_uso: float) -> None:
        self.id_recurso = id_recurso
        self.nombre = nombre
        self.fabricante = fabricante
        self.potencia_w = potencia_w
        self.horas_uso = horas_uso

    def mostrar_informacion(self) -> None:
        # Mostramos los datos comunes; las subclases añadirán su "Tipo" y datos propios
        print(f"Recurso: {self.id_recurso}")
        print(f"Nombre: {self.nombre}")
        print(f"Fabricante: {self.fabricante}")

    def calcular_consumo(self) -> float:
        # Método heredado tal cual por todas las subclases (no hace falta sobrescribirlo)
        return (self.potencia_w * self.horas_uso) / 1000


# SUBCLASES

class Ordenador(RecursoComputacional):
    def __init__(self, id_recurso: str, nombre: str, fabricante: str,
                 potencia_w: float, horas_uso: float,
                 procesador: str, ram_gb: int, sistema_operativo: str) -> None:
        super().__init__(id_recurso, nombre, fabricante, potencia_w, horas_uso)
        self.procesador = procesador
        self.ram_gb = ram_gb
        self.sistema_operativo = sistema_operativo

    def mostrar_informacion(self) -> None:
        super().mostrar_informacion()
        print("Tipo: Ordenador")
        print(f"Procesador: {self.procesador}")
        print(f"RAM: {self.ram_gb} GB")
        print(f"Sistema operativo: {self.sistema_operativo}")


class Servidor(RecursoComputacional):
    def __init__(self, id_recurso: str, nombre: str, fabricante: str,
                 potencia_w: float, horas_uso: float,
                 num_cpu: int, ram_gb: int, almacenamiento_tb: float) -> None:
        super().__init__(id_recurso, nombre, fabricante, potencia_w, horas_uso)
        self.num_cpu = num_cpu
        self.ram_gb = ram_gb
        self.almacenamiento_tb = almacenamiento_tb

    def mostrar_informacion(self) -> None:
        super().mostrar_informacion()
        print("Tipo: Servidor")
        print(f"Número de CPU: {self.num_cpu}")
        print(f"RAM: {self.ram_gb} GB")
        print(f"Almacenamiento: {self.almacenamiento_tb} TB")


class DispositivoEdge(RecursoComputacional):
    def __init__(self, id_recurso: str, nombre: str, fabricante: str,
                 potencia_w: float, horas_uso: float,
                 modelo_gpu: str, memoria_gpu_gb: int, tipo_inferencia: str) -> None:
        super().__init__(id_recurso, nombre, fabricante, potencia_w, horas_uso)
        self.modelo_gpu = modelo_gpu
        self.memoria_gpu_gb = memoria_gpu_gb
        self.tipo_inferencia = tipo_inferencia

    def mostrar_informacion(self) -> None:
        super().mostrar_informacion()
        print("Tipo: Dispositivo Edge")
        print(f"Modelo GPU: {self.modelo_gpu}")
        print(f"Memoria GPU: {self.memoria_gpu_gb} GB")
        print(f"Tipo de inferencia: {self.tipo_inferencia}")

# EJECUCIÓN Y ESTADÍSTICAS DEL LABORATORIO
if __name__ == "__main__":
    # 1. Crear al menos dos objetos de cada subclase
    pc1 = Ordenador("PC-01", "Workstation Data 1", "Dell", 250, 50, "Intel Core i7", 32, "Windows 11")
    pc2 = Ordenador("PC-02", "Workstation Data 2", "Lenovo", 300, 40, "AMD Ryzen 9", 64, "Ubuntu 24.04")

    srv1 = Servidor("SRV-01", "Nodo Spark Master", "HPE", 700, 60, 2, 128, 4)
    srv2 = Servidor("SRV-02", "Nodo Worker GPU", "Dell EMC", 850, 55, 4, 256, 8)

    edge1 = DispositivoEdge("EDGE-01", "Nodo Visión Cámara 1", "NVIDIA", 30, 120, "Ampere 1024-core", 16, "Visión artificial")
    edge2 = DispositivoEdge("EDGE-02", "Nodo Sensores Campo", "NVIDIA", 15, 200, "Volta 384-core", 8, "Series temporales")

    # 2. Guardar todos en una lista
    recursos = [pc1, pc2, srv1, srv2, edge1, edge2]

    # Variables de control para el resumen
    consumo_total = 0.0
    cont_ordenadores = 0
    cont_servidores = 0
    cont_edge = 0

    # Tomamos el primer elemento como referencia inicial para buscar el máximo
    recurso_mayor_consumo = recursos[0]

    print("LABORATORIO BIG DATA\n")

    # 3, 4, 5, 6 y 7. Recorremos la lista una sola vez para calcular todo
    for rec in recursos:
        rec.mostrar_informacion()
        consumo = rec.calcular_consumo()
        print(f"Consumo acumulado: {consumo:.2f} kWh\n")

        # Acumulamos consumo total
        consumo_total += consumo

        # Comprobamos si este recurso supera al máximo registrado hasta ahora
        if consumo > recurso_mayor_consumo.calcular_consumo():
            recurso_mayor_consumo = rec

        # Contamos instancias por tipo usando isinstance()
        if isinstance(rec, Ordenador):
            cont_ordenadores += 1
        elif isinstance(rec, Servidor):
            cont_servidores += 1
        elif isinstance(rec, DispositivoEdge):
            cont_edge += 1

    print(" RESUMEN DEL LABORATORIO\n")
    print(f"Ordenadores: {cont_ordenadores}")
    print(f"Servidores: {cont_servidores}")
    print(f"Dispositivos Edge: {cont_edge}\n")
    print(f"Consumo total: {consumo_total:.2f} kWh")
    print(f"Dispositivo de mayor consumo: {recurso_mayor_consumo.id_recurso} ({recurso_mayor_consumo.calcular_consumo():.2f} kWh)")
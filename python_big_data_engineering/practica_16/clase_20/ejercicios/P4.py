
# PARTE A: Superclase ArchivoDatos

class ArchivoDatos:
    def __init__(self, nombre: str, tamano: float) -> None:
        self.nombre = nombre
        self.tamano = tamano

    def mostrar_informacion(self) -> None:
        print(f"Nombre: {self.nombre}")
        print(f"Tamaño: {self.tamano} MB")

    def procesar(self) -> None:
        print("Procesamiento genérico de archivo")

# PARTE B: Subclases (CSV, JSON, TXT)

class ArchivoCSV(ArchivoDatos):
    # No definimos __init__ porque hereda exactamente el de ArchivoDatos (sin super())
    def procesar(self) -> None:
        print(f"Procesando archivo CSV: {self.nombre}")
        print("Leyendo registros separados por comas...")


class ArchivoJSON(ArchivoDatos):
    def procesar(self) -> None:
        print(f"Procesando archivo JSON: {self.nombre}")
        print("Extrayendo propiedades de los objetos JSON...")


class ArchivoTXT(ArchivoDatos):
    def procesar(self) -> None:
        print(f"Procesando archivo TXT: {self.nombre}")
        print("Leyendo líneas y realizando limpieza básica...")

# PARTE F: Ampliación del sistema (XML)

class ArchivoXML(ArchivoDatos):
    def procesar(self) -> None:
        print(f"Procesando archivo XML: {self.nombre}")
        print("Analizando etiquetas y atributos XML...")

# PARTE D: Función polimórfica

def ejecutar_procesamiento(archivo: ArchivoDatos) -> None:
    archivo.mostrar_informacion()
    archivo.procesar()
    print()  # Línea en blanco para separar cada bloque en la salida


# PARTES C, E y F: Ejecución principal

if __name__ == "__main__":
    # Parte C: Creación de los objetos iniciales
    archivo1 = ArchivoCSV("ventas.csv", 15)
    archivo2 = ArchivoJSON("sensores.json", 8)
    archivo3 = ArchivoTXT("logs.txt", 25)

    # Parte F: Incorporación del nuevo objeto XML
    archivo4 = ArchivoXML("configuracion.xml", 4)

    # Parte E + F: Lista única con todos los archivos
    archivos = [archivo1, archivo2, archivo3, archivo4]

    # Recorremos la lista llamando a la misma función para todos
    for archivo in archivos:
        ejecutar_procesamiento(archivo)


# 1. ¿Qué métodos heredan las clases hijas de ArchivoDatos?
#    Heredan los tres métodos definidos en ArchivoDatos: __init__(), 
#    mostrar_informacion() y procesar(). Los dos primeros se utilizan tal 
#    cual fueron definidos en la superclase, mientras que procesar() es 
#    sobrescrito en cada s
# subclase.

# 2. ¿Por qué las subclases sobrescriben el método procesar()?
#    Porque el procesamiento genérico de la superclase no sirve para tratar 
#    los datos específicos de cada formato. Sobrescribirlo permite mantener 
#    una interfaz común (mismo nombre de método) adaptando su comportamiento 
#    interno a la lógica de CSV, JSON, TXT o XML.

# 3. ¿Dónde se aplica exactamente el polimorfismo en este ejercicio?
#    En la función ejecutar_procesamiento(archivo) y en el bucle for que la 
#    invoca. La función recibe objetos de distintas subclases y ejecuta 
#    archivo.procesar(), obteniendo comportamientos diferentes según el tipo 
#    real de cada objeto en tiempo de ejecución.

# 4. ¿Por qué no necesitamos utilizar if o elif para identificar cada tipo de archivo?
#    Porque Python resuelve dinámicamente en tiempo de ejecución (dynamic dispatch) 
#    qué versión del método procesar() corresponde a cada objeto, buscando 
#    primero en la propia clase del objeto antes que en la superclase.

# 5. ¿Qué ventaja ofrece el polimorfismo cuando incorporamos la clase ArchivoXML?
#    Permite ampliar el sistema sin modificar el código existente (principio 
#    Abierto/Cerrado). Basta con crear la nueva subclase ArchivoXML y añadir 
#    el objeto a la lista, sin tocar ni la función ejecutar_procesamiento() 
#    ni el bucle principal.

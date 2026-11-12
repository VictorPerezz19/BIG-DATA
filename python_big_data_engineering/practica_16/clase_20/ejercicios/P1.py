# SUPERCLASE (Clase Padre)

class Empleado:
    # El constructor __init__ recibe los 4 atributos comunes a TODOS los trabajadores.
    def __init__(self, id_empleado: str, nombre: str, salario_base: float, departamento: str) -> None:
        self.id_empleado = id_empleado
        self.nombre = nombre
        self.salario_base = salario_base
        self.departamento = departamento

    # Método base que imprime los datos generales.
    def mostrar_informacion(self) -> None:
        print(f"ID: {self.id_empleado}")
        print(f"Nombre: {self.nombre}")
        print(f"Departamento: {self.departamento}")
        print(f"Salario base: {self.salario_base} €")

# SUBCLASES (Clases Hijas)

# Al poner (Empleado) entre paréntesis, indicamos que Desarrollador hereda de Empleado.
class Desarrollador(Empleado):
    def __init__(self, id_empleado: str, nombre: str, salario_base: float, departamento: str, 
                 lenguaje_principal: str, nivel: str) -> None:
        # super().__init__(...) llama al constructor de Empleado para no repetir self.id_empleado = ...
        super().__init__(id_empleado, nombre, salario_base, departamento)
        # Añadimos únicamente los atributos propios de un Desarrollador
        self.lenguaje_principal = lenguaje_principal
        self.nivel = nivel

    # Sobrescribimos (override) el método de la clase padre
    def mostrar_informacion(self) -> None:
        # Primero ejecutamos el mostrar_informacion() del padre (imprime ID, Nombre, Depto y Salario)
        super().mostrar_informacion()
        # Después imprimimos los datos específicos de esta subclase
        print(f"Lenguaje principal: {self.lenguaje_principal}")
        print(f"Nivel: {self.nivel}")


class AnalistaDatos(Empleado):
    def __init__(self, id_empleado: str, nombre: str, salario_base: float, departamento: str, 
                 herramienta_bi: str, especialidad: str) -> None:
        super().__init__(id_empleado, nombre, salario_base, departamento)
        self.herramienta_bi = herramienta_bi
        self.especialidad = especialidad

    def mostrar_informacion(self) -> None:
        super().mostrar_informacion()
        print(f"Herramienta BI: {self.herramienta_bi}")
        print(f"Especialidad: {self.especialidad}")


class AdministradorSistemas(Empleado):
    def __init__(self, id_empleado: str, nombre: str, salario_base: float, departamento: str, 
                 sistema_operativo: str, certificacion: str) -> None:
        super().__init__(id_empleado, nombre, salario_base, departamento)
        self.sistema_operativo = sistema_operativo
        self.certificacion = certificacion

    def mostrar_informacion(self) -> None:
        super().mostrar_informacion()
        print(f"Sistema operativo: {self.sistema_operativo}")
        print(f"Certificación: {self.certificacion}")


# INSTANCIACIÓN Y EJECUCIÓN

if __name__ == "__main__":
    # Creamos 2 objetos de cada subclase (6 en total)
    dev1 = Desarrollador("E001", "VIctor López", 2800, "Desarrollo", "Python", "Senior")
    dev2 = Desarrollador("E003", "Marcos Ruiz", 2100, "Desarrollo", "Java", "Junior")

    analista1 = AnalistaDatos("E002", "Carlos Pérez", 2600, "Datos", "Power BI", "Análisis de ventas")
    analista2 = AnalistaDatos("E005", "Luis Díaz", 2750, "Datos", "Tableau", "Predicción de demanda")

    sysadmin1 = AdministradorSistemas("E003", "Laura Gómez", 2900, "Infraestructura", "Linux", "AZ-104")
    sysadmin2 = AdministradorSistemas("E006", "Javier Torres", 2850, "Infraestructura", "Windows Server", "AWS SAA")

    # Guardamos los 6 objetos en una única lista
    empleados = [dev1, dev2, analista1, analista2, sysadmin1, sysadmin2]

    # Recorremos la lista. Aquí ocurre el POLIMORFISMO:
    # Aunque todos están mezclados en la misma lista, Python sabe automáticamente
    # qué versión de mostrar_informacion() debe ejecutar según el tipo de cada objeto.
    for emp in empleados:
        emp.mostrar_informacion()
        print()  # Salto de línea en blanco para separar cada ficha
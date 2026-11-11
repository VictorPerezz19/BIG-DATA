class Mensaje:
    ROLES_VALIDOS = ("system", "user", "assistant")

    def __init__(self, rol, contenido):
        self.rol = rol
        self.contenido = contenido

    def tokens(self):
        # Estimación: 1 token por palabra separando por espacios
        return len(self.contenido.split())

    def a_dict(self):
        return {"role": self.rol, "content": self.contenido}

    def __str__(self):
        return "[" + self.rol + "] " + self.contenido


class Conversacion:
    def __init__(self, max_tokens):
        self.max_tokens = max_tokens
        self.__mensajes = []

    def agregar(self, rol, contenido):
        # Valida contra los roles permitidos en la clase Mensaje
        if rol not in Mensaje.ROLES_VALIDOS:
            return False

        nuevo_mensaje = Mensaje(rol, contenido)
        self.__mensajes.append(nuevo_mensaje)
        self._recortar()
        return True

    def __iadd__(self, tupla_mensaje):
        # Sobrecarga del operador += recibiendo (rol, contenido)
        rol, contenido = tupla_mensaje
        self.agregar(rol, contenido)
        return self

    def tokens_totales(self):
        # Suma los tokens de cada objeto Mensaje guardado
        return sum([m.tokens() for m in self.__mensajes])

    def _recortar(self):
        # Mientras exceda el límite, busca y elimina el mensaje más antiguo que NO sea 'system'
        while self.tokens_totales() > self.max_tokens:
            indice_a_borrar = None
            for i, msg in enumerate(self.__mensajes):
                if msg.rol != "system":
                    indice_a_borrar = i
                    break

            if indice_a_borrar is not None:
                self.__mensajes.pop(indice_a_borrar)
            else:
                # Si solo quedan mensajes 'system', no se puede recortar más
                break

    def __len__(self):
        # Permite usar len(conv)
        return len(self.__mensajes)

    def __contains__(self, palabra):
        # Permite hacer 'palabra in conv' ignorando mayúsculas/minúsculas
        palabra_lower = palabra.lower()
        for msg in self.__mensajes:
            if palabra_lower in msg.contenido.lower():
                return True
        return False

    def para_api(self):
        # Devuelve la lista formateada para APIs de LLMs
        return [m.a_dict() for m in self.__mensajes]

    def __str__(self):
        # Une la representación textual de cada mensaje con un salto de línea
        return "\n".join([str(m) for m in self.__mensajes])


# Código de prueba
conv = Conversacion(max_tokens=30)
conv += ("system", "Eres el asistente de siniestros de Seguros Brisamar")
conv += ("user", "Quiero dar un parte de mi coche")
conv += ("assistant", "Claro, ¿cuál es la matrícula del vehículo?")

print(conv.agregar("cliente", "Hola"))
print(len(conv), conv.tokens_totales())
 
conv += ("user", "Es la 4821 KLM y el golpe fue en un parking")
print(len(conv), conv.tokens_totales())

print(conv)
print("matrícula" in conv, "COCHE" in conv)
print(conv.para_api()[0])
from modelo.personal import Personal, leerPersonal, guardarPersonal


class ControladorPersonal:
    def __init__(self):
        self.personal = []

    def registrarPersonal(self, identificador, nombre, acreditacion, rol):
        persona = Personal(identificador, nombre, acreditacion, rol)

        if self.buscarPersonal(persona.identificador) is not None:
            raise ValueError("El personal ya está registrado.")

        self.personal.append(persona)
        return persona

    def registrarPiloto(self, identificador, nombre, acreditacion):
        return self.registrarPersonal(
            identificador, nombre, acreditacion, "piloto"
        )

    def registrarInstructor(self, identificador, nombre, acreditacion):
        return self.registrarPersonal(
            identificador, nombre, acreditacion, "instructor"
        )

    def listarPersonal(self):
        return self.personal[:]

    def buscarPersonal(self, identificador):
        identificador = identificador.strip().upper()

        for persona in self.personal:
            if persona.identificador == identificador:
                return persona

        return None

    def cargarPersonal(self, ruta="personal.json"):
        self.personal = leerPersonal(ruta)

    def guardarPersonal(self, ruta="personal.json"):
        guardarPersonal(ruta, self.personal)
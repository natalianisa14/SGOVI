from controlador.controlador_personal import ControladorPersonal


class VistaPersonal:
    def __init__(self, controlador):
        self.controlador = controlador
        self.hayCambios = False

    def mostrarMenu(self):
        while True:
            print("\n--- GESTIÓN DE PERSONAL ---")
            print("1. Registrar piloto")
            print("2. Registrar instructor")
            print("3. Listar personal")
            print("4. Buscar personal")
            print("0. Volver")

            opcion = input("Elige una opción: ")

            try:
                if opcion == "1":
                    self.registrarPiloto()

                elif opcion == "2":
                    self.registrarInstructor()

                elif opcion == "3":
                    self.listarPersonal()

                elif opcion == "4":
                    self.buscarPersonal()

                elif opcion == "0":
                    break

                else:
                    print("Opción no válida.")

            except ValueError as error:
                print(error)

    def registrarPiloto(self):
        identificador = input("Identificador: ")
        nombre = input("Nombre: ")
        acreditacion = input("Acreditación: ")

        self.controlador.registrarPiloto(
            identificador, nombre, acreditacion
        )

        self.hayCambios = True
        print("Piloto registrado correctamente.")

    def registrarInstructor(self):
        identificador = input("Identificador: ")
        nombre = input("Nombre: ")
        acreditacion = input("Acreditación: ")

        self.controlador.registrarInstructor(
            identificador, nombre, acreditacion
        )

        self.hayCambios = True
        print("Instructor registrado correctamente.")

    def listarPersonal(self):
        personal = self.controlador.listarPersonal()

        if not personal:
            print("No hay personal registrado.")

        else:
            for persona in personal:
                self.mostrarPersona(persona)

    def buscarPersonal(self):
        identificador = input("Identificador: ")
        persona = self.controlador.buscarPersonal(identificador)

        if persona is None:
            print("No se ha encontrado al personal.")
        else:
            self.mostrarPersona(persona)

    def mostrarPersona(self, persona):
        print(f"Identificador: {persona.identificador}")
        print(f"Nombre: {persona.nombre}")
        print(f"Acreditación: {persona.acreditacion}")
        print(f"Rol: {persona.rol}")
        print("-----------------------------")


if __name__ == "__main__":
    controlador = ControladorPersonal()
    controlador.cargarPersonal()

    vista = VistaPersonal(controlador)
    vista.mostrarMenu()

    if vista.hayCambios:
        controlador.guardarPersonal()
from controlador.controlador_incidencias import ControladorIncidencias
from modelo.incidencia import ErrorArchivoIncidencias


class VistaIncidencias:
    def __init__(self, controlador):
        self._controlador = controlador
        self.hayCambios = False

    def mostrarMenu(self):
        acciones = {
            "1": self._registrarIncidencia,
            "2": self._listarIncidencias,
            "3": self._buscarIncidencia,
            "4": self._consultarPendientes,
            "5": self._consultarBloqueantes,
            "6": self._resolverIncidencia,
        }

        try:
            while True:
                print("\nGestión de incidencias operativas")
                print("1. Registrar incidencia")
                print("2. Listar incidencias")
                print("3. Buscar por identificador")
                print("4. Consultar incidencias pendientes")
                print("5. Consultar incidencias bloqueantes pendientes")
                print("6. Resolver incidencia")
                print("0. Salir")

                opcion = input("Elige una opción: ").strip()

                if opcion == "0":
                    return

                accion = acciones.get(opcion)

                if accion is None:
                    print("Opción no válida.")
                    continue

                try:
                    accion()
                except (TypeError, ValueError, LookupError) as error:
                    print(error)

        except (EOFError, KeyboardInterrupt):
            print()

    def _registrarIncidencia(self):
        identificador = input("Identificador: ").strip()
        descripcion = input("Descripción: ").strip()
        entrada = input("¿Es bloqueante? (s/n): ").strip().lower()

        if entrada not in ("s", "n"):
            print("Introduce 's' para sí o 'n' para no.")
            return

        bloqueante = entrada == "s"

        incidencia = self._controlador.registrarIncidencia(
            identificador, descripcion, bloqueante
        )

        self.hayCambios = True
        print(f"Incidencia {incidencia.identificador} registrada.")

    def _listarIncidencias(self):
        incidencias = self._controlador.listarIncidencias()

        if not incidencias:
            print("No hay incidencias registradas.")
            return

        for incidencia in incidencias:
            self._mostrarIncidencia(incidencia)

    def _buscarIncidencia(self):
        identificador = input("Identificador: ").strip()
        incidencia = self._controlador.buscarIncidencia(identificador)

        if incidencia is None:
            print("No se encontró ninguna incidencia con ese identificador.")
            return

        self._mostrarIncidencia(incidencia)

    def _consultarPendientes(self):
        incidencias = self._controlador.listarIncidenciasPendientes()

        if not incidencias:
            print("No hay incidencias pendientes.")
            return

        for incidencia in incidencias:
            self._mostrarIncidencia(incidencia)

    def _consultarBloqueantes(self):
        incidencias = self._controlador.listarIncidenciasBloqueantes()

        if not incidencias:
            print("No hay incidencias bloqueantes pendientes.")
            return

        for incidencia in incidencias:
            self._mostrarIncidencia(incidencia)

    def _resolverIncidencia(self):
        identificador = input("Identificador de la incidencia: ").strip()

        incidencia = self._controlador.resolverIncidencia(identificador)

        self.hayCambios = True
        print(f"Incidencia {incidencia.identificador} resuelta.")

    @staticmethod
    def _mostrarIncidencia(incidencia):
        tipo = "Bloqueante" if incidencia.bloqueante else "No bloqueante"
        estado = "Resuelta" if incidencia.resuelta else "Pendiente"

        print(
            f"{incidencia.identificador} | "
            f"{incidencia.descripcion} | "
            f"{tipo} | {estado}"
        )


if __name__ == "__main__":
    controlador = ControladorIncidencias()

    try:
        controlador.cargarIncidencias()
        vista = VistaIncidencias(controlador)
        vista.mostrarMenu()

        if vista.hayCambios:
            controlador.guardarIncidencias()

    except ErrorArchivoIncidencias as error:
        raise SystemExit(str(error)) from error
from controlador.controlador_aeronaves import ControladorAeronaves
from modelo.aeronave import ErrorArchivoAeronaves


class VistaAeronaves:
    def __init__(self, controlador):
        self._controlador = controlador

    def mostrarMenu(self):
        acciones = {
            "1": self._registrarAeronave,
            "2": self._listarAeronaves,
            "3": self._buscarAeronave,
            "4": self._consultarIncidencias,
        }

        try:
            while True:
                print("\nGestión de aeronaves")
                print("1. Registrar aeronave")
                print("2. Listar aeronaves")
                print("3. Buscar por matrícula")
                print("4. Consultar incidencias")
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

    def _registrarAeronave(self):
        matricula = input("Matrícula: ")
        modelo = input("Modelo: ")
        entrada = input("Combustible en litros (opcional): ").strip()
        combustible = None

        if entrada:
            try:
                combustible = float(entrada.replace(",", "."))
            except ValueError:
                print("Introduce una cantidad numérica de combustible en litros.")
                return

        aeronave = self._controlador.registrarAeronave(matricula, modelo, combustible)
        print(f"Aeronave {aeronave.matricula} registrada.")

    def _listarAeronaves(self):
        aeronaves = self._controlador.listarAeronaves()
        if not aeronaves:
            print("No hay aeronaves registradas.")
            return

        for aeronave in aeronaves:
            self._mostrarAeronave(aeronave)

    def _buscarAeronave(self):
        matricula = input("Matrícula: ")
        aeronave = self._controlador.buscarAeronave(matricula)
        if aeronave is None:
            print("No se encontró ninguna aeronave con esa matrícula.")
            return
        self._mostrarAeronave(aeronave)

    def _consultarIncidencias(self):
        matricula = input("Matrícula: ")
        incidencias = self._controlador.obtenerIncidencias(matricula)
        if not incidencias:
            print("La aeronave no tiene incidencias asociadas.")
            return

        for numero, incidencia in enumerate(incidencias, start=1):
            tipo = "Bloqueante" if incidencia.bloqueante else "No bloqueante"
            estado = "resuelta" if incidencia.resuelta else "pendiente"
            codigo = getattr(incidencia, "identificador", numero)
            descripcion = getattr(incidencia, "descripcion", "")
            print(f"{codigo} | {descripcion} | {tipo}, {estado}")

        if self._controlador.tieneIncidenciasBloqueantes(matricula):
            print("Aviso: hay incidencias que impiden asignar la aeronave a una misión.")
        if self._controlador.tieneIncidenciasNoBloqueantesPendientes(matricula):
            print("Aviso: hay incidencias pendientes que no impiden la asignación.")

    @staticmethod
    def _mostrarAeronave(aeronave):
        combustible = "desconocido"
        if aeronave.combustible is not None:
            combustible = f"{aeronave.combustible} l"
        print(f"{aeronave.matricula} | {aeronave.modelo} | Combustible: {combustible}")


if __name__ == "__main__":
    controlador = ControladorAeronaves()
    try:
        controlador.cargarAeronaves()
        cantidadInicial = len(controlador.listarAeronaves())
        VistaAeronaves(controlador).mostrarMenu()
        if len(controlador.listarAeronaves()) != cantidadInicial:
            controlador.guardarAeronaves()
    except ErrorArchivoAeronaves as error:
        raise SystemExit(str(error)) from error

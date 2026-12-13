from pathlib import Path

from controlador.controlador_aeronaves import ControladorAeronaves
from controlador.controlador_incidencias import ControladorIncidencias
from controlador.controlador_misiones import ControladorMisiones
from controlador.controlador_personal import ControladorPersonal

from modelo.aeronave import ErrorArchivoAeronaves
from modelo.incidencia import ErrorArchivoIncidencias
from modelo.repositorio_misiones import RepositorioMisiones

from vista.vista_aeronaves import VistaAeronaves
from vista.vista_incidencias import VistaIncidencias
from vista.vista_misiones import VistaMisiones
from vista.vista_personal import VistaPersonal


def mostrarMenuPrincipal():
    """Muestra las funcionalidades disponibles del sistema."""

    print("\n==========================================")
    print("           SISTEMA SGOVI")
    print("==========================================")
    print("1. Gestión de aeronaves")
    print("2. Gestión de pilotos e instructores")
    print("3. Gestión de misiones")
    print("4. Gestión de incidencias")
    print("0. Salir")
    print("==========================================")


def main():
    """Inicializa los módulos y coordina el menú principal."""

    print("Bienvenido al sistema SGOVI")

    # Rutas de los archivos de almacenamiento
    directorio = Path(__file__).resolve().parent

    rutaAeronaves = directorio / "aeronaves.json"
    rutaIncidencias = directorio / "incidencias.json"
    rutaPersonal = directorio / "personal.json"
    rutaMisiones = directorio / "data" / "misiones.json"

    # Inicialización de los controladores
    controladorIncidencias = ControladorIncidencias()
    controladorAeronaves = ControladorAeronaves()
    controladorPersonal = ControladorPersonal()

    # Carga de los datos almacenados
    try:
        controladorIncidencias.cargarIncidencias(rutaIncidencias)

        controladorAeronaves.cargarAeronaves(
            rutaAeronaves,
            controladorIncidencias.buscarIncidencia
        )

        controladorPersonal.cargarPersonal(rutaPersonal)

    except (ErrorArchivoAeronaves, ErrorArchivoIncidencias,
            OSError, ValueError, KeyError, TypeError) as error:
        print(f"Error al cargar los datos: {error}")
        return

    # Inicialización del módulo de misiones
    rutaMisiones.parent.mkdir(parents=True, exist_ok=True)
    repositorioMisiones = RepositorioMisiones(rutaMisiones)
    controladorMisiones = ControladorMisiones(repositorioMisiones)

    # Inicialización de las vistas de consola
    vistaAeronaves = VistaAeronaves(controladorAeronaves)
    vistaPersonal = VistaPersonal(controladorPersonal)
    vistaIncidencias = VistaIncidencias(controladorIncidencias)

    cantidadInicial = len(controladorAeronaves.listarAeronaves())

    # Funcionamiento del menú principal
    try:
        while True:
            mostrarMenuPrincipal()

            opcion = input("Elige una opción: ").strip()

            if opcion == "1":
                vistaAeronaves.mostrarMenu()

            elif opcion == "2":
                vistaPersonal.mostrarMenu()

            elif opcion == "3":
                vistaMisiones = VistaMisiones(controladorMisiones)
                vistaMisiones.iniciar()

            elif opcion == "4":
                vistaIncidencias.mostrarMenu()

            elif opcion == "0":
                break

            else:
                print("Opción no válida. Inténtalo de nuevo.")

    except (EOFError, KeyboardInterrupt):
        print("\nCerrando el sistema.")

    finally:
        # Guardado de las incidencias
        if vistaIncidencias.hayCambios:
            try:
                controladorIncidencias.guardarIncidencias(
                    rutaIncidencias
                )
            except ErrorArchivoIncidencias as error:
                print(f"Error al guardar incidencias: {error}")

        # Guardado de las aeronaves
        if len(controladorAeronaves.listarAeronaves()) != cantidadInicial:
            try:
                controladorAeronaves.guardarAeronaves(rutaAeronaves)
            except ErrorArchivoAeronaves as error:
                print(f"Error al guardar aeronaves: {error}")

        # Guardado del personal
        if vistaPersonal.hayCambios:
            try:
                controladorPersonal.guardarPersonal(rutaPersonal)
            except (OSError, ValueError, TypeError) as error:
                print(f"Error al guardar personal: {error}")

    print("Gracias por utilizar el sistema SGOVI.")


if __name__ == "__main__":
    main()
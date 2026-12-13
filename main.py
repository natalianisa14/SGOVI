from pathlib import Path

from controlador.controlador_aeronaves import ControladorAeronaves
from controlador.controlador_incidencias import ControladorIncidencias
from controlador.controlador_misiones import ControladorMisiones

from modelo.aeronave import ErrorArchivoAeronaves
from modelo.incidencia import ErrorArchivoIncidencias
from modelo.repositorio_misiones import RepositorioMisiones

from vista.vista_aeronaves import VistaAeronaves
from vista.vista_incidencias import VistaIncidencias
from vista.vista_misiones import VistaMisiones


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
    rutaMisiones = directorio / "data" / "misiones.json"

    # Inicialización de los controladores
    controladorIncidencias = ControladorIncidencias()
    controladorAeronaves = ControladorAeronaves()

    # Carga de incidencias y aeronaves
    try:
        controladorIncidencias.cargarIncidencias(rutaIncidencias)

        controladorAeronaves.cargarAeronaves(
            rutaAeronaves,
            controladorIncidencias.buscarIncidencia
        )

    except (ErrorArchivoAeronaves, ErrorArchivoIncidencias) as error:
        print(f"Error al cargar los datos: {error}")
        return

    # Inicialización del módulo de misiones
    rutaMisiones.parent.mkdir(parents=True, exist_ok=True)
    repositorioMisiones = RepositorioMisiones(rutaMisiones)
    controladorMisiones = ControladorMisiones(repositorioMisiones)

    # Inicialización de las vistas de consola
    vistaAeronaves = VistaAeronaves(controladorAeronaves)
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
                print("Módulo de personal pendiente de integración.")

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
        # Guardado de los cambios realizados
        try:
            if vistaIncidencias.hayCambios:
                controladorIncidencias.guardarIncidencias(
                    rutaIncidencias
                )

            if len(controladorAeronaves.listarAeronaves()) != cantidadInicial:
                controladorAeronaves.guardarAeronaves(rutaAeronaves)

        except (ErrorArchivoAeronaves, ErrorArchivoIncidencias) as error:
            print(f"Error al guardar los datos: {error}")

    print("Gracias por utilizar el sistema SGOVI.")


if __name__ == "__main__":
    main()
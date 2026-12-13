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


def main(directorio=None):
    """Inicializa los módulos y coordina el menú principal."""

    print("Bienvenido al sistema SGOVI")

    # Rutas de los archivos de almacenamiento
    directorio = Path(directorio) if directorio else Path(__file__).resolve().parent

    rutaAeronaves = directorio / "aeronaves.json"
    rutaIncidencias = directorio / "incidencias.json"
    rutaPersonal = directorio / "personal.json"
    rutaMisiones = directorio / "data" / "misiones.json"

    # Inicialización de los controladores
    controladorAeronaves = ControladorAeronaves()
    controladorIncidencias = ControladorIncidencias(controladorAeronaves)
    controladorPersonal = ControladorPersonal()

    # Carga de los datos almacenados
    try:
        controladorIncidencias.cargarIncidencias(rutaIncidencias)

        controladorAeronaves.cargarAeronaves(
            rutaAeronaves,
            controladorIncidencias.buscarIncidencia
        )

        controladorPersonal.cargarPersonal(rutaPersonal)
        repositorioMisiones = RepositorioMisiones(rutaMisiones)

    except (ErrorArchivoAeronaves, ErrorArchivoIncidencias,
            OSError, ValueError, KeyError, TypeError, RuntimeError, AttributeError) as error:
        print(f"Error al cargar los datos: {error}")
        return

    # Inicialización del módulo de misiones
    controladorMisiones = ControladorMisiones(
        repositorioMisiones, controladorPersonal, controladorAeronaves
    )

    # Inicialización de las vistas de consola
    vistaAeronaves = VistaAeronaves(controladorAeronaves)
    vistaPersonal = VistaPersonal(controladorPersonal)
    vistaIncidencias = VistaIncidencias(controladorIncidencias)

    vistaMisiones = VistaMisiones(controladorMisiones)

    def datos_aeronaves():
        # Una asociación cambia el contenido aunque el número siga igual.
        return [a.aDiccionario() for a in controladorAeronaves.listarAeronaves()]

    ultimo_guardado = datos_aeronaves()
    menus = {
        "1": vistaAeronaves.mostrarMenu,
        "2": vistaPersonal.mostrarMenu,
        "3": vistaMisiones.iniciar,
        "4": vistaIncidencias.mostrarMenu,
    }

    while True:
        salir = False
        try:
            mostrarMenuPrincipal()
            opcion = input("Elige una opción: ").strip()
            if opcion == "0":
                salir = True
            elif opcion in menus:
                menus[opcion]()
            else:
                print("Opción no válida. Inténtalo de nuevo.")
        except (EOFError, KeyboardInterrupt):
            print()
            salir = True

        # Guardar antes de que otro módulo utilice los nuevos registros.
        # Una aeronave solo debe referenciar incidencias ya guardadas.
        while True:
            try:
                if vistaIncidencias.hayCambios:
                    controladorIncidencias.guardarIncidencias(rutaIncidencias)
                    vistaIncidencias.hayCambios = False
                actuales = datos_aeronaves()
                if actuales != ultimo_guardado:
                    controladorAeronaves.guardarAeronaves(rutaAeronaves)
                    ultimo_guardado = actuales
                if vistaPersonal.hayCambios:
                    controladorPersonal.guardarPersonal(rutaPersonal)
                    vistaPersonal.hayCambios = False
                break
            except (ErrorArchivoAeronaves, ErrorArchivoIncidencias,
                    OSError, TypeError, ValueError) as error:
                print(f"Hay cambios sin guardar: {error}")
                try:
                    respuesta = input("Enter para reintentar o SALIR para descartarlos: ")
                except (EOFError, KeyboardInterrupt):
                    return
                if respuesta.strip().upper() == "SALIR":
                    return
        if salir:
            break

    print("Gracias por utilizar el sistema SGOVI.")


if __name__ == "__main__":
    main()
from pathlib import Path

from controlador.controlador_misiones import ControladorMisiones
from modelo.repositorio_misiones import RepositorioMisiones
from vista.vista_misiones import VistaMisiones


def main() -> None:
    ruta_datos = Path(__file__).parent / "data" / "misiones.json"
    repositorio = RepositorioMisiones(ruta_datos)
    controlador = ControladorMisiones(repositorio)
    vista = VistaMisiones(controlador)
    vista.iniciar()


if __name__ == "__main__":
    main()

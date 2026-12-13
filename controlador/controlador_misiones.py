from typing import List

from modelo.mision import Mision
from modelo.repositorio_misiones import RepositorioMisiones


class ControladorMisiones:
    def __init__(self, repositorio: RepositorioMisiones) -> None:
        self._repositorio = repositorio

    def listar_misiones(self) -> List[Mision]:
        return self._repositorio.listar()

    def crear_mision(
        self, objetivo: str, fecha: str, hora: str, parametros: str
    ) -> Mision:
        return self._repositorio.crear(objetivo, fecha, hora, parametros)

    def editar_mision(
        self,
        id_mision: int,
        objetivo: str,
        fecha: str,
        hora: str,
        parametros: str,
    ) -> Mision:
        return self._repositorio.actualizar(
            id_mision, objetivo, fecha, hora, parametros
        )

    def eliminar_mision(self, id_mision: int) -> Mision:
        return self._repositorio.eliminar(id_mision)

    def cambiar_estado(self, id_mision: int, nuevo_estado: str) -> Mision:
        return self._repositorio.cambiar_estado(id_mision, nuevo_estado)

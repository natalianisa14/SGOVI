from typing import List

from modelo.mision import Mision
from modelo.repositorio_misiones import RepositorioMisiones


class ControladorMisiones:
    def __init__(self, repositorio: RepositorioMisiones, personal=None, aeronaves=None) -> None:
        self._repositorio = repositorio
        self._personal = personal
        self._aeronaves = aeronaves

    def pilotos(self):
        if self._personal is None:
            return []
        return [p for p in self._personal.listarPersonal() if p.rol == "piloto"]

    def aeronaves(self):
        return self._aeronaves.listarAeronaves() if self._aeronaves else []

    def _validar_recursos(self, piloto_id, matricula):
        if self._personal is None or self._aeronaves is None:
            raise ValueError("Abre el menú principal para asignar recursos.")
        piloto = self._personal.buscarPersonal(piloto_id)
        if piloto is None or piloto.rol != "piloto":
            raise ValueError("El identificador no corresponde a un piloto registrado.")
        aeronave = self._aeronaves.buscarAeronave(matricula)
        if aeronave is None:
            raise ValueError("La aeronave no está registrada.")
        if aeronave.tieneIncidenciasBloqueantes():
            raise ValueError("La aeronave tiene incidencias bloqueantes pendientes.")
        return piloto, aeronave

    def asignar(self, id_mision, piloto_id, matricula):
        self._repositorio.buscar_por_id(id_mision)
        piloto, aeronave = self._validar_recursos(piloto_id, matricula)
        return self._repositorio.asignar(id_mision, piloto.identificador, aeronave.matricula)

    def aviso(self, mision):
        if not mision.matricula or self._aeronaves is None:
            return ""
        try:
            _, aeronave = self._validar_recursos(mision.piloto_id, mision.matricula)
        except ValueError as error:
            return str(error)
        if aeronave.tieneIncidenciasNoBloqueantesPendientes():
            return "La aeronave tiene incidencias no bloqueantes pendientes."
        return ""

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
        if nuevo_estado == "En curso" and self._aeronaves is not None:
            mision = self._repositorio.buscar_por_id(id_mision)
            if not mision.matricula:
                raise ValueError("Asigna piloto y aeronave antes de iniciar la misión.")
            self._validar_recursos(mision.piloto_id, mision.matricula)
        return self._repositorio.cambiar_estado(id_mision, nuevo_estado)

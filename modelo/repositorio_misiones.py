import json
from dataclasses import replace
from tempfile import NamedTemporaryFile
from pathlib import Path
from typing import List, Union

from modelo.mision import Mision, _fecha_hora_actual


class RepositorioMisiones:
    def __init__(self, ruta_archivo: Union[str, Path]) -> None:
        self._ruta_archivo = Path(ruta_archivo)
        self._misiones = self._cargar()

    def listar(self) -> List[Mision]:
        return list(self._misiones)

    def buscar_por_id(self, id_mision: int) -> Mision:
        for mision in self._misiones:
            if mision.id == id_mision:
                return mision
        raise ValueError("No existe una misión con ese identificador.")

    def crear(
        self, objetivo: str, fecha: str, hora: str, parametros: str
    ) -> Mision:
        siguiente_id = max((mision.id for mision in self._misiones), default=0) + 1
        mision = Mision(siguiente_id, objetivo, fecha, hora, parametros)
        nuevas_misiones = self._misiones + [mision]
        self._guardar(nuevas_misiones)
        self._misiones = nuevas_misiones
        return mision

    def actualizar(
        self,
        id_mision: int,
        objetivo: str,
        fecha: str,
        hora: str,
        parametros: str,
    ) -> Mision:
        mision_original = self.buscar_por_id(id_mision)
        mision_actualizada = Mision(
            id_mision,
            objetivo,
            fecha,
            hora,
            parametros,
            mision_original.estado,
            piloto_id=mision_original.piloto_id,
            matricula=mision_original.matricula,
        )
        misiones_actualizadas = [
            mision_actualizada if actual.id == id_mision else actual
            for actual in self._misiones
        ]
        self._guardar(misiones_actualizadas)
        self._misiones = misiones_actualizadas
        return mision_actualizada

    def asignar(self, id_mision, piloto_id, matricula):
        original = self.buscar_por_id(id_mision)
        nueva = replace(original, piloto_id=piloto_id, matricula=matricula,
                        fecha_modificacion=_fecha_hora_actual())
        lista = [nueva if m is original else m for m in self._misiones]
        self._guardar(lista)
        self._misiones = lista
        return nueva

    def eliminar(self, id_mision: int) -> Mision:
        mision_eliminada = self.buscar_por_id(id_mision)
        misiones_actualizadas = [
            actual for actual in self._misiones if actual.id != id_mision
        ]
        self._guardar(misiones_actualizadas)
        self._misiones = misiones_actualizadas
        return mision_eliminada

    def cambiar_estado(self, id_mision: int, nuevo_estado: str) -> Mision:
        mision = self.buscar_por_id(id_mision)
        mision_actualizada = Mision.desde_diccionario(mision.a_diccionario())
        mision_actualizada.cambiar_estado(nuevo_estado)
        misiones_actualizadas = [
            mision_actualizada if actual.id == id_mision else actual
            for actual in self._misiones
        ]
        self._guardar(misiones_actualizadas)
        self._misiones = misiones_actualizadas
        return mision_actualizada

    def _cargar(self) -> List[Mision]:
        if not self._ruta_archivo.exists():
            return []
        try:
            datos = json.loads(self._ruta_archivo.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            raise RuntimeError(
                "El archivo de misiones contiene JSON no válido."
            ) from error
        if not isinstance(datos, list):
            raise RuntimeError("El archivo de misiones debe contener una lista.")
        try:
            misiones = [
                Mision.desde_diccionario(registro) for registro in datos
            ]
        except (AttributeError, ValueError) as error:
            raise RuntimeError(
                "El archivo contiene al menos una misión con datos no válidos."
            ) from error
        if any(
            registro.get("fecha_modificacion") is None
            for registro in datos
        ):
            self._guardar(misiones)
        return misiones

    def _guardar(self, misiones: List[Mision]) -> None:
        self._ruta_archivo.parent.mkdir(parents=True, exist_ok=True)
        datos = [mision.a_diccionario() for mision in misiones]
        temporal = None
        try:
            with NamedTemporaryFile(mode="w", encoding="utf-8", delete=False,
                                    dir=self._ruta_archivo.parent) as archivo:
                temporal = Path(archivo.name)
                json.dump(datos, archivo, ensure_ascii=False, indent=2)
                archivo.write("\n")
            temporal.replace(self._ruta_archivo)
        finally:
            if temporal is not None:
                temporal.unlink(missing_ok=True)

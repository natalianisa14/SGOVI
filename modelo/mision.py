from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any, Dict, Optional


ESTADOS_MISION = ("Planificada", "En curso", "Completada", "Cancelada")


def _fecha_hora_actual() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


@dataclass
class Mision:
    id: int
    objetivo: str
    fecha: str
    hora: str
    parametros: str
    estado: str = "Planificada"
    fecha_modificacion: str = field(default_factory=_fecha_hora_actual)

    # Las misiones antiguas se cargan sin asignación.
    piloto_id: Optional[str] = None
    matricula: Optional[str] = None

    def __post_init__(self) -> None:
        if self.piloto_id is not None or self.matricula is not None:
            if not all(isinstance(d, str) and d.strip() for d in (self.piloto_id, self.matricula)):
                raise ValueError("La asignación requiere piloto y matrícula.")
        self.objetivo = self.objetivo.strip()
        self.parametros = self.parametros.strip()
        if not self.objetivo:
            raise ValueError("El objetivo de la misión no puede estar vacío.")
        if not self.parametros:
            raise ValueError("Los parámetros de la misión no pueden estar vacíos.")
        try:
            fecha_validada = date.fromisoformat(self.fecha)
        except ValueError as error:
            raise ValueError("La fecha debe tener el formato AAAA-MM-DD.") from error
        if fecha_validada.isoformat() != self.fecha:
            raise ValueError("La fecha debe tener el formato AAAA-MM-DD.")
        try:
            hora_validada = datetime.strptime(self.hora, "%H:%M")
        except ValueError as error:
            raise ValueError("La hora debe tener el formato HH:MM (24 horas).") from error
        if hora_validada.strftime("%H:%M") != self.hora:
            raise ValueError("La hora debe tener el formato HH:MM (24 horas).")
        if self.estado not in ESTADOS_MISION:
            raise ValueError("El estado indicado no es válido.")
        try:
            datetime.fromisoformat(self.fecha_modificacion)
        except (TypeError, ValueError) as error:
            raise ValueError(
                "La fecha de modificación debe ser una fecha y hora ISO válida."
            ) from error

    def cambiar_estado(self, nuevo_estado: str) -> None:
        if nuevo_estado not in ESTADOS_MISION:
            raise ValueError("El estado indicado no es válido.")
        if self.estado != nuevo_estado:
            self.estado = nuevo_estado
            self.fecha_modificacion = _fecha_hora_actual()

    def a_diccionario(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "piloto_id": self.piloto_id,
            "matricula": self.matricula,
            "objetivo": self.objetivo,
            "fecha": self.fecha,
            "hora": self.hora,
            "parametros": self.parametros,
            "estado": self.estado,
            "fecha_modificacion": self.fecha_modificacion,
        }

    @classmethod
    def desde_diccionario(cls, datos: Dict[str, Any]) -> "Mision":
        try:
            argumentos: Dict[str, Any] = {
                "id": int(datos["id"]),
                "piloto_id": datos.get("piloto_id"),
                "matricula": datos.get("matricula"),
                "objetivo": str(datos["objetivo"]),
                "fecha": str(datos["fecha"]),
                "hora": str(datos["hora"]),
                "parametros": str(datos["parametros"]),
                "estado": str(datos["estado"]),
            }
            if datos.get("fecha_modificacion") is not None:
                argumentos["fecha_modificacion"] = str(datos["fecha_modificacion"])
            return cls(**argumentos)
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError("El registro de una misión no tiene datos válidos.") from error

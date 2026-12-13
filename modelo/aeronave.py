import json
from contextlib import suppress
from math import isfinite
from pathlib import Path
from tempfile import NamedTemporaryFile


class ErrorArchivoAeronaves(Exception):
    """Indica que el archivo de aeronaves no se pudo cargar o guardar."""


class Aeronave:
    def __init__(self, matricula, modelo, combustible=None):
        self._matricula = self.normalizarMatricula(matricula)
        if not isinstance(modelo, str):
            raise TypeError("El modelo debe ser una cadena de texto.")
        modelo = modelo.strip()
        if not modelo or not modelo.isprintable():
            raise ValueError("El modelo debe contener texto válido.")
        self.modelo = modelo
        self._incidencias = []
        self.combustible = combustible

    @staticmethod
    def normalizarMatricula(matricula):
        """Aplica el mismo criterio al registrar y al buscar aeronaves."""
        if not isinstance(matricula, str):
            raise TypeError("La matrícula debe ser una cadena de texto.")
        matricula = matricula.strip().upper()
        if not matricula.isprintable() or not any(
            caracter.isalnum() for caracter in matricula
        ):
            raise ValueError("La matrícula debe contener alguna letra o número.")
        return matricula

    @property
    def matricula(self):
        return self._matricula

    @property
    def combustible(self):
        """Cantidad de combustible en litros o None si se desconoce."""
        return self._combustible

    @combustible.setter
    def combustible(self, litros):
        if litros is not None:
            if isinstance(litros, bool) or not isinstance(litros, (int, float)):
                raise TypeError("El combustible debe expresarse en litros.")
            if litros < 0 or (isinstance(litros, float) and not isfinite(litros)):
                raise ValueError("La cantidad de combustible debe ser finita y no negativa.")
        self._combustible = litros

    @property
    def incidencias(self):
        return self.obtenerIncidencias()

    def agregarIncidencia(self, incidencia):
        if not isinstance(getattr(incidencia, "bloqueante", None), bool):
            raise TypeError("El atributo bloqueante de la incidencia debe ser booleano.")
        if not isinstance(getattr(incidencia, "resuelta", None), bool):
            raise TypeError("El atributo resuelta de la incidencia debe ser booleano.")
        self._incidencias.append(incidencia)

    def obtenerIncidencias(self):
        return self._incidencias.copy()

    def tieneIncidenciasBloqueantes(self):
        return any(
            incidencia.bloqueante and not incidencia.resuelta
            for incidencia in self._incidencias
        )

    def tieneIncidenciasNoBloqueantesPendientes(self):
        return any(
            not incidencia.bloqueante and not incidencia.resuelta
            for incidencia in self._incidencias
        )

    def aDiccionario(self):
        identificadores = [
            self._validarIdentificador(getattr(incidencia, "identificador", None))
            for incidencia in self._incidencias
        ]
        return {
            "matricula": self.matricula,
            "modelo": self.modelo,
            "combustible": self.combustible,
            "incidencias": identificadores,
        }

    @classmethod
    def desdeDiccionario(cls, datos, buscarIncidencia):
        if not isinstance(datos, dict):
            raise ValueError("Se esperaba un objeto con los datos de la aeronave.")

        aeronave = cls(datos["matricula"], datos["modelo"], datos.get("combustible"))
        identificadores = datos.get("incidencias", [])
        if not isinstance(identificadores, list):
            raise ValueError("Las incidencias deben ser una lista de identificadores.")

        for identificador in identificadores:
            identificador = cls._validarIdentificador(identificador)
            if buscarIncidencia is None:
                raise ValueError("Hace falta un buscador para recuperar las incidencias.")
            try:
                incidencia = buscarIncidencia(identificador)
            except Exception as error:
                raise ValueError(f"No se pudo recuperar la incidencia {identificador!r}.") from error

            if incidencia is None:
                raise ValueError(f"No existe la incidencia {identificador!r}.")
            identificadorEncontrado = cls._validarIdentificador(
                getattr(incidencia, "identificador", None)
            )
            if identificadorEncontrado != identificador:
                raise ValueError(f"El buscador devolvió otra incidencia para {identificador!r}.")
            aeronave.agregarIncidencia(incidencia)

        return aeronave

    @staticmethod
    def _validarIdentificador(identificador):
        if isinstance(identificador, str) and identificador.strip():
            return identificador
        if type(identificador) is int:
            return identificador
        raise ValueError("Cada incidencia debe tener un identificador de texto o entero.")


def leerAeronaves(ruta, buscarIncidencia):
    try:
        with Path(ruta).open(encoding="utf-8") as archivo:
            datos = json.load(archivo)
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as error:
        raise ErrorArchivoAeronaves(f"No se pudo leer {ruta}: {error}") from error

    if not isinstance(datos, list):
        raise ErrorArchivoAeronaves(f"{ruta} debe contener una lista de aeronaves.")

    aeronaves = []
    for numero, datosAeronave in enumerate(datos, start=1):
        try:
            aeronaves.append(Aeronave.desdeDiccionario(datosAeronave, buscarIncidencia))
        except (KeyError, TypeError, ValueError) as error:
            raise ErrorArchivoAeronaves(
                f"No se pudo cargar la aeronave {numero} de {ruta}: {error}"
            ) from error
    return aeronaves


def guardarAeronaves(ruta, aeronaves):
    ruta = Path(ruta)
    temporal = None
    try:
        datos = [aeronave.aDiccionario() for aeronave in aeronaves]
        # El JSON anterior se sustituye después de completar la escritura.
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=ruta.parent, delete=False
        ) as archivo:
            temporal = Path(archivo.name)
            json.dump(datos, archivo, ensure_ascii=False, indent=2, allow_nan=False)
            archivo.write("\n")
        temporal.replace(ruta)
    except (OSError, TypeError, ValueError) as error:
        raise ErrorArchivoAeronaves(f"No se pudo guardar {ruta}: {error}") from error
    finally:
        if temporal is not None:
            with suppress(OSError):
                temporal.unlink(missing_ok=True)

import json
from contextlib import suppress
from pathlib import Path
from tempfile import NamedTemporaryFile


class ErrorArchivoIncidencias(Exception):
    """Indica que el archivo de incidencias no se pudo cargar o guardar."""


class Incidencia:
    def __init__(self, identificador, descripcion, bloqueante, resuelta=False):
        self._identificador = self.validarIdentificador(identificador)

        if not isinstance(descripcion, str):
            raise TypeError("La descripción debe ser una cadena de texto.")

        descripcion = descripcion.strip()
        if not descripcion or not descripcion.isprintable():
            raise ValueError("La descripción debe contener texto válido.")

        self.descripcion = descripcion
        self.bloqueante = bloqueante
        self.resuelta = resuelta

    @staticmethod
    def validarIdentificador(identificador):
        """Comprueba que el identificador sea válido."""
        if isinstance(identificador, str) and identificador.strip():
            return identificador
        if type(identificador) is int:
            return identificador
        raise ValueError("El identificador debe ser texto o un número entero.")

    @property
    def identificador(self):
        return self._identificador

    @property
    def bloqueante(self):
        return self._bloqueante

    @bloqueante.setter
    def bloqueante(self, valor):
        if not isinstance(valor, bool):
            raise TypeError("El atributo bloqueante debe ser booleano.")
        self._bloqueante = valor

    @property
    def resuelta(self):
        return self._resuelta

    @resuelta.setter
    def resuelta(self, valor):
        if not isinstance(valor, bool):
            raise TypeError("El atributo resuelta debe ser booleano.")
        self._resuelta = valor

    def resolver(self):
        """Marca la incidencia como resuelta."""
        self.resuelta = True

    def aDiccionario(self):
        """Convierte la incidencia en un diccionario para guardarla."""
        return {
            "identificador": self.identificador,
            "descripcion": self.descripcion,
            "bloqueante": self.bloqueante,
            "resuelta": self.resuelta,
        }

    @classmethod
    def desdeDiccionario(cls, datos):
        """Recupera una incidencia a partir de un diccionario."""
        if not isinstance(datos, dict):
            raise ValueError("Se esperaba un objeto con los datos de la incidencia.")

        return cls(
            datos["identificador"],
            datos["descripcion"],
            datos["bloqueante"],
            datos.get("resuelta", False),
        )


def leerIncidencias(ruta):
    """Carga las incidencias almacenadas en un archivo JSON."""
    try:
        with Path(ruta).open(encoding="utf-8") as archivo:
            datos = json.load(archivo)
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as error:
        raise ErrorArchivoIncidencias(
            f"No se pudo leer {ruta}: {error}"
        ) from error

    if not isinstance(datos, list):
        raise ErrorArchivoIncidencias(
            f"{ruta} debe contener una lista de incidencias."
        )

    incidencias = []
    for numero, datosIncidencia in enumerate(datos, start=1):
        try:
            incidencias.append(Incidencia.desdeDiccionario(datosIncidencia))
        except (KeyError, TypeError, ValueError) as error:
            raise ErrorArchivoIncidencias(
                f"No se pudo cargar la incidencia {numero} de {ruta}: {error}"
            ) from error

    return incidencias


def guardarIncidencias(ruta, incidencias):
    """Guarda las incidencias en un archivo JSON."""
    ruta = Path(ruta)
    temporal = None

    try:
        datos = [incidencia.aDiccionario() for incidencia in incidencias]

        # Se sustituye el archivo anterior al completar la escritura.
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=ruta.parent, delete=False
        ) as archivo:
            temporal = Path(archivo.name)
            json.dump(datos, archivo, ensure_ascii=False, indent=2, allow_nan=False)
            archivo.write("\n")

        temporal.replace(ruta)

    except (OSError, TypeError, ValueError) as error:
        raise ErrorArchivoIncidencias(
            f"No se pudo guardar {ruta}: {error}"
        ) from error

    finally:
        if temporal is not None:
            with suppress(OSError):
                temporal.unlink(missing_ok=True)
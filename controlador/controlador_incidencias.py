from modelo.incidencia import (
    Incidencia,
    ErrorArchivoIncidencias,
    guardarIncidencias,
    leerIncidencias,
)


class ControladorIncidencias:
    def __init__(self, aeronaves=None):
        self.aeronaves = aeronaves
        self._incidencias = {}

    def registrarIncidencia(self, identificador, descripcion, bloqueante):
        """Registra una incidencia si su identificador es único."""
        incidencia = Incidencia(identificador, descripcion, bloqueante)
        self._incorporarIncidencia(self._incidencias, incidencia)
        return incidencia

    def asociarAeronave(self, identificador, matricula):
        incidencia = self._obtenerIncidenciaRegistrada(identificador)
        if incidencia in self.aeronaves.obtenerIncidencias(matricula):
            raise ValueError("La incidencia ya está asociada a esa aeronave.")
        self.aeronaves.asociarIncidencia(matricula, incidencia)

    def listarIncidencias(self):
        """Devuelve todas las incidencias registradas."""
        return list(self._incidencias.values())

    def buscarIncidencia(self, identificador):
        """Devuelve None si la incidencia no está registrada."""
        identificador = Incidencia.validarIdentificador(identificador)
        return self._incidencias.get(identificador)

    def resolverIncidencia(self, identificador):
        """Marca una incidencia registrada como resuelta."""
        incidencia = self._obtenerIncidenciaRegistrada(identificador)

        if incidencia.resuelta:
            raise ValueError("La incidencia ya está resuelta.")

        incidencia.resolver()
        return incidencia

    def listarIncidenciasPendientes(self):
        """Devuelve las incidencias que todavía no se han resuelto."""
        return [
            incidencia
            for incidencia in self._incidencias.values()
            if not incidencia.resuelta
        ]

    def listarIncidenciasBloqueantes(self):
        """Devuelve las incidencias bloqueantes pendientes."""
        return [
            incidencia
            for incidencia in self._incidencias.values()
            if incidencia.bloqueante and not incidencia.resuelta
        ]

    def _obtenerIncidenciaRegistrada(self, identificador):
        incidencia = self.buscarIncidencia(identificador)

        if incidencia is None:
            raise LookupError(
                f"No existe ninguna incidencia con identificador {identificador}."
            )

        return incidencia

    def cargarIncidencias(self, ruta="incidencias.json"):
        """Sustituye el registro cuando toda la carga se completa."""
        incidencias = {}

        for incidencia in leerIncidencias(ruta):
            try:
                self._incorporarIncidencia(incidencias, incidencia)
            except ValueError as error:
                raise ErrorArchivoIncidencias(
                    f"No se pudo cargar {ruta}: {error}"
                ) from error

        self._incidencias = incidencias

    def guardarIncidencias(self, ruta="incidencias.json"):
        """Guarda las incidencias registradas en el archivo JSON."""
        guardarIncidencias(ruta, self._incidencias.values())

    @staticmethod
    def _incorporarIncidencia(incidencias, incidencia):
        if incidencia.identificador in incidencias:
            raise ValueError(
                f"Ya existe una incidencia con identificador "
                f"{incidencia.identificador}."
            )

        incidencias[incidencia.identificador] = incidencia
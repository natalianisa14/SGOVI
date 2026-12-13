from modelo.aeronave import Aeronave, ErrorArchivoAeronaves, guardarAeronaves, leerAeronaves


class ControladorAeronaves:
    def __init__(self):
        self._aeronaves = {}

    def registrarAeronave(self, matricula, modelo, combustible=None):
        """Registra y devuelve la aeronave si la matrícula es única."""
        aeronave = Aeronave(matricula, modelo, combustible)
        self._incorporarAeronave(self._aeronaves, aeronave)
        return aeronave

    def listarAeronaves(self):
        return list(self._aeronaves.values())

    def buscarAeronave(self, matricula):
        """Devuelve None si la matrícula es válida pero no está registrada."""
        matricula = Aeronave.normalizarMatricula(matricula)
        return self._aeronaves.get(matricula)

    def asociarIncidencia(self, matricula, incidencia):
        self._obtenerAeronaveRegistrada(matricula).agregarIncidencia(incidencia)

    def obtenerIncidencias(self, matricula):
        return self._obtenerAeronaveRegistrada(matricula).obtenerIncidencias()

    def tieneIncidenciasBloqueantes(self, matricula):
        return self._obtenerAeronaveRegistrada(matricula).tieneIncidenciasBloqueantes()

    def tieneIncidenciasNoBloqueantesPendientes(self, matricula):
        aeronave = self._obtenerAeronaveRegistrada(matricula)
        return aeronave.tieneIncidenciasNoBloqueantesPendientes()

    def _obtenerAeronaveRegistrada(self, matricula):
        aeronave = self.buscarAeronave(matricula)
        if aeronave is None:
            raise LookupError(f"No hay ninguna aeronave registrada con matrícula {matricula.strip()}.")
        return aeronave

    def cargarAeronaves(self, ruta="aeronaves.json", buscarIncidencia=None):
        """Sustituye el registro cuando toda la carga se completa."""
        aeronaves = {}
        for aeronave in leerAeronaves(ruta, buscarIncidencia):
            try:
                self._incorporarAeronave(aeronaves, aeronave)
            except ValueError as error:
                raise ErrorArchivoAeronaves(f"No se pudo cargar {ruta}: {error}") from error
        self._aeronaves = aeronaves

    def guardarAeronaves(self, ruta="aeronaves.json"):
        guardarAeronaves(ruta, self._aeronaves.values())

    @staticmethod
    def _incorporarAeronave(aeronaves, aeronave):
        if aeronave.matricula in aeronaves:
            raise ValueError(f"Ya existe una aeronave con matrícula {aeronave.matricula}.")
        aeronaves[aeronave.matricula] = aeronave

import json
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from controlador.controlador_incidencias import ControladorIncidencias
from controlador.controlador_aeronaves import ControladorAeronaves
from modelo.incidencia import Incidencia, ErrorArchivoIncidencias
from vista.vista_incidencias import VistaIncidencias


class PruebasIncidencia(unittest.TestCase):

    def test_creacion_incidencia(self):
        incidencia = Incidencia("I-1", "Documentación pendiente", True)

        self.assertEqual(incidencia.identificador, "I-1")
        self.assertEqual(incidencia.descripcion, "Documentación pendiente")
        self.assertTrue(incidencia.bloqueante)
        self.assertFalse(incidencia.resuelta)

    def test_identificador_invalido(self):
        for identificador in ("", "   ", None, True, 2.5):
            with self.subTest(identificador=identificador):
                with self.assertRaises(ValueError):
                    Incidencia(identificador, "Ejemplo", True)

    def test_descripcion_invalida(self):
        with self.assertRaises(ValueError):
            Incidencia("I-1", "   ", True)

        with self.assertRaises(TypeError):
            Incidencia("I-1", 123, True)

    def test_validacion_booleanos(self):
        with self.assertRaises(TypeError):
            Incidencia("I-1", "Ejemplo", "sí")

        with self.assertRaises(TypeError):
            Incidencia("I-1", "Ejemplo", True, "no")

    def test_resolver_incidencia(self):
        incidencia = Incidencia("I-1", "Ejemplo", True)
        incidencia.resolver()

        self.assertTrue(incidencia.resuelta)

    def test_conversion_diccionario(self):
        incidencia = Incidencia("I-1", "Ejemplo", True)
        datos = incidencia.aDiccionario()

        recuperada = Incidencia.desdeDiccionario(datos)

        self.assertEqual(recuperada.aDiccionario(), datos)


class PruebasControladorIncidencias(unittest.TestCase):

    def setUp(self):
        self.controlador = ControladorIncidencias()

    def test_registrar_y_buscar_incidencia(self):
        incidencia = self.controlador.registrarIncidencia(
            "I-1", "Documentación pendiente", True
        )

        self.assertIs(
            self.controlador.buscarIncidencia("I-1"), incidencia
        )
        self.assertIsNone(self.controlador.buscarIncidencia("I-2"))

    def test_rechazar_identificadores_duplicados(self):
        self.controlador.registrarIncidencia("I-1", "Ejemplo", True)

        with self.assertRaisesRegex(ValueError, "Ya existe"):
            self.controlador.registrarIncidencia(
                "I-1", "Otra incidencia", False
            )

        self.assertEqual(len(self.controlador.listarIncidencias()), 1)

    def test_listar_incidencias(self):
        primera = self.controlador.registrarIncidencia(
            "I-1", "Primera incidencia", True
        )
        segunda = self.controlador.registrarIncidencia(
            "I-2", "Segunda incidencia", False
        )

        self.assertEqual(
            self.controlador.listarIncidencias(), [primera, segunda]
        )

    def test_filtrar_incidencias_pendientes(self):
        self.controlador.registrarIncidencia("I-1", "Ejemplo", True)
        segunda = self.controlador.registrarIncidencia(
            "I-2", "Aviso", False
        )

        self.controlador.resolverIncidencia("I-1")

        self.assertEqual(
            self.controlador.listarIncidenciasPendientes(), [segunda]
        )

    def test_filtrar_incidencias_bloqueantes(self):
        primera = self.controlador.registrarIncidencia(
            "I-1", "Ejemplo", True
        )
        self.controlador.registrarIncidencia("I-2", "Aviso", False)

        self.assertEqual(
            self.controlador.listarIncidenciasBloqueantes(), [primera]
        )

        self.controlador.resolverIncidencia("I-1")

        self.assertEqual(
            self.controlador.listarIncidenciasBloqueantes(), []
        )

    def test_resolver_incidencia_inexistente(self):
        with self.assertRaises(LookupError):
            self.controlador.resolverIncidencia("I-99")

    def test_resolver_incidencia_ya_resuelta(self):
        self.controlador.registrarIncidencia("I-1", "Ejemplo", True)
        self.controlador.resolverIncidencia("I-1")

        with self.assertRaisesRegex(ValueError, "ya está resuelta"):
            self.controlador.resolverIncidencia("I-1")


class PruebasPersistenciaIncidencias(unittest.TestCase):

    def setUp(self):
        directorio = TemporaryDirectory()
        self.addCleanup(directorio.cleanup)

        self.ruta = Path(directorio.name) / "incidencias.json"
        self.controlador = ControladorIncidencias()

    def test_guardar_y_recuperar_incidencias(self):
        self.controlador.registrarIncidencia(
            "I-1", "Documentación pendiente", True
        )
        self.controlador.registrarIncidencia(
            "I-2", "Aviso informativo", False
        )

        self.controlador.resolverIncidencia("I-1")
        self.controlador.guardarIncidencias(self.ruta)

        datos = json.loads(self.ruta.read_text(encoding="utf-8"))

        self.assertEqual(len(datos), 2)
        self.assertEqual(datos[0]["identificador"], "I-1")
        self.assertTrue(datos[0]["resuelta"])

        recuperado = ControladorIncidencias()
        recuperado.cargarIncidencias(self.ruta)

        self.assertEqual(len(recuperado.listarIncidencias()), 2)
        self.assertTrue(recuperado.buscarIncidencia("I-1").resuelta)
        self.assertFalse(recuperado.buscarIncidencia("I-2").resuelta)

    def test_iniciar_sin_archivo(self):
        self.controlador.cargarIncidencias(self.ruta)

        self.assertEqual(self.controlador.listarIncidencias(), [])
        self.assertFalse(self.ruta.exists())

    def test_archivo_json_invalido(self):
        self.ruta.write_text("{", encoding="utf-8")

        with self.assertRaises(ErrorArchivoIncidencias):
            self.controlador.cargarIncidencias(self.ruta)

    def test_conservar_registro_ante_duplicados(self):
        original = self.controlador.registrarIncidencia(
            "I-1", "Ejemplo", True
        )

        datos = [original.aDiccionario(), original.aDiccionario()]

        self.ruta.write_text(json.dumps(datos), encoding="utf-8")

        with self.assertRaises(ErrorArchivoIncidencias):
            self.controlador.cargarIncidencias(self.ruta)

        self.assertEqual(
            self.controlador.listarIncidencias(), [original]
        )

    def test_conservar_archivo_si_falla_guardado(self):
        self.controlador.registrarIncidencia("I-1", "Ejemplo", True)
        self.controlador.guardarIncidencias(self.ruta)

        contenidoAnterior = self.ruta.read_bytes()

        self.controlador.registrarIncidencia("I-2", "Aviso", False)

        with patch.object(
            Path, "replace", side_effect=PermissionError("Acceso denegado")
        ):
            with self.assertRaises(ErrorArchivoIncidencias):
                self.controlador.guardarIncidencias(self.ruta)

        self.assertEqual(self.ruta.read_bytes(), contenidoAnterior)
        self.assertEqual(list(self.ruta.parent.iterdir()), [self.ruta])


class PruebasVistaIncidencias(unittest.TestCase):

    def test_menu_registrar_consultar_y_resolver(self):
        controlador = ControladorIncidencias()

        entradas = [
            "1", "I-1", "Documentación pendiente", "s",
            "2",
            "3", "I-1",
            "4",
            "5",
            "6", "I-1",
            "5",
            "0",
        ]

        salida = StringIO()

        with patch("builtins.input", side_effect=entradas):
            with redirect_stdout(salida):
                VistaIncidencias(controlador).mostrarMenu()

        mensajes = salida.getvalue()

        self.assertIn("Incidencia I-1 registrada.", mensajes)
        self.assertIn("Documentación pendiente", mensajes)
        self.assertIn("Incidencia I-1 resuelta.", mensajes)
        self.assertIn("No hay incidencias bloqueantes pendientes.", mensajes)
        self.assertTrue(controlador.buscarIncidencia("I-1").resuelta)

    def test_opcion_no_valida(self):
        controlador = ControladorIncidencias()
        salida = StringIO()

        with patch("builtins.input", side_effect=["9", "0"]):
            with redirect_stdout(salida):
                VistaIncidencias(controlador).mostrarMenu()

        self.assertIn("Opción no válida.", salida.getvalue())


class PruebasIntegracionAeronaves(unittest.TestCase):

    def test_asociar_y_resolver_incidencia(self):
        aeronaves = ControladorAeronaves()
        incidencias = ControladorIncidencias()

        aeronaves.registrarAeronave("EC-001", "Escuela")

        incidencia = incidencias.registrarIncidencia(
            "I-1", "Documentación pendiente", True
        )

        aeronaves.asociarIncidencia("EC-001", incidencia)

        self.assertTrue(
            aeronaves.tieneIncidenciasBloqueantes("EC-001")
        )

        incidencias.resolverIncidencia("I-1")

        self.assertFalse(
            aeronaves.tieneIncidenciasBloqueantes("EC-001")
        )

    def test_recuperar_asociaciones_desde_json(self):
        with TemporaryDirectory() as directorio:
            rutaAeronaves = Path(directorio) / "aeronaves.json"
            rutaIncidencias = Path(directorio) / "incidencias.json"

            aeronaves = ControladorAeronaves()
            incidencias = ControladorIncidencias()

            aeronaves.registrarAeronave("EC-001", "Escuela")

            incidencia = incidencias.registrarIncidencia(
                "I-1", "Documentación pendiente", True
            )

            aeronaves.asociarIncidencia("EC-001", incidencia)

            incidencias.guardarIncidencias(rutaIncidencias)
            aeronaves.guardarAeronaves(rutaAeronaves)

            nuevasIncidencias = ControladorIncidencias()
            nuevasAeronaves = ControladorAeronaves()

            nuevasIncidencias.cargarIncidencias(rutaIncidencias)

            nuevasAeronaves.cargarAeronaves(
                rutaAeronaves, nuevasIncidencias.buscarIncidencia
            )

            self.assertIs(
                nuevasAeronaves.obtenerIncidencias("EC-001")[0],
                nuevasIncidencias.buscarIncidencia("I-1"),
            )

            nuevasIncidencias.resolverIncidencia("I-1")

            self.assertFalse(
                nuevasAeronaves.tieneIncidenciasBloqueantes("EC-001")
            )


if __name__ == "__main__":
    unittest.main()
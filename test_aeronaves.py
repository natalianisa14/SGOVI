import json
import unittest
from contextlib import redirect_stdout
from io import StringIO
from os import chdir
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from controlador.controlador_aeronaves import ControladorAeronaves
from modelo.aeronave import Aeronave, ErrorArchivoAeronaves
from vista.vista_aeronaves import VistaAeronaves


class PruebasAeronave(unittest.TestCase):
    def test_normaliza_y_valida_los_datos(self):
        aeronave = Aeronave(" e.26-01 ", " Modelo de instrucción ")
        self.assertEqual(aeronave.matricula, "E.26-01")
        self.assertEqual(aeronave.modelo, "Modelo de instrucción")
        self.assertIsNone(aeronave.combustible)

        aeronave.combustible = 0
        self.assertEqual(aeronave.combustible, 0)
        for cantidad in (-1, float("inf"), float("nan")):
            with self.subTest(cantidad=cantidad):
                with self.assertRaises(ValueError):
                    aeronave.combustible = cantidad
        for cantidad in (True, "20"):
            with self.subTest(cantidad=cantidad):
                with self.assertRaises(TypeError):
                    aeronave.combustible = cantidad
        self.assertEqual(aeronave.combustible, 0)

        for matricula, modelo in (("  ", "Modelo"), ("EC-001", "")):
            with self.subTest(matricula=matricula, modelo=modelo):
                with self.assertRaises(ValueError):
                    Aeronave(matricula, modelo)

    def test_el_bloqueo_cambia_al_resolver_la_incidencia(self):
        aeronave = Aeronave("EC-001", "Modelo")
        bloqueante = SimpleNamespace(bloqueante=True, resuelta=False)
        aviso = SimpleNamespace(bloqueante=False, resuelta=False)
        aeronave.agregarIncidencia(aviso)
        self.assertFalse(aeronave.tieneIncidenciasBloqueantes())
        aeronave.agregarIncidencia(bloqueante)
        self.assertTrue(aeronave.tieneIncidenciasBloqueantes())

        aeronave.obtenerIncidencias().clear()
        self.assertEqual(aeronave.obtenerIncidencias(), [aviso, bloqueante])
        bloqueante.resuelta = True
        self.assertFalse(aeronave.tieneIncidenciasBloqueantes())

        with self.assertRaises(TypeError):
            aeronave.agregarIncidencia(SimpleNamespace(bloqueante="sí", resuelta=False))


class PruebasControlador(unittest.TestCase):
    def test_registra_busca_y_rechaza_matriculas_duplicadas(self):
        controlador = ControladorAeronaves()
        aeronave = controlador.registrarAeronave("ec-001", "Modelo", 12.5)
        with self.assertRaisesRegex(ValueError, "Ya existe"):
            controlador.registrarAeronave(" EC-001 ", "Otro modelo")
        self.assertIs(controlador.buscarAeronave(" Ec-001 "), aeronave)
        self.assertIsNone(controlador.buscarAeronave("EC-002"))
        self.assertEqual(controlador.listarAeronaves(), [aeronave])
        with self.assertRaises(LookupError):
            controlador.obtenerIncidencias("EC-002")


class PruebasPersistencia(unittest.TestCase):
    def setUp(self):
        directorio = TemporaryDirectory()
        self.addCleanup(directorio.cleanup)
        self.ruta = Path(directorio.name) / "aeronaves.json"
        self.controlador = ControladorAeronaves()
        self.aeronave = self.controlador.registrarAeronave("EC-001", "Águila", 12.5)
        self.incidencia = SimpleNamespace(
            identificador="I-1", descripcion="Ejemplo", bloqueante=True, resuelta=False
        )
        self.controlador.asociarIncidencia("ec-001", self.incidencia)

    def test_guarda_identificadores_y_recupera_el_objeto_original(self):
        self.controlador.registrarAeronave("EC-002", "Escuela")
        self.controlador.guardarAeronaves(self.ruta)
        datos = json.loads(self.ruta.read_text(encoding="utf-8"))
        self.assertEqual(
            datos[0],
            {
                "matricula": "EC-001",
                "modelo": "Águila",
                "combustible": 12.5,
                "incidencias": ["I-1"],
            },
        )
        self.assertIsNone(datos[1]["combustible"])
        self.assertEqual(datos[1]["incidencias"], [])

        recuperado = ControladorAeronaves()
        incidencias = {"I-1": self.incidencia}
        recuperado.cargarAeronaves(self.ruta, incidencias.get)
        aeronave = recuperado.buscarAeronave("EC-001")
        self.assertEqual((aeronave.modelo, aeronave.combustible), ("Águila", 12.5))
        self.assertIs(recuperado.obtenerIncidencias("EC-001")[0], self.incidencia)
        self.assertTrue(recuperado.tieneIncidenciasBloqueantes("EC-001"))
        self.incidencia.resuelta = True
        self.assertFalse(recuperado.tieneIncidenciasBloqueantes("EC-001"))

    def test_permite_iniciar_sin_archivo(self):
        controlador = ControladorAeronaves()
        controlador.cargarAeronaves(self.ruta)
        self.assertEqual(controlador.listarAeronaves(), [])
        self.assertFalse(self.ruta.exists())

    def test_conserva_el_registro_ante_json_invalido_o_duplicados(self):
        archivos = (
            ("{", "No se pudo leer"),
            ('{"matricula": "EC-002"}', "lista de aeronaves"),
            (
                '[{"matricula": "EC-002", "modelo": "A"}, '
                '{"matricula": " ec-002 ", "modelo": "B"}]',
                "Ya existe",
            ),
        )
        for contenido, mensaje in archivos:
            with self.subTest(contenido=contenido):
                self.ruta.write_text(contenido, encoding="utf-8")
                with self.assertRaisesRegex(ErrorArchivoAeronaves, mensaje):
                    self.controlador.cargarAeronaves(self.ruta)
                self.assertEqual(self.controlador.listarAeronaves(), [self.aeronave])

    def test_conserva_el_registro_si_no_recupera_una_incidencia(self):
        self.controlador.guardarAeronaves(self.ruta)
        casos = (
            (None, "Hace falta un buscador"),
            ({}.get, "No existe la incidencia"),
            ({"I-1": SimpleNamespace(identificador="I-2")}.get, "devolvió otra incidencia"),
        )
        for buscador, mensaje in casos:
            with self.subTest(mensaje=mensaje):
                with self.assertRaisesRegex(ErrorArchivoAeronaves, mensaje):
                    self.controlador.cargarAeronaves(self.ruta, buscador)
                self.assertEqual(self.controlador.listarAeronaves(), [self.aeronave])

    def test_informa_de_error_del_buscador(self):
        self.controlador.guardarAeronaves(self.ruta)

        def buscarIncidencia(identificador):
            raise OSError("Almacén de incidencias inaccesible")

        with self.assertRaisesRegex(ErrorArchivoAeronaves, "No se pudo recuperar"):
            self.controlador.cargarAeronaves(self.ruta, buscarIncidencia)
        self.assertEqual(self.controlador.listarAeronaves(), [self.aeronave])

    def test_conserva_el_archivo_si_falla_el_guardado(self):
        self.controlador.guardarAeronaves(self.ruta)
        contenidoAnterior = self.ruta.read_bytes()
        self.controlador.registrarAeronave("EC-002", "Escuela")

        with patch.object(Path, "replace", side_effect=PermissionError("Acceso denegado")):
            with self.assertRaisesRegex(ErrorArchivoAeronaves, "No se pudo guardar"):
                self.controlador.guardarAeronaves(self.ruta)

        self.assertEqual(self.ruta.read_bytes(), contenidoAnterior)
        self.assertEqual(list(self.ruta.parent.iterdir()), [self.ruta])


class PruebasVista(unittest.TestCase):
    def test_menu_registra_busca_y_muestra_avisos(self):
        controlador = ControladorAeronaves()
        controlador.registrarAeronave("EC-001", "Escuela")
        controlador.asociarIncidencia(
            "EC-001", SimpleNamespace(bloqueante=True, resuelta=False)
        )
        controlador.asociarIncidencia(
            "EC-001", SimpleNamespace(bloqueante=False, resuelta=False)
        )

        entradas = ["1", "ec-002", "Modelo", "12,5", "2", "3", "ec-002", "4", "ec-001", "0"]
        salida = StringIO()
        with patch("builtins.input", side_effect=entradas), redirect_stdout(salida):
            VistaAeronaves(controlador).mostrarMenu()

        self.assertEqual(controlador.buscarAeronave("EC-002").combustible, 12.5)
        mensajes = salida.getvalue()
        self.assertIn("Aeronave EC-002 registrada.", mensajes)
        self.assertIn("EC-002 | Modelo | Combustible: 12.5 l", mensajes)
        self.assertIn("impiden asignar la aeronave", mensajes)
        self.assertIn("no impiden la asignación", mensajes)

    def test_consola_independiente_guarda_y_recupera_altas(self):
        rutaVista = Path(__file__).resolve().parent / "vista" / "vista_aeronaves.py"
        directorioOriginal = Path.cwd()
        with TemporaryDirectory() as directorio:
            try:
                chdir(directorio)
                entradas = ["1", "EC-003", "Escuela", "", "0"]
                with patch("builtins.input", side_effect=entradas), redirect_stdout(StringIO()):
                    run_path(str(rutaVista), run_name="__main__")

                datos = json.loads(Path("aeronaves.json").read_text(encoding="utf-8"))
                self.assertEqual(datos[0]["matricula"], "EC-003")

                salida = StringIO()
                with patch("builtins.input", side_effect=["2", "0"]), redirect_stdout(salida):
                    run_path(str(rutaVista), run_name="__main__")
                self.assertIn("EC-003 | Escuela | Combustible: desconocido", salida.getvalue())
            finally:
                chdir(directorioOriginal)


if __name__ == "__main__":
    unittest.main()

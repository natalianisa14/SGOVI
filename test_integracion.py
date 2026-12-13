"""Pruebas del menú completo en directorios temporales, sin tocar los datos reales."""
import json
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from main import main
from modelo.repositorio_misiones import RepositorioMisiones


class IntegracionSGOVI(unittest.TestCase):
    def setUp(self):
        carpeta = TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.raiz = Path(carpeta.name)
        self.ruta = self.raiz / "data" / "misiones.json"
        self.sesion(
            "1", "1", "ec-01", "Escuela", "", "0",
            "2", "1", "p1", "Ana", "A1", "2", "i1", "Carlos", "A2", "0",
            "3", "2", "Formación", "2027-01-03", "10:00", "Básico", "0", "0"
        )

    def sesion(self, *entradas):
        salida = StringIO()
        with patch("builtins.input", side_effect=entradas) as teclado, redirect_stdout(salida):
            main(self.raiz)
        self.assertEqual(teclado.call_count, len(entradas), salida.getvalue())
        return salida.getvalue()

    def mision(self):
        return RepositorioMisiones(self.ruta).buscar_por_id(1)

    def asociar(self, bloqueante="s"):
        return self.sesion("4", "1", "B1", "Revisión", bloqueante,
                           "7", "B1", "ec-01", "0", "0")

    def asignar(self, piloto="p1", aeronave="ec-01"):
        return self.sesion("3", "6", "1", piloto, aeronave, "0", "0")

    def test_asignar_guardar_y_recuperar(self):
        self.assertIn("Asignación guardada", self.asignar())
        self.assertIn("Piloto: P1 | Aeronave: EC-01", self.sesion("3", "1", "0", "0"))

    def test_asociar_sin_dar_de_alta_otra_aeronave(self):
        self.asociar()
        self.assertIn("B1 | Revisión", self.sesion("1", "4", "EC-01", "0", "0"))

    def test_duplicado(self):
        self.asociar()
        self.assertIn("ya está asociada", self.sesion("4", "7", "B1", "EC-01", "0", "0"))
        datos = json.loads((self.raiz / "aeronaves.json").read_text(encoding="utf-8"))
        self.assertEqual(datos[0]["incidencias"], ["B1"])

    def test_bloqueo_y_resolucion(self):
        self.asociar()
        self.assertIn("bloqueantes pendientes", self.asignar())
        self.assertIsNone(self.mision().matricula)
        self.sesion("4", "6", "B1", "0", "0")
        self.assertIn("Asignación guardada", self.asignar())

    def test_aviso_no_bloqueante(self):
        self.asociar("n")
        self.assertIn("no bloqueantes pendientes", self.asignar())
        self.assertEqual(self.mision().matricula, "EC-01")

    def test_instructor_y_desconocidos_no_reemplazan_asignacion(self):
        self.asignar()
        for piloto, matricula in [("i1", "ec-01"), ("p8", "ec-01"), ("p1", "ec-99")]:
            with self.subTest(piloto=piloto, matricula=matricula):
                self.assertIn("No se pudo asignar", self.asignar(piloto, matricula))
                self.assertEqual(self.mision().piloto_id, "P1")
                self.assertEqual(self.mision().matricula, "EC-01")

    def test_cambio_de_piloto_y_aeronave(self):
        self.asignar()
        self.sesion("1", "1", "ec-02", "Escuela", "", "0",
                    "2", "1", "p2", "Luis", "A3", "0", "0")
        self.asignar("p2", "ec-02")
        self.assertEqual((self.mision().piloto_id, self.mision().matricula), ("P2", "EC-02"))

    def test_edicion_y_estado_conservan_asignacion(self):
        self.asignar()
        self.sesion("3", "3", "1", "Actualizado", "", "", "", "4", "1", "2", "0", "0")
        m = self.mision()
        self.assertEqual((m.objetivo, m.estado), ("Actualizado", "En curso"))
        self.assertEqual((m.piloto_id, m.matricula), ("P1", "EC-01"))

    def test_bloqueo_posterior_a_asignacion(self):
        self.asignar()
        self.asociar()
        self.assertIn("bloqueantes pendientes", self.sesion("3", "4", "1", "2", "0", "0"))
        self.assertEqual(self.mision().estado, "Planificada")

    def test_mision_antigua_sin_asignar(self):
        registro = self.mision().a_diccionario()
        del registro["piloto_id"], registro["matricula"]
        self.ruta.write_text(json.dumps([registro]), encoding="utf-8")
        salida = self.sesion("3", "4", "1", "2", "0", "0")
        self.assertIn("Asigna piloto", salida)
        self.assertIn("Asignación guardada", self.asignar())

    def test_cancelar_asignacion(self):
        self.sesion("3", "6", "1", "p1", ":cancelar", "0", "0")
        self.assertIsNone(self.mision().piloto_id)

    def test_archivo_corrupto_no_se_sobrescribe(self):
        self.ruta.write_text("{", encoding="utf-8")
        salida = StringIO()
        with redirect_stdout(salida):
            main(self.raiz)
        self.assertIn("Error al cargar", salida.getvalue())
        self.assertEqual(self.ruta.read_text(encoding="utf-8"), "{")

    def test_fallo_guardado_asignacion(self):
        anterior = self.ruta.read_bytes()
        with patch.object(Path, "replace", side_effect=PermissionError("Sin acceso")):
            self.assertIn("Sin acceso", self.asignar())
        self.assertEqual(self.ruta.read_bytes(), anterior)


if __name__ == "__main__":
    unittest.main()

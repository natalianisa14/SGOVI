import unittest
from tempfile import TemporaryDirectory
from pathlib import Path

from modelo.personal import Personal
from controlador.controlador_personal import ControladorPersonal


class TestPersonal(unittest.TestCase):

    def setUp(self):
        self.controlador = ControladorPersonal()

    def test_registrar_piloto(self):
        piloto = self.controlador.registrarPiloto(
            "P001", "Juan", "AC001"
        )
        self.assertEqual(piloto.rol, "piloto")

    def test_registrar_instructor(self):
        instructor = self.controlador.registrarInstructor(
            "I001", "Pedro", "AC002"
        )
        self.assertEqual(instructor.rol, "instructor")

    def test_buscar_personal(self):
        self.controlador.registrarPiloto(
            "P001", "Juan", "AC001"
        )
        persona = self.controlador.buscarPersonal("P001")
        self.assertEqual(persona.nombre, "Juan")

    def test_listar_personal(self):
        self.controlador.registrarPiloto(
            "P001", "Juan", "AC001"
        )
        self.controlador.registrarInstructor(
            "I001", "Pedro", "AC002"
        )
        self.assertEqual(len(self.controlador.listarPersonal()), 2)

    def test_personal_duplicado(self):
        self.controlador.registrarPiloto(
            "P001", "Juan", "AC001"
        )

        with self.assertRaises(ValueError):
            self.controlador.registrarPiloto(
                "P001", "Pedro", "AC002"
            )

    def test_rol_invalido(self):
        with self.assertRaises(ValueError):
            Personal("P001", "Juan", "AC001", "invalido")

    def test_nombre_vacio(self):
        with self.assertRaises(ValueError):
            Personal("P001", "", "AC001", "piloto")

    def test_buscar_personal_inexistente(self):
        self.assertIsNone(
            self.controlador.buscarPersonal("P999")
        )

    def test_guardar_y_cargar_personal(self):
        with TemporaryDirectory() as directorio:
            ruta = Path(directorio) / "personal.json"

            self.controlador.registrarPiloto(
                "P001", "Juan", "AC001"
            )
            self.controlador.guardarPersonal(ruta)

            nuevo_controlador = ControladorPersonal()
            nuevo_controlador.cargarPersonal(ruta)

            self.assertEqual(
                nuevo_controlador.buscarPersonal("P001").nombre,
                "Juan"
            )


if __name__ == "__main__":
    unittest.main()
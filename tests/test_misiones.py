import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from controlador import ControladorMisiones
from modelo import ESTADOS_MISION, Mision, RepositorioMisiones
from vista import VistaMisiones


class MisionTests(unittest.TestCase):
    def test_los_paquetes_exponen_su_api_publica(self):
        from vista.vista_misiones import VistaMisiones as VistaMisionesModulo

        self.assertIn("Planificada", ESTADOS_MISION)
        self.assertIs(VistaMisiones, VistaMisionesModulo)

    def test_rechaza_fecha_y_hora_invalidas(self):
        with self.assertRaisesRegex(ValueError, "fecha"):
            Mision(1, "Navegación", "2026-02-30", "09:00", "Ruta")
        with self.assertRaisesRegex(ValueError, "hora"):
            Mision(1, "Navegación", "2026-02-28", "25:00", "Ruta")

    def test_no_permite_objetivo_vacio(self):
        with self.assertRaisesRegex(ValueError, "objetivo"):
            Mision(1, " ", "2026-02-28", "09:00", "Ruta")

    def test_cambiar_estado_actualiza_fecha_de_modificacion(self):
        mision = Mision(
            1,
            "Navegación",
            "2026-02-28",
            "09:00",
            "Ruta",
            fecha_modificacion="2000-01-01T00:00:00+00:00",
        )

        mision.cambiar_estado("En curso")

        self.assertGreater(
            mision.fecha_modificacion, "2000-01-01T00:00:00+00:00"
        )


class RepositorioMisionesTests(unittest.TestCase):
    def test_crea_consulta_y_persiste_mision_y_estado(self):
        with tempfile.TemporaryDirectory() as directorio:
            ruta = Path(directorio) / "misiones.json"
            repositorio = RepositorioMisiones(ruta)

            creada = repositorio.crear(
                "Vuelo de navegación", "2026-12-20", "09:30", "Ruta norte"
            )
            repositorio.cambiar_estado(creada.id, "En curso")
            recargado = RepositorioMisiones(ruta)

            self.assertEqual(len(recargado.listar()), 1)
            self.assertEqual(recargado.buscar_por_id(1).estado, "En curso")
            self.assertEqual(recargado.buscar_por_id(1).objetivo, "Vuelo de navegación")
            self.assertTrue(recargado.buscar_por_id(1).fecha_modificacion)

    def test_informa_si_el_archivo_json_esta_corrupto(self):
        with tempfile.TemporaryDirectory() as directorio:
            ruta = Path(directorio) / "misiones.json"
            ruta.write_text("{", encoding="utf-8")

            with self.assertRaisesRegex(RuntimeError, "JSON no válido"):
                RepositorioMisiones(ruta)

    def test_informa_si_no_existe_la_mision_solicitada(self):
        with tempfile.TemporaryDirectory() as directorio:
            repositorio = RepositorioMisiones(Path(directorio) / "misiones.json")

            with self.assertRaisesRegex(ValueError, "No existe"):
                repositorio.buscar_por_id(99)

    def test_edita_mision_conservando_estado_y_persistencia(self):
        with tempfile.TemporaryDirectory() as directorio:
            ruta = Path(directorio) / "misiones.json"
            repositorio = RepositorioMisiones(ruta)
            creada = repositorio.crear(
                "Vuelo de navegación", "2026-12-20", "09:30", "Ruta norte"
            )
            repositorio.cambiar_estado(creada.id, "En curso")

            editada = repositorio.actualizar(
                creada.id,
                "Vuelo de formación",
                "2026-12-21",
                "10:00",
                "Ruta sur",
            )
            recargada = RepositorioMisiones(ruta).buscar_por_id(creada.id)

            self.assertEqual(editada.estado, "En curso")
            self.assertEqual(recargada.objetivo, "Vuelo de formación")
            self.assertEqual(recargada.fecha, "2026-12-21")
            self.assertEqual(recargada.estado, "En curso")
            self.assertTrue(recargada.fecha_modificacion)

    def test_elimina_mision_y_persiste_el_cambio(self):
        with tempfile.TemporaryDirectory() as directorio:
            ruta = Path(directorio) / "misiones.json"
            repositorio = RepositorioMisiones(ruta)
            creada = repositorio.crear(
                "Vuelo de navegación", "2026-12-20", "09:30", "Ruta norte"
            )
            repositorio.crear(
                "Vuelo de formación", "2026-12-21", "10:00", "Ruta sur"
            )

            eliminada = repositorio.eliminar(creada.id)
            recargado = RepositorioMisiones(ruta)

            self.assertEqual(eliminada.id, creada.id)
            self.assertEqual(
                [mision.objetivo for mision in recargado.listar()],
                ["Vuelo de formación"],
            )
            with self.assertRaisesRegex(ValueError, "No existe"):
                recargado.buscar_por_id(creada.id)

    def test_migra_misiones_antiguas_con_fecha_de_modificacion(self):
        with tempfile.TemporaryDirectory() as directorio:
            ruta = Path(directorio) / "misiones.json"
            ruta.write_text(
                json.dumps(
                    [
                        {
                            "id": 1,
                            "objetivo": "Navegación",
                            "fecha": "2026-12-20",
                            "hora": "09:30",
                            "parametros": "Ruta norte",
                            "estado": "Planificada",
                        }
                    ]
                ),
                encoding="utf-8",
            )

            repositorio = RepositorioMisiones(ruta)
            fecha_migrada = repositorio.buscar_por_id(1).fecha_modificacion
            datos_guardados = json.loads(ruta.read_text(encoding="utf-8"))

            self.assertTrue(fecha_migrada)
            self.assertEqual(datos_guardados[0]["fecha_modificacion"], fecha_migrada)

    def test_edicion_invalida_no_modifica_mision_original(self):
        with tempfile.TemporaryDirectory() as directorio:
            repositorio = RepositorioMisiones(Path(directorio) / "misiones.json")
            creada = repositorio.crear(
                "Vuelo de navegación", "2026-12-20", "09:30", "Ruta norte"
            )

            with self.assertRaisesRegex(ValueError, "fecha"):
                repositorio.actualizar(
                    creada.id, "Otro objetivo", "fecha incorrecta", "10:00", "Ruta sur"
                )

            self.assertEqual(
                repositorio.buscar_por_id(creada.id).objetivo,
                "Vuelo de navegación",
            )

    def test_controlador_crea_mision_y_actualiza_estado(self):
        with tempfile.TemporaryDirectory() as directorio:
            repositorio = RepositorioMisiones(Path(directorio) / "misiones.json")
            controlador = ControladorMisiones(repositorio)

            mision = controlador.crear_mision(
                "Vuelo de navegación", "2026-12-20", "09:30", "Ruta norte"
            )
            actualizada = controlador.cambiar_estado(mision.id, "En curso")
            editada = controlador.editar_mision(
                mision.id,
                "Vuelo de formación",
                "2026-12-21",
                "10:00",
                "Ruta sur",
            )

            self.assertEqual(actualizada.estado, "En curso")
            self.assertEqual(editada.estado, "En curso")
            self.assertEqual(editada.objetivo, "Vuelo de formación")
            self.assertEqual(len(controlador.listar_misiones()), 1)
            eliminada = controlador.eliminar_mision(mision.id)

            self.assertEqual(eliminada.id, mision.id)
            self.assertEqual(controlador.listar_misiones(), [])


class VistaTerminalTests(unittest.TestCase):
    def test_se_puede_cancelar_la_creacion_y_edicion(self):
        with tempfile.TemporaryDirectory() as directorio:
            repositorio = RepositorioMisiones(
                Path(directorio) / "misiones.json"
            )
            original = repositorio.crear(
                "Misión original", "2026-12-20", "09:30", "Ruta norte"
            )
            vista = VistaMisiones(ControladorMisiones(repositorio))
            respuestas = ["2", ":cancelar", "3", "1", ":cancelar", "0"]

            with patch("builtins.input", side_effect=respuestas):
                with redirect_stdout(io.StringIO()):
                    vista.iniciar()

            misiones = repositorio.listar()
            self.assertEqual(len(misiones), 1)
            self.assertEqual(misiones[0].id, original.id)
            self.assertEqual(misiones[0].objetivo, "Misión original")

    def test_menu_conserva_las_operaciones_de_gestion_de_misiones(self):
        with tempfile.TemporaryDirectory() as directorio:
            repositorio = RepositorioMisiones(
                Path(directorio) / "misiones.json"
            )
            vista = VistaMisiones(ControladorMisiones(repositorio))
            respuestas = [
                "2",
                "Misión inicial",
                "2026-12-20",
                "09:30",
                "Ruta norte",
                "3",
                "1",
                "Vuelo actualizado",
                "2026-12-21",
                "10:00",
                "Ruta sur",
                "4",
                "1",
                "2",
                "5",
                "1",
                "n",
                "1",
                "5",
                "1",
                "s",
                "0",
            ]
            salida = io.StringIO()

            with patch("builtins.input", side_effect=respuestas):
                with redirect_stdout(salida):
                    vista.iniciar()

            self.assertEqual(repositorio.listar(), [])
            self.assertIn("Estado: En curso", salida.getvalue())
            self.assertIn("Eliminación cancelada.", salida.getvalue())
            self.assertIn(
                "Misión 1 eliminada correctamente.", salida.getvalue()
            )


if __name__ == "__main__":
    unittest.main()

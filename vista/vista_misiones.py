from datetime import datetime
from typing import Dict, Optional

from controlador import ControladorMisiones
from modelo import ESTADOS_MISION, Mision


class VistaMisiones:
    def __init__(self, controlador: ControladorMisiones) -> None:
        self._controlador = controlador

    def iniciar(self) -> None:
        acciones = {
            "1": self._listar_misiones,
            "2": self._crear_mision,
            "3": self._editar_mision,
            "4": self._cambiar_estado,
            "5": self._eliminar_mision,
            "6": self._asignar,
        }
        while True:
            self._mostrar_menu()
            try:
                opcion = input("Elige una opción: ").strip()
            except EOFError:
                print("\nFin de la entrada. Cerrando SGOVI.")
                return

            if opcion == "0":
                print("Hasta luego.")
                return
            accion = acciones.get(opcion)
            if accion is None:
                print("Opción no válida. Elige un número del menú.")
            else:
                accion()

    def _mostrar_menu(self) -> None:
        print("\n=== SGOVI | Gestión de misiones ===")
        print("1. Listar misiones")
        print("2. Crear misión")
        print("3. Editar misión")
        print("4. Cambiar estado")
        print("5. Eliminar misión")
        print("6. Asignar o cambiar piloto y aeronave")
        print("0. Volver")

    def _asignar(self):
        mision = self._seleccionar_mision()
        if mision is None:
            return
        pilotos = self._controlador.pilotos()
        aeronaves = self._controlador.aeronaves()
        if not pilotos or not aeronaves:
            print("Registra al menos un piloto y una aeronave en el menú principal.")
            return
        for piloto in pilotos:
            print(f"{piloto.identificador} | {piloto.nombre}")
        identificador = input("ID del piloto (o :cancelar): ").strip()
        if self._es_cancelar(identificador):
            return
        for aeronave in aeronaves:
            estado = "Bloqueada" if aeronave.tieneIncidenciasBloqueantes() else "Disponible"
            print(f"{aeronave.matricula} | {aeronave.modelo} | {estado}")
        matricula = input("Matrícula (o :cancelar): ").strip()
        if self._es_cancelar(matricula):
            return
        try:
            nueva = self._controlador.asignar(mision.id, identificador, matricula)
        except (ValueError, OSError) as error:
            print(f"No se pudo asignar: {error}")
            return
        print("Asignación guardada.")
        self._mostrar_detalle_mision(nueva)

    def _listar_misiones(self) -> None:
        misiones = self._controlador.listar_misiones()
        if not misiones:
            print("\nTodavía no hay misiones registradas.")
            return

        print(
            "\nResumen: {} misiones | Planificadas: {} | En curso: {} | "
            "Completadas: {} | Canceladas: {}".format(
                len(misiones),
                sum(m.estado == "Planificada" for m in misiones),
                sum(m.estado == "En curso" for m in misiones),
                sum(m.estado == "Completada" for m in misiones),
                sum(m.estado == "Cancelada" for m in misiones),
            )
        )
        print("-" * 72)
        for mision in misiones:
            self._mostrar_detalle_mision(mision)
            print("-" * 72)

    def _mostrar_detalle_mision(self, mision: Mision) -> None:
        modificacion = datetime.fromisoformat(
            mision.fecha_modificacion
        ).strftime("%d/%m/%Y %H:%M")
        print(f"ID: {mision.id} | Estado: {mision.estado}")
        if mision.matricula:
            print(f"Piloto: {mision.piloto_id} | Aeronave: {mision.matricula}")
            aviso = self._controlador.aviso(mision)
            if aviso:
                print(f"Aviso: {aviso}")
        else:
            print("Sin piloto ni aeronave asignados.")
        print(f"Objetivo: {mision.objetivo}")
        print(f"Fecha y hora: {mision.fecha} {mision.hora}")
        print(f"Parámetros: {mision.parametros}")
        print(f"Última modificación: {modificacion}")

    def _pedir_datos_mision(
        self, valores_actuales: Optional[Dict[str, str]] = None
    ) -> Optional[Dict[str, str]]:
        valores_actuales = valores_actuales or {}
        etiquetas = (
            ("objetivo", "Objetivo"),
            ("fecha", "Fecha (AAAA-MM-DD)"),
            ("hora", "Hora (HH:MM, 24 horas)"),
            ("parametros", "Parámetros de entrenamiento"),
        )
        print("Escribe :cancelar en cualquier campo para volver al menú.")
        datos = {}
        for campo, etiqueta in etiquetas:
            valor_actual = valores_actuales.get(campo)
            if valor_actual:
                respuesta = input(f"{etiqueta} [{valor_actual}]: ").strip()
                if self._es_cancelar(respuesta):
                    return None
                datos[campo] = respuesta or valor_actual
            else:
                respuesta = input(f"{etiqueta}: ").strip()
                if self._es_cancelar(respuesta):
                    return None
                datos[campo] = respuesta
        return datos

    def _crear_mision(self) -> None:
        valores = None
        while True:
            datos = self._pedir_datos_mision(valores)
            if datos is None:
                print("Creación cancelada.")
                return
            try:
                mision = self._controlador.crear_mision(**datos)
            except (ValueError, OSError) as error:
                print(f"No se pudo crear la misión: {error}")
                print("Vuelve a introducir los datos; puedes pulsar Enter para mantenerlos.")
                valores = datos
                continue
            print(f"Misión {mision.id} creada correctamente.")
            return

    def _seleccionar_mision(self) -> Optional[Mision]:
        misiones = self._controlador.listar_misiones()
        if not misiones:
            print("No hay misiones registradas.")
            return None
        self._listar_misiones()
        entrada = input("ID de la misión (o :cancelar): ").strip()
        if self._es_cancelar(entrada):
            return None
        try:
            id_mision = int(entrada)
        except ValueError:
            print("El identificador debe ser un número entero.")
            return None
        for mision in misiones:
            if mision.id == id_mision:
                return mision
        print("No existe una misión con ese identificador.")
        return None

    def _editar_mision(self) -> None:
        mision = self._seleccionar_mision()
        if mision is None:
            return
        valores = {
            "objetivo": mision.objetivo,
            "fecha": mision.fecha,
            "hora": mision.hora,
            "parametros": mision.parametros,
        }
        while True:
            datos = self._pedir_datos_mision(valores)
            if datos is None:
                print("Edición cancelada.")
                return
            try:
                editada = self._controlador.editar_mision(mision.id, **datos)
            except (ValueError, OSError) as error:
                print(f"No se pudo editar la misión: {error}")
                print("Corrige los datos; pulsa Enter para conservar cada valor.")
                valores = datos
                continue
            print(f"Misión {editada.id} actualizada correctamente.")
            return

    def _cambiar_estado(self) -> None:
        mision = self._seleccionar_mision()
        if mision is None:
            return
        print("Estados disponibles:")
        for indice, estado in enumerate(ESTADOS_MISION, start=1):
            print(f"{indice}. {estado}")
        print("Escribe :cancelar para volver al menú.")
        while True:
            opcion = input("Elige el nuevo estado: ").strip()
            if self._es_cancelar(opcion):
                print("Cambio de estado cancelado.")
                return
            if opcion.isdigit() and 1 <= int(opcion) <= len(ESTADOS_MISION):
                nuevo_estado = ESTADOS_MISION[int(opcion) - 1]
                break
            print("Opción no válida. Elige uno de los números indicados.")
        try:
            actualizada = self._controlador.cambiar_estado(
                mision.id, nuevo_estado
            )
        except (ValueError, OSError) as error:
            print(f"No se pudo actualizar el estado: {error}")
            return
        print(
            f"El estado de la misión {actualizada.id} ahora es "
            f"{actualizada.estado}."
        )

    def _eliminar_mision(self) -> None:
        mision = self._seleccionar_mision()
        if mision is None:
            return
        respuesta = input(
            f"¿Eliminar la misión «{mision.objetivo}»? (s/N): "
        ).strip().casefold()
        if respuesta not in ("s", "si", "sí"):
            print("Eliminación cancelada.")
            return
        try:
            eliminada = self._controlador.eliminar_mision(mision.id)
        except (ValueError, OSError) as error:
            print(f"No se pudo eliminar la misión: {error}")
            return
        print(f"Misión {eliminada.id} eliminada correctamente.")

    def _es_cancelar(self, valor: str) -> bool:
        return valor.casefold() == ":cancelar"

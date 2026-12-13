import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk
from typing import Dict, Optional

from controlador.controlador_misiones import ControladorMisiones
from modelo.mision import ESTADOS_MISION, Mision


class VistaMisiones:
    FONDO = "#F4F2FF"
    BLANCO = "#FFFFFF"
    AZUL_OSCURO = "#30265F"
    AZUL = "#F97352"
    TURQUESA = "#18B7A2"
    TEXTO = "#29264D"
    TEXTO_SUAVE = "#77758F"
    BORDE = "#E7E4F2"

    def __init__(self, controlador: ControladorMisiones) -> None:
        self._controlador = controlador
        self._ventana = tk.Tk()
        self._ventana.title("SGOVI | Gestión de misiones")
        self._ventana.geometry("1120x760")
        self._ventana.minsize(900, 620)
        self._ventana.configure(background=self.FONDO)
        self._configurar_estilos()
        self._crear_interfaz()
        self._actualizar_tabla()

    def iniciar(self) -> None:
        self._ventana.mainloop()

    def _dibujar_ilustracion(self, lienzo: tk.Canvas) -> None:
        inicio = (79, 70, 190)
        final = (24, 183, 162)
        ancho = 260
        alto = 116
        for x in range(ancho):
            proporcion = x / float(ancho - 1)
            color = "#{:02x}{:02x}{:02x}".format(
                *(
                    int(inicio[indice] + (final[indice] - inicio[indice]) * proporcion)
                    for indice in range(3)
                )
            )
            lienzo.create_line(x, 0, x, alto, fill=color)

        lienzo.create_oval(
            197, -27, 255, 31, fill="#FFD47A", outline=""
        )
        for x, y, escala in ((16, 29, 1), (39, 38, 0.7), (221, 88, 0.65)):
            lienzo.create_oval(
                x, y, x + 24 * escala, y + 15 * escala,
                fill="#D9FFF5", outline="",
            )
            lienzo.create_oval(
                x + 11 * escala, y - 7 * escala,
                x + 34 * escala, y + 15 * escala,
                fill="#D9FFF5", outline="",
            )
            lienzo.create_oval(
                x + 23 * escala, y, x + 45 * escala, y + 15 * escala,
                fill="#D9FFF5", outline="",
            )

        lienzo.create_oval(
            -50, 93, 152, 165, fill="#403A91", outline=""
        )
        lienzo.create_oval(
            115, 98, 310, 160, fill="#237F96", outline=""
        )
        lienzo.create_polygon(
            73, 56, 132, 51, 160, 31, 170, 32, 164, 51,
            213, 47, 243, 56, 213, 64, 164, 60, 170, 80,
            160, 81, 132, 62, 73, 61,
            fill="#FFFFFF",
            outline="",
        )
        lienzo.create_line(
            99, 58, 211, 56, fill="#A5F3FC", width=2
        )
        lienzo.create_oval(
            112, 55, 116, 59, fill="#F97352", outline=""
        )
        lienzo.create_text(
            18, 99,
            text="VUELOS DE INSTRUCCIÓN",
            fill="#F4F2FF",
            anchor="w",
            font=("Segoe UI Semibold", 8),
        )

    def _configurar_estilos(self) -> None:
        estilos = ttk.Style(self._ventana)
        if "clam" in estilos.theme_names():
            estilos.theme_use("clam")
        estilos.configure(".", font=("Segoe UI", 10))
        estilos.configure("App.TFrame", background=self.FONDO)
        estilos.configure("Card.TFrame", background=self.BLANCO)
        estilos.configure(
            "PageTitle.TLabel",
            background=self.FONDO,
            foreground=self.TEXTO,
            font=("Segoe UI Semibold", 21),
        )
        estilos.configure(
            "Subtitle.TLabel",
            background=self.FONDO,
            foreground=self.TEXTO_SUAVE,
            font=("Segoe UI", 10),
        )
        estilos.configure(
            "Empty.TLabel",
            background=self.BLANCO,
            foreground=self.TEXTO_SUAVE,
            font=("Segoe UI", 10),
        )
        estilos.configure(
            "CardTitle.TLabel",
            background=self.BLANCO,
            foreground=self.TEXTO_SUAVE,
            font=("Segoe UI", 9),
        )
        estilos.configure(
            "CardValue.TLabel",
            background=self.BLANCO,
            foreground=self.TEXTO,
            font=("Segoe UI Semibold", 23),
        )
        estilos.configure(
            "Section.TLabel",
            background=self.BLANCO,
            foreground=self.TEXTO,
            font=("Segoe UI Semibold", 12),
        )
        estilos.configure(
            "Primary.TButton",
            background=self.AZUL,
            foreground=self.BLANCO,
            padding=(16, 10),
            borderwidth=0,
            font=("Segoe UI Semibold", 10),
        )
        estilos.map(
            "Primary.TButton",
            background=[("active", "#EA5D3C"), ("pressed", "#D94B31")],
            foreground=[("disabled", "#CBD5E1")],
        )
        estilos.configure(
            "Secondary.TButton",
            background="#F0EFFA",
            foreground=self.TEXTO,
            padding=(12, 8),
            borderwidth=0,
        )
        estilos.map("Secondary.TButton", background=[("active", "#E2DFF3")])
        estilos.configure(
            "Treeview",
            background=self.BLANCO,
            fieldbackground=self.BLANCO,
            foreground=self.TEXTO,
            rowheight=38,
            borderwidth=0,
            font=("Segoe UI", 9),
        )
        estilos.configure(
            "Treeview.Heading",
            background="#F1F5F9",
            foreground=self.TEXTO_SUAVE,
            padding=(8, 10),
            font=("Segoe UI Semibold", 9),
            relief="flat",
        )
        estilos.map(
            "Treeview",
            background=[("selected", "#E8E4FF")],
            foreground=[("selected", self.TEXTO)],
        )
        estilos.configure(
            "TCombobox",
            padding=7,
            fieldbackground=self.BLANCO,
            background=self.BLANCO,
        )

    def _crear_interfaz(self) -> None:
        cabecera = tk.Frame(self._ventana, bg=self.AZUL_OSCURO, height=116)
        cabecera.pack(fill="x")
        cabecera.pack_propagate(False)

        marca = tk.Frame(cabecera, bg=self.AZUL_OSCURO)
        marca.pack(side="left", padx=32, pady=22)
        tk.Label(
            marca,
            text="SGOVI",
            bg=self.AZUL_OSCURO,
            fg=self.BLANCO,
            font=("Segoe UI Semibold", 21),
        ).pack(anchor="w")
        tk.Label(
            marca,
            text="Sistema de Gestión de Operaciones de Vuelo",
            bg=self.AZUL_OSCURO,
            fg="#B9C7DA",
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(1, 0))
        ttk.Button(
            cabecera,
            text="+  Nueva misión",
            style="Primary.TButton",
            command=self._abrir_formulario,
        ).pack(side="right", padx=(12, 26), pady=35)
        ilustracion = tk.Canvas(
            cabecera,
            width=260,
            height=116,
            bg=self.AZUL_OSCURO,
            highlightthickness=0,
        )
        ilustracion.pack(side="right", fill="y")
        self._dibujar_ilustracion(ilustracion)

        contenido = ttk.Frame(
            self._ventana, style="App.TFrame", padding=(32, 24, 32, 28)
        )
        contenido.pack(fill="both", expand=True)
        ttk.Label(
            contenido, text="Panel de misiones", style="PageTitle.TLabel"
        ).pack(anchor="w")
        ttk.Label(
            contenido,
            text="Planifica las sesiones de entrenamiento y consulta su estado operativo.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(4, 20))

        resumen = ttk.Frame(contenido, style="App.TFrame")
        resumen.pack(fill="x", pady=(0, 20))
        self._valores_resumen: Dict[str, ttk.Label] = {}
        tarjetas = (
            ("total", "Misiones registradas", "#EAE8FF", "#6558D3"),
            ("planificadas", "Planificadas", "#E6F3FF", "#2780D9"),
            ("en_curso", "En curso", "#FFF0E8", "#EC7D42"),
            ("completadas", "Completadas", "#E2F8EF", "#1D9B71"),
        )
        for indice, (clave, titulo, fondo, acento) in enumerate(tarjetas):
            estilo_marco = "Resumen{}.TFrame".format(indice)
            estilo_titulo = "Resumen{}Titulo.TLabel".format(indice)
            estilo_valor = "Resumen{}Valor.TLabel".format(indice)
            estilos = ttk.Style(self._ventana)
            estilos.configure(estilo_marco, background=fondo)
            estilos.configure(
                estilo_titulo,
                background=fondo,
                foreground=self.TEXTO_SUAVE,
                font=("Segoe UI", 9),
            )
            estilos.configure(
                estilo_valor,
                background=fondo,
                foreground=acento,
                font=("Segoe UI Semibold", 23),
            )
            tarjeta = ttk.Frame(
                resumen,
                style=estilo_marco,
                padding=(18, 14),
            )
            tarjeta.grid(row=0, column=indice, sticky="ew", padx=(0, 12))
            resumen.columnconfigure(indice, weight=1, uniform="tarjetas")
            tk.Frame(tarjeta, bg=acento, height=3).pack(
                fill="x", pady=(0, 10)
            )
            ttk.Label(
                tarjeta, text=titulo, style=estilo_titulo
            ).pack(anchor="w")
            valor = ttk.Label(tarjeta, text="0", style=estilo_valor)
            valor.pack(anchor="w", pady=(5, 0))
            self._valores_resumen[clave] = valor

        panel = ttk.Frame(contenido, style="Card.TFrame", padding=18)
        panel.pack(fill="both", expand=True)
        barra = ttk.Frame(panel, style="Card.TFrame")
        barra.pack(fill="x", pady=(0, 12))
        ttk.Label(
            barra, text="Listado de misiones", style="Section.TLabel"
        ).pack(side="left")
        self._boton_editar = ttk.Button(
            barra,
            text="Editar seleccionada",
            style="Secondary.TButton",
            state="disabled",
            command=self._editar_seleccionada,
        )
        self._boton_editar.pack(side="right", padx=(8, 0))
        self._boton_eliminar = ttk.Button(
            barra,
            text="Eliminar seleccionada",
            style="Secondary.TButton",
            state="disabled",
            command=self._eliminar_seleccionada,
        )
        self._boton_eliminar.pack(side="right", padx=(8, 0))
        ttk.Button(
            barra,
            text="Actualizar lista",
            style="Secondary.TButton",
            command=self._actualizar_tabla,
        ).pack(side="right")

        tabla_contenedor = ttk.Frame(panel, style="Card.TFrame")
        tabla_contenedor.pack(fill="both", expand=True)
        columnas = (
            "id",
            "fecha",
            "hora",
            "objetivo",
            "parametros",
            "estado",
            "modificacion",
        )
        self._tabla = ttk.Treeview(
            tabla_contenedor,
            columns=columnas,
            show="headings",
            selectmode="browse",
        )
        encabezados = {
            "id": ("ID", 55),
            "fecha": ("Fecha", 105),
            "hora": ("Hora", 80),
            "objetivo": ("Objetivo", 210),
            "parametros": ("Parámetros", 270),
            "estado": ("Estado", 125),
            "modificacion": ("Última modificación", 145),
        }
        for columna, (titulo, ancho) in encabezados.items():
            self._tabla.heading(columna, text=titulo)
            self._tabla.column(columna, width=ancho, minwidth=75, anchor="w")
        self._tabla.column("id", anchor="center", stretch=False)
        self._tabla.column("estado", anchor="center")
        self._tabla.column("modificacion", width=145, minwidth=125, anchor="center")
        self._tabla.tag_configure(
            "Planificada", foreground="#1D4ED8", background="#F2F7FF"
        )
        self._tabla.tag_configure(
            "En_curso", foreground="#B45309", background="#FFF8F0"
        )
        self._tabla.tag_configure(
            "Completada", foreground="#047857", background="#F0FBF6"
        )
        self._tabla.tag_configure(
            "Cancelada", foreground="#B91C1C", background="#FFF3F2"
        )

        barra_desplazamiento = ttk.Scrollbar(
            tabla_contenedor, orient="vertical", command=self._tabla.yview
        )
        self._tabla.configure(yscrollcommand=barra_desplazamiento.set)
        self._tabla.pack(side="left", fill="both", expand=True)
        barra_desplazamiento.pack(side="right", fill="y")
        self._mensaje_vacio = ttk.Label(
            tabla_contenedor,
            text="Aún no hay misiones. Crea una para empezar la planificación.",
            style="Empty.TLabel",
        )
        self._tabla.bind("<<TreeviewSelect>>", self._actualizar_seleccion)
        self._tabla.bind("<Double-1>", self._doble_clic_mision)

        pie = ttk.Frame(panel, style="Card.TFrame")
        pie.pack(fill="x", pady=(15, 0))
        self._contador = ttk.Label(
            pie, text="0 misiones", style="Subtitle.TLabel"
        )
        self._contador.pack(side="left")
        ttk.Label(
            pie, text="Estado seleccionado:", style="Subtitle.TLabel"
        ).pack(side="left", padx=(20, 8))
        self._estado_seleccionado = ttk.Combobox(
            pie,
            values=ESTADOS_MISION,
            state="readonly",
            width=16,
        )
        self._estado_seleccionado.set(ESTADOS_MISION[0])
        self._estado_seleccionado.pack(side="left")
        ttk.Button(
            pie,
            text="Guardar estado",
            style="Secondary.TButton",
            command=self._guardar_estado,
        ).pack(side="right")

    def _abrir_formulario(self, mision: Optional[Mision] = None) -> None:
        editando = mision is not None
        formulario = tk.Toplevel(self._ventana)
        formulario.title("Editar misión" if editando else "Crear misión")
        formulario.resizable(False, False)
        formulario.transient(self._ventana)
        formulario.grab_set()

        contenido = ttk.Frame(formulario, padding=26)
        contenido.pack(fill="both", expand=True)
        ttk.Label(
            contenido,
            text=(
                "Editar misión de entrenamiento"
                if editando
                else "Nueva misión de entrenamiento"
            ),
            font=("Segoe UI Semibold", 16),
        ).grid(row=0, column=0, columnspan=2, sticky="w")
        ttk.Label(
            contenido,
            text="Completa los datos de la sesión. Puedes corregirlos si hay algún error.",
            foreground=self.TEXTO_SUAVE,
            wraplength=430,
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(5, 18))

        entradas: Dict[str, ttk.Entry] = {}
        campos = (
            ("objetivo", "Objetivo"),
            ("fecha", "Fecha (AAAA-MM-DD)"),
            ("hora", "Hora (HH:MM, 24 horas)"),
            ("parametros", "Parámetros de entrenamiento"),
        )
        for fila, (clave, etiqueta) in enumerate(campos, start=2):
            ttk.Label(contenido, text=etiqueta).grid(
                row=fila, column=0, sticky="w", pady=7, padx=(0, 18)
            )
            entrada = ttk.Entry(contenido, width=43)
            entrada.grid(row=fila, column=1, sticky="ew", pady=7)
            if mision is not None:
                entrada.insert(0, getattr(mision, clave))
            entradas[clave] = entrada
        contenido.columnconfigure(1, weight=1)

        botones = ttk.Frame(contenido)
        botones.grid(row=6, column=0, columnspan=2, sticky="e", pady=(18, 0))
        ttk.Button(
            botones,
            text="Cancelar",
            style="Secondary.TButton",
            command=formulario.destroy,
        ).pack(side="right", padx=(8, 0))

        def guardar() -> None:
            datos = {clave: entrada.get() for clave, entrada in entradas.items()}
            try:
                if mision is None:
                    mision_guardada = self._controlador.crear_mision(**datos)
                else:
                    mision_guardada = self._controlador.editar_mision(
                        mision.id, **datos
                    )
            except (ValueError, OSError) as error:
                messagebox.showerror(
                    "No se pudo guardar la misión",
                    str(error),
                    parent=formulario,
                )
                return
            formulario.destroy()
            self._actualizar_tabla(mision_guardada.id)
            accion = "actualizada" if editando else "creada"
            messagebox.showinfo(
                "Misión guardada",
                "La misión {} se ha {} correctamente.".format(
                    mision_guardada.id, accion
                ),
                parent=self._ventana,
            )

        ttk.Button(
            botones,
            text="Guardar cambios" if editando else "Crear misión",
            style="Primary.TButton",
            command=guardar,
        ).pack(side="right")

        def guardar_al_pulsar_enter(evento: tk.Event) -> None:
            if evento.widget.winfo_toplevel() is formulario:
                guardar()

        formulario.bind("<Return>", guardar_al_pulsar_enter)
        entradas["objetivo"].focus_set()

    def _editar_seleccionada(self) -> None:
        seleccion = self._tabla.selection()
        if not seleccion:
            return
        id_mision = int(seleccion[0])
        mision = next(
            (
                actual
                for actual in self._controlador.listar_misiones()
                if actual.id == id_mision
            ),
            None,
        )
        if mision is None:
            messagebox.showerror(
                "Misión no encontrada",
                "Actualiza la lista e inténtalo de nuevo.",
                parent=self._ventana,
            )
            self._actualizar_tabla()
            return
        self._abrir_formulario(mision)

    def _eliminar_seleccionada(self) -> None:
        seleccion = self._tabla.selection()
        if not seleccion:
            return
        id_mision = int(seleccion[0])
        mision = next(
            (
                actual
                for actual in self._controlador.listar_misiones()
                if actual.id == id_mision
            ),
            None,
        )
        if mision is None:
            messagebox.showerror(
                "Misión no encontrada",
                "Actualiza la lista e inténtalo de nuevo.",
                parent=self._ventana,
            )
            self._actualizar_tabla()
            return
        confirmar = messagebox.askyesno(
            "Eliminar misión",
            "¿Seguro que quieres eliminar la misión "
            "«{}»? Esta acción no se puede deshacer.".format(mision.objetivo),
            parent=self._ventana,
        )
        if not confirmar:
            return
        try:
            self._controlador.eliminar_mision(id_mision)
        except (ValueError, OSError) as error:
            messagebox.showerror(
                "No se pudo eliminar la misión",
                str(error),
                parent=self._ventana,
            )
            return
        self._actualizar_tabla()

    def _doble_clic_mision(self, evento: tk.Event) -> None:
        fila = self._tabla.identify_row(evento.y)
        if evento.widget is self._tabla and fila:
            self._tabla.selection_set(fila)
            self._editar_seleccionada()

    def _guardar_estado(self) -> None:
        seleccion = self._tabla.selection()
        if not seleccion:
            messagebox.showwarning(
                "Selecciona una misión",
                "Selecciona una misión del listado antes de cambiar su estado.",
                parent=self._ventana,
            )
            return
        try:
            mision = self._controlador.cambiar_estado(
                int(seleccion[0]), self._estado_seleccionado.get()
            )
        except (ValueError, OSError) as error:
            messagebox.showerror(
                "No se pudo actualizar el estado",
                str(error),
                parent=self._ventana,
            )
            return
        self._actualizar_tabla(mision.id)

    def _actualizar_seleccion(self, evento: tk.Event) -> None:
        if evento.widget is not self._tabla:
            return
        seleccion = self._tabla.selection()
        if not seleccion:
            self._boton_editar.configure(state="disabled")
            self._boton_eliminar.configure(state="disabled")
            return
        self._boton_editar.configure(state="normal")
        self._boton_eliminar.configure(state="normal")
        valores = self._tabla.item(seleccion[0], "values")
        self._estado_seleccionado.set(valores[5])

    def _actualizar_tabla(self, id_seleccionado: Optional[int] = None) -> None:
        misiones = self._controlador.listar_misiones()
        self._boton_editar.configure(state="disabled")
        self._boton_eliminar.configure(state="disabled")
        elementos = self._tabla.get_children()
        if elementos:
            self._tabla.delete(*elementos)
        for mision in misiones:
            etiqueta = mision.estado.replace(" ", "_")
            self._tabla.insert(
                "",
                "end",
                iid=str(mision.id),
                values=(
                    mision.id,
                    mision.fecha,
                    mision.hora,
                    mision.objetivo,
                    mision.parametros,
                    mision.estado,
                    datetime.fromisoformat(mision.fecha_modificacion).strftime(
                        "%d/%m/%Y %H:%M"
                    ),
                ),
                tags=(etiqueta,),
            )
        self._valores_resumen["total"].configure(text=str(len(misiones)))
        self._valores_resumen["planificadas"].configure(
            text=str(sum(m.estado == "Planificada" for m in misiones))
        )
        self._valores_resumen["en_curso"].configure(
            text=str(sum(m.estado == "En curso" for m in misiones))
        )
        self._valores_resumen["completadas"].configure(
            text=str(sum(m.estado == "Completada" for m in misiones))
        )
        self._contador.configure(
            text="{} {}".format(
                len(misiones), "misiones" if len(misiones) != 1 else "misión"
            )
        )
        if misiones:
            self._mensaje_vacio.place_forget()
        else:
            self._mensaje_vacio.place(relx=0.5, rely=0.5, anchor="center")
        if id_seleccionado is not None:
            item = str(id_seleccionado)
            if self._tabla.exists(item):
                self._tabla.selection_set(item)
                self._tabla.see(item)
                self._boton_editar.configure(state="normal")
                self._boton_eliminar.configure(state="normal")
                valores = self._tabla.item(item, "values")
                self._estado_seleccionado.set(valores[5])

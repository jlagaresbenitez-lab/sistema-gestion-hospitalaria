
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

from controllers.orden_controller import OrdenController
from views.base_view import BaseView


class OrdenView(BaseView):

    def __init__(self, parent, controller=None):
        super().__init__(parent, "Órdenes")
        self.controller = controller or OrdenController()
        self.detalles = []
        self.crear_interfaz()

    def crear_interfaz(self):
        self.crear_titulo("GESTIÓN DE ÓRDENES")
        self.entradas = {}

        campos = [
            "ID Paciente", "ID Médico", "Tipo de orden",
            "Estado", "Observación"
        ]

        for campo in campos:
            fila = ttk.Frame(self.ventana)
            fila.pack(fill="x", padx=10, pady=3)
            ttk.Label(fila, text=campo, width=18).pack(side="left")

            entrada = ttk.Entry(fila)
            entrada.pack(side="left", fill="x", expand=True)
            self.entradas[campo] = entrada

        ttk.Label(
            self.ventana, text="DETALLES DE LA ORDEN"
        ).pack(pady=5)

        detalle = ttk.Frame(self.ventana)
        detalle.pack(fill="x", padx=10)

        self.servicio = ttk.Entry(detalle)
        self.servicio.pack(side="left", expand=True, fill="x", padx=3)
        self.servicio.insert(0, "ID Servicio")

        self.cantidad = ttk.Entry(detalle, width=10)
        self.cantidad.pack(side="left", padx=3)
        self.cantidad.insert(0, "Cantidad")

        self.observacion_detalle = ttk.Entry(detalle)
        self.observacion_detalle.pack(
            side="left", expand=True, fill="x", padx=3
        )
        self.observacion_detalle.insert(0, "Observación")

        ttk.Button(
            detalle, text="Agregar detalle",
            command=self.agregar_detalle
        ).pack(side="left", padx=3)

        ttk.Button(
            detalle, text="Quitar detalle",
            command=self.quitar_detalle
        ).pack(side="left", padx=3)

        self.tabla_detalles = ttk.Treeview(
            self.ventana,
            columns=("servicio", "cantidad", "observacion"),
            show="headings", height=4
        )

        for col, titulo in [
            ("servicio", "ID Servicio"),
            ("cantidad", "Cantidad"),
            ("observacion", "Observación")
        ]:
            self.tabla_detalles.heading(col, text=titulo)
            self.tabla_detalles.column(col, width=130)

        self.tabla_detalles.pack(fill="x", padx=10, pady=5)

        botones = ttk.Frame(self.ventana)
        botones.pack(pady=8)

        for texto, accion in [
            ("Listar", self.listar),
            ("Buscar", self.buscar),
            ("Insertar", self.insertar),
            ("Actualizar", self.actualizar),
            ("Eliminar", self.eliminar),
            ("Limpiar", self.limpiar)
        ]:
            ttk.Button(
                botones, text=texto, command=accion
            ).pack(side="left", padx=3)

        filtros = ttk.LabelFrame(
            self.ventana, text="Consulta por fechas"
        )
        filtros.pack(fill="x", padx=10, pady=5)

        ttk.Label(
            filtros, text="Desde (AAAA-MM-DD):"
        ).pack(side="left")

        self.fecha_inicio = ttk.Entry(filtros, width=13)
        self.fecha_inicio.pack(side="left", padx=5)

        ttk.Label(filtros, text="Hasta:").pack(side="left")

        self.fecha_fin = ttk.Entry(filtros, width=13)
        self.fecha_fin.pack(side="left", padx=5)

        ttk.Button(
            filtros, text="Consultar",
            command=self.filtrar_fechas
        ).pack(side="left", padx=5)

        self.tabla = ttk.Treeview(
            self.ventana, show="headings"
        )
        self.tabla.pack(
            fill="both", expand=True, padx=10, pady=5
        )
        self.tabla.bind(
            "<<TreeviewSelect>>", self.seleccionar
        )

        ttk.Label(
            self.ventana,
            text="DETALLES DE LA ORDEN SELECCIONADA"
        ).pack(pady=3)

        self.tabla_consulta = ttk.Treeview(
            self.ventana,
            columns=("servicio", "cantidad", "precio", "subtotal"),
            show="headings", height=5
        )

        for col, titulo in [
            ("servicio", "Servicio"),
            ("cantidad", "Cantidad"),
            ("precio", "Valor unitario"),
            ("subtotal", "Subtotal")
        ]:
            self.tabla_consulta.heading(col, text=titulo)
            self.tabla_consulta.column(col, width=130)

        self.tabla_consulta.pack(
            fill="x", padx=10, pady=5
        )

        self.listar()

    def agregar_detalle(self):
        try:
            servicio = int(self.servicio.get())
            cantidad = int(self.cantidad.get())

            if servicio <= 0 or cantidad <= 0:
                raise ValueError

            observacion = self.observacion_detalle.get().strip()

            detalle = {
                "id_servicio": servicio,
                "cantidad": cantidad,
                "observacion": observacion
            }

            self.detalles.append(detalle)

            self.tabla_detalles.insert(
                "", "end",
                values=(servicio, cantidad, observacion)
            )

            self.servicio.delete(0, tk.END)
            self.cantidad.delete(0, tk.END)
            self.observacion_detalle.delete(0, tk.END)

        except ValueError:
            messagebox.showwarning(
                "Validación",
                "Ingresa un ID de servicio y una cantidad válidos."
            )

    def quitar_detalle(self):
        seleccion = self.tabla_detalles.selection()

        if not seleccion:
            messagebox.showwarning(
                "Aviso", "Selecciona un detalle."
            )
            return

        indice = self.tabla_detalles.index(seleccion[0])
        self.tabla_detalles.delete(seleccion[0])
        self.detalles.pop(indice)

    def mostrar(self, resultado, avisar=True):
        ok, datos, mensaje = resultado

        if not ok:
            messagebox.showerror("Error", mensaje)
            return False

        self.tabla.delete(*self.tabla.get_children())

        if datos and isinstance(datos[0], dict):
            columnas = list(datos[0].keys())
            self.tabla["columns"] = columnas

            for col in columnas:
                self.tabla.heading(col, text=col)
                self.tabla.column(col, width=120)

            for fila in datos:
                self.tabla.insert(
                    "", "end",
                    values=[fila.get(c, "") for c in columnas]
                )

        if avisar:
            messagebox.showinfo("Sistema", mensaje)

        return True

    def listar(self):
        self.mostrar(self.controller.listar())

    def buscar(self):
        termino = self.entradas["Observación"].get().strip()

        if not termino:
            messagebox.showwarning(
                "Buscar", "Escribe un término en Observación."
            )
            return

        self.mostrar(self.controller.buscar(termino))

    def filtrar_fechas(self):
        inicio = self.fecha_inicio.get().strip()
        fin = self.fecha_fin.get().strip()

        try:
            fecha_desde = date.fromisoformat(inicio)
            fecha_hasta = date.fromisoformat(fin)

            if fecha_desde > fecha_hasta:
                raise ValueError

            self.mostrar(
                self.controller.listar_por_fechas(inicio, fin)
            )

        except ValueError:
            messagebox.showwarning(
                "Fechas",
                "Usa AAAA-MM-DD y verifica que el rango sea correcto."
            )

    def insertar(self):
        try:
            paciente = int(self.entradas["ID Paciente"].get())
            medico = int(self.entradas["ID Médico"].get())

            if not self.detalles:
                messagebox.showwarning(
                    "Validación",
                    "Agrega al menos un detalle."
                )
                return

            resultado = self.controller.insertar_con_detalles(
                paciente,
                medico,
                self.detalles,
                self.entradas["Tipo de orden"].get().strip() or "Médica",
                self.entradas["Estado"].get().strip() or "Pendiente",
                self.entradas["Observación"].get().strip()
            )

            if self.mostrar(resultado):
                self.limpiar()
                self.listar()

        except ValueError:
            messagebox.showwarning(
                "Validación",
                "Los ID de paciente y médico deben ser números."
            )

    def actualizar(self):
        seleccionado = self.tabla.selection()

        if not seleccionado:
            messagebox.showwarning(
                "Aviso", "Selecciona una orden."
            )
            return

        try:
            fila = self.tabla.item(seleccionado[0])["values"]
            id_val = int(fila[0])

            resultado = self.controller.actualizar(
                id_val,
                int(self.entradas["ID Paciente"].get()),
                int(self.entradas["ID Médico"].get()),
                self.entradas["Tipo de orden"].get().strip(),
                self.entradas["Estado"].get().strip(),
                self.entradas["Observación"].get().strip()
            )

            if self.mostrar(resultado):
                self.listar()

        except (ValueError, IndexError):
            messagebox.showwarning(
                "Validación", "Revisa los datos ingresados."
            )

    def eliminar(self):
        seleccionado = self.tabla.selection()

        if not seleccionado:
            messagebox.showwarning(
                "Aviso", "Selecciona una orden."
            )
            return

        fila = self.tabla.item(seleccionado[0])["values"]

        if messagebox.askyesno(
            "Confirmar", "¿Eliminar esta orden?"
        ):
            if self.mostrar(
                self.controller.eliminar(fila[0])
            ):
                self.listar()

    def seleccionar(self, evento=None):
        seleccionado = self.tabla.selection()

        if not seleccionado:
            return

        fila = self.tabla.item(seleccionado[0])["values"]
        columnas = list(self.tabla["columns"])

        equivalencias = {
            "ID Paciente": "id_paciente",
            "ID Médico": "id_medico",
            "Tipo de orden": "tipo_orden",
            "Estado": "estado",
            "Observación": "observacion"
        }

        for campo, entrada in self.entradas.items():
            columna = equivalencias[campo]

            if columna in columnas:
                entrada.delete(0, tk.END)
                entrada.insert(
                    0, fila[columnas.index(columna)]
                )

        if "id_orden" in columnas:
            id_orden = fila[columnas.index("id_orden")]
            self.cargar_detalles(id_orden)

    def cargar_detalles(self, id_orden):
        self.tabla_consulta.delete(
            *self.tabla_consulta.get_children()
        )

        try:
            ok, datos, mensaje = self.controller.obtener_detalles(
                id_orden
            )

            if not ok:
                messagebox.showerror("Detalles", mensaje)
                return

            for detalle in datos:
                self.tabla_consulta.insert(
                    "", "end",
                    values=(
                        detalle.get(
                            "servicio",
                            detalle.get("id_servicio", "")
                        ),
                        detalle.get("cantidad", ""),
                        detalle.get(
                            "precio_unitario",
                            detalle.get("precio", "")
                        ),
                        detalle.get("subtotal", "")
                    )
                )

        except Exception as e:
            messagebox.showerror(
                "Detalles", str(e)
            )

    def limpiar(self):
        for entrada in self.entradas.values():
            entrada.delete(0, tk.END)

        self.detalles.clear()

        self.tabla_detalles.delete(
            *self.tabla_detalles.get_children()
        )

        self.tabla_consulta.delete(
            *self.tabla_consulta.get_children()
        )


import tkinter as tk
from tkinter import ttk, messagebox
from views.base_view import BaseView
from controllers.orden_controller import OrdenController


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

        self.tabla_detalles = ttk.Treeview(
            self.ventana,
            columns=("servicio", "cantidad", "observacion"),
            show="headings",
            height=4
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

        self.tabla = ttk.Treeview(self.ventana, show="headings")
        self.tabla.pack(fill="both", expand=True, padx=10, pady=10)
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar)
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
                "Validación", "Ingresa un servicio y una cantidad válidos."
            )

    def mostrar(self, resultado):
        ok, datos, mensaje = resultado

        if not ok:
            messagebox.showerror("Error", mensaje)
            return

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

        messagebox.showinfo("Sistema", mensaje)

    def listar(self):
        self.mostrar(self.controller.listar())

    def buscar(self):
        self.mostrar(
            self.controller.buscar(
                self.entradas["Observación"].get().strip()
            )
        )

    def insertar(self):
        try:
            paciente = int(self.entradas["ID Paciente"].get())
            medico = int(self.entradas["ID Médico"].get())
            tipo = self.entradas["Tipo de orden"].get().strip() or "Médica"
            estado = self.entradas["Estado"].get().strip() or "Pendiente"
            observacion = self.entradas["Observación"].get().strip()

            if not self.detalles:
                messagebox.showwarning(
                    "Validación", "Agrega al menos un detalle."
                )
                return

            resultado = self.controller.insertar_con_detalles(
                paciente, medico, self.detalles,
                tipo, estado, observacion
            )

            self.mostrar(resultado)

            if resultado[0]:
                self.limpiar()
                self.listar()

        except ValueError:
            messagebox.showwarning(
                "Validación", "Los IDs deben ser números enteros."
            )

    def actualizar(self):
        seleccionado = self.tabla.selection()
        if not seleccionado:
            messagebox.showwarning("Aviso", "Selecciona una orden.")
            return

        try:
            id_val = self.tabla.item(seleccionado[0])["values"][0]
            paciente = int(self.entradas["ID Paciente"].get())
            medico = int(self.entradas["ID Médico"].get())

            resultado = self.controller.actualizar(
                int(id_val), paciente, medico,
                self.entradas["Tipo de orden"].get() or "Médica",
                self.entradas["Estado"].get() or "Pendiente",
                self.entradas["Observación"].get()
            )

            self.mostrar(resultado)
            self.listar()

        except (ValueError, IndexError):
            messagebox.showwarning(
                "Validación", "Revisa los datos ingresados."
            )

    def eliminar(self):
        seleccionado = self.tabla.selection()
        if not seleccionado:
            messagebox.showwarning("Aviso", "Selecciona una orden.")
            return

        id_val = self.tabla.item(seleccionado[0])["values"][0]

        if messagebox.askyesno("Confirmar", "¿Eliminar esta orden?"):
            self.mostrar(self.controller.eliminar(id_val))
            self.listar()

    def seleccionar(self, evento=None):
        seleccionado = self.tabla.selection()
        if not seleccionado:
            return

        fila = self.tabla.item(seleccionado[0])["values"]
        columnas = self.tabla["columns"]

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
                entrada.insert(0, fila[columnas.index(columna)])

    def limpiar(self):
        for entrada in self.entradas.values():
            entrada.delete(0, tk.END)

        self.detalles.clear()
        self.tabla_detalles.delete(*self.tabla_detalles.get_children())

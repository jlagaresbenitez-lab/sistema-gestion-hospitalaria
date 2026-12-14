
import tkinter as tk
from tkinter import ttk, messagebox

from views.base_view import BaseView
from controllers.detalle_orden_controller import DetalleOrdenController


class DetalleOrdenView(BaseView):

    def __init__(self, parent, controller=None):
        super().__init__(parent, "Detalles de órdenes")
        self.controller = controller or DetalleOrdenController()
        self.crear_interfaz()

    def crear_interfaz(self):
        self.crear_titulo("GESTIÓN DE DETALLES DE ÓRDENES")
        self.entradas = {}

        for campo in [
            "ID Orden", "ID Servicio", "Cantidad", "Observación"
        ]:
            fila = ttk.Frame(self.ventana)
            fila.pack(fill="x", padx=10, pady=3)

            ttk.Label(
                fila, text=campo, width=18
            ).pack(side="left")

            entrada = ttk.Entry(fila)
            entrada.pack(side="left", fill="x", expand=True)
            self.entradas[campo] = entrada

        botones = ttk.Frame(self.ventana)
        botones.pack(pady=10)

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

        self.tabla = ttk.Treeview(
            self.ventana, show="headings"
        )
        self.tabla.pack(
            fill="both", expand=True, padx=10, pady=10
        )
        self.tabla.bind(
            "<<TreeviewSelect>>", self.seleccionar
        )

        self.listar()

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
                "Buscar", "Escribe una observación para buscar."
            )
            return

        self.mostrar(self.controller.buscar(termino))

    def insertar(self):
        try:
            orden = int(self.entradas["ID Orden"].get())
            servicio = int(self.entradas["ID Servicio"].get())
            cantidad = int(self.entradas["Cantidad"].get() or "1")
            observacion = self.entradas["Observación"].get().strip()

            if orden <= 0 or servicio <= 0 or cantidad <= 0:
                raise ValueError

            resultado = self.controller.insertar(
                orden, servicio, cantidad, observacion
            )

            if self.mostrar(resultado):
                self.limpiar()
                self.listar()

        except ValueError:
            messagebox.showwarning(
                "Validación",
                "Los IDs y la cantidad deben ser números positivos."
            )

    def actualizar(self):
        seleccionado = self.tabla.selection()

        if not seleccionado:
            messagebox.showwarning(
                "Aviso", "Selecciona un detalle."
            )
            return

        try:
            id_val = self.tabla.item(
                seleccionado[0]
            )["values"][0]

            orden = int(self.entradas["ID Orden"].get())
            servicio = int(self.entradas["ID Servicio"].get())
            cantidad = int(self.entradas["Cantidad"].get() or "1")
            observacion = self.entradas["Observación"].get().strip()

            if orden <= 0 or servicio <= 0 or cantidad <= 0:
                raise ValueError

            resultado = self.controller.actualizar(
                int(id_val), orden, servicio, cantidad, observacion
            )

            if self.mostrar(resultado):
                self.listar()

        except ValueError:
            messagebox.showwarning(
                "Validación", "Revisa los IDs y la cantidad."
            )

    def eliminar(self):
        seleccionado = self.tabla.selection()

        if not seleccionado:
            messagebox.showwarning(
                "Aviso", "Selecciona un detalle."
            )
            return

        id_val = self.tabla.item(
            seleccionado[0]
        )["values"][0]

        if messagebox.askyesno(
            "Confirmar", "¿Eliminar este detalle?"
        ):
            if self.mostrar(self.controller.eliminar(id_val)):
                self.listar()

    def seleccionar(self, evento=None):
        seleccionado = self.tabla.selection()

        if not seleccionado:
            return

        fila = self.tabla.item(
            seleccionado[0]
        )["values"]

        columnas = list(self.tabla["columns"])

        equivalencias = {
            "ID Orden": "id_orden",
            "ID Servicio": "id_servicio",
            "Cantidad": "cantidad",
            "Observación": "observacion"
        }

        for campo, entrada in self.entradas.items():
            columna = equivalencias[campo]

            if columna in columnas:
                entrada.delete(0, tk.END)
                entrada.insert(
                    0, fila[columnas.index(columna)]
                )

    def limpiar(self):
        for entrada in self.entradas.values():
            entrada.delete(0, tk.END)

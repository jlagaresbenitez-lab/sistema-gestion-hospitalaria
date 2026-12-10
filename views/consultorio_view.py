
import tkinter as tk
from tkinter import ttk, messagebox
from views.base_view import BaseView
from controllers.consultorio_controller import ConsultorioController


class ConsultorioView(BaseView):

    def __init__(self, parent, controller=None):
        super().__init__(parent, "Consultorios")
        self.controller = controller or ConsultorioController()
        self.crear_interfaz()

    def crear_interfaz(self):
        self.crear_titulo("GESTIÓN DE CONSULTORIOS")

        self.entradas = {}
        for campo in ["Número", "Piso", "Especialidad", "Estado"]:
            fila = ttk.Frame(self.ventana)
            fila.pack(fill="x", padx=10, pady=3)
            ttk.Label(fila, text=campo, width=18).pack(side="left")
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
            ttk.Button(botones, text=texto, command=accion).pack(side="left", padx=3)

        self.tabla = ttk.Treeview(self.ventana, show="headings")
        self.tabla.pack(fill="both", expand=True, padx=10, pady=10)
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar)

        self.listar()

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
                self.tabla.insert("", "end", values=[fila.get(c, "") for c in columnas])

        messagebox.showinfo("Sistema", mensaje)

    def listar(self):
        self.mostrar(self.controller.listar())

    def buscar(self):
        texto = self.entradas["Número"].get().strip()
        self.mostrar(self.controller.buscar(texto))

    def insertar(self):
        numero, piso, especialidad, estado = [
            e.get().strip() for e in self.entradas.values()
        ]
        if not numero or not piso or not especialidad:
            messagebox.showwarning("Validación", "Completa los campos obligatorios.")
            return

        self.mostrar(self.controller.insertar(numero, piso, especialidad, estado or "Disponible"))
        self.listar()

    def actualizar(self):
        seleccionado = self.tabla.selection()
        if not seleccionado:
            messagebox.showwarning("Aviso", "Selecciona un consultorio.")
            return

        try:
            id_val = self.tabla.item(seleccionado[0])["values"][0]
            numero, piso, especialidad, estado = [
                e.get().strip() for e in self.entradas.values()
            ]
            self.mostrar(self.controller.actualizar(
                id_val, numero, piso, especialidad, estado or "Disponible"
            ))
            self.listar()
        except (ValueError, IndexError):
            messagebox.showwarning("Validación", "Revisa los datos ingresados.")

    def eliminar(self):
        seleccionado = self.tabla.selection()
        if not seleccionado:
            messagebox.showwarning("Aviso", "Selecciona un consultorio.")
            return

        id_val = self.tabla.item(seleccionado[0])["values"][0]
        if messagebox.askyesno("Confirmar", "¿Eliminar este consultorio?"):
            self.mostrar(self.controller.eliminar(id_val))
            self.listar()

    def seleccionar(self, evento=None):
        seleccionado = self.tabla.selection()
        if not seleccionado:
            return

        fila = self.tabla.item(seleccionado[0])["values"]
        columnas = self.tabla["columns"]

        for campo, entrada in self.entradas.items():
            nombre = campo.lower()
            if nombre in columnas:
                entrada.delete(0, tk.END)
                entrada.insert(0, fila[columnas.index(nombre)])

    def limpiar(self):
        for entrada in self.entradas.values():
            entrada.delete(0, tk.END)

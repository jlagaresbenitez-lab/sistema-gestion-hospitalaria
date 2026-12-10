
import tkinter as tk
from tkinter import ttk


class BaseView:
    """Ventana base para los módulos del sistema hospitalario."""

    def __init__(self, parent, titulo="Sistema Hospitalario"):
        self.parent = parent
        self.ventana = ttk.Frame(parent)
        self.titulo = titulo

    def crear_titulo(self, texto):
        titulo = ttk.Label(
            self.ventana,
            text=texto,
            font=("Arial", 16, "bold")
        )
        titulo.pack(pady=10)
        return titulo

    def mostrar(self):
        self.ventana.pack(fill="both", expand=True)

    def limpiar_contenedor(self):
        for widget in self.ventana.winfo_children():
            widget.destroy()

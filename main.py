
import tkinter as tk
from tkinter import ttk, messagebox
import importlib
import traceback


MODULOS = [
    ("Médicos", "medico_view", "MedicoView"),
    ("Consultorios", "consultorio_view", "ConsultorioView"),
    ("Medicamentos", "medicamento_view", "MedicamentoView"),
    ("Citas", "cita_view", "CitaView"),
    ("Órdenes", "orden_view", "OrdenView"),
    ("Detalles de órdenes", "detalle_orden_view", "DetalleOrdenView"),
]


def obtener_widget(vista):
    for atributo in ("ventana", "frame", "contenedor"):
        widget = getattr(vista, atributo, None)
        if isinstance(widget, tk.Misc):
            return widget

    if isinstance(vista, tk.Misc):
        return vista

    raise AttributeError("La vista no contiene un Frame válido.")


def cargar_modulos(pestañas, ventana):
    errores = []

    for nombre, archivo, clase_nombre in MODULOS:
        try:
            print(f"Cargando módulo: {nombre}", flush=True)

            modulo = importlib.import_module(f"views.{archivo}")

            clase = getattr(modulo, clase_nombre, None)

            if clase is None:
                clase = getattr(modulo, archivo, None)

            if clase is None:
                raise AttributeError(
                    f"No se encontró la clase {clase_nombre} ni {archivo}."
                )

            vista = clase(pestañas)
            widget = obtener_widget(vista)
            pestañas.add(widget, text=nombre)

            ventana.update_idletasks()

        except Exception as error:
            errores.append(f"{nombre}: {error}")
            print(traceback.format_exc(), flush=True)

    if not pestañas.tabs():
        diagnostico = ttk.Frame(pestañas)
        pestañas.add(diagnostico, text="Diagnóstico")

        texto = tk.Text(diagnostico, wrap="word")
        texto.pack(fill="both", expand=True, padx=10, pady=10)

        texto.insert("1.0", "\n\n".join(errores))
        texto.configure(state="disabled")

        messagebox.showerror(
            "Error",
            "No se pudo cargar ninguna vista. Revisa Diagnóstico."
        )

    elif errores:
        messagebox.showwarning(
            "Aviso",
            "Algunas vistas no pudieron cargarse. Revisa la consola."
        )


def main():
    ventana = tk.Tk()
    ventana.title("Sistema de Gestión Hospitalaria")
    ventana.geometry("1100x700")
    ventana.minsize(850, 550)

    encabezado = ttk.Label(
        ventana,
        text="SISTEMA DE GESTIÓN HOSPITALARIA",
        font=("Arial", 18, "bold")
    )
    encabezado.pack(pady=12)

    pestañas = ttk.Notebook(ventana)
    pestañas.pack(fill="both", expand=True, padx=10, pady=10)

    ventana.update()
    ventana.after(100, lambda: cargar_modulos(pestañas, ventana))

    ventana.mainloop()


if __name__ == "__main__":
    main()


import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import importlib
import traceback

from models.modelos_7 import UsuarioModelo, DatabaseConnection


MODULOS = [
    ("Médicos", "medico_view", "MedicoView"),
    ("Consultorios", "consultorio_view", "ConsultorioView"),
    ("Medicamentos", "medicamento_view", "MedicamentoView"),
    ("Citas", "cita_view", "CitaView"),
    ("Órdenes", "orden_view", "OrdenView"),
    ("Detalles de órdenes", "detalle_orden_view", "DetalleOrdenView")
]

MODULOS_EMPLEADO = ["Citas", "Órdenes", "Detalles de órdenes"]

TABLAS = [
    "citas", "consultorios", "medicamentos",
    "medicos", "ordenes", "detalle_orden"
]


def obtener_widget(vista):
    for atributo in ("ventana", "frame", "contenedor"):
        widget = getattr(vista, atributo, None)
        if isinstance(widget, tk.Misc):
            return widget
    if isinstance(vista, tk.Misc):
        return vista
    raise AttributeError("La vista no contiene un Frame válido.")


def cargar_modulos(pestanas, rol):
    for nombre, archivo, clase in MODULOS:
        if rol == "Empleado" and nombre not in MODULOS_EMPLEADO:
            continue
        try:
            modulo = importlib.import_module(f"views.{archivo}")
            vista = getattr(modulo, clase)(pestanas)
            pestanas.add(obtener_widget(vista), text=nombre)
        except Exception:
            print(f"Error al cargar {nombre}:")
            print(traceback.format_exc())


def obtener_datos(tabla):
    if tabla not in TABLAS:
        raise ValueError("Tabla no permitida.")

    conexion = cursor = None
    try:
        conexion = DatabaseConnection().conectar()
        cursor = conexion.cursor(dictionary=True)
        cursor.execute(f"SELECT * FROM {tabla}")
        return [c[0] for c in cursor.description], cursor.fetchall()
    finally:
        if cursor:
            cursor.close()
        if conexion and conexion.is_connected():
            conexion.close()


def exportar(tabla, formato):
    try:
        columnas, filas = obtener_datos(tabla)
        extension = ".xlsx" if formato == "Excel" else ".pdf"

        ruta = filedialog.asksaveasfilename(
            defaultextension=extension,
            filetypes=[(formato, "*" + extension)],
            initialfile=f"reporte_{tabla}{extension}"
        )
        if not ruta:
            return

        if formato == "Excel":
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill

            libro = Workbook()
            hoja = libro.active
            hoja.title = "Reporte"
            hoja.append(columnas)

            for fila in filas:
                hoja.append([fila.get(c) for c in columnas])

            for celda in hoja[1]:
                celda.font = Font(bold=True, color="FFFFFF")
                celda.fill = PatternFill(
                    start_color="1F4E78",
                    end_color="1F4E78",
                    fill_type="solid"
                )

            hoja.freeze_panes = "A2"
            hoja.auto_filter.ref = hoja.dimensions
            for columna in hoja.columns:
                letra = columna[0].column_letter
                hoja.column_dimensions[letra].width = min(
                    max(len(str(c.value or "")) for c in columna) + 3, 35
                )
            libro.save(ruta)

        else:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4, landscape
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
            from xml.sax.saxutils import escape

            datos = [columnas]
            datos += [
                [escape(str(f.get(c) or "")) for c in columnas]
                for f in filas
            ]

            tabla_pdf = Table(datos, repeatRows=1)
            tabla_pdf.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.white, colors.lightgrey])
            ]))

            documento = SimpleDocTemplate(
                ruta, pagesize=landscape(A4)
            )
            documento.build([tabla_pdf])

        messagebox.showinfo("Reporte", f"Reporte {formato} generado.")

    except Exception as e:
        messagebox.showerror("Error al exportar", str(e))


def abrir_reportes(ventana):
    dialogo = tk.Toplevel(ventana)
    dialogo.title("Reportes")
    dialogo.geometry("320x200")

    ttk.Label(dialogo, text="Seleccione una tabla").pack(pady=10)
    tabla = ttk.Combobox(dialogo, values=TABLAS, state="readonly")
    tabla.pack(pady=10)
    tabla.current(0)

    for formato in ("Excel", "PDF"):
        ttk.Button(
            dialogo,
            text=f"Exportar a {formato}",
            command=lambda f=formato: exportar(tabla.get(), f)
        ).pack(pady=5)


def crear_usuario(ventana):
    dialogo = tk.Toplevel(ventana)
    dialogo.title("Crear usuario")
    dialogo.geometry("330x330")

    campos = {}
    for nombre in ("Nombre", "Usuario", "Contraseña"):
        ttk.Label(dialogo, text=nombre).pack()
        entrada = ttk.Entry(
            dialogo, show="*" if nombre == "Contraseña" else ""
        )
        entrada.pack(pady=4)
        campos[nombre] = entrada

    ttk.Label(dialogo, text="Rol").pack()
    rol = ttk.Combobox(
        dialogo,
        values=["Administrador", "Empleado"],
        state="readonly"
    )
    rol.pack(pady=5)
    rol.set("Empleado")

    def guardar():
        try:
            UsuarioModelo().crear_usuario(
                campos["Nombre"].get(),
                campos["Usuario"].get(),
                campos["Contraseña"].get(),
                rol.get()
            )
            messagebox.showinfo("Usuarios", "Usuario creado correctamente.")
            dialogo.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    ttk.Button(dialogo, text="Guardar", command=guardar).pack(pady=15)


def mostrar_sistema(ventana, usuario):
    for w in ventana.winfo_children():
        w.destroy()

    rol = usuario.get("rol", "Empleado")
    ventana.title("Sistema de Gestión Hospitalaria")
    ventana.geometry("1100x700")

    ttk.Label(
        ventana,
        text="SISTEMA DE GESTIÓN HOSPITALARIA",
        font=("Arial", 18, "bold")
    ).pack(pady=10)

    ttk.Label(
        ventana,
        text=f"Usuario: {usuario.get('usuario', '')} | Rol: {rol}"
    ).pack()

    barra = ttk.Frame(ventana)
    barra.pack(fill="x", padx=10, pady=8)

    if rol == "Administrador":
        ttk.Button(
            barra, text="Reportes PDF / Excel",
            command=lambda: abrir_reportes(ventana)
        ).pack(side="left", padx=5)

        ttk.Button(
            barra, text="Crear usuario",
            command=lambda: crear_usuario(ventana)
        ).pack(side="left", padx=5)

    ttk.Button(
        barra, text="Cerrar sesión",
        command=lambda: iniciar_sesion(ventana)
    ).pack(side="right", padx=5)

    pestanas = ttk.Notebook(ventana)
    pestanas.pack(fill="both", expand=True, padx=10, pady=10)
    cargar_modulos(pestanas, rol)


def iniciar_sesion(ventana):
    for w in ventana.winfo_children():
        w.destroy()

    ventana.title("Inicio de sesión")
    ventana.geometry("350x300")
    ventana.resizable(False, False)

    ttk.Label(
        ventana, text="INICIO DE SESIÓN",
        font=("Arial", 16, "bold")
    ).pack(pady=20)

    ttk.Label(ventana, text="Usuario").pack()
    usuario = ttk.Entry(ventana, width=30)
    usuario.pack(pady=5)

    ttk.Label(ventana, text="Contraseña").pack()
    password = ttk.Entry(ventana, width=30, show="*")
    password.pack(pady=5)

    def validar():
        try:
            resultado = UsuarioModelo().autenticar(
                usuario.get().strip(), password.get()
            )
            if resultado:
                mostrar_sistema(ventana, resultado)
            else:
                messagebox.showerror(
                    "Acceso denegado",
                    "Usuario o contraseña incorrectos."
                )
        except Exception:
            messagebox.showerror(
                "Sin conexión",
                "No se puede iniciar sesión porque MySQL está desconectado."
            )

    ttk.Button(
        ventana, text="Ingresar", command=validar
    ).pack(pady=15)

    usuario.focus()


def main():
    ventana = tk.Tk()
    iniciar_sesion(ventana)
    ventana.mainloop()


if __name__ == "__main__":
    main()

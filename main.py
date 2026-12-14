
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import importlib
import traceback
from datetime import datetime
from xml.sax.saxutils import escape

from models.modelos_7 import UsuarioModelo
from models.database import DatabaseConnection


MODULOS = [
    ("Médicos", "medico_view", "MedicoView"),
    ("Consultorios", "consultorio_view", "ConsultorioView"),
    ("Medicamentos", "medicamento_view", "MedicamentoView"),
    ("Citas", "cita_view", "CitaView"),
    ("Órdenes", "orden_view", "OrdenView"),
    ("Detalles de órdenes", "detalle_orden_view", "DetalleOrdenView"),
    ("Entidades", "entidad_view", "EntidadView")
]

MODULOS_EMPLEADO = ["Citas", "Órdenes", "Detalles de órdenes"]

TABLAS = [
    "citas", "consultorios", "medicamentos", "medicos",
    "ordenes", "detalle_orden", "entidades"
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


def obtener_datos(tabla, inicio=None, fin=None):
    if tabla not in TABLAS:
        raise ValueError("Tabla no permitida.")

    conexion = cursor = None

    try:
        conexion = DatabaseConnection().conectar()
        cursor = conexion.cursor(dictionary=True)

        if tabla == "ordenes" and inicio and fin:
            cursor.execute(
                "SELECT * FROM ordenes WHERE DATE(fecha) BETWEEN %s AND %s",
                (inicio, fin)
            )
        else:
            cursor.execute(f"SELECT * FROM {tabla}")

        columnas = [col[0] for col in cursor.description]
        return columnas, cursor.fetchall()

    finally:
        if cursor:
            cursor.close()
        if conexion and conexion.is_connected():
            conexion.close()


def exportar_pdf(ruta, tabla, columnas, filas):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    )

    documento = SimpleDocTemplate(
        ruta,
        pagesize=landscape(A4),
        rightMargin=30,
        leftMargin=30,
        topMargin=35,
        bottomMargin=35
    )

    estilos = getSampleStyleSheet()

    titulo = ParagraphStyle(
        "TituloReporte",
        parent=estilos["Title"],
        alignment=TA_CENTER,
        fontSize=16,
        spaceAfter=12
    )

    celda = ParagraphStyle(
        "CeldaReporte",
        parent=estilos["BodyText"],
        fontSize=7,
        leading=9
    )

    encabezado = ParagraphStyle(
        "EncabezadoReporte",
        parent=celda,
        textColor=colors.white,
        alignment=TA_CENTER
    )

    datos = [[
        Paragraph(f"<b>{escape(str(c))}</b>", encabezado)
        for c in columnas
    ]]

    for fila in filas:
        datos.append([
            Paragraph(
                escape(str(fila.get(col) if fila.get(col) is not None else "")),
                celda
            )
            for col in columnas
        ])

    ancho = documento.width / len(columnas)

    tabla_pdf = Table(
        datos,
        colWidths=[ancho] * len(columnas),
        repeatRows=1
    )

    tabla_pdf.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#24476B")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#EAF0F6")]),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
    ]))

    elementos = [
        Paragraph(
            f"REPORTE DE {escape(tabla.replace('_', ' ').upper())}",
            titulo
        ),
        Paragraph(
            f"Fecha de generación: {datetime.now():%d/%m/%Y %H:%M}",
            estilos["Normal"]
        ),
        Paragraph(
            f"Total de registros: {len(filas)}",
            estilos["Normal"]
        ),
        Spacer(1, 15),
        tabla_pdf
    ]

    def pie_pagina(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.drawRightString(
            doc.pagesize[0] - 30,
            18,
            f"Página {doc.page}"
        )
        canvas.restoreState()

    documento.build(
        elementos,
        onFirstPage=pie_pagina,
        onLaterPages=pie_pagina
    )


def exportar_excel(ruta, tabla, columnas, filas):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter

    libro = Workbook()
    hoja = libro.active
    hoja.title = "Reporte"

    ultima_columna = max(len(columnas), 1)
    letra_final = get_column_letter(ultima_columna)

    hoja.merge_cells(f"A1:{letra_final}1")
    hoja["A1"] = (
        f"REPORTE DE {tabla.replace('_', ' ').upper()}"
    )
    hoja["A1"].font = Font(bold=True, size=14, color="FFFFFF")
    hoja["A1"].fill = PatternFill(
        start_color="24476B",
        end_color="24476B",
        fill_type="solid"
    )
    hoja["A1"].alignment = Alignment(horizontal="center")

    hoja.merge_cells(f"A2:{letra_final}2")
    hoja["A2"] = (
        f"Fecha de generación: {datetime.now():%d/%m/%Y %H:%M}"
    )

    hoja.merge_cells(f"A3:{letra_final}3")
    hoja["A3"] = f"Total de registros: {len(filas)}"

    fila_encabezado = 5

    for numero, nombre in enumerate(columnas, 1):
        celda = hoja.cell(fila_encabezado, numero, nombre)
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = PatternFill(
            start_color="1F4E78",
            end_color="1F4E78",
            fill_type="solid"
        )
        celda.alignment = Alignment(horizontal="center")

    for numero_fila, fila in enumerate(filas, fila_encabezado + 1):
        for numero_columna, nombre in enumerate(columnas, 1):
            hoja.cell(
                numero_fila,
                numero_columna,
                fila.get(nombre)
            )

    hoja.freeze_panes = "A6"

    if columnas:
        hoja.auto_filter.ref = (
            f"A5:{letra_final}{hoja.max_row}"
        )

    for numero, columna in enumerate(hoja.columns, 1):
        ancho = max(
            len(str(c.value or "")) for c in columna
        ) + 3

        hoja.column_dimensions[
            get_column_letter(numero)
        ].width = min(ancho, 35)

    libro.save(ruta)


def exportar(tabla, formato, inicio=None, fin=None):
    try:
        columnas, filas = obtener_datos(tabla, inicio, fin)

        if not columnas:
            raise ValueError("La consulta no devolvió columnas.")

        extension = ".xlsx" if formato == "Excel" else ".pdf"

        ruta = filedialog.asksaveasfilename(
            defaultextension=extension,
            filetypes=[(formato, "*" + extension)],
            initialfile=f"reporte_{tabla}{extension}"
        )

        if not ruta:
            return

        if formato == "Excel":
            exportar_excel(ruta, tabla, columnas, filas)
        else:
            exportar_pdf(ruta, tabla, columnas, filas)

        messagebox.showinfo(
            "Reporte",
            f"Reporte {formato} generado correctamente.\n"
            f"Total de registros: {len(filas)}"
        )

    except Exception as e:
        messagebox.showerror("Error al exportar", str(e))


def abrir_reportes(ventana):
    dialogo = tk.Toplevel(ventana)
    dialogo.title("Reportes PDF y Excel")
    dialogo.geometry("350x300")
    dialogo.resizable(False, False)

    ttk.Label(dialogo, text="Seleccione una tabla").pack(pady=8)

    tabla = ttk.Combobox(
        dialogo,
        values=TABLAS,
        state="readonly"
    )
    tabla.pack(pady=5)
    tabla.current(0)

    ttk.Label(dialogo, text="Fecha inicial (solo órdenes)").pack()
    inicio = ttk.Entry(dialogo)
    inicio.pack(pady=5)
    inicio.insert(0, "2026-01-01")

    ttk.Label(dialogo, text="Fecha final (solo órdenes)").pack()
    fin = ttk.Entry(dialogo)
    fin.pack(pady=5)
    fin.insert(0, "2026-12-31")

    def generar(formato):
        if tabla.get() == "ordenes":
            desde = inicio.get().strip()
            hasta = fin.get().strip()

            try:
                fecha_inicio = datetime.strptime(
                    desde, "%Y-%m-%d"
                ).date()

                fecha_fin = datetime.strptime(
                    hasta, "%Y-%m-%d"
                ).date()

                if fecha_inicio > fecha_fin:
                    raise ValueError(
                        "La fecha inicial no puede ser posterior a la final."
                    )

            except ValueError as error:
                messagebox.showwarning(
                    "Fechas",
                    f"Ingrese fechas válidas con formato AAAA-MM-DD.\n{error}"
                )
                return

            exportar(tabla.get(), formato, desde, hasta)
        else:
            exportar(tabla.get(), formato)

    for formato in ("Excel", "PDF"):
        ttk.Button(
            dialogo,
            text=f"Exportar a {formato}",
            command=lambda f=formato: generar(f)
        ).pack(pady=5)


def crear_usuario(ventana):
    dialogo = tk.Toplevel(ventana)
    dialogo.title("Crear usuario")
    dialogo.geometry("330x330")

    campos = {}

    for nombre in ("Nombre", "Usuario", "Contraseña"):
        ttk.Label(dialogo, text=nombre).pack()

        entrada = ttk.Entry(
            dialogo,
            show="*" if nombre == "Contraseña" else ""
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

            messagebox.showinfo(
                "Usuarios",
                "Usuario creado correctamente."
            )
            dialogo.destroy()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    ttk.Button(
        dialogo,
        text="Guardar",
        command=guardar
    ).pack(pady=15)


def crear_primer_administrador(ventana):
    for widget in ventana.winfo_children():
        widget.destroy()

    ventana.title("Crear administrador")
    ventana.geometry("350x370")
    ventana.resizable(False, False)

    ttk.Label(
        ventana,
        text="REGISTRO DEL ADMINISTRADOR",
        font=("Arial", 14, "bold")
    ).pack(pady=15)

    campos = {}

    for nombre in ("Nombre", "Usuario", "Contraseña"):
        ttk.Label(ventana, text=nombre).pack()

        entrada = ttk.Entry(
            ventana,
            width=30,
            show="*" if nombre == "Contraseña" else ""
        )
        entrada.pack(pady=6)
        campos[nombre] = entrada

    def guardar():
        try:
            UsuarioModelo().crear_usuario(
                campos["Nombre"].get(),
                campos["Usuario"].get(),
                campos["Contraseña"].get(),
                "Administrador"
            )

            messagebox.showinfo(
                "Registro",
                "Administrador creado correctamente."
            )
            iniciar_sesion(ventana)

        except Exception as e:
            messagebox.showerror("Error", str(e))

    ttk.Button(
        ventana,
        text="Crear administrador",
        command=guardar
    ).pack(pady=20)


def mostrar_sistema(ventana, usuario):
    for widget in ventana.winfo_children():
        widget.destroy()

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
            barra,
            text="Reportes PDF / Excel",
            command=lambda: abrir_reportes(ventana)
        ).pack(side="left", padx=5)

        ttk.Button(
            barra,
            text="Crear usuario",
            command=lambda: crear_usuario(ventana)
        ).pack(side="left", padx=5)

    ttk.Button(
        barra,
        text="Cerrar sesión",
        command=lambda: iniciar_sesion(ventana)
    ).pack(side="right", padx=5)

    pestanas = ttk.Notebook(ventana)
    pestanas.pack(fill="both", expand=True, padx=10, pady=10)

    cargar_modulos(pestanas, rol)


def iniciar_sesion(ventana):
    for widget in ventana.winfo_children():
        widget.destroy()

    ventana.title("Inicio de sesión")
    ventana.geometry("350x300")
    ventana.resizable(False, False)

    ttk.Label(
        ventana,
        text="INICIO DE SESIÓN",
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
                usuario.get().strip(),
                password.get()
            )

            if resultado:
                mostrar_sistema(ventana, resultado)
            else:
                messagebox.showerror(
                    "Acceso denegado",
                    "Usuario o contraseña incorrectos."
                )

        except Exception as e:
            messagebox.showerror("Error de acceso", str(e))

    ttk.Button(
        ventana,
        text="Ingresar",
        command=validar
    ).pack(pady=15)

    usuario.focus()


def main():
    ventana = tk.Tk()

    try:
        if UsuarioModelo().contar_usuarios() == 0:
            crear_primer_administrador(ventana)
        else:
            iniciar_sesion(ventana)

    except Exception as e:
        messagebox.showerror(
            "Error de inicio",
            f"No se pudo iniciar el sistema:\n{e}"
        )
        ventana.destroy()
        return

    ventana.mainloop()


if __name__ == "__main__":
    main()

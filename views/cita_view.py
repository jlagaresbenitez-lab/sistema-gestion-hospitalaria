def seleccionar(self, evento=None):
    seleccionado = self.tabla.selection()
    if not seleccionado:
        return

    fila = self.tabla.item(seleccionado[0])["values"]
    columnas = self.tabla["columns"]

    equivalencias = {
        "ID Paciente": "id_paciente",
        "ID Médico": "id_medico",
        "ID Consultorio": "id_consultorio",
        "Motivo": "motivo"
    }

    for campo, entrada in self.entradas.items():
        columna = equivalencias[campo]
        if columna in columnas:
            entrada.delete(0, tk.END)
            entrada.insert(0, fila[columnas.index(columna)])
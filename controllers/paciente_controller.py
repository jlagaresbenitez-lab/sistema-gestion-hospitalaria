
from models.modelos_7 import PacienteModelo
from controllers.base_controller import BaseController


class PacienteController(BaseController):

    def __init__(self):
        super().__init__(PacienteModelo())

    def obtener(self, id_val):
        try:
            dato = self.modelo.obtener(id_val)
            return True, [dato] if dato else [], "Consulta realizada."
        except Exception as e:
            return False, [], str(e)

    def insertar(self, nombre, documento, telefono, correo):
        try:
            datos = {
                "nombre": nombre.strip(),
                "documento": documento.strip(),
                "telefono": telefono.strip(),
                "correo": correo.strip()
            }

            nuevo_id = self.modelo.insertar(datos)
            datos["id_paciente"] = nuevo_id

            return True, [datos], f"Paciente creado. ID: {nuevo_id}"
        except Exception as e:
            return False, [], str(e)

    def actualizar(self, id_val, nombre, documento, telefono, correo):
        try:
            datos = {
                "id_paciente": id_val,
                "nombre": nombre.strip(),
                "documento": documento.strip(),
                "telefono": telefono.strip(),
                "correo": correo.strip()
            }

            self.modelo.actualizar(datos)
            return True, [datos], "Paciente actualizado."
        except Exception as e:
            return False, [], str(e)

    def eliminar(self, id_val):
        try:
            self.modelo.eliminar(id_val)
            return True, [], "Paciente eliminado."
        except Exception as e:
            return False, [], str(e)

    def contar(self):
        try:
            total = self.modelo.contar()
            return True, [{"total_pacientes": total}], f"Total: {total}"
        except Exception as e:
            return False, [], str(e)

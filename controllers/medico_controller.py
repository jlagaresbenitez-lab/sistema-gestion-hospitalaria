
from models.modelos_7 import MedicoModelo
from controllers.base_controller import BaseController


class MedicoController(BaseController):

    def __init__(self):
        super().__init__(MedicoModelo())

    def obtener(self, id_val):
        try:
            dato = self.modelo.obtener(id_val)
            return True, [dato] if dato else [], "Consulta realizada."
        except Exception as e:
            return False, [], str(e)

    def insertar(self, nombre, especialidad, registro_medico="",
                 telefono="", estado="Activo"):
        try:
            datos = {
                "nombre": nombre.strip(),
                "especialidad": especialidad.strip(),
                "registro_medico": registro_medico.strip(),
                "telefono": telefono.strip(),
                "estado": estado
            }

            nuevo_id = self.modelo.insertar(datos)
            datos["id_medico"] = nuevo_id

            return True, [datos], f"Médico creado. ID: {nuevo_id}"

        except Exception as e:
            return False, [], str(e)

    def actualizar(self, id_val, nombre, especialidad, registro_medico="",
                   telefono="", estado="Activo"):
        try:
            datos = {
                "id_medico": id_val,
                "nombre": nombre.strip(),
                "especialidad": especialidad.strip(),
                "registro_medico": registro_medico.strip(),
                "telefono": telefono.strip(),
                "estado": estado
            }

            self.modelo.actualizar(datos)
            return True, [datos], "Médico actualizado."

        except Exception as e:
            return False, [], str(e)

    def eliminar(self, id_val):
        try:
            self.modelo.eliminar(id_val)
            return True, [], "Médico eliminado."
        except Exception as e:
            return False, [], str(e)

    def contar(self):
        try:
            total = self.modelo.contar()
            return True, [{"total_medicos": total}], f"Total: {total}"
        except Exception as e:
            return False, [], str(e)

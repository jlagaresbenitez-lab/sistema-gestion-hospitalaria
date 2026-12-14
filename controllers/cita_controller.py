
from models.modelos_7 import CitaModelo
from controllers.base_controller import BaseController


class CitaController(BaseController):

    def __init__(self):
        super().__init__(CitaModelo())

    def obtener(self, id_val):
        try:
            dato = self.modelo.obtener(id_val)
            return True, [dato] if dato else [], "Consulta realizada."
        except Exception as e:
            return False, [], str(e)

    def insertar(self, paciente, medico, consultorio, motivo):
        try:
            datos = {
                "id_paciente": paciente,
                "id_medico": medico,
                "id_consultorio": consultorio,
                "motivo": motivo
            }
            nuevo_id = self.modelo.insertar(datos)
            datos["id_cita"] = nuevo_id
            return True, [datos], f"Cita creada. ID: {nuevo_id}"
        except Exception as e:
            return False, [], str(e)

    def actualizar(self, id_val, paciente, medico, consultorio, motivo):
        try:
            datos = {
                "id_cita": id_val,
                "id_paciente": paciente,
                "id_medico": medico,
                "id_consultorio": consultorio,
                "motivo": motivo
            }
            self.modelo.actualizar(datos)
            return True, [datos], "Cita actualizada."
        except Exception as e:
            return False, [], str(e)

    def eliminar(self, id_val):
        try:
            self.modelo.eliminar(id_val)
            return True, [], "Cita eliminada."
        except Exception as e:
            return False, [], str(e)

    def contar(self):
        try:
            total = self.modelo.contar()
            return True, [{"total_citas": total}], f"Total: {total}"
        except Exception as e:
            return False, [], str(e)

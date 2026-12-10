
from models.modelos_7 import CitaModelo
from controllers.base_controller import BaseController

try:
    from models.cita import Cita
except ImportError:
    Cita = None


class CitaController(BaseController):

    def __init__(self):
        super().__init__(CitaModelo())

    def _crear_cita(self, paciente, medico, consultorio, motivo, id_cita=None):
        datos = {
            "id_paciente": paciente,
            "id_medico": medico,
            "id_consultorio": consultorio,
            "motivo": motivo
        }

        if id_cita is not None:
            datos["id_cita"] = id_cita

        if Cita is not None:
            return Cita(
                paciente,
                medico,
                consultorio,
                motivo,
                **({"id_cita": id_cita} if id_cita is not None else {})
            )

        return datos

    def obtener(self, id_val):
        try:
            dato = self.modelo.obtener(id_val)
            return True, [dato] if dato else [], "Consulta realizada."
        except Exception as e:
            return False, [], str(e)

    def insertar(self, paciente, medico, consultorio, motivo):
        try:
            cita = self._crear_cita(paciente, medico, consultorio, motivo)
            nuevo_id = self.modelo.insertar(cita)
            return True, [cita], f"Cita creada. ID: {nuevo_id}"
        except Exception as e:
            return False, [], str(e)

    def actualizar(self, id_val, paciente, medico, consultorio, motivo):
        try:
            cita = self._crear_cita(
                paciente, medico, consultorio, motivo, id_val
            )
            self.modelo.actualizar(cita)
            return True, [cita], "Cita actualizada."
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

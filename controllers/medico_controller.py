
from models.modelos_7 import MedicoModelo
from controllers.base_controller import BaseController

try:
    from models.medico import Medico
except ImportError:
    Medico = None


class MedicoController(BaseController):

    def __init__(self):
        super().__init__(MedicoModelo())

    def _crear(self, nombre, especialidad, registro, telefono, estado, id_val=None):
        datos = {
            "nombre": nombre,
            "especialidad": especialidad,
            "registro_medico": registro,
            "telefono": telefono,
            "estado": estado
        }

        if id_val is not None:
            datos["id_medico"] = id_val

        if Medico is not None:
            return Medico(
                nombre,
                especialidad,
                registro,
                telefono,
                estado,
                **({"id_medico": id_val} if id_val is not None else {})
            )

        return datos

    def obtener(self, id_val):
        try:
            dato = self.modelo.obtener(id_val)
            return True, [dato] if dato else [], "Consulta realizada."
        except Exception as e:
            return False, [], str(e)

    def insertar(self, nombre, especialidad, registro_medico="", telefono="", estado="Activo"):
        try:
            dato = self._crear(nombre, especialidad, registro_medico, telefono, estado)
            nuevo_id = self.modelo.insertar(dato)
            return True, [dato], f"Médico creado. ID: {nuevo_id}"
        except Exception as e:
            return False, [], str(e)

    def actualizar(self, id_val, nombre, especialidad, registro_medico="", telefono="", estado="Activo"):
        try:
            dato = self._crear(
                nombre, especialidad, registro_medico, telefono, estado, id_val
            )
            self.modelo.actualizar(dato)
            return True, [dato], "Médico actualizado."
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

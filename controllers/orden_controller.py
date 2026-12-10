
from models.modelos_7 import OrdenModelo
from controllers.base_controller import BaseController

try:
    from models.orden import Orden
except ImportError:
    Orden = None


class OrdenController(BaseController):

    def __init__(self):
        super().__init__(OrdenModelo())

    def _crear(self, paciente, medico, tipo, estado, observacion, id_val=None):
        datos = {
            "id_paciente": paciente,
            "id_medico": medico,
            "tipo_orden": tipo,
            "estado": estado,
            "observacion": observacion
        }

        if id_val is not None:
            datos["id_orden"] = id_val

        if Orden is not None:
            return Orden(
                paciente,
                medico,
                tipo,
                estado,
                observacion,
                **({"id_orden": id_val} if id_val is not None else {})
            )

        return datos

    def obtener(self, id_val):
        try:
            dato = self.modelo.obtener(id_val)
            return True, [dato] if dato else [], "Consulta realizada."
        except Exception as e:
            return False, [], str(e)

    def insertar(self, id_paciente, id_medico, tipo_orden="Médica",
                 estado="Pendiente", observacion=""):
        try:
            dato = self._crear(
                id_paciente, id_medico, tipo_orden, estado, observacion
            )
            nuevo_id = self.modelo.insertar(dato)
            return True, [dato], f"Orden creada. ID: {nuevo_id}"
        except Exception as e:
            return False, [], str(e)

    def actualizar(self, id_val, id_paciente, id_medico, tipo_orden="Médica",
                   estado="Pendiente", observacion=""):
        try:
            dato = self._crear(
                id_paciente, id_medico, tipo_orden, estado, observacion, id_val
            )
            self.modelo.actualizar(dato)
            return True, [dato], "Orden actualizada."
        except Exception as e:
            return False, [], str(e)

    def eliminar(self, id_val):
        try:
            self.modelo.eliminar(id_val)
            return True, [], "Orden eliminada."
        except Exception as e:
            return False, [], str(e)

    def contar(self):
        try:
            total = self.modelo.contar()
            return True, [{"total_ordenes": total}], f"Total: {total}"
        except Exception as e:
            return False, [], str(e)

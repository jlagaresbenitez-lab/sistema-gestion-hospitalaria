
from models.modelos_7 import OrdenModelo
from controllers.base_controller import BaseController


class OrdenController(BaseController):

    def __init__(self):
        super().__init__(OrdenModelo())

    def obtener(self, id_val):
        try:
            dato = self.modelo.obtener(id_val)
            return True, [dato] if dato else [], "Consulta realizada."
        except Exception as e:
            return False, [], str(e)

    def insertar(self, id_paciente, id_medico, tipo_orden="Médica",
                 estado="Pendiente", observacion=""):
        try:
            dato = {
                "id_paciente": id_paciente,
                "id_medico": id_medico,
                "tipo_orden": tipo_orden,
                "estado": estado,
                "observacion": observacion
            }
            nuevo_id = self.modelo.insertar(dato)
            dato["id_orden"] = nuevo_id
            return True, [dato], f"Orden creada. ID: {nuevo_id}"
        except Exception as e:
            return False, [], str(e)

    def insertar_con_detalles(self, id_paciente, id_medico, detalles,
                              tipo_orden="Médica", estado="Pendiente",
                              observacion=""):
        try:
            orden = {
                "id_paciente": id_paciente,
                "id_medico": id_medico,
                "tipo_orden": tipo_orden,
                "estado": estado,
                "observacion": observacion
            }

            nuevo_id = self.modelo.registrar_con_detalles(orden, detalles)
            orden["id_orden"] = nuevo_id

            return True, [orden], f"Orden y detalles registrados. ID: {nuevo_id}"
        except Exception as e:
            return False, [], str(e)

    def actualizar(self, id_val, id_paciente, id_medico,
                   tipo_orden="Médica", estado="Pendiente",
                   observacion=""):
        try:
            dato = {
                "id_orden": id_val,
                "id_paciente": id_paciente,
                "id_medico": id_medico,
                "tipo_orden": tipo_orden,
                "estado": estado,
                "observacion": observacion
            }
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

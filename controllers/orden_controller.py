
from models.modelos_7 import OrdenModelo
from controllers.base_controller import BaseController


class OrdenController(BaseController):

    def __init__(self):
        super().__init__(OrdenModelo())

    def listar(self):
        try:
            datos = self.modelo.listar()
            return True, datos, "Órdenes consultadas."
        except Exception as e:
            return False, [], str(e)

    def buscar(self, texto):
        try:
            datos = self.modelo.buscar(texto)
            return True, datos, "Búsqueda realizada."
        except Exception as e:
            return False, [], str(e)

    def obtener(self, id_val):
        try:
            dato = self.modelo.obtener(id_val)
            return True, [dato] if dato else [], "Consulta realizada."
        except Exception as e:
            return False, [], str(e)

    def listar_por_fechas(self, inicio, fin):
        try:
            datos = self.modelo.listar_por_fechas(inicio, fin)
            return True, datos, "Consulta por fechas realizada."
        except Exception as e:
            return False, [], str(e)

    def obtener_detalles(self, id_orden):
        try:
            datos = self.modelo.obtener_detalles(id_orden)
            return True, datos, "Detalles consultados."
        except Exception as e:
            return False, [], str(e)

    def insertar(self, id_paciente, id_medico, tipo_orden="Médica",
                 estado="Pendiente", observacion=""):
        try:
            datos = {
                "id_paciente": id_paciente,
                "id_medico": id_medico,
                "tipo_orden": tipo_orden,
                "estado": estado,
                "observacion": observacion
            }
            nuevo_id = self.modelo.insertar(datos)
            datos["id_orden"] = nuevo_id
            return True, [datos], f"Orden creada. ID: {nuevo_id}"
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

            return True, [orden], (
                f"Orden y detalles registrados. ID: {nuevo_id}"
            )
        except Exception as e:
            return False, [], str(e)

    def actualizar(self, id_val, id_paciente, id_medico,
                   tipo_orden="Médica", estado="Pendiente",
                   observacion=""):
        try:
            datos = {
                "id_orden": id_val,
                "id_paciente": id_paciente,
                "id_medico": id_medico,
                "tipo_orden": tipo_orden,
                "estado": estado,
                "observacion": observacion
            }
            self.modelo.actualizar(datos)
            return True, [datos], "Orden actualizada."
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

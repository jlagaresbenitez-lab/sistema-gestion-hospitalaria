
from models.modelos_7 import DetalleOrdenModelo
from controllers.base_controller import BaseController

try:
    from models.detalle_orden import DetalleOrden
except ImportError:
    DetalleOrden = None


class DetalleOrdenController(BaseController):

    def __init__(self):
        super().__init__(DetalleOrdenModelo())

    def _crear(self, orden, servicio, cantidad, observacion, id_val=None):
        datos = {
            "id_orden": orden,
            "id_servicio": servicio,
            "cantidad": cantidad,
            "observacion": observacion
        }

        if id_val is not None:
            datos["id_detalle_orden"] = id_val

        if DetalleOrden is not None:
            return DetalleOrden(
                orden,
                servicio,
                cantidad,
                observacion,
                **({"id_detalle_orden": id_val} if id_val is not None else {})
            )

        return datos

    def obtener(self, id_val):
        try:
            dato = self.modelo.obtener(id_val)
            return True, [dato] if dato else [], "Consulta realizada."
        except Exception as e:
            return False, [], str(e)

    def insertar(self, orden, servicio, cantidad=1, observacion=""):
        try:
            dato = self._crear(orden, servicio, cantidad, observacion)
            nuevo_id = self.modelo.insertar(dato)
            return True, [dato], f"Detalle creado. ID: {nuevo_id}"
        except Exception as e:
            return False, [], str(e)

    def actualizar(self, id_val, orden, servicio, cantidad=1, observacion=""):
        try:
            dato = self._crear(orden, servicio, cantidad, observacion, id_val)
            self.modelo.actualizar(dato)
            return True, [dato], "Detalle actualizado."
        except Exception as e:
            return False, [], str(e)

    def eliminar(self, id_val):
        try:
            self.modelo.eliminar(id_val)
            return True, [], "Detalle eliminado."
        except Exception as e:
            return False, [], str(e)

    def contar(self):
        try:
            total = self.modelo.contar()
            return True, [{"total_detalles_orden": total}], f"Total: {total}"
        except Exception as e:
            return False, [], str(e)

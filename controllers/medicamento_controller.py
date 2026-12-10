
from models.modelos_7 import MedicamentoModelo
from controllers.base_controller import BaseController

try:
    from models.medicamento import Medicamento
except ImportError:
    Medicamento = None


class MedicamentoController(BaseController):

    def __init__(self):
        super().__init__(MedicamentoModelo())

    def _crear(self, nombre, presentacion, stock, precio, id_val=None):
        datos = {
            "nombre": nombre,
            "presentacion": presentacion,
            "stock": stock,
            "precio_unitario": precio
        }

        if id_val is not None:
            datos["id_medicamento"] = id_val

        if Medicamento is not None:
            return Medicamento(
                nombre,
                presentacion,
                stock,
                precio,
                **({"id_medicamento": id_val} if id_val is not None else {})
            )

        return datos

    def obtener(self, id_val):
        try:
            dato = self.modelo.obtener(id_val)
            return True, [dato] if dato else [], "Consulta realizada."
        except Exception as e:
            return False, [], str(e)

    def insertar(self, nombre, presentacion, stock=0, precio_unitario=0.0):
        try:
            dato = self._crear(nombre, presentacion, stock, precio_unitario)
            nuevo_id = self.modelo.insertar(dato)
            return True, [dato], f"Medicamento creado. ID: {nuevo_id}"
        except Exception as e:
            return False, [], str(e)

    def actualizar(self, id_val, nombre, presentacion, stock=0, precio_unitario=0.0):
        try:
            dato = self._crear(
                nombre, presentacion, stock, precio_unitario, id_val
            )
            self.modelo.actualizar(dato)
            return True, [dato], "Medicamento actualizado."
        except Exception as e:
            return False, [], str(e)

    def eliminar(self, id_val):
        try:
            self.modelo.eliminar(id_val)
            return True, [], "Medicamento eliminado."
        except Exception as e:
            return False, [], str(e)

    def contar(self):
        try:
            total = self.modelo.contar()
            return True, [{"total_medicamentos": total}], f"Total: {total}"
        except Exception as e:
            return False, [], str(e)

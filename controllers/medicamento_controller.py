
from models.modelos_7 import MedicamentoModelo
from controllers.base_controller import BaseController


class MedicamentoController(BaseController):

    def __init__(self):
        super().__init__(MedicamentoModelo())

    def obtener(self, id_val):
        try:
            dato = self.modelo.obtener(id_val)
            return True, [dato] if dato else [], "Consulta realizada."
        except Exception as e:
            return False, [], str(e)

    def insertar(self, nombre, presentacion, stock=0, precio_unitario=0.0):
        try:
            datos = {
                "nombre": nombre,
                "presentacion": presentacion,
                "stock": stock,
                "precio_unitario": precio_unitario
            }
            nuevo_id = self.modelo.insertar(datos)
            datos["id_medicamento"] = nuevo_id
            return True, [datos], f"Medicamento creado. ID: {nuevo_id}"
        except Exception as e:
            return False, [], str(e)

    def actualizar(self, id_val, nombre, presentacion, stock=0, precio_unitario=0.0):
        try:
            datos = {
                "id_medicamento": id_val,
                "nombre": nombre,
                "presentacion": presentacion,
                "stock": stock,
                "precio_unitario": precio_unitario
            }
            self.modelo.actualizar(datos)
            return True, [datos], "Medicamento actualizado."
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

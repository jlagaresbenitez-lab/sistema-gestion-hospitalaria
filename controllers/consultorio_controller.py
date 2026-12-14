
from models.modelos_7 import ConsultorioModelo
from controllers.base_controller import BaseController


class ConsultorioController(BaseController):

    def __init__(self):
        super().__init__(ConsultorioModelo())

    def obtener(self, id_val):
        try:
            dato = self.modelo.obtener(id_val)
            return True, [dato] if dato else [], "Consulta realizada."
        except Exception as e:
            return False, [], str(e)

    def insertar(self, numero, piso, especialidad, estado="Disponible"):
        try:
            datos = {
                "numero": numero,
                "piso": piso,
                "especialidad": especialidad,
                "estado": estado
            }
            nuevo_id = self.modelo.insertar(datos)
            datos["id_consultorio"] = nuevo_id
            return True, [datos], f"Consultorio creado. ID: {nuevo_id}"
        except Exception as e:
            return False, [], str(e)

    def actualizar(self, id_val, numero, piso, especialidad, estado="Disponible"):
        try:
            datos = {
                "id_consultorio": id_val,
                "numero": numero,
                "piso": piso,
                "especialidad": especialidad,
                "estado": estado
            }
            self.modelo.actualizar(datos)
            return True, [datos], "Consultorio actualizado."
        except Exception as e:
            return False, [], str(e)

    def eliminar(self, id_val):
        try:
            self.modelo.eliminar(id_val)
            return True, [], "Consultorio eliminado."
        except Exception as e:
            return False, [], str(e)

    def contar(self):
        try:
            total = self.modelo.contar()
            return True, [{"total_consultorios": total}], f"Total: {total}"
        except Exception as e:
            return False, [], str(e)

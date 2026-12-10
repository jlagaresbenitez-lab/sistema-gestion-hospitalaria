
from models.modelos_7 import ConsultorioModelo
from controllers.base_controller import BaseController

try:
    from models.consultorio import Consultorio
except ImportError:
    Consultorio = None


class ConsultorioController(BaseController):

    def __init__(self):
        super().__init__(ConsultorioModelo())

    def _crear(self, numero, piso, especialidad, estado, id_val=None):
        datos = {
            "numero": numero,
            "piso": piso,
            "especialidad": especialidad,
            "estado": estado
        }

        if id_val is not None:
            datos["id_consultorio"] = id_val

        if Consultorio is not None:
            return Consultorio(
                numero,
                piso,
                especialidad,
                estado,
                **({"id_consultorio": id_val} if id_val is not None else {})
            )

        return datos

    def obtener(self, id_val):
        try:
            dato = self.modelo.obtener(id_val)
            return True, [dato] if dato else [], "Consulta realizada."
        except Exception as e:
            return False, [], str(e)

    def insertar(self, numero, piso, especialidad, estado="Disponible"):
        try:
            dato = self._crear(numero, piso, especialidad, estado)
            nuevo_id = self.modelo.insertar(dato)
            return True, [dato], f"Consultorio creado. ID: {nuevo_id}"
        except Exception as e:
            return False, [], str(e)

    def actualizar(self, id_val, numero, piso, especialidad, estado="Disponible"):
        try:
            dato = self._crear(numero, piso, especialidad, estado, id_val)
            self.modelo.actualizar(dato)
            return True, [dato], "Consultorio actualizado."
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

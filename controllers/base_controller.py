
class BaseController:
    """Controlador base para los módulos del sistema hospitalario."""

    def __init__(self, modelo):
        self.modelo = modelo

    def listar(self):
        try:
            return True, self.modelo.listar(), "Registros listados correctamente."
        except Exception as e:
            return False, [], str(e)

    def obtener(self, identificador):
        try:
            return True, self.modelo.obtener(identificador), "Registro encontrado."
        except Exception as e:
            return False, None, str(e)

    def buscar(self, texto):
        try:
            if not texto or not texto.strip():
                return self.listar()

            return True, self.modelo.buscar(texto.strip()), "Búsqueda realizada correctamente."
        except Exception as e:
            return False, [], str(e)

    def insertar(self, datos):
        try:
            resultado = self.modelo.insertar(datos)
            return True, resultado, "Registro creado correctamente."
        except Exception as e:
            return False, None, str(e)

    def actualizar(self, identificador, datos):
        try:
            if isinstance(datos, dict):
                datos = datos.copy()
            else:
                datos = datos.to_dict()

            datos[self.modelo.clave] = identificador

            resultado = self.modelo.actualizar(datos)
            return True, resultado, "Registro actualizado correctamente."
        except Exception as e:
            return False, None, str(e)

    def eliminar(self, identificador):
        try:
            resultado = self.modelo.eliminar(identificador)
            return True, resultado, "Registro eliminado correctamente."
        except Exception as e:
            return False, None, str(e)

    def contar(self):
        try:
            return True, self.modelo.contar(), "Conteo realizado correctamente."
        except Exception as e:
            return False, 0, str(e)


class BaseController:
    """Controlador base para los módulos del sistema hospitalario."""

    def __init__(self, modelo):
        self.modelo = modelo

    def listar(self):
        try:
            datos = self.modelo.listar()
            return True, datos, "Registros listados correctamente."
        except Exception as e:
            return False, [], str(e)

    def obtener(self, identificador):
        try:
            dato = self.modelo.obtener(identificador)
            return True, dato, "Registro encontrado."
        except Exception as e:
            return False, None, str(e)

    def buscar(self, texto):
        try:
            if not texto or not texto.strip():
                return self.listar()

            datos = self.modelo.buscar(texto.strip())
            return True, datos, "Búsqueda realizada correctamente."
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
            resultado = self.modelo.actualizar(identificador, datos)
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
            cantidad = self.modelo.contar()
            return True, cantidad, "Conteo realizado correctamente."
        except Exception as e:
            return False, 0, str(e)

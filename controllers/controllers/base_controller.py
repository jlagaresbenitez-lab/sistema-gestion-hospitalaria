
class BaseController:
    """Controlador base para los módulos del sistema."""

    def __init__(self, modelo):
        self.modelo = modelo

    def listar(self):
        try:
            return True, self.modelo.listar(), "Registros listados correctamente."
        except Exception as e:
            return False, [], str(e)

    def buscar(self, texto):
        try:
            return True, self.modelo.buscar(texto), "Búsqueda realizada."
        except Exception as e:
            return False, [], str(e)

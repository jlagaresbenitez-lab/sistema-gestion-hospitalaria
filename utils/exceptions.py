class ErrorApp(Exception):
    """Excepción general de la aplicación."""

    def __init__(self, mensaje: str = "Ocurrió un error en la aplicación."):
        self.mensaje = mensaje
        super().__init__(self.mensaje)


class BaseDatosError(ErrorApp):
    """Error relacionado con operaciones o conexión a la base de datos."""

    def __init__(self, mensaje: str = "Error en la base de datos."):
        super().__init__(mensaje)
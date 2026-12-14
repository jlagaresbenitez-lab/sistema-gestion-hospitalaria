
from decimal import Decimal

from models.modelos_7 import DetalleOrdenModelo
from controllers.base_controller import BaseController


class DetalleOrdenController(BaseController):

    def __init__(self):
        super().__init__(DetalleOrdenModelo())

    def obtener(self, id_val):
        try:
            dato = self.modelo.obtener(id_val)
            return True, [dato] if dato else [], "Consulta realizada."
        except Exception as e:
            return False, [], str(e)

    def insertar(self, orden, servicio, cantidad=1, observacion=""):
        return False, [], (
            "Registre los detalles mediante "
            "OrdenController.insertar_con_detalles()."
        )

    def actualizar(self, id_val, orden, servicio, cantidad=1,
                   observacion=""):
        conexion = None
        cursor = None

        try:
            cantidad = int(cantidad)
            if cantidad <= 0:
                raise ValueError("La cantidad debe ser mayor que cero.")

            conexion = self.modelo.db.conectar()
            cursor = conexion.cursor(dictionary=True)

            cursor.execute(
                "SELECT precio FROM servicios WHERE id_servicio=%s",
                (servicio,)
            )
            dato = cursor.fetchone()

            if not dato:
                raise ValueError("El servicio no existe.")

            precio = Decimal(str(dato["precio"]))
            subtotal = precio * cantidad

            cursor.execute(
                """UPDATE detalle_orden
                SET id_orden=%s, id_servicio=%s, cantidad=%s,
                    precio_unitario=%s, subtotal=%s, observacion=%s
                WHERE id_detalle_orden=%s""",
                (orden, servicio, cantidad, precio, subtotal,
                 observacion, id_val)
            )

            cursor.execute(
                """UPDATE ordenes
                SET total=(SELECT COALESCE(SUM(subtotal),0)
                FROM detalle_orden WHERE id_orden=%s)
                WHERE id_orden=%s""",
                (orden, orden)
            )

            conexion.commit()
            return True, [], "Detalle actualizado."

        except Exception as e:
            if conexion and conexion.is_connected():
                conexion.rollback()
            return False, [], str(e)

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def eliminar(self, id_val):
        conexion = None
        cursor = None

        try:
            conexion = self.modelo.db.conectar()
            cursor = conexion.cursor(dictionary=True)

            cursor.execute(
                "SELECT id_orden FROM detalle_orden "
                "WHERE id_detalle_orden=%s",
                (id_val,)
            )
            dato = cursor.fetchone()

            if not dato:
                return False, [], "No se encontró el detalle."

            id_orden = dato["id_orden"]

            cursor.execute(
                "DELETE FROM detalle_orden "
                "WHERE id_detalle_orden=%s",
                (id_val,)
            )

            cursor.execute(
                """UPDATE ordenes
                SET total=(SELECT COALESCE(SUM(subtotal),0)
                FROM detalle_orden WHERE id_orden=%s)
                WHERE id_orden=%s""",
                (id_orden, id_orden)
            )

            conexion.commit()
            return True, [], "Detalle eliminado."

        except Exception as e:
            if conexion and conexion.is_connected():
                conexion.rollback()
            return False, [], str(e)

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def contar(self):
        try:
            total = self.modelo.contar()
            return True, [{"total_detalles_orden": total}], f"Total: {total}"
        except Exception as e:
            return False, [], str(e)

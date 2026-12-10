
import hashlib
import secrets

from models.database import DatabaseConnection
from utils.exceptions import ErrorApp


class ModeloBase:
    tabla = ""
    clave = ""
    campos = ()
    campos_busqueda = ()

    def __init__(self):
        self.db = DatabaseConnection()

    def ejecutar(self, sql, parametros=(), consulta=False, uno=False):
        conexion = cursor = None
        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor(dictionary=consulta)
            cursor.execute(sql, parametros)

            if consulta:
                return cursor.fetchone() if uno else cursor.fetchall()

            conexion.commit()
            return cursor.lastrowid or True

        except Exception as e:
            if conexion and conexion.is_connected():
                conexion.rollback()
            raise ErrorApp(f"Error en {self.tabla}: {e}") from e

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def listar(self):
        return self.ejecutar(
            f"SELECT * FROM {self.tabla}", consulta=True
        )

    def obtener(self, id_val):
        return self.ejecutar(
            f"SELECT * FROM {self.tabla} WHERE {self.clave}=%s",
            (id_val,), True, True
        )

    def buscar(self, texto):
        condiciones = " OR ".join(
            f"CAST({c} AS CHAR) LIKE %s"
            for c in self.campos_busqueda
        )
        valores = tuple(
            f"%{texto}%" for _ in self.campos_busqueda
        )

        return self.ejecutar(
            f"SELECT * FROM {self.tabla} WHERE {condiciones}",
            valores, True
        )

    def insertar(self, entidad):
        d = entidad if isinstance(entidad, dict) else entidad.to_dict()
        columnas = ", ".join(self.campos)
        marcas = ", ".join(["%s"] * len(self.campos))

        return self.ejecutar(
            f"INSERT INTO {self.tabla} ({columnas}) VALUES ({marcas})",
            tuple(d[c] for c in self.campos)
        )

    def actualizar(self, entidad):
        d = entidad if isinstance(entidad, dict) else entidad.to_dict()
        cambios = ", ".join(f"{c}=%s" for c in self.campos)
        valores = tuple(d[c] for c in self.campos) + (d[self.clave],)

        return self.ejecutar(
            f"UPDATE {self.tabla} SET {cambios} WHERE {self.clave}=%s",
            valores
        )

    def eliminar(self, id_val):
        return self.ejecutar(
            f"DELETE FROM {self.tabla} WHERE {self.clave}=%s",
            (id_val,)
        )

    def contar(self):
        resultado = self.ejecutar(
            f"SELECT COUNT(*) AS total FROM {self.tabla}",
            consulta=True, uno=True
        )
        return resultado["total"]


class CitaModelo(ModeloBase):
    tabla = "citas"
    clave = "id_cita"
    campos = ("id_paciente", "id_medico", "id_consultorio", "motivo")
    campos_busqueda = ("id_cita", "motivo")


class ConsultorioModelo(ModeloBase):
    tabla = "consultorios"
    clave = "id_consultorio"
    campos = ("numero", "piso", "especialidad", "estado")
    campos_busqueda = ("id_consultorio", "numero", "especialidad")


class DetalleOrdenModelo(ModeloBase):
    tabla = "detalle_orden"
    clave = "id_detalle_orden"
    campos = ("id_orden", "id_servicio", "cantidad", "observacion")
    campos_busqueda = ("id_detalle_orden", "id_orden", "id_servicio")


class MedicamentoModelo(ModeloBase):
    tabla = "medicamentos"
    clave = "id_medicamento"
    campos = ("nombre", "presentacion", "stock", "precio_unitario")
    campos_busqueda = ("id_medicamento", "nombre", "presentacion")


class MedicoModelo(ModeloBase):
    tabla = "medicos"
    clave = "id_medico"
    campos = ("nombre", "especialidad", "registro_medico", "telefono", "estado")
    campos_busqueda = ("id_medico", "nombre", "especialidad", "registro_medico")


class OrdenModelo(ModeloBase):
    tabla = "ordenes"
    clave = "id_orden"
    campos = ("id_paciente", "id_medico", "tipo_orden", "estado", "observacion")
    campos_busqueda = ("id_orden", "id_paciente", "id_medico", "tipo_orden")

    def registrar_con_detalles(self, orden, detalles):
        def operacion(cursor):
            columnas = ", ".join(self.campos)
            marcas = ", ".join(["%s"] * len(self.campos))
            valores = tuple(orden[c] for c in self.campos)

            cursor.execute(
                f"INSERT INTO ordenes ({columnas}) VALUES ({marcas})",
                valores
            )

            id_orden = cursor.lastrowid

            for detalle in detalles:
                d = detalle if isinstance(detalle, dict) else detalle.to_dict()

                cursor.execute(
                    """INSERT INTO detalle_orden
                    (id_orden, id_servicio, cantidad, observacion)
                    VALUES (%s, %s, %s, %s)""",
                    (
                        id_orden,
                        d["id_servicio"],
                        d["cantidad"],
                        d["observacion"]
                    )
                )

            return id_orden

        return self.db.ejecutar_transaccion(operacion)


class UsuarioModelo:

    def __init__(self):
        self.db = DatabaseConnection()

    def contar_usuarios(self):
        conexion = cursor = None
        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()
            cursor.execute("SELECT COUNT(*) FROM usuarios")
            return cursor.fetchone()[0]

        except Exception as e:
            raise ErrorApp(f"Error al consultar usuarios: {e}")

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def crear_usuario(self, nombre, usuario, password, rol="Empleado"):
        conexion = cursor = None

        if not nombre.strip() or not usuario.strip() or not password:
            raise ErrorApp("Todos los campos son obligatorios.")

        if rol not in ("Administrador", "Empleado"):
            raise ErrorApp("El rol seleccionado no es válido.")

        try:
            salt = secrets.token_bytes(16)

            clave = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode(),
                salt,
                310000
            ).hex()

            conexion = self.db.conectar()
            cursor = conexion.cursor()

            cursor.execute(
                """INSERT INTO usuarios
                (nombre, usuario, password_hash, salt, rol)
                VALUES (%s, %s, %s, %s, %s)""",
                (nombre.strip(), usuario.strip(), clave, salt.hex(), rol)
            )

            conexion.commit()
            return True

        except Exception as e:
            if conexion and conexion.is_connected():
                conexion.rollback()
            raise ErrorApp(f"Error al crear usuario: {e}")

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def autenticar(self, usuario, password):
        conexion = cursor = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor(dictionary=True)

            cursor.execute(
                """SELECT * FROM usuarios
                WHERE usuario=%s AND estado='Activo'""",
                (usuario,)
            )

            dato = cursor.fetchone()

            if not dato:
                return None

            salt = bytes.fromhex(dato["salt"])

            clave = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode(),
                salt,
                310000
            ).hex()

            if secrets.compare_digest(clave, dato["password_hash"]):
                dato.pop("password_hash", None)
                dato.pop("salt", None)
                return dato

            return None

        except Exception as e:
            raise ErrorApp(f"Error de autenticación: {e}")

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()


import hashlib
import secrets
import hmac
from decimal import Decimal

from models.database import DatabaseConnection


class ModeloBase:

    tabla = ""
    pk = ""
    campos = ()
    buscar_por = ()

    def __init__(self):
        self.db = DatabaseConnection()

    def ejecutar(self, sql, parametros=(), consulta=False):
        conexion = cursor = None
        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor(dictionary=consulta)
            cursor.execute(sql, parametros)

            if consulta:
                return cursor.fetchall()

            conexion.commit()
            return cursor.lastrowid

        except Exception:
            if conexion:
                conexion.rollback()
            raise

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def listar(self):
        return self.ejecutar(
            f"SELECT * FROM {self.tabla}",
            consulta=True
        )

    def obtener(self, id_val):
        resultado = self.ejecutar(
            f"SELECT * FROM {self.tabla} WHERE {self.pk} = %s",
            (id_val,),
            consulta=True
        )
        return resultado[0] if resultado else None

    def buscar(self, texto):
        condiciones = " OR ".join(
            f"CAST({campo} AS CHAR) LIKE %s"
            for campo in self.buscar_por
        )

        if not condiciones:
            return []

        parametros = tuple(
            f"%{texto}%" for _ in self.buscar_por
        )

        return self.ejecutar(
            f"SELECT * FROM {self.tabla} WHERE {condiciones}",
            parametros,
            consulta=True
        )

    def insertar(self, datos):
        campos = list(datos.keys())
        columnas = ", ".join(campos)
        marcadores = ", ".join(["%s"] * len(campos))

        sql = (
            f"INSERT INTO {self.tabla} "
            f"({columnas}) VALUES ({marcadores})"
        )

        return self.ejecutar(sql, tuple(datos.values()))

    def actualizar(self, datos):
        valores = dict(datos)
        id_val = valores.pop(self.pk)

        asignaciones = ", ".join(
            f"{campo} = %s" for campo in valores
        )

        sql = (
            f"UPDATE {self.tabla} SET {asignaciones} "
            f"WHERE {self.pk} = %s"
        )

        return self.ejecutar(
            sql,
            tuple(valores.values()) + (id_val,)
        )

    def eliminar(self, id_val):
        return self.ejecutar(
            f"DELETE FROM {self.tabla} WHERE {self.pk} = %s",
            (id_val,)
        )

    def contar(self):
        resultado = self.ejecutar(
            f"SELECT COUNT(*) AS total FROM {self.tabla}",
            consulta=True
        )
        return resultado[0]["total"]


class EntidadModelo(ModeloBase):
    tabla = "entidades"
    pk = "id_entidad"
    buscar_por = ("nombre",)


class PacienteModelo(ModeloBase):
    tabla = "pacientes"
    pk = "id_paciente"
    buscar_por = ("nombre", "apellido", "documento")


class CitaModelo(ModeloBase):
    tabla = "citas"
    pk = "id_cita"
    buscar_por = ("estado", "motivo")


class ConsultorioModelo(ModeloBase):
    tabla = "consultorios"
    pk = "id_consultorio"
    buscar_por = ("nombre", "ubicacion")


class DetalleOrdenModelo(ModeloBase):
    tabla = "detalle_orden"
    pk = "id_detalle_orden"
    buscar_por = ("observacion",)


class MedicamentoModelo(ModeloBase):
    tabla = "medicamentos"
    pk = "id_medicamento"
    buscar_por = ("nombre", "descripcion")


class MedicoModelo(ModeloBase):
    tabla = "medicos"
    pk = "id_medico"
    buscar_por = ("nombre", "apellido", "especialidad")


class OrdenModelo(ModeloBase):
    tabla = "ordenes"
    pk = "id_orden"
    buscar_por = ("tipo_orden", "estado", "observacion")

    def listar_por_fechas(self, inicio, fin):
        return self.ejecutar(
            """
            SELECT *
            FROM ordenes
            WHERE DATE(fecha) BETWEEN %s AND %s
            ORDER BY fecha DESC
            """,
            (inicio, fin),
            consulta=True
        )

    def obtener_detalles(self, id_orden):
        return self.ejecutar(
            """
            SELECT *
            FROM detalle_orden
            WHERE id_orden = %s
            ORDER BY id_detalle_orden
            """,
            (id_orden,),
            consulta=True
        )

    def registrar_con_detalles(self, orden, detalles):
        if not detalles:
            raise ValueError("La orden debe tener al menos un detalle.")

        conexion = cursor = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor(dictionary=True)

            cursor.execute(
                """
                INSERT INTO ordenes
                (id_paciente, id_medico, tipo_orden, estado, observacion)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    orden["id_paciente"],
                    orden["id_medico"],
                    orden["tipo_orden"],
                    orden["estado"],
                    orden["observacion"]
                )
            )

            id_orden = cursor.lastrowid
            total = Decimal("0.00")

            for detalle in detalles:
                cursor.execute(
                    """
                    SELECT precio
                    FROM servicios
                    WHERE id_servicio = %s
                    """,
                    (detalle["id_servicio"],)
                )

                servicio = cursor.fetchone()

                if not servicio:
                    raise ValueError(
                        f"No existe el servicio "
                        f"{detalle['id_servicio']}."
                    )

                precio = Decimal(str(servicio["precio"]))
                cantidad = int(detalle["cantidad"])

                if cantidad <= 0:
                    raise ValueError("La cantidad debe ser mayor que cero.")

                subtotal = precio * cantidad
                total += subtotal

                cursor.execute(
                    """
                    INSERT INTO detalle_orden
                    (id_orden, id_servicio, cantidad,
                     precio_unitario, subtotal, observacion)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (
                        id_orden,
                        detalle["id_servicio"],
                        cantidad,
                        precio,
                        subtotal,
                        detalle.get("observacion", "")
                    )
                )

            cursor.execute(
                """
                UPDATE ordenes
                SET total = %s
                WHERE id_orden = %s
                """,
                (total, id_orden)
            )

            conexion.commit()
            return id_orden

        except Exception:
            if conexion:
                conexion.rollback()
            raise

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()


class UsuarioModelo:

    ITERACIONES = 310000

    def __init__(self):
        self.db = DatabaseConnection()

    def _crear_hash(self, password, salt):
        return hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt),
            self.ITERACIONES
        ).hex()

    def crear_usuario(self, nombre, usuario, password, rol="Empleado"):
        if not nombre.strip() or not usuario.strip() or not password:
            raise ValueError("Todos los campos son obligatorios.")

        if rol not in ("Administrador", "Empleado"):
            raise ValueError("El rol seleccionado no es válido.")

        salt = secrets.token_hex(16)
        password_hash = self._crear_hash(password, salt)

        conexion = cursor = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()

            cursor.execute(
                """
                INSERT INTO usuarios
                (nombre, usuario, password_hash, salt, rol, estado)
                VALUES (%s, %s, %s, %s, %s, 'Activo')
                """,
                (nombre, usuario, password_hash, salt, rol)
            )

            conexion.commit()
            return cursor.lastrowid

        except Exception:
            if conexion:
                conexion.rollback()
            raise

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
                """
                SELECT *
                FROM usuarios
                WHERE usuario = %s AND estado = 'Activo'
                """,
                (usuario,)
            )

            datos = cursor.fetchone()

            if not datos:
                return None

            hash_ingresado = self._crear_hash(
                password,
                datos["salt"]
            )

            if hmac.compare_digest(
                hash_ingresado,
                datos["password_hash"]
            ):
                datos.pop("password_hash", None)
                datos.pop("salt", None)
                return datos

            return None

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def contar_usuarios(self):
        conexion = cursor = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()

            cursor.execute("SELECT COUNT(*) FROM usuarios")
            return cursor.fetchone()[0]

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

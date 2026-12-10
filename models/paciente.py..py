
import mysql.connector
from mysql.connector import Error

from config import Config
from utils.exceptions import ErrorApp


class PacienteModelo:

    def _conectar(self):
        try:
            return mysql.connector.connect(
                host=Config.DB_HOST,
                port=Config.DB_PORT,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD,
                database=Config.DB_NAME
            )
        except Error as e:
            raise ErrorApp(f"Error de conexión: {e}")

    def listar(self):
        return self._ejecutar("SELECT * FROM paciente")

    def obtener(self, id_val):
        return self._ejecutar(
            "SELECT * FROM paciente WHERE id_paciente = %s",
            (id_val,), uno=True
        )

    def buscar(self, texto):
        return self._ejecutar(
            "SELECT * FROM paciente WHERE nombre LIKE %s",
            (f"%{texto}%",)
        )

    def insertar(self, datos):
        return self._ejecutar(
            """INSERT INTO paciente
            (nombre, documento, telefono, correo)
            VALUES (%s, %s, %s, %s)""",
            (datos["nombre"], datos["documento"],
             datos["telefono"], datos["correo"]),
            insertar=True
        )

    def actualizar(self, datos):
        return self._ejecutar(
            """UPDATE paciente SET nombre=%s, documento=%s,
            telefono=%s, correo=%s WHERE id_paciente=%s""",
            (datos["nombre"], datos["documento"],
             datos["telefono"], datos["correo"],
             datos["id_paciente"])
        )

    def eliminar(self, id_val):
        return self._ejecutar(
            "DELETE FROM paciente WHERE id_paciente=%s",
            (id_val,)
        )

    def contar(self):
        resultado = self._ejecutar(
            "SELECT COUNT(*) AS total FROM paciente", uno=True
        )
        return resultado["total"]

    def _ejecutar(self, sql, parametros=(), uno=False, insertar=False):
        conexion = self._conectar()
        cursor = conexion.cursor(dictionary=True)
        try:
            cursor.execute(sql, parametros)
            if insertar:
                conexion.commit()
                return cursor.lastrowid
            if sql.strip().upper().startswith(("SELECT",)):
                return cursor.fetchone() if uno else cursor.fetchall()
            conexion.commit()
            return cursor.rowcount
        except Error as e:
            conexion.rollback()
            raise ErrorApp(str(e))
        finally:
            cursor.close()
            conexion.close()


import mysql.connector
from mysql.connector import Error

from config import Config
from utils.exceptions import BaseDatosError


class DatabaseConnection:

    def conectar(self):
        try:
            return mysql.connector.connect(
                host=Config.DB_HOST,
                port=Config.DB_PORT,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD,
                database=Config.DB_NAME
            )
        except Error as exc:
            raise BaseDatosError(
                f"No se pudo conectar a MySQL: {exc}"
            ) from exc

    def ejecutar_sp(self, nombre_sp, parametros=()):
        conexion = None
        cursor = None

        try:
            conexion = self.conectar()
            cursor = conexion.cursor(dictionary=True)
            cursor.callproc(nombre_sp, parametros)

            resultados = []

            for resultado in cursor.stored_results():
                resultados.extend(resultado.fetchall())

            conexion.commit()
            return resultados

        except Error as exc:
            if conexion and conexion.is_connected():
                conexion.rollback()

            raise BaseDatosError(
                f"Error en el procedimiento {nombre_sp}: {exc}"
            ) from exc

        finally:
            if cursor:
                cursor.close()

            if conexion and conexion.is_connected():
                conexion.close()

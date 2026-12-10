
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
        conexion = None
        cursor = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor(dictionary=consulta)
            cursor.execute(sql, parametros)

            if consulta:
                return cursor.fetchone() if uno else cursor.fetchall()

            conexion.commit()
            return cursor.lastrowid or True

        except Exception as exc:
            if conexion and conexion.is_connected():
                conexion.rollback()
            raise ErrorApp(f"Error en {self.tabla}: {exc}") from exc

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
            f"SELECT * FROM {self.tabla} WHERE {self.clave} = %s",
            (id_val,), consulta=True, uno=True
        )

    def buscar(self, texto):
        condiciones = " OR ".join(
            f"CAST({campo} AS CHAR) LIKE %s"
            for campo in self.campos_busqueda
        )
        parametros = tuple(
            f"%{texto}%" for _ in self.campos_busqueda
        )
        return self.ejecutar(
            f"SELECT * FROM {self.tabla} WHERE {condiciones}",
            parametros, consulta=True
        )

    def insertar(self, entidad):
        datos = entidad if isinstance(entidad, dict) else entidad.to_dict()
        campos = ", ".join(self.campos)
        marcas = ", ".join(["%s"] * len(self.campos))
        valores = tuple(datos[campo] for campo in self.campos)

        return self.ejecutar(
            f"INSERT INTO {self.tabla} ({campos}) VALUES ({marcas})",
            valores
        )

    def actualizar(self, entidad):
        datos = entidad if isinstance(entidad, dict) else entidad.to_dict()
        cambios = ", ".join(
            f"{campo} = %s" for campo in self.campos
        )
        valores = tuple(datos[campo] for campo in self.campos)
        valores += (datos[self.clave],)

        return self.ejecutar(
            f"UPDATE {self.tabla} SET {cambios} WHERE {self.clave} = %s",
            valores
        )

    def eliminar(self, id_val):
        return self.ejecutar(
            f"DELETE FROM {self.tabla} WHERE {self.clave} = %s",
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


class EntidadView:
    """Vista de consola para el módulo Entidades (7 acciones)."""

    def menu(self) -> str:
        print("\n--- ENTIDADES ---")
        print("1. Listar")
        print("2. Obtener por ID")
        print("3. Buscar")
        print("4. Insertar")
        print("5. Actualizar")
        print("6. Eliminar")
        print("7. Contar")
        print("0. Volver")
        return input("Opción: ").strip()

    def msg(self, texto: str):
        print(f"=> {texto}")

    def mostrar_filas(self, filas: list[dict] | None):
        if not filas:
            print("Sin registros.")
            return
        for fila in filas:
            print(fila)

    def pedir_id(self) -> str:
        return input("ID entidad: ").strip()

    def pedir_texto(self) -> str:
        return input("Nombre o ID a buscar: ").strip()

    def pedir_datos(self, con_id: bool = False) -> dict:
        datos = {}

        if con_id:
            datos["id_val"] = input("ID entidad a actualizar: ").strip()

        datos["nombre"] = input("Nombre: ").strip()
        activo = input("¿Está activa? (s/n): ").strip().lower()
        datos["activo"] = "1" if activo in ("s", "si", "sí", "1") else "0"

        return datos

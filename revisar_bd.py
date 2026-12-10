
print("INICIANDO REVISION...")

try:
    from models.database import DatabaseConnection

    conexion = DatabaseConnection().conectar()
    cursor = conexion.cursor()

    print("CONEXION EXITOSA")

    cursor.execute("SHOW TABLES")
    tablas = cursor.fetchall()

    for tabla in tablas:
        nombre = tabla[0]
        print(f"\n--- TABLA: {nombre} ---")

        cursor.execute(f"DESCRIBE `{nombre}`")

        for columna in cursor.fetchall():
            print(columna)

    cursor.close()
    conexion.close()

    print("\nREVISION TERMINADA")

except Exception as error:
    print("ERROR:", error)

input("\nPresiona ENTER para cerrar...")

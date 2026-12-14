# Sistema de Gestion Hospitalaria

Aplicacion de escritorio desarrollada en Python con Tkinter y arquitectura MVC, conectada a MySQL.

## Funcionalidades

- Gestion de pacientes.
- Gestion de medicos.
- Gestion de consultorios.
- Gestion de citas medicas.
- Gestion de medicamentos.
- Gestion de ordenes y detalles.
- Operaciones CRUD.
- Control de acceso mediante usuarios y roles.
- Generacion de reportes en PDF y Excel.

## Tecnologias

- Python
- Tkinter
- MySQL
- mysql-connector-python
- ReportLab
- OpenPyXL
- PyCharm

## Requisitos

- Python 3.13 o compatible.
- MySQL Server.
- Base de datos salud_integral.

## Instalacion

1. Clonar el repositorio.
2. Crear un entorno virtual.
3. Instalar las dependencias:

   pip install mysql-connector-python reportlab openpyxl python-dotenv

4. Crear el archivo .env tomando como referencia .env.example.
5. Configurar los datos de conexion a MySQL.
6. Ejecutar el sistema:

   python main.py

## Estructura

- models: modelos y conexion a la base de datos.
- controllers: controladores.
- views: interfaces graficas.
- utils: excepciones y utilidades.
- sql: scripts SQL.

## Autor

Proyecto academico de gestion hospitalaria.

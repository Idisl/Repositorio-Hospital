import  pyodbc
""" 
Funcion que sirve para realizar la conexion a la BD, se ocupaen las funciones SQL y en las ventanas
"""
#VARIABLES PARA LA CONEXION A SQL
SERVER = r'ELCHINO\SQLEXPRESS'
DATABASE = 'Clinica'
DRIVER = '{ODBC Driver 17 for SQL Server}'


# FUNCION PARA LA CONEXION A LA BD
def get_db_connection():
    conn_str = (
        f'DRIVER={DRIVER};'
        f'SERVER={SERVER};'
        f'DATABASE={DATABASE};'
        'Trusted_Connection=yes;'
    )
    try:
        conn = pyodbc.connect(conn_str)
        return conn
    except Exception as e:
        print(f"Error de Conexion No se pudo conectar a la base de datos:\n{e}")
        return None

if get_db_connection() == None:
    print("no establecida")
else:
    print("Conexion establecida")
from ConexionBD.conexion import get_db_connection

def obtener_tipo_usuario(email):
    conn = get_db_connection()

    if conn:
        try:
            cursor = conn.cursor()

            query = """
                SELECT T.Nombre
                FROM Usuario U
                INNER JOIN TipoUsuario T
                    ON U.Id_Tipo = T.Id_Tipo
                WHERE U.Email = ?
            """

            cursor.execute(query, (email,))
            resultado = cursor.fetchone()

            if resultado:
                return resultado[0]

            return None

        except Exception as e:
            print(f"Error al obtener tipo de usuario: {e}")

        finally:
            conn.close()

    return None
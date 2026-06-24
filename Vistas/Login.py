import tkinter as tk
from tkinter import ttk, messagebox

from Registro import RegisterWindow
from ConexionBD.conexion import get_db_connection



from Vistas.Paciente.MenuPaciente import MenuPaciente
from Vistas.Paciente.DarAltaPaciente import AltaPacienteWindow
from Vistas.Doctor.MenuPrincipalDoctor import MenuMedico

import os



def paciente_existe(id_usuario):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT Id_Paciente FROM Paciente WHERE Id_Usuario = ?",
        (id_usuario,)
    )

    resultado = cursor.fetchone()

    cursor.close()
    conn.close()

    return resultado is not None

def doctor_existe(id_usuario):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT Id_Paciente FROM Paciente WHERE Id_Usuario = ?",
        (id_usuario,)
    )

    resultado = cursor.fetchone()

    cursor.close()
    conn.close()

    return resultado is not None

def validarUsuario(email,contraseña):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
        SELECT Id_Usuario
        FROM Usuario
        WHERE Email = ? AND [Contraseña] = ?
        """

        cursor.execute(query, (email, contraseña))
        resultado = cursor.fetchone()

        cursor.close()
        conn.close()

        return resultado is not None

    except Exception as e:
        print(f"Error al validar acceso: {e}")
        return False

def obtener_id_usuario_por_email(email):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
        SELECT Id_Usuario
        FROM Usuario
        WHERE Email = ?
        """
        cursor.execute(query, (email,))
        resultado = cursor.fetchone()

        cursor.close()
        conn.close()

        if resultado:
            return resultado[0]

        return None

    except Exception as e:
        print(f"Error al validar acceso: {e}")
        return False

def obtener_tipo_usuario(email):
    try:
        conn = get_db_connection()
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

        cursor.close()
        conn.close()

        if resultado:
            return resultado[0]

        return None

    except Exception as e:
        print(f"Error al obtener tipo de usuario: {e}")
        return None


def obtener_id_empleado(id_usuario):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
            SELECT Id_Empleado
            FROM Empleados
            WHERE Id_Usuario = ?
        """

        cursor.execute(query, (id_usuario,))
        resultado = cursor.fetchone()

        cursor.close()
        conn.close()

        if resultado:
            return resultado[0]

        return None

    except Exception as e:
        print(f"Error al obtener Id_Empleado: {e}")
        return None

class LoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Inicio de Sesión")
        self.root.geometry("650x480")
        self.root.resizable(False, False)
        self.root.configure(bg="#000000")

        ruta_cruz = os.path.join(
            os.path.dirname(__file__),
            "cruz.png"
        )

        self.root.logo_imagen = tk.PhotoImage(file=ruta_cruz)
        self.root.iconphoto(False, self.root.logo_imagen)



        self.center_window()
        self.create_widgets()

    def al_cerrar_menu(self, ventana_menu):
        ventana_menu.destroy()
        self.root.deiconify()

    def ejecutar_login(self):
        email = self.usuarioEntrada.get().strip()
        contrasena = self.entradaContraseña.get().strip()

        if not email or not contrasena:
            messagebox.showwarning("Atención", "Por favor llene todos los campos.")
            return

        if not validarUsuario(email, contrasena):
            messagebox.showerror("Error", "Correo o contraseña incorrectos.")
            return

        id_usuario = obtener_id_usuario_por_email(email)
        tipo_usuario = obtener_tipo_usuario(email)

        if id_usuario is None or tipo_usuario is None:
            messagebox.showerror("Error", "No se pudo obtener la información del usuario.")
            return

        messagebox.showinfo("Login exitoso", f"Bienvenido. Tipo de usuario: {tipo_usuario}")

        self.usuarioEntrada.delete(0, tk.END)
        self.entradaContraseña.delete(0, tk.END)

        self.root.iconify()
        nueva_ventana = tk.Toplevel(self.root)

        if tipo_usuario == "Recepcionista":
            id_empleado = obtener_id_empleado(id_usuario)

            if id_empleado is None:
                messagebox.showerror(
                    "Error",
                    "El usuario es Recepcionista, pero no tiene registro en Empleados."
                )
                nueva_ventana.destroy()
                self.root.deiconify()
                return

            tk.Label(
                nueva_ventana,
                text=f"Menú Recepcionista pendiente\nId Empleado: {id_empleado}",
                font=("Arial", 18)
            ).pack(padx=40, pady=40)

        elif tipo_usuario == "Paciente":
            if paciente_existe(id_usuario):
                MenuPaciente(nueva_ventana, id_usuario)
            else:
                nueva_ventana.destroy()
                #self.root.deiconify()
                AltaPacienteWindow(self.root, id_usuario, self.root.deiconify)



        elif tipo_usuario == "Doctor":
            id_empleado = obtener_id_empleado(id_usuario)

            if id_empleado is None:
                messagebox.showerror(
                    "Error",
                    "El usuario es Doctor, pero no tiene registro en Empleados."
                )
                nueva_ventana.destroy()
                self.root.deiconify()
                return

            #nueva_ventana.destroy()

            MenuMedico(nueva_ventana,id_empleado)



        elif tipo_usuario == "PersonalFarmacia":
            id_empleado = obtener_id_empleado(id_usuario)

            if id_empleado is None:
                messagebox.showerror(
                    "Error",
                    "El usuario es PersonalFarmacia, pero no tiene registro en Empleados."
                )
                nueva_ventana.destroy()
                self.root.deiconify()
                return

            tk.Label(
                nueva_ventana,
                text=f"Menú Farmacia pendiente\nId Empleado: {id_empleado}",
                font=("Arial", 18)
            ).pack(padx=40, pady=40)

        else:
            tk.Label(
                nueva_ventana,
                text=f"Usuario sin menú asignado\nTipo: {tipo_usuario}",
                font=("Arial", 18)
            ).pack(padx=40, pady=40)

        nueva_ventana.protocol(
            "WM_DELETE_WINDOW",
            lambda: self.al_cerrar_menu(nueva_ventana)
        )

    def center_window(self):
        self.root.update_idletasks()

        width = self.root.winfo_width()
        height = self.root.winfo_height()

        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)

        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def create_widgets(self):
        main_frame = tk.Frame(self.root, bg="white", padx=40, pady=40, relief="groove", bd=20)
        main_frame.pack(expand=True, fill='both')

        tk.Label(
            main_frame,
            text="Iniciar Sesión",
            font=('Arial', 24, 'bold'),
            fg="black",
            bg="white"
        ).pack(pady=(0, 30))

        tk.Label(
            main_frame,
            text="Correo:",
            font=('Courier', 11, 'bold'),
            fg="black",
            bg="white",
            anchor='w'
        ).pack(fill='x', pady=(5, 2))

        self.usuarioEntrada = ttk.Entry(main_frame, font=('Times New Roman', 11))
        self.usuarioEntrada.pack(fill='x', pady=(0, 15))

        tk.Label(
            main_frame,
            text="Contraseña:",
            font=('Courier', 11, 'bold'),
            fg="black",
            bg="white",
            anchor='w'
        ).pack(fill='x', pady=(5, 2))

        self.entradaContraseña = ttk.Entry(main_frame, font=('Times New Roman', 11), show='•')
        self.entradaContraseña.pack(fill='x', pady=(0, 20))

        self.login_button = tk.Button(
            main_frame,
            text="Iniciar Sesión",
            font=('Courier', 12, 'bold'),
            bg="#75c0f3",
            fg='black',
            relief='flat',
            pady=10,
            cursor='hand2',
            command=self.ejecutar_login
        )
        self.login_button.pack(pady=10)

        register_label = tk.Label(
            main_frame,
            text="¿No tienes cuenta? Regístrate aquí",
            font=('Arial', 9, 'bold'),
            fg='black',
            bg="white",
            cursor='hand2'
        )
        register_label.pack(pady=10)
        register_label.bind('<Button-1>', lambda e: RegisterWindow(self))

        self.login_button.bind(
            '<Enter>',
            lambda e: self.login_button.config(bg="#030058")
        )

        self.login_button.bind(
            '<Leave>',
            lambda e: self.login_button.config(bg="#75c0f3")
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = LoginApp(root)
    root.mainloop()

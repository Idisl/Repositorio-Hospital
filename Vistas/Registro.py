import tkinter as tk
import pyodbc
from tkinter import ttk, messagebox
from Vistas.verificarContrasena import esSegura
from ConexionBD.conexion import get_db_connection
import  os


def correo_existe(email):
    try:
        conexion = get_db_connection()
        cursor = conexion.cursor()

        cursor.execute("SELECT COUNT(*) FROM Usuario WHERE Email = ?", (email,))
        resultado = cursor.fetchone()

        cursor.close()
        conexion.close()

        return resultado[0] > 0

    except Exception as e:
        print("Error al verificar correo:", e)
        return False


def usuario_existe(nombre_usuario):
    try:
        conexion = get_db_connection()
        cursor = conexion.cursor()

        cursor.execute("SELECT COUNT(*) FROM Usuario WHERE Nombre_Usuario = ?", (nombre_usuario,))
        resultado = cursor.fetchone()

        cursor.close()
        conexion.close()

        return resultado[0] > 0

    except Exception as e:
        print("Error al verificar usuario:", e)
        return False


def insertar_usuario(datos):
    try:
        conexion = get_db_connection()
        cursor = conexion.cursor()

        nombre_usuario = datos['nombre_usuario']
        email = datos['email']
        password = datos['password']

        # Ajusta este Id_Tipo según tu tabla TipoUsuario.
        # Por ejemplo: 1 = Sin asignar / Pendiente / Paciente
        id_tipo = 1

        cursor.execute("""
            INSERT INTO Usuario (Id_Tipo, Nombre_Usuario, [Contraseña], Email)
            VALUES (?, ?, ?, ?)
        """, id_tipo, nombre_usuario, password, email)

        conexion.commit()
        cursor.close()
        conexion.close()
        return True

    except Exception as e:
        messagebox.showerror("Error SQL", str(e))
        print("Error al insertar usuario:", e)
        return False


class RegisterWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent.root)
        self.window.title("Registro de Usuario")
        self.window.geometry("650x500")
        self.window.configure(bg="#000000")
        self.window.transient(parent.root)
        self.window.grab_set()

        ruta_cruz = os.path.join(
            os.path.dirname(__file__),
            "cruz.png"
        )

        self.window.logo_imagen = tk.PhotoImage(file=ruta_cruz)
        self.window.iconphoto(False, self.window.logo_imagen)

        main_frame = tk.Frame(self.window, bg="white", padx=40, pady=20, relief="groove", bd = 20)
        main_frame.pack(expand=True, fill='both')

        tk.Label(
            main_frame,
            text="Crear Cuenta",
            font=('Arial', 20, 'bold'),
            fg="black",
            bg="white"
        ).pack(pady=(0, 15))

        self.entries = {}

        fields = [
            ("Nombre de usuario:", "nombre_usuario"),
            ("Email:", "email"),
            ("Contraseña:", "password"),
            ("Confirmar Contraseña:", "confirm_password")
        ]

        for label_text, key in fields:
            tk.Label(
                main_frame,
                text=label_text,
                font=('Arial', 10),
                fg="black",
                bg="white",
                anchor='w'
            ).pack(fill='x', pady=(2, 0))

            show_char = '•' if "password" in key else None

            entry = ttk.Entry(main_frame, font=('Arial', 10), show=show_char)
            entry.pack(fill='x', pady=(0, 8))
            self.entries[key] = entry

        tk.Button(
            main_frame,
            text="Registrarse",
            font=('Courier', 11, 'bold'),
            bg="#91d7ae",
            fg='#000000',
            relief='flat',
            pady=10,
            cursor='hand2',
            command=self.registrar_usuario
        ).pack(pady=25)

    def validar_campos(self):
        campos_obligatorios = [
            ('nombre_usuario', 'Nombre de usuario'),
            ('email', 'Email'),
            ('password', 'Contraseña'),
            ('confirm_password', 'Confirmar Contraseña')
        ]

        for clave, nombre_mostrar in campos_obligatorios:
            valor = self.entries[clave].get().strip()

            if not valor:
                messagebox.showwarning(
                    "Campo vacío",
                    f"El campo '{nombre_mostrar}' es obligatorio."
                )
                self.entries[clave].focus_set()
                return False

        nombre_usuario = self.entries['nombre_usuario'].get().strip()
        email = self.entries['email'].get().strip()
        pass1 = self.entries['password'].get()
        pass2 = self.entries['confirm_password'].get()

        if pass1 != pass2:
            messagebox.showerror("Error", "Las contraseñas no coinciden.")
            self.entries['confirm_password'].focus_set()
            return False

        if not esSegura(pass1):
            messagebox.showerror(
                "Seguridad",
                "La contraseña no es lo suficientemente segura.\n\n"
                "Debe tener al menos:\n"
                "• 8 caracteres\n"
                "• Una mayúscula y una minúscula\n"
                "• Un número\n"
                "• Un carácter especial (@$!%*?&)"
            )
            return False

        if correo_existe(email):
            messagebox.showerror(
                "Correo duplicado",
                "Este correo electrónico ya se encuentra registrado."
            )
            self.entries['email'].focus_set()
            return False

        if usuario_existe(nombre_usuario):
            messagebox.showerror(
                "Usuario duplicado",
                "Este nombre de usuario ya existe."
            )
            self.entries['nombre_usuario'].focus_set()
            return False

        return True

    def registrar_usuario(self):
        if self.validar_campos():
            datos = {
                key: entry.get().strip()
                for key, entry in self.entries.items()
            }

            if insertar_usuario(datos):
                messagebox.showinfo("Éxito", "Usuario registrado correctamente.")
                self.window.destroy()
            else:
                messagebox.showerror("Error", "No se pudo registrar el usuario.")


import sys
import os
import tkinter as tk
from tkinter import ttk, messagebox
from ConexionBD.conexion import get_db_connection

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


class AltaRolWindow:
    def __init__(self, parent, callback):
        self.window = tk.Toplevel(parent)
        self.window.title("Asignación de Roles y Seguridad")
        self.window.geometry("600x800")
        self.window.configure(bg="#000000")

        self.callback = callback
        self.window.protocol("WM_DELETE_WINDOW", self.finalizar)

        ruta_cruz = os.path.join(
            os.path.dirname(__file__),
            "cruz.png"
        )

        self.window.logo_imagen = tk.PhotoImage(file=ruta_cruz)
        self.window.iconphoto(False, self.window.logo_imagen)

        container = tk.Frame(
            self.window,
            bg="white",
            padx=20,
            pady=20,
            relief="ridge",
            bd=20
        )
        container.pack(expand=True, fill="both")

        canvas = tk.Canvas(
            container,
            bg="white",
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=canvas.yview
        )

        self.main_frame = tk.Frame(
            canvas,
            bg="white",
            padx=30,
            pady=20
        )

        self.main_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.main_frame, anchor="nw", width=500)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        tk.Label(
            self.main_frame,
            text="ALTA DE NUEVO USUARIO Y ROL",
            font=("Arial", 18, "bold"),
            fg="black",
            bg="white"
        ).pack(pady=(0, 20))

        tk.Label(
            self.main_frame,
            text="Nombre de Usuario:",
            font=("Arial", 10),
            fg="black",
            bg="white"
        ).pack(anchor="w")

        self.ent_nombre_usuario = ttk.Entry(self.main_frame, font=("Arial", 11))
        self.ent_nombre_usuario.pack(fill="x", pady=(5, 15))

        tk.Label(
            self.main_frame,
            text="Contraseña:",
            font=("Arial", 10),
            fg="black",
            bg="white"
        ).pack(anchor="w")

        self.ent_password = ttk.Entry(self.main_frame, font=("Arial", 11), show="*")
        self.ent_password.pack(fill="x", pady=(5, 15))

        tk.Label(
            self.main_frame,
            text="Correo del Usuario:",
            font=("Arial", 10),
            fg="black",
            bg="white"
        ).pack(anchor="w")

        self.ent_email = ttk.Entry(self.main_frame, font=("Arial", 11))
        self.ent_email.pack(fill="x", pady=(5, 15))

        tk.Label(
            self.main_frame,
            text="Tipo de Rol:",
            font=("Arial", 10),
            fg="black",
            bg="white"
        ).pack(anchor="w")

        self.combo_rol = ttk.Combobox(
            self.main_frame,
            values=["Paciente", "Doctor", "Recepcionista"],
            state="readonly",
            font=("Arial", 10)
        )
        self.combo_rol.pack(fill="x", pady=(5, 20))
        self.combo_rol.bind("<<ComboboxSelected>>", self.actualizar_formulario)

        self.form_dinamico = tk.Frame(self.main_frame, bg="white")
        self.form_dinamico.pack(fill="both", expand=True)

        self.inputs = {}

        self.btn_guardar = tk.Button(
            self.main_frame,
            text="CONFIRMAR Y DAR DE ALTA",
            font=("Arial", 12, "bold"),
            bg="#3498DB",
            fg="white",
            relief="flat",
            pady=10,
            cursor="hand2",
            command=self.ejecutar_alta
        )
        self.btn_guardar.pack(fill="x", pady=20)

    def finalizar(self):
        self.window.destroy()
        self.callback()

    def obtener_opciones(self, tabla, col_id, col_nombre):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(f"SELECT {col_id}, {col_nombre} FROM {tabla}")
            datos = [f"{r[0]} - {r[1]}" for r in cursor.fetchall()]
            conn.close()
            return datos
        except Exception:
            return []

    def obtener_id_tipo_usuario(self, rol):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT Id_Tipo FROM TipoUsuario WHERE Nombre = ?", (rol,))
            res = cursor.fetchone()
            conn.close()
            return res[0] if res else None
        except Exception:
            return None

    def limpiar_formulario(self):
        for widget in self.form_dinamico.winfo_children():
            widget.destroy()
        self.inputs = {}

    def crear_label(self, texto):
        tk.Label(
            self.form_dinamico,
            text=texto,
            fg="black",
            bg="white",
            font=("Arial", 10)
        ).pack(anchor="w", pady=(5, 0))

    def crear_entry(self, key, label):
        self.crear_label(label)
        ent = ttk.Entry(self.form_dinamico)
        ent.pack(fill="x")
        self.inputs[key] = ent
        return ent

    def crear_combo(self, key, label, values, editable=False):
        self.crear_label(label)
        cb = ttk.Combobox(
            self.form_dinamico,
            values=values,
            state="normal" if editable else "readonly"
        )
        cb.pack(fill="x")
        self.inputs[key] = cb
        return cb

    def actualizar_formulario(self, event):
        self.limpiar_formulario()
        rol = self.combo_rol.get()

        self.crear_entry("nombre", "Nombre:")
        self.crear_entry("apellido_pat", "Apellido Paterno:")
        self.crear_entry("apellido_mat", "Apellido Materno (opcional):")
        self.crear_entry("fecha_nac", "Fecha de Nacimiento (AAAA-MM-DD):")
        self.crear_entry("telefono", "Teléfono:")
        self.crear_combo("sexo", "Sexo:", ["M", "F"])

        if rol == "Paciente":
            pass

        elif rol in ["Doctor", "Recepcionista"]:
            self.crear_entry("fecha_ingreso", "Fecha de Ingreso (AAAA-MM-DD):")
            self.crear_entry("curp", "CURP:")
            self.crear_entry("sueldo", "Sueldo:")
            self.crear_combo("estatus", "Estatus:", ["Activo", "Inactivo"])

            if rol == "Doctor":
                self.crear_combo(
                    "id_esp",
                    "Especialidad:",
                    self.obtener_opciones("Especialidades", "Id_Especialidad", "Nombre")
                )
                self.crear_combo(
                    "id_cons",
                    "Consultorio:",
                    self.obtener_opciones("Consultorio", "Id_Consultorio", "Numero")
                )
                self.crear_entry("cedula", "Cédula Profesional:")
                self.crear_entry("rfc", "RFC:")

            elif rol == "Recepcionista":
                self.crear_entry("ventanilla", "Ventanilla Asignada:")

    def get_val(self, key):
        widget = self.inputs.get(key)
        if widget is None:
            return None

        val = widget.get().strip()

        if not val:
            return None

        if " - " in val:
            return val.split(" - ")[0]

        return val

    def ejecutar_alta(self):
        nombre_usuario = self.ent_nombre_usuario.get().strip()
        password = self.ent_password.get().strip()
        email = self.ent_email.get().strip()
        rol = self.combo_rol.get()

        if not nombre_usuario or not password or not rol:
            return messagebox.showwarning(
                "Error",
                "Nombre de Usuario, Contraseña y Rol son obligatorios"
            )

        nombre = self.get_val("nombre")
        apellido_pat = self.get_val("apellido_pat")
        apellido_mat = self.get_val("apellido_mat")
        fecha_nac = self.get_val("fecha_nac")
        telefono = self.get_val("telefono")
        sexo = self.get_val("sexo")

        if not nombre or not apellido_pat:
            return messagebox.showwarning(
                "Error",
                "Nombre y Apellido Paterno son obligatorios"
            )

        id_tipo = self.obtener_id_tipo_usuario(rol)

        if not id_tipo:
            return messagebox.showerror(
                "Error",
                f"No existe un TipoUsuario llamado '{rol}' en la base de datos."
            )

        conexion = None

        try:
            conexion = get_db_connection()
            cursor = conexion.cursor()

            try:
                cursor.execute("""
                    INSERT INTO Usuario (Id_Tipo, Nombre_Usuario, [Contraseña], Email)
                    OUTPUT INSERTED.Id_Usuario
                    VALUES (?, ?, ?, ?)
                """, id_tipo, nombre_usuario, password, email or None)

                id_usuario = cursor.fetchone()[0]

            except Exception as e:
                if "UQ_Usuario_Email" in str(e) or "duplicate" in str(e).lower():
                    return messagebox.showerror(
                        "Error",
                        "Ya existe un usuario registrado con ese correo."
                    )
                raise

            if rol == "Paciente":
                cursor.execute("""
                    INSERT INTO Paciente
                        (Id_Usuario, Nombre, Apellido_Pat, Apellido_Mat,
                         Fecha_Nac, Telefono, Sexo)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, id_usuario, nombre, apellido_pat, apellido_mat,
                     fecha_nac, telefono, sexo)

            elif rol in ["Doctor", "Recepcionista"]:
                fecha_ingreso = self.get_val("fecha_ingreso")
                curp = self.get_val("curp")
                sueldo = self.get_val("sueldo")
                estatus = self.get_val("estatus") or "Activo"

                cursor.execute("""
                    INSERT INTO Empleados
                        (Id_Usuario, Nombre, Apellido_Pat, Apellido_Mat,
                         Fecha_Nacimiento, Fecha_Ingreso, Estatus, Curp,
                         Telefono, Sueldo, Sexo)
                    OUTPUT INSERTED.Id_Empleado
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, id_usuario, nombre, apellido_pat, apellido_mat,
                     fecha_nac, fecha_ingreso, estatus, curp,
                     telefono, sueldo, sexo)

                id_empleado = cursor.fetchone()[0]

                if rol == "Doctor":
                    id_esp = self.get_val("id_esp")
                    id_cons = self.get_val("id_cons")
                    cedula = self.get_val("cedula")
                    rfc = self.get_val("rfc")

                    if not id_esp:
                        return messagebox.showwarning(
                            "Error",
                            "Debes seleccionar una Especialidad"
                        )

                    cursor.execute("""
                        INSERT INTO Doctores
                            (Id_Empleado, Id_Especialidad, RFC, Cedula, Id_Consultorio)
                        VALUES (?, ?, ?, ?, ?)
                    """, id_empleado, id_esp, rfc, cedula, id_cons)

                elif rol == "Recepcionista":
                    ventanilla = self.get_val("ventanilla")

                    cursor.execute("""
                        INSERT INTO Recepcionista
                            (Id_Empleado, VentanillaAsignada)
                        VALUES (?, ?)
                    """, id_empleado, ventanilla)

            conexion.commit()

            messagebox.showinfo(
                "Éxito",
                f"Usuario '{nombre_usuario}' creado y registrado correctamente como {rol}."
            )

            self.window.destroy()

        except Exception as e:
            if conexion:
                conexion.rollback()

            messagebox.showerror(
                "Error de Base de Datos",
                f"Detalle técnico: {str(e)}"
            )

        finally:
            if conexion:
                conexion.close()

            self.finalizar()
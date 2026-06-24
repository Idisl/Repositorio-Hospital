import tkinter as tk
from tkinter import ttk, messagebox
from ConexionBD.conexion import get_db_connection

import os





class AltaPacienteWindow:
    def __init__(self, parent, id_usuario_logueado, callback):
        self.window = tk.Toplevel(parent)
        self.window.title("Alta Paciente")
        self.window.geometry("550x700")
        self.window.configure(bg="#000000")

        ruta_cruz = os.path.join(
            os.path.dirname(__file__),
            "cruz.png"
        )

        self.window.logo_imagen = tk.PhotoImage(file=ruta_cruz)
        self.window.iconphoto(False, self.window.logo_imagen)

        self.id_usuario = id_usuario_logueado
        self.callback = callback

        self.window.protocol("WM_DELETE_WINDOW", self.finalizar)

        #self.main_frame = tk.Frame(self.window, bg="#000000", padx=30, pady=20)
        #self.main_frame.pack(expand=True, fill='both')

        #CONTENERDOR PRINCIPAL

        contenerdor = tk.Frame(self.window, bg="#000000")
        contenerdor.pack(fill="both", expand=True)

        #PARDE DE LA CANVAS

        self.canvas = tk.Canvas(
            contenerdor,
            bg="#000000",
            highlightthickness=0
        )
        self.canvas.pack(side="left", fill= "both", expand=True)


        #SCROLLBAR

        scrollbar = tk.Scrollbar(
            contenerdor,
            orient="vertical",
            command=self.canvas.yview
        )
        scrollbar.pack(side="right", fill="y")

        self.canvas.configure(yscrollcommand=scrollbar.set)

        #PARTE DEL FRAME

        self.main_frame = tk.Frame(
            self.canvas,
            bg="white",
            relief="ridge",
            bd = 20,
            padx=30,
            pady=20
        )

        self.canvas_window = self.canvas.create_window((0,0), window=self.main_frame, anchor="nw")
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width)
        )

        #ACTUALIZAR TAMAÑO DEL SCROLL

        self.main_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.bind_all("<MouseWheel>", self.scroll_mouse)



        tk.Label(
            self.main_frame,
            text="DATOS DEL PACIENTE",
            bg="white",
            fg="black",
            font=("Arial", 16, "bold")
        ).pack(pady=(0, 20))

        self.inputs = {}

        campos = [
            ("Nombre:", "nombre"),
            ("Apellido paterno:", "apellido_pat"),
            ("Apellido materno:", "apellido_mat"),
            ("Fecha nacimiento (YYYY-MM-DD):", "fecha_nac"),
            ("Teléfono:", "telefono"),
            ("Sexo (M/F):", "sexo"),
            ("Peso:", "peso"),
            ("Estatura:", "estatura"),
            ("Tipo de sangre:", "tipo_sangre"),
            ("Alergias(si no padece deje este campo vacio)", "alergias")
        ]

        for texto, clave in campos:
            tk.Label(
                self.main_frame,
                text=texto,
                font=("Arial", 13),
                fg="black",
                bg="white"
            ).pack(anchor="w")

            entrada = ttk.Entry(self.main_frame, font=("Arial", 11))
            entrada.pack(fill="x", pady=(5, 12))

            self.inputs[clave] = entrada

        self.btn_guardar = tk.Button(
            self.main_frame,
            text="Guardar",
            font=("Arial", 12, "bold"),
            bg="#91d7ae",
            fg="#000000",
            pady=12,
            cursor="hand2",
            command=self.ejecutar_alta
        )
        self.btn_guardar.pack(fill="x", pady=7.5)

    def scroll_mouse(self, event):
        self.canvas.yview_scroll(
            int(-1 * (event.delta / 120)),
            "units"
    )





    def finalizar(self):
        self.window.destroy()
        if self.callback:
            self.callback()

    def obtener_valor(self, clave):
        return self.inputs[clave].get().strip()

    def validar_campos(self):
        obligatorios = [
            "nombre",
            "apellido_pat",
            "fecha_nac",
            "telefono",
            "sexo",
            "peso",
            "estatura",
            "tipo_sangre",
            #"alergias"
        ]

        for campo in obligatorios:
            if not self.obtener_valor(campo):
                messagebox.showwarning(
                    "Campos vacíos",
                    "Por favor llena todos los campos obligatorios."
                )
                return False

        sexo = self.obtener_valor("sexo").upper()

        if sexo not in ["M", "F"]:
            messagebox.showwarning(
                "Sexo inválido",
                "El sexo debe ser M o F."
            )
            return False

        try:
            float(self.obtener_valor("peso"))
            float(self.obtener_valor("estatura"))
        except ValueError:
            messagebox.showwarning(
                "Datos inválidos",
                "Peso y estatura deben ser números."
            )
            return False

        return True

    def ejecutar_alta(self):
        if not self.validar_campos():
            return

        conexion = None

        try:
            conexion = get_db_connection()
            cursor = conexion.cursor()

            cursor.execute(
                "SELECT Id_Paciente FROM Paciente WHERE Id_Usuario = ?",
                (self.id_usuario,)
            )

            if cursor.fetchone():
                messagebox.showinfo("Aviso", "Este usuario ya está dado de alta como paciente.")
                return

            nombre = self.obtener_valor("nombre")
            apellido_pat = self.obtener_valor("apellido_pat")
            apellido_mat = self.obtener_valor("apellido_mat") or None
            fecha_nac = self.obtener_valor("fecha_nac")
            telefono = self.obtener_valor("telefono")
            sexo = self.obtener_valor("sexo").upper()
            alergias = self.obtener_valor("alergias")

            peso = float(self.obtener_valor("peso"))
            estatura = float(self.obtener_valor("estatura"))
            tipo_sangre = self.obtener_valor("tipo_sangre")

            cursor.execute("""
                INSERT INTO Paciente
                (Id_Usuario, Nombre, Apellido_Pat, Apellido_Mat, Fecha_Nac, Telefono, Sexo)
                OUTPUT INSERTED.Id_Paciente
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                self.id_usuario,
                nombre,
                apellido_pat,
                apellido_mat,
                fecha_nac,
                telefono,
                sexo
            ))

            id_paciente = cursor.fetchone()[0]

            cursor.execute("""
                INSERT INTO HistorialPaciente
                (Id_Paciente, Peso, Estatura, Tipo_Sangre)
                OUTPUT INSERTED.Id_Historial
                VALUES (?, ?, ?, ?)
            """, (
                id_paciente,
                peso,
                estatura,
                tipo_sangre
            ))

            id_historial = cursor.fetchone()[0]

           # alergias_texto = self.obtener_valor("alergias")

            alergias_texto = self.obtener_valor("alergias")

            if alergias_texto:
                lista_alergias = [
                    a.strip()
                    for a in alergias_texto.split(",")
                    if a.strip()
                ]

                for alergia in lista_alergias:

                    cursor.execute("""
                        SELECT Id_Alergias
                        FROM Alergias
                        WHERE Nombre = ?
                    """, (alergia,))

                    resultado = cursor.fetchone()

                    if resultado is None:
                        cursor.execute("""
                            INSERT INTO Alergias
                            (Nombre, Descripcion)
                            OUTPUT INSERTED.Id_Alergias
                            VALUES (?, ?)
                        """, (alergia, None))

                        id_alergia = cursor.fetchone()[0]

                    else:
                        id_alergia = resultado[0]

                    cursor.execute("""
                        INSERT INTO HistorialAlergia
                        (Id_Historial, Id_Alergias, Fecha_Alergias, Observaciones)
                        VALUES (?, ?, GETDATE(), ?)
                    """, (
                        id_historial,
                        id_alergia,
                        None
                    ))





            conexion.commit()

            messagebox.showinfo("Éxito", "Paciente registrado correctamente.")
            self.finalizar()



        except Exception as e:
            if conexion:
                conexion.rollback()

            messagebox.showerror(
                "Error",
                f"No se pudo completar el registro:\n{str(e)}"
            )

        finally:
            if conexion:
                conexion.close()

if __name__ == "__main__":
     root = tk.Tk()
     root.withdraw()

     app = AltaPacienteWindow(root, 9, root.destroy)

     root.mainloop()


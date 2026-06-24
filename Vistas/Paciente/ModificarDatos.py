import tkinter as tk
from tkinter import ttk, messagebox

from django.conf.locale import bg
from psycopg import rows

import os
from ConexionBD.conexion import get_db_connection

class ModificarDatos:
    def __init__(self, parent, id_usuario, callback):
        self.window = tk.Toplevel(parent)
        self.window.title("Modificar Datos")
        self.window.geometry("600x600")
        self.window.configure(bg="white")

        ruta_cruz = os.path.join(
            os.path.dirname(__file__),
            "cruz.png"
        )

        self.window.logo_imagen = tk.PhotoImage(file=ruta_cruz)
        self.window.iconphoto(False, self.window.logo_imagen)

        self.window.transient(parent)
        self.window.grab_set()

        self.id_usuario = id_usuario
        self.callback = callback

        self.window.protocol("WM_DELETE_WINDOW", self.cerrar)

        #CONTENERDOR PARA EL SCROLLBAR

        contenedor = tk.Frame(self.window, bg="white")
        contenedor.pack(fill="both", expand=True)

        #PARTE DE LA CANVAS

        self.canvas = tk.Canvas(
            contenedor,
            bg="white",
            highlightthickness=0
        )
        self.canvas.pack(side = "left", fill="both", expand=True)

        #SCROLL

        scrollbar = tk.Scrollbar(
            contenedor,
            orient="vertical",
            command=self.canvas.yview
        )

        self.canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")

        #FRAME

        self.main_frame = tk.Frame(
            self.canvas,
            bg="white",
            padx=30,
            pady=20,
            relief= 'ridge',
            bd= 20
        )

        self.canvas_window = self.canvas.create_window(
            (0,0),
            window=self.main_frame,
            anchor="nw"
        )
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(
                self.canvas_window,
                width=e.width
            )
        )
        #ACTUALIZAR TAMAÑO DEL SCROLL

        self.main_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        self.canvas.bind_all("<MouseWheel>", self.scroll_mouse)


        #PARTE DE LA INTERFAZ

        tk.Label(
            self.main_frame,
            text= "Modificar datos",
            bg = "white",
            fg = "black",
            font=("Arial", 16, "bold")
        ).pack(pady=(0, 20))

        # Crea un diccionario
        # vacio para despues poderlo usar
        # y entonces recibir lainformacion que meta el usuario
        self.inputs = {}

        datosP = [
                ("Telefono:", "telefono"),
                ("Email:", "email"),
                ("Nueva Contraseña:","contraseña"),
                ("Confirmar Contraseña:", "Concontraseña"),
            ]

        InfoM =[
                ("Peso:", "peso"),
                ("Estatura:", "estatura"),
                ("Tipo de sangre:", "tipo_sangre"),
                ("Alergias", "alergias")
            ]

        tk.Label(
            self.main_frame,
            text="Datos personales",
            font=("Arial", 14),
            fg="black",
            bg="white"
        ).pack(anchor="w")

        for texto, clave in datosP:
            tk.Label(
                self.main_frame,
                text = texto,
                font = ("Arial", 10),
                fg = "black",
                bg = "white"
            ).pack(anchor="w")

            entrada = ttk.Entry(self.main_frame, font = ("Arial", 11))
            entrada.pack(fill="x", pady=(5, 12))

            self.inputs[clave] = entrada

        tk.Label(
            self.main_frame,
            text="Informacion Medica",
            font=("Arial", 14),
            fg="black",
            bg="white"
        ).pack(anchor="w")

        for texto, clave in InfoM:
            tk.Label(
                self.main_frame,
                text=texto,
                font=("Arial", 10),
                fg="black",
                bg="white"
            ).pack(anchor="w")

            entrada = ttk.Entry(self.main_frame, font=("Arial", 11))
            entrada.pack(fill="x", pady=(5, 12))

            self.inputs[clave] = entrada

        tk.Button(
            self.main_frame,
            text="GUARDAR CAMBIOS", font = ("Arial", 12),
            bg="#3498DB",
            fg="black",
            relief='flat',
            width=30,
            pady=20,
            cursor='hand2',
            command=self.guardar_cambios
        ).pack()


        self.cargarDatos()



    def scroll_mouse(self, event):
        self.canvas.yview_scroll(
            int(-1 * (event.delta / 120)),
           "units"
        )

    def cargarDatos(self):
        try:
            #print("Entró a cargarDatos")
            conn = get_db_connection()
            #print("Conectó a BD")
            cursor = conn.cursor()
            #print("Creó cursor")
            query = """
                SELECT
                    P.Telefono,
                    U.Email,
                    U.[Contraseña],
                    HP.Peso,
                    HP.Estatura,
                    HP.Tipo_Sangre,
                    STRING_AGG(A.Nombre, ', ') AS Alergias
                FROM Usuario U
                INNER JOIN Paciente P
                    ON U.Id_Usuario = P.Id_Usuario
                INNER JOIN HistorialPaciente HP
                    ON P.Id_Paciente = HP.Id_Paciente
                LEFT JOIN HistorialAlergia HA
                    ON HP.Id_Historial = HA.Id_Historial
                LEFT JOIN Alergias A
                    ON HA.Id_Alergias = A.Id_Alergias
                WHERE U.Id_Usuario = ?
                GROUP BY
                    P.Telefono,
                    U.Email,
                    U.[Contraseña],
                    HP.Peso,
                    HP.Estatura,
                    HP.Tipo_Sangre
            """
            cursor.execute(query, (self.id_usuario,))
            #print("Ejecutó query")
            row = cursor.fetchone()
            #print("ROW =", row)

            if row:
                self.inputs["telefono"].insert(0, str(row[0]) if row[0] else "")
                self.inputs["email"].insert(0, str(row[1]) if row[1] else "")

                contraseña_actual = str(row[2]) if row[2] else ""
                self.inputs["contraseña"].insert(0, contraseña_actual)
                self.inputs["Concontraseña"].insert(0, contraseña_actual)

                self.inputs["peso"].insert(0, str(row[3]) if row[3] else "")
                self.inputs["estatura"].insert(0, str(row[4]) if row[4] else "")
                self.inputs["tipo_sangre"].insert(0, str(row[5]) if row[5] else "")
                self.inputs["alergias"].insert(0, str(row[6]) if row[6] else "")

            conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los datos: {e}")

    def guardar_cambios(self):
        conn = None

        try:
            pwd = self.inputs["contraseña"].get().strip()
            cpwd = self.inputs["Concontraseña"].get().strip()

            if pwd != cpwd:
                messagebox.showerror(
                    "Error",
                    "Las contraseñas no coinciden."
                )
                return

            def limpiar_decimal(valor):
                if not valor or valor.strip() == "":
                    return None
                try:
                    return float(valor.replace(",", "."))
                except ValueError:
                    return None

            telefono = self.inputs["telefono"].get().strip()
            email = self.inputs["email"].get().strip()
            peso = limpiar_decimal(self.inputs["peso"].get())
            estatura = limpiar_decimal(self.inputs["estatura"].get())
            tipo_sangre = self.inputs["tipo_sangre"].get().strip()
            alergias_texto = self.inputs["alergias"].get().strip()

            conn = get_db_connection()
            cursor = conn.cursor()

            # Usuario
            cursor.execute("""
                UPDATE Usuario
                SET Email = ?,
                    [Contraseña] = ?
                WHERE Id_Usuario = ?
            """, (email, pwd, self.id_usuario))

            # Paciente
            cursor.execute("""
                UPDATE Paciente
                SET Telefono = ?
                WHERE Id_Usuario = ?
            """, (telefono, self.id_usuario))

            # Obtener Id_Paciente
            cursor.execute("""
                SELECT Id_Paciente
                FROM Paciente
                WHERE Id_Usuario = ?
            """, (self.id_usuario,))

            row = cursor.fetchone()

            if not row:
                raise Exception("No se encontró el paciente asociado al usuario.")

            id_paciente = row[0]

            # HistorialPaciente
            cursor.execute("""
                UPDATE HistorialPaciente
                SET Peso = ?,
                    Estatura = ?,
                    Tipo_Sangre = ?
                WHERE Id_Paciente = ?
            """, (peso, estatura, tipo_sangre, id_paciente))

            # Obtener Id_Historial
            cursor.execute("""
                SELECT Id_Historial
                FROM HistorialPaciente
                WHERE Id_Paciente = ?
            """, (id_paciente,))

            row = cursor.fetchone()

            if not row:
                raise Exception("No se encontró historial médico del paciente.")

            id_historial = row[0]

            # Borrar alergias anteriores
            cursor.execute("""
                DELETE FROM HistorialAlergia
                WHERE Id_Historial = ?
            """, (id_historial,))

            # Insertar nuevas alergias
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

                    if resultado:
                        id_alergia = resultado[0]
                    else:
                        cursor.execute("""
                            INSERT INTO Alergias
                            (Nombre, Descripcion)
                            OUTPUT INSERTED.Id_Alergias
                            VALUES (?, ?)
                        """, (alergia, None))

                        id_alergia = cursor.fetchone()[0]

                    cursor.execute("""
                        INSERT INTO HistorialAlergia
                        (Id_Historial, Id_Alergias, Fecha_Alergias, Observaciones)
                        VALUES (?, ?, GETDATE(), ?)
                    """, (id_historial, id_alergia, None))

            conn.commit()

            messagebox.showinfo(
                "Éxito",
                "Perfil actualizado correctamente."
            )

           # self.window.destroy()

            messagebox.showinfo(
                "Éxito",
                "Perfil actualizado correctamente."
            )

            self.cerrar()

        except Exception as e:
            if conn:
                conn.rollback()

            messagebox.showerror(
                "Error",
                f"No se pudo guardar la información:\n{e}"
            )

        finally:
            if conn:
                conn.close()

    def cerrar(self):
        self.window.grab_release()
        self.window.destroy()

        #if self.callback:
        #    self.callback()




if __name__ == "__main__":
     root = tk.Tk()
     #root.withdraw()

     app = ModificarDatos(root, 22, root.destroy)

     root.mainloop()
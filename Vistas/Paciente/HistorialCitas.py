import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from ConexionBD.conexion import get_db_connection
from Vistas.Doctor import HistorialCita
import os


class HistorialCitas:
    def __init__(self, id_Usuario, callback = None):
        self.window = tk.Toplevel()
        self.window.title("Historial")
        self.window.geometry("950x600")
        self.window.configure(bg="#000000")

        self.id_Usuario = id_Usuario
        self.callback = callback
        self.window.protocol("WM_DELETE_WINDOW", self.finalizar)

        self.id_paciente = None
        self.nombre_paciente = ""

        ruta_cruz = os.path.join(
            os.path.dirname(__file__),
            "cruz.png"
        )

        self.window.logo_imagen = tk.PhotoImage(file=ruta_cruz)
        self.window.iconphoto(False, self.window.logo_imagen)

        self.obtener_datos_paciente()



        main_frame = tk.Frame(
            self.window,
            bg="white",
            padx=20,
            pady=20,
            relief = 'ridge',
            bd=20
        )
        main_frame.pack(expand=True, fill="both")

        tk.Label(
            main_frame,
            text = f"Historial medico de: {self.nombre_paciente.upper()}",
            font=("Arial", 15, "bold"),
            fg="black",
            bg="white",
        ).pack(pady=(0,20))

        table_frame = tk.Frame(main_frame, bg="#1a1a1a")
        table_frame.pack(expand=True, fill='both')

        columnas = ("ID Cita", "Doctor", "Especialidad", "Fecha y Hora", "Estatus", "Costo")
        self.tree = ttk.Treeview(table_frame, columns=columnas, show='headings', height=15)

        for col in columnas:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor='center', width=140)

        # Configuración de etiquetas de color (Tags)
        self.tree.tag_configure("Pendiente", background="#FFF3CD")  # Amarillo
        self.tree.tag_configure("Pagada", background="#D1E7FF")  # Azul
        self.tree.tag_configure("Atendida", background="#D4EDDA")  # Verde
        self.tree.tag_configure("Cancelada", background="#F8D7DA")  # Rojo

        self.tree.pack(side='left', expand=True, fill='both')

        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scroll.pack(side='right', fill='y')
        self.tree.configure(yscrollcommand=scroll.set)

        # Botón cerrar
        tk.Button(main_frame, text="REGRESAR AL MENÚ", font=('Arial', 10, 'bold'),
                  bg="#607D8B", fg="white", pady=10, command=self.finalizar).pack(pady=20)

        self.cargar_historial()

    def obtener_datos_paciente (self):
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                query = """
                    SELECT P.Id_Paciente, P.Nombre + ' ' + P.Apellido_Pat 
                    FROM Paciente P
                    JOIN Usuario U ON P.Id_Usuario = U.Id_Usuario
                    WHERE U.Id_Usuario = ?
                """
                cursor.execute(query, (self.id_Usuario,))
                res = cursor.fetchone()
                if res:
                    self.id_paciente = res[0]
                    self.nombre_paciente = res[1]
                else:
                    messagebox.showerror("Error", "No se pudo obtener datos paciente")
                    self.window.destroy()

            finally:
                conn.close()

    def cargar_historial(self, fecha=None, estatus=None):
        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = None

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute("EXEC sp_CancelarCitasFaltaPago")
            conn.commit()

            query = """
                SELECT
                    C.Id_Cita,

                    E.Nombre + ' ' +
                    E.Apellido_Pat + ' ' +
                    ISNULL(E.Apellido_Mat, '') AS Doctor,

                    ESP.Nombre AS Especialidad,

                    C.Fecha_Cita,
                    C.Hora_Inicio,

                    EST.Nombre AS Estatus,

                    ESP.Costo

                FROM Citas C

                INNER JOIN Doctores D
                    ON C.Id_Doctor = D.Id_Doctor

                INNER JOIN Empleados E
                    ON D.Id_Empleado = E.Id_Empleado

                INNER JOIN Especialidades ESP
                    ON D.Id_Especialidad = ESP.Id_Especialidad

                INNER JOIN Estatus_Cita EST
                    ON C.Id_Estatus = EST.Id_Estatus

                WHERE C.Id_Paciente = ?
            """

            params = [self.id_paciente]

            if fecha:
                try:
                    fecha_sql = datetime.strptime(fecha, "%d/%m/%Y").date()
                    query += " AND C.Fecha_Cita = ?"
                    params.append(fecha_sql)
                except ValueError:
                    messagebox.showerror(
                        "Error",
                        "Formato de fecha inválido (DD/MM/AAAA)"
                    )
                    return

            if estatus:
                query += " AND EST.Nombre = ?"
                params.append(estatus)

            query += """
                ORDER BY
                    C.Fecha_Cita DESC,
                    C.Hora_Inicio DESC
            """

            cursor.execute(query, params)

            for c in cursor.fetchall():
                fecha_formateada = (
                    f"{c[3].strftime('%d/%m/%Y')} {str(c[4])[:5]}"
                )

                estatus_texto = c[5]
                estatus_lower = estatus_texto.lower()

                if "cancelada" in estatus_lower:
                    tag = "Cancelada"
                elif "pendiente" in estatus_lower:
                    tag = "Pendiente"
                elif "atendida" in estatus_lower:
                    tag = "Atendida"
                elif "pagada" in estatus_lower:
                    tag = "Pagada"
                else:
                    tag = "Agendada"

                self.tree.insert(
                    "",
                    "end",
                    values=(
                        c[0],  # Id_Cita
                        c[1],  # Doctor
                        c[2],  # Especialidad
                        fecha_formateada,  # Fecha y Hora
                        estatus_texto,  # Estatus
                        f"${float(c[6]):.2f}"  # Costo
                    ),
                    tags=(tag,)
                )

        except Exception as e:
            messagebox.showerror(
                "Error",
                f"No se pudo cargar el historial:\n{e}"
            )

        finally:
            if conn:
                conn.close()

    def finalizar(self):
        self.window.destroy()
        self.callback()

if __name__ == "__main__":
     root = tk.Tk()
     #root.withdraw()

     app = HistorialCitas( 53, root.destroy)

     root.mainloop()

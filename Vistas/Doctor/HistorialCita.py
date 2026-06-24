import tkinter as tk
from tkinter import ttk, messagebox
from ConexionBD.conexion import get_db_connection


class citasDoctor:
    def __init__(self, parent, id_doctor_fijo, callback=None):
        self.window = tk.Toplevel(parent)
        self.id_doctor = id_doctor_fijo
        self.callback = callback

        self.nombre_medico = self.obtener_nombre_medico()

        self.window.protocol("WM_DELETE_WINDOW", self.finalizar)

        self.window.title(f"Panel Médico - Dr. {self.nombre_medico}")
        self.window.geometry("900x550")

        self.crear_interfaz()
        self.actualizar_agenda()

    def obtener_nombre_medico(self):
        """Obtiene el nombre del doctor."""

        nombre = "Médico"

        conn = get_db_connection()

        if conn:
            try:
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT
                        E.Nombre + ' ' +
                        E.Apellido_Pat + ' ' +
                        ISNULL(E.Apellido_Mat,'')
                    FROM Doctores D
                    INNER JOIN Empleados E
                        ON D.Id_Empleado = E.Id_Empleado
                    WHERE D.Id_Doctor = ?
                """, (self.id_doctor,))

                resultado = cursor.fetchone()

                if resultado:
                    nombre = resultado[0]

            except Exception as e:
                print("Error al obtener nombre del médico:", e)

            finally:
                conn.close()

        return nombre

    def crear_interfaz(self):

        header = tk.Frame(self.window, bg="#2c3e50", pady=20)
        header.pack(fill="x")

        tk.Label(
            header,
            text=f"BIENVENIDO, DR. {self.nombre_medico.upper()}",
            font=("Helvetica", 16, "bold"),
            fg="white",
            bg="#2c3e50"
        ).pack()

        tk.Label(
            header,
            text=f"ID Doctor: {self.id_doctor}",
            font=("Helvetica", 9),
            fg="#bdc3c7",
            bg="#2c3e50"
        ).pack()

        frame_tabla = ttk.Frame(self.window, padding="20")
        frame_tabla.pack(fill="both", expand=True)

        columnas = (
            "ID",
            "Paciente",
            "Fecha",
            "Hora Inicio",
            "Hora Fin",
            "Estatus"
        )

        self.tree = ttk.Treeview(
            frame_tabla,
            columns=columnas,
            show="headings"
        )

        for col in columnas:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor="center")

        scrollbar = ttk.Scrollbar(
            frame_tabla,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.tag_configure(
            "atendida",
            background="#d4edda",
            foreground="#155724"
        )

        footer = tk.Frame(self.window, pady=15)
        footer.pack(fill="x")

        tk.Button(
            footer,
            text="REFRESCAR AGENDA",
            command=self.actualizar_agenda,
            bg="#3498db",
            fg="white",
            font=("Arial", 10, "bold"),
            width=20
        ).pack()

    def actualizar_agenda(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = get_db_connection()

        if conn:
            try:
                cursor = conn.cursor()

                query = """
                SELECT
                    C.Id_Cita,

                    P.Nombre + ' ' +
                    P.Apellido_Pat + ' ' +
                    ISNULL(P.Apellido_Mat,'') AS Paciente,

                    C.Fecha_Cita,
                    C.Hora_Inicio,
                    C.Hora_Fin,

                    EC.Nombre AS Estatus

                FROM Citas C

                INNER JOIN Paciente P
                    ON C.Id_Paciente = P.Id_Paciente

                INNER JOIN Estatus_Cita EC
                    ON C.Id_Estatus = EC.Id_Estatus

                WHERE C.Id_Doctor = ?

                ORDER BY
                    C.Fecha_Cita,
                    C.Hora_Inicio
                """

                cursor.execute(query, (self.id_doctor,))

                registros = cursor.fetchall()

                for fila in registros:

                    id_cita = fila[0]
                    paciente = fila[1]

                    fecha = (
                        fila[2].strftime("%d/%m/%Y")
                        if fila[2]
                        else ""
                    )

                    hora_inicio = str(fila[3]) if fila[3] else ""
                    hora_fin = str(fila[4]) if fila[4] else ""

                    estatus = fila[5]

                    if estatus.lower() == "atendida":

                        self.tree.insert(
                            "",
                            "end",
                            values=(
                                id_cita,
                                paciente,
                                fecha,
                                hora_inicio,
                                hora_fin,
                                estatus
                            ),
                            tags=("atendida",)
                        )

                    else:

                        self.tree.insert(
                            "",
                            "end",
                            values=(
                                id_cita,
                                paciente,
                                fecha,
                                hora_inicio,
                                hora_fin,
                                estatus
                            )
                        )

            except Exception as e:

                messagebox.showerror(
                    "Error",
                    f"Fallo al cargar citas:\n{e}"
                )

            finally:
                conn.close()

    def finalizar(self):

        self.window.destroy()

        if self.callback:
            self.callback()


if __name__ == "__main__":

    root = tk.Tk()
    root.withdraw()

    ID_DOCTOR_LOGUEADO = 1

    app = citasDoctor(
        root,
        ID_DOCTOR_LOGUEADO
    )

    root.mainloop()
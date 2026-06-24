import tkinter as tk
from tkinter import ttk, messagebox
import textwrap

from ConexionBD.conexion import get_db_connection


class VentanaDetalleBitacora:

    def __init__(self, parent, id_paciente, nombre_paciente, ventana_busqueda):

        self.window = tk.Toplevel(parent)
        self.window.title(f"Bitácora Detallada - {nombre_paciente}")
        self.window.geometry("1200x600")

        self.ventana_busqueda = ventana_busqueda

        self.window.protocol(
            "WM_DELETE_WINDOW",
            self.volver
        )

        tk.Label(
            self.window,
            text=f"HISTORIAL CLÍNICO: {nombre_paciente}",
            font=("Arial", 14, "bold"),
            pady=20
        ).pack()

        style = ttk.Style()

        style.configure(
            "Bitacora.Treeview",
            rowheight=60
        )

        frame = ttk.Frame(
            self.window,
            padding="10"
        )

        frame.pack(
            fill="both",
            expand=True
        )

        columnas = (
            "ID",
            "Fecha",
            "Médico",
            "Especialidad",
            "Paciente",
            "Diagnóstico",
            "Consultorio"
        )

        self.tree = ttk.Treeview(
            frame,
            columns=columnas,
            show="headings",
            style="Bitacora.Treeview"
        )

        for col in columnas:

            self.tree.heading(
                col,
                text=col
            )

            ancho = 300 if col == "Diagnóstico" else 140

            self.tree.column(
                col,
                width=ancho,
                anchor="nw"
            )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.cargar_datos(id_paciente)

        tk.Button(
            self.window,
            text="VOLVER A SELECCIÓN",
            command=self.volver,
            bg="#607D8B",
            fg="white",
            font=("Arial", 10, "bold"),
            pady=10
        ).pack(pady=10)

    def volver(self):

        self.window.destroy()

        if self.ventana_busqueda:
            self.ventana_busqueda.deiconify()

    def cargar_datos(self, id_paciente):

        conn = get_db_connection()

        if not conn:
            messagebox.showerror(
                "Error",
                "No fue posible conectar con la base de datos."
            )
            return

        try:

            cursor = conn.cursor()

            query = """
            SELECT
                BHC.Id_Bitacora,
                BHC.Fecha_Movimiento,

                E.Nombre + ' ' +
                E.Apellido_Pat + ' ' +
                ISNULL(E.Apellido_Mat,'') AS Medico,

                ESP.Nombre AS Especialidad,

                P.Nombre + ' ' +
                P.Apellido_Pat + ' ' +
                ISNULL(P.Apellido_Mat,'') AS Paciente,

                ISNULL(R.Diagnostico,'Sin diagnóstico') AS Diagnostico,

                ISNULL(CONVERT(VARCHAR,CN.Numero),'Sin consultorio') AS Consultorio

            FROM BitacoraHistorialCitas BHC

            INNER JOIN Doctores D
                ON BHC.Id_Doctor = D.Id_Doctor

            INNER JOIN Empleados E
                ON D.Id_Empleado = E.Id_Empleado

            INNER JOIN Especialidades ESP
                ON D.Id_Especialidad = ESP.Id_Especialidad

            INNER JOIN Paciente P
                ON BHC.Id_Paciente = P.Id_Paciente

            LEFT JOIN Receta R
                ON BHC.Id_Receta = R.Id_Receta

            LEFT JOIN Citas C
                ON BHC.Id_Cita = C.Id_Cita

            LEFT JOIN Consultorio CN
                ON C.Id_Consultorio = CN.Id_Consultorio

            WHERE BHC.Id_Paciente = ?

            ORDER BY BHC.Id_Bitacora DESC
            """

            cursor.execute(query, (id_paciente,))

            for item in self.tree.get_children():
                self.tree.delete(item)

            registros = cursor.fetchall()

            if not registros:

                self.tree.insert(
                    "",
                    "end",
                    values=(
                        "",
                        "",
                        "",
                        "",
                        "SIN REGISTROS",
                        "",
                        ""
                    )
                )

                return

            for r in registros:

                fecha = (
                    r[1].strftime("%d/%m/%Y %H:%M")
                    if r[1]
                    else "S/F"
                )

                diagnostico = "\n".join(
                    textwrap.wrap(
                        str(r[5]),
                        width=45
                    )
                )

                self.tree.insert(
                    "",
                    "end",
                    values=(
                        r[0],          # Id_Bitacora
                        fecha,         # Fecha
                        r[2],          # Médico
                        r[3],          # Especialidad
                        r[4],          # Paciente
                        diagnostico,   # Diagnóstico
                        r[6]           # Consultorio
                    )
                )

        except Exception as e:

            messagebox.showerror(
                "Error",
                f"Fallo al cargar la bitácora:\n\n{e}"
            )

        finally:

            conn.close()


if __name__ == "__main__":

    root = tk.Tk()
    root.withdraw()

    VentanaDetalleBitacora(
        root,
        1,
        "Paciente Prueba",
        root
    )

    root.mainloop()
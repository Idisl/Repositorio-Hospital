import tkinter as tk
from tkinter import ttk, messagebox
from ConexionBD.conexion import get_db_connection


class GestionCitasDoctor:

    def __init__(self, id_doctor, callback=None):

        self.id_doctor = id_doctor
        self.callback = callback

        self.window = tk.Toplevel()
        self.window.title("Solicitar Cancelación")
        self.window.geometry("1000x600")

        self.window.protocol(
            "WM_DELETE_WINDOW",
            self.finalizar
        )

        tk.Label(
            self.window,
            text="MIS CITAS PROGRAMADAS",
            font=("Arial", 16, "bold")
        ).pack(pady=15)

        columnas = (
            "ID Cita",
            "Paciente",
            "Fecha",
            "Hora Inicio",
            "Hora Fin",
            "Estatus"
        )

        self.tree = ttk.Treeview(
            self.window,
            columns=columnas,
            show="headings"
        )

        for col in columnas:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)

        self.tree.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        tk.Button(
            self.window,
            text="SOLICITAR CANCELACIÓN",
            bg="red",
            fg="white",
            font=("Arial", 11, "bold"),
            command=self.solicitar_cancelacion
        ).pack(pady=10)

        self.actualizar_tabla()

    def actualizar_tabla(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        try:

            conn = get_db_connection()
            cursor = conn.cursor()

            query = """
            SELECT
                C.Id_Cita,

                P.Nombre + ' ' +
                P.Apellido_Pat + ' ' +
                ISNULL(P.Apellido_Mat,''),

                C.Fecha_Cita,
                C.Hora_Inicio,
                C.Hora_Fin,
                E.Nombre

            FROM Citas C

            INNER JOIN Paciente P
                ON C.Id_Paciente = P.Id_Paciente

            INNER JOIN Estatus_Cita E
                ON C.Id_Estatus = E.Id_Estatus

            WHERE C.Id_Doctor = ?
            """

            cursor.execute(query, (self.id_doctor,))

            for row in cursor.fetchall():

                self.tree.insert(
                    "",
                    "end",
                    values=(
                        row[0],
                        row[1],
                        row[2],
                        row[3],
                        row[4],
                        row[5]
                    )
                )

            conn.close()

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )

    def solicitar_cancelacion(self):

        seleccionado = self.tree.focus()

        if not seleccionado:
            messagebox.showwarning(
                "Aviso",
                "Seleccione una cita."
            )
            return

        valores = self.tree.item(
            seleccionado,
            "values"
        )

        id_cita = valores[0]

        confirmar = messagebox.askyesno(
            "Cancelar cita",
            f"¿Desea cancelar la cita {id_cita} por falta de disponibilidad del doctor?\n\n"
            "El paciente recibirá un reembolso del 100%."
        )

        if not confirmar:
            return

        try:

            conn = get_db_connection()
            cursor = conn.cursor()

            # Cambiar a Cancelada
            cursor.execute("""
                UPDATE Citas
                SET Id_Estatus = 4
                WHERE Id_Cita = ?
            """, (id_cita,))

            conn.commit()
            conn.close()

            messagebox.showinfo(
                "Cita cancelada",
                "La cita fue cancelada por falta de disponibilidad del doctor.\n"
                "Se aplicará un reembolso del 100% al paciente."
            )

            self.actualizar_tabla()

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )
    def finalizar(self):

        self.window.destroy()

        if self.callback:
            self.callback()

if __name__ == "__main__":
        root = tk.Tk()
        root.withdraw()

        ID_DOCTOR_PRUEBA = 1  # cambia este ID por el doctor que quieras probar

        app = GestionCitasDoctor(
            ID_DOCTOR_PRUEBA,
            root.destroy
        )

        root.mainloop()
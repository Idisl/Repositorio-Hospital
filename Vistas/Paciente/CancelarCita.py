import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from ConexionBD.conexion import get_db_connection
import os

class CancelarCita():
    def __init__(self, parent, id_usuario, callback = None):
        self.window = tk.Toplevel(parent)
        self.window.title("Citas Pendientes")
        self.window.geometry("900x600")
        self.window.configure(bg="#000000")
        self.window.grab_set()

        self.id_usuario = id_usuario
        self.callback = callback
        self.window.protocol("WM_DELETE_WINDOW", self.finalizar)
        self.id_paciente = None

        ruta_cruz = os.path.join(
            os.path.dirname(__file__),
            "cruz.png"
        )

        self.window.logo_imagen = tk.PhotoImage(file=ruta_cruz)
        self.window.iconphoto(False, self.window.logo_imagen)

        self.obtenerIdPaciente()


        self.main_frame = tk.Frame(
            self.window,
            bg = "white",
            padx=20,
            pady=20,
            relief="ridge",
            bd=20
            )

        self.main_frame.pack(expand=True, fill="both")

        tk.Label(
            self.main_frame,
            text = "Citas Pendientes",
            font=("Arial", 16, "bold"),
            fg="black",
            bg = "white",
        ).pack(expand=True, fill="both")

        table_frame = tk.Frame(
            self.main_frame,
            bg="#1a1a1a"
        )
        table_frame.pack(expand=True, fill="both")

        columnas = ("Folio", "Médico", "Especialidad", "Fecha y Hora", "Estatus", "Costo", "ID_EST")

        self.tree = tk.ttk.Treeview(
            table_frame,
            columns = columnas,
            show="headings",
            height= 12
        )

        self.tree.pack(side="left", expand=True, fill="both")

        for col in columnas:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center", width=120)

        self.tree.column("ID_EST", width=0, stretch=tk.NO)

        self.tree.pack(side="left", expand=True, fill="both")

        scroll = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )
        scroll.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scroll.set)


        btnCandelar = tk.Frame(
            self.main_frame,
            bg = "white",
            pady=20
        )
        btnCandelar.pack(fill = 'x')

        tk.Button(
            btnCandelar,
            text= "Cancelar Cita",
            bg = "#3498DB",
            fg = "white",
            font = ("Arial", 14, "bold"),
            width=25,
            height=2,
            command = self.procesar_cancelacion_paciente
        ).pack()

        self.actualizar_tabla()
    def procesar_cancelacion_paciente(self):
        selected = self.tree.focus()

        if not selected:
            messagebox.showwarning(
                "Atención",
                "Por favor, seleccione una cita de la lista."
            )
            return

        valores = self.tree.item(selected, "values")

        id_cita = valores[0]
        fecha_cita = datetime.strptime(valores[3], "%d/%m/%Y %H:%M")
        costo_cita = float(valores[5].replace("$", "").replace(",", ""))
        id_est_actual = int(valores[6])

        ahora = datetime.now()
        diferencia = fecha_cita - ahora
        horas_anticipacion = diferencia.total_seconds() / 3600

        if horas_anticipacion < 0:
            messagebox.showerror(
                "Error",
                "No se puede cancelar una cita que ya ha ocurrido."
            )
            return

        reembolso_pct = 0

        # Si está pagada
        if id_est_actual == 2:
            if horas_anticipacion >= 48:
                reembolso_pct = 100
            elif horas_anticipacion >= 24:
                reembolso_pct = 50
            else:
                reembolso_pct = 0

        monto_reembolso = costo_cita * (reembolso_pct / 100)

        motivo = (
            f"Cancelación por Paciente "
            f"({int(horas_anticipacion)}h anticipación)"
        )

        confirmar = messagebox.askyesno(
            "Confirmar Cancelación",
            f"¿Está seguro de cancelar su cita?\n\n"
            f"Anticipación: {int(horas_anticipacion)} horas\n"
            f"Reembolso: {reembolso_pct}%\n"
            f"Monto a devolver: ${monto_reembolso:,.2f}"
        )

        if confirmar:
            self.ejecutar_cancelacion(
                id_cita,
                motivo,
                reembolso_pct,
                monto_reembolso
            )

    def ejecutar_cancelacion(self, id_cita, motivo, pct, monto):
        conn = None

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE Citas
                SET Id_Estatus = (
                    SELECT TOP 1 Id_Estatus
                    FROM Estatus_Cita
                    WHERE Nombre = 'Cancelada'
                )
                WHERE Id_Cita = ?
            """, (id_cita,))

            cursor.execute("""
                SELECT U.Email
                FROM Paciente P
                INNER JOIN Usuario U
                    ON P.Id_Usuario = U.Id_Usuario
                WHERE P.Id_Paciente = ?
            """, (self.id_paciente,))

            row = cursor.fetchone()

            if not row:
                raise Exception("No se encontró el correo del paciente.")

            email = row[0]

            conn.commit()

            cuerpo = (
                f"Confirmación de Cancelación de Cita\n\n"
                f"Folio: {id_cita}\n"
                f"Motivo: {motivo}\n"
                f"Reembolso: {pct}% (${monto:,.2f})\n\n"
                f"Si tiene derecho a reembolso, acuda a clínica con su folio."
            )

            # Si no usarás correos todavía, comenta esta línea:
            # enviar_correo(email, "Cita Cancelada Correctamente", cuerpo)

            messagebox.showinfo(
                "Éxito",
                "Cita cancelada correctamente."
            )

            self.actualizar_tabla()

        except Exception as e:
            if conn:
                conn.rollback()

            messagebox.showerror(
                "Error",
                f"No se pudo cancelar:\n{str(e)}"
            )

        finally:
            if conn:
                conn.close()

    def actualizar_tabla(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            query = """
                SELECT
                    C.Id_Cita,

                    E.Nombre + ' ' +
                    E.Apellido_Pat + ' ' +
                    ISNULL(E.Apellido_Mat, '') AS Doctor,

                    ESP.Nombre AS Especialidad,

                    C.Fecha_Cita,
                    C.Hora_Inicio,

                    EC.Nombre AS Estatus,
                    ESP.Costo,
                    EC.Id_Estatus

                FROM Citas C

                INNER JOIN Doctores D
                    ON C.Id_Doctor = D.Id_Doctor

                INNER JOIN Empleados E
                    ON D.Id_Empleado = E.Id_Empleado

                INNER JOIN Especialidades ESP
                    ON D.Id_Especialidad = ESP.Id_Especialidad

                INNER JOIN Estatus_Cita EC
                    ON C.Id_Estatus = EC.Id_Estatus

                WHERE C.Id_Paciente = ?
                  AND EC.Nombre IN ('Agendada', 'Pagada', 'Pendiente')

                ORDER BY
                    C.Fecha_Cita,
                    C.Hora_Inicio
            """

            cursor.execute(query, (self.id_paciente,))

            for row in cursor.fetchall():
                fecha_hora = f"{row[3].strftime('%d/%m/%Y')} {str(row[4])[:5]}"

                self.tree.insert(
                    "",
                    "end",
                    values=(
                        row[0],  # Folio / Id_Cita
                        row[1],  # Médico
                        row[2],  # Especialidad
                        fecha_hora,  # Fecha y Hora
                        row[5],  # Estatus
                        f"${float(row[6]):,.2f}",  # Costo
                        row[7]  # Id_Estatus oculto
                    )
                )

            conn.close()

        except Exception as e:
            messagebox.showerror("Error", str(e))


    def obtenerIdPaciente(self):
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT Id_Paciente FROM Paciente WHERE Id_Usuario = ?", (self.id_usuario,))
            res = cursor.fetchone()
            if res:
                self.id_paciente = res[0]
            conn.close()


    def finalizar(self):
        self.window.destroy()
        if self.callback: self.callback()

if __name__ == "__main__":
     root = tk.Tk()
     #root.withdraw()

     app = CancelarCita(root, 22, root.destroy)

     root.mainloop()
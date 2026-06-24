import tkinter as tk
from idlelib import query
from tkinter import ttk, messagebox
from datetime import datetime
from ConexionBD.conexion import get_db_connection
import os

class PagoCitas:
    def __init__(self, root, id_usuario, callback):
        self.window = tk.Toplevel(root)
        self.window.title('Pago de cita')
        self.window.geometry('950x650')
        self.window.configure(background='#000000')

        ruta_cruz = os.path.join(
            os.path.dirname(__file__),
            "cruz.png"
        )

        self.window.logo_imagen = tk.PhotoImage(file=ruta_cruz)
        self.window.iconphoto(False, self.window.logo_imagen)

        self.id_usuario = id_usuario
        self.callback = callback
        self.window.protocol("WM_DELETE_WINDOW", self.finalizar)

        self.id_paciente = None
        self.nombre_paciente = ""

        self.obtener_datos_paciente()

        main_frame = tk.Frame(self.window, bg='white', padx=20, pady=20, relief='ridge', bd=20)
        main_frame.pack(expand=True, fill='both')

        tk.Label(main_frame,
                 text=f"Pago de cita: {self.nombre_paciente.upper()}",
                 font=('Arial', 14, 'bold'),
                 fg='black',
                 bg='white',
        ).pack(pady=(0,20))

        #tabla
        table_frame = tk.Frame(main_frame, bg="#1a1a1a")
        table_frame.pack(expand=True, fill='both')

        columnas = ("ID Cita", "Doctor", "Especialidad", "Fecha y Hora", "Estatus", "Monto a Pagar")
        self.tree = ttk.Treeview(table_frame, columns=columnas, show='headings', height=12)

        for col in columnas:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=140, anchor='center')

        self.tree.tag_configure("Pendiente", background="#FFF3CD")
        self.tree.pack(side='left', expand=True, fill='both')

        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scroll.pack(side='right', fill='y')
        self.tree.configure(yscrollcommand=scroll.set)

        actions_frame = tk.Frame(main_frame, bg="white")
        actions_frame.pack(fill='x', pady=20)

        self.btn_pagar = tk.Button(actions_frame,
            text="PAGAR CITA SELECCIONADA",
            font=('Arial', 11, 'bold'),
            bg="#4CAF50",
            fg="white",
            padx=20, pady=10,
            command=self.procesar_pago
        )
        self.btn_pagar.pack(side='left', padx=10)

        tk.Button(actions_frame,
            text="REGRESAR",
            font=('Arial', 11, 'bold'),
            bg="#607D8B",
            fg="white",
            padx=20,
            pady=10,
            command=self.finalizar
        ).pack(side='right', padx=10)

        self.cargar_citas()

    def cargar_citas(self):
            """Carga solo las citas que NO han sido pagadas."""
            for item in self.tree.get_children():
                self.tree.delete(item)

            conn = get_db_connection()
            if conn:
                try:
                    cursor = conn.cursor()

                    query = """
                        SELECT
                            C.Id_Cita,

                            E.Nombre + ' ' +
                            E.Apellido_Pat + ' ' +
                            ISNULL(E.Apellido_Mat,'') AS Doctor,

                            ESP.Nombre AS Especialidad,

                            C.Fecha_Cita,
                            C.Hora_Inicio,

                            EC.Nombre AS Estatus,

                            ESP.Costo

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
                          AND EC.Nombre IN ('Pendiente', 'Agendada')

                        ORDER BY
                            C.Fecha_Cita,
                            C.Hora_Inicio
                    """

                    cursor.execute(query, (self.id_paciente,))

                    for c in cursor.fetchall():
                        fecha_f = f"{c[3].strftime('%d/%m/%Y')} {str(c[4])[:5]}"

                        self.tree.insert(
                            "",
                            "end",
                            values=(
                                c[0],  # Id_Cita
                                c[1],  # Doctor
                                c[2],  # Especialidad
                                fecha_f,  # Fecha + Hora
                                c[5],  # Estatus
                                f"${float(c[6]):.2f}"  # Costo
                            ),
                            tags=("Pendiente",)
                        )

                finally:
                    conn.close()

    def procesar_pago(self):
                selected_item = self.tree.selection()

                if not selected_item:
                    messagebox.showwarning(
                        "Atención",
                        "Por favor, selecciona una cita para pagar."
                    )
                    return

                valores = self.tree.item(selected_item)["values"]

                id_cita = valores[0]
                fecha_cita_str = valores[3]  # dd/mm/yyyy HH:MM
                monto_str = valores[5]

                try:
                    fecha_cita_dt = datetime.strptime(
                        fecha_cita_str,
                        "%d/%m/%Y %H:%M"
                    )

                    if fecha_cita_dt < datetime.now():
                        messagebox.showerror(
                            "Cita vencida",
                            "No se permiten pagos para citas vencidas."
                        )
                        return

                except ValueError as e:
                    messagebox.showerror(
                        "Error",
                        f"Error al procesar la fecha:\n{e}"
                    )
                    return

                try:
                    monto = float(
                        str(monto_str)
                        .replace("$", "")
                        .replace(",", "")
                        .strip()
                    )

                except ValueError:
                    messagebox.showerror(
                        "Error",
                        "El formato del costo no es válido."
                    )
                    return

                confirmar = messagebox.askyesno(
                    "Confirmar pago",
                    f"¿Desea procesar el pago de ${monto:.2f} para la cita {id_cita}?"
                )

                if not confirmar:
                    return

                conn = None

                try:
                    conn = get_db_connection()
                    cursor = conn.cursor()

                    cursor.execute("""
                        INSERT INTO PagoCita
                        (Id_Cita, FHora, Monto, Estatus_Pago, Fecha_Limite_Pago)
                        VALUES (?, GETDATE(), ?, ?, DATEADD(HOUR, 8, GETDATE()))
                    """, (
                        id_cita,
                        monto,
                        "Pagado"
                    ))

                    cursor.execute("""
                        UPDATE Citas
                        SET Id_Estatus = (
                            SELECT TOP 1 Id_Estatus
                            FROM Estatus_Cita
                            WHERE Nombre = 'Pagada'
                        )
                        WHERE Id_Cita = ?
                    """, (id_cita,))

                    conn.commit()

                    messagebox.showinfo(
                        "Éxito",
                        "Pago procesado correctamente. Su cita ahora está pagada."
                    )

                    self.cargar_citas()

                except Exception as e:
                    if conn:
                        conn.rollback()

                    messagebox.showerror(
                        "Error de transacción",
                        f"No se pudo completar el pago:\n{e}"
                    )

                finally:
                    if conn:
                        conn.close()


    def obtener_datos_paciente(self):
            conn = get_db_connection()
            if conn:
                try:
                    cursor = conn.cursor()
                    query = """
                        SELECT P.Id_paciente, P.Nombre + ' ' + P.Apellido_Pat
                        FROM Paciente p
                        JOIN Usuario U ON P.Id_Usuario = U.Id_Usuario
                        WHERE U.Id_usuario = ?
                    """
                    cursor.execute(query, (self.id_usuario,))
                    res = cursor.fetchone()
                    if res:
                        self.id_paciente = res[0]
                        self.nombre_paciente = res[1]
                    else:
                        messagebox.showerror("Error", "No se pudo obtener datos paciente")
                        self.window.destroy()
                finally:
                    conn.close()



    def finalizar(self):
        self.window.destroy()
        if self.callback:
            self.callback()

if __name__ == "__main__":
     root = tk.Tk()
     #root.withdraw()

     app = PagoCitas(root, 22, root.destroy)

     root.mainloop()

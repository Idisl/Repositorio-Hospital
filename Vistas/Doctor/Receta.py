import tkinter as tk
from tkinter import ttk, messagebox
from ConexionBD.conexion import *
from Vistas.Doctor.VentanaReceta import VentanaReceta
from Vistas.Doctor.RecetaEmitida import *


class recetasDoctor:
    def __init__(self, parent, id_doctor_fijo, callback=None):
        self.window = tk.Toplevel(parent)
        self.id_doctor = id_doctor_fijo
        self.nombre_medico = self.obtener_nombre_medico()
        self.callback = callback

        # Protocolo para cuando cierren la ventana (X roja o botón cerrar)
        self.window.protocol("WM_DELETE_WINDOW", self.finalizar)

        # Configuración de la ventana principal
        self.window.title(f"Panel Médico - Dr. {self.nombre_medico}")
        self.window.geometry("950x600")
        self.window.grab_set()  # Hace que la ventana sea modal

        self.crear_interfaz()
        self.actualizar_agenda()

    def obtener_nombre_medico(self):
        """Busca el nombre del médico en la DB según el ID de sesión."""
        conn = get_db_connection()
        nombre = "Médico"
        if conn:
            cursor = conn.cursor()
            try:
                cursor.execute("""
                               SELECT E.Nombre + ' ' +
                                      E.Apellido_Pat + ' ' +
                                      ISNULL(E.Apellido_Mat, '')
                               FROM Doctores D
                                        INNER JOIN Empleados E
                                                   ON D.Id_Empleado = E.Id_Empleado
                               WHERE D.Id_Doctor = ?
                               """, (self.id_doctor,))
                res = cursor.fetchone()
                if res:
                    nombre = res[0]
            except Exception as e:
                print(f"Error al obtener nombre: {e}")
            finally:
                conn.close()
        return nombre

    def crear_interfaz(self):
        """Define los elementos visuales con la tabla y botones inferiores."""
        # --- ENCABEZADO ---
        header = tk.Frame(self.window, bg="#2c3e50", pady=20)
        header.pack(fill="x")

        tk.Label(header, text=f"BIENVENIDO, DR. {self.nombre_medico.upper()}",
                 font=("Helvetica", 16, "bold"), fg="white", bg="#2c3e50").pack()

        tk.Label(header, text=f"ID de Sesión Activa: {self.id_doctor}",
                 font=("Helvetica", 9), fg="#bdc3c7", bg="#2c3e50").pack()

        # --- CONTENEDOR DE TABLA ---
        frame_tabla = ttk.Frame(self.window, padding="20")
        frame_tabla.pack(fill="both", expand=True)

        # ID_PAC es la columna oculta (índice 5)
        columnas = ("ID", "Paciente", "Fecha y Hora", "Estatus", "Costo", "ID_PAC")
        self.tree = ttk.Treeview(frame_tabla, columns=columnas, show="headings")

        for col in columnas:
            self.tree.heading(col, text=col)
            if col == "ID_PAC":
                self.tree.column(col, width=0, stretch=tk.NO)  # Columna invisible
            else:
                self.tree.column(col, width=140, anchor="center")

        # Scrollbar
        vsb = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        # Estilo para citas Atendidas (Verde)
        self.tree.tag_configure('atendida', background='#d4edda', foreground='#155724')

        # --- BOTONERA INFERIOR ---
        footer = tk.Frame(self.window, pady=20)
        footer.pack(fill="x")

        # Botón Refrescar
        btn_refrescar = tk.Button(footer, text="REFRESCAR AGENDA", command=self.actualizar_agenda,
                                  bg="#3498db", fg="white", font=("Arial", 10, "bold"), width=20)
        btn_refrescar.pack(side="left", padx=(180, 0))

        # Botón Emitir Receta
        btn_receta = tk.Button(footer, text="EMITIR RECETA", command=self.abrir_modulo_receta,
                               bg="#27ae60", fg="white", font=("Arial", 10, "bold"), width=20)
        btn_receta.pack(side="right", padx=(0, 180))

    def actualizar_agenda(self):
        """Consulta la DB trayendo citas Pendientes y Atendidas."""
        for i in self.tree.get_children():
            self.tree.delete(i)

        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            try:
                # Estatus 2 y 6 según tu código anterior
                query = """
                        SELECT C.Id_Cita, 

                               P.Nombre + ' ' + 
                               P.Apellido_Pat + ' ' + 
                               ISNULL(P.Apellido_Mat, '') AS Paciente, 

                               C.Fecha_Cita, 
                               C.Hora_Inicio, 
                               EC.Nombre,
                               C.Id_Paciente

                        FROM Citas C

                                 INNER JOIN Paciente P
                                            ON C.Id_Paciente = P.Id_Paciente

                                 INNER JOIN Estatus_Cita EC
                                            ON C.Id_Estatus = EC.Id_Estatus

                        WHERE C.Id_Doctor = ?

                        ORDER BY C.Fecha_Cita,
                                 C.Hora_Inicio 
                        """
                cursor.execute(query, (self.id_doctor,))

                for d in cursor.fetchall():

                    fecha_hora = (
                        f"{d[2].strftime('%d/%m/%Y')} {d[3]}"
                        if d[2] and d[3]
                        else "---"
                    )

                    estatus = d[4]

                    valores = (
                        d[0],  # Id_Cita
                        d[1],  # Paciente
                        fecha_hora,
                        estatus,
                        "---",
                        d[5]  # Id_Paciente
                    )

                    if estatus.lower() == "atendida":
                        self.tree.insert(
                            "",
                            "end",
                            values=valores,
                            tags=("atendida",)
                        )
                    else:
                        self.tree.insert(
                            "",
                            "end",
                            values=valores
                        )
            except Exception as e:
                messagebox.showerror("Error", f"Fallo al cargar citas: {e}")
            finally:
                conn.close()

    def abrir_modulo_receta(self):
        seleccion = self.tree.selection()

        if not seleccion:
            messagebox.showwarning(
                "Atención",
                "Seleccione una cita de la tabla para emitir la receta."
            )
            return

        valores = self.tree.item(seleccion)['values']

        datos_cita = {
            'id_cita': valores[0],
            'nombre_paciente': valores[1],
            'fecha_cita': valores[2],
            'id_paciente': valores[5]
        }

        messagebox.showinfo(
            "Prueba",
            f"Cita seleccionada:\n\n"
            f"ID Cita: {datos_cita['id_cita']}\n"
            f"Paciente: {datos_cita['nombre_paciente']}"
        )
        # Validar si ya está atendida (opcional)
        if valores[3] == "Atendida":
            messagebox.showinfo("Información", "Esta cita ya cuenta con una receta emitida.")
            return

        datos_cita = {
            'id_cita': valores[0],
            'nombre_paciente': valores[1],
            'fecha_cita': valores[2],
            'id_paciente': valores[5]
        }
        self.window.withdraw()
        VentanaReceta(self.window, self.id_doctor, datos_cita, self.actualizar_agenda, self.finalizarReceta)

        print(f"Abriendo receta para: {datos_cita['nombre_paciente']} (ID Paciente: {datos_cita['id_paciente']})")

    def finalizar(self):
        self.window.destroy()  # Destruye la ventana secundaria
        if self.callback:
            self.callback()

    def finalizarReceta(self):
        self.window.deiconify()


# --- PARA PRUEBAS INDEPENDIENTES ---
if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()  # Ocultar ventana principal de prueba


    def on_close():
        root.destroy()


    # Simulamos que el doctor con ID 1 inició sesión
    app = recetasDoctor(root, 1, callback=on_close)
    root.mainloop()
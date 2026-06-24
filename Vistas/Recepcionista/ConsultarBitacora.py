import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import tkinter as tk
from tkinter import ttk, messagebox
from ConexionBD.conexion import *


class VentanaBitacora:
    def __init__(self, root, callback):
        self.root = root
        self.ventana = tk.Toplevel(self.root)
        self.callback = callback

        # Protocolo para cuando cierren la ventana (X roja o botón cerrar)
        self.ventana.protocol("WM_DELETE_WINDOW", self.finalizar)

        self.ventana.title("Bitácora Historial Citas Médico Paciente")
        self.ventana.geometry("1200x600")
        self.ventana.configure(bg="white", relief="ridge",bd = 20)

        

        # Columnas alineadas con BitacoraHistorialCitas + JOINs
        self.columnas = (
            "Folio Cita", "Fecha", "Hora", "ID Paciente",
            "ID Doctor", "Estatus", "Especialidad", "Consultorio", "Usuario Mov."
        )

        self.tabla = ttk.Treeview(self.ventana, columns=self.columnas, show='headings')

        for col in self.columnas:
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=110, anchor="center")

        self.tabla.pack(expand=True, fill='both', padx=10, pady=10)
        self.cargar_datos()

    def cargar_datos(self):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            query = """
                SELECT 
                    BHC.Id_Cita AS Folio_Cita,
                    BHC.Fecha_Cita AS Fecha,
                    BHC.Hora_Cita AS Hora,
                    BHC.Id_Paciente,
                    BHC.Id_Doctor,
                    EC.Nombre AS Estatus,
                    ESP.Nombre AS Especialidad,
                    CONCAT(CN.Edificio, ' - Piso ', CN.Piso, ' - ', CN.Numero) AS Consultorio,
                    U.Nombre_Usuario AS Usuario_Mov
                FROM BitacoraHistorialCitas BHC
                INNER JOIN Citas C ON BHC.Id_Cita = C.Id_Cita
                INNER JOIN Estatus_Cita EC ON C.Id_Estatus = EC.Id_Estatus
                INNER JOIN Doctores D ON BHC.Id_Doctor = D.Id_Doctor
                INNER JOIN Especialidades ESP ON D.Id_Especialidad = ESP.Id_Especialidad
                LEFT JOIN Consultorio CN 
                    ON C.Id_Consultorio = CN.Id_Consultorio
                INNER JOIN Usuario U 
                    ON BHC.Id_Usuario = U.Id_Usuario
                ORDER BY BHC.Fecha_Movimiento DESC
            """
            cursor.execute(query)

            for row in cursor.fetchall():
                self.tabla.insert('', 'end', values=list(row))

            conn.close()
        except Exception as e:
            messagebox.showerror("Error de Base de Datos", f"Detalle: {e}")

    def finalizar(self):
        self.ventana.destroy()  # Destruye la ventana secundaria
        self.callback()
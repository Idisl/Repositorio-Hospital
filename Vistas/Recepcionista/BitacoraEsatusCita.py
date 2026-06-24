import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import tkinter as tk
from tkinter import ttk, messagebox
from ConexionBD.conexion import *


class VentanaBitacoraEstatus:
    def __init__(self, root, callback_regreso):
        self.root = root
        self.callback_regreso = callback_regreso

        self.ventana = tk.Toplevel(self.root)
        self.ventana.title("Bitácora Estatus Cita")
        self.ventana.geometry("1100x550")
        self.ventana.configure(bg="white", relief="ridge", bd =20)

        ruta_cruz = os.path.join(
            os.path.dirname(__file__),
            "cruz.png"
        )

        root.logo_imagen = tk.PhotoImage(file=ruta_cruz)
        root.iconphoto(False, root.logo_imagen)

        self.ventana.protocol("WM_DELETE_WINDOW", self.finalizar)

        tk.Label(self.ventana, text="BITÁCORA ESTATUS Y CANCELACIONES",
                 font=('Arial', 18, 'bold'), fg="#96c8fa", bg="white").pack(pady=20)

        # Columnas ajustadas a BitacoraEstatusCita
        self.columnas = (
            "Folio Bitácora",
            "ID Cita",
            "Fecha Movimiento",
            "Estatus",
            "Fecha Cita",
            "Especialidad",
            "Costo"
        )

        self.tabla = ttk.Treeview(self.ventana, columns=self.columnas, show='headings')

        anchos = {
            "Folio Bitácora": 110,
            "ID Cita": 80,
            "Fecha Movimiento": 160,
            "Estatus": 120,
            "Fecha Cita": 110,
            "Especialidad": 180,
            "Costo": 100,
        }

        for col in self.columnas:
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=anchos.get(col, 130), anchor="center")

        self.tabla.pack(expand=True, fill='both', padx=20)

        tk.Button(self.ventana, text="REGRESAR", command=self.cerrar,
                  font=('Arial', 12, 'bold'), bg="#1a1a1a", fg="#97D1F1").pack(pady=20)

        self.cargar_datos()

    def cargar_datos(self):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    BEC.Id_BitacoraEC,
                    BEC.Id_Cita,
                    CONVERT(VARCHAR, BEC.Fecha_Mov, 120) AS Fecha_Movimiento,
                    EC.Nombre AS Estatus,
                    CONVERT(VARCHAR, BEC.Fecha_Cita, 103) AS Fecha_Cita,
                    ESP.Nombre AS Especialidad,
                    BEC.Costo
                FROM BitacoraEstatusCita BEC
                INNER JOIN Estatus_Cita  EC ON BEC.Id_Estatus = EC.Id_Estatus
                INNER JOIN Especialidades ESP ON BEC.Id_Especialidad = ESP.Id_Especialidad
                ORDER BY BEC.Fecha_Mov DESC
            """)

            for row in cursor.fetchall():
                lista_row = list(row)
                # Formatear costo como moneda (índice 6)
                costo = lista_row[6]
                lista_row[6] = f"${costo:,.2f}" if costo is not None else "$0.00"
                self.tabla.insert('', 'end', values=lista_row)

            conn.close()

        except Exception as e:
            messagebox.showerror("Error de Conexión", f"No se pudo cargar la bitácora:\n{e}")

    def cerrar(self):
        self.ventana.destroy()
        self.callback_regreso()

    def finalizar(self):
        self.ventana.destroy()
        self.callback_regreso()
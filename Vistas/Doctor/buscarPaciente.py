import tkinter as tk
from tkinter import ttk
import pyodbc
from ConexionBD.conexion import *
from Vistas.Doctor.detalleBitacora import *


class VentanaBusquedaPacientes:
    def __init__(self, parent, callback=None):
        self.window = tk.Toplevel(parent)
        self.window.title("Búsqueda de Pacientes - Historial")
        self.window.geometry("700x550")
        self.callback = callback

        self.window.protocol("WM_DELETE_WINDOW", self.finalizar)

        main_frame = ttk.Frame(self.window, padding="20")
        main_frame.pack(fill="both", expand=True)

        tk.Label(main_frame, text="Busque y seleccione un paciente",
                 font=("Arial", 12, "bold")).pack(pady=(0, 15))

        # Cuadro de Búsqueda
        busqueda_frame = ttk.Frame(main_frame)
        busqueda_frame.pack(fill="x", pady=10)

        tk.Label(busqueda_frame, text="Filtrar (ID o Nombre):").pack(side="left")
        self.entry_buscar = ttk.Entry(busqueda_frame)
        self.entry_buscar.pack(side="left", fill="x", expand=True, padx=10)
        self.entry_buscar.bind("<KeyRelease>", lambda e: self.actualizar_tabla())

        # Tabla
        self.tree = ttk.Treeview(main_frame, columns=("ID", "Nombre"), show="headings", height=15)
        self.tree.heading("ID", text="ID Paciente")
        self.tree.heading("Nombre", text="Nombre Completo")
        self.tree.column("ID", width=100, anchor="center")
        self.tree.pack(fill="both", expand=True)

        tk.Button(main_frame, text="ABRIR BITÁCORA DETALLADA", command=self.abrir_historial,
                  bg="#4CAF50", fg="white", font=("Arial", 10, "bold"), pady=12).pack(fill="x", pady=15)

        self.actualizar_tabla()

    def actualizar_tabla(self):
        filtro = self.entry_buscar.get().strip()
        # Limpiar la tabla antes de recargar
        for i in self.tree.get_children():
            self.tree.delete(i)

        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            try:
                # Consulta para obtener ID y Nombre concatenado
                query = """
                        SELECT P.Id_Paciente, \
                               P.Nombre + ' ' + P.Apellido_Pat + ' ' + ISNULL(P.Apellido_Mat, '') AS NombreCompleto
                        FROM Paciente P
                        WHERE CAST(P.Id_Paciente AS VARCHAR) LIKE ?
                           OR P.Nombre LIKE ?
                           OR P.Apellido_Pat LIKE ?
                           OR P.Apellido_Mat LIKE ? \
                        """
                like = f"%{filtro}%"
                cursor.execute(query, (like, like, like,like))

                for r in cursor.fetchall():
                    # LA CORRECCIÓN: Pasar los valores individuales (r[0], r[1])
                    # en lugar de la fila completa 'r'
                    self.tree.insert("", "end", values=(r[0], r[1]))
            except Exception as e:
                print(f"Error al filtrar: {e}")
            finally:
                conn.close()

    def abrir_historial(self):
        item = self.tree.selection()
        if not item:
            messagebox.showwarning("Atención", "Seleccione un paciente.")
            return

        valores = self.tree.item(item)['values']
        self.window.withdraw()  # Ocultar búsqueda
        VentanaDetalleBitacora(self.window.master, valores[0], valores[1], self.window)

    def finalizar(self):
        self.window.destroy()
        if self.callback: self.callback()
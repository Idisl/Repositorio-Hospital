import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import tkinter as tk
from tkinter import ttk, messagebox
from ConexionBD.conexion import get_db_connection


class GestionDoctorWindow:
    def __init__(self, parent, callback):
        self.window = tk.Toplevel(parent)
        self.window.title("Gestión de Estatus de Doctores")
        self.window.geometry("750x650")
        self.window.configure(bg="#000000")

        self.callback = callback
        self.window.protocol("WM_DELETE_WINDOW", self.finalizar)

        ruta_cruz = os.path.join(
            os.path.dirname(__file__),
            "cruz.png"
        )

        self.window.logo_imagen = tk.PhotoImage(file=ruta_cruz)
        self.window.iconphoto(False, self.window.logo_imagen)

        self.main_frame = tk.Frame(
            self.window,
            bg="white",
            padx=20,
            pady=20,
            relief="ridge",
            bd=20
        )
        self.main_frame.pack(expand=True, fill="both")

        top_frame = tk.Frame(self.main_frame, bg="white")
        top_frame.pack(fill="x", pady=(0, 10))

        tk.Label(
            top_frame,
            text="ID DOCTOR SELECCIONADO:",
            font=("Arial", 10, "bold"),
            fg="black",
            bg="white"
        ).pack(side="left", padx=(0, 10))

        self.ent_id_doctor = ttk.Entry(top_frame, font=("Arial", 12), width=10)
        self.ent_id_doctor.pack(side="left")

        search_frame = tk.Frame(self.main_frame, bg="white")
        search_frame.pack(fill="x", pady=(10, 20))

        tk.Label(
            search_frame,
            text="FILTRAR POR ID O NOMBRE:",
            font=("Arial", 10, "bold"),
            fg="black",
            bg="white"
        ).pack(side="left", padx=(0, 10))

        self.ent_buscar = ttk.Entry(search_frame, font=("Arial", 11))
        self.ent_buscar.pack(side="left", fill="x", expand=True)
        self.ent_buscar.bind("<KeyRelease>", lambda e: self.actualizar_tabla())

        tk.Label(
            self.main_frame,
            text="LISTADO DE DOCTORES REGISTRADOS",
            font=("Arial", 12, "bold"),
            fg="black",
            bg="white"
        ).pack(pady=(10, 5))

        table_frame = tk.Frame(self.main_frame, bg="white")
        table_frame.pack(expand=True, fill="both")

        columns = ("ID", "Nombre Completo", "Especialidad", "Estatus")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=10)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center", width=120)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", expand=True, fill="both")
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.cargar_seleccion)

        btn_frame = tk.Frame(self.main_frame, bg="white")
        btn_frame.pack(fill="x", pady=20)

        self.btn_alta = tk.Button(
            btn_frame,
            text="DAR DE ALTA (Activo)",
            font=("Arial", 11, "bold"),
            bg="#91d7ae",
            fg="#000000",
            width=25,
            pady=10,
            command=lambda: self.cambiar_estatus("Activo"),
            state="disabled"
        )
        self.btn_alta.pack(side="left", expand=True, padx=10)

        self.btn_baja = tk.Button(
            btn_frame,
            text="DAR DE BAJA (Inactivo)",
            font=("Arial", 11, "bold"),
            bg="#ff9999",
            fg="#000000",
            width=25,
            pady=10,
            command=lambda: self.cambiar_estatus("Inactivo"),
            state="disabled"
        )
        self.btn_baja.pack(side="right", expand=True, padx=10)

        self.estado_actual_doctor = None

        self.actualizar_tabla()

    def finalizar(self):
        self.window.destroy()
        if self.callback:
            self.callback()

    def actualizar_tabla(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        filtro = self.ent_buscar.get().strip()

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            query = """
                SELECT
                    D.Id_Doctor,
                    E.Nombre + ' ' + E.Apellido_Pat + ' ' + ISNULL(E.Apellido_Mat,'') AS Medico,
                    ESP.Nombre AS Especialidad,
                    E.Estatus
                FROM Doctores D
                INNER JOIN Empleados E 
                    ON D.Id_Empleado = E.Id_Empleado
                INNER JOIN Especialidades ESP 
                    ON D.Id_Especialidad = ESP.Id_Especialidad
                WHERE 1=1
            """

            params = []

            if filtro:
                query += """
                AND (
                    CAST(D.Id_Doctor AS VARCHAR) LIKE ?
                    OR E.Nombre LIKE ?
                    OR E.Apellido_Pat LIKE ?
                    OR E.Apellido_Mat LIKE ?
                )
                """
                like_v = f"%{filtro}%"
                params.extend([like_v, like_v, like_v, like_v])

            cursor.execute(query, params)

            for row in cursor.fetchall():
                self.tree.insert("", "end", values=(row[0], row[1], row[2], row[3]))

            conn.close()

            self.btn_alta.config(state="disabled")
            self.btn_baja.config(state="disabled")
            self.estado_actual_doctor = None

        except Exception as e:
            messagebox.showerror(
                "Error de Consulta",
                f"No se pudo cargar la lista: {str(e)}"
            )

    def cargar_seleccion(self, event):
        selected_item = self.tree.focus()

        if selected_item:
            values = self.tree.item(selected_item, "values")

            id_doctor = values[0]
            estado = values[3]

            self.estado_actual_doctor = estado

            self.ent_id_doctor.delete(0, tk.END)
            self.ent_id_doctor.insert(0, id_doctor)

            self.actualizar_botones_segun_estado(estado)

    def actualizar_botones_segun_estado(self, estado):
        if estado == "Activo":
            self.btn_alta.config(state="disabled", bg="#555555", fg="#000000")
            self.btn_baja.config(state="normal", bg="#ff9999", fg="#000000")
            self.btn_baja.config(text="DAR DE BAJA (Inactivo)")

        elif estado == "Inactivo":
            self.btn_alta.config(state="normal", bg="#91d7ae", fg="#000000")
            self.btn_alta.config(text="DAR DE ALTA (Activo)")
            self.btn_baja.config(state="disabled", bg="#555555", fg="#000000")

        else:
            self.btn_alta.config(state="disabled", bg="#555555", fg="#000000")
            self.btn_baja.config(state="disabled", bg="#555555", fg="#000000")

    def cambiar_estatus(self, nuevo_estatus):
        id_doc = self.ent_id_doctor.get().strip()

        if not id_doc:
            messagebox.showwarning(
                "Atención",
                "Por favor, seleccione un doctor de la lista."
            )
            return

        if self.estado_actual_doctor == nuevo_estatus:
            messagebox.showinfo(
                "Información",
                f"El doctor ya está en estado '{nuevo_estatus}'."
            )
            return

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute(
                "SELECT Id_Empleado FROM Doctores WHERE Id_Doctor = ?",
                (id_doc,)
            )

            row = cursor.fetchone()

            if not row:
                messagebox.showerror("Error", "No se encontró el doctor especificado.")
                conn.close()
                return

            id_empleado = row[0]

            if nuevo_estatus == "Inactivo":
                query_validar = """
                    SELECT COUNT(*)
                    FROM Citas C
                    INNER JOIN Estatus_Cita EC 
                        ON C.Id_Estatus = EC.Id_Estatus
                    WHERE C.Id_Doctor = ?
                    AND EC.Nombre IN ('Agendada', 'Pagada', 'Pendiente', 'Confirmada')
                """

                cursor.execute(query_validar, (id_doc,))
                citas_pendientes = cursor.fetchone()[0]

                if citas_pendientes > 0:
                    messagebox.showerror(
                        "Validación de Seguridad",
                        f"No se puede dar de baja al doctor.\n\n"
                        f"Tiene {citas_pendientes} cita(s) pendiente(s).\n"
                        f"Debe reasignar o cancelar las citas antes de proceder."
                    )
                    conn.close()
                    return

            accion = "dar de ALTA" if nuevo_estatus == "Activo" else "dar de BAJA"

            confirmar = messagebox.askyesno(
                "Confirmar",
                f"¿Está seguro que desea {accion} al doctor seleccionado?\n\n"
                f"ID: {id_doc}\n"
                f"Estado actual: {self.estado_actual_doctor}\n"
                f"Nuevo estado: {nuevo_estatus}"
            )

            if not confirmar:
                conn.close()
                return

            cursor.execute(
                "UPDATE Empleados SET Estatus = ? WHERE Id_Empleado = ?",
                (nuevo_estatus, id_empleado)
            )

            conn.commit()
            conn.close()

            messagebox.showinfo(
                "Éxito",
                f"Doctor actualizado a '{nuevo_estatus}' correctamente."
            )

            self.ent_id_doctor.delete(0, tk.END)
            self.estado_actual_doctor = None
            self.btn_alta.config(state="disabled")
            self.btn_baja.config(state="disabled")
            self.actualizar_tabla()

        except Exception as e:
            messagebox.showerror(
                "Error",
                f"No se pudo completar la operación: {str(e)}"
            )

    def on_tree_select(self, event):
        self.cargar_seleccion(event)
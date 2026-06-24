import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
from ConexionBD.conexion import get_db_connection

# =============================================
# ✅ IDs DE ESTATUS CORRECTOS SEGÚN TU BD
# =============================================
ID_ESTATUS_AGENDADA = 1
ID_ESTATUS_PAGADA = 2
ID_ESTATUS_PENDIENTE = 3
ID_ESTATUS_ATENDIDA = 4
ID_ESTATUS_NO_ACUDIO = 7
ID_ESTATUS_CANCELADA_PACIENTE = 6
ID_ESTATUS_CANCELADA_DOCTOR = 5
ID_ESTATUS_CANCELADA_FALTA_PAGO = 8


def _combinar_fecha_hora(fecha_cita, hora_inicio):
    if isinstance(fecha_cita, datetime):
        fecha_cita = fecha_cita.date()
    if isinstance(hora_inicio, timedelta):
        # algunos drivers devuelven TIME como timedelta
        total_seg = int(hora_inicio.total_seconds())
        h, resto = divmod(total_seg, 3600)
        m, s = divmod(resto, 60)
        hora_inicio = datetime.min.time().replace(hour=h, minute=m, second=s)
    return datetime.combine(fecha_cita, hora_inicio)


class GestionCitas:
    def __init__(self, callback=None):
        self.window = tk.Toplevel()
        self.window.title("Sistema de Gestión de Citas Médicas")
        self.window.geometry("1100x750")
        self.window.configure(bg="white")

        self.callback = callback
        self.window.protocol("WM_DELETE_WINDOW", self.finalizar)

        ruta_cruz = os.path.join(
            os.path.dirname(__file__),
            "cruz.png"
        )

        self.window.logo_imagen = tk.PhotoImage(file=ruta_cruz)
        self.window.iconphoto(False, self.window.logo_imagen)

        self.main_frame = tk.Frame(self.window, bg="white", relief= "ridge", bd=20 , padx=20, pady=20)
        self.main_frame.pack(expand=True, fill='both')



        # --- BÚSQUEDA ---
        search_frame = tk.Frame(self.main_frame, bg="white")
        search_frame.pack(fill='x', pady=(0, 20))
        tk.Label(search_frame, text="FILTRAR PACIENTE:", fg="black", bg="white", font=('Arial', 10, 'bold')).pack(
            side='left', padx=10)
        self.ent_buscar = ttk.Entry(search_frame, font=('Arial', 11))
        self.ent_buscar.pack(side='left', fill='x', expand=True)
        self.ent_buscar.bind("<KeyRelease>", lambda e: self.actualizar_tabla())

        # --- TABLA ---
        table_frame = tk.Frame(self.main_frame, bg="#1a1a1a")
        table_frame.pack(expand=True, fill='both')
        columns = ("ID Cita", "Paciente", "Fecha y Hora", "Estatus Actual", "Costo", "ID_EST")
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor='center', width=160)

        self.tree.column("ID_EST", width=0, stretch=tk.NO)
        self.tree.pack(side='left', expand=True, fill='both')

        # --- BOTONES ---
        flujo_frame = tk.LabelFrame(self.main_frame, text=" Flujo de Atención ", bg="white", fg="green", pady=15)
        flujo_frame.pack(fill='x', pady=10)

        # ✅ Botón PAGO RECIBIDO: cambia de Agendada(1) o Pendiente(3) a Pagada(2)
        tk.Button(flujo_frame, text="PAGO RECIBIDO", bg="#91d7ae", width=25,
                  command=lambda: self.cambiar_estatus_flujo(
                      [ID_ESTATUS_AGENDADA, ID_ESTATUS_PENDIENTE],
                      ID_ESTATUS_PAGADA
                  )).pack(side='left', expand=True)

        # ✅ Botón ATENDIDA: cambia de Pagada(2) a Atendida(4)
        tk.Button(flujo_frame, text="ATENDIDA", bg="#97D1F1", width=20,
                  command=lambda: self.cambiar_estatus_flujo(
                      [ID_ESTATUS_PAGADA],
                      ID_ESTATUS_ATENDIDA
                  )).pack(side='left', expand=True)

        # ✅ Botón NO ACUDIÓ: cambia de Pagada(2) a No Acudió(5)
        tk.Button(flujo_frame, text="NO ACUDIÓ", bg="#ffb366", width=20,
                  command=lambda: self.cambiar_estatus_flujo(
                      [ID_ESTATUS_PAGADA],
                      ID_ESTATUS_NO_ACUDIO
                  )).pack(side='left', expand=True)

        cancel_frame = tk.LabelFrame(self.main_frame, text=" Cancelaciones ", bg="white", fg="red", pady=15)
        cancel_frame.pack(fill='x', pady=10)

        # ✅ Botones de cancelación
        tk.Button(cancel_frame, text="FALTA DE PAGO", bg="#e6e6e6", width=20,
                  command=lambda: self.procesar_cancelacion("Falta de pago")).pack(side='left', expand=True)
        tk.Button(cancel_frame, text="POR EL PACIENTE", bg="#ff9999", width=20,
                  command=lambda: self.procesar_cancelacion("Paciente")).pack(side='left', expand=True)
        tk.Button(cancel_frame, text="POR EL DOCTOR", bg="#cc0000", fg="white", width=20,
                  command=lambda: self.procesar_cancelacion("Doctor")).pack(side='left', expand=True)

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
                    P.Nombre + ' ' + P.Apellido_Pat AS Paciente,
                    C.Fecha_Cita,
                    C.Hora_Inicio,
                    EC.Nombre AS Estatus,
                    ESP.Costo,
                    EC.Id_Estatus
                FROM Citas C
                INNER JOIN Paciente P ON C.Id_Paciente = P.Id_Paciente
                INNER JOIN Usuario U ON P.Id_Usuario = U.Id_Usuario
                INNER JOIN Estatus_Cita EC ON C.Id_Estatus = EC.Id_Estatus
                INNER JOIN Doctores D ON C.Id_Doctor = D.Id_Doctor
                INNER JOIN Especialidades ESP ON D.Id_Especialidad = ESP.Id_Especialidad
                WHERE (
                    P.Nombre LIKE ?
                    OR P.Apellido_Pat LIKE ?
                    OR ISNULL(P.Apellido_Mat, '') LIKE ?
                    OR CAST(C.Id_Cita AS VARCHAR) LIKE ?
                )
                ORDER BY C.Fecha_Cita DESC, C.Hora_Inicio DESC
            """

            filtro = f"%{self.ent_buscar.get().strip()}%"

            cursor.execute(query, (
                filtro,
                filtro,
                filtro,
                filtro
            ))

            for row in cursor.fetchall():
                id_cita, paciente, fecha_cita, hora_inicio, estatus, costo, id_estatus = row

                fecha_hora = _combinar_fecha_hora(fecha_cita, hora_inicio)

                self.tree.insert(
                    "",
                    "end",
                    values=(
                        id_cita,
                        paciente,
                        fecha_hora.strftime('%Y-%m-%d %H:%M'),
                        estatus,
                        costo if costo is not None else 0,
                        id_estatus,
                    )
                )

            conn.close()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def cambiar_estatus_flujo(self, ids_req, id_new):
        """
        Cambia el estatus de una cita.
        ids_req: lista de IDs de estatus permitidos para esta acción
        id_new: nuevo ID de estatus
        """
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Atención", "Seleccione una cita.")
            return

        valores = self.tree.item(selected, 'values')
        id_cita = valores[0]
        id_actual_en_fila = int(valores[5])
        paciente = valores[1]
        estatus_actual = valores[3]

        # ✅ Verificar que el estatus actual esté en la lista de permitidos
        if id_actual_en_fila not in ids_req:
            # Obtener nombres de estatus permitidos
            nombres_permitidos = []
            for id_req in ids_req:
                nombre = self._get_nombre_estatus(id_req)
                if nombre:
                    nombres_permitidos.append(nombre)

            messagebox.showerror(
                "Error",
                f"No se puede cambiar.\n"
                f"Estatus actual: {estatus_actual}\n"
                f"Estatus requerido: {', '.join(nombres_permitidos)}"
            )
            return

        nuevo_estatus_nombre = self._get_nombre_estatus(id_new)
        if not nuevo_estatus_nombre:
            messagebox.showerror("Error", f"El estatus destino no existe en la base de datos.")
            return

        if messagebox.askyesno("Confirmar",
                              f"¿Cambiar estatus de '{paciente}' de '{estatus_actual}' a '{nuevo_estatus_nombre}'?"):
            self.ejecutar_update(id_cita, id_new)

    def _get_nombre_estatus(self, id_estatus):
        """Obtiene el nombre del estatus por su ID"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT Nombre FROM Estatus_Cita WHERE Id_Estatus = ?", (id_estatus,))
            result = cursor.fetchone()
            conn.close()
            return result[0] if result else None
        except:
            return None

    def procesar_cancelacion(self, tipo):
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Atención", "Seleccione una cita para cancelar.")
            return

        valores = self.tree.item(selected, 'values')
        id_cita = valores[0]
        paciente = valores[1]
        fecha_cita_str = valores[2]
        estatus_texto = valores[3]
        costo_cita = float(valores[4])
        id_actual = int(valores[5])

        # ✅ Validar que la cita esté en un estado que permita cancelación
        if id_actual not in [ID_ESTATUS_AGENDADA, ID_ESTATUS_PAGADA, ID_ESTATUS_PENDIENTE]:
            messagebox.showerror("Error", f"No se puede cancelar una cita en estado '{estatus_texto}'.")
            return

        # Calcular horas de anticipación
        try:
            fecha_cita = datetime.strptime(fecha_cita_str, '%Y-%m-%d %H:%M')
            ahora = datetime.now()
            diferencia = fecha_cita - ahora
            horas_anticipacion = diferencia.total_seconds() / 3600
        except:
            horas_anticipacion = 0

        if horas_anticipacion < 0:
            messagebox.showerror("Error", "No se puede cancelar una cita con fecha pasada.")
            return

        reembolso_pct = 0
        motivo_final = ""
        id_destino = ID_ESTATUS_CANCELADA_FALTA_PAGO

        # ✅ Lógica de cancelación con los IDs correctos
        if tipo == "Doctor":
            motivo_final = "Cancelación por el Doctor (Reembolso 100%)"
            if id_actual in [ID_ESTATUS_AGENDADA, ID_ESTATUS_PENDIENTE]:
                reembolso_pct = 0
            else:
                reembolso_pct = 100
            id_destino = ID_ESTATUS_CANCELADA_DOCTOR  # 7

        elif tipo == "Falta de pago":
            motivo_final = "Cancelación por Falta de pago"
            reembolso_pct = 0
            id_destino = ID_ESTATUS_CANCELADA_FALTA_PAGO  # 8

        elif tipo == "Paciente":
            id_destino = ID_ESTATUS_CANCELADA_PACIENTE  # 6
            if id_actual in [ID_ESTATUS_AGENDADA, ID_ESTATUS_PENDIENTE]:
                motivo_final = "Cancelación Paciente - Cita NO PAGADA"
                reembolso_pct = 0
            else:
                if horas_anticipacion >= 48:
                    motivo_final = "Cancelación Paciente (Anticipación >= 48hrs)"
                    reembolso_pct = 100
                elif horas_anticipacion >= 24:
                    motivo_final = "Cancelación Paciente (Anticipación >= 24hrs)"
                    reembolso_pct = 50
                else:
                    motivo_final = "Cancelación Paciente (Menos de 24hrs)"
                    reembolso_pct = 0

        monto_reembolso = costo_cita * (reembolso_pct / 100)

        separador = "=" * 45
        reporte = (
            f"\n{separador}\n"
            f"   REPORTE DE CANCELACIÓN DE CITA\n"
            f"{separador}\n"
            f" ID Cita:      {id_cita}\n"
            f" Paciente:     {paciente}\n"
            f" Fecha Cita:   {fecha_cita_str}\n"
            f" Estatus Prev: {estatus_texto}\n"
            f" Motivo:       {motivo_final}\n"
            f" Anticipación: {horas_anticipacion:.1f} horas\n"
            f"{'-' * 45}\n"
            f" REEMBOLSO:    {reembolso_pct}%\n"
            f" MONTO:        ${monto_reembolso:,.2f}\n"
            f"{separador}\n"
        )

        if messagebox.askyesno("Confirmar Cancelación",
                               f"¿Proceder con la cancelación?\n\nReembolso: {reembolso_pct}%\nMonto: ${monto_reembolso:,.2f}"):
            print(reporte)
            self.ejecutar_update(id_cita, id_destino)

    def ejecutar_update(self, id_cita, id_nuevo):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            # ✅ Verificar que el nuevo estatus existe
            cursor.execute("SELECT COUNT(*) FROM Estatus_Cita WHERE Id_Estatus = ?", (id_nuevo,))
            if cursor.fetchone()[0] == 0:
                messagebox.showerror("Error", f"El estatus ID {id_nuevo} no existe en la base de datos.")
                conn.close()
                return

            cursor.execute(
                "UPDATE Citas SET Id_Estatus = ? WHERE Id_Cita = ?",
                (id_nuevo, id_cita)
            )
            conn.commit()
            conn.close()

            self.actualizar_tabla()
            messagebox.showinfo("Éxito", "Cita actualizada correctamente.")

        except Exception as e:
            messagebox.showerror("Error SQL", str(e))

    def finalizar(self):
        self.window.destroy()
        if self.callback:
            self.callback()